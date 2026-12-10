"""CU6979 Home-route probe and journaled control rendering.

The probe and normal route transaction are pinned to CU6979. The explicit
recover operation restores the saved Samsung route only from the known
CleanFrame startup drift recorded for this TV.
"""

import base64
import hashlib
import http.client
import json
import os
import shlex
import shutil
import subprocess
import re
from pathlib import Path

import launchpad_routing

MODEL = "GU43CU6979UXZG"
BUILD = "T-KSU2ECDEUC-0090-REL-202605141703"
ARCH = "armv7l"
OWNER_UID_GID = "5001:1051"
ROUTING_KEYS = (
    "db/appfw/home_appid",
    "db/appfw/overlay_home_appid",
    "db/appfw/startup_appid",
    "db/appfw/booting_appid_backup",
    "db/first_screen/type",
    "db/menu/smart_hub/ontvsetting/auto_start",
)
LIBRARIES = (
    "/usr/lib/libaul.so.0",
    "/usr/lib/libbundle.so.0",
    "/usr/lib/libvconf.so.0",
    "/usr/lib/libcapi-appfw-app-operation-tv.so.0.1.0",
    "/usr/lib/libcapi-appfw-app-control.so.0.23.0",
)
LIBRARY_HASHES = {
    "/usr/lib/libaul.so.0": "cadfcd17ae6eefef8bda28eb2d13a9c8d54e972c3e6ab2a15ccce2f467812681",
    "/usr/lib/libbundle.so.0": "96ee43e715704eb917397153e06c1d0fab22dd4ffe7553e768469626092a1b90",
    "/usr/lib/libvconf.so.0": "92c893efd72d7693e6a77de9e31abab721ddf6627f4e9cbfb91510607d94b671",
    "/usr/lib/libcapi-appfw-app-operation-tv.so.0.1.0": "0432575b0db3c1a1da5c337dc5d6af1e59339800c0a6952fd86d7b0abbf61249",
    "/usr/lib/libcapi-appfw-app-control.so.0.23.0": "6fd6d6d9be6d98ee4b11e00b22398e7cefcf45d1795981db6d8194c6a32370e6",
}
JOURNAL = "/opt/usr/share/samshush-cu6979-home-route-v1"
APP_ID_PATTERN = re.compile(r"[A-Za-z0-9]{10}\.[A-Za-z0-9][A-Za-z0-9_.-]{0,51}\Z")
MEMORY_APP_IDS = (
    "com.samsung.tv.csfs",
    "org.tizen.tv-viewer",
    "GNDg6YeIIf.CleanFrame",
)

