"""Build a temporary owner-identity helper for the observed CU6979 account."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

from payload_sources import SOURCES

ROOT = Path(__file__).resolve().parents[1]
MODEL = "GU43CU6979UXZG"
BUILD = "T-KSU2ECDEUC-0090-REL-202605141703"
OWNER_UID = 5001
OWNER_GID = 1051
SDK_VERSION = "6.0.428"


def helper_source() -> str:
    source = SOURCES["OwnerExec.cs"]
    for old, new in (("setgid(100)", f"setgid({OWNER_GID})"),
                     ("getgid() != 100", f"getgid() != {OWNER_GID}")):
        if source.count(old) != 1:
            raise ValueError(f"Unexpected OwnerExec source; cannot safely replace {old}")
        source = source.replace(old, new)
    return source


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dotnet", type=Path, help=".NET SDK 6.0.428 executable")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / ".local/cu6979-owner-helper",
        help="Fresh private build directory (must not already exist)",
    )
    args = parser.parse_args()
    cached = ROOT / ".local/dotnet-sdk-6.0.428/dotnet"
    dotnet = args.dotnet or (cached if cached.is_file() else shutil.which("dotnet"))
    if dotnet is None:
        parser.error("Install .NET SDK 6.0.428 or pass --dotnet")
    env = os.environ | {
        "DOTNET_CLI_HOME": str(ROOT / ".local/dotnet-home"),
        "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
        "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1",
        "DOTNET_GENERATE_ASPNET_CERTIFICATE": "false",
        "DOTNET_NOLOGO": "1",
    }
    version = subprocess.check_output(
        [str(dotnet), "--version"], text=True, timeout=15, env=env
    ).strip()
    if version != SDK_VERSION:
        parser.error(f"Expected .NET SDK {SDK_VERSION}, got {version}")
    args.output.mkdir(parents=True, exist_ok=False, mode=0o700)
    project = args.output / "project"
    project.mkdir(mode=0o700)
    (project / "OwnerExec.cs").write_text(helper_source())
    (project / "OwnerExec.csproj").write_text(SOURCES["OwnerExec.csproj"])
    build_out = project / "out"
    subprocess.run(
        [
            str(dotnet),
            "build",
            str(project / "OwnerExec.csproj"),
            "--configuration",
            "Release",
            "--output",
            str(build_out),
            "--nologo",
            "--verbosity",
            "quiet",
        ],
        check=True,
        timeout=180,
        env=env,
    )
    dll = build_out / "OwnerExec.dll"
    config = build_out / "OwnerExec.runtimeconfig.json"
    if not dll.is_file() or not config.is_file():
        raise RuntimeError("OwnerExec build did not produce the expected files")
    shutil.copyfile(dll, args.output / dll.name)
    shutil.copyfile(config, args.output / config.name)
    manifest = {
        "model": MODEL,
        "build": BUILD,
        "owner_uid": OWNER_UID,
        "owner_gid": OWNER_GID,
        "sdk": version,
        "source_sha256": hashlib.sha256(helper_source().encode()).hexdigest(),
        "files": {
            "OwnerExec.dll": hashlib.sha256(dll.read_bytes()).hexdigest(),
            "OwnerExec.runtimeconfig.json": hashlib.sha256(config.read_bytes()).hexdigest(),
        },
    }
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
