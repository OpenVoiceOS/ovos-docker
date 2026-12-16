#!/usr/bin/env python3
"""The HiveMind listener's healthcheck must pass for a listening hub, and only then.

It used to run "pgrep -f hivemind-listener": the image has no pgrep, and the process is
called "hivemind-core listen". The check is now a small Python program in the compose
files; it is run here as written, against real sockets.

Run: python3 scripts/test_compose_healthcheck.py
"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Optional

import yaml

COMPOSE = Path(__file__).resolve().parent.parent / "compose"
FILES = ("docker-compose.hivemind.yml", "docker-compose.server.yml")


def healthcheck(name: str) -> list:
    """The listener's healthcheck command in one compose file."""
    services = yaml.safe_load((COMPOSE / name).read_text())["services"]
    return services["hivemind_listener"]["healthcheck"]["test"]


class ListenerHealthcheckTests(unittest.TestCase):
    """Run the healthcheck with a temporary home directory and server.json."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        # json_database is in the image, not necessarily on the machine running this.
        (self.home / "json_database.py").write_text(
            "import json\n"
            "def load_commented_json(path):\n"
            "    with open(path) as f:\n"
            "        return json.load(f)\n")
        (self.home / ".config" / "hivemind-core").mkdir(parents=True)
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen(16)
        self.addCleanup(listener.close)
        self.open_port = listener.getsockname()[1]
        unused = socket.socket()
        unused.bind(("127.0.0.1", 0))  # bound but not listening: connections are refused
        self.addCleanup(unused.close)
        self.closed_port = unused.getsockname()[1]

    def check(self, transports: Optional[dict]) -> int:
        """Exit code of the healthcheck for the given network_protocol block."""
        if transports is not None:
            path = self.home / ".config" / "hivemind-core" / "server.json"
            path.write_text(json.dumps({"network_protocol": transports}))
        script = healthcheck(FILES[0])[3]
        env = {**os.environ, "HOME": str(self.home), "PYTHONPATH": str(self.home)}
        return subprocess.run([sys.executable, "-c", script], env=env,
                              capture_output=True, timeout=30).returncode

    def test_both_compose_files_run_the_same_check(self) -> None:
        self.assertEqual(healthcheck(FILES[0]), healthcheck(FILES[1]))
        self.assertEqual(healthcheck(FILES[0])[:3], ["CMD", "python3", "-c"])

    def test_healthy_on_the_configured_address(self) -> None:
        self.assertEqual(self.check({"ws": {"host": "127.0.0.1", "port": self.open_port}}), 0)

    def test_a_wildcard_bind_is_probed_on_loopback(self) -> None:
        self.assertEqual(self.check({"ws": {"host": "0.0.0.0", "port": self.open_port}}), 0)

    def test_unhealthy_when_nothing_listens(self) -> None:
        self.assertEqual(self.check({"ws": {"host": "127.0.0.1", "port": self.closed_port}}), 1)

    def test_one_working_transport_is_enough(self) -> None:
        self.assertEqual(self.check({
            "http": {"host": "127.0.0.1", "port": self.closed_port},
            "ws": {"host": "127.0.0.1", "port": self.open_port},
        }), 0)


if __name__ == "__main__":
    unittest.main()