SOURCE = r'''using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using System.Threading;

internal static class Cu6979HomeRouteProbe
{
    const string Build = "T-KSU2ECDEUC-0090-REL-202605141703";
    const string MainOperation = "http://tizen.org/appcontrol/operation/main";
    const string AutoKey = "db/menu/smart_hub/ontvsetting/auto_start";
    static readonly string[] Keys = {
        "db/appfw/home_appid", "db/appfw/overlay_home_appid",
        "db/appfw/startup_appid", "db/appfw/booting_appid_backup",
        "db/first_screen/type"
    };
    static readonly (string Library, string Symbol)[] SetterExports = {
        ("/usr/lib/libcapi-appfw-app-operation-tv.so.0.1.0", "app_operation_set_current_app"),
        ("/usr/lib/libvconf.so.0", "vconf_set_str"),
        ("/usr/lib/libvconf.so.0", "vconf_set_int")
    };
    [DllImport("libbundle.so.0")] static extern IntPtr bundle_create();
    [DllImport("libbundle.so.0")] static extern void bundle_free(IntPtr b);
    [DllImport("libaul.so.0")] static extern int aul_svc_set_operation(IntPtr b, string op);
    [DllImport("libaul.so.0")] static extern int aul_get_default_app(IntPtr b, out IntPtr app);
    [DllImport("libvconf.so.0")] static extern IntPtr vconf_get_str(string key);
    [DllImport("libvconf.so.0")] static extern int vconf_get_int(string key, out int value);
    [DllImport("libc")] static extern uint getuid();
    [DllImport("libc")] static extern uint geteuid();
    [DllImport("libc")] static extern void free(IntPtr p);

    static void Require(bool ok, string error) { if (!ok) throw new Exception(error); }
    static string Copy(IntPtr p)
    {
        Require(p != IntPtr.Zero, "Missing typed native string");
        try {
            var bytes = new List<byte>();
            for (int i = 0; i < 1024; i++) {
                byte b = Marshal.ReadByte(p, i);
                if (b == 0) return new UTF8Encoding(false, true).GetString(bytes.ToArray());
                bytes.Add(b);
            }
            throw new Exception("Native string exceeds bound");
        } finally { free(p); }
    }
    static string CurrentOperationDefault()
    {
        IntPtr b = bundle_create();
        Require(b != IntPtr.Zero, "Cannot allocate read-only operation bundle");
        try {
            // Use the raw default-app getter. The higher-level operation getter
            // can reset a missing default on the validated Frame Pro build.
            Require(aul_svc_set_operation(b, MainOperation) == 0, "Cannot prepare main-operation query");
            IntPtr app = IntPtr.Zero;
            int rc = aul_get_default_app(b, out app);
            if (rc != 0) { if (app != IntPtr.Zero) free(app); throw new Exception("Raw Home default query failed: " + rc); }
            return Copy(app);
        } finally { bundle_free(b); }
    }
    static int Main()
    {
        using var deadline = new Timer(_ => Environment.Exit(124), null, 30000, Timeout.Infinite);
        try {
            Require(getuid() == 0 && geteuid() == 0 && IntPtr.Size == 4, "Expected 32-bit root helper");
            Require(File.ReadAllLines("/etc/os-release").Contains("BUILD_ID=" + Build), "Unexpected CU6979 build");
            string operation = CurrentOperationDefault();
            Require(Regex.IsMatch(operation, @"^[A-Za-z0-9_.-]{1,128}$"), "Invalid Home operation default");
            var strings = Keys.ToDictionary(k => k, k => Copy(VconfString(k)));
            Require(vconf_get_int(AutoKey, out int autoStart) == 0 && autoStart is 0 or 1, "Missing or invalid Auto Start value");
            var exports = new Dictionary<string, bool>();
            foreach (var item in SetterExports) {
                try {
                    IntPtr library = NativeLibrary.Load(item.Library);
                    try { exports[item.Symbol] = NativeLibrary.TryGetExport(library, item.Symbol, out _); }
                    finally { NativeLibrary.Free(library); }
                } catch { exports[item.Symbol] = false; }
            }
            Console.WriteLine("CU6979_HOME_ROUTE_JSON=" + JsonSerializer.Serialize(new {
                schema = "samshush-cu6979-home-route-probe-v1",
                operation, strings, autoStart, setterExports = exports,
                mutation = "not-performed"
            }));
            return 0;
        } catch (Exception error) { Console.Error.WriteLine(error.Message); return 1; }
    }
    static IntPtr VconfString(string key) => vconf_get_str(key);
}
'''

PROJECT = """<Project Sdk=\"Microsoft.NET.Sdk\"><PropertyGroup>
<OutputType>Exe</OutputType><TargetFramework>net6.0</TargetFramework>
<ImplicitUsings>disable</ImplicitUsings><Nullable>enable</Nullable>
<Deterministic>true</Deterministic><RollForward>Major</RollForward>
<DebugType>none</DebugType><PathMap>$(MSBuildProjectDirectory)=/samshush/CU6979HomeRouteProbe</PathMap>
</PropertyGroup></Project>
"""


def verify_model(tv):
    connection = http.client.HTTPConnection(str(tv), 8001, timeout=5)
    try:
        connection.request("GET", "/api/v2/", headers={"Cache-Control": "no-cache"})
        response = connection.getresponse()
        data = response.read(65537)
        if response.status != 200 or len(data) > 65536:
            raise ValueError("Cannot verify CU6979 model through the TV API")
        identity = json.loads(data)
        device = identity.get("device") if isinstance(identity, dict) else None
        if not isinstance(device, dict) or device.get("modelName") != MODEL:
            raise ValueError(f"Expected Samsung TV model {MODEL}")
    finally:
        connection.close()


