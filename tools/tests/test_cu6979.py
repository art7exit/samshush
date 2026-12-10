import base64
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

import cu6979  # noqa: E402
import cu6979_ownerexec  # noqa: E402
import frame  # noqa: E402


class Cu6979RenderingTests(unittest.TestCase):
    def test_owner_helper_changes_only_the_observed_primary_group(self):
        source = cu6979_ownerexec.helper_source()
        self.assertIn("setgid(1051)", source)
        self.assertIn("getgid() != 1051", source)
        self.assertNotIn("setgid(100)", source)
        self.assertNotIn("getgid() != 100", source)

    def check_shell(self, action, operation=None):
        rendered = cu6979.render(
            action, operation, frame.policy(), frame.ASSETS / "payloads"
        )
        self.assertNotIn("@@", rendered)
        outer = subprocess.run(
            ["bash", "-n"], input=rendered, text=True, capture_output=True
        )
        self.assertEqual(outer.returncode, 0, outer.stderr)
        owner = rendered.split("<<'OWNER'\n", 1)[1].rsplit("\nOWNER\n", 1)[0]
        inner = subprocess.run(
            ["bash", "-n"], input=owner, text=True, capture_output=True
        )
        self.assertEqual(inner.returncode, 0, inner.stderr)
        return rendered

    def test_audit_is_pinned_to_live_cu6979_build_and_read_only(self):
        rendered = self.check_shell("cu6979-audit")
        self.assertIn(cu6979.BUILD, rendered)
        self.assertIn(cu6979.ARCH, rendered)
        self.assertIn("sqlite3 -readonly", rendered)
        self.assertIn("no settings, flags, units, or persistent files changed", rendered)

    def test_voice_service_audit_inspects_activation_without_mutation(self):
        rendered = self.check_shell("cu6979-service-audit")
        self.assertIn(cu6979.BUILD, rendered)
        self.assertIn("org.tizen.voice-app.path", rendered)
        self.assertIn("systemctl cat", rendered)
        self.assertIn("no flags, units, settings, or processes changed", rendered)

    def test_pilot_operations_are_pinned_and_journaled(self):
        with tempfile.TemporaryDirectory() as temporary:
            helper_dir = Path(temporary)
            files = {}
            for name in ("OwnerExec.dll", "OwnerExec.runtimeconfig.json"):
                source = frame.ASSETS / "payloads" / name
                shutil.copyfile(source, helper_dir / name)
                files[name] = hashlib.sha256(source.read_bytes()).hexdigest()
            (helper_dir / "manifest.json").write_text(
                json.dumps(
                    {
                        "model": cu6979.MODEL,
                        "build": cu6979.BUILD,
                        "owner_uid": cu6979.OWNER_UID,
                        "owner_gid": cu6979.OWNER_GID,
                        "files": files,
                    }
                )
            )
            for operation in ("apply", "status", "restore"):
                with self.subTest(operation=operation):
                    rendered = cu6979.render(
                        "cu6979-voice-pilot",
                        operation,
                        frame.policy(),
                        helper_dir,
                    )
                    self.assertNotIn("@@", rendered)
                    outer = subprocess.run(
                        ["bash", "-n"], input=rendered, text=True, capture_output=True
                    )
                    self.assertEqual(outer.returncode, 0, outer.stderr)
                    owner = rendered.split("<<'OWNER'\n", 1)[1].rsplit(
                        "\nOWNER\n", 1
                    )[0]
                    inner = subprocess.run(
                        ["bash", "-n"], input=owner, text=True, capture_output=True
                    )
                    self.assertEqual(inner.returncode, 0, inner.stderr)
                    self.assertIn(cu6979.BUILD, rendered)
                    self.assertIn(cu6979.PILOT_APP, rendered)
                    self.assertIn(cu6979.PILOT_STATE, rendered)
                    self.assertIn(cu6979.PILOT_MARKER, rendered)
        with self.assertRaises(ValueError):
            cu6979.render(
                "cu6979-voice-pilot",
                "anything",
                frame.policy(),
                frame.ASSETS / "payloads",
            )

    def test_combined_voice_control_is_pinned_and_limits_its_service_set(self):
        with tempfile.TemporaryDirectory() as temporary:
            helper_dir = Path(temporary)
            files = {}
            for name in ("OwnerExec.dll", "OwnerExec.runtimeconfig.json"):
                source = frame.ASSETS / "payloads" / name
                shutil.copyfile(source, helper_dir / name)
                files[name] = hashlib.sha256(source.read_bytes()).hexdigest()
            (helper_dir / "manifest.json").write_text(
                json.dumps(
                    {
                        "model": cu6979.MODEL,
                        "build": cu6979.BUILD,
                        "owner_uid": cu6979.OWNER_UID,
                        "owner_gid": cu6979.OWNER_GID,
                        "files": files,
                    }
                )
            )
            for operation in ("apply", "status", "restore"):
                with self.subTest(operation=operation):
                    controller = cu6979.render_voice(
                        operation, frame.policy(), helper_dir
                    )
                    parsed = subprocess.run(
                        ["bash", "-n"], input=controller, text=True, capture_output=True
                    )
                    self.assertEqual(parsed.returncode, 0, parsed.stderr)
                    self.assertIn(f"MODE={operation}", controller)
                    self.assertNotIn("com.samsung.tv.hfpAgent.busname", cu6979.VOICE_UNITS)
                    self.assertNotIn("hfp-agent.service", cu6979.VOICE_UNITS)

            app_script = cu6979._app_script("apply", frame.policy(), helper_dir)
            self.assertNotIn("LAUNCH DENIED", app_script)
            self.assertNotIn("The app with ID:", app_script)
            app_syntax = subprocess.run(
                ["bash", "-n"], input=app_script, text=True, capture_output=True
            )
            self.assertEqual(app_syntax.returncode, 0, app_syntax.stderr)
            owner = app_script.split("<<'OWNER'\n", 1)[1].rsplit(
                "\nOWNER\n", 1
            )[0]
            owner_syntax = subprocess.run(
                ["bash", "-n"], input=owner, text=True, capture_output=True
            )
            self.assertEqual(owner_syntax.returncode, 0, owner_syntax.stderr)

            runtime_command = cu6979._runtime_script("apply")
            encoded = re.search(r"printf %s ([A-Za-z0-9+/=]+) \| base64", runtime_command)
            self.assertIsNotNone(encoded)
            runtime_script = base64.b64decode(encoded.group(1)).decode()
            self.assertIn(cu6979.BUILD, runtime_script)
            self.assertIn("uname -m) == armv7l", runtime_script)
            runtime_syntax = subprocess.run(
                ["bash", "-n"], input=runtime_script, text=True, capture_output=True
            )
            self.assertEqual(runtime_syntax.returncode, 0, runtime_syntax.stderr)


if __name__ == "__main__":
    unittest.main()
