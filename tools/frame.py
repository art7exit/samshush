#!/usr/bin/env python3
"""Inspect and control the verified Frame Pro build through temporary root."""

import argparse
import asyncio
import base64
import datetime
import hashlib
import ipaddress
import json
import os
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

import device_scripts
import home
import startup
from private_records import write_json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = HERE / "assets"
# Keep the pinned transport isolated from globally installed packages.
sys.path.insert(0, str(HERE / "vendor"))


def policy():
    return json.loads((HERE / "profile.json").read_text())


def verify_files():
    manifest = ASSETS / "SHA256SUMS.json"
    if not manifest.exists():
        raise ValueError(
            "Device asset manifest is missing: tools/assets/SHA256SUMS.json"
        )
    for name, expected in json.loads(manifest.read_text()).items():
        path = ASSETS / name
        if path.is_symlink() or not path.resolve().is_relative_to(ASSETS):
            raise ValueError(f"Unsafe package path: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Package file changed: {name}")


def wrapped(script):
    # No script metacharacters pass through the transport command parser.
    encoded = base64.b64encode(script.encode()).decode()
    return f"printf %s {encoded} | base64 -d | /bin/bash"


def render(action, scope, *, certificate_journal=False, unit_group=None):
    p = policy()
    certs = "\n".join(
        "\t".join((c["path"], c["before"], c["after"], c["file"]))
        for c in p["certificates"]
    )
    selected_units = (
        p["voice_privacy"]["systemd_units"] if scope == "voice" else p["units"]
    )
    if unit_group is not None:
        selected_units = p["optional_controls"][unit_group]["systemd_units"]
        if not selected_units:
            raise ValueError("No assessed units in this group")
    units = "\n".join(selected_units)
    processes = (
        p["optional_controls"][unit_group].get("process_paths", [])
        if unit_group is not None
        else []
    )
    script = device_scripts.RUNTIME
    if unit_group is not None:
        grace = p["optional_controls"][unit_group].get("stop_grace_seconds", 0)
        if type(grace) is not int or not 0 <= grace <= 30:
            raise ValueError("Invalid service stop grace period")
        script = script.replace("STOP_GRACE_SECONDS=0", f"STOP_GRACE_SECONDS={grace}")
    if certificate_journal:
        script = script.replace(
            "STATE=/run/frame-runtime-v1", "STATE=/run/frame-certificates-v1"
        )
    if unit_group is not None:
        script = script.replace(
            "STATE=/run/frame-runtime-v1", f"STATE=/run/frame-services-{unit_group}-v1"
        )
    for key, value in {
        "ACTION": action,
        "SCOPE": scope,
        "BUILD": p["build"],
        "CERTS": certs,
        "UNITS": units,
        "PROCESSES": "\n".join(processes),
    }.items():
        script = script.replace(f"@@{key}@@", value)
    if "@@" in script:
        raise ValueError("Unresolved script placeholder")
    if action == "inspect":
        return script
    encoded = base64.b64encode(script.encode()).decode()
    return f"printf %s {encoded} | base64 -d | nsenter --mount=/proc/1/ns/mnt /bin/bash"


def render_service_audit():
    p = policy()
    units = sorted(
        set(p.get("service_audit_units", []))
        | {
            unit
            for entry in p["optional_controls"].values()
            for unit in entry["systemd_units"]
        }
    )
    script = device_scripts.SERVICE_AUDIT.replace("@@BUILD@@", p["build"])
    return script.replace("@@UNITS@@", " ".join(shlex.quote(unit) for unit in units))


def render_apps(action, *, sound_sensor=False, group=None):
    """Preserve the deployed native-app journal and exact owner context."""
    if action not in ("apply", "status", "restore", "verify"):
        raise ValueError("Unknown app action")
    prefix = device_scripts.APP_PREFIX
    for token, name in (
        ("OWNER_DLL", "OwnerExec.dll"),
        ("OWNER_CONFIG", "OwnerExec.runtimeconfig.json"),
    ):
        encoded = base64.b64encode((ASSETS / "payloads" / name).read_bytes()).decode()
        prefix = prefix.replace("@@" + token + "@@", encoded)
    script = device_scripts.APP_CONTROL.replace(
        "@@MODE@@", "status" if action == "verify" else action
    )
    application_ids = (
        ["com.samsung.tv.ambient-sound"]
        if sound_sensor
        else policy()["voice_privacy"]["application_ids"]
    )
    if group is not None:
        if sound_sensor:
            raise ValueError("Sound sensor cannot share an optional-app group")
        application_ids = policy()["optional_controls"][group]["application_ids"]
        if not application_ids:
            raise ValueError("No assessed apps in this group")
    script = script.replace("@@APPS@@", "\n".join(application_ids))
    if action == "verify":
        start = script.index("if [[ $MODE == status")
        end = script.index('mkdir -m 700 "$LOCK"')
        script = script[:start] + device_scripts.APP_VERIFY + script[end:]
    if "@@" in prefix + script:
        raise ValueError("Unresolved app payload placeholder")
    boot = device_scripts.APP_BOOT_READBACK if action == "verify" else ""
    result = prefix + boot + script + "OWNER\n"
    if sound_sensor:
        result = result.replace("frame-voice-apps-v2", "frame-sound-sensor-v1")
    if group is not None:
        result = result.replace("frame-voice-apps-v2", f"frame-apps-{group}-v1")
    result = result.replace("25 persistent", f"{len(application_ids)} persistent")
    return result


