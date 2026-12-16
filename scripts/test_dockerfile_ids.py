#!/usr/bin/env python3
"""The images must build with any user id, not only 1000.

The user in the images is created in base/Dockerfile from the USER_UID and USER_GID build
arguments, and the compose files map the host user onto it. Anything else that writes the id
down (a cache mount owned by uid=1000, a useradd with no --uid) silently builds an image whose
user cannot write its own cache or home when the ids are changed, and nothing fails until then.

Run: python3 scripts/test_dockerfile_ids.py
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCKERFILES = sorted(p for p in ROOT.rglob("Dockerfile") if ".git" not in p.parts)
# A line of a Dockerfile, with its continuation lines joined.
INSTRUCTION = re.compile(r"^(?:[^\n]*\\\n)*[^\n]*$", re.M)


def instructions(text: str) -> list[str]:
    """Return the Dockerfile instructions, continuation lines joined, comments dropped."""
    out = []
    for block in INSTRUCTION.findall(text):
        joined = re.sub(r"\\\n\s*", " ", block).strip()
        if joined and not joined.startswith("#"):
            out.append(joined)
    return out


class DockerfileIdTests(unittest.TestCase):
    def test_there_are_dockerfiles_to_check(self):
        self.assertGreater(len(DOCKERFILES), 30)

    def test_no_dockerfile_writes_the_id_or_the_home_down(self):
        for path in DOCKERFILES:
            for line in instructions(path.read_text()):
                with self.subTest(dockerfile=str(path.relative_to(ROOT)), line=line[:80]):
                    self.assertNotRegex(line, r"\b(uid|gid)=\d+", "use ${USER_UID} and ${USER_GID}")
                    self.assertNotIn("/home/ovos", line, "use /home/${USER}")

    def test_every_useradd_and_groupadd_takes_the_ids(self):
        for path in DOCKERFILES:
            for line in instructions(path.read_text()):
                for command, flag in (("useradd", "--uid"), ("groupadd", "--gid")):
                    if re.search(rf"\b{command}\b", line):
                        with self.subTest(dockerfile=str(path.relative_to(ROOT)), command=command):
                            self.assertRegex(line, rf"{flag}\s+[\"']?\$\{{?USER_{'UID' if flag == '--uid' else 'GID'}\}}?")

    def test_a_dockerfile_that_uses_an_id_declares_it_as_an_argument(self):
        # An ARG is scoped to its stage: using ${USER_UID} without declaring it expands to nothing.
        for path in DOCKERFILES:
            text = path.read_text()
            lines = instructions(text)
            for name in ("USER_UID", "USER_GID"):
                used = any(re.search(rf"\$\{{?{name}\b", line) for line in lines if not line.startswith("ARG "))
                declared = any(re.match(rf"ARG {name}(=|$)", line) for line in lines)
                if used:
                    with self.subTest(dockerfile=str(path.relative_to(ROOT)), arg=name):
                        self.assertTrue(declared, f"{name} is used but not declared with ARG")

    def test_the_default_ids_agree_everywhere(self):
        for path in DOCKERFILES:
            for line in instructions(path.read_text()):
                match = re.match(r"ARG (USER_UID|USER_GID)=(\S+)", line)
                if match:
                    with self.subTest(dockerfile=str(path.relative_to(ROOT)), arg=match.group(1)):
                        self.assertEqual("1000", match.group(2))

    def test_bake_hands_the_same_ids_to_every_image(self):
        bake = (ROOT / "docker-bake.hcl").read_text()
        for name in ("USER_UID", "USER_GID"):
            self.assertRegex(bake, rf'variable "{name}"\s*\{{ default = "1000" \}}')
            self.assertRegex(bake, rf'{name}\s*=\s*"\$\{{{name}\}}"')

    def test_compose_maps_the_host_user_onto_the_image_user(self):
        for path in sorted((ROOT / "compose").glob("docker-compose*.yml")):
            for number, line in enumerate(path.read_text().splitlines(), 1):
                if "userns_mode" in line:
                    with self.subTest(compose=path.name, line=number):
                        self.assertIn("keep-id:uid=${OVOS_USER_UID:-1000},gid=${OVOS_USER_GID:-1000}", line)


if __name__ == "__main__":
    unittest.main()
