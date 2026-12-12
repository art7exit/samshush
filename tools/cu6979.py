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


LAUNCHER_INVENTORY = r"""set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
EXPECTED_BUILD=@@BUILD@@
EXPECTED_ARCH=@@ARCH@@
EXPECTED_OWNER_UID=@@OWNER_UID@@
EXPECTED_OWNER_GID=@@OWNER_GID@@
DB=@@DB@@
[[ $(id -u) == 0 ]] || { echo 'UID 0 required' >&2; exit 1; }
grep -Fxq "BUILD_ID=$EXPECTED_BUILD" /etc/os-release || { echo 'CU6979 build mismatch; no changes made' >&2; exit 1; }
[[ $(uname -m) == "$EXPECTED_ARCH" ]] || { echo 'CU6979 architecture mismatch; no changes made' >&2; exit 1; }
[[ $(stat -c '%u:%g' /opt/usr/home/owner) == "$EXPECTED_OWNER_UID:$EXPECTED_OWNER_GID" ]] || { echo 'CU6979 owner identity mismatch; no changes made' >&2; exit 1; }
[[ -f $DB && ! -L $DB ]] || { echo 'Package database missing or unsafe' >&2; exit 1; }
echo 'CU6979 LAUNCHER INVENTORY: read-only; no settings, flags, units, files, or processes changed'
printf 'BUILD '; grep '^BUILD_ID=' /etc/os-release
printf 'ARCH '; uname -m
echo 'DOTNET RUNTIME'
readlink -f /usr/share/dotnet.tizen/netcoreapp 2>/dev/null || echo 'netcoreapp link unresolved'
echo 'FRAMEWORK ASSEMBLIES'
for name in Tizen.NUI.dll Tizen.NUI.Components.dll Tizen.Applications.Common.dll Tizen.System.dll Tizen.dll; do
 found=$(find /usr/share/dotnet.tizen /usr/share/dotnet -name "$name" 2>/dev/null | sort -u)
 if [[ -z $found ]]; then echo "FRAMEWORK_MISSING $name"; continue; fi
 while IFS= read -r f; do
  [[ -n $f ]] || continue
  printf 'FRAMEWORK_PATH %s size=' "$f"; stat -c '%s' "$f"; sha256sum "$f"
 done <<FRAMEWORK_FILES
$found
FRAMEWORK_FILES
done
echo 'PACKAGE_APP_INFO_SCHEMA'
sqlite3 -readonly "$DB" '.schema package_app_info' 2>/dev/null || echo 'APP_INFO_SCHEMA_UNAVAILABLE'
echo 'PACKAGE_INFO_SCHEMA'
sqlite3 -readonly "$DB" '.schema package_info' 2>/dev/null || echo 'PACKAGE_INFO_SCHEMA_UNAVAILABLE'
echo 'PACKAGE_INFO (tolerant extended select)'
sqlite3 -readonly -separator '|' "$DB" "SELECT package,package_type,package_system,package_removable,package_preload,package_update,root_path FROM package_info ORDER BY package;" 2>/dev/null || echo 'PACKAGE_INFO_EXTENDED_UNAVAILABLE'
echo 'PACKAGE_APP_INFO (app_id|app_disable|app_exec|component_type)'
sqlite3 -readonly -separator '|' "$DB" "SELECT app_id,app_disable,app_exec,component_type FROM package_app_info ORDER BY app_id;" 2>/dev/null || sqlite3 -readonly -separator '|' "$DB" "SELECT app_id,app_disable,app_exec FROM package_app_info ORDER BY app_id;" || echo 'APP_INFO_QUERY_FAILED'
echo 'FACTORY MANAGED-DLL CONTAINER CANDIDATES (/usr/apps exec ending in .dll)'
while IFS='|' read -r app disable exe; do
 [[ -n $exe ]] || continue
 case "$exe" in
  /usr/apps/*.dll)
   printf 'CANDIDATE app=%s disable=%s exe=%s\n' "$app" "$disable" "$exe"
   if [[ -f $exe && ! -L $exe ]]; then
    printf 'CANDIDATE_DLL '; stat -c '%n %u:%g %a %s' "$exe"
    chsmack "$exe" 2>/dev/null || true
    sha256sum "$exe"
    dir=$(dirname "$exe")
    printf 'CANDIDATE_BINDIR '; stat -c '%n %u:%g %a' "$dir"
    pkgroot=${exe#/usr/apps/}; pkgroot=/usr/apps/${pkgroot%%/*}
    printf 'CANDIDATE_PKGROOT '; stat -c '%n %u:%g %a' "$pkgroot" 2>/dev/null || true
    if [[ -f $pkgroot/author-signature.xml ]]; then echo 'CANDIDATE_AUTHOR_SIGNATURE present'; else echo 'CANDIDATE_AUTHOR_SIGNATURE absent'; fi
   else
    echo "CANDIDATE_DLL_MISSING_OR_LINK $exe"
   fi
   ;;
 esac
done < <(sqlite3 -readonly -separator '|' "$DB" "SELECT app_id,app_disable,app_exec FROM package_app_info ORDER BY app_id;")
echo 'CU6979 LAUNCHER INVENTORY COMPLETE'
"""