def build_helper(dotnet=None):
    root = Path(__file__).resolve().parents[1]
    cached = root / ".local/dotnet-sdk-6.0.428/dotnet"
    executable = Path(dotnet) if dotnet else (cached if cached.is_file() else shutil.which("dotnet"))
    if not executable or not Path(executable).is_file():
        raise ValueError(".NET SDK 6.0.428 is required to build the CU6979 Home-route probe")
    env = os.environ | {
        "DOTNET_CLI_HOME": str(root / ".local/dotnet-home"),
        "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
        "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1",
        "DOTNET_NOLOGO": "1",
        "DOTNET_GENERATE_ASPNET_CERTIFICATE": "false",
    }
    version = subprocess.check_output([str(executable), "--version"], text=True, timeout=15, env=env).strip()
    if version != "6.0.428":
        raise ValueError(f"Expected .NET SDK 6.0.428, got {version}")
    import tempfile

    with tempfile.TemporaryDirectory(prefix="cu6979-home-route-") as temporary:
        project = Path(temporary)
        (project / "HomeRouteProbe.cs").write_text(SOURCE)
        (project / "HomeRouteProbe.csproj").write_text(PROJECT)
        (project / "NuGet.Config").write_text("<configuration><packageSources><clear/></packageSources></configuration>")
        output = project / "out"
        subprocess.run(
            [str(executable), "build", str(project / "HomeRouteProbe.csproj"), "-c", "Release", "-o", str(output), "--nologo", "--verbosity", "quiet"],
            check=True, timeout=180, env=env,
        )
        result = {name: (output / name).read_bytes() for name in ("HomeRouteProbe.dll", "HomeRouteProbe.runtimeconfig.json")}
    return result


def render_probe(artifacts):
    if set(artifacts) != {"HomeRouteProbe.dll", "HomeRouteProbe.runtimeconfig.json"}:
        raise ValueError("Invalid CU6979 probe artifacts")
    pieces = [
        "set -euo pipefail",
        "[[ $(id -u) == 0 ]] || { echo 'Expected temporary root' >&2; exit 1; }",
        f"grep -Fxq 'BUILD_ID={BUILD}' /etc/os-release",
        f"[[ $(uname -m) == {ARCH} ]]",
        f"[[ $(stat -c %u:%g /opt/usr/home/owner) == {OWNER_UID_GID} ]]",
    ]
    for path in LIBRARIES:
        pieces.append(f"[[ -f {path} ]] || {{ echo 'Missing routing library: {path}' >&2; exit 1; }}")
        pieces.append(f"sha256sum {path}")
    pieces.extend([
        "stage=$(mktemp -d /tmp/samshush-cu6979-home-probe.XXXXXX)",
        "trap 'rm -rf -- \"$stage\"' EXIT",
    ])
    for name, data in artifacts.items():
        if not isinstance(data, bytes) or not data or len(data) > 262144:
            raise ValueError("Invalid CU6979 probe artifact size")
        pieces.append(f'printf %s {base64.b64encode(data).decode()} | base64 -d > "$stage/{name}"')
        pieces.append(f'echo "HELPER_SHA256 {name} {hashlib.sha256(data).hexdigest()}"')
    pieces.append('cd "$stage"')
    pieces.append('dotnet "$stage/HomeRouteProbe.dll"')
    script = "\n".join(pieces) + "\n"
    return "nsenter --mount=/proc/1/ns/mnt /bin/bash -c " + shlex.quote(script)


def render_candidates():
    script = f'''set -euo pipefail
grep -Fxq 'BUILD_ID={BUILD}' /etc/os-release
[[ $(uname -m) == {ARCH} ]]
[[ $(stat -c %u:%g /opt/usr/home/owner) == {OWNER_UID_GID} ]]
rows=$(sqlite3 -readonly -separator '|' /opt/dbspace/.pkgmgr_parser.db "SELECT a.app_id,a.package FROM package_app_info a JOIN package_info p ON p.package=a.package WHERE a.app_component='uiapp' AND a.app_type='webapp' AND a.app_package_type='wgt' AND p.package_type='wgt' AND a.app_disable='false' AND p.package_disable='false' ORDER BY a.app_id;")
if [[ -z $rows ]]; then echo CANDIDATE_LIST_EMPTY; else
 while IFS='|' read -r app package; do printf 'CANDIDATE|%s|%s\\n' "$app" "$package"; done <<< "$rows"
fi
'''
    return "nsenter --mount=/proc/1/ns/mnt /bin/bash -c " + shlex.quote(script)


