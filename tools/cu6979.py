"""Narrow, exact-build controls for the Samsung GU43CU6979UXZG."""

import base64
import hashlib
import json
from pathlib import Path

import device_scripts

MODEL = "GU43CU6979UXZG"
BUILD = "T-KSU2ECDEUC-0090-REL-202605141703"
ARCH = "armv7l"
OWNER_UID = 5001
OWNER_GID = 1051
BASELINE_OWNER_GID = 100
PILOT_APP = "org.tizen.voice-app"
PILOT_STATE = "/opt/usr/home/owner/share/samshush-cu6979-voice-app-v2"
PILOT_MARKER = "/opt/usr/share/systemd/system/org.tizen.voice-app"
RUNTIME_LOCK = "/run/frame-runtime-v1.lock"
CU_STARTUP_ROOT = "/opt/usr/share/samshush-cu6979-boot-v1"
DB = "/opt/dbspace/.pkgmgr_parser.db"
VOICE_APP_STATE = "/opt/usr/home/owner/share/samshush-cu6979-voice-apps-v1"
VOICE_MISSING_APPS = {
    "com.samsung.tv.voiceid-service",
    "com.samsung.tv.wakeupless",
    "AQKO41xyKP.AmazonAlexa",
}
VOICE_UNITS = [
    "com.samsung.tv.aov-service.path",
    "com.samsung.tv.aov-service.service",
    "org.tizen.multi-assistant-service.path",
    "org.tizen.multi-assistant-service.service",
    "org.tizen.voice-client.path",
    "org.tizen.voice-client.service",
    "org.tizen.voice-app.path",
    "org.tizen.voice-app.service",
    "com.samsung.tv.ondevice-voice.path",
    "com.samsung.tv.ondevice-voice.service",
    "com.samsung.tv.bixby-prov.path",
    "com.samsung.tv.bixby-prov.service",
    "com.samsung.tv.passthru-service.path",
    "com.samsung.tv.passthru-service.service",
]
SMARTTHINGS_UNITS = [
    "com.samsung.tv.iot-hub-control.path",
    "com.samsung.tv.iot-hub-control.service",
    "com.samsung.tv.iot-hub-control.vconf.service",
]
PRESENCE_UNITS = [
    "wifi-presence.path",
    "wifi-presence.service",
    "com.samsung.tv.wifi-motion-mgr.service",
    "com.samsung.tv.wifi-motion-mgr-setcap.service",
    "user-presence.service",
    "ua-manager.service",
    "ambient-ua-agent.service",
]
SCREEN_RECOGNITION_UNITS = ["contents-recognition-service.service"]
ADVERTISING_APPS = [
    "com.samsung.tv.adagent-service",
    "com.samsung.tv.targeted-ad-service",
    "com.samsung.tv.coba.adagent",
]
PISA_SHARED_PROCESS_PATH = "/opt/usr/apps/com.samsung.tv.pisa-service/bin/adagent-service"
TV_ENTERTAINMENT_APPS = [
    "HEPsqFNie0.tvplusstandalone",
    "com.samsung.tv.tvPlusDeeplinker",
    "com.samsung.tv.gaminghub",
    "com.samsung.tv.gamehome",
    "com.samsung.tv.home.game",
    "samsunghealth-service-tv",
]
TV_PLUS_HEALTH_APPS = [
    "HEPsqFNie0.tvplusstandalone",
    "com.samsung.tv.tvPlusDeeplinker",
    "samsunghealth-service-tv",
]
HEALTH_UNITS = [
    "samsunghealth-service-tv.path",
    "samsunghealth-service-tv-path-activation.path",
    "samsunghealth-service-tv.service",
    "samsunghealth-service-tv-eventd.service",
    "samsunghealth-service-tv-path-activation.service",
]
GAMING_BACKEND_APPS = ["com.samsung.tv.ghdaemon", "com.samsung.tv.ghservice"]
GAMING_BACKEND_UNITS = [
    "com.samsung.tv.ghdaemon.path",
    "com.samsung.tv.ghdaemon.service",
]
OPTIONAL_DEPENDENCY_UNITS = ["ipa.service"]
OPTIONAL_DELIVERY_APPS = [
    "org.tizen.was-appsync",
    "org.tizen.was-appupdate",
    "org.tizen.was-builtinupgrade",
]
OPTIONAL_DELIVERY_UNITS = ["was-background-update.path", "was-background-update.service"]
REMOTE_SUPPORT_UNITS = [
    "remote-management.service",
    "samsung-easy-support.service",
    "remote-shop-care-hub.service",
]
REMOTE_SUPPORT_PROCESSES = ["/usr/bin/rmdemon", "/usr/bin/ses-service", "/usr/bin/rscmdemon"]
CU_CERT_PROFILE_DIGEST = "49f86eee30175274bd6920a3ed6dd9b1fde8bbb11502501c4b6a830015db8dd8"
CU_CERT_REMOVED = {
    "40f6af0346a99aa1cd1d555a4e9cce62c7f9634603ee406615833dc8c8d00367": "emSign Root CA - G1",
    "86a1ecba089c4a8d3bbe2734c612ba341d813e043cf9e8a862cd5c57a36bbe6b": "emSign ECC Root CA - G3",
    "125609aa301da0a249b97a8239cb6a34216f44dcac9f3954b14292f2e8c8608f": "emSign Root CA - C1",
    "bc4d809b15189d78db3e1d8cf4f9726a795da1643ca5f1358e1ddb0edc0d7eb3": "emSign ECC Root CA - C3",
}
ADVERTISING_REVIEWED_UNITS = [
    "adagent-service.service",
    "org.tizen.tv.media.analytics.service.busname",
    "media-analytics-service.service",
    "devicetracker.service",
    "abnormal_user_behavior.service",
    "issue_report_agent.service",
    "emergency-log-transmitter.service",
]
# On this build adagent-service.service is the PISA package's shared daemon,
# not a separate ad-agent process. Preserve it and mask the other audited units.
ADVERTISING_UNITS = ADVERTISING_REVIEWED_UNITS[1:]
SMARTTHINGS_APPS = [
    "com.samsung.tizen.smartthings-client",
    "com.samsung.tizen.smartthings-thing",
    "com.samsung.tizen.smartthings-plugin",
    "com.samsung.tizen.smartthings-plugin-platform",
    "com.samsung.tv.iot-hub-control",
    "com.samsung.tv.smartthingsfind-daemon",
    "com.samsung.tv.smartthingsfind-ondemand",
]
SOUND_SENSOR_APPS = ["com.samsung.tv.ambient-sound"]


def _protect_startup_restore(script: str) -> str:
    original = "[[ ! -e /opt/usr/share/samshush-boot-v1 ]] || fail 'Remove automatic reapplication with startup remove before restoring runtime controls'"
    replacement = (
        "[[ ! -e /opt/usr/share/samshush-boot-v1 && ! -L /opt/usr/share/samshush-boot-v1 "
        f"&& ! -e {CU_STARTUP_ROOT} && ! -L {CU_STARTUP_ROOT} ]] || "
        "fail 'Remove automatic reapplication with cu6979-startup remove before restoring runtime controls'"
    )
    if script.count(original) != 1:
        raise ValueError("Runtime startup-restore guard changed; refusing CU6979 adaptation")
    return script.replace(original, replacement)


