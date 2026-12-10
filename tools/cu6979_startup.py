"""CU6979-only automatic reapplication of reviewed runtime masks."""

import hashlib
import io
import tarfile
import time

import cu6979
import startup

ROOT = "/opt/usr/share/samshush-cu6979-boot-v1"
LOCK = "/run/samshush-cu6979-startup.lock"
CONTROL_LOCK = "/run/samshush-cu6979-startup-control.lock"
LOG = "/run/samshush-cu6979-boot.log"
RESULT = "/run/samshush-cu6979-boot.result"
SERVICE = "samshush-cu6979-boot.service"
ORIGINAL_HOOK_LABEL = 'access="_" transmute="TRUE"'
NATIVE_HOME_APP = "GNDg6YeIIf.CleanFrame"
NATIVE_HOME_WAIT_SECONDS = 45
# IPA may be active during cold boot. Its guard intentionally refuses a stop;
# omit that manual-only scope so it cannot block later safe startup groups.
GROUPS = (
    "smartthings",
    "presence",
    "screen-recognition",
    "ads-analytics",
    "tv-plus-health",
    "optional-delivery",
    "remote-support",
)
GROUP_UNITS = {
    "smartthings": cu6979.SMARTTHINGS_UNITS,
    "presence": cu6979.PRESENCE_UNITS,
    "screen-recognition": cu6979.SCREEN_RECOGNITION_UNITS,
    "ads-analytics": cu6979.ADVERTISING_UNITS,
    "tv-plus-health": cu6979.HEALTH_UNITS,
    "optional-delivery": cu6979.OPTIONAL_DELIVERY_UNITS,
    "remote-support": cu6979.REMOTE_SUPPORT_UNITS,
}
VOICE_STATE = "/run/samshush-cu6979-voice-v1"

_PACKAGE_WORKER = """if [[ -e /opt/usr/share/samshush-removals-v1 ]]; then
    phase packages.begin
    cat "$ROOT/packages.status" | nsenter --mount=/proc/1/ns/mnt /bin/bash
    phase packages.end
fi
"""
_PACKAGE_INSTALL = """if [[ -e /opt/usr/share/samshush-removals-v1 ]]; then
    cat "$TEMP/packages.status" | nsenter --mount=/proc/1/ns/mnt /bin/bash
fi
"""
_NATIVE_HOME_WAIT = f"""phase native_home.begin
NATIVE_HOME_APP={NATIVE_HOME_APP}
NATIVE_HOME_UID={cu6979.OWNER_UID}
NATIVE_HOME_WAIT_SECONDS={NATIVE_HOME_WAIT_SECONDS}
native_home_ready=0
native_home_elapsed=0
for ((attempt=0; attempt<=NATIVE_HOME_WAIT_SECONDS; attempt++)); do
    native_home_elapsed=$attempt
    state=$(app_launcher -r "$NATIVE_HOME_APP" -u "$NATIVE_HOME_UID" 2>&1 || true)
    if [[ $state == 'result: running' ]]; then
        pid_output=$(aul_test get_pid_for_uid "$NATIVE_HOME_APP" "$NATIVE_HOME_UID" 2>&1 || true)
        pid=$(sed -n 's/^.*ret = \\([0-9][0-9]*\\)$/\\1/p' <<< "$pid_output")
        if [[ $pid =~ ^[0-9]+$ && -r /proc/$pid/status ]]; then
            native_home_ready=1
            break
        fi
    fi
    if (( attempt < NATIVE_HOME_WAIT_SECONDS )); then sleep 1; fi
done
if [[ $native_home_ready == 1 ]]; then
    echo "NATIVE HOME APP READY $NATIVE_HOME_APP after ${{native_home_elapsed}}s; starting privacy masks"
else
    echo "NATIVE HOME APP WAIT EXPIRED after ${{NATIVE_HOME_WAIT_SECONDS}}s; proceeding with privacy masks"
fi
phase native_home.end
"""
_QUIET_HOURS_GUARD = """if [[ -e /opt/usr/share/samshush-quiet-hours-v1 || -L /opt/usr/share/samshush-quiet-hours-v1 ]]; then
    fail 'Remove Art quiet hours before changing the shared boot handoff'
fi
"""