def parse_candidates(output):
    candidates = []
    seen = set()
    for line in output.splitlines():
        if not line.startswith("CANDIDATE|"):
            continue
        fields = line.split("|")
        if len(fields) != 3:
            raise ValueError("Malformed CU6979 Home candidate row")
        app_id, package = fields[1:]
        if (
            not app_id
            or not package
            or len(app_id) > 128
            or len(package) > 128
            or not app_id.startswith(package + ".")
            or app_id in seen
        ):
            raise ValueError("Invalid or duplicate CU6979 Home candidate")
        seen.add(app_id)
        try:
            validate_app_id(app_id)
            routable_by_helper = True
        except ValueError:
            routable_by_helper = False
        candidates.append(
            {"app_id": app_id, "package": package, "helper_supported": routable_by_helper}
        )
    if not candidates and not any(line.startswith("CANDIDATE_LIST_EMPTY") for line in output.splitlines()):
        raise ValueError("Missing CU6979 Home candidate inventory")
    return candidates


def render_memory_probe():
    apps = "\n".join(MEMORY_APP_IDS)
    script = '''set -euo pipefail
grep -Fxq 'BUILD_ID=@@BUILD@@' /etc/os-release
[[ $(uname -m) == @@ARCH@@ ]]
[[ $(stat -c %u:%g /opt/usr/home/owner) == @@OWNER_UID_GID@@ ]]
DB=/opt/dbspace/.pkgmgr_parser.db
[[ -f $DB && ! -L $DB ]]
awk '/^(MemTotal|MemAvailable):/ {key=$1; sub(/:$/, "", key); print "TV_RAM|" key "|" $2}' /proc/meminfo
while IFS= read -r app; do
 [[ -n $app ]] || continue
 registered=$(sqlite3 -readonly "$DB" "SELECT count(*) FROM package_app_info WHERE app_id='$app';")
 [[ $registered =~ ^[0-9]+$ ]]
 if [[ $registered == 0 ]]; then printf 'APP_MEMORY|%s|NOT_REGISTERED\\n' "$app"; continue; fi
 state=$(app_launcher -r "$app" -u 5001 2>&1 || true)
 if [[ $state != 'result: running' ]]; then printf 'APP_MEMORY|%s|NOT_RUNNING|%s\\n' "$app" "$state"; continue; fi
 pid_output=$(aul_test get_pid_for_uid "$app" 5001 2>&1 || true)
 pid=$(sed -n 's/^.*ret = \\([0-9][0-9]*\\)$/\\1/p' <<< "$pid_output")
 if [[ ! $pid =~ ^[0-9]+$ || ! -r /proc/$pid/status ]]; then printf 'APP_MEMORY|%s|RUNNING_PID_UNAVAILABLE\\n' "$app"; continue; fi
 exe=$(readlink "/proc/$pid/exe" 2>/dev/null || echo unreadable)
 rss=$(awk '$1=="VmRSS:" {print $2; found=1} END {if(!found) print "NA"}' "/proc/$pid/status")
 pss=NA
 private=NA
 if [[ -r /proc/$pid/smaps_rollup ]]; then
  pss=$(awk '$1=="Pss:" {print $2; found=1} END {if(!found) print "NA"}' "/proc/$pid/smaps_rollup")
  private=$(awk '$1=="Private_Clean:" || $1=="Private_Dirty:" {sum+=$2; found=1} END {if(found) print sum; else print "NA"}' "/proc/$pid/smaps_rollup")
 fi
 printf 'APP_MEMORY|%s|RUNNING|%s|%s|%s|%s|%s\\n' "$app" "$pid" "$exe" "$rss" "$pss" "$private"
done <<'HOME_MEMORY_APPS'
@@APPS@@
HOME_MEMORY_APPS
'''
    for token, value in {
        "@@BUILD@@": BUILD,
        "@@ARCH@@": ARCH,
        "@@OWNER_UID_GID@@": OWNER_UID_GID,
        "@@APPS@@": apps,
    }.items():
        script = script.replace(token, value)
    if "@@" in script:
        raise ValueError("Unresolved CU6979 memory probe placeholder")
    return "nsenter --mount=/proc/1/ns/mnt /bin/bash -c " + shlex.quote(script)