HOST_PROBE = r"""set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
EXPECTED_BUILD=@@BUILD@@
EXPECTED_ARCH=@@ARCH@@
EXPECTED_OWNER_UID=@@OWNER_UID@@
EXPECTED_OWNER_GID=@@OWNER_GID@@
DB=@@DB@@
APP=@@APP@@
[[ $(id -u) == 0 ]] || { echo 'UID 0 required' >&2; exit 1; }
grep -Fxq "BUILD_ID=$EXPECTED_BUILD" /etc/os-release || { echo 'CU6979 build mismatch; no changes made' >&2; exit 1; }
[[ $(uname -m) == "$EXPECTED_ARCH" ]] || { echo 'CU6979 architecture mismatch; no changes made' >&2; exit 1; }
[[ $(stat -c '%u:%g' /opt/usr/home/owner) == "$EXPECTED_OWNER_UID:$EXPECTED_OWNER_GID" ]] || { echo 'CU6979 owner identity mismatch; no changes made' >&2; exit 1; }
[[ -f $DB && ! -L $DB ]] || { echo 'Package database missing or unsafe' >&2; exit 1; }
echo "CU6979 HOST PROBE ($APP): read-only; no settings, flags, units, files, or processes changed"
echo 'APP_ROW (app_id|app_disable|app_exec|component_type|app_type|package)'
sqlite3 -readonly -separator '|' "$DB" "SELECT app_id,app_disable,app_exec,component_type,app_type,package FROM package_app_info WHERE app_id='$APP';" 2>/dev/null || sqlite3 -readonly -separator '|' "$DB" "SELECT app_id,app_disable,app_exec FROM package_app_info WHERE app_id='$APP';"
pkg=$(sqlite3 -readonly "$DB" "SELECT package FROM package_app_info WHERE app_id='$APP';" 2>/dev/null || true)
[[ -n $pkg ]] || pkg=$APP
echo "PACKAGE=$pkg"
echo 'ALL_APP_IDS_IN_PACKAGE (app_id|component_type|app_exec)'
sqlite3 -readonly -separator '|' "$DB" "SELECT app_id,component_type,app_exec FROM package_app_info WHERE package='$pkg' ORDER BY app_id;" 2>/dev/null || true
echo 'PACKAGE_ROW'
sqlite3 -readonly -separator '|' "$DB" "SELECT * FROM package_info WHERE package='$pkg';" 2>/dev/null || echo 'PACKAGE_ROW_UNAVAILABLE'
echo 'PRIVILEGES'
sqlite3 -readonly "$DB" "SELECT privilege FROM package_privilege_info WHERE package='$pkg' ORDER BY privilege;" 2>/dev/null || echo 'PRIV_TABLE_UNAVAILABLE'
echo 'MANIFEST XML'
for p in /usr/share/packages/$pkg.xml /opt/share/packages/$pkg.xml /opt/usr/share/packages/$pkg.xml; do
 if [[ -f $p && ! -L $p ]]; then echo "MANIFEST_PATH $p"; cat "$p"; fi
done
echo 'TIZEN_MANIFEST'
if [[ -f /usr/apps/$pkg/tizen-manifest.xml ]]; then echo "TIZEN_MANIFEST_PATH /usr/apps/$pkg/tizen-manifest.xml"; cat "/usr/apps/$pkg/tizen-manifest.xml"; else echo 'no tizen-manifest.xml'; fi
bindir=/usr/apps/$pkg/bin
echo "BIN DIRECTORY $bindir"
if [[ -d $bindir ]]; then
 for f in "$bindir"/*; do
  [[ -e $f ]] || continue
  if [[ -f $f && ! -L $f ]]; then stat -c '%n %u:%g %a %s' "$f"; chsmack "$f" 2>/dev/null || true; else printf 'NONREG '; stat -c '%n %F' "$f" 2>/dev/null || true; fi
 done
 echo 'RUNTIME CONFIG / DEPS'
 for f in "$bindir"/*.runtimeconfig.json "$bindir"/*.deps.json; do [[ -f $f ]] && { echo "FILE $f"; cat "$f"; }; done
 echo 'NATIVE IMAGE (AOT) CACHE'
 if [[ -d $bindir/.native_image ]]; then ls -la "$bindir/.native_image"; else echo 'NO_NATIVE_IMAGE_DIR'; fi
else
 echo "BINDIR_MISSING $bindir"
fi
echo 'MOUNT INFO (writability)'
findmnt -n -o TARGET,SOURCE,FSTYPE,OPTIONS -T "/usr/apps/$pkg" 2>/dev/null || echo 'FINDMNT_PKG_UNAVAILABLE'
findmnt -n -o TARGET,SOURCE,FSTYPE,OPTIONS -T /usr 2>/dev/null || echo 'FINDMNT_USR_UNAVAILABLE'
awk '$2=="/" || $2=="/usr" || $2=="/opt" || $2=="/opt/usr" {print "PROC_MOUNT", $2, $1, $3, $4}' /proc/mounts 2>/dev/null || true
echo 'CU6979 HOST PROBE COMPLETE'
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


FRAMEWORK_ASSEMBLIES = (
    "Tizen.NUI.dll",
    "Tizen.NUI.Components.dll",
    "Tizen.Applications.Common.dll",
    "Tizen.System.dll",
    "Tizen.dll",
)
FRAMEWORK_STAGE_DIR = "/home/owner/share/tmp/sdk_tools/cu6979-framework"


def _cu6979_guards() -> str:
    return (
        "set -euo pipefail\n"
        "export PATH=/usr/sbin:/usr/bin:/sbin:/bin\n"
        "[[ $(id -u) == 0 ]] || { echo 'UID 0 required' >&2; exit 1; }\n"
        f"grep -Fxq 'BUILD_ID={BUILD}' /etc/os-release || {{ echo 'CU6979 build mismatch; no changes made' >&2; exit 1; }}\n"
        f"[[ $(uname -m) == {ARCH} ]] || {{ echo 'CU6979 architecture mismatch; no changes made' >&2; exit 1; }}\n"
        f"[[ $(stat -c '%u:%g' /opt/usr/home/owner) == {OWNER_UID}:{OWNER_GID} ]] || {{ echo 'CU6979 owner identity mismatch; no changes made' >&2; exit 1; }}\n"
    )


LAUNCHER_HOST_APP = "com.samsung.tv.demo-player"
LAUNCHER_BIN = "/usr/apps/com.samsung.tv.demo-player/bin"
LAUNCHER_DLL = LAUNCHER_BIN + "/DemoPlayer.dll"
LAUNCHER_RCFG = LAUNCHER_BIN + "/DemoPlayer.runtimeconfig.json"
LAUNCHER_OPT = "/opt/usr/share/quiet-tizen"
LAUNCHER_JOURNAL = "/opt/usr/share/quiet-tizen-cu6979/launcher-01"


def render_launcher_install(operation: str, tgz_remote: str | None) -> str:
    if operation not in {"apply", "restore", "status"}:
        raise ValueError("cu6979-launcher-install operation must be apply, restore or status")
    guards = _cu6979_guards()
    head = (
        f"BIN={LAUNCHER_BIN}\n"
        f"DLL={LAUNCHER_DLL}\n"
        f"RCFG={LAUNCHER_RCFG}\n"
        f"OPT={LAUNCHER_OPT}\n"
        f"JRN={LAUNCHER_JOURNAL}\n"
        "NS='nsenter --mount=/proc/1/ns/mnt'\n"
    )
    if operation == "status":
        return guards + head + (
            "echo 'CU6979 LAUNCHER STATUS (read-only)'\n"
            'if [[ -f $JRN/original-DemoPlayer.dll ]]; then echo "JOURNAL present"; cat $JRN/original-DemoPlayer.dll.sha256 2>/dev/null; else echo JOURNAL absent; fi\n'
            'if $NS mountpoint -q "$DLL"; then echo OVERLAY_ACTIVE; else echo OVERLAY_INACTIVE; fi\n'
            'printf \'ACTIVE_DLL_SHA \'; sha256sum "$DLL" | awk \'{print $1}\'\n'
            "echo 'CU6979 LAUNCHER STATUS COMPLETE'\n"
        )
    if operation == "restore":
        return guards + head + (
            'if [[ ! -f $JRN/original-DemoPlayer.dll ]]; then echo \'no launcher journal; nothing to restore\' >&2; exit 1; fi\n'
            # Terminate the running instance so mounts are not held open.
            'for p in /proc/[0-9]*; do if grep -aq DemoPlayer.dll "$p/cmdline" 2>/dev/null; then kill "${p#/proc/}" 2>/dev/null || true; fi; done || true\n'
            'sleep 1\n'
            # Unmount ALL stacked overlay layers in PID 1 namespace (lazy fallback).
            "$NS /bin/sh <<'UMNT'\n"
            'D=/usr/apps/com.samsung.tv.demo-player/bin/DemoPlayer.dll\n'
            'C=/usr/apps/com.samsung.tv.demo-player/bin/DemoPlayer.runtimeconfig.json\n'
            'for T in "$C" "$D"; do i=0; while [ $i -lt 16 ]; do if umount "$T" 2>/dev/null || umount -l "$T" 2>/dev/null; then i=$((i+1)); else break; fi; done; done\n'
            'UMNT\n'
            # Remove our rw payload; the factory file under /usr was never modified.
            'if [[ -d $OPT && ! -L $OPT ]]; then rm -rf "$OPT"; echo "REMOVED $OPT"; fi\n'
            # Verify the factory file is back to its recorded original.
            'want=$(cat $JRN/original-DemoPlayer.dll.sha256 2>/dev/null)\n'
            'have=$($NS sha256sum "$DLL" | awk \'{print $1}\')\n'
            'if [[ -n $want && $want == $have ]]; then echo RESTORE_VERIFIED; else echo "RESTORE_DRIFT want=$want have=$have" >&2; exit 1; fi\n'
            "echo 'CU6979 LAUNCHER RESTORE COMPLETE'\n"
        )
    # apply
    if not tgz_remote:
        raise ValueError("apply requires a staged payload tarball path")
    return guards + head + (
        f"TGZ={tgz_remote}\n"
        '[[ -f $DLL && ! -L $DLL ]] || { echo \'factory DemoPlayer.dll missing/unsafe\' >&2; exit 1; }\n'
        '[[ -f $TGZ ]] || { echo \'payload tarball missing\' >&2; exit 1; }\n'
        # Back up the factory entry assembly once; never overwrite an existing original.
        'mkdir -p "$JRN"\n'
        'if [[ ! -f $JRN/original-DemoPlayer.dll ]]; then\n'
        '  cp -p "$DLL" "$JRN/original-DemoPlayer.dll"\n'
        '  sha256sum "$DLL" | awk \'{print $1}\' > "$JRN/original-DemoPlayer.dll.sha256"\n'
        '  chsmack "$DLL" > "$JRN/original-DemoPlayer.dll.smack" 2>/dev/null || true\n'
        '  [[ -f $RCFG ]] && cp -p "$RCFG" "$JRN/original-DemoPlayer.runtimeconfig.json" || true\n'
        '  echo "BACKUP_SAVED $JRN"\n'
        'else echo "BACKUP_EXISTS $JRN (kept)"; fi\n'
        # Terminate any running instance so the fresh DLL/assets load on relaunch
        # (app_launcher -s only foregrounds an already-running process).
        'for p in /proc/[0-9]*; do if grep -aq DemoPlayer.dll "$p/cmdline" 2>/dev/null; then kill "${p#/proc/}" 2>/dev/null || true; fi; done || true\n'
        'sleep 1\n'
        # Detach any existing overlay (all stacked layers) in PID 1 ns BEFORE removing
        # /opt, so a live bind-mount source is never deleted out from under a mount.
        "$NS /bin/sh <<'UMNT'\n"
        'D=/usr/apps/com.samsung.tv.demo-player/bin/DemoPlayer.dll\n'
        'C=/usr/apps/com.samsung.tv.demo-player/bin/DemoPlayer.runtimeconfig.json\n'
        'for T in "$C" "$D"; do i=0; while [ $i -lt 16 ]; do if umount "$T" 2>/dev/null || umount -l "$T" 2>/dev/null; then i=$((i+1)); else break; fi; done; done\n'
        'UMNT\n'
        # Stage payload on the read-write /opt partition.
        'rm -rf "$OPT"; mkdir -p "$OPT"\n'
        'tar -xzf "$TGZ" -C "$OPT"\n'
        '[[ -f $OPT/DemoPlayer.dll ]] || { echo \'payload missing DemoPlayer.dll\' >&2; exit 1; }\n'
        '[[ -d $OPT/quiet-home ]] || { echo \'payload missing quiet-home assets\' >&2; exit 1; }\n'
        # Floor SMACK label (matches the factory "_" dll) so the app can read our files.
        'find "$OPT" -exec chsmack -a \'_\' {} + 2>/dev/null || true\n'
        'chmod -R a+rX "$OPT"\n'
        # Bind-mount the overlay in PID 1 mount namespace, piping into the signed
        # /bin/sh via stdin (executable-protection blocks running an unsigned file).
        "$NS /bin/sh <<'MNT'\n"
        'D=/usr/apps/com.samsung.tv.demo-player/bin/DemoPlayer.dll\n'
        'C=/usr/apps/com.samsung.tv.demo-player/bin/DemoPlayer.runtimeconfig.json\n'
        'O=/opt/usr/share/quiet-tizen\n'
        'mountpoint -q "$D" && umount "$D" 2>/dev/null\n'
        'mount --bind "$O/DemoPlayer.dll" "$D" || exit 1\n'
        'if [ -f "$O/DemoPlayer.runtimeconfig.json" ] && [ -f "$C" ]; then mountpoint -q "$C" && umount "$C" 2>/dev/null; mount --bind "$O/DemoPlayer.runtimeconfig.json" "$C" || exit 1; fi\n'
        'mountpoint -q "$D" && echo MOUNT_DLL_OK || { echo MOUNT_DLL_FAIL; exit 1; }\n'
        'MNT\n'
        '$NS mountpoint -q "$DLL" || { echo \'bind mount not visible in PID1 ns\' >&2; exit 1; }\n'
        "printf 'ACTIVE_DLL_SHA '; $NS sha256sum \"$DLL\" | awk '{print $1}'\n"
        # Kill any instance that is running the OLD dll (the app framework may have
        # auto-relaunched it, since it is Home) AFTER the fresh overlay is mounted,
        # so the relaunch below loads the new build/assets.
        'for p in /proc/[0-9]*; do if grep -aq DemoPlayer.dll "$p/cmdline" 2>/dev/null; then kill "${p#/proc/}" 2>/dev/null || true; fi; done || true\n'
        'sleep 2\n'
        # Launch for visual verification; does not change Home/startup.
        'app_launcher -s com.samsung.tv.demo-player >/dev/null 2>&1 || launch_app com.samsung.tv.demo-player >/dev/null 2>&1 || true\n'
        "echo 'CU6979 LAUNCHER INSTALL APPLY COMPLETE (Home unchanged; current-boot bind mount)'\n"
    )


HOME_JOURNAL = "/opt/usr/share/quiet-tizen-cu6979/home-01"
HOME_STR_KEYS = (
    "db/appfw/home_appid",
    "db/appfw/startup_appid",
    "db/appfw/booting_appid_backup",
    "db/first_screen/type",
)
HOME_AUTOSTART_KEY = "db/menu/smart_hub/ontvsetting/auto_start"


def _probe_embed(probe_dir: Path) -> list[str]:
    probe_dir = Path(probe_dir)
    lines = []
    for name in ("Probe.dll", "Probe.runtimeconfig.json"):
        path = probe_dir / name
        if not path.is_file() or path.is_symlink():
            raise ValueError(f"missing probe asset {path}")
        data = path.read_bytes()
        enc = base64.b64encode(data).decode()
        dg = hashlib.sha256(data).hexdigest()
        lines.append(f'printf %s {enc} | base64 -d > "$stage/{name}"')
        lines.append(
            f'[[ $(sha256sum "$stage/{name}" | cut -d " " -f 1) == {dg} ]] '
            f'|| {{ echo "probe asset hash mismatch: {name}" >&2; exit 1; }}'
        )
    return lines


def render_home_assign(operation: str, app_id: str | None, probe_dir: Path) -> str:
    if operation not in {"apply", "restore", "status", "repair-journal"}:
        raise ValueError("cu6979-home-assign operation must be apply, restore, status or repair-journal")
    keys = " ".join(HOME_STR_KEYS)
    setup = [
        _cu6979_guards().rstrip("\n"),
        f"JRN={HOME_JOURNAL}",
        'stage=$(mktemp -d /tmp/samshush-cu6979-home.XXXXXX)',
        "trap 'rm -rf -- \"$stage\"' EXIT",
        *_probe_embed(probe_dir),
        'VGET() { vconftool get "$1" 2>/dev/null | sed -n "1{s/[^=]*= *//; s/ *(type.*//; p;}"; }',
        'MAINOP_GET() { /usr/bin/dotnet "$stage/Probe.dll" | sed -n "s/^home_result=[0-9]* home=//p" | head -1; }',
    ]
    if operation == "repair-journal":
        return "\n".join(setup + [
            'mkdir -p "$JRN"',
            '{ printf "MAINOP=com.samsung.tv.csfs\\n"; printf "HOME_APPID=com.samsung.tv.csfs\\n";'
            ' printf "STARTUP_APPID=com.samsung.tv.csfs\\n"; printf "BOOTING_APPID_BACKUP=com.samsung.tv.csfs\\n";'
            ' printf "FIRST_SCREEN_TYPE=com.samsung.tv.csfs\\n"; printf "AUTOSTART=1\\n"; } > "$JRN/original.env"',
            'echo HOME_JOURNAL_REPAIRED; cat "$JRN/original.env"',
            "echo 'CU6979 HOME REPAIR-JOURNAL COMPLETE'",
        ]) + "\n"
    show = (
        'echo CURRENT:; printf "  mainop=%s\\n" "$(MAINOP_GET)"; '
        f'for k in {keys} {HOME_AUTOSTART_KEY}; do printf "  %s=%s\\n" "$k" "$(VGET "$k")"; done'
    )
    if operation == "status":
        return "\n".join(setup + [
            "echo 'CU6979 HOME STATUS (read-only)'",
            show,
            'if [[ -f $JRN/original.env ]]; then echo JOURNAL_PRESENT; cat "$JRN/original.env"; else echo JOURNAL_ABSENT; fi',
            "echo 'CU6979 HOME STATUS COMPLETE'",
        ]) + "\n"
    if operation == "apply":
        if not app_id or not all(c.isalnum() or c in "._-" for c in app_id):
            raise ValueError("cu6979-home-assign apply requires a valid --app-id")
        return "\n".join(setup + [
            f'APP={app_id}',
            'reg=$(sqlite3 -readonly /opt/dbspace/.pkgmgr_parser.db "SELECT count(*) FROM package_app_info WHERE app_id=\'$APP\' AND app_disable=\'false\';")',
            '[[ $reg == 1 ]] || { echo "target app not registered/enabled: $APP" >&2; exit 1; }',
            'mkdir -p "$JRN"',
            # Journal the live originals once, as shell-safe variables; never overwrite.
            'if [[ ! -f $JRN/original.env ]]; then',
            '  { printf "MAINOP=%s\\n" "$(MAINOP_GET)";',
            '    printf "HOME_APPID=%s\\n" "$(VGET db/appfw/home_appid)";',
            '    printf "STARTUP_APPID=%s\\n" "$(VGET db/appfw/startup_appid)";',
            '    printf "BOOTING_APPID_BACKUP=%s\\n" "$(VGET db/appfw/booting_appid_backup)";',
            '    printf "FIRST_SCREEN_TYPE=%s\\n" "$(VGET db/first_screen/type)";',
            f'    printf "AUTOSTART=%s\\n" "$(VGET {HOME_AUTOSTART_KEY})"; }} > "$JRN/original.env"',
            '  echo HOME_JOURNAL_SAVED; cat "$JRN/original.env"',
            'else echo "HOME_JOURNAL_EXISTS (kept)"; fi',
            # Set the main-operation handler, then the vconf Home selectors.
            '/usr/bin/dotnet "$stage/Probe.dll" set-home "$APP"',
            f'for k in {keys}; do vconftool set -f -t string "$k" "$APP" || {{ echo "set failed: $k" >&2; exit 1; }}; done',
            f'vconftool set -f -t int {HOME_AUTOSTART_KEY} 1 || true',
            show,
            "echo 'CU6979 HOME ASSIGN APPLY COMPLETE'",
        ]) + "\n"
    # restore
    return "\n".join(setup + [
        '[[ -f $JRN/original.env ]] || { echo "no home journal; nothing to restore" >&2; exit 1; }',
        '. "$JRN/original.env"',
        '[[ -n ${MAINOP:-} ]] && /usr/bin/dotnet "$stage/Probe.dll" set-home "$MAINOP" || true',
        'vconftool set -f -t string db/appfw/home_appid "${HOME_APPID:-}"',
        'vconftool set -f -t string db/appfw/startup_appid "${STARTUP_APPID:-}"',
        'vconftool set -f -t string db/appfw/booting_appid_backup "${BOOTING_APPID_BACKUP:-}"',
        'vconftool set -f -t string db/first_screen/type "${FIRST_SCREEN_TYPE:-}"',
        f'[[ -n ${{AUTOSTART:-}} ]] && vconftool set -f -t int {HOME_AUTOSTART_KEY} "$AUTOSTART" || true',
        show,
        "echo 'CU6979 HOME RESTORE COMPLETE'",
    ]) + "\n"


HOMEKEY_DB = "/opt/dbspace/.app-context.db"
HOMEKEY_JOURNAL = "/opt/usr/share/quiet-tizen-cu6979/homekey-01"
HOMEKEY_OWNER = "com.samsung.tv.csfs"
HOMEKEY_ORIG_TARGET = "package:com.samsung.tv.csfs"
HOMEKEY_ORIG_ARGS = "entry_point:androidmenu_key __NO_RAISE_WINDOW:enable"


def render_homekey(operation: str, key: str, target_app: str | None, apply_args: str = "") -> str:
    if operation not in {"apply", "restore", "status"}:
        raise ValueError("cu6979-homekey operation must be apply, restore or status")
    if not key or not all(c.isalnum() or c in "._-" for c in key):
        raise ValueError("invalid --key")
    if apply_args and not all(c.isalnum() or c in "._:- " for c in apply_args):
        raise ValueError("invalid --args")
    guards = _cu6979_guards()
    head = (
        f"DB={HOMEKEY_DB}\nJRN={HOMEKEY_JOURNAL}\nKEY={key}\nOWNER={HOMEKEY_OWNER}\n"
        "[[ -f $DB && ! -L $DB ]] || { echo 'app-context db missing or unsafe' >&2; exit 1; }\n"
        'Q() { sqlite3 -readonly "$DB" "SELECT target_selector FROM key_filter WHERE appid=\'$OWNER\' AND key=\'$KEY\';"; }\n'
    )
    notify = 'vconftool set -f -t int memory/appfw/app_context_db_change "$(date +%s)" 2>/dev/null || true\n'
    if operation == "status":
        return guards + head + (
            'echo "CURRENT_TARGET: $(Q)"\n'
            'if [[ -f $JRN/original.txt ]]; then echo "JOURNAL: $(cat $JRN/original.txt)"; else echo JOURNAL_ABSENT; fi\n'
            "echo 'CU6979 HOMEKEY STATUS COMPLETE'\n"
        )
    if operation == "apply":
        if not target_app or not all(c.isalnum() or c in "._-" for c in target_app):
            raise ValueError("cu6979-homekey apply requires a valid --target")
        return guards + head + (
            f"APP={target_app}\n"
            'cur=$(Q)\n'
            f'[[ $cur == "{HOMEKEY_ORIG_TARGET}" || $cur == "package:$APP" || -f "$JRN/original.txt" ]] || {{ echo "unexpected current Home-key target: $cur (refusing)" >&2; exit 1; }}\n'
            'mkdir -p "$JRN"\n'
            f'[[ -f $JRN/original.txt ]] || printf "%s" "$cur" > "$JRN/original.txt"\n'
            # Point the row at our app AND clear the csfs-specific args (notably
            # __NO_RAISE_WINDOW:enable, which stops our window being raised on Home).
            f"APPLYARGS='{apply_args}'\n"
            'sqlite3 -bail "$DB" "BEGIN IMMEDIATE; UPDATE key_filter SET target_selector=\'package:$APP\', args=\'$APPLYARGS\' '
            'WHERE appid=\'$OWNER\' AND key=\'$KEY\' AND target_selector=\'$cur\'; COMMIT;" '
            '|| { echo "key_filter update failed" >&2; exit 1; }\n'
            'new=$(Q); echo "NEW_TARGET: $new"\n'
            'newargs=$(sqlite3 -readonly "$DB" "SELECT args FROM key_filter WHERE appid=\'$OWNER\' AND key=\'$KEY\';"); echo "NEW_ARGS: [$newargs]"\n'
            f'[[ $new == "package:$APP" ]] || {{ echo "readback mismatch: $new" >&2; exit 1; }}\n'
            + notify +
            "echo 'CU6979 HOMEKEY APPLY COMPLETE'\n"
        )
    # restore
    return guards + head + (
        '[[ -f $JRN/original.txt ]] || { echo "no homekey journal; nothing to restore" >&2; exit 1; }\n'
        'orig=$(cat "$JRN/original.txt")\n'
        '[[ -n $orig ]] || { echo "empty homekey journal" >&2; exit 1; }\n'
        'cur=$(Q)\n'
        'sqlite3 -bail "$DB" "BEGIN IMMEDIATE; UPDATE key_filter SET target_selector=\'$orig\', args=\'' + HOMEKEY_ORIG_ARGS + '\' '
        'WHERE appid=\'$OWNER\' AND key=\'$KEY\' AND target_selector=\'$cur\'; COMMIT;" '
        '|| { echo "key_filter restore failed" >&2; exit 1; }\n'
        'echo "RESTORED_TARGET: $(Q)"\n'
        + notify +
        "echo 'CU6979 HOMEKEY RESTORE COMPLETE'\n"
    )


def render_persist_audit() -> str:
    return _cu6979_guards() + (
        "echo 'SYSTEMD UNIT SEARCH PATH'\n"
        "systemctl show -p UnitPath 2>&1 | tr ' ' '\\n' | sed 's/^UnitPath=//' | grep -E '^/' || true\n"
        "echo 'MOUNTS'\n"
        'awk \'$2=="/"||$2=="/usr"||$2=="/etc"||$2=="/opt"||$2=="/var"{print "MOUNT",$2,$1,$4}\' /proc/mounts\n'
        "echo 'UNIT DIR WRITABILITY'\n"
        'for d in /etc/systemd/system /usr/lib/systemd/system /opt/etc/systemd/system /var/lib/systemd /etc/systemd/system/starter.target.wants /etc/systemd/system/multi-user.target.wants; do '
        'if [ -e "$d" ]; then printf "DIR %s " "$d"; stat -c "%A %u:%g" "$d"; else echo "ABSENT $d"; fi; done\n'
        'echo "ETC MOUNT"; findmnt -T /etc 2>/dev/null || echo none\n'
        "echo 'TEST WRITE /etc/systemd/system'\n"
        'if ( : > /etc/systemd/system/.cu6979-wtest 2>/dev/null ); then echo "ETC_SYSTEMD_WRITABLE yes"; rm -f /etc/systemd/system/.cu6979-wtest; else echo "ETC_SYSTEMD_WRITABLE no"; fi\n'
        "echo 'GENERATORS'\n"
        'ls -1 /usr/lib/systemd/system-generators 2>/dev/null | head; ls -1 /etc/systemd/system-generators 2>/dev/null | head\n'
        "echo 'UNITS WITH /opt ExecStart (writable-script leverage)'\n"
        "grep -rlE 'ExecStart=.*/opt/' /usr/lib/systemd/system /etc/systemd/system 2>/dev/null | head\n"
        "echo 'STARTER TARGET WANTS'\n"
        'ls -1 /usr/lib/systemd/system/starter.target.wants 2>/dev/null | head -40\n'
        "echo 'CU6979 PERSIST AUDIT COMPLETE'\n"
    )


def render_aot_probe() -> str:
    return _cu6979_guards() + (
        "echo 'DOTNET/AOT TOOLS in /usr/bin'\n"
        "ls -1 /usr/bin 2>/dev/null | grep -iE 'dotnet|nitool|crossgen|r2r|aot' || echo none\n"
        "echo 'dotnettool present?'\n"
        "[ -x /usr/bin/dotnettool ] && echo yes || echo no\n"
        "echo 'FACTORY NATIVE IMAGE (SelfDiagnosis moved-aside)'\n"
        "ls -la /opt/usr/apps/com.samsung.SelfDiagnosis/bin/.native_image.quiet-disabled 2>/dev/null || echo none\n"
        "echo 'REFERENCE AOT (aov-dashboard .native_image)'\n"
        "ls -la /opt/usr/apps/com.samsung.tv.aov-dashboard/bin/.native_image 2>/dev/null | head || echo none\n"
        "echo 'SELFDIAG MANIFEST'\n"
        "for p in /usr/share/packages/com.samsung.SelfDiagnosis.xml /opt/share/packages/com.samsung.SelfDiagnosis.xml; do if [ -f \"$p\" ]; then echo \"PATH $p\"; cat \"$p\"; fi; done\n"
        "echo 'DEMO-PLAYER MANIFEST ui-application'\n"
        "for p in /usr/share/packages/com.samsung.tv.demo-player.xml; do if [ -f \"$p\" ]; then cat \"$p\"; fi; done\n"
        "echo 'CU6979 AOT PROBE COMPLETE'\n"
    )


def render_aot_generate() -> str:
    return _cu6979_guards() + (
        "BIN=/opt/usr/apps/com.samsung.SelfDiagnosis/bin\n"
        'setcap cap_mac_admin,cap_mac_override,cap_setgid,cap_setpcap,cap_setuid,cap_sys_chroot,cap_sys_ptrace,cap_sys_nice,cap_sys_admin=ei /usr/bin/dotnet-launcher 2>/dev/null || true\n'
        'rm -rf "$BIN/.native_image" 2>/dev/null || true\n'
        'kill $(pgrep -f SelfDiagnosis.dll) 2>/dev/null || true; sleep 1\n'
        ': > /var/tmp/qh_ni.log\n'
        # crossgen takes minutes; run it detached in PID1 ns so it survives the root session.
        "setsid nsenter --mount=/proc/1/ns/mnt /bin/sh -c 'export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1; export MIC_CROSSGEN2_ENABLED=1; cd /opt/usr/apps/com.samsung.SelfDiagnosis/bin; echo START_NI_DLL >> /var/tmp/qh_ni.log; /usr/bin/dotnettool --ni-dll /opt/usr/apps/com.samsung.SelfDiagnosis/bin/SelfDiagnosis.dll >> /var/tmp/qh_ni.log 2>&1; echo \"QH_NI_DONE rc=$?\" >> /var/tmp/qh_ni.log' </dev/null >/dev/null 2>&1 &\n"
        'sleep 3\n'
        "echo 'NI generation started in background (poll with cu6979-aot-status)'\n"
        'tail -5 /var/tmp/qh_ni.log 2>/dev/null || true\n'
        "echo 'CU6979 AOT GENERATE COMPLETE'\n"
    )


def render_homelog() -> str:
    # Read-only: tail any saved Home-press dlog capture.
    # NOTE: the original body of this diagnostic was not preserved -- this slot was
    # reused transiently as a command vehicle during an unrelated 2026-12-12 session.
    # This is a minimal read-only reconstruction; reimplement the capture if needed.
    s = _cu6979_guards()
    s += "echo '[cu6979-homelog] read-only reconstructed stub; original capture body not preserved'\n"
    s += "for f in /tmp/cu6979-home*.dlog /opt/usr/home/owner/share/cu6979-home*.log; do [ -f \"$f\" ] && { echo \"== $f ==\"; tail -n 200 \"$f\"; }; done 2>/dev/null || true\n"
    s += "echo 'CU6979 HOMELOG COMPLETE'\n"
    return s


def render_dlogcap(pkg_id: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    s = _cu6979_guards()
    s += 'dlogutil -c 2>/dev/null || true\n'
    s += f'app_launcher -s {safe} 2>&1 | head -1 || true\n'
    s += 'sleep 6\n'
    s += 'echo "=== crash dirs ==="; for d in /opt/usr/share/crash/dump /var/log/dump /opt/usr/data/crash /opt/share/crash /var/crash; do [ -d "$d" ] && { echo "DIR $d"; ls -t "$d" | head -3; }; done; true\n'
    s += 'echo "=== dlog (all, tail) ==="; dlogutil -d 2>/dev/null | tail -60 || true\n'
    s += "echo 'CU6979 DLOGCAP COMPLETE'\n"
    return s


def render_ni_uninstall(pkg_id: str, exec_name: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    ex = "".join(c for c in exec_name if c.isalnum() or c in ".-_")
    BIN = f"/opt/usr/apps/{safe}/bin"
    JRN = "/opt/usr/share/quiet-tizen-cu6979/ni-install"
    s = _cu6979_guards()
    s += f'app_launcher -t {safe} 2>/dev/null || true\n'
    s += f'rm -rf "{BIN}/.native_image"\n'
    s += f'[[ -f "{JRN}/{ex}.dll.orig" ]] && cp -a "{JRN}/{ex}.dll.orig" "{BIN}/{ex}.dll" && echo "restored IL dll" || echo "no backup to restore"\n'
    s += f'echo "DLL_SHA $(sha256sum {BIN}/{ex}.dll | cut -d\\  -f1)"\n'
    s += f'ls -la "{BIN}" | head\n'
    s += f'app_launcher -s {safe} 2>&1 | head -1 || true\n'
    s += 'sleep 5\n'
    s += f'echo "=== running? ==="; app_launcher -r 2>/dev/null | grep -i {safe} || echo "NOT running"\n'
    s += 'echo "=== QH state ==="; tail -3 /tmp/quiet-home-state.txt 2>/dev/null || echo "no state file"\n'
    s += "echo 'CU6979 NI UNINSTALL COMPLETE'\n"
    return s


def render_maps(pkg_id: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    s = _cu6979_guards()
    s += f'P=$(ps aux 2>/dev/null | grep "{safe}/bin/CinemaGraphApp.dll" | grep -v grep | grep -v archive | awk "{{print \\$2}}" | head -1); echo "PID=$P"\n'
    s += 'if [ -n "$P" ]; then\n'
    s += '  echo "=== native_image mapped? ==="; grep -i "native_image" /proc/$P/maps 2>/dev/null | head -3 || echo "NI NOT mapped"\n'
    s += '  echo "=== IL dll mapped? ==="; grep -iE "bin/CinemaGraphApp.dll" /proc/$P/maps 2>/dev/null | head -3 || echo "IL not in maps"\n'
    s += '  echo "=== any .ni.dll mapped ==="; grep -i "\\.ni\\.dll" /proc/$P/maps 2>/dev/null | sed "s#.*/##" | sort -u | head\n'
    s += 'else echo "no live process"; fi\n'
    s += "echo 'CU6979 MAPS COMPLETE'\n"
    return s


def render_overlay_home(app_id: str) -> str:
    safe = "".join(c for c in app_id if c.isalnum() or c in ".-_")
    s = _cu6979_guards()
    s += 'echo "BEFORE overlay_home_appid=$(vconftool get -f db/appfw/overlay_home_appid 2>/dev/null | sed -n \'s/.*value = //p\')"\n'
    s += 'vconftool set -f -t string db/appfw/overlay_home_appid "%s" 2>&1 | head -1 || true\n' % safe
    s += 'echo "AFTER overlay_home_appid=$(vconftool get -f db/appfw/overlay_home_appid 2>/dev/null | sed -n \'s/.*value = //p\')"\n'
    s += "echo 'CU6979 OVERLAY HOME COMPLETE'\n"
    return s


APPPRELOAD_JRN = "/opt/usr/share/quiet-tizen-cu6979/app-preload-01"


def render_app_preload(operation: str, app_id: str) -> str:
    if operation not in {"apply", "restore", "status"}:
        raise ValueError("app-preload op must be apply/restore/status")
    safe = "".join(c for c in app_id if c.isalnum() or c in ".-_")
    DB = "/opt/dbspace/.pkgmgr_parser.db"
    JRN = APPPRELOAD_JRN
    s = _cu6979_guards()
    s += f'DB={DB}\nJRN={JRN}\nAPP={safe}\n'
    s += '[[ -f $DB && ! -L $DB ]] || { echo "parser db missing/unsafe" >&2; exit 1; }\n'
    s += 'Q(){ sqlite3 -readonly "$DB" "SELECT app_preload FROM package_app_info WHERE app_id=\'$APP\';"; }\n'
    if operation == "status":
        s += 'echo "app_preload=$(Q)"\n'
        s += '[[ -f $JRN/original.txt ]] && echo "JOURNAL=$(cat $JRN/original.txt)" || echo JOURNAL_ABSENT\n'
        s += "echo 'CU6979 APP-PRELOAD STATUS COMPLETE'\n"
        return s
    if operation == "apply":
        s += 'cur=$(Q); echo "BEFORE app_preload=$cur"\n'
        s += '[[ $cur == true || $cur == false ]] || { echo "unexpected app_preload: $cur" >&2; exit 1; }\n'
        s += 'mkdir -p "$JRN"; [[ -f $JRN/original.txt ]] || printf "%s" "$cur" > "$JRN/original.txt"\n'
        s += 'sqlite3 -bail "$DB" "BEGIN IMMEDIATE; UPDATE package_app_info SET app_preload=\'true\' WHERE app_id=\'$APP\'; COMMIT;" || { echo "update failed" >&2; exit 1; }\n'
        s += 'echo "AFTER app_preload=$(Q)"\n'
        s += "echo 'CU6979 APP-PRELOAD APPLY COMPLETE'\n"
        return s
    s += '[[ -f $JRN/original.txt ]] || { echo "no journal" >&2; exit 1; }\n'
    s += 'orig=$(cat $JRN/original.txt)\n'
    s += 'sqlite3 -bail "$DB" "BEGIN IMMEDIATE; UPDATE package_app_info SET app_preload=\'$orig\' WHERE app_id=\'$APP\'; COMMIT;" || { echo "restore failed" >&2; exit 1; }\n'
    s += 'echo "RESTORED app_preload=$(Q)"\n'
    s += "echo 'CU6979 APP-PRELOAD RESTORE COMPLETE'\n"
    return s


def render_cleanframe_probe() -> str:
    s = _cu6979_guards()
    s += "echo '=== supported aux hints (QH dump) ==='\n"
    s += "cat /opt/usr/home/owner/data/quiet-home-auxhints.txt 2>/dev/null || echo 'NO DUMP FILE'\n"
    s += "echo 'CU6979 CLEANFRAME PROBE COMPLETE'\n"
    return s


def render_qhps(pkg_id: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    s = _cu6979_guards()
    # Read-only: no launch, no sleep. Show pid/uptime/state for the host's process.
    s += 'echo "=== ps for %s (pid etimes stat) ==="\n' % safe
    s += 'ps -eo pid,ppid,etimes,stat,args 2>/dev/null | grep -F "/opt/usr/apps/%s/bin/" | grep -v grep || echo "NOT RUNNING"\n' % safe
    s += 'echo "=== amd running list (R=running F=frozen/suspended) ==="\n'
    s += 'amd_session_agent --list 2>/dev/null | grep -iE "%s|SelfDiag" || app_launcher -r 2>/dev/null | grep -iE "%s|SelfDiag" || echo "no list"\n' % (safe, safe)
    s += "echo 'CU6979 QHPS COMPLETE'\n"
    return s


def render_runstate(pkg_id: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    s = _cu6979_guards()
    s += f'app_launcher -s {safe} 2>&1 | head -1 || true\n'
    s += 'sleep 50\n'
    s += 'echo "=== app_launcher -r raw ==="; app_launcher -r 2>&1 | head -40 || true\n'
    s += 'echo "=== ps dotnet/cinema ==="; ps aux 2>/dev/null | grep -iE "cinema|dotnet|quiet" | grep -v grep || echo "no matching proc"\n'
    s += f'echo "=== dll label ==="; chsmack /opt/usr/apps/{safe}/bin/CinemaGraphApp.dll 2>/dev/null || true\n'
    s += "echo 'CU6979 RUNSTATE COMPLETE'\n"
    return s


def render_timed_launch(pkg_id: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    s = _cu6979_guards()
    s += f'app_launcher -t {safe} 2>/dev/null || true\n'
    s += 'sleep 2\n'
    s += 'rm -f /tmp/quiet-home-state.txt\n'
    s += 'T0=$(date +%s)\n'
    s += f'app_launcher -s {safe} 2>&1 | head -1 || true\n'
    s += 'ELAPSED=""\n'
    s += f'for i in $(seq 1 85); do\n'
    s += f'  if app_launcher -r 2>/dev/null | grep -qi {safe}; then ELAPSED=$(( $(date +%s) - T0 )); break; fi\n'
    s += '  sleep 1\n'
    s += 'done\n'
    s += 'if [ -n "$ELAPSED" ]; then echo "QH_STARTED_IN ${ELAPSED}s"; else echo "QH_DID_NOT_START within 85s"; fi\n'
    s += 'tail -2 /tmp/quiet-home-state.txt 2>/dev/null || true\n'
    s += "echo 'CU6979 TIMED LAUNCH COMPLETE'\n"
    return s


def render_crashprobe(pkg_id: str, exec_name: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    ex = "".join(c for c in exec_name if c.isalnum() or c in ".-_")
    s = _cu6979_guards()
    s += f'echo "=== launch now ==="; app_launcher -s {safe} 2>&1 | head -3 || true\n'
    s += 'sleep 4\n'
    s += f'echo "=== running? ==="; app_launcher -r 2>/dev/null | grep -i {safe} || echo "NOT in running list"\n'
    s += 'echo "=== QH state file ==="; tail -5 /tmp/quiet-home-state.txt 2>/dev/null || echo "no state file"\n'
    s += 'echo "=== recent crash dumps ==="; ls -t /opt/usr/share/crash/dump 2>/dev/null | head -5 || ls -t /var/log/crash 2>/dev/null | head -5 || echo "no crash dir"\n'
    s += ('echo "=== crash info ==="; D=$(ls -dt /opt/usr/share/crash/dump/*CinemaGraph* 2>/dev/null | head -1); '
          'if [ -n "$D" ]; then echo "$D"; for i in "$D"/*.info; do head -45 "$i"; done; else echo none; fi\n')
    s += 'echo "=== dlog tail ==="; dlogutil -d 2>/dev/null | grep -iE "CinemaGraph|DOTNET|coreclr|R2R|crossgen|readytorun|FATAL|SIGSEGV|Exception" | tail -25 || echo "no dlog"\n'
    s += "echo 'CU6979 CRASHPROBE COMPLETE'\n"
    return s


def render_ni_install(pkg_id: str, exec_name: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    ex = "".join(c for c in exec_name if c.isalnum() or c in ".-_")
    BIN = f"/opt/usr/apps/{safe}/bin"
    SRC = "/opt/usr/home/owner/share/tmp/sdk_tools"
    JRN = "/opt/usr/share/quiet-tizen-cu6979/ni-install"
    s = _cu6979_guards()
    s += f'[[ -f "{SRC}/{ex}.ni.dll" ]] || {{ echo "pushed ni.dll missing" >&2; exit 1; }}\n'
    s += f'app_launcher -t {safe} 2>/dev/null || true\n'
    s += f'mkdir -p "{JRN}"\n'
    # Backup original IL dll once.
    s += f'[[ -f "{JRN}/{ex}.dll.orig" ]] || cp -a "{BIN}/{ex}.dll" "{JRN}/{ex}.dll.orig"\n'
    s += f'LBL=$(chsmack "{BIN}/{ex}.dll" 2>/dev/null | sed -n "s/.*access=\\"\\([^\\"]*\\)\\".*/\\1/p"); echo "LABEL=$LBL"\n'
    # Overwrite IL dll with the exact local build (guarantee MVID match), add NI.
    s += f'[[ -f "{SRC}/{ex}.dll" ]] && cp -a "{SRC}/{ex}.dll" "{BIN}/{ex}.dll"\n'
    s += f'mkdir -p "{BIN}/.native_image"\n'
    s += f'cp -a "{SRC}/{ex}.ni.dll" "{BIN}/.native_image/{ex}.ni.dll"\n'
    s += f'chown 201:root "{BIN}/{ex}.dll" "{BIN}/.native_image" "{BIN}/.native_image/{ex}.ni.dll" 2>/dev/null || true\n'
    s += f'chmod 755 "{BIN}/.native_image"; chmod 644 "{BIN}/.native_image/{ex}.ni.dll" "{BIN}/{ex}.dll"\n'
    s += f'[[ -n "$LBL" ]] && chsmack -a "$LBL" "{BIN}/.native_image/{ex}.ni.dll" "{BIN}/{ex}.dll" 2>/dev/null || true\n'
    s += f'echo "DLL_SHA $(sha256sum {BIN}/{ex}.dll | cut -d\\  -f1)"\n'
    s += f'echo "NI_SHA  $(sha256sum {BIN}/.native_image/{ex}.ni.dll | cut -d\\  -f1)"\n'
    s += f'ls -la "{BIN}/.native_image"\n'
    s += f'chsmack "{BIN}/.native_image/{ex}.ni.dll"\n'
    s += "echo 'CU6979 NI INSTALL COMPLETE'\n"
    return s


def render_crossgen_staged(pkg_id: str, exec_name: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    ex = "".join(c for c in exec_name if c.isalnum() or c in ".-_")
    BIN = f"/opt/usr/apps/{safe}/bin"
    RT = "/usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9"
    CGSRC = RT + "/crossgen2"
    WORK = "/opt/usr/share/quiet-tizen-cu6979/cg-work"
    LOG = f"/var/tmp/cg_{safe}.log"
    s = _cu6979_guards()
    s += (f'[[ -x /usr/bin/dotnet-launcher ]] && setcap '
          'cap_mac_admin,cap_mac_override,cap_setgid,cap_setpcap,cap_setuid,'
          'cap_sys_chroot,cap_sys_ptrace,cap_sys_nice,cap_sys_admin=ei '
          '/usr/bin/dotnet-launcher 2>/dev/null || true\n')
    s += f'app_launcher -t {safe} 2>/dev/null || true\n'
    # Stage crossgen2 + the device ARM JIT under the name crossgen2 expects.
    s += f'rm -rf "{WORK}"; mkdir -p "{WORK}"\n'
    s += f'cp -a "{CGSRC}/"*.dll "{WORK}/"\n'
    s += f'cp -a "{CGSRC}/libjitinterface_arm.so" "{WORK}/"\n'
    s += f'cp -a "{RT}/libclrjit.so" "{WORK}/libclrjit_unix_arm_arm.so"\n'
    s += f'chmod 755 "{WORK}/"*.so\n'
    s += f'mkdir -p "{BIN}/.native_image"\n'
    s += f'rm -f "{LOG}"\n'
    s += f'LBL=$(chsmack "{BIN}/{ex}.dll" 2>/dev/null | sed -n "s/.*access=\\"\\([^\\"]*\\)\\".*/\\1/p"); echo "LABEL=$LBL" >> "{LOG}"\n'
    cmd = (
        'export DOTNET_ROOT=/usr/share/dotnet; '
        'export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1; '
        f'export LD_LIBRARY_PATH={WORK}:{RT}; '
        f'echo "WORK LISTING:" >> {LOG}; ls -la {WORK} >> {LOG} 2>&1; '
        f'echo START >> {LOG}; '
        f'/usr/bin/dotnet {WORK}/crossgen2.dll '
        '--targetarch arm --targetos linux -O '
        '--reference:"/usr/share/dotnet.tizen/netcoreapp/*.dll" '
        '--reference:"/usr/share/dotnet.tizen/framework/*.dll" '
        f'--reference:"{BIN}/*.dll" '
        f'--out:"{BIN}/.native_image/{ex}.ni.dll" '
        f'"{BIN}/{ex}.dll" >> {LOG} 2>&1; '
        f'echo "CG_DONE rc=$?" >> {LOG}; '
        f'[[ -n "$LBL" ]] && chsmack -a "$LBL" "{BIN}/.native_image/{ex}.ni.dll" 2>/dev/null; '
        f'ls -la "{BIN}/.native_image" >> {LOG} 2>&1'
    )
    s += "setsid nsenter --mount=/proc/1/ns/mnt /bin/sh -c '" + cmd + "' </dev/null >/dev/null 2>&1 &\n"
    s += "echo 'CU6979 CROSSGEN STAGED STARTED'\n"
    return s


def render_crossgen_direct(pkg_id: str, exec_name: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    ex = "".join(c for c in exec_name if c.isalnum() or c in ".-_")
    BIN = f"/opt/usr/apps/{safe}/bin"
    CG = "/usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9/crossgen2/crossgen2.dll"
    LOG = f"/var/tmp/cg_{safe}.log"
    s = _cu6979_guards()
    s += (f'[[ -x /usr/bin/dotnet-launcher ]] && setcap '
          'cap_mac_admin,cap_mac_override,cap_setgid,cap_setpcap,cap_setuid,'
          'cap_sys_chroot,cap_sys_ptrace,cap_sys_nice,cap_sys_admin=ei '
          '/usr/bin/dotnet-launcher 2>/dev/null || true\n')
    s += f'app_launcher -t {safe} 2>/dev/null || true\n'
    s += f'mkdir -p "{BIN}/.native_image"\n'
    s += f'rm -f "{LOG}"\n'
    # Reference label (SMACK) of the original dll, to relabel the NI afterward.
    s += f'LBL=$(chsmack "{BIN}/{ex}.dll" 2>/dev/null | sed -n "s/.*access=\\"\\([^\\"]*\\)\\".*/\\1/p"); echo "LABEL=$LBL" >> "{LOG}"\n'
    # Detached inline crossgen2: targets arm/linux; references the whole TizenFX +
    # netcoreapp set (crossgen2 expands the *.dll wildcards itself).
    cmd = (
        'export DOTNET_ROOT=/usr/share/dotnet; '
        'export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1; '
        f'echo START >> {LOG}; '
        f'/usr/bin/dotnet {CG} '
        '--targetarch arm --targetos linux -O '
        '--reference:"/usr/share/dotnet.tizen/netcoreapp/*.dll" '
        '--reference:"/usr/share/dotnet.tizen/framework/*.dll" '
        f'--reference:"{BIN}/*.dll" '
        f'--out:"{BIN}/.native_image/{ex}.ni.dll" '
        f'"{BIN}/{ex}.dll" >> {LOG} 2>&1; '
        f'echo "CG_DONE rc=$?" >> {LOG}; '
        f'[[ -n "$LBL" ]] && chsmack -a "$LBL" "{BIN}/.native_image/{ex}.ni.dll" 2>/dev/null; '
        f'ls -la "{BIN}/.native_image" >> {LOG} 2>&1'
    )
    s += "setsid nsenter --mount=/proc/1/ns/mnt /bin/sh -c '" + cmd + "' </dev/null >/dev/null 2>&1 &\n"
    s += "echo 'CU6979 CROSSGEN DIRECT STARTED'\n"
    return s


def render_pkg_ni_generate(pkg_id: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    s = _cu6979_guards()
    s += f'PKG={safe}\n'
    s += 'BIN=/opt/usr/apps/$PKG/bin\n'
    s += 'LOG=/var/tmp/ni_$PKG.log\n'
    # Full capability set + patchelf, exactly as the factory dotnet-run-ni.sh does.
    s += ('[[ -x /usr/bin/dotnet-launcher ]] && setcap '
          'cap_mac_admin,cap_mac_override,cap_setgid,cap_setpcap,cap_setuid,'
          'cap_sys_chroot,cap_sys_ptrace,cap_sys_nice,cap_sys_admin=ei '
          '/usr/bin/dotnet-launcher 2>/dev/null || true\n')
    s += 'app_launcher -t $PKG 2>/dev/null || true\n'
    s += 'rm -f "$LOG"\n'
    # Detached: crossgen can exceed the 180s command budget; run it under setsid in
    # the global mount namespace and log, so we can poll with cu6979-ni-check.
    # IMPORTANT: --no-pipeline forces INLINE crossgen (the factory script's path);
    # without it, --ni-pkg only enqueues to the aot-manager daemon, which is absent.
    s += ("setsid nsenter --mount=/proc/1/ns/mnt /bin/sh -c '"
          "export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1; export MIC_CROSSGEN2_ENABLED=1; "
          "echo START >> $LOG_X; /usr/bin/dotnettool --ni-pkg $PKG_X --no-pipeline >> $LOG_X 2>&1; "
          "echo \"NI_DONE rc=$?\" >> $LOG_X; ls -la /opt/usr/apps/$PKG_X/bin/.native_image >> $LOG_X 2>&1' </dev/null >/dev/null 2>&1 &\n")
    # substitute the placeholders (avoid shell expanding $LOG/$PKG inside single quotes)
    s = s.replace("$LOG_X", "/var/tmp/ni_"+safe+".log").replace("$PKG_X", safe)
    s += "echo 'CU6979 PKG NI GENERATE STARTED'\n"
    return s


def render_cg_log(pkg_id: str) -> str:
    safe = "".join(c for c in pkg_id if c.isalnum() or c in ".-_")
    s = _cu6979_guards()
    s += "echo '=== clrjit libs ==='; find /usr/share/dotnet -name 'libclrjit*.so' 2>/dev/null | head; find /usr /opt -name '*clrjit*arm*' 2>/dev/null | head\n"
    s += "echo '=== runtime dir libs ==='; ls /usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9/ | grep -iE 'clrjit|libjit|libcoreclr' \n"
    s += "echo '=== crossgen2 dir full ==='; ls -la /usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9/crossgen2/\n"
    s += "echo '=== libclrjit NEEDED deps ==='; readelf -d /usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9/libclrjit.so 2>/dev/null | grep -iE 'NEEDED|RPATH|RUNPATH' || echo 'no readelf'\n"
    s += "echo '=== ldd libclrjit (unresolved?) ==='; LD_LIBRARY_PATH=/usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9 ldd /usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9/libclrjit.so 2>&1 | grep -iE 'not found|=>' | head -30 || echo 'no ldd'\n"
    s += f'echo "=== cg log ==="; cat /var/tmp/cg_{safe}.log 2>/dev/null || echo "NO CG LOG FILE"\n'  
    s += f'echo "=== .native_image ==="; ls -la /opt/usr/apps/{safe}/bin/.native_image 2>/dev/null || echo "no dir"\n'
    s += "echo 'CU6979 CG LOG COMPLETE'\n"
    return s


def render_ni_check(app_id: str) -> str:
    safe = "".join(c for c in app_id if c.isalnum() or c in ".-_")
    s = _cu6979_guards() + f'BIN=/opt/usr/apps/{safe}/bin\n'
    s += 'echo "BIN=$BIN"; ls -la "$BIN" 2>&1 | head -40\n'
    s += 'echo "--- .native_image ---"; ls -la "$BIN/.native_image" 2>&1 | head -40 || true\n'
    s += 'echo "--- any *.ni.dll ---"; find "/opt/usr/apps/'+safe+'" -name "*.ni.dll" 2>/dev/null | head || echo none\n'
    s += 'echo "--- .native_image_tmp ---"; ls -la "$BIN/.native_image_tmp" 2>&1 | head || true\n'
    s += f'echo "--- crossgen log /var/tmp/ni_{safe}.log ---"; tail -30 "/var/tmp/ni_{safe}.log" 2>/dev/null || echo "no log"\n'
    s += "echo 'CU6979 NI CHECK COMPLETE'\n"
    return s


def render_aot_inspect() -> str:
    s = _cu6979_guards()
    s += "echo '=== dotnet hosts ==='; ls -la /usr/bin/dotnet /usr/bin/corerun /usr/bin/corerun 2>/dev/null; find /usr/share/dotnet -maxdepth 3 \\( -name corerun -o -name dotnet -o -name apphost -o -name singlefilehost -o -name crossgen2 \\) -type f 2>/dev/null | head\n"
    s += "echo '=== crossgen2 as native exe? ==='; file /usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9/crossgen2 2>/dev/null; ls /usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9/ | head -40\n"
    s += "echo '=== dotnet-launcher ==='; file /usr/bin/dotnet-launcher 2>/dev/null; ls -la /usr/share/dotnet_dummy 2>/dev/null | head\n"
    s += "echo '=== libcoreclr + host near crossgen ==='; ls /usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9/ | grep -iE 'clr|host|run|dll$' | head\n"
    s += "echo '=== END HOSTPROBE ==='\n"
    s += "echo '=== dotnettool file type ==='; file /usr/bin/dotnettool; head -c 4 /usr/bin/dotnettool | xxd | head -1\n"
    s += "echo '=== dotnettool contents (if script) ==='; if head -c 2 /usr/bin/dotnettool | grep -q '#!'; then cat /usr/bin/dotnettool; else echo '(binary) strings:'; strings /usr/bin/dotnettool | grep -iE 'crossgen|mic|/opt/usr/dotnet|native_image|ni-pkg|ni-dll|ni-dir|\\.dll|targetarch|inputbubble|--out|-r ' | head -60; fi\n"
    s += "echo '=== crossgen2 arch ==='; file /usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9/crossgen2 2>/dev/null; ls -la /usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9/crossgen2* 2>/dev/null\n"
    s += "echo '=== .aot-daemon dir ==='; ls -la /opt/usr/home/owner/share/.aot-daemon 2>/dev/null || echo 'no .aot-daemon'\n"
    s += "echo '=== aot_queue.txt ==='; cat /opt/usr/home/owner/share/.aot-daemon/aot_queue.txt 2>/dev/null || echo '(empty/none)'\n"
    s += "echo '=== aot-manager-pkglist usage ==='; strings /usr/bin/aot-manager-pkglist 2>/dev/null | grep -iE 'usage|aot_queue|--|add|append|pkg' | head -30\n"
    s += "echo '=== dotnettool.log tail ==='; tail -30 /var/tmp/aot_log/dotnettool.log 2>/dev/null || tail -30 /var/tmp/aot_log 2>/dev/null || echo 'no aot_log'\n"
    s += "echo '=== ARCH ==='; uname -m\n"
    s += "echo '=== dotnet runtime arch (file) ==='; file /usr/share/dotnet/shared/Microsoft.NETCore.App/6.0.9/libcoreclr.so 2>/dev/null || true\n"
    s += "echo '=== /opt/usr/dotnet (mic present?) ==='; ls -la /opt/usr/dotnet 2>/dev/null || echo 'no /opt/usr/dotnet'; ls -la /opt/usr/dotnet/mic 2>/dev/null || echo 'no mic dir'\n"
    s += "echo '=== crossgen anywhere ==='; find /usr /opt -name 'crossgen2' -o -name 'crossgen' 2>/dev/null | head; file $(find /opt/usr/dotnet/mic/crossgen2 2>/dev/null) 2>/dev/null || true\n"
    s += "echo '=== dotnet_flag seeds ==='; cat /etc/dotnet_flag.ini 2>/dev/null; echo '---'; cat /opt/etc/dotnet_flag.ini 2>/dev/null\n"
    s += "echo '=== aot-manager timer/service ==='; cat /usr/lib/systemd/system/aot-manager-server.timer 2>/dev/null; echo '---svc---'; cat /usr/lib/systemd/system/aot-manager-server.service 2>/dev/null\n"
    s += "echo '=== locate NI scripts/binaries ==='\n"
    s += "find /usr -maxdepth 4 \\( -name 'dotnet-run-ni*.sh' -o -name '*run-ni*' -o -name 'crossgen2*' -o -name 'crossgen*' -o -name 'dotnettool*' -o -name 'aot-manager*' \\) 2>/dev/null | head -40 || true\n"
    s += "echo '=== dotnet.tizen dirs ==='\n"
    s += "ls -la /usr/share/dotnet.tizen 2>/dev/null | head || true\n"
    s += "ls -la /usr/share/dotnet.tizen/netcoreapp 2>/dev/null | head || true\n"
    s += "echo '=== cat dotnet-run-ni.sh ==='\n"
    s += "cat /usr/bin/dotnet-run-ni.sh 2>/dev/null || find /usr -name 'dotnet-run-ni*.sh' -exec cat {} \\; 2>/dev/null | head -200 || echo 'not found'\n"
    s += "echo '=== aot-manager binaries ==='\n"
    s += "ls -la /usr/bin/*aot* /usr/bin/*crossgen* /usr/bin/dotnettool 2>/dev/null || true\n"
    s += "echo 'CU6979 AOT INSPECT COMPLETE'\n"
    return s


def render_rw_test() -> str:
    s = _cu6979_guards()
    # Non-destructive: flip / to rw, read back the flag, flip back to ro. No writes.
    s += "echo '=== remount / rw test (no writes) ==='; mount -o remount,rw / 2>&1; echo \"remount_rw_rc=$?\"; grep -E ' / ' /proc/mounts | head -1\n"
    s += "echo '=== restore ro ==='; mount -o remount,ro / 2>&1; echo \"remount_ro_rc=$?\"; grep -E ' / ' /proc/mounts | head -1\n"
    s += "echo '=== /mnt/systemrw contents ==='; ls -la /mnt/systemrw 2>/dev/null | head -40 || echo none\n"
    s += "echo '=== overlay/bind config (how /etc/passwd gets bind-mounted) ==='; grep -rilE 'systemrw|bind|rwdir|rw-list|overlay' /etc/*.sh /usr/bin/*.sh /usr/share/*/*.sh 2>/dev/null | head; find /mnt/systemrw -maxdepth 2 2>/dev/null | head -30\n"
    s += "echo 'CU6979 RW TEST COMPLETE'\n"
    return s


def render_rofs_probe() -> str:
    s = _cu6979_guards()
    s += "echo '=== mounts for / /usr /etc ==='; grep -E ' / | /usr | /etc ' /proc/mounts 2>/dev/null || cat /proc/mounts | grep -E 'subroot|vdfs' | head\n"
    s += "echo '=== root block device ro flag ==='; for d in /dev/subroot1 /dev/root; do [ -e \"$d\" ] && { printf \"%s getro=\" \"$d\"; blockdev --getro \"$d\" 2>&1 || echo '?'; }; done\n"
    s += "echo '=== dm-verity / mapper ==='; ls -la /dev/mapper 2>/dev/null || echo 'no mapper'; dmsetup ls 2>/dev/null || echo 'no dmsetup'; dmsetup table 2>/dev/null | head -5 || true\n"
    s += "echo '=== fs type of / ==='; stat -f -c '%T' / 2>/dev/null; mount 2>/dev/null | grep -E ' on / | on /usr ' | head\n"
    s += "echo '=== can we even see a writable system path? (sysroot overlays) ==='; grep -E 'overlay|ext4|vdfs|squash' /proc/mounts 2>/dev/null | head -20\n"
    s += "echo 'CU6979 ROFS PROBE COMPLETE'\n"
    return s


def render_bootapps() -> str:
    s = _cu6979_guards()
    s += "echo '=== resident app processes ==='; ps aux 2>/dev/null | grep -oE '/opt/usr/apps/[^/ ]+|/usr/apps/[^/ ]+' | sort | uniq -c | sort -rn | head -40 || true\n"
    s += "echo '=== bootseq-preload.target.wants ==='; ls /usr/lib/systemd/system/vdtizen-bootseq-preload.target.wants 2>/dev/null | head -60 || echo none\n"
    s += "echo '=== preexec_list.txt ==='; cat /usr/share/aul/preexec_list.txt 2>/dev/null | head -60 || echo none\n"
    s += "echo '=== how home.sidebar autostarts (systemd units) ==='; { grep -rl 'home.sidebar\\|home.media\\|contentservicemanager' /usr/lib/systemd/system /etc/systemd/system 2>/dev/null | head; } || true\n"
    s += "echo '=== .wants on multi-user/boot targets mentioning home ==='; { ls /usr/lib/systemd/system/*.wants/ 2>/dev/null | grep -iE 'home|starter|amd|aul'; } | head -20 || true\n"
    s += "echo '=== launchpad.conf ==='; cat /usr/share/aul/launchpad.conf 2>/dev/null | head -30 || true\n"
    s += "echo 'CU6979 BOOTAPPS COMPLETE'\n"
    return s


def render_preload_inspect() -> str:
    s = _cu6979_guards()
    s += "echo '=== /usr/share/dotnet.tizen/preload ==='; ls -la /usr/share/dotnet.tizen/preload 2>/dev/null; for x in /usr/share/dotnet.tizen/preload/*; do echo \"--- $x\"; cat \"$x\" 2>/dev/null | head -40; done 2>/dev/null || true\n"
    s += "echo '=== aul preload/boot lists ==='; { find /usr/share/aul /etc/aul 2>/dev/null | grep -iE 'preload|boot|launch'; } | head -20 || true\n"
    s += "{ for x in $(find /usr/share/aul /etc/aul 2>/dev/null | grep -iE 'preload|boot|launch' | head -8); do echo \"--- $x\"; head -40 \"$x\" 2>/dev/null; done; } || true\n"
    s += "echo '=== bootseq preload target wants ==='; { ls /usr/lib/systemd/system/vdtizen-bootseq-preload.target.wants 2>/dev/null; } | head -50 || true\n"
    s += "echo '=== amd / starter boot-launch config ==='; { find /usr/share/amd /etc/amd /usr/share/starter 2>/dev/null | head -20; grep -rilE 'demo-player|SelfDiagnosis|CompHome|first_screen|home' /usr/share/amd 2>/dev/null | head; } || true\n"
    s += "echo '=== apps auto-started now (resident uiapps) ==='; { ps aux 2>/dev/null | grep -oE '/opt/usr/apps/[^/]+|/usr/apps/[^/]+' | sort -u; } | head -40 || true\n"
    s += "echo '=== any preload mention of appids ==='; { grep -rilE 'demo-player|SelfDiagnosis|CompHome|org.tizen.menu|quiethome' /usr/share/aul /etc/aul /usr/share/dotnet.tizen/preload /usr/share/amd 2>/dev/null; } | head || true\n"
    s += "echo 'CU6979 PRELOAD INSPECT COMPLETE'\n"
    return s


def render_meta_probe() -> str:
    s = _cu6979_guards() + "DB=/opt/dbspace/.pkgmgr_parser.db\n"
    s += "echo 'metadata tables'; sqlite3 -readonly \"$DB\" '.tables' | tr ' ' '\\n' | grep -i metadata || true\n"
    for app in ("com.samsung.tv.demo-player", "com.samsung.SelfDiagnosis"):
        s += f'echo "=== {app} metadata ==="\n'
        s += (f'sqlite3 -readonly -separator "|" "$DB" "SELECT md_key,md_value FROM package_app_app_metadata WHERE app_id=\'{app}\';" 2>&1 | grep -iE "aot|dotnet|background|resident|category" || echo "(none / table differs)"\n')
    s += "echo 'CU6979 META PROBE COMPLETE'\n"
    return s


def render_aot_status() -> str:
    return _cu6979_guards() + (
        "BIN=/opt/usr/apps/com.samsung.SelfDiagnosis/bin\n"
        'if pgrep -f "dotnettool" >/dev/null 2>&1 || pgrep -f crossgen >/dev/null 2>&1; then echo NI_RUNNING; else echo NI_NOT_RUNNING; fi\n'
        "echo '--- qh_ni.log tail ---'\n"
        'tail -20 /var/tmp/qh_ni.log 2>/dev/null || echo "no log"\n'
        "echo '--- .native_image ---'\n"
        'ls -la "$BIN/.native_image" 2>/dev/null || echo "none yet"\n'
        'if [[ -f $BIN/.native_image/SelfDiagnosis.ni.dll ]]; then printf "NI_READY SelfDiagnosis.ni.dll "; stat -c %s "$BIN/.native_image/SelfDiagnosis.ni.dll"; else echo NI_NOT_READY; fi\n'
        "echo '--- any *.ni.dll in app ---'\n"
        'find /opt/usr/apps/com.samsung.SelfDiagnosis -name "*.ni.dll" 2>/dev/null | head || echo none\n'
        "echo '--- /var/tmp/aot_log tail ---'\n"
        'tail -15 /var/tmp/aot_log 2>/dev/null || echo "no aot_log"\n'
        "echo '--- QH startup state (/tmp/quiet-home-state.txt) ---'\n"
        'tail -8 /tmp/quiet-home-state.txt 2>/dev/null || echo "no QH state file"\n'
        "echo 'CU6979 AOT STATUS COMPLETE'\n"
    )


def render_aot_help() -> str:
    return _cu6979_guards() + (
        "echo 'DOTNETTOOL HELP'\n"
        "/usr/bin/dotnettool --help 2>&1 | head -50 || true\n"
        "echo 'DOTNET-RUN-NI.SH'\n"
        "cat /usr/bin/dotnet-run-ni.sh 2>/dev/null | head -60 || echo none\n"
        "echo 'HOW FACTORY NI symlink/data dir looks (bin listing)'\n"
        "ls -la /opt/usr/apps/com.samsung.SelfDiagnosis/bin | head -40\n"
        "echo 'CU6979 AOT HELP COMPLETE'\n"
    )


def render_opt_candidates() -> str:
    return _cu6979_guards() + (
        "DB=/opt/dbspace/.pkgmgr_parser.db\n"
        "echo 'OPT WRITABLE .NET uiapp CANDIDATES (host for persistent Full swap)'\n"
        "while IFS='|' read -r app comp exe pkg atype; do\n"
        '  [ -n "$exe" ] || continue\n'
        '  case "$exe" in /opt/usr/apps/*.dll) : ;; *) continue;; esac\n'
        '  [ "$comp" = uiapp ] || continue\n'
        '  case "$atype" in *dotnet*) : ;; *) continue;; esac\n'
        '  printf "CAND app=%s type=%s pkg=%s\\n  exe=%s\\n" "$app" "$atype" "$pkg" "$exe"\n'
        '  sqlite3 -readonly -separator "|" "$DB" "SELECT \'  PKGINFO type=\'||package_type||\' preload=\'||package_preload||\' removable=\'||package_removable||\' system=\'||package_system FROM package_info WHERE package=\'$pkg\';" 2>/dev/null || true\n'
        '  pkgroot=${exe%/bin/*}\n'
        '  if [ -f "$pkgroot/author-signature.xml" ]; then echo "  SIG present"; else echo "  SIG absent"; fi\n'
        '  if [ -w "$exe" ]; then echo "  DLL writable=yes"; else echo "  DLL writable=no"; fi\n'
        '  d=$(dirname "$exe"); if [ -d "$d/.native_image" ]; then echo "  AOT present"; else echo "  AOT none"; fi\n'
        "done < <(sqlite3 -readonly -separator '|' \"$DB\" \"SELECT app_id,component_type,app_exec,package,app_type FROM package_app_info WHERE app_disable='false' ORDER BY app_id;\")\n"
        "echo 'CU6979 OPT CANDIDATES COMPLETE'\n"
    )


def render_keyfilter_audit() -> str:
    return _cu6979_guards() + (
        "DB=/opt/dbspace/.app-context.db\n"
        "[[ -f $DB && ! -L $DB ]] || { echo 'app-context db missing or unsafe' >&2; exit 1; }\n"
        "echo 'APP_CONTEXT TABLES'\n"
        "sqlite3 -readonly \"$DB\" '.tables' 2>&1 || true\n"
        "echo 'KEY_FILTER SCHEMA'\n"
        "sqlite3 -readonly \"$DB\" '.schema key_filter' 2>&1 || echo 'schema unavailable'\n"
        "echo 'KEY_FILTER ROWS'\n"
        "sqlite3 -readonly -header \"$DB\" 'SELECT * FROM key_filter ORDER BY 1;' 2>&1 || echo 'rows unavailable'\n"
        "echo 'CU6979 KEYFILTER AUDIT COMPLETE'\n"
    )


APPICON_IDS = (
    "org.tizen.primevideo", "SrAoJxGQUf.ARD", "com.samsung.tv.aria-video",
    "3KA0pm7a7V.TubiTV", "org.tizen.browser", "org.volt.apps",
    "X1pKpFCiUu.PlutoTV", "rJyOSqC6Up.PPlusIntl", "rJeHak5zRg.Spotify",
    "OGLLvqej7u.CrunchyrollWebApp", "org.tizen.netflix-app", "9Ur5IzDKqV.TizenYouTube",
    "MCmYXNxgcu.DisneyPlus", "5b8c3eb16b.BeamCTVDev",
)


APPICON_MAP = (
    ("org.tizen.primevideo", "prime-video"),
    ("SrAoJxGQUf.ARD", "ard"),
    ("com.samsung.tv.aria-video", "apple-tv"),
    ("org.tizen.browser", "browser"),
    ("org.volt.apps", "galaxy-store"),
    ("rJyOSqC6Up.PPlusIntl", "paramount"),
    ("rJeHak5zRg.Spotify", "spotify"),
)


def render_appicons_stage() -> str:
    head = _cu6979_guards() + (
        "STAGE=/home/owner/share/tmp/sdk_tools/cu6979-appicons\n"
        "[[ -d /home/owner/share/tmp/sdk_tools && ! -L /home/owner/share/tmp/sdk_tools ]] || { echo 'staging base missing' >&2; exit 1; }\n"
        'rm -rf "$STAGE"; mkdir -p "$STAGE"\n'
        "resolve_copy() {\n"
        '  app="$1"; dest="$2"\n'
        '  pkg=$(sqlite3 -readonly /opt/dbspace/.pkgmgr_parser.db "SELECT package FROM package_app_info WHERE app_id=\'$app\';" 2>/dev/null)\n'
        '  [ -n "$pkg" ] || { echo "SKIP $app (not installed)"; return 0; }\n'
        '  icon=""\n'
        '  for m in /usr/share/packages/$pkg.xml /opt/share/packages/$pkg.xml /opt/usr/share/packages/$pkg.xml; do\n'
        '    if [ -f "$m" ]; then icon=$(grep -oE "<icon>[^<]*</icon>" "$m" | head -1 | sed "s/<[^>]*>//g"); [ -n "$icon" ] && break; fi\n'
        '  done\n'
        '  [ -n "$icon" ] || { echo "SKIP $app (no manifest icon)"; return 0; }\n'
        '  src=""\n'
        '  case "$icon" in\n'
        '    /*) [ -f "$icon" ] && src="$icon";;\n'
        '    *) for d in /opt/usr/apps/$pkg/shared/res /usr/apps/$pkg/shared/res; do [ -f "$d/$icon" ] && { src="$d/$icon"; break; }; done\n'
        '       [ -n "$src" ] || src=$(find /opt/usr/apps/$pkg /usr/apps/$pkg -name "$icon" -type f 2>/dev/null | head -1 || true);;\n'
        '  esac\n'
        '  [ -n "$src" ] || { echo "SKIP $app (icon file not found: $icon)"; return 0; }\n'
        '  cp "$src" "$STAGE/$dest.png" && echo "COPIED $app -> $dest.png ($src)"\n'
        "}\n"
    )
    for app, dest in APPICON_MAP:
        head += f'resolve_copy {app} {dest}\n'
    head += (
        'chmod -R a+rX "$STAGE"\n'
        'cd "$STAGE"; files=$(ls *.png 2>/dev/null); [ -n "$files" ] || { echo "no icons copied" >&2; exit 1; }\n'
        'tar -czf "$STAGE/icons.tgz" $files\n'
        "printf 'ICONS_TGZ_SHA256 '; sha256sum \"$STAGE/icons.tgz\" | awk '{print $1}'\n"
        "echo 'ICONS_B64_BEGIN'\n"
        'base64 "$STAGE/icons.tgz" | tr -d \'\\n\'\n'
        "printf '\\nICONS_B64_END\\n'\n"
        "echo 'CU6979 APPICONS STAGE COMPLETE'\n"
    )
    return head


def render_appicons_probe() -> str:
    body = ["echo 'APP ICON DISCOVERY'"]
    for app in APPICON_IDS:
        body.append(f'A="{app}"')
        body.append('pkg=$(sqlite3 -readonly /opt/dbspace/.pkgmgr_parser.db "SELECT package FROM package_app_info WHERE app_id=\'$A\';" 2>/dev/null)')
        body.append('printf "APP %s pkg=%s icons=" "$A" "$pkg"')
        body.append('ic=""')
        body.append('for m in /usr/share/packages/$pkg.xml /opt/share/packages/$pkg.xml /opt/usr/share/packages/$pkg.xml; do [ -f "$m" ] && ic="$ic $(grep -oE "<icon>[^<]*</icon>" "$m" | sed "s/<[^>]*>//g" | tr "\\n" "," )"; done')
        body.append('echo "$ic"')
        body.append('for p in $(echo "$ic" | tr ", " "\\n"); do [ -f "$p" ] && { printf "  FILE "; stat -c "%s %n" "$p"; }; done')
    return _cu6979_guards() + "\n".join(body) + "\necho 'CU6979 APPICONS PROBE COMPLETE'\n"


def render_appdata(operation: str) -> str:
    if operation not in {"show", "clear"}:
        raise ValueError("cu6979-appdata operation must be show or clear")
    f = "/opt/usr/home/owner/data/quiet-home-apps.json"
    if operation == "show":
        return _cu6979_guards() + (
            f"F={f}\n"
            'if [[ -f $F ]]; then echo "PRESENT $F"; echo "--- Asset lines ---"; grep -oE \'"Asset"[^,]*\' "$F" | head -30; else echo "ABSENT $F"; fi\n'
            "echo 'CU6979 APPDATA SHOW COMPLETE'\n"
        )
    return _cu6979_guards() + (
        f"F={f}\n"
        'if [[ -f $F && ! -L $F ]]; then rm -f "$F" "$F".tmp* 2>/dev/null; echo "CLEARED $F"; else echo "ABSENT $F"; fi\n'
        "echo 'CU6979 APPDATA CLEAR COMPLETE'\n"
    )


def render_launch(app_id: str) -> str:
    if not app_id or not all(c.isalnum() or c in "._-" for c in app_id):
        raise ValueError("cu6979-launch requires a valid --app-id")
    return _cu6979_guards() + (
        f"APP={app_id}\n"
        'echo "LAUNCHING $APP"\n'
        'app_launcher -s "$APP" 2>&1 || launch_app "$APP" 2>&1 || true\n'
        'sleep 2\n'
        'printf "RUNNING_STATE "; app_launcher -r "$APP" -u 5001 2>&1 || true\n'
        "echo 'CU6979 LAUNCH COMPLETE'\n"
    )


PERSIST_HOST = "com.samsung.SelfDiagnosis"
PERSIST_BIN = "/opt/usr/apps/com.samsung.SelfDiagnosis/bin"
PERSIST_DLL = PERSIST_BIN + "/SelfDiagnosis.dll"
PERSIST_RCFG = PERSIST_BIN + "/SelfDiagnosis.runtimeconfig.json"
PERSIST_OPT = "/opt/usr/share/quiet-tizen"
PERSIST_JOURNAL = "/opt/usr/share/quiet-tizen-cu6979/persist-01"


def render_persist_install(operation: str, tgz_remote: str | None) -> str:
    if operation not in {"apply", "restore", "status"}:
        raise ValueError("cu6979-persist-install operation must be apply, restore or status")
    head = _cu6979_guards() + (
        f"BIN={PERSIST_BIN}\nDLL={PERSIST_DLL}\nRCFG={PERSIST_RCFG}\nOPT={PERSIST_OPT}\nJRN={PERSIST_JOURNAL}\n"
        "KILL() { for p in /proc/[0-9]*; do grep -aq SelfDiagnosis.dll \"$p/cmdline\" 2>/dev/null && kill \"${p#/proc/}\" 2>/dev/null; done || true; }\n"
    )
    if operation == "status":
        return head + (
            'if [[ -f $JRN/original-SelfDiagnosis.dll ]]; then echo "JOURNAL present"; cat $JRN/original.sha256 2>/dev/null; else echo JOURNAL absent; fi\n'
            'printf "ACTIVE_DLL_SHA "; sha256sum "$DLL" | awk \'{print $1}\'\n'
            '[[ -d $BIN/.native_image.quiet-disabled ]] && echo "AOT moved aside" || echo "AOT not moved"\n'
            "echo 'CU6979 PERSIST STATUS COMPLETE'\n"
        )
    if operation == "restore":
        return head + (
            '[[ -f $JRN/original-SelfDiagnosis.dll ]] || { echo "no persist journal; nothing to restore" >&2; exit 1; }\n'
            'KILL; sleep 1\n'
            'cp -p "$JRN/original-SelfDiagnosis.dll" "$DLL"\n'
            '[[ -f $JRN/original-SelfDiagnosis.runtimeconfig.json ]] && cp -p "$JRN/original-SelfDiagnosis.runtimeconfig.json" "$RCFG" || true\n'
            # restore AOT: remove ours (none) and move the factory one back
            'rm -rf "$BIN/.native_image" 2>/dev/null || true\n'
            '[[ -d $BIN/.native_image.quiet-disabled ]] && mv "$BIN/.native_image.quiet-disabled" "$BIN/.native_image" || true\n'
            'lbl=$(sed -n \'s/.*access="\\([^"]*\\)".*/\\1/p\' "$JRN/original.smack" 2>/dev/null); [ -n "$lbl" ] && chsmack -a "$lbl" "$DLL" 2>/dev/null || true\n'
            'if [[ -d $OPT && ! -L $OPT ]]; then rm -rf "$OPT"; fi\n'
            'want=$(cat $JRN/original.sha256 2>/dev/null); have=$(sha256sum "$DLL" | awk \'{print $1}\')\n'
            '[[ -n $want && $want == $have ]] && echo RESTORE_VERIFIED || { echo "RESTORE_DRIFT want=$want have=$have" >&2; exit 1; }\n'
            "echo 'CU6979 PERSIST RESTORE COMPLETE'\n"
        )
    # apply
    if not tgz_remote:
        raise ValueError("apply requires a staged payload tarball path")
    return head + (
        f"TGZ={tgz_remote}\n"
        '[[ -f $DLL && ! -L $DLL ]] || { echo "factory SelfDiagnosis.dll missing/unsafe" >&2; exit 1; }\n'
        '[[ -w $DLL ]] || { echo "SelfDiagnosis.dll not writable" >&2; exit 1; }\n'
        '[[ -f $TGZ ]] || { echo "payload tarball missing" >&2; exit 1; }\n'
        # One-time backup of the factory assembly, runtimeconfig, AOT cache, SMACK label.
        'mkdir -p "$JRN"\n'
        'if [[ ! -f $JRN/original-SelfDiagnosis.dll ]]; then\n'
        '  cp -p "$DLL" "$JRN/original-SelfDiagnosis.dll"\n'
        '  sha256sum "$DLL" | awk \'{print $1}\' > "$JRN/original.sha256"\n'
        '  chsmack "$DLL" > "$JRN/original.smack" 2>/dev/null || true\n'
        '  [[ -f $RCFG ]] && cp -p "$RCFG" "$JRN/original-SelfDiagnosis.runtimeconfig.json" || true\n'
        '  [[ -d $BIN/.native_image ]] && cp -a "$BIN/.native_image" "$JRN/original-native_image" 2>/dev/null || true\n'
        '  echo "BACKUP_SAVED $JRN"\n'
        'else echo "BACKUP_EXISTS $JRN (kept)"; fi\n'
        'lbl=$(sed -n \'s/.*access="\\([^"]*\\)".*/\\1/p\' "$JRN/original.smack" 2>/dev/null); [ -n "$lbl" ] || lbl="_"\n'
        'KILL; sleep 1\n'
        # Stage QH payload + assets on rw /opt.
        'rm -rf "$OPT"; mkdir -p "$OPT"\n'
        'tar -xzf "$TGZ" -C "$OPT"\n'
        '[[ -f $OPT/SelfDiagnosis.dll ]] || { echo "payload missing SelfDiagnosis.dll" >&2; exit 1; }\n'
        '[[ -d $OPT/quiet-home ]] || { echo "payload missing quiet-home assets" >&2; exit 1; }\n'
        'find "$OPT" -exec chsmack -a \'_\' {} + 2>/dev/null || true\n'
        'chmod -R a+rX "$OPT"\n'
        # Move the factory AOT image aside so OUR managed dll runs, then overwrite on disk.
        # Keep an EMPTY .native_image dir (not absent): with prefer_dotnet_aot=true an
        # absent dir makes the launcher stall attempting AOT; an empty dir makes it JIT
        # cleanly — matching how demo-player (also prefer_dotnet_aot=true) behaved.
        '[[ -d $BIN/.native_image && ! -e $BIN/.native_image.quiet-disabled ]] && mv "$BIN/.native_image" "$BIN/.native_image.quiet-disabled" || true\n'
        'mkdir -p "$BIN/.native_image"; rm -rf "$BIN/.native_image"/* "$BIN/.native_image"/.[!.]* 2>/dev/null || true; chown 201:0 "$BIN/.native_image" 2>/dev/null || true; chmod 755 "$BIN/.native_image"\n'
        'cp "$OPT/SelfDiagnosis.dll" "$DLL"\n'
        '[[ -f $OPT/SelfDiagnosis.runtimeconfig.json && -f $RCFG ]] && cp "$OPT/SelfDiagnosis.runtimeconfig.json" "$RCFG" || true\n'
        'chsmack -a "$lbl" "$DLL" 2>/dev/null || true\n'
        'chmod 0644 "$DLL" "$RCFG" 2>/dev/null || true\n'
        'printf "ACTIVE_DLL_SHA "; sha256sum "$DLL" | awk \'{print $1}\'\n'
        'app_launcher -s com.samsung.SelfDiagnosis >/dev/null 2>&1 || launch_app com.samsung.SelfDiagnosis >/dev/null 2>&1 || true\n'
        "echo 'CU6979 PERSIST INSTALL APPLY COMPLETE (on-disk, survives reboot)'\n"
    )


def render_run_probe(probe_dir: Path, probe_args: str | None = None) -> str:
    probe_dir = Path(probe_dir)
    tokens = []
    for tok in (probe_args or "").split():
        if not all(c.isalnum() or c in "._-" for c in tok):
            raise ValueError("cu6979-run-probe: invalid probe argument")
        tokens.append(tok)
    assets = {}
    for name in ("Probe.dll", "Probe.runtimeconfig.json"):
        path = probe_dir / name
        if not path.is_file() or path.is_symlink():
            raise ValueError(f"cu6979-run-probe: missing probe asset {path}")
        assets[name] = path.read_bytes()
    lines = [
        "set -euo pipefail",
        "export PATH=/usr/sbin:/usr/bin:/sbin:/bin",
        "[[ $(id -u) == 0 ]] || { echo 'UID 0 required' >&2; exit 1; }",
        f"grep -Fxq 'BUILD_ID={BUILD}' /etc/os-release || {{ echo 'CU6979 build mismatch; no changes made' >&2; exit 1; }}",
        f"[[ $(uname -m) == {ARCH} ]] || {{ echo 'CU6979 architecture mismatch; no changes made' >&2; exit 1; }}",
        'stage=$(mktemp -d /tmp/samshush-cu6979-probe.XXXXXX)',
        "trap 'rm -rf -- \"$stage\"' EXIT",
    ]
    for name, data in assets.items():
        encoded = base64.b64encode(data).decode()
        digest = hashlib.sha256(data).hexdigest()
        lines.append(f'printf %s {encoded} | base64 -d > "$stage/{name}"')
        lines.append(
            f'[[ $(sha256sum "$stage/{name}" | cut -d " " -f 1) == {digest} ]] '
            f'|| {{ echo "probe asset hash mismatch: {name}" >&2; exit 1; }}'
        )
    lines.append('cd "$stage"')
    lines.append('echo CU6979_PROBE_BEGIN')
    probe_cmd = '/usr/bin/dotnet "$stage/Probe.dll"'
    if tokens:
        probe_cmd += " " + " ".join(tokens)
    lines.append(probe_cmd)
    lines.append('echo CU6979_PROBE_END')
    lines.append("echo 'CU6979 RUN-PROBE COMPLETE; temporary files removed on exit'")
    return "\n".join(lines) + "\n"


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
    if action == "cu6979-launcher-inventory":
        script = LAUNCHER_INVENTORY
        for token, value in {
            "BUILD": BUILD,
            "ARCH": ARCH,
            "OWNER_UID": str(OWNER_UID),
            "OWNER_GID": str(OWNER_GID),
            "DB": DB,
        }.items():
            script = script.replace("@@" + token + "@@", value)
        if "@@" in script:
            raise ValueError("Unresolved CU6979 launcher-inventory placeholder")
        return script
    if action == "cu6979-host-probe":
        app_id = operation or ""
        if not app_id or not all(c.isalnum() or c in "._-" for c in app_id):
            raise ValueError("cu6979-host-probe requires a valid --app-id")
        script = HOST_PROBE
        for token, value in {
            "BUILD": BUILD,
            "ARCH": ARCH,
            "OWNER_UID": str(OWNER_UID),
            "OWNER_GID": str(OWNER_GID),
            "DB": DB,
            "APP": app_id,
        }.items():
            script = script.replace("@@" + token + "@@", value)
        if "@@" in script:
            raise ValueError("Unresolved CU6979 host-probe placeholder")
        return script
    if action == "cu6979-framework-stage":
        op = operation or "stage"
        if op not in {"stage", "clean"}:
            raise ValueError("cu6979-framework-stage operation must be stage or clean")
        if op == "clean":
            return _cu6979_guards() + (
                f"DEST={FRAMEWORK_STAGE_DIR}\n"
                'if [[ -d $DEST && ! -L $DEST ]]; then rm -rf "$DEST"; echo "REMOVED $DEST"; else echo "ABSENT $DEST"; fi\n'
                "echo 'CU6979 FRAMEWORK CLEAN COMPLETE'\n"
            )
        names = " ".join(FRAMEWORK_ASSEMBLIES)
        return _cu6979_guards() + (
            "SRC=/usr/share/dotnet.tizen/framework\n"
            f"DEST={FRAMEWORK_STAGE_DIR}\n"
            "[[ -d /home/owner/share/tmp/sdk_tools && ! -L /home/owner/share/tmp/sdk_tools ]] || { echo 'SDK staging base missing or unsafe' >&2; exit 1; }\n"
            'rm -rf "$DEST"; mkdir -p "$DEST"\n'
            f"for name in {names}; do\n"
            '  [[ -f $SRC/$name && ! -L $SRC/$name ]] || { echo "MISSING $SRC/$name" >&2; exit 1; }\n'
            '  cp "$SRC/$name" "$DEST/$name"\n'
            '  chmod 0644 "$DEST/$name"\n'
            "  printf 'STAGED '; sha256sum \"$DEST/$name\"\n"
            "done\n"
            f'chown -R {OWNER_UID}:{OWNER_GID} "$DEST" 2>/dev/null || true\n'
            f'tar -C "$DEST" -czf "$DEST/framework.tgz" {names}\n'
            "printf 'FRAMEWORK_TGZ_SHA256 '; sha256sum \"$DEST/framework.tgz\" | awk '{print $1}'\n"
            "echo 'FRAMEWORK_TGZ_B64_BEGIN'\n"
            'base64 "$DEST/framework.tgz" | tr -d \'\\n\'\n'
            "printf '\\nFRAMEWORK_TGZ_B64_END\\n'\n"
            'echo "STAGE_DIR $DEST"\n'
            "echo 'CU6979 FRAMEWORK STAGE COMPLETE'\n"
        )
    if action == "cu6979-framework-export":
        try:
            part = int(operation)
        except (TypeError, ValueError):
            raise ValueError("cu6979-framework-export requires an integer part index")
        if part < 0 or part > 1000:
            raise ValueError("cu6979-framework-export part out of range")
        return _cu6979_guards() + (
            f"TGZ={FRAMEWORK_STAGE_DIR}/framework.tgz\n"
            "[[ -f $TGZ && ! -L $TGZ ]] || { echo 'staged tgz missing; run framework-stage stage first' >&2; exit 1; }\n"
            "CHUNK=600000\n"
            "printf 'TGZ_SIZE %s\\n' \"$(stat -c %s \"$TGZ\")\"\n"
            "printf 'TGZ_SHA256 '; sha256sum \"$TGZ\" | awk '{print $1}'\n"
            f"printf 'PART %s\\n' {part}\n"
            "printf 'PART_B64_BEGIN\\n'\n"
            f"dd if=\"$TGZ\" bs=$CHUNK skip={part} count=1 2>/dev/null | base64 | tr -d '\\n'\n"
            "printf '\\nPART_B64_END\\n'\n"
            "echo 'CU6979 FRAMEWORK EXPORT COMPLETE'\n"
        )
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