def _adapt_template(source: str, *, require_identity: bool = True) -> str:
    replacements = {
        "/opt/usr/share/samshush-boot-v1": ROOT,
        "/run/samshush-startup-control.lock": CONTROL_LOCK,
        "/run/samshush-startup.lock": LOCK,
        "/run/samshush-boot-launch.log": "/run/samshush-cu6979-boot-launch.log",
        "/run/samshush-boot.log": LOG,
        "/run/samshush-boot.result": RESULT,
        "samshush-boot.service": SERVICE,
        "/opt/usr/share/.samshush-boot.": "/opt/usr/share/.samshush-cu6979-boot.",
        "/opt/etc/.samshush-restore.": "/opt/etc/.samshush-cu6979-restore.",
        "/opt/etc/.samshush-install.": "/opt/etc/.samshush-cu6979-install.",
    }
    for before, after in replacements.items():
        source = source.replace(before, after)
    build_guard = "grep -Fxq 'BUILD_ID=@@BUILD@@' /etc/os-release || fail 'Firmware changed; startup policy rejected'"
    if build_guard not in source and require_identity:
        raise ValueError("Startup build guard changed; refusing CU6979 adaptation")
    if build_guard in source:
        source = source.replace(
            build_guard,
            build_guard
            + "\n    [[ $(uname -m) == @@ARCH@@ ]] || fail 'CU6979 architecture changed'"
            + "\n    [[ $(stat -c '%u:%g' /opt/usr/home/owner) == @@OWNER_UID@@:@@OWNER_GID@@ ]] || fail 'CU6979 owner identity changed'",
        )
    return source


def _substitute(
    source: str,
    *,
    action: str | None = None,
    archive_hash: str = "unused",
    require_identity: bool = True,
) -> str:
    source = _adapt_template(source, require_identity=require_identity)
    values = {
        "ARCH": cu6979.ARCH,
        "OWNER_UID": str(cu6979.OWNER_UID),
        "OWNER_GID": str(cu6979.OWNER_GID),
    }
    if action is not None:
        values["ACTION"] = action
        values["ARCHIVE_HASH"] = archive_hash
    result = startup.substitute(source, cu6979.BUILD, **values)
    if "@@" in result:
        raise ValueError("Unresolved CU6979 startup placeholder")
    return result


def _groups(profile: dict) -> list[tuple[str, str, str, list[str], str, str]]:
    if profile.get("optional_controls", {}).get("advertising", {}).get("systemd_units") is None:
        raise ValueError("CU6979 startup requires the reviewed advertising profile")
    voice_units = list(cu6979.VOICE_UNITS)
    if not voice_units:
        raise ValueError("CU6979 voice runtime scope is empty")
    rows = [
        (
            "voice",
            VOICE_STATE,
            "voice",
            voice_units,
            cu6979._runtime_script("apply"),
            cu6979._runtime_script("status"),
        )
    ]
    for name in GROUPS:
        units = list(GROUP_UNITS[name])
        if not units:
            raise ValueError(f"CU6979 startup scope is empty: {name}")
        declared = profile["optional_controls"]
        if name == "ads-analytics":
            source_units = (
                declared["advertising"]["systemd_units"]
                + declared["reporting"]["systemd_units"]
            )
            if source_units != cu6979.ADVERTISING_REVIEWED_UNITS:
                raise ValueError("CU6979 advertising evidence changed")
        elif name == "smartthings":
            if declared[name]["systemd_units"] != units:
                raise ValueError("CU6979 SmartThings evidence changed")
        elif name == "presence":
            source_units = declared["wifi-presence"]["systemd_units"] + declared["presence-sensing"]["systemd_units"]
            if source_units != units:
                raise ValueError("CU6979 presence evidence changed")
        elif name == "screen-recognition":
            source_units = [
                "contents-ui-detector-service.service",
                *cu6979.SCREEN_RECOGNITION_UNITS,
            ]
            if declared[name]["systemd_units"] != source_units:
                raise ValueError("CU6979 screen-recognition evidence changed")
        elif name == "tv-plus-health":
            if declared["health"]["systemd_units"] != units:
                raise ValueError("CU6979 TV Plus/Health evidence changed")
        else:
            if declared[name]["systemd_units"] != units:
                raise ValueError(f"CU6979 {name} evidence changed")
        rows.append(
            (
                name,
                f"/run/samshush-cu6979-{name}-v1",
                "services",
                units,
                cu6979._runtime_group_script("apply", name, profile),
                cu6979._runtime_group_script("status", name, profile),
            )
        )
    return rows


