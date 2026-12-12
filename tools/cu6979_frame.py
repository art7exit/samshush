#!/usr/bin/env python3
"""CU6979 entry point for Samshush's exact-build controls.

This command line reuses frame.py and cu6979.py. It intentionally does not
expose Frame Pro Home, Launchpad, Art, package-removal, or generic shell paths.
The device controls still verify the model, build, architecture and owner UID.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

DEFAULT_TV = "192.0.2.10"
DEFAULT_CALLBACK_HOST = "192.0.2.20"
VALUE_OPTIONS = {"--tv", "--sdb", "--callback-host", "--logs"}
ALLOWED_ACTIONS = {
    "doctor",
    "plan",
    "cu6979-audit",
    "cu6979-service-audit",
    "cu6979-privacy-audit",
    "cu6979-optional-audit",
    "cu6979-boot-audit",
    "cu6979-boot-probe",
    "cu6979-launcher-inventory",
    "cu6979-host-probe",
    "cu6979-framework-stage",
    "cu6979-framework-export",
    "cu6979-run-probe",
    "cu6979-launcher-install",
    "cu6979-persist-install",
    "cu6979-home-assign",
    "cu6979-launch",
    "cu6979-appdata",
    "cu6979-appicons-probe",
    "cu6979-appicons-stage",
    "cu6979-opt-candidates",
    "cu6979-aot-probe",
    "cu6979-aot-help",
    "cu6979-aot-generate",
    "cu6979-aot-status",
    "cu6979-aot-inspect",
    "cu6979-rw-test",
    "cu6979-rofs-probe",
    "cu6979-bootapps",
    "cu6979-preload-inspect",
    "cu6979-meta-probe",
    "cu6979-ni-check",
    "cu6979-pkg-ni-generate",
    "cu6979-crossgen-direct",
    "cu6979-cg-log",
    "cu6979-crossgen-staged",
    "cu6979-ni-install",
    "cu6979-crashprobe",
    "cu6979-dlogcap",
    "cu6979-ni-uninstall",
    "cu6979-timed-launch",
    "cu6979-app-preload",
    "cu6979-overlay-home",
    "cu6979-homelog",
    "cu6979-cleanframe-probe",
    "cu6979-qhps",
    "cu6979-runstate",
    "cu6979-maps",
    "cu6979-keyfilter-audit",
    "cu6979-persist-audit",
    "cu6979-homekey",
    "cu6979-startup",
    "cu6979-voice-pilot",
    "cu6979-voice-control",
    "cu6979-privacy-control",
    "cu6979-cert-control",
    "cu6979-auto-update",
    "cu6979-home-route",
}


def action_index(argv: list[str]) -> int | None:
    """Find the root command while skipping global options and their values."""
    index = 0
    while index < len(argv):
        value = argv[index]
        if value in VALUE_OPTIONS:
            index += 2
            continue
        if any(value.startswith(option + "=") for option in VALUE_OPTIONS):
            index += 1
            continue
        if value == "--help" or value.startswith("-"):
            index += 1
            continue
        return index
    return None


def has_option(argv: list[str], option: str) -> bool:
    return any(value == option or value.startswith(option + "=") for value in argv)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    command_index = action_index(argv)
    if command_index is None:
        if "--help" in argv or "-h" in argv:
            print(
                "usage: cu6979_frame.py [--tv IP] [--callback-host IP] [--sdb PATH] [--logs PATH] COMMAND ...\n\n"
                "CU6979-only entry point. Defaults to TV 192.0.2.10 and callback host 192.0.2.20.\n"
                "Device commands still require the exact model/build/architecture/owner checks.\n\n"
                "Commands: " + ", ".join(sorted(ALLOWED_ACTIONS))
            )
            return 0
        print("A CU6979 command is required; use --help for the supported command list.", file=sys.stderr)
        return 2
    if command_index is not None and argv[command_index] not in ALLOWED_ACTIONS:
        allowed = ", ".join(sorted(ALLOWED_ACTIONS))
        print(
            f"Unsupported CU6979 command: {argv[command_index]}\n"
            f"Allowed commands: {allowed}",
            file=sys.stderr,
        )
        return 2

    defaults = []
    if not has_option(argv, "--tv"):
        defaults.extend(("--tv", DEFAULT_TV))
    if not has_option(argv, "--callback-host"):
        defaults.extend(("--callback-host", DEFAULT_CALLBACK_HOST))

    import frame

    sys.argv = [str(HERE / "frame.py"), *defaults, *argv]
    return frame.main()


if __name__ == "__main__":
    raise SystemExit(main())
