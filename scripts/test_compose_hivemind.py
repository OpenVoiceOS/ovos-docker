#!/usr/bin/env python3
"""hivemind-core's own data must outlive its containers, and be the same in both.

hivemind-core keeps server.json in ~/.config/hivemind-core and the client database in
~/.local/share/hivemind-core. Without a volume on each, a recreated container comes back
with default settings (listening on 0.0.0.0) and no paired satellites, and hivemind_cli
edits a database the listener never reads.

Run: python3 scripts/test_compose_hivemind.py
"""
import unittest
from pathlib import Path

import yaml

COMPOSE = Path(__file__).resolve().parent.parent / "compose"
FILES = ("docker-compose.hivemind.yml", "docker-compose.server.yml")
SERVICES = ("hivemind_listener", "hivemind_cli")
MOUNTS = {
    "hivemind_core_config": "/home/${HIVEMIND_USER}/.config/hivemind-core",
    "hivemind_core_share": "/home/${HIVEMIND_USER}/.local/share/hivemind-core",
}


class HiveMindVolumeTests(unittest.TestCase):
    """Both HiveMind containers mount the same named volumes for hivemind-core's data."""

    def test_listener_and_cli_mount_both_volumes(self) -> None:
        for name in FILES:
            services = yaml.safe_load((COMPOSE / name).read_text())["services"]
            for service in SERVICES:
                for volume, target in MOUNTS.items():
                    with self.subTest(compose=name, service=service, volume=volume):
                        self.assertIn(f"{volume}:{target}", services[service]["volumes"])

    def test_the_volumes_are_declared_with_a_fixed_name(self) -> None:
        for name in FILES:
            declared = yaml.safe_load((COMPOSE / name).read_text())["volumes"]
            for volume in MOUNTS:
                with self.subTest(compose=name, volume=volume):
                    self.assertEqual(declared[volume]["name"], volume)


if __name__ == "__main__":
    unittest.main()
