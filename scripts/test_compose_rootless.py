#!/usr/bin/env python3
"""The compose files must start under rootless Podman.

A container started by rootless Podman cannot lower its OOM score below the one of the
process that starts it, so a fixed negative oom_score_adj makes crun fail with "write to
/proc/self/oom_score_adj: Permission denied" (seen on Podman 5.8 with the message bus
at -500). The value is a variable, -500 by default, so Docker keeps the protection and the
installer gives rootless Podman a score it is allowed to set.

Run: python3 scripts/test_compose_rootless.py
"""
import re
import unittest
from pathlib import Path

import yaml

COMPOSE = sorted((Path(__file__).resolve().parent.parent / "compose").glob("docker-compose*.yml"))


class RootlessComposeTests(unittest.TestCase):
    def test_there_are_compose_files_to_check(self):
        self.assertGreaterEqual(len(COMPOSE), 8)

    def test_no_compose_file_writes_a_negative_oom_score_down(self):
        for path in COMPOSE:
            for number, line in enumerate(path.read_text().splitlines(), 1):
                if re.match(r"\s*oom_score_adj:\s*-\d+\s*$", line):
                    with self.subTest(compose=path.name, line=number):
                        self.fail("a negative oom_score_adj must be ${OVOS_MESSAGEBUS_OOM_SCORE_ADJ:--500}")

    def test_the_message_bus_score_is_a_variable_with_the_old_default(self):
        found = 0
        for path in COMPOSE:
            for line in path.read_text().splitlines():
                if "OVOS_MESSAGEBUS_OOM_SCORE_ADJ" in line:
                    found += 1
                    self.assertIn("${OVOS_MESSAGEBUS_OOM_SCORE_ADJ:--500}", line)
        self.assertGreaterEqual(found, 4)

    def test_every_healthcheck_has_a_command_or_is_disabled(self) -> None:
        """Podman refuses to create a container whose healthcheck has no command."""
        for path in COMPOSE:
            for name, service in (yaml.safe_load(path.read_text()).get("services") or {}).items():
                healthcheck = service.get("healthcheck")
                if healthcheck is not None:
                    with self.subTest(compose=path.name, service=name):
                        self.assertTrue(healthcheck.get("test") or healthcheck.get("disable"))


if __name__ == "__main__":
    unittest.main()