def bundle(profile: dict) -> bytes:
    rows = _groups(profile)
    wrapper = f'#!/usr/bin/gawk BEGIN{{exit system("cat {ROOT}/launch | /bin/bash")}}\n'
    worker = startup.COMMON + startup.WORKER.replace(_PACKAGE_WORKER, "")
    marker = "export FRAME_STAGE=$ROOT/certificates\n"
    if worker.count(marker) != 1:
        raise ValueError("Startup worker frame-stage marker changed; refusing CU6979 adaptation")
    worker = worker.replace(marker, marker + _NATIVE_HOME_WAIT)
    files = {
        "wrapper": wrapper.encode(),
        "launch": _substitute(startup.LAUNCH, require_identity=False).encode(),
        "worker": _substitute(worker).encode(),
    }
    candidate_lines = []
    for name, journal, scope, units, apply_script, status_script in rows:
        files[f"{name}.apply"] = (apply_script + "\n").encode()
        files[f"{name}.status"] = (status_script + "\n").encode()
        files[f"{name}.expected"] = ("\n".join(units) + "\n").encode()
        candidate_lines.append(f"{name}\t{journal}\t{scope}\n")
    files["candidates"] = "".join(candidate_lines).encode()
    files["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n"
        for name, data in files.items()
    ).encode()
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w:gz") as archive:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mtime = int(time.time())
            info.mode = 0o600
            archive.addfile(info, io.BytesIO(data))
    return output.getvalue()


def control(action: str, archive_hash: str = "unused") -> str:
    if action not in {"install", "status", "run", "remove"}:
        raise ValueError("Unknown CU6979 startup operation")
    source = startup.COMMON + startup.CONTROL
    if source.count(_QUIET_HOURS_GUARD) != 1 or source.count(_PACKAGE_INSTALL) != 1:
        raise ValueError("Frame Pro startup-only checks changed; refusing CU6979 adaptation")
    source = source.replace(_QUIET_HOURS_GUARD, "").replace(_PACKAGE_INSTALL, "")
    if action == "remove":
        prior_guard = '''    [[ $(chsmack "$HOOK" | cut -d ' ' -f 2-) == $(chsmack "$ROOT/original" | cut -d ' ' -f 2-) ]] || fail 'Restore labels changed' '''
        prior_guard = prior_guard.rstrip()
        expected_guard = (
            '''    [[ $(chsmack "$HOOK" | cut -d ' ' -f 2-) == '''
            f"'{ORIGINAL_HOOK_LABEL}'"
            " ]] || fail 'Restored startup label differs from audited CU6979 preimage'"
        )
        if source.count(prior_guard) != 1:
            raise ValueError("Generic startup label guard changed; refusing CU6979 recovery")
        source = source.replace(prior_guard, expected_guard)
    return _substitute(source, action=action, archive_hash=archive_hash)