def check_result(result):
    if not result.get("authenticated") or any(
        result.get(k) != 0 for k in ("uid", "euid", "gid", "egid")
    ):
        raise ValueError("Authenticated UID/GID 0 was not established")
    if not result.get("system_files_unchanged") or not result.get("staging_cleaned"):
        raise ValueError("Upstream root cleanup or system-file verification failed")
    if not result.get("commands"):
        raise ValueError("No TV command result was returned")
    for command in result["commands"]:
        if command.get("timed_out") or command.get("exit_code") != 0:
            raise ValueError(
                "TV command failed; inspect the saved report and run restore if apply started"
            )


def minute_of_day(value):
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
        raise argparse.ArgumentTypeError("Use a local time in 24-hour HH:MM format")
    hour, minute = value.split(":")
    return int(hour) * 60 + int(minute)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tv",
        type=ipaddress.IPv4Address,
        help="Explicit TV IPv4 address; no discovery",
    )
    parser.add_argument("--sdb", type=Path, help="Samsung SDK sdb executable")
    parser.add_argument(
        "--callback-host",
        type=ipaddress.IPv4Address,
        help="This computer’s LAN IPv4 address",
    )
    parser.add_argument("--logs", type=Path, default=ROOT / ".local/reports")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser(
        "doctor", help="Local dependency and package checks; no TV connection"
    )
    sub.add_parser("plan", help="Show scope and limits; no TV connection")
    sub.add_parser(
        "inspect",
        help="Acquire temporary root; report identity, namespace and target state",
    )
    sub.add_parser(
        "voice-audit",
        help="Acquire temporary root; inspect voice processes and capture metadata without recording audio",
    )
    sub.add_parser(
        "cu6979-audit",
        help="Exact CU6979 build audit of voice app flags and units; read-only",
    )
    sub.add_parser(
        "cu6979-service-audit",
        help="Read-only audit of the CU6979 voice app activation path and dependencies",
    )
    sub.add_parser(
        "cu6979-privacy-audit",
        help="Read-only CU6979 SmartThings and sound-sensing app/service/settings audit",
    )
    sub.add_parser(
        "cu6979-optional-audit",
        help="Read-only CU6979 inventory of optional app/service groups",
    )
    sub.add_parser(
        "cu6979-boot-audit",
        help="Read-only CU6979 boot-path metadata audit; does not install a hook",
    )
    sub.add_parser(
        "cu6979-boot-probe",
        help="Temporary CU6979 root-interpreter probe through a transient systemd unit",
    )
    sub.add_parser(
        "cu6979-launcher-inventory",
        help="Read-only CU6979 inventory of factory managed-dll containers and NUI framework assemblies",
    )
    cu_host = sub.add_parser(
        "cu6979-host-probe",
        help="Read-only CU6979 probe of a single factory host app (manifest, privileges, bin, AOT cache)",
    )
    cu_host.add_argument(
        "--app-id",
        required=True,
        help="Factory app_id to probe as a Full-install host (read-only)",
    )
    cu_fw = sub.add_parser(
        "cu6979-framework-stage",
        help="Copy the CU6979 NUI framework reference DLLs into the pullable SDK staging area, or clean it",
    )
    cu_fw.add_argument("operation", choices=("stage", "clean"))
    cu_fw_export = sub.add_parser(
        "cu6979-framework-export",
        help="Emit one sub-1MiB base64 chunk of the staged framework tarball",
    )
    cu_fw_export.add_argument("part", help="0-based chunk index")
    cu_probe = sub.add_parser(
        "cu6979-run-probe",
        help="Run the Opt-quiet-tizen Probe assembly from a self-cleaning temp dir (reads sources/handler)",
    )
    cu_probe.add_argument(
        "--probe-dir",
        type=Path,
        required=True,
        help="Local directory containing Probe.dll and Probe.runtimeconfig.json",
    )
    cu_probe.add_argument(
        "--probe-args",
        default="",
        help="Optional arguments to pass to Probe (e.g. 'settings')",
    )
    cu_launcher = sub.add_parser(
        "cu6979-launcher-install",
        help="Bind-mount Quiet Home over the demo-player host (apply), or restore/status; Home is unchanged",
    )
    cu_launcher.add_argument("operation", choices=("apply", "restore", "status"))
    cu_launcher.add_argument(
        "--package-dir",
        type=Path,
        help="Local staged payload directory (required for apply)",
    )
    cu_persist = sub.add_parser("cu6979-persist-install", help="Persistent on-disk Full swap into a writable /opt factory host (apply/restore/status)")
    cu_persist.add_argument("operation", choices=("apply","restore","status"))
    cu_persist.add_argument("--package-dir", type=Path, help="Local staged payload directory (required for apply)")
    cu_home_assign = sub.add_parser(
        "cu6979-home-assign",
        help="Generically assign/restore the CU6979 Home+startup selectors to any installed app (Opt-quiet-tizen style)",
    )
    cu_home_assign.add_argument("operation", choices=("apply", "restore", "status", "repair-journal"))
    cu_home_assign.add_argument("--app-id", help="App ID to set as Home (required for apply)")
    cu_home_assign.add_argument(
        "--probe-dir", type=Path, required=True,
        help="Local directory with Probe.dll and Probe.runtimeconfig.json",
    )
    sub.add_parser("cu6979-appicons-stage", help="Copy real app icons off the TV and emit them (base64)")
    sub.add_parser("cu6979-appicons-probe", help="Read-only discovery of each app icon path on the TV")
    cu_appdata = sub.add_parser(
        "cu6979-appdata",
        help="Show or clear the persisted Apps library file that overrides the bundled catalog",
    )
    cu_appdata.add_argument("operation", choices=("show","clear"))
    cu_launch = sub.add_parser(
        "cu6979-launch",
        help="Launch an installed app by id through the root route (app_launcher)",
    )
    cu_launch.add_argument("--app-id", required=True, help="App ID to launch")
    sub.add_parser("cu6979-aot-inspect", help="Inspect NI scripts/binaries on TV")
    sub.add_parser("cu6979-rw-test", help="Safely test rootfs rw remount + overlay")
    sub.add_parser("cu6979-rofs-probe", help="Probe rootfs writability / verity")
    sub.add_parser("cu6979-bootapps", help="Quick: resident apps + boot preload target")
    sub.add_parser("cu6979-preload-inspect", help="Inspect boot preload config")
    sub.add_parser("cu6979-meta-probe", help="Compare app metadata (aot/background) between hosts")
    _p_nic = sub.add_parser("cu6979-ni-check", help="Check an app for a native image")
    _p_nic.add_argument("--app-id", required=True)
    _p_nig = sub.add_parser("cu6979-pkg-ni-generate", help="Generate native image for an installed package")
    _p_nig.add_argument("--pkg-id", required=True)
    _p_cgd = sub.add_parser("cu6979-crossgen-direct", help="Run crossgen2 directly on an app dll")
    _p_cgd.add_argument("--pkg-id", required=True)
    _p_cgd.add_argument("--exec-name", required=True)
    _p_cgl = sub.add_parser("cu6979-cg-log")
    _p_cgl.add_argument("--pkg-id", required=True)
    _p_cgs = sub.add_parser("cu6979-crossgen-staged")
    _p_cgs.add_argument("--pkg-id", required=True)
    _p_cgs.add_argument("--exec-name", required=True)
    _p_nii = sub.add_parser("cu6979-ni-install")
    _p_nii.add_argument("--pkg-id", required=True)
    _p_nii.add_argument("--exec-name", required=True)
    _p_cp = sub.add_parser("cu6979-crashprobe")
    _p_cp.add_argument("--pkg-id", required=True)
    _p_cp.add_argument("--exec-name", required=True)
    _p_dl = sub.add_parser("cu6979-dlogcap")
    _p_dl.add_argument("--pkg-id", required=True)
    _p_niu = sub.add_parser("cu6979-ni-uninstall")
    _p_niu.add_argument("--pkg-id", required=True)
    _p_niu.add_argument("--exec-name", required=True)
    _p_tl = sub.add_parser("cu6979-timed-launch")
    _p_tl.add_argument("--pkg-id", required=True)
    _p_rs = sub.add_parser("cu6979-runstate")
    _p_rs.add_argument("--pkg-id", required=True)

    _apl = sub.add_parser("cu6979-app-preload"); _apl.add_argument("operation", choices=("apply","restore","status")); _apl.add_argument("--app-id", required=True)
    _ovh = sub.add_parser("cu6979-overlay-home"); _ovh.add_argument("--app-id", required=True); sub.add_parser("cu6979-cleanframe-probe", help="read-only inspect CleanFrame host + key_filter")
    sub.add_parser("cu6979-homelog", help="read saved Home-press dlog capture")
    cu_qhps = sub.add_parser("cu6979-qhps", help="read-only ps/lifecycle for a host")
    cu_qhps.add_argument("--pkg-id", required=True)
    _p_mp = sub.add_parser("cu6979-maps")
    _p_mp.add_argument("--pkg-id", required=True)
    sub.add_parser("cu6979-aot-status", help="Poll NI generation progress")
    sub.add_parser("cu6979-aot-generate", help="Generate the R2R native image for the QH host dll (dotnettool --ni-pkg)")
    sub.add_parser("cu6979-aot-help", help="Read-only dotnettool/NI usage")
    sub.add_parser("cu6979-aot-probe", help="Read-only probe of AOT tooling, native-image structure, host manifests")
    sub.add_parser("cu6979-opt-candidates", help="Read-only list of /opt writable .NET uiapp hosts for a persistent Full swap")
    sub.add_parser(
        "cu6979-keyfilter-audit",
        help="Read-only dump of the CU6979 key_filter table (remote-key routing)",
    )
    sub.add_parser(
        "cu6979-persist-audit",
        help="Read-only probe of systemd unit paths/writability for UEP-safe persistence research",
    )
    cu_homekey = sub.add_parser(
        "cu6979-homekey",
        help="Remap/restore the Home remote key's key_filter target (default XF86AndroidMenu)",
    )
    cu_homekey.add_argument("operation", choices=("apply", "restore", "status"))
    cu_homekey.add_argument("--key", default="XF86AndroidMenu", help="Remote key name in key_filter")
    cu_homekey.add_argument("--target", help="Target app id for apply")
    cu_homekey.add_argument("--args", default="")
    cu_startup = sub.add_parser(
        "cu6979-startup",
        help="Install, inspect, run or remove CU6979 runtime-mask reapplication at boot",
    )
    cu_startup.add_argument(
        "operation", choices=("install", "status", "run", "remove")
    )
    cu_pilot = sub.add_parser(
        "cu6979-voice-pilot",
        help="Single-app reversible pilot for the exact CU6979 firmware",
    )
    cu_pilot.add_argument("operation", choices=("apply", "status", "restore"))
    cu_pilot.add_argument(
        "--owner-helper-dir",
        type=Path,
        required=True,
        help="Private CU6979 owner helper built by tools/cu6979_ownerexec.py",
    )
    cu_control = sub.add_parser(
        "cu6979-voice-control",
        help="Disable registered CU6979 voice apps and mask their launch units",
    )
    cu_control.add_argument("operation", choices=("apply", "reapply", "status", "runtime-restore", "restore"))
    cu_control.add_argument(
        "--owner-helper-dir",
        type=Path,
        required=True,
        help="Private CU6979 owner helper built by tools/cu6979_ownerexec.py",
    )
    cu_privacy = sub.add_parser(
        "cu6979-privacy-control",
        help="Apply reversible CU6979 privacy app/service controls",
    )
    cu_privacy.add_argument(
        "group",
        choices=(
            "smartthings",
            "sound-sensor",
            "presence",
            "screen-recognition",
            "ads-analytics",
            "tv-entertainment",
            "tv-plus-health",
            "analytics-context",
            "optional-delivery",
            "remote-support",
            "gaming-backend",
        ),
    )
    cu_privacy.add_argument(
        "operation", choices=("apply", "reapply", "status", "runtime-restore", "restore")
    )
    cu_privacy.add_argument(
        "--owner-helper-dir",
        type=Path,
        required=True,
        help="Private CU6979 owner helper built by tools/cu6979_ownerexec.py",
    )
    cu_cert = sub.add_parser(
        "cu6979-cert-control",
        help="Apply, verify or restore CU6979 certificate overlays after exact-file checks",
    )
    cu_cert.add_argument("operation", choices=("apply", "status", "restore"))
    cu_auto = sub.add_parser(
        "cu6979-auto-update",
        help="Read, disable or restore CU6979 native automatic firmware updates",
    )
    cu_auto.add_argument("operation", choices=("status", "disable", "restore"))
    cu_home_route = sub.add_parser(
        "cu6979-home-route",
        help="Inspect, assign, restore or recover the CU6979 native Home app",
    )
    cu_home_route.add_argument(
        "operation",
        choices=("inspect", "candidates", "memory", "query", "apply", "status", "restore", "recover"),
    )
    cu_home_route.add_argument(
        "--app-id",
        help="Enabled registered Tizen widget App ID; required only for apply",
    )
    sub.add_parser(
        "debloat-audit", help="Read optional-app, telemetry and detector dependencies"
    )
    sub.add_parser(
        "service-audit",
        help="Read service inventory, activation dependencies, app registrations and process identities",
    )
    boot = sub.add_parser(
        "startup", help="Reapply currently selected runtime controls after boot"
    )
    boot.add_argument(
        "operation", choices=("audit", "probe", "install", "status", "run", "remove")
    )
    packages = sub.add_parser(
        "packages",
        help="Back up and natively remove the six assessed optional packages",
    )
    packages.add_argument(
        "operation",
        choices=(
            "prepare",
            "prepare-returned",
            "backup",
            "remove",
            "status",
            "check-registrations",
        ),
        help="check-registrations reads the stock SDK app list for the TV owner",
    )
    packages.add_argument(
        "--backup-dir",
        type=Path,
        help="New private directory for preparation; original attempt directory for backup/remove",
    )
    sub.add_parser("hdmi-audit", help="Read HDMI-CEC settings and connected devices")
    sub.add_parser(
        "privacy-audit",
        help="Inspect SmartThings sound sensing, Wi-Fi presence and ACR metadata",
    )
    sub.add_parser(
        "status", help="Acquire temporary root; check recorded overlays and masks"
    )
    apply = sub.add_parser(
        "apply", help="Apply reversible changes for the current boot"
    )
    apply.add_argument(
        "--scope", choices=("certificates", "services", "both", "voice"), required=True
    )
    sub.add_parser(
        "restore", help="Remove our overlays/masks and restart previously active units"
    )
    certificates = sub.add_parser(
        "certificates",
        help="Separate per-boot certificate overlays; preserve voice controls",
    )
    certificates.add_argument("operation", choices=("apply", "status", "restore"))
    apps = sub.add_parser(
        "apps",
        help="Persistent native app flags; restore also removes recorded startup guards",
    )
    apps.add_argument("operation", choices=("apply", "status", "verify", "restore"))
    apps.add_argument(
        "--group",
        choices=[
            k for k, v in policy()["optional_controls"].items() if v["application_ids"]
        ],
        help="Optional app group with its own recovery journal; default is voice",
    )
    services = sub.add_parser(
        "services", help="Assessed optional-service groups with separate recovery"
    )
    services.add_argument(
        "group",
        choices=[
            k for k, v in policy()["optional_controls"].items() if v["systemd_units"]
        ],
    )
    services.add_argument("operation", choices=("apply", "status", "restore"))
    updater = sub.add_parser(
        "auto-update", help="Read, disable or restore native automatic firmware updates"
    )
    updater.add_argument("operation", choices=("status", "disable", "restore"))
    home_control = sub.add_parser(
        "home", help="Optional native Home startup preferences or Apple TV shortcut row"
    )
    home_control.add_argument(
        "operation", choices=("inspect", "install", "status", "remove")
    )
    home_scope = home_control.add_mutually_exclusive_group()
    home_scope.add_argument(
        "--startup-only",
        action="store_true",
        help="Install startup preferences only; arrange source shortcuts in the TV menus",
    )
    home_scope.add_argument(
        "--apple-tv-only",
        action="store_true",
        help="Inspect, install, check or restore the Apple TV-only shortcut row",
    )
    launchpad = sub.add_parser(
        "launchpad",
        help="Optional fullscreen shortcut app and reversible Home assignment",
    )
    launchpad.add_argument(
        "operation",
        choices=(
            "inspect",
            "install",
            "update",
            "launch",
            "activate",
            "status",
            "restore",
        ),
    )
    launchpad.add_argument(
        "--widget",
        type=Path,
        help="Signed Shortcuts.wgt; required for install, update and activate",
    )
    launchpad.add_argument(
        "--previous-widget",
        type=Path,
        help="Previously installed signed widget; required only for update",
    )
    quiet = sub.add_parser(
        "quiet-hours", help="Put full-screen Art in standby during a daily window"
    )
    quiet.add_argument("operation", choices=("inspect", "set", "status", "remove"))
    quiet.add_argument(
        "--spotlight-art",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="When the Spotlight screensaver appears, open full-screen Art at any hour "
        "(set only; off on a new installation, otherwise retain the saved choice)",
    )
    quiet.add_argument(
        "--start",
        type=minute_of_day,
        metavar="HH:MM",
        help="Start of quiet hours, local 24-hour time (inclusive)",
    )
    quiet.add_argument(
        "--end",
        type=minute_of_day,
        metavar="HH:MM",
        help="End of quiet hours, local 24-hour time (exclusive)",
    )
    sensor = sub.add_parser(
        "sound-sensor",
        help="Separately block or restore the ambient-sound capture app",
    )
    sensor.add_argument("operation", choices=("apply", "status", "verify", "restore"))
    sub.add_parser(
        "guards-apply",
        help="Install eight vendor startup guards after a completed app apply",
    )
    args = parser.parse_args()
    if args.action == "quiet-hours":
        if args.operation == "set":
            if args.start is None or args.end is None or args.start == args.end:
                parser.error(
                    "quiet-hours set requires distinct --start and --end times"
                )
        elif args.spotlight_art is not None:
            parser.error(
                "--spotlight-art and --no-spotlight-art are only valid with quiet-hours set"
            )
        elif args.start is not None or args.end is not None:
            parser.error("--start and --end are only valid with quiet-hours set")
    if args.action == "launchpad":
        needs_widget = args.operation in ("install", "update", "activate")
        if needs_widget != (args.widget is not None):
            parser.error(
                "--widget is required only for launchpad install, update and activate"
            )
        if (args.operation == "update") != (args.previous_widget is not None):
            parser.error("--previous-widget is required only for launchpad update")
    if args.action == "home":
        if args.operation == "install" and not (
            args.startup_only or args.apple_tv_only
        ):
            parser.error(
                "Choose home install --startup-only for startup preferences, or "
                "home install --apple-tv-only for the native shortcut row."
            )
        if args.operation != "install" and args.startup_only:
            parser.error("--startup-only is only valid with home install")
    if args.action == "cu6979-home-route":
        if (args.operation == "apply") != (args.app_id is not None):
            parser.error("--app-id is required only with cu6979-home-route apply")
    if args.action == "plan":
        print(json.dumps(policy(), indent=2))
        return 0
    if args.action != "doctor" and args.tv is None:
        parser.error("--tv is required for TV operations")
    local_sdb = ROOT / ".local/toolchain/sdb-4.2.36/data/tools/sdb"
    if args.sdb:
        os.environ["SDB"] = str(args.sdb.expanduser().resolve())
    elif not os.environ.get("SDB") and local_sdb.is_file():
        os.environ["SDB"] = str(local_sdb)
    if args.action == "packages" and args.operation == "check-registrations":
        if args.backup_dir is not None:
            parser.error("--backup-dir does not apply to check-registrations")
        import remove_packages

        return remove_packages.check_registrations(args.tv)
    verify_files()
    from samsung_tv_root.archive_root import probe
    from samsung_tv_root.sdb import SdbClient, find_sdb

    payloads = ASSETS / "payloads"
    if args.action == "doctor":
        print("Package checksums: OK")
        print("Python:", sys.version.split()[0])
        print("OpenSSL:", shutil.which("openssl") or "MISSING")
        try:
            executable = find_sdb()
            result = subprocess.run(
                [str(executable), "version"],
                capture_output=True,
                text=True,
                timeout=10,
                check=True,
            )
            print("SDB:", executable)
            print(result.stdout.strip())
        except (RuntimeError, OSError, subprocess.SubprocessError) as error:
            print(error)
            return 1
        return 0 if shutil.which("openssl") else 1
    if not shutil.which("openssl"):
        raise ValueError("OpenSSL is required")
    if args.action == "home" and args.apple_tv_only:
        import home_layout

        return home_layout.run(args, sys.modules[__name__])
    if args.action == "launchpad":
        import launchpad

        return launchpad.run(args, sys.modules[__name__])
    if args.action == "packages":
        import remove_packages

        return remove_packages.run(args, sys.modules[__name__])
    client = SdbClient(find_sdb(), str(args.tv))
    args.logs.mkdir(parents=True, exist_ok=True, mode=0o700)
    report = args.logs / (
        datetime.datetime.now(datetime.UTC).strftime("%Y%m%dT%H%M%SZ")
        + "-"
        + args.action
        + "-"
        + secrets.token_hex(3)
        + ".json"
    )
    stage = PurePosixPath("/home/owner/share/tmp/sdk_tools") / (
        "frame-runtime-" + secrets.token_hex(8)
    )
    staged = False
    evidence = {
        "action": args.action,
        "operation": getattr(args, "operation", None),
        "group": getattr(args, "group", None),
        "scope": getattr(args, "scope", None),
        "tv": str(args.tv),
        "completed": False,
    }
    write_json(report, evidence)
    try:
        if args.action == "quiet-hours":
            import home_layout
            import quiet_hours_script

            if policy()["model"] != home.MODEL or policy()["build"] != home.BUILD:
                raise ValueError(
                    "Art quiet hours require the verified Frame Pro model and build"
                )
            home_layout.verify_model(args.tv)
            script = quiet_hours_script.render(
                args.operation,
                start=args.start,
                end=args.end,
                spotlight_art=args.spotlight_art,
                assets={
                    name: (payloads / name).read_bytes()
                    for name in (
                        "ArtQuietHours.dll",
                        "ArtQuietHours.runtimeconfig.json",
                    )
                },
            )
            # Run alongside the native screen and power services in PID 1's mount namespace.
            command = home_layout.device_command(script)
        elif args.action == "startup" and args.operation in ("audit", "probe"):
            template = (
                device_scripts.STARTUP_AUDIT
                if args.operation == "audit"
                else device_scripts.STARTUP_PROBE
            )
            script = template.replace("@@BUILD@@", policy()["build"])
        elif args.action == "startup":
            package = (
                startup.bundle(policy(), render, ASSETS)
                if args.operation == "install"
                else b""
            )
            script = startup.control(
                args.operation, policy()["build"], hashlib.sha256(package).hexdigest()
            )
            if args.operation == "install":
                client.connect()
                client.require_device()
                result = client.capture(f"mkdir {stage}")
                if "\n[exit:0]" not in result.output:
                    raise ValueError("Cannot create TV staging directory")
                staged = True
                with tempfile.TemporaryDirectory(
                    prefix="samshush-startup-"
                ) as directory:
                    path = Path(directory) / "startup.tar.gz"
                    path.write_bytes(package)
                    client.push(path, stage / path.name)
        elif args.action == "voice-audit":
            script = device_scripts.VOICE_AUDIT
        elif args.action in (
            "cu6979-audit",
            "cu6979-service-audit",
            "cu6979-privacy-audit",
            "cu6979-optional-audit",
            "cu6979-boot-audit",
            "cu6979-boot-probe",
            "cu6979-launcher-inventory",
        ):
            import cu6979

            script = cu6979.render(
                args.action, None, policy(), ASSETS / "payloads"
            )
        elif args.action == "cu6979-host-probe":
            import cu6979

            script = cu6979.render(
                args.action, args.app_id, policy(), ASSETS / "payloads"
            )
        elif args.action == "cu6979-framework-stage":
            import cu6979

            script = cu6979.render(
                args.action, args.operation, policy(), ASSETS / "payloads"
            )
        elif args.action == "cu6979-framework-export":
            import cu6979

            script = cu6979.render(
                args.action, args.part, policy(), ASSETS / "payloads"
            )
        elif args.action == "cu6979-run-probe":
            import cu6979

            script = cu6979.render_run_probe(args.probe_dir, getattr(args, "probe_args", ""))
        elif args.action == "cu6979-launcher-install":
            import cu6979

            if args.operation == "apply":
                if not args.package_dir:
                    parser.error("--package-dir is required for apply")
                client.connect()
                client.require_device()
                result = client.capture(f"mkdir {stage}")
                if "\n[exit:0]" not in result.output:
                    raise ValueError("Cannot create TV staging directory")
                staged = True
                with tempfile.TemporaryDirectory(prefix="samshush-launcher-") as directory:
                    tarpath = Path(directory) / "launcher.tar.gz"
                    subprocess.run(
                        ["tar", "--no-xattrs", "-czf", str(tarpath), "-C", str(args.package_dir), "."],
                        check=True,
                        env={**os.environ, "COPYFILE_DISABLE": "1"},
                    )
                    client.push(tarpath, stage / "launcher.tar.gz")
                script = cu6979.render_launcher_install("apply", str(stage / "launcher.tar.gz"))
            else:
                script = cu6979.render_launcher_install(args.operation, None)
        elif args.action == "cu6979-persist-install":
            import cu6979

            if args.operation == "apply":
                if not args.package_dir:
                    parser.error("--package-dir is required for apply")
                client.connect()
                client.require_device()
                result = client.capture(f"mkdir {stage}")
                if "\n[exit:0]" not in result.output:
                    raise ValueError("Cannot create TV staging directory")
                staged = True
                with tempfile.TemporaryDirectory(prefix="samshush-persist-") as directory:
                    tarpath = Path(directory) / "persist.tar.gz"
                    subprocess.run(["tar", "--no-xattrs", "-czf", str(tarpath), "-C", str(args.package_dir), "."], check=True, env={**os.environ, "COPYFILE_DISABLE": "1"})
                    client.push(tarpath, stage / "persist.tar.gz")
                script = cu6979.render_persist_install("apply", str(stage / "persist.tar.gz"))
            else:
                script = cu6979.render_persist_install(args.operation, None)
        elif args.action == "cu6979-home-assign":
            import cu6979

            script = cu6979.render_home_assign(
                args.operation, getattr(args, "app_id", None), args.probe_dir
            )
        elif args.action == "cu6979-launch":
            import cu6979

            script = cu6979.render_launch(args.app_id)
        elif args.action == "cu6979-appdata":
            import cu6979

            script = cu6979.render_appdata(args.operation)
        elif args.action == "cu6979-appicons-probe":
            import cu6979

            script = cu6979.render_appicons_probe()
        elif args.action == "cu6979-appicons-stage":
            import cu6979

            script = cu6979.render_appicons_stage()
        elif args.action == "cu6979-keyfilter-audit":
            import cu6979

            script = cu6979.render_keyfilter_audit()
        elif args.action == "cu6979-opt-candidates":
            import cu6979

            script = cu6979.render_opt_candidates()
        elif args.action == "cu6979-aot-probe":
            import cu6979

            script = cu6979.render_aot_probe()
        elif args.action == "cu6979-aot-help":
            import cu6979

            script = cu6979.render_aot_help()
        elif args.action == "cu6979-aot-generate":
            import cu6979

            script = cu6979.render_aot_generate()
        elif args.action == "cu6979-aot-status":
            import cu6979

            script = cu6979.render_aot_status()
        elif args.action == "cu6979-aot-inspect":
            import cu6979

            script = cu6979.render_aot_inspect()
        elif args.action == "cu6979-rw-test":
            import cu6979

            script = cu6979.render_rw_test()
        elif args.action == "cu6979-rofs-probe":
            import cu6979

            script = cu6979.render_rofs_probe()
        elif args.action == "cu6979-bootapps":
            import cu6979

            script = cu6979.render_bootapps()
        elif args.action == "cu6979-preload-inspect":
            import cu6979

            script = cu6979.render_preload_inspect()
        elif args.action == "cu6979-meta-probe":
            import cu6979

            script = cu6979.render_meta_probe()
        elif args.action == "cu6979-ni-check":
            import cu6979

            script = cu6979.render_ni_check(args.app_id)
        elif args.action == "cu6979-pkg-ni-generate":
            import cu6979

            script = cu6979.render_pkg_ni_generate(args.pkg_id)
        elif args.action == "cu6979-crossgen-direct":
            import cu6979

            script = cu6979.render_crossgen_direct(args.pkg_id, args.exec_name)
        elif args.action == "cu6979-cg-log":
            import cu6979

            script = cu6979.render_cg_log(args.pkg_id)
        elif args.action == "cu6979-crossgen-staged":
            import cu6979

            script = cu6979.render_crossgen_staged(args.pkg_id, args.exec_name)
        elif args.action == "cu6979-ni-install":
            import cu6979

            script = cu6979.render_ni_install(args.pkg_id, args.exec_name)
        elif args.action == "cu6979-crashprobe":
            import cu6979

            script = cu6979.render_crashprobe(args.pkg_id, args.exec_name)
        elif args.action == "cu6979-dlogcap":
            import cu6979

            script = cu6979.render_dlogcap(args.pkg_id)
        elif args.action == "cu6979-ni-uninstall":
            import cu6979

            script = cu6979.render_ni_uninstall(args.pkg_id, args.exec_name)
        elif args.action == "cu6979-timed-launch":
            import cu6979

            script = cu6979.render_timed_launch(args.pkg_id)
        elif args.action == "cu6979-app-preload":
            import cu6979

            script = cu6979.render_app_preload(args.operation, args.app_id)
        elif args.action == "cu6979-overlay-home":
            import cu6979

            script = cu6979.render_overlay_home(args.app_id)
        elif args.action == "cu6979-homelog":
            import cu6979

            script = cu6979.render_homelog()
        elif args.action == "cu6979-cleanframe-probe":
            import cu6979

            script = cu6979.render_cleanframe_probe()
        elif args.action == "cu6979-qhps":
            import cu6979

            script = cu6979.render_qhps(args.pkg_id)
        elif args.action == "cu6979-runstate":
            import cu6979

            script = cu6979.render_runstate(args.pkg_id)
        elif args.action == "cu6979-maps":
            import cu6979

            script = cu6979.render_maps(args.pkg_id)
        elif args.action == "cu6979-persist-audit":
            import cu6979

            script = cu6979.render_persist_audit()
        elif args.action == "cu6979-homekey":
            import cu6979

            script = cu6979.render_homekey(args.operation, args.key, getattr(args, "target", None), getattr(args, "args", ""))
        elif args.action == "cu6979-voice-pilot":
            import cu6979

            script = cu6979.render(
                args.action, args.operation, policy(), args.owner_helper_dir
            )
        elif args.action == "cu6979-voice-control":
            import cu6979

            voice_script = cu6979.render_voice(
                args.operation, policy(), args.owner_helper_dir
            )
            client.connect()
            client.require_device()
            result = client.capture(f"mkdir {stage}")
            if "\n[exit:0]" not in result.output:
                raise ValueError("Cannot create CU6979 voice-control staging directory")
            staged = True
            with tempfile.TemporaryDirectory(prefix="samshush-cu6979-voice-") as directory:
                path = Path(directory) / "voice-control.sh"
                path.write_text(voice_script)
                client.push(path, stage / path.name)
            script = f"cat {shlex.quote(str(stage / 'voice-control.sh'))} | /bin/bash"
        elif args.action == "cu6979-privacy-control":
            import cu6979

            script = cu6979.render_privacy_control(
                args.operation,
                args.group,
                policy(),
                args.owner_helper_dir,
            )
            client.connect()
            client.require_device()
            result = client.capture(f"mkdir {stage}")
            if "\n[exit:0]" not in result.output:
                raise ValueError("Cannot create CU6979 privacy-control staging directory")
            staged = True
            with tempfile.TemporaryDirectory(prefix="samshush-cu6979-privacy-") as directory:
                path = Path(directory) / "privacy-control.sh"
                path.write_text(script)
                client.push(path, stage / path.name)
            script = f"cat {shlex.quote(str(stage / 'privacy-control.sh'))} | /bin/bash"
        elif args.action == "cu6979-startup":
            import cu6979_startup

            package = (
                cu6979_startup.bundle(policy())
                if args.operation == "install"
                else b""
            )
            script = cu6979_startup.control(
                args.operation, hashlib.sha256(package).hexdigest()
            )
            if args.operation == "install":
                client.connect()
                client.require_device()
                result = client.capture(f"mkdir {stage}")
                if "\n[exit:0]" not in result.output:
                    raise ValueError("Cannot create CU6979 startup staging directory")
                staged = True
                with tempfile.TemporaryDirectory(
                    prefix="samshush-cu6979-startup-"
                ) as directory:
                    path = Path(directory) / "startup.tar.gz"
                    path.write_bytes(package)
                    client.push(path, stage / path.name)
        elif args.action == "cu6979-cert-control":
            import cu6979

            p = policy()
            cert_assets = ASSETS / "certificates"
            script = cu6979.render_certificate_control(args.operation, p, cert_assets)
            client.connect()
            client.require_device()
            result = client.capture(f"mkdir {stage}")
            if "\n[exit:0]" not in result.output:
                raise ValueError("Cannot create CU6979 certificate staging directory")
            staged = True
            if args.operation == "apply":
                for cert in p["certificates"]:
                    client.push(cert_assets / cert["file"], stage / cert["file"])
            with tempfile.TemporaryDirectory(prefix="samshush-cu6979-certificates-") as directory:
                path = Path(directory) / "certificate-control.sh"
                path.write_text(script)
                client.push(path, stage / path.name)
            script = f"cat {shlex.quote(str(stage / 'certificate-control.sh'))} | /bin/bash"
        elif args.action == "service-audit":
            script = render_service_audit()
        elif args.action == "debloat-audit":
            script = device_scripts.DEBLOAT_AUDIT.replace(
                "@@BUILD@@", policy()["build"]
            )
        elif args.action == "hdmi-audit":
            script = device_scripts.HDMI_AUDIT.replace("@@BUILD@@", policy()["build"])
        elif args.action == "privacy-audit":
            script = device_scripts.PRIVACY_AUDIT.replace(
                "@@BUILD@@", policy()["build"]
            )
        elif args.action == "auto-update":
            script = device_scripts.AUTO_UPDATE.replace(
                "@@BUILD@@", policy()["build"]
            ).replace("@@MODE@@", args.operation)
        elif args.action == "cu6979-auto-update":
            import cu6979

            script = cu6979.render_auto_update(args.operation, policy())
        elif args.action == "cu6979-home-route":
            import cu6979_home_routing

            cu6979_home_routing.verify_model(args.tv)
            if args.operation == "candidates":
                script = cu6979_home_routing.render_candidates()
            elif args.operation == "memory":
                script = cu6979_home_routing.render_memory_probe()
            elif args.operation == "inspect":
                artifacts = cu6979_home_routing.build_helper()
                script = cu6979_home_routing.render_probe(artifacts)
            else:
                artifacts = cu6979_home_routing.build_routing_helper()
                script = cu6979_home_routing.render_control(
                    args.operation, artifacts, args.app_id
                )
        elif args.action == "home":
            script = home.render(args.operation, policy())
        elif args.action == "services":
            script = render(args.operation, "services", unit_group=args.group)
        elif args.action == "certificates":
            script = render(args.operation, "certificates", certificate_journal=True)
        elif args.action in ("apps", "sound-sensor"):
            script = render_apps(
                args.operation,
                sound_sensor=args.action == "sound-sensor",
                group=getattr(args, "group", None),
            )
        elif args.action == "guards-apply":
            script = device_scripts.STARTUP_GUARDS
        else:
            script = render(args.action, getattr(args, "scope", "none"))
        if (args.action == "apply" and args.scope in ("certificates", "both")) or (
            args.action == "certificates" and args.operation == "apply"
        ):
            client.connect()
            client.require_device()
            # Staging contains public replacement CA bundles only, never private keys.
            result = client.capture(f"mkdir {stage}")
            if "\n[exit:0]" not in result.output:
                raise ValueError("Cannot create TV staging directory")
            staged = True
            for cert in policy()["certificates"]:
                client.push(
                    ASSETS / "certificates" / cert["file"], stage / cert["file"]
                )
        # The stage path is generated here and consists solely of fixed path text and hex.
        if args.action != "quiet-hours":
            script = f"export FRAME_STAGE={shlex.quote(str(stage))}\n" + script
            command = wrapped(script)
        print(
            "Acquiring temporary root. Even inspect/status execute the root exploit.",
            flush=True,
        )
        result = asyncio.run(
            probe(
                str(args.tv),
                callback_host=str(args.callback_host) if args.callback_host else None,
                # The launcher return channel otherwise expires after 50 seconds,
                # even while an authorized command is still within its budget.
                accept_timeout=180,
                command_timeout=180,
                commands=(command,),
                payloads=payloads,
            )
        )
        evidence["result"] = result
        for command in result.get("commands", []):
            print(command.get("stdout", ""), end="")
            print(command.get("stderr", ""), end="", file=sys.stderr)
        check_result(result)
        if args.action == "cu6979-home-route":
            import cu6979_home_routing

            output = "\n".join(
                command.get("stdout", "") for command in result.get("commands", [])
            )
            if args.operation == "candidates":
                evidence["home_candidates"] = cu6979_home_routing.parse_candidates(output)
            elif args.operation == "memory":
                evidence["memory"] = cu6979_home_routing.parse_memory(output)
            elif args.operation == "inspect":
                evidence["home_route"] = cu6979_home_routing.parse_result(output)
            else:
                evidence["home_route"] = cu6979_home_routing.parse_control_result(
                    output, args.operation
                )
        evidence["completed"] = True
    except Exception as error:
        evidence["error"] = str(error)
        print(f"FAILED: {error}", file=sys.stderr)
    finally:
        if staged:
            try:
                result = client.capture(f"rm -rf {stage}; test ! -e {stage}")
                evidence["bundle_staging_cleaned"] = "\n[exit:0]" in result.output
            except Exception as error:
                evidence["bundle_staging_cleaned"] = False
                evidence["cleanup_error"] = str(error)
            if not evidence.get("bundle_staging_cleaned"):
                evidence["completed"] = False
                print(f"Bundle staging cleanup incomplete: {stage}", file=sys.stderr)
        write_json(report, evidence, replace=True)
        print(f"Report: {report}", file=sys.stderr)
    return 0 if evidence["completed"] else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as error:
        print(f"FAILED: {error}", file=sys.stderr)
        raise SystemExit(1) from error