def parse_memory(output):
    rows = []
    seen = set()
    system_memory = {}
    for line in output.splitlines():
        if line.startswith("TV_RAM|"):
            fields = line.split("|")
            if len(fields) != 3 or fields[1] not in {"MemTotal", "MemAvailable"} or not fields[2].isdigit():
                raise ValueError("Malformed system memory record")
            system_memory[fields[1]] = int(fields[2])
            continue
        if not line.startswith("APP_MEMORY|"):
            continue
        fields = line.split("|")
        app_id = fields[1] if len(fields) > 1 else ""
        if app_id not in MEMORY_APP_IDS or app_id in seen:
            raise ValueError("Unexpected or duplicate launcher memory record")
        seen.add(app_id)
        if fields[2] == "RUNNING":
            if len(fields) != 8 or not fields[3].isdigit():
                raise ValueError("Malformed process memory record")
            rows.append({
                "app_id": app_id,
                "state": "running",
                "pid": int(fields[3]),
                "executable": fields[4],
                "rss_kb": fields[5],
                "pss_kb": fields[6],
                "private_kb": fields[7],
            })
        else:
            rows.append({"app_id": app_id, "state": fields[2], "detail": "|".join(fields[3:])})
    if seen != set(MEMORY_APP_IDS) or "MemTotal" not in system_memory:
        raise ValueError("Incomplete memory inventory")
    return {"system_memory_kb": system_memory, "processes": rows}


def parse_result(output):
    rows = [line.removeprefix("CU6979_HOME_ROUTE_JSON=") for line in output.splitlines() if line.startswith("CU6979_HOME_ROUTE_JSON=")]
    if len(rows) != 1:
        raise ValueError("Missing or ambiguous CU6979 Home-route probe result")
    result = json.loads(rows[0])
    if (
        not isinstance(result, dict)
        or result.get("schema") != "samshush-cu6979-home-route-probe-v1"
        or result.get("mutation") != "not-performed"
        or not isinstance(result.get("operation"), str)
        or not isinstance(result.get("strings"), dict)
        or set(result["strings"]) != set(ROUTING_KEYS[:-1])
        or result.get("autoStart") not in (0, 1)
    ):
        raise ValueError("Invalid CU6979 Home-route probe evidence")
    return result


def validate_app_id(app_id):
    if not isinstance(app_id, str) or APP_ID_PATTERN.fullmatch(app_id) is None:
        raise ValueError("Expected an App ID with a ten-character widget package prefix")
    return app_id.split(".", 1)[0], app_id