def validate_owner_helper(assets: Path) -> None:
    if assets.is_symlink() or not assets.is_dir():
        raise ValueError("CU6979 owner helper directory is missing or unsafe")
    manifest_path = assets / "manifest.json"
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ValueError("CU6979 owner helper manifest is missing or unsafe")
    manifest = json.loads(manifest_path.read_text())
    expected = {
        "model": MODEL,
        "build": BUILD,
        "owner_uid": OWNER_UID,
        "owner_gid": OWNER_GID,
    }
    if any(manifest.get(key) != value for key, value in expected.items()):
        raise ValueError("CU6979 owner helper manifest target mismatch")
    for name in ("OwnerExec.dll", "OwnerExec.runtimeconfig.json"):
        path = assets / name
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(assets.resolve()):
            raise ValueError(f"CU6979 owner helper file is missing or unsafe: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != manifest.get("files", {}).get(name):
            raise ValueError(f"CU6979 owner helper checksum mismatch: {name}")


def _prefix(assets: Path) -> str:
    prefix = device_scripts.APP_PREFIX
    for token, filename in (
        ("OWNER_DLL", "OwnerExec.dll"),
        ("OWNER_CONFIG", "OwnerExec.runtimeconfig.json"),
    ):
        prefix = prefix.replace(
            "@@" + token + "@@",
            base64.b64encode((assets / filename).read_bytes()).decode(),
        )
    return prefix


AUDIT = r"""set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
EXPECTED_BUILD=@@BUILD@@
EXPECTED_ARCH=@@ARCH@@
EXPECTED_OWNER_UID=@@OWNER_UID@@
EXPECTED_OWNER_GID=@@OWNER_GID@@
DB=@@DB@@
[[ $(id -u) == 0 ]] || { echo 'UID 0 required' >&2; exit 1; }
grep -Fxq "BUILD_ID=$EXPECTED_BUILD" /etc/os-release || { echo 'CU6979 build mismatch; no changes made' >&2; exit 1; }
[[ $(uname -m) == "$EXPECTED_ARCH" ]] || { echo 'CU6979 architecture mismatch; no changes made' >&2; exit 1; }
[[ -d /opt/usr/home/owner && ! -L /opt/usr/home/owner ]] || { echo 'Owner home missing or unsafe' >&2; exit 1; }
[[ -f $DB ]] || { echo 'Package database missing' >&2; exit 1; }
ACTUAL_OWNER_UID=$(stat -c %u /opt/usr/home/owner)
ACTUAL_OWNER_GID=$(stat -c %g /opt/usr/home/owner)
printf 'TARGET_PROFILE model=%s build=%s arch=%s\n' @@MODEL@@ "$EXPECTED_BUILD" "$EXPECTED_ARCH"
printf 'OWNER_HOME '; stat -c '%u:%g:%a' /opt/usr/home/owner
if [[ $ACTUAL_OWNER_UID == "$EXPECTED_OWNER_UID" && $ACTUAL_OWNER_GID == "$EXPECTED_OWNER_GID" ]]; then
 echo 'OWNER_HELPER_IDENTITY=match'
else
 printf 'CHECKED_IN_OWNER_HELPER=mismatch expected=%s:%s actual=%s:%s; CU6979 helper must match the measured identity\n' "$EXPECTED_OWNER_UID" "$EXPECTED_OWNER_GID" "$ACTUAL_OWNER_UID" "$ACTUAL_OWNER_GID"
fi
printf 'PACKAGE_DB '; stat -c '%u:%g:%a' "$DB"
echo 'VOICE APPLICATION REGISTRATIONS AND READ-ONLY STATE'
while IFS= read -r app; do
 [[ -n $app ]] || continue
 row=$(sqlite3 -readonly -separator '|' "$DB" "SELECT app_id,app_disable,app_exec FROM package_app_info WHERE app_id='$app';")
 if [[ -z $row ]]; then printf 'APP %s NOT_REGISTERED\n' "$app"; continue; fi
 printf 'APP %s\n' "$row"
 printf 'LAUNCHER_STATE %s ' "$app"
 app_launcher -r "$app" -u "$ACTUAL_OWNER_UID" || true
done <<'APPS'
@@APPS@@
APPS
echo 'VOICE UNIT STATE'
while IFS= read -r unit; do
 [[ -n $unit ]] || continue
 systemctl show "$unit" -p Id -p LoadState -p ActiveState -p SubState -p MainPID -p UnitFileState || true
done <<'UNITS'
@@UNITS@@
UNITS
echo 'AUDIT COMPLETE; no settings, flags, units, or persistent files changed.'
"""


PRIVACY_AUDIT = r"""set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
EXPECTED_BUILD=@@BUILD@@
EXPECTED_ARCH=@@ARCH@@
EXPECTED_OWNER_UID=@@OWNER_UID@@
EXPECTED_OWNER_GID=@@OWNER_GID@@
DB=@@DB@@
[[ $(id -u) == 0 ]] || { echo 'UID 0 required' >&2; exit 1; }
grep -Fxq "BUILD_ID=$EXPECTED_BUILD" /etc/os-release || { echo 'CU6979 build mismatch; no changes made' >&2; exit 1; }
[[ $(uname -m) == "$EXPECTED_ARCH" ]] || { echo 'CU6979 architecture mismatch; no changes made' >&2; exit 1; }
[[ -d /opt/usr/home/owner && ! -L /opt/usr/home/owner ]] || { echo 'Owner home missing or unsafe' >&2; exit 1; }
[[ $(stat -c %u:%g /opt/usr/home/owner) == "$EXPECTED_OWNER_UID:$EXPECTED_OWNER_GID" ]] || { echo 'CU6979 owner identity mismatch; no changes made' >&2; exit 1; }
[[ -f $DB && ! -L $DB ]] || { echo 'Package database missing or unsafe' >&2; exit 1; }
printf 'TARGET_PROFILE model=%s build=%s arch=%s owner=%s:%s\n' @@MODEL@@ "$EXPECTED_BUILD" "$EXPECTED_ARCH" "$EXPECTED_OWNER_UID" "$EXPECTED_OWNER_GID"
echo 'SMARTTHINGS AND SOUND-SENSING APP REGISTRATIONS (read-only)'
while IFS= read -r app; do
 [[ -n $app ]] || continue
 row=$(sqlite3 -readonly -separator '|' "$DB" "SELECT app_id,app_disable,app_exec FROM package_app_info WHERE app_id='$app';")
 if [[ -z $row ]]; then printf 'APP %s NOT_REGISTERED\n' "$app"; continue; fi
 printf 'APP %s\n' "$row"
 printf 'LAUNCHER_STATE %s ' "$app"
 app_launcher -r "$app" -u "$EXPECTED_OWNER_UID" || true
 for root in /opt/share/packages /usr/share/packages /opt/usr/share/packages; do
  if [[ -f $root/$app.xml ]]; then echo "APP_XML $root/$app.xml"; cat "$root/$app.xml"; fi
 done
done <<'APPS'
com.samsung.tizen.smartthings-client
com.samsung.tizen.smartthings-thing
com.samsung.tizen.smartthings-plugin
com.samsung.tizen.smartthings-plugin-platform
com.samsung.tv.iot-hub-control
com.samsung.tv.smartthingsfind-daemon
com.samsung.tv.smartthingsfind-ondemand
com.samsung.tv.ambient-sound
com.samsung.tv.tvsensor-iot-service
com.samsung.tv.tvsensor-service
com.samsung.tv.iacr
com.samsung.tv.canalysis-service
APPS
echo 'ALL REGISTERED SMARTTHINGS/FINDS/IoT APP IDS (read-only)'
while IFS='|' read -r app disabled exe; do
 [[ -n $app ]] || continue
 printf 'MATCHED_APP %s|%s|%s\n' "$app" "$disabled" "$exe"
 printf 'MATCHED_LAUNCHER_STATE %s ' "$app"
 app_launcher -r "$app" -u "$EXPECTED_OWNER_UID" 2>&1 || true
done < <(sqlite3 -readonly -separator '|' "$DB" "SELECT app_id,app_disable,app_exec FROM package_app_info WHERE lower(app_id) LIKE '%smartthings%' OR lower(app_id) LIKE '%smartthingsfind%' OR lower(app_id) LIKE '%iot-hub%' OR lower(app_id) LIKE '%stfind%' ORDER BY app_id;")
echo 'RELATED UNIT STATE AND DECLARATIONS (read-only)'
for unit in com.samsung.tv.iot-hub-control.path com.samsung.tv.iot-hub-control.service com.samsung.tv.iot-hub-control.vconf.service tvsensor-iot-service.service tvsensor-service.service canalysis-service.service wifi-presence.path wifi-presence.service; do
 echo "UNIT $unit"
 systemctl show "$unit" -p Id -p LoadState -p ActiveState -p SubState -p MainPID -p UnitFileState -p FragmentPath -p ExecStart -p Requires -p Wants -p RequiredBy -p WantedBy -p Triggers -p TriggeredBy 2>&1 || true
 systemctl cat "$unit" 2>&1 || true
done
echo 'NATIVE SOUND-SENSING SETTINGS (read-only)'
if command -v vconftool >/dev/null; then
 for key in db/tvsensor/EnabledSoundDetection db/tvsensor/sensor_onoff; do
  printf 'SETTING %s: ' "$key"
  vconftool get "$key" 2>&1 || echo 'SETTING_READ_UNAVAILABLE'
 done
else echo 'VCONF_READER_UNAVAILABLE'; fi
echo 'SMARTTHINGS AND SOUND-SENSING ACTIVATION REFERENCES (read-only)'
grep -RIlE 'smartthings-client|smartthings-plugin|smartthingsfind|iot-hub-control|ambient-sound|tvsensor-iot-service|EnabledSoundDetection' /usr/lib/systemd/system /usr/share/dbus-1/system-services /usr/share/dbus-1/services /opt/usr/share/systemd 2>/dev/null || echo 'No matching activation files or unreadable search path'
echo 'CU6979 PRIVACY AUDIT COMPLETE; read-only; no flags, units, settings, or processes changed.'
"""


BOOT_AUDIT = r"""set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
[[ $(id -u) == 0 ]] || { echo 'UID 0 required' >&2; exit 1; }
grep -Fxq 'BUILD_ID=@@BUILD@@' /etc/os-release || { echo 'CU6979 build mismatch; no changes made' >&2; exit 1; }
[[ $(uname -m) == @@ARCH@@ ]] || { echo 'CU6979 architecture mismatch; no changes made' >&2; exit 1; }
[[ $(stat -c '%u:%g' /opt/usr/home/owner) == @@OWNER_UID@@:@@OWNER_GID@@ ]] || { echo 'CU6979 owner identity mismatch; no changes made' >&2; exit 1; }
echo 'CU6979 BOOT PATH AUDIT: read-only; no settings, units, files, or startup hooks changed'
printf 'BUILD '; grep '^BUILD_ID=' /etc/os-release
printf 'BOOT_ID '; cat /proc/sys/kernel/random/boot_id
printf 'ARCH '; uname -m
echo 'AT-HUB UNIT PROPERTIES'
systemctl show AT-HUB.service -p Id -p LoadState -p ActiveState -p SubState -p MainPID -p User -p FragmentPath -p UnitFileState -p WantedBy -p RequiredBy -p ExecStart -p ExecStartPre -p EnvironmentFiles || true
echo 'AT-HUB UNIT CONTENT'
systemctl cat AT-HUB.service || true
HOOK_ROOT=/opt/usr/share/samshush-cu6979-boot-v1
echo 'CU6979 STARTUP RECEIPT (read-only)'
if [[ -d $HOOK_ROOT && ! -L $HOOK_ROOT ]]; then
 stat -c '%n %u:%g %a' "$HOOK_ROOT"
 for name in original wrapper enabled installed; do
  path=$HOOK_ROOT/$name
  if [[ -f $path && ! -L $path ]]; then
   stat -c '%n %u:%g %a %s' "$path"
   sha256sum "$path"
   chsmack "$path" || true
  else echo "MISSING_OR_UNSAFE $path"; fi
 done
else echo 'CU6979_STARTUP_RECEIPT=absent_or_unsafe'; fi
for file in /opt/etc/parseinfo.sh /usr/lib/systemd/system/AT-HUB.service /usr/bin/gawk /bin/bash /usr/bin/systemd-run; do
 echo "FILE $file"
 if [[ -f $file && ! -L $file ]]; then
  stat -c '%n %u:%g %a %s' "$file"
  sha256sum "$file"
  chsmack "$file" || true
  if [[ $file == /opt/etc/parseinfo.sh ]]; then head -c 8192 "$file"; fi
 else
  echo 'ABSENT_OR_UNEXPECTED_TYPE'
 fi
done
echo 'OPT ETC MOUNT'
findmnt -T /opt/etc || true
echo 'CU6979 BOOT PATH AUDIT COMPLETE'
"""


def render_boot_probe() -> str:
    script = device_scripts.STARTUP_PROBE
    build_guard = "grep -Fxq 'BUILD_ID=@@BUILD@@' /etc/os-release || exit 1"
    if script.count(build_guard) != 1:
        raise ValueError("Startup probe build guard changed; refusing CU6979 adaptation")
    target_guard = (
        f"grep -Fxq 'BUILD_ID={BUILD}' /etc/os-release || exit 1\n"
        f"[[ $(uname -m) == {ARCH} ]] || exit 1\n"
        f"[[ $(stat -c '%u:%g' /opt/usr/home/owner) == {OWNER_UID}:{OWNER_GID} ]] || exit 1"
    )
    script = script.replace(build_guard, target_guard)
    script = script.replace("samshush-startup-probe", "samshush-cu6979-startup-probe")
    if "@@" in script:
        raise ValueError("Unresolved CU6979 boot-probe placeholder")
    return script


OPTIONAL_AUDIT = r"""set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
EXPECTED_BUILD=@@BUILD@@
EXPECTED_ARCH=@@ARCH@@
EXPECTED_OWNER_UID=@@OWNER_UID@@
EXPECTED_OWNER_GID=@@OWNER_GID@@
DB=@@DB@@
[[ $(id -u) == 0 ]] || { echo 'UID 0 required' >&2; exit 1; }
grep -Fxq "BUILD_ID=$EXPECTED_BUILD" /etc/os-release || { echo 'CU6979 build mismatch; no changes made' >&2; exit 1; }
[[ $(uname -m) == "$EXPECTED_ARCH" ]] || { echo 'CU6979 architecture mismatch; no changes made' >&2; exit 1; }
[[ -d /opt/usr/home/owner && ! -L /opt/usr/home/owner ]] || { echo 'Owner home missing or unsafe' >&2; exit 1; }
[[ $(stat -c %u:%g /opt/usr/home/owner) == "$EXPECTED_OWNER_UID:$EXPECTED_OWNER_GID" ]] || { echo 'CU6979 owner identity mismatch; no changes made' >&2; exit 1; }
[[ -f $DB && ! -L $DB ]] || { echo 'Package database missing or unsafe' >&2; exit 1; }
printf 'TARGET_PROFILE model=%s build=%s arch=%s owner=%s:%s\n' @@MODEL@@ "$EXPECTED_BUILD" "$EXPECTED_ARCH" "$EXPECTED_OWNER_UID" "$EXPECTED_OWNER_GID"
echo 'OPTIONAL APP REGISTRATIONS AND LAUNCHER STATES (read-only; no launch probes)'
while IFS='|' read -r group app; do
 [[ -n $app ]] || continue
 row=$(sqlite3 -readonly -separator '|' "$DB" "SELECT app_id,app_disable,app_exec FROM package_app_info WHERE app_id='$app';")
 if [[ -z $row ]]; then printf 'APP %s|%s|NOT_REGISTERED\n' "$group" "$app"; continue; fi
 printf 'APP %s|%s\n' "$group" "$row"
 printf 'APP_LAUNCHER %s|%s|' "$group" "$app"
 launch_state=$(app_launcher -r "$app" -u "$EXPECTED_OWNER_UID" 2>&1) || true
 printf '%s\n' "$launch_state"
 if [[ $launch_state == 'result: running' ]]; then
  pid_output=$(aul_test get_pid_for_uid "$app" "$EXPECTED_OWNER_UID" 2>&1) || true
  pid=$(sed -n 's/^.*ret = \([0-9][0-9]*\)$/\1/p' <<< "$pid_output")
  if [[ $pid =~ ^[0-9]+$ && $pid -gt 0 && -d /proc/$pid ]]; then
   printf 'APP_PROCESS %s|%s|PID=%s|EXE=' "$group" "$app" "$pid"
   readlink "/proc/$pid/exe" || true
   printf 'APP_PROCESS_CGROUP %s|%s|' "$group" "$app"
   tr '\n' ' ' < "/proc/$pid/cgroup"; printf '\n'
   printf 'APP_PROCESS_CMDLINE %s|%s|' "$group" "$app"
   while IFS= read -r -d '' arg; do printf '%q ' "$arg"; done < "/proc/$pid/cmdline"
   printf '\n'
  else
   printf 'APP_PROCESS_UNREADABLE %s|%s\n' "$group" "$app"
  fi
 fi
done <<'APPS'
@@OPTIONAL_APPS@@
APPS
echo 'OPTIONAL UNIT STATES AND DEFINITION FILES (read-only)'
while IFS='|' read -r group unit; do
 [[ -n $unit ]] || continue
 printf 'UNIT %s|%s\n' "$group" "$unit"
 systemctl show "$unit" -p Id -p LoadState -p ActiveState -p SubState -p MainPID -p UnitFileState -p FragmentPath -p ExecStart -p Requires -p Wants -p RequiredBy -p WantedBy -p Triggers -p TriggeredBy 2>&1 || true
 systemctl cat "$unit" 2>&1 || true
done <<'UNITS'
@@OPTIONAL_UNITS@@
UNITS
echo 'INVESTIGATION DEPENDENCY UNIT DEFINITIONS (read-only)'
for unit in @@INVESTIGATION_UNITS@@; do
 echo "DEPENDENCY_UNIT $unit"
 systemctl show "$unit" -p Id -p LoadState -p ActiveState -p SubState -p MainPID -p UnitFileState -p FragmentPath -p Requires -p Wants -p RequiredBy -p WantedBy -p BindsTo -p BoundBy -p PartOf -p ConsistsOf -p Triggers -p TriggeredBy 2>&1 || true
 systemctl cat "$unit" 2>&1 || true
done
echo 'CANDIDATE CERTIFICATE FILES (read-only; source profile paths are not CU6979 compatibility evidence)'
while IFS= read -r path; do
 [[ -n $path ]] || continue
 if [[ -L $path ]]; then printf 'CERT_CANDIDATE SYMLINK %s -> %s\n' "$path" "$(readlink "$path")"
 elif [[ -f $path ]]; then printf 'CERT_CANDIDATE '; sha256sum -- "$path"
 else printf 'CERT_CANDIDATE MISSING %s\n' "$path"; fi
done <<'CERT_PATHS'
@@OPTIONAL_CERT_PATHS@@
CERT_PATHS
echo 'OPTIONAL PROCESS PATHS (read-only)'
while IFS='|' read -r group expected; do
 [[ -n $expected ]] || continue
 found=0
 for proc in /proc/[0-9]*; do
  exe=$(readlink "$proc/exe" 2>/dev/null) || continue
  if [[ $exe == "$expected" ]]; then printf 'PROCESS %s|PID=%s|EXE=%s\n' "$group" "${proc##*/}" "$exe"; found=1; fi
 done
 [[ $found == 1 ]] || printf 'PROCESS_ABSENT %s|%s\n' "$group" "$expected"
done <<'PROCESSES'
@@OPTIONAL_PROCESSES@@
PROCESSES
echo 'CU6979 OPTIONAL CONTROL AUDIT COMPLETE; read-only; no apps, flags, units, or settings changed.'
"""


PILOT = r"""set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
MODE=@@MODE@@
EXPECTED_BUILD=@@BUILD@@
EXPECTED_ARCH=@@ARCH@@
OWNER_UID=@@OWNER_UID@@
OWNER_GID=@@OWNER_GID@@
APP=@@APP@@
STATE=@@STATE@@
MARKER=@@MARKER@@
LOCK=@@LOCK@@
DB=@@DB@@
fail() { echo "ERROR: $*" >&2; exit 1; }
[[ $(id -u) == 0 ]] || fail 'UID 0 required'
grep -Fxq "BUILD_ID=$EXPECTED_BUILD" /etc/os-release || fail 'CU6979 build mismatch; no mutation made'
[[ $(uname -m) == "$EXPECTED_ARCH" ]] || fail 'CU6979 architecture mismatch; no mutation made'
[[ -d /opt/usr/home/owner && $(stat -c %u:%g /opt/usr/home/owner) == "$OWNER_UID:$OWNER_GID" ]] || fail 'Unexpected owner identity'
[[ -f $DB && ! -L $STATE && ! -L $LOCK ]] || fail 'Missing database or unsafe journal/lock path'
app_row() { sqlite3 -readonly -separator $'\t' "$DB" "SELECT app_id,app_disable,app_exec FROM package_app_info WHERE app_id='$APP';"; }
flag() { sqlite3 -readonly "$DB" "SELECT app_disable FROM package_app_info WHERE app_id='$APP';"; }
owner_pkg() { /usr/bin/dotnet "$stage/OwnerExec.dll" /usr/bin/pkgcmd "$@"; }
marker_ok() { [[ -f $MARKER && ! -L $MARKER && ! -s $MARKER && $(stat -c '%u:%a' "$MARKER") == 0:644 ]]; }
remove_marker() {
 if [[ -e $MARKER || -L $MARKER ]]; then
  marker_ok || fail 'Guard marker drifted; preserving recovery evidence'
  rm -- "$MARKER"
 fi
}
query_pid() {
 local state output pid
 state=$(app_launcher -r "$APP" -u "$OWNER_UID" 2>&1) || true
 if [[ $state == 'result: not running' ]]; then printf 0; return; fi
 [[ $state == 'result: running' ]] || return 1
 output=$(aul_test get_pid_for_uid "$APP" "$OWNER_UID" 2>&1) || true
 pid=$(sed -n 's/^.*ret = \([0-9][0-9]*\)$/\1/p' <<< "$output")
 [[ $pid =~ ^[0-9]+$ && $pid -gt 0 ]] || return 1
 printf '%s' "$pid"
}
[[ $(app_row) == "$APP"$'\t'* ]] || fail "App registration missing: $APP"
row=$(app_row)
app_exec=$(cut -f3 <<< "$row")
[[ $app_exec == /* && $app_exec != *$'\n'* && $app_exec != *$'\t'* ]] || fail 'Invalid app executable'
if [[ $MODE == status ]]; then
 [[ -f $STATE/complete && -f $STATE/before.tsv && $(stat -c '%u:%a' "$STATE") == 0:700 ]] || fail 'No completed pilot journal'
 [[ $(flag) == true ]] || fail 'Pilot app flag drifted'
 marker_ok || fail 'Pilot guard marker missing or drifted'
 [[ $(query_pid) == 0 ]] || fail 'Pilot process is running'
 echo "PILOT STATUS OK app=$APP disabled=true guard=present process=absent"
 exit 0
fi
if [[ $MODE == restore ]]; then
 [[ -f $STATE/before.tsv && $(stat -c '%u:%a' "$STATE") == 0:700 ]] || fail 'No safe pilot recovery journal'
 read -r saved_app before was_running saved_exec saved_boot saved_marker < "$STATE/before.tsv"
 [[ $saved_app == "$APP" && $saved_exec == "$app_exec" && $before == false && $was_running =~ ^[01]$ && $saved_marker == absent ]] || fail 'Pilot journal does not match current target state'
 mkdir "$LOCK" || fail 'Another runtime operation may be running'
 trap 'rmdir "$LOCK"' EXIT
 if [[ -e $MARKER || -L $MARKER ]]; then marker_ok || fail 'Guard marker is unsafe; preserving recovery evidence'; fi
 if [[ $(flag) == true ]]; then owner_pkg -A -t app -n "$APP" --global; fi
 [[ $(flag) == false ]] || fail 'Could not restore app flag'
 remove_marker
 if [[ $was_running == 1 && $(query_pid) == 0 ]]; then app_launcher -s "$APP" -u "$OWNER_UID"; fi
 [[ $was_running != 1 || $(query_pid) -gt 0 ]] || fail 'Original running app did not restart'
 rm -f "$STATE/complete"
 mv "$STATE/before.tsv" "$STATE/restored.tsv"
 sync
 echo "PILOT RESTORED app=$APP flag=false guard=absent previously_running=$was_running"
 exit 0
fi
[[ $MODE == apply ]] || fail 'Unknown pilot operation'
[[ ! -e $STATE ]] || fail 'Pilot journal already exists; inspect status or restore'
[[ ! -e $MARKER && ! -L $MARKER ]] || fail 'Pilot guard marker already exists; preserve its original state'
[[ $(flag) == false ]] || fail 'Pilot app is already disabled or has unexpected state'
/usr/bin/dotnet "$stage/OwnerExec.dll" /usr/bin/pkginfo --app "$APP" | grep -Fxq 'Enabled: 1' || fail 'Pilot app is not enabled'
tr -d '\r' < "/usr/lib/systemd/system/$APP.service" | grep -Fxq "ConditionPathExists=!$MARKER" || fail 'Vendor service does not contain the reviewed guard condition'
[[ -d /opt/usr/share/systemd/system && ! -L /opt/usr/share/systemd/system ]] || fail 'Systemd marker directory missing or unsafe'
pid=$(query_pid) || fail 'Cannot query pilot app process'
if (( pid > 0 )); then
 exe=$(readlink "/proc/$pid/exe") || fail 'Cannot read pilot process executable'
 [[ $exe == "$app_exec" ]] || fail "Unexpected pilot executable: $exe"
else exe=$app_exec; fi
mkdir -m 700 "$STATE"
printf '%s\tfalse\t%s\t%s\t%s\tabsent\n' "$APP" "$((pid > 0))" "$app_exec" "$(cat /proc/sys/kernel/random/boot_id)" > "$STATE/before.tsv"
sync
rollback_needed=1
mkdir "$LOCK" || fail 'Another runtime operation may be running'
finish() {
 rc=$?; trap - EXIT
 if [[ $rc != 0 && $rollback_needed == 1 ]]; then
  echo 'Pilot failed; restoring original app state and guard marker.' >&2
  if [[ $(flag) == true ]]; then owner_pkg -A -t app -n "$APP" --global || rc=1; fi
  remove_marker || rc=1
  if (( pid > 0 )) && [[ $(query_pid) == 0 ]]; then app_launcher -s "$APP" -u "$OWNER_UID" || rc=1; fi
  [[ $(flag) == false ]] || rc=1
  [[ ! -e $MARKER && ! -L $MARKER ]] || rc=1
  echo "PILOT_ROLLBACK_COMPLETE=$([[ $rc == 0 ]] && echo yes || echo no)"
 fi
 rmdir "$LOCK" || rc=1
 exit "$rc"
}
trap finish EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
 ( set -o noclobber; : > "$MARKER" ) || fail 'Cannot create guard marker without overwriting existing file'
 chmod 644 "$MARKER"
 marker_ok || fail 'Guard marker ownership/mode verification failed'
owner_pkg -D -t app -n "$APP" --global || fail 'Native app disable failed'
[[ $(flag) == true ]] || fail 'Native disable readback failed'
if (( pid > 0 )); then
 aul_test term_pid_without_restart "$pid" || true
 for _ in 1 2 3 4 5; do [[ ! -e /proc/$pid ]] && break; sleep 1; done
 if [[ -e /proc/$pid ]]; then kill -TERM "$pid" || fail 'Could not stop pilot process'; fi
fi
sleep 2
[[ $(flag) == true && $(query_pid) == 0 ]] || fail 'Pilot app remained active after disable'
[[ $(query_pid) == 0 ]] || fail 'Pilot app appeared after verification'
marker_ok || fail 'Guard marker changed during app shutdown'
printf 'app=%s\nflag=true\nguard_marker=%s\nprocess_was_running=%s\nexec=%s\nboot_id=%s\nlaunch_attempted=false\n' "$APP" "$MARKER" "$((pid > 0))" "$app_exec" "$(cat /proc/sys/kernel/random/boot_id)" > "$STATE/evidence.txt"
touch "$STATE/complete"
sync
rollback_needed=0
echo "PILOT APPLIED app=$APP flag=true guard=present process=absent launch=not-attempted"
"""


VOICE_SERVICE_AUDIT = r"""set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
EXPECTED_BUILD=@@BUILD@@
EXPECTED_ARCH=@@ARCH@@
APP=@@APP@@
DB=@@DB@@
[[ $(id -u) == 0 ]] || { echo 'UID 0 required' >&2; exit 1; }
grep -Fxq "BUILD_ID=$EXPECTED_BUILD" /etc/os-release || { echo 'CU6979 build mismatch; no changes made' >&2; exit 1; }
[[ $(uname -m) == "$EXPECTED_ARCH" ]] || { echo 'CU6979 architecture mismatch; no changes made' >&2; exit 1; }
[[ -f $DB ]] || { echo 'Package database missing' >&2; exit 1; }
OWNER_UID=$(stat -c %u /opt/usr/home/owner)
echo 'VOICE APP REGISTRATION AND CURRENT LAUNCH STATE'
sqlite3 -readonly -separator '|' "$DB" "SELECT app_id,app_disable,app_exec FROM package_app_info WHERE app_id='$APP';"
app_launcher -r "$APP" -u "$OWNER_UID" || true
echo 'VOICE APP PID AND PROCESS IDENTITY'
pid_output=$(aul_test get_pid_for_uid "$APP" "$OWNER_UID" 2>&1) || true
printf '%s\n' "$pid_output"
PID=$(sed -n 's/^.*ret = \([0-9][0-9]*\)$/\1/p' <<< "$pid_output")
if [[ $PID =~ ^[0-9]+$ && $PID -gt 0 && -d /proc/$PID ]]; then
 stat -c 'PROCESS pid=%n uid=%u gid=%g mode=%a' "/proc/$PID"
 printf 'PROCESS_EXE '; readlink "/proc/$PID/exe" || true
 printf 'PROCESS_CGROUP '; tr '\n' ' ' < "/proc/$PID/cgroup"; printf '\n'
 printf 'PROCESS_CMDLINE '
 while IFS= read -r -d '' arg; do printf '%q ' "$arg"; done < "/proc/$PID/cmdline"
 printf '\n'
else echo 'APP_PID_NOT_READABLE_OR_NOT_RUNNING'; fi
UNITS='org.tizen.voice-app.path org.tizen.voice-app.service org.tizen.voice-client.path org.tizen.voice-client.service org.tizen.multi-assistant-service.path org.tizen.multi-assistant-service.service com.samsung.tv.ondevice-voice.path com.samsung.tv.ondevice-voice.service com.samsung.tv.aov-service.path com.samsung.tv.aov-service.service com.samsung.tv.bixby-prov.path com.samsung.tv.bixby-prov.service com.samsung.tv.passthru-service.path com.samsung.tv.passthru-service.service'
echo 'RELATED UNIT PROPERTIES'
for unit in $UNITS; do
 echo "UNIT $unit"
 systemctl show "$unit" -p Id -p LoadState -p ActiveState -p SubState -p MainPID -p UnitFileState -p FragmentPath -p ExecStart -p TriggeredBy -p Triggers -p Requires -p Wants -p RequiredBy -p WantedBy -p BindsTo -p PartOf -p PathExists -p PathChanged -p PathModified -p DirectoryNotEmpty || true
done
echo 'RELATED UNIT FILES'
for unit in $UNITS; do
 echo "UNIT_FILE $unit"
 systemctl cat "$unit" 2>&1 || true
done
echo 'SYSTEMD AND DBUS ACTIVATION REFERENCES'
grep -RIlE 'org\.tizen\.voice-app|/opt/usr/apps/org\.tizen\.voice-app|/voice-app' /usr/lib/systemd/system /usr/share/dbus-1/system-services /usr/share/dbus-1/services /opt/usr/share/systemd 2>/dev/null || echo 'No matching activation files or unreadable search path'
echo 'VOICE SERVICE AUDIT COMPLETE; read-only; no flags, units, settings, or processes changed.'
"""


def render(action: str, operation: str | None, profile: dict, assets: Path) -> str:
    if action == "cu6979-boot-probe":
        return render_boot_probe()
    if action == "cu6979-boot-audit":
        script = BOOT_AUDIT
        for token, value in {
            "BUILD": BUILD,
            "ARCH": ARCH,
            "OWNER_UID": str(OWNER_UID),
            "OWNER_GID": str(OWNER_GID),
        }.items():
            script = script.replace("@@" + token + "@@", value)
        if "@@" in script:
            raise ValueError("Unresolved CU6979 boot-audit placeholder")
        return script
    if action == "cu6979-optional-audit":
        apps = []
        units = []
        processes = []
        cert_paths = [entry["path"] for entry in profile.get("certificates", [])]
        for group, entry in profile["optional_controls"].items():
            apps.extend(f"{group}|{app}" for app in entry.get("application_ids", []))
            units.extend(f"{group}|{unit}" for unit in entry.get("systemd_units", []))
            processes.extend(f"{group}|{path}" for path in entry.get("process_paths", []))
        units.extend(f"investigation-dependency|{unit}" for unit in OPTIONAL_DEPENDENCY_UNITS)
        script = OPTIONAL_AUDIT
        values = {
            "BUILD": BUILD,
            "ARCH": ARCH,
            "OWNER_UID": str(OWNER_UID),
            "OWNER_GID": str(OWNER_GID),
            "DB": DB,
            "MODEL": MODEL,
            "OPTIONAL_APPS": "\n".join(apps),
            "OPTIONAL_UNITS": "\n".join(units),
            "OPTIONAL_PROCESSES": "\n".join(processes),
            "INVESTIGATION_UNITS": " ".join(OPTIONAL_DEPENDENCY_UNITS),
            "OPTIONAL_CERT_PATHS": "\n".join(cert_paths),
        }
        for token, value in values.items():
            script = script.replace("@@" + token + "@@", value)
        if "@@" in script:
            raise ValueError("Unresolved CU6979 optional-audit placeholder")
        return _prefix(assets) + script + "OWNER\n"
    if action == "cu6979-privacy-audit":
        script = PRIVACY_AUDIT
        values = {
            "BUILD": BUILD,
            "ARCH": ARCH,
            "OWNER_UID": str(OWNER_UID),
            "OWNER_GID": str(OWNER_GID),
            "DB": DB,
            "MODEL": MODEL,
        }
        for token, value in values.items():
            script = script.replace("@@" + token + "@@", value)
        return _prefix(assets) + script + "OWNER\n"
    if action in {"cu6979-audit", "cu6979-service-audit"}:
        prefix = _prefix(assets)
        if action == "cu6979-audit":
            apps = profile["voice_privacy"]["application_ids"]
            units = profile["voice_privacy"]["systemd_units"]
            script = AUDIT
            values = {
                "BUILD": BUILD,
                "ARCH": ARCH,
                "OWNER_UID": str(OWNER_UID),
                "OWNER_GID": str(BASELINE_OWNER_GID),
                "DB": DB,
                "MODEL": MODEL,
                "APPS": "\n".join(apps),
                "UNITS": "\n".join(units),
            }
        else:
            script = VOICE_SERVICE_AUDIT
            values = {
                "BUILD": BUILD,
                "ARCH": ARCH,
                "APP": PILOT_APP,
                "DB": DB,
            }
        for token, value in values.items():
            script = script.replace("@@" + token + "@@", value)
        return prefix + script + "OWNER\n"
    if action == "cu6979-voice-pilot":
        if operation not in {"apply", "status", "restore"}:
            raise ValueError("Unknown CU6979 voice-pilot operation")
        validate_owner_helper(assets)
        prefix = _prefix(assets)
        script = PILOT
        for token, value in {
            "MODE": operation,
            "BUILD": BUILD,
            "ARCH": ARCH,
            "OWNER_UID": str(OWNER_UID),
            "OWNER_GID": str(OWNER_GID),
            "APP": PILOT_APP,
            "STATE": PILOT_STATE,
            "MARKER": PILOT_MARKER,
            "LOCK": RUNTIME_LOCK,
            "DB": DB,
        }.items():
            script = script.replace("@@" + token + "@@", value)
        return prefix + script + "OWNER\n"
    raise ValueError("Unknown CU6979 action")


def _runtime_script(operation: str) -> str:
    if operation not in {"apply", "status", "restore"}:
        raise ValueError("Unknown CU6979 voice operation")
    script = device_scripts.RUNTIME
    values = {
        "ACTION": operation,
        "SCOPE": "voice",
        "BUILD": BUILD,
        "CERTS": "",
        "UNITS": "\n".join(VOICE_UNITS),
        "PROCESSES": "",
    }
    for token, value in values.items():
        script = script.replace("@@" + token + "@@", value)
    script = _protect_startup_restore(script)
    target_arch_check = "[[ $(uname -m) == aarch64 ]] || fail 'Expected AArch64 Frame Pro'"
    if script.count(target_arch_check) != 1:
        raise ValueError("Runtime architecture check changed; refusing CU6979 adaptation")
    script = script.replace(
        target_arch_check,
        f"[[ $(uname -m) == {ARCH} ]] || fail 'Unexpected CU6979 architecture'",
    )
    script = script.replace(
        "STATE=/run/frame-runtime-v1",
        "STATE=/run/samshush-cu6979-voice-v1",
    ).replace(
        "LOCK=/run/frame-runtime-v1.lock",
        "LOCK=/run/samshush-cu6979-voice-v1.lock",
    )
    if "@@" in script:
        raise ValueError("Unresolved CU6979 runtime placeholder")
    encoded = base64.b64encode(script.encode()).decode()
    return f"printf %s {encoded} | base64 -d | nsenter --mount=/proc/1/ns/mnt /bin/bash"


def render_certificate_control(operation: str, profile: dict, assets: Path) -> str:
    if operation not in {"apply", "status", "restore"}:
        raise ValueError("Unknown CU6979 certificate operation")
    if profile.get("model") != "QN65LS03FWFXZA" or profile.get("build") != "T-RSMFAKUC-0090-REL-202607141953":
        raise ValueError("Reviewed source certificate profile changed; refusing CU6979 adaptation")
    records = profile.get("certificates", [])
    digest = hashlib.sha256(
        json.dumps(records, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if digest != CU_CERT_PROFILE_DIGEST or profile.get("fingerprints_removed") != CU_CERT_REMOVED:
        raise ValueError("Certificate evidence changed; refusing CU6979 adaptation")
    for cert in records:
        path = assets / cert["file"]
        if path.is_symlink() or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != cert["after"]:
            raise ValueError(f"Replacement certificate asset failed hash validation: {cert['file']}")
    script = device_scripts.RUNTIME
    values = {
        "ACTION": operation,
        "SCOPE": "certificates",
        "BUILD": BUILD,
        "CERTS": "\n".join("\t".join((c["path"], c["before"], c["after"], c["file"])) for c in records),
        "UNITS": "",
        "PROCESSES": "",
    }
    for token, value in values.items():
        script = script.replace("@@" + token + "@@", value)
    script = _protect_startup_restore(script)
    arch_check = "[[ $(uname -m) == aarch64 ]] || fail 'Expected AArch64 Frame Pro'"
    if script.count(arch_check) != 1:
        raise ValueError("Certificate runtime architecture check changed")
    script = script.replace(arch_check, f"[[ $(uname -m) == {ARCH} ]] || fail 'Unexpected CU6979 architecture'")
    script = script.replace("T-RSMFAKUC-0090-REL-202607141953", BUILD)
    script = script.replace("STATE=/run/frame-runtime-v1", "STATE=/run/samshush-cu6979-certificates-v1")
    script = script.replace("LOCK=/run/frame-runtime-v1.lock", "LOCK=/run/samshush-cu6979-certificates-v1.lock")
    if "@@" in script:
        raise ValueError("Unresolved CU6979 certificate runtime placeholder")
    encoded = base64.b64encode(script.encode()).decode()
    return f"printf %s {encoded} | base64 -d | nsenter --mount=/proc/1/ns/mnt /bin/bash"


def render_auto_update(operation: str, profile: dict) -> str:
    if operation not in {"status", "disable", "restore"}:
        raise ValueError("Unknown CU6979 automatic-update operation")
    source = profile.get("automatic_updates", {})
    if source.get("key") != "db/menu/support/softwareupdate/autoupdate" or source.get("value") != 0:
        raise ValueError("Automatic-update policy changed in the reviewed profile")
    script = device_scripts.AUTO_UPDATE.replace("@@BUILD@@", BUILD).replace("@@MODE@@", operation)
    script = script.replace(
        "STATE=/opt/usr/home/owner/share/frame-auto-update-v1",
        "STATE=/opt/usr/home/owner/share/samshush-cu6979-auto-update-v1",
    )
    script = script.replace(
        "LOCK=/run/frame-runtime-v1.lock", "LOCK=/run/samshush-cu6979-auto-update-v1.lock"
    )
    if "@@" in script:
        raise ValueError("Unresolved CU6979 automatic-update placeholder")
    return script


def _runtime_group_script(operation: str, group: str, profile: dict) -> str:
    if operation not in {"apply", "status", "restore"}:
        raise ValueError("Unknown CU6979 privacy service group")
    if group == "smartthings":
        units = SMARTTHINGS_UNITS
        processes = []
        declared = profile["optional_controls"][group]["systemd_units"]
        if declared != units:
            raise ValueError("SmartThings unit evidence no longer matches the reviewed profile")
    elif group == "presence":
        units = PRESENCE_UNITS
        source = profile["optional_controls"]
        declared = source["wifi-presence"]["systemd_units"] + source["presence-sensing"]["systemd_units"]
        if declared != units:
            raise ValueError("Presence unit evidence no longer matches the reviewed profile")
        processes = source["presence-sensing"].get("process_paths", [])
    elif group == "screen-recognition":
        declared = profile["optional_controls"][group]["systemd_units"]
        if declared != ["contents-ui-detector-service.service", *SCREEN_RECOGNITION_UNITS]:
            raise ValueError("Screen-recognition unit evidence changed in the reviewed profile")
        units = SCREEN_RECOGNITION_UNITS
        processes = []
    elif group == "ads-analytics":
        source = profile["optional_controls"]
        declared_apps = source["advertising"]["application_ids"] + source["smarthub-ads"]["application_ids"]
        declared_units = source["advertising"]["systemd_units"] + source["reporting"]["systemd_units"]
        if declared_apps != ADVERTISING_APPS or declared_units != ADVERTISING_REVIEWED_UNITS:
            raise ValueError("Advertising/reporting evidence changed in the reviewed profile")
        units = ADVERTISING_UNITS
        processes = []
    elif group in {"tv-entertainment", "tv-plus-health"}:
        source = profile["optional_controls"]
        if group == "tv-entertainment":
            declared_apps = source["tv-plus"]["application_ids"] + source["gaming"]["application_ids"] + ["samsunghealth-service-tv"]
            expected_apps = TV_ENTERTAINMENT_APPS
        else:
            declared_apps = source["tv-plus"]["application_ids"] + ["samsunghealth-service-tv"]
            expected_apps = TV_PLUS_HEALTH_APPS
        declared_health_units = source["health"]["systemd_units"]
        if declared_apps != expected_apps or declared_health_units != HEALTH_UNITS:
            raise ValueError("TV Plus/Gaming/Health evidence changed in the reviewed profile")
        units = HEALTH_UNITS
        processes = []
    elif group == "gaming-backend":
        source = profile["optional_controls"][group]
        if source["application_ids"] != GAMING_BACKEND_APPS or source["systemd_units"] != GAMING_BACKEND_UNITS:
            raise ValueError("Gaming-backend evidence changed in the reviewed profile")
        units = GAMING_BACKEND_UNITS
        processes = []
    elif group == "analytics-context":
        source = profile["optional_controls"][group]
        expected_units = [
            "com.samsung.tv.context-aware-service.path",
            "com.samsung.tv.context-aware-service.service",
            "data-service.service",
        ]
        expected_processes = ["/usr/bin/data-service"]
        if (
            source["application_ids"]
            or source["systemd_units"] != expected_units
            or source.get("process_paths") != expected_processes
            or source.get("stop_grace_seconds") != 20
        ):
            raise ValueError("Analytics-context evidence changed in the reviewed profile")
        units = expected_units
        processes = expected_processes
        stop_grace_seconds = 20
    elif group == "optional-delivery":
        source = profile["optional_controls"][group]
        if (
            source["application_ids"] != OPTIONAL_DELIVERY_APPS
            or source["systemd_units"] != OPTIONAL_DELIVERY_UNITS
            or source.get("process_paths") != ["/usr/bin/was_background_update"]
        ):
            raise ValueError("Optional-delivery evidence changed in the reviewed profile")
        units = OPTIONAL_DELIVERY_UNITS
        processes = source["process_paths"]
    elif group == "remote-support":
        source = profile["optional_controls"][group]
        if (
            source["application_ids"]
            or source["systemd_units"] != REMOTE_SUPPORT_UNITS
            or source.get("process_paths") != REMOTE_SUPPORT_PROCESSES
        ):
            raise ValueError("Remote-support evidence changed in the reviewed profile")
        units = REMOTE_SUPPORT_UNITS
        processes = REMOTE_SUPPORT_PROCESSES
    else:
        raise ValueError("CU6979 privacy service group is not supported")
    script = device_scripts.RUNTIME
    values = {
        "ACTION": operation,
        "SCOPE": "services",
        "BUILD": BUILD,
        "CERTS": "",
        "UNITS": "\n".join(units),
        "PROCESSES": "\n".join(processes),
    }
    for token, value in values.items():
        script = script.replace("@@" + token + "@@", value)
    script = _protect_startup_restore(script)
    if group == "analytics-context":
        if script.count("STOP_GRACE_SECONDS=0") != 1:
            raise ValueError("Runtime stop grace setting changed; refusing CU6979 adaptation")
        script = script.replace("STOP_GRACE_SECONDS=0", f"STOP_GRACE_SECONDS={stop_grace_seconds}")
    arch_check = "[[ $(uname -m) == aarch64 ]] || fail 'Expected AArch64 Frame Pro'"
    if script.count(arch_check) != 1:
        raise ValueError("Runtime architecture check changed; refusing CU6979 adaptation")
    script = script.replace(
        arch_check, f"[[ $(uname -m) == {ARCH} ]] || fail 'Unexpected CU6979 architecture'"
    )
    script = script.replace(
        "STATE=/run/frame-runtime-v1", f"STATE=/run/samshush-cu6979-{group}-v1"
    )
    if "@@" in script:
        raise ValueError("Unresolved SmartThings runtime placeholder")
    encoded = base64.b64encode(script.encode()).decode()
    command = f"printf %s {encoded} | base64 -d | nsenter --mount=/proc/1/ns/mnt /bin/bash"
    if group == "screen-recognition" and operation != "restore":
        return (
            "set -euo pipefail\n"
            "detector_state=$(systemctl show contents-ui-detector-service.service -p LoadState --value)\n"
            "[[ $detector_state == not-found ]] || { echo 'UI detector inventory changed; no screen-recognition mutation made' >&2; exit 1; }\n"
            + command
        )
    if group in {"tv-entertainment", "tv-plus-health"} and operation != "restore":
        return (
            "set -euo pipefail\n"
            "health_ui=$(sqlite3 -readonly -separator '|' /opt/dbspace/.pkgmgr_parser.db \"SELECT app_id FROM package_app_info WHERE app_id='com.samsung.tv.samsung-health';\")\n"
            "[[ -z $health_ui ]] || { echo 'Samsung Health UI registration changed; no tv-entertainment mutation made' >&2; exit 1; }\n"
            + command
        )
    if group == "analytics-context" and operation == "apply":
        return (
            "set -euo pipefail\n"
            "ipa_state=$(systemctl show ipa.service -p LoadState -p ActiveState)\n"
            "grep -Fxq 'LoadState=loaded' <<< \"$ipa_state\" && grep -Fxq 'ActiveState=inactive' <<< \"$ipa_state\" || { echo 'IPA preloader state changed; no analytics-context mutation made' >&2; exit 1; }\n"
            + command
        )
    return command


def _privacy_app_script(operation: str, group: str, profile: dict, helper_dir: Path) -> str:
    if operation not in {"apply", "status", "restore"}:
        raise ValueError("Unknown CU6979 privacy app operation")
    if group in {"presence", "screen-recognition", "analytics-context", "remote-support"}:
        if group == "presence":
            app_entries = profile["optional_controls"]["wifi-presence"]["application_ids"] + profile["optional_controls"]["presence-sensing"]["application_ids"]
        else:
            app_entries = profile["optional_controls"][group]["application_ids"]
        if app_entries:
            raise ValueError(f"{group} evidence unexpectedly includes app flags")
        return f"#!/bin/bash\nset -euo pipefail\necho '{group} group has no native app flags.'\n"
    validate_owner_helper(helper_dir)
    if group == "smartthings":
        declared = profile["optional_controls"]["smartthings"]["application_ids"]
        find_apps = profile["optional_controls"]["smartthings-find"]["application_ids"]
        if set(SMARTTHINGS_APPS) != set(declared) | set(find_apps):
            raise ValueError("SmartThings app evidence no longer matches the reviewed profile")
        apps = SMARTTHINGS_APPS
        state = "/opt/usr/home/owner/share/samshush-cu6979-smartthings-v1"
    elif group == "sound-sensor":
        if profile["sound_sensing"]["application_ids"] != SOUND_SENSOR_APPS:
            raise ValueError("Sound-sensor app evidence no longer matches the reviewed profile")
        apps = SOUND_SENSOR_APPS
        state = "/opt/usr/home/owner/share/samshush-cu6979-sound-sensor-v1"
    elif group == "ads-analytics":
        source = profile["optional_controls"]
        declared = source["advertising"]["application_ids"] + source["smarthub-ads"]["application_ids"]
        if declared != ADVERTISING_APPS:
            raise ValueError("Advertising app evidence changed in the reviewed profile")
        apps = ADVERTISING_APPS
        state = "/opt/usr/home/owner/share/samshush-cu6979-ads-analytics-v1"
    elif group in {"tv-entertainment", "tv-plus-health"}:
        source = profile["optional_controls"]
        if group == "tv-entertainment":
            declared_apps = source["tv-plus"]["application_ids"] + source["gaming"]["application_ids"] + ["samsunghealth-service-tv"]
            apps = TV_ENTERTAINMENT_APPS
            state = "/opt/usr/home/owner/share/samshush-cu6979-tv-entertainment-v1"
        else:
            declared_apps = source["tv-plus"]["application_ids"] + ["samsunghealth-service-tv"]
            apps = TV_PLUS_HEALTH_APPS
            state = "/opt/usr/home/owner/share/samshush-cu6979-tv-plus-health-v1"
        if declared_apps != apps:
            raise ValueError("TV Plus/Gaming/Health app evidence changed in the reviewed profile")
        if source["health"]["application_ids"] != ["com.samsung.tv.samsung-health", "samsunghealth-service-tv"]:
            raise ValueError("Samsung Health app evidence changed in the reviewed profile")
    elif group == "gaming-backend":
        source = profile["optional_controls"][group]
        if source["application_ids"] != GAMING_BACKEND_APPS or source["systemd_units"] != GAMING_BACKEND_UNITS:
            raise ValueError("Gaming-backend app evidence changed in the reviewed profile")
        apps = GAMING_BACKEND_APPS
        state = "/opt/usr/home/owner/share/samshush-cu6979-gaming-backend-v1"
    elif group == "optional-delivery":
        source = profile["optional_controls"][group]
        if source["application_ids"] != OPTIONAL_DELIVERY_APPS:
            raise ValueError("Optional-delivery app evidence changed in the reviewed profile")
        apps = OPTIONAL_DELIVERY_APPS
        state = "/opt/usr/home/owner/share/samshush-cu6979-optional-delivery-v1"
    else:
        raise ValueError("Unknown CU6979 privacy app group")
    script = device_scripts.APP_CONTROL.replace("@@MODE@@", operation)
    script = script.replace("@@APPS@@", "\n".join(apps))
    if group == "ads-analytics":
        marker = "PISA_SHARED_PROCESS_PATH=''"
        if script.count(marker) != 1:
            raise ValueError("Shared PISA process exception changed; refusing CU6979 adaptation")
        script = script.replace(
            marker, f"PISA_SHARED_PROCESS_PATH='{PISA_SHARED_PROCESS_PATH}'"
        )
    script = script.replace(
        "STATE=/opt/usr/home/owner/share/frame-voice-apps-v2", f"STATE={state}"
    )
    managed_match = '[[ $expected == *.dll ]] && managed_runtime "$actual" || return 1'
    if script.count(managed_match) != 1:
        raise ValueError("Managed app identity check changed; refusing CU6979 adaptation")
    script = script.replace(
        managed_match,
        'if [[ $expected == *.dll ]] && managed_runtime "$actual"; then :; '
        'elif [[ $actual != /usr/bin/wrt ]]; then return 1; fi',
    )
    process_scan = 'elif managed_runtime "$exe"; then'
    if script.count(process_scan) != 1:
        raise ValueError("Process absence verification changed; refusing CU6979 adaptation")
    script = script.replace(
        process_scan, 'elif managed_runtime "$exe" || [[ $exe == /usr/bin/wrt ]]; then'
    )
    script = script.replace(
        "T-RSMFAKUC-0090-REL-202607141953", BUILD
    )
    identity_check = "[[ $(id -u) == 0 && $(stat -c %u /opt/usr/home/owner) == 5001 ]] || fail 'Unexpected identity'"
    if script.count(identity_check) != 1:
        raise ValueError("Native app identity check changed; refusing CU6979 adaptation")
    script = script.replace(
        identity_check,
        "[[ $(id -u) == 0 && $(stat -c %u:%g /opt/usr/home/owner) == 5001:1051 ]] || fail 'Unexpected CU6979 owner identity'",
    )
    launch_block = r'''while IFS=$'\t' read -r app before pid exe; do
 output=$(app_launcher -s "$app" -u 5001 2>&1) && fail "Unexpected launch success: $app"
 [[ $output == "The app with ID: $app is not available for the user 5001" ]] || fail "Unexpected launch result for $app: $output"
 echo "LAUNCH DENIED $app"
done < "$STATE/before.tsv"
verify_absent || fail 'Process appeared after launch test'
'''
    if script.count(launch_block) != 1:
        raise ValueError("Native app launch probe changed; refusing CU6979 adaptation")
    script = script.replace(
        launch_block,
        "verify_absent || fail 'Selected process appeared after disable verification'\n",
    )
    script = script.replace("25 persistent", f"{len(apps)} persistent")
    script = script.replace("launch attempts rejected", "launch attempts intentionally not made")
    if "@@" in script:
        raise ValueError("Unresolved CU6979 privacy app placeholder")
    return _prefix(helper_dir) + script + "OWNER\n"


def render_privacy_control(
    operation: str, group: str, profile: dict, helper_dir: Path
) -> str:
    if operation not in {"apply", "reapply", "status", "runtime-restore", "restore"}:
        raise ValueError("Unknown CU6979 privacy control operation")
    if group not in {
        "smartthings",
        "sound-sensor",
        "presence",
        "screen-recognition",
        "ads-analytics",
        "tv-entertainment",
        "tv-plus-health",
        "gaming-backend",
        "analytics-context",
        "optional-delivery",
        "remote-support",
    }:
        raise ValueError("Unknown CU6979 privacy control group")
    app_payloads = {
        mode: base64.b64encode(
            _privacy_app_script(mode, group, profile, helper_dir).encode()
        ).decode()
        for mode in ("apply", "status", "restore")
    }
    runtime_payloads = {
        mode: base64.b64encode(
            _runtime_group_script(mode, group, profile).encode()
        ).decode()
        if group in {"smartthings", "presence", "screen-recognition", "ads-analytics", "tv-entertainment", "tv-plus-health", "gaming-backend", "analytics-context", "optional-delivery", "remote-support"}
        else ""
        for mode in ("apply", "status", "restore")
    }
    controller = r'''set -euo pipefail
run_child() { printf %s "$1" | base64 -d | /bin/bash; }
MODE=@@MODE@@
RUNTIME_STATE=@@RUNTIME_STATE@@
APP_APPLY=@@APP_APPLY@@
APP_STATUS=@@APP_STATUS@@
APP_RESTORE=@@APP_RESTORE@@
RUNTIME_APPLY=@@RUNTIME_APPLY@@
RUNTIME_STATUS=@@RUNTIME_STATUS@@
RUNTIME_RESTORE=@@RUNTIME_RESTORE@@
if [[ $MODE == apply ]]; then
 if [[ -n $RUNTIME_APPLY ]] && ! run_child "$RUNTIME_APPLY"; then
  echo 'Privacy service apply failed; restoring service scope.' >&2
  run_child "$RUNTIME_RESTORE" >/dev/null 2>&1 || echo 'SERVICE RESTORE INCOMPLETE' >&2
  exit 1
 fi
 if ! run_child "$APP_APPLY"; then
  echo 'Privacy app apply failed; restoring this group.' >&2
  run_child "$APP_RESTORE" >/dev/null 2>&1 || echo 'APP RESTORE INCOMPLETE' >&2
  if [[ -n $RUNTIME_RESTORE ]]; then run_child "$RUNTIME_RESTORE" || echo 'SERVICE RESTORE INCOMPLETE' >&2; fi
  exit 1
 fi
 echo 'CU6979 PRIVACY CONTROL APPLIED; app flags persist; selected service masks apply this boot.'
 exit 0
fi
if [[ $MODE == status ]]; then
 run_child "$APP_STATUS"
 if [[ -n $RUNTIME_STATUS ]]; then run_child "$RUNTIME_STATUS"; fi
 exit 0
fi
if [[ $MODE == reapply ]]; then
 run_child "$APP_STATUS"
 if [[ -z $RUNTIME_APPLY ]]; then echo 'No current-boot service masks in this group; app state was only read.'; exit 0; fi
 run_child "$RUNTIME_STATUS"
 if [[ -e $RUNTIME_STATE || -L $RUNTIME_STATE ]]; then echo 'Service masks already verified for this boot.'; exit 0; fi
 run_child "$RUNTIME_APPLY"
 run_child "$RUNTIME_STATUS"
 echo 'Service masks reapplied; app flags were only read.'
 exit 0
fi
if [[ $MODE == runtime-restore ]]; then
 if [[ -z $RUNTIME_RESTORE ]]; then echo 'No current-boot service masks in this group.'; exit 0; fi
 run_child "$RUNTIME_RESTORE"
 exit 0
fi
if [[ $MODE == restore ]]; then
 if [[ -n $RUNTIME_RESTORE && ( -e /opt/usr/share/samshush-boot-v1 || -L /opt/usr/share/samshush-boot-v1 || -e /opt/usr/share/samshush-cu6979-boot-v1 || -L /opt/usr/share/samshush-cu6979-boot-v1 ) ]]; then
  echo 'Remove automatic reapplication with startup remove or cu6979-startup remove before restoring runtime controls; no app flags were changed.' >&2
  exit 1
 fi
 run_child "$APP_RESTORE"
 if [[ -n $RUNTIME_RESTORE ]]; then run_child "$RUNTIME_RESTORE"; fi
 echo 'CU6979 PRIVACY CONTROL RESTORED.'
 exit 0
fi
echo 'Unknown privacy operation' >&2
exit 1
'''
    replacements = {
        "MODE": operation,
        "RUNTIME_STATE": f"/run/samshush-cu6979-{group}-v1",
    }
    replacements.update({f"APP_{k.upper()}": v for k, v in app_payloads.items()})
    replacements.update({f"RUNTIME_{k.upper()}": v for k, v in runtime_payloads.items()})
    for token, value in replacements.items():
        controller = controller.replace("@@" + token + "@@", value)
    if "@@" in controller:
        raise ValueError("Unresolved CU6979 privacy controller placeholder")
    return controller


def _app_script(operation: str, profile: dict, helper_dir: Path) -> str:
    if operation not in {"apply", "status", "restore"}:
        raise ValueError("Unknown CU6979 app operation")
    validate_owner_helper(helper_dir)
    profile_apps = profile["voice_privacy"]["application_ids"]
    if not VOICE_MISSING_APPS <= set(profile_apps):
        raise ValueError("CU6979 voice app evidence no longer matches repository profile")
    apps = [app for app in profile_apps if app not in VOICE_MISSING_APPS]
    script = device_scripts.APP_CONTROL.replace("@@MODE@@", operation)
    script = script.replace("@@APPS@@", "\n".join(apps))
    script = script.replace(
        "STATE=/opt/usr/home/owner/share/frame-voice-apps-v2",
        f"STATE={VOICE_APP_STATE}",
    )
    script = script.replace(
        "T-RSMFAKUC-0090-REL-202607141953", BUILD
    )
    launch_block = r'''while IFS=$'\t' read -r app before pid exe; do
 output=$(app_launcher -s "$app" -u 5001 2>&1) && fail "Unexpected launch success: $app"
 [[ $output == "The app with ID: $app is not available for the user 5001" ]] || fail "Unexpected launch result for $app: $output"
 echo "LAUNCH DENIED $app"
done < "$STATE/before.tsv"
verify_absent || fail 'Process appeared after launch test'
'''
    if script.count(launch_block) != 1:
        raise ValueError("App launch verification changed; refusing side-effecting test")
    script = script.replace(
        launch_block,
        "verify_absent || fail 'Selected processes appeared after disable verification'\n",
    )
    script = script.replace("25 persistent", f"{len(apps)} persistent")
    script = script.replace(
        "launch attempts rejected", "launch attempts intentionally not made"
    )
    if "@@" in script:
        raise ValueError("Unresolved CU6979 app placeholder")
    return _prefix(helper_dir) + script + "OWNER\n"


def render_voice(operation: str, profile: dict, helper_dir: Path) -> str:
    if operation not in {"apply", "reapply", "status", "runtime-restore", "restore"}:
        raise ValueError("Unknown CU6979 voice operation")
    payloads = {
        "runtime_apply": _runtime_script("apply"),
        "runtime_status": _runtime_script("status"),
        "runtime_restore": _runtime_script("restore"),
        "apps_apply": _app_script("apply", profile, helper_dir),
        "apps_status": _app_script("status", profile, helper_dir),
        "apps_restore": _app_script("restore", profile, helper_dir),
    }
    encoded = {
        key: base64.b64encode(value.encode()).decode()
        for key, value in payloads.items()
    }
    controller = r'''set -euo pipefail
run_child() { printf %s "$1" | base64 -d | /bin/bash; }
rollback() {
 local rc=0
 run_child @@APPS_RESTORE@@ || rc=1
 run_child @@RUNTIME_RESTORE@@ || rc=1
 return "$rc"
}
MODE=@@MODE@@
RUNTIME_STATE=/run/samshush-cu6979-voice-v1
if [[ $MODE == apply ]]; then
 if ! run_child @@RUNTIME_APPLY@@; then echo 'Voice unit apply failed; restoring the combined scope.' >&2; rollback || echo 'COMBINED RESTORE INCOMPLETE' >&2; exit 1; fi
 if ! run_child @@APPS_APPLY@@; then echo 'Voice app apply failed; restoring the combined scope.' >&2; rollback || echo 'COMBINED RESTORE INCOMPLETE' >&2; exit 1; fi
 echo 'CU6979 VOICE CONTROL APPLIED: native app flags are persistent; selected unit masks apply this boot.'
 exit 0
fi
if [[ $MODE == status ]]; then
 run_child @@APPS_STATUS@@
 run_child @@RUNTIME_STATUS@@
 exit 0
fi
if [[ $MODE == reapply ]]; then
 run_child @@APPS_STATUS@@
 run_child @@RUNTIME_STATUS@@
 if [[ -e $RUNTIME_STATE || -L $RUNTIME_STATE ]]; then echo 'Voice service masks already verified for this boot.'; exit 0; fi
 run_child @@RUNTIME_APPLY@@
 run_child @@RUNTIME_STATUS@@
 echo 'Voice service masks reapplied; app flags were only read.'
 exit 0
fi
if [[ $MODE == runtime-restore ]]; then
 run_child @@RUNTIME_RESTORE@@
 exit 0
fi
if [[ $MODE == restore ]]; then
 if [[ -e /opt/usr/share/samshush-boot-v1 || -L /opt/usr/share/samshush-boot-v1 || -e /opt/usr/share/samshush-cu6979-boot-v1 || -L /opt/usr/share/samshush-cu6979-boot-v1 ]]; then
  echo 'Remove automatic reapplication with startup remove or cu6979-startup remove before restoring runtime controls; no app flags were changed.' >&2
  exit 1
 fi
 run_child @@APPS_RESTORE@@
 run_child @@RUNTIME_RESTORE@@
 echo 'CU6979 VOICE CONTROL RESTORED.'
 exit 0
fi
echo 'Unknown CU6979 voice operation' >&2
exit 1
'''
    replacements = {
        "MODE": operation,
        "APPS_APPLY": encoded["apps_apply"],
        "APPS_STATUS": encoded["apps_status"],
        "APPS_RESTORE": encoded["apps_restore"],
        "RUNTIME_APPLY": encoded["runtime_apply"],
        "RUNTIME_STATUS": encoded["runtime_status"],
        "RUNTIME_RESTORE": encoded["runtime_restore"],
    }
    for token, value in replacements.items():
        controller = controller.replace("@@" + token + "@@", value)
    if "@@" in controller:
        raise ValueError("Unresolved CU6979 voice controller placeholder")
    return controller
