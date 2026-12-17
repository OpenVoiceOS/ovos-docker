#!/usr/bin/env python3
"""The ownership rule of scripts/ci/smoke.sh.

A non-root image user must own its home and its virtualenv. An image that runs as root
(phal-admin) inherits a virtualenv owned by the non-root user of the image it is built
from, and must pass.

Run: python3 scripts/test_smoke.py
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SMOKE = Path(__file__).resolve().parent / "ci" / "smoke.sh"


class SmokeOwnershipTests(unittest.TestCase):
    """Runs smoke.sh with stubbed python, pip, id and stat."""

    def run_smoke(self, user: str, home_owner: str, venv_owner: str) -> subprocess.CompletedProcess:
        """Run the script as `user` (uid:gid), with the given owners for home and venv."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir, home, venv = root / "bin", root / "home", root / "venv"
            for directory in (bin_dir, home, venv):
                directory.mkdir()
            uid, gid = user.split(":")
            stubs = {
                "python": "exit 0",
                "pip": "exit 0",
                "id": f'[ "$1" = -u ] && echo {uid} || echo {gid}',
                "stat": f'[ "$3" = "{venv}" ] && echo {venv_owner} || echo {home_owner}',
            }
            for name, body in stubs.items():
                stub = bin_dir / name
                stub.write_text(f"#!/bin/sh\n{body}\n")
                stub.chmod(0o755)
            env = {
                "PATH": f"{bin_dir}{os.pathsep}/usr/bin{os.pathsep}/bin",
                "HOME": str(home),
                "VIRTUAL_ENV": str(venv),
            }
            return subprocess.run(["bash", str(SMOKE)], env=env, capture_output=True, text=True)

    def test_user_owning_home_and_venv_passes(self) -> None:
        result = self.run_smoke("1000:1000", "1000:1000", "1000:1000")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_user_not_owning_venv_fails(self) -> None:
        result = self.run_smoke("1000:1000", "1000:1000", "0:0")
        self.assertEqual(result.returncode, 1)
        self.assertIn("belongs to 0:0, not to the image user 1000:1000", result.stdout)

    def test_user_not_owning_home_fails(self) -> None:
        result = self.run_smoke("1000:1000", "1001:1001", "1000:1000")
        self.assertEqual(result.returncode, 1)
        self.assertIn("belongs to 1001:1001, not to the image user 1000:1000", result.stdout)

    def test_root_image_with_an_inherited_venv_passes(self) -> None:
        result = self.run_smoke("0:0", "0:0", "1000:1000")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("image user is root", result.stdout)


if __name__ == "__main__":
    unittest.main()