def build_routing_helper(dotnet=None):
    """Compile the existing journaled routing transaction with CU6979 pins."""
    root = Path(__file__).resolve().parents[1]
    cached = root / ".local/dotnet-sdk-6.0.428/dotnet"
    executable = Path(dotnet) if dotnet else (cached if cached.is_file() else shutil.which("dotnet"))
    if not executable or not Path(executable).is_file():
        raise ValueError(".NET SDK 6.0.428 is required to build the CU6979 Home-route helper")
    env = os.environ | {
        "DOTNET_CLI_HOME": str(root / ".local/dotnet-home"),
        "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
        "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1",
        "DOTNET_NOLOGO": "1",
        "DOTNET_GENERATE_ASPNET_CERTIFICATE": "false",
    }
    version = subprocess.check_output([str(executable), "--version"], text=True, timeout=15, env=env).strip()
    if version != "6.0.428":
        raise ValueError(f"Expected .NET SDK 6.0.428, got {version}")
    source = launchpad_routing.SOURCE
    replacements = (
        ('const string Build = "T-RSMFAKUC-0090-REL-202607141953";', f'const string Build = "{BUILD}";'),
        ('const string Root = "/opt/usr/share/samshush-home-v1";', f'const string Root = "{JOURNAL}";'),
        ('"^" + package + @"\\.[A-Za-z][A-Za-z0-9_.-]{0,51}$"', '"^" + package + @"\\.[A-Za-z0-9][A-Za-z0-9_.-]{0,51}$"'),
    )
    for old, new in replacements:
        if source.count(old) != 1:
            raise ValueError("Reviewed Home-routing source changed; refusing CU6979 adaptation")
        source = source.replace(old, new)
    set_int = '[DllImport("libvconf.so.0")] static extern int vconf_set_str(string key, string value);'
    if source.count(set_int) != 1:
        raise ValueError("Reviewed Home-routing setter changed; refusing CU6979 recovery")
    source = source.replace(set_int, set_int + '\n    [DllImport("libvconf.so.0")] static extern int vconf_set_int(string key, int value);')
    recovery_methods = r'''    static bool KnownRecovery(State current, State original, State target, string app) {
        return (current.Operation == original.Operation || current.Operation == target.Operation) &&
            (current.Strings[HomeKey] == original.Strings[HomeKey] || current.Strings[HomeKey] == target.Strings[HomeKey]) &&
            (current.Strings["db/appfw/startup_appid"] == original.Strings["db/appfw/startup_appid"] || current.Strings["db/appfw/startup_appid"] == app) &&
            (current.Strings["db/appfw/booting_appid_backup"] == original.Strings["db/appfw/booting_appid_backup"] || current.Strings["db/appfw/booting_appid_backup"] == app) &&
            current.Strings["db/appfw/overlay_home_appid"] == original.Strings["db/appfw/overlay_home_appid"] &&
            current.Strings["db/first_screen/type"] == original.Strings["db/first_screen/type"] &&
            (current.AutoStart == original.AutoStart || current.AutoStart == 1);
    }
    static void RecoverKnownCu6979(State current, Receipt receipt) {
        Require(receipt.Package == "GNDg6YeIIf" && receipt.App == "GNDg6YeIIf.CleanFrame", "Unexpected CU6979 Home receipt");
        var original = receipt.Original;
        Require(original.Operation == "com.samsung.tv.csfs" &&
            original.Strings[HomeKey] == "com.samsung.tv.csfs" &&
            original.Strings["db/appfw/startup_appid"] == "org.tizen.tv-viewer" &&
            original.Strings["db/appfw/booting_appid_backup"] == "org.tizen.tv-viewer" &&
            original.Strings["db/appfw/overlay_home_appid"] == "" &&
            original.Strings["db/first_screen/type"] == "com.samsung.tv.csfs" && original.AutoStart == 0,
            "Saved Samsung defaults differ from the reviewed CU6979 original");
        var target = Target(original, receipt.App);
        var observedStrings = new Dictionary<string, string>(target.Strings) {
            ["db/appfw/startup_appid"] = receipt.App,
            ["db/appfw/booting_appid_backup"] = receipt.App
        };
        var observed = new State(receipt.App, observedStrings, 1);
        if (receipt.Phase == "applied")
            Require(Equal(current, observed), "Live Home state differs from the exact observed CleanFrame drift");
        else
            Require(receipt.Phase == "restoring" && KnownRecovery(current, original, target, receipt.App),
                "Recovery journal or live Home state is not resumable");
        receipt = receipt with { Phase = "restoring" }; Save(receipt);
        void Check() => Require(KnownRecovery(Read(), original, target, receipt.App), "Unexpected Home drift during recovery");
        if (Read().AutoStart != original.AutoStart) {
            Require(vconf_set_int(AutoKey, original.AutoStart) == 0, "Cannot restore Samsung Auto Start value"); Check();
        }
        foreach (var key in new[] { "db/appfw/startup_appid", "db/appfw/booting_appid_backup" }) {
            if (Read().Strings[key] != original.Strings[key]) {
                Require(vconf_set_str(key, original.Strings[key]) == 0, "Cannot restore Samsung startup app value: " + key); Check();
            }
        }
        if (Read().Operation != original.Operation)
            Require(app_operation_set_current_app(MainOperation, original.Operation) == 0, "Cannot restore Samsung Home operation");
        Check();
        if (Read().Strings[HomeKey] != original.Strings[HomeKey]) {
            Require(vconf_set_str(HomeKey, original.Strings[HomeKey]) == 0, "Cannot restore Samsung Home app ID"); Check();
        }
        Require(Equal(Read(), original), "Samsung Home recovery readback failed");
        Save(receipt with { Phase = "restored" });
    }
'''
    recovery_anchor = "    // Journal ownership, exact registration and native-library hashes are checked by the wrapper.\n"
    if source.count(recovery_anchor) != 1:
        raise ValueError("Reviewed Home-routing recovery anchor changed")
    source = source.replace(recovery_anchor, recovery_methods + recovery_anchor)
    args_anchor = 'new[] { "query", "apply", "status", "restore" }.Contains(args[0])'
    if source.count(args_anchor) != 1:
        raise ValueError("Reviewed Home-routing operations changed")
    source = source.replace(args_anchor, 'new[] { "query", "apply", "status", "restore", "recover" }.Contains(args[0])')
    branch_anchor = '            if (args[0] == "apply" || args[0] == "restore") {\n'
    if source.count(branch_anchor) != 1:
        raise ValueError("Reviewed Home-routing transaction branch changed")
    source = source.replace(branch_anchor, '            if (args[0] == "recover") {\n                Require(receipt != null, "No Home recovery receipt");\n                RecoverKnownCu6979(current, receipt!);\n                current = Read(); receipt = ReadReceipt(Root);\n            }\n' + branch_anchor)
    import tempfile

    with tempfile.TemporaryDirectory(prefix="cu6979-home-routing-") as temporary:
        project = Path(temporary)
        (project / "LaunchpadRouting.cs").write_text(source)
        (project / "LaunchpadRouting.csproj").write_text(launchpad_routing.PROJECT)
        (project / "NuGet.Config").write_text("<configuration><packageSources><clear/></packageSources></configuration>")
        output = project / "out"
        subprocess.run(
            [str(executable), "build", str(project / "LaunchpadRouting.csproj"), "-c", "Release", "-o", str(output), "--nologo", "--verbosity", "quiet"],
            check=True, timeout=180, env=env,
        )
        artifacts = {
            suffix: (output / ("LaunchpadRouting" + suffix)).read_bytes()
            for suffix in (".dll", ".runtimeconfig.json")
        }
    return artifacts


def render_control(operation, artifacts, app_id=None):
    if operation not in {"query", "apply", "status", "restore", "recover"}:
        raise ValueError("Unknown CU6979 Home-route operation")
    if operation == "apply":
        package, app_id = validate_app_id(app_id)
    elif app_id is not None:
        raise ValueError("Only apply accepts --app-id")
    else:
        package = ""
        app_id = ""
    staging = []
    for suffix in (".dll", ".runtimeconfig.json"):
        name = "LaunchpadRouting" + suffix
        data = artifacts.get(suffix)
        if not isinstance(data, bytes) or not 0 < len(data) <= 262144:
            raise ValueError("Invalid CU6979 Home-routing helper artifact")
        staging.extend((
            f'printf %s {base64.b64encode(data).decode()} | base64 -d > "$stage/{name}"',
            f'[[ $(sha256sum "$stage/{name}" | cut -d " " -f 1) == {hashlib.sha256(data).hexdigest()} ]]',
        ))
    registration = ""
    if operation == "apply":
        registration = f'''
registered=$(sqlite3 -readonly /opt/dbspace/.pkgmgr_parser.db "SELECT count(*) FROM package_app_info a JOIN package_info p ON p.package=a.package WHERE a.app_id='{app_id}' AND a.package='{package}' AND a.app_component='uiapp' AND a.app_type='webapp' AND a.app_package_type='wgt' AND p.package_type='wgt' AND a.app_disable='false' AND p.package_disable='false' AND a.app_root_path='/opt/usr/apps/{package}';")
[[ $registered == 1 ]] || {{ echo 'Target must be one enabled registered Tizen widget UI app' >&2; exit 1; }}
[[ -d /opt/usr/apps/{package} && ! -L /opt/usr/apps/{package} ]]
'''
    script = launchpad_routing.SCRIPT
    replacements = {
        "@@BUILD@@": shlex.quote(BUILD),
        "@@JOURNAL@@": shlex.quote(JOURNAL),
        "@@HASHES@@": "\n".join(f"{digest}  {path}" for path, digest in LIBRARY_HASHES.items()),
        "@@STAGING@@": "\n".join(staging),
        "@@REGISTRATION@@": registration,
        "@@ARGS@@": " ".join(map(shlex.quote, (operation, package, app_id))),
    }
    for token, value in replacements.items():
        if script.count(token) != 1:
            raise ValueError(f"Reviewed Home-routing script changed at {token}")
        script = script.replace(token, value)
    if "@@" in script:
        raise ValueError("Unresolved CU6979 Home-routing placeholder")
    return script


def parse_control_result(output, operation):
    rows = [line.removeprefix("LAUNCHPAD_ROUTING_JSON=") for line in output.splitlines() if line.startswith("LAUNCHPAD_ROUTING_JSON=")]
    if len(rows) != 1 or output.splitlines().count("LAUNCHPAD_ROUTING_CLEANED") != 1:
        raise ValueError("Missing CU6979 Home-routing result or cleanup receipt")

    def unique(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise ValueError("Duplicate Home-routing evidence field")
            value[key] = item
        return value

    result = json.loads(rows[0], object_pairs_hook=unique)
    keys = {
        "db/appfw/home_appid",
        "db/appfw/overlay_home_appid",
        "db/appfw/startup_appid",
        "db/appfw/booting_appid_backup",
        "db/first_screen/type",
    }
    def valid_state(state):
        return (
            isinstance(state, dict)
            and set(state) == {"Operation", "Strings", "AutoStart"}
            and isinstance(state["Operation"], str)
            and isinstance(state["Strings"], dict)
            and set(state["Strings"]) == keys
            and all(isinstance(v, str) and len(v.encode("utf-8")) < 1024 and "\0" not in v for v in state["Strings"].values())
            and type(state["AutoStart"]) is int
            and state["AutoStart"] in (0, 1)
        )

    if (
        not isinstance(result, dict)
        or set(result) != {"schema", "operation", "phase", "current", "receipt"}
        or result.get("schema") != "samshush-home-routing-v1"
        or result.get("operation") != operation
        or not valid_state(result.get("current"))
    ):
        raise ValueError("Invalid CU6979 Home-routing result")
    receipt = result.get("receipt")
    if receipt is None:
        if result["phase"] != "absent" or operation not in {"query", "status"}:
            raise ValueError("Missing CU6979 Home-routing receipt")
        return result
    if (
        not isinstance(receipt, dict)
        or set(receipt) != {"Version", "Build", "Package", "App", "Phase", "Original"}
        or receipt["Version"] != 1
        or receipt["Build"] != BUILD
        or not isinstance(receipt["Package"], str)
        or not isinstance(receipt["App"], str)
        or not isinstance(receipt["Phase"], str)
        or not valid_state(receipt["Original"])
        or receipt["Original"]["Operation"] != "com.samsung.tv.csfs"
        or receipt["Original"]["Strings"]["db/appfw/home_appid"] != "com.samsung.tv.csfs"
    ):
        raise ValueError("Invalid CU6979 Home-routing receipt")
    validate_app_id(receipt["App"])
    if receipt["Package"] != receipt["App"].split(".", 1)[0] or receipt["Phase"] != result["phase"]:
        raise ValueError("CU6979 Home-routing receipt identity mismatch")
    expected = receipt["Original"]
    if result["phase"] == "applied":
        expected = expected | {"Operation": receipt["App"], "Strings": expected["Strings"] | {"db/appfw/home_appid": receipt["App"]}}
    allowed = {
        "query": {"prepared", "applying", "applied", "restoring", "restored", "rolling-back", "rolled-back", "restore-failed", "recovery-needed"},
        "apply": {"applied"},
        "status": {"applied", "restored", "rolled-back"},
        "restore": {"restored"},
        "recover": {"restored"},
    }
    if result["phase"] not in allowed[operation] or result["current"] != expected:
        raise ValueError("CU6979 Home-routing state differs from its recovery receipt")
    return result
