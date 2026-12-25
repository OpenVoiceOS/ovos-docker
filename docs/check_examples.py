#!/usr/bin/env python3
"""Compare README.md, AGENTS.md and docs/ with the source files. Standard library only."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def check(what, documented, actual):
    print(f"{what}: {len(actual)} in the source, {'equal' if documented == actual else 'DIFFERENT'}")
    if documented != actual:
        failures.append(f"{what}:\n  documented {documented}\n  source     {actual}")


def rows(page, first_header):
    """Return the cells of the table of `page` whose first header cell is `first_header`."""
    lines = read(page).splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(f"| {first_header} |"))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([cell.strip() for cell in line.strip("|").split("|")])
    return out


def ticks(cell):
    return re.findall(r"`([^`]+)`", cell)


def compose_text(path):
    return "\n".join(l for l in path.read_text().splitlines() if not l.lstrip().startswith("#"))


bake = read("docker-bake.hcl")
skills = re.findall(r'"([a-z-]+)"', re.search(r'variable "SKILLS" \{\s*default = \[(.*?)\]', bake, re.S).group(1))
targets = re.findall(r'^target "([a-z-]+)"', bake, re.M)
targets = [t for t in targets if t not in ("common", "skill")] + [f"skill-{s}" for s in skills]
check("index.md image target count",
      re.findall(r"has (\d+) image targets", read("docs/index.md")), [str(len(targets))])

# services of each compose file
compose = {p.name: compose_text(p) for p in sorted((ROOT / "compose").glob("docker-compose*.yml"))}
services = {name: re.findall(r"^  ([a-z_]+):\n", text.split("\nservices:\n", 1)[1], re.M)
            for name, text in compose.items()}
table = {ticks(r[0])[0]: r[2] for r in rows("docs/compose.md", "Compose file")}
check("compose.md compose files", sorted(table), sorted(compose))
for name, cell in table.items():
    if "Skills" not in cell:
        check(f"compose.md services of {name}", sorted(ticks(cell)), sorted(services[name]))

# skill images
documented = {}
for image, package, where in rows("docs/compose.md", "Image"):
    documented[ticks(image)[0]] = (ticks(package)[0], ticks(where)[0] if ticks(where) else where)
actual = {}
for skill in skills:
    dockerfile = read(f"skills/skill-{skill}/Dockerfile")
    package = re.search(r"uv pip install (?:--prerelease=\S+ )?((?:ovos-)?skill-[a-z-]+)", dockerfile)
    files = [n for n, text in compose.items() if f"/ovos-skill-{skill}:" in text]
    actual[f"ovos-skill-{skill}"] = (package.group(1), files[0] if files else "none")
check("compose.md skill images", documented, actual)

# variables of the compose files and their defaults
defaults = {}
for text in compose.values():
    for name, default in re.findall(r"\$\{([A-Z0-9_]+)(?::-(\$\{[^}]*\}[^}]*|[^}]*))?\}", text):
        defaults.setdefault(name, set())
        if default:
            inner = re.match(r"\$\{([A-Z0-9_]+)", default)
            defaults[name].add(inner.group(1) if inner else default)
    for name in re.findall(r"\$\{[A-Z0-9_]+:-\$\{([A-Z0-9_]+)", text):
        defaults.setdefault(name, set())
documented = {ticks(r[0])[0]: set(ticks(r[1])) for r in rows("docs/configuration.md", "Variable")}
check("configuration.md compose variables and defaults",
      dict(sorted(documented.items())), dict(sorted(defaults.items())))

# compose files and env files that README.md and platforms.md name
known = set(compose) | {p.name for p in (ROOT / "compose").glob(".env*")} | {".env"}
for page in ("README.md", "docs/platforms.md"):
    named = sorted(set(re.findall(r"docker-compose[\w.-]*\.yml|(?<![\w.])\.env[\w.-]*\w|(?<![\w.])\.env\b", read(page))))
    check(f"{page} compose and env files", named, [n for n in named if n in known])

# settings of the Raspberry Pi env file that platforms.md names
settings = re.findall(r"`([A-Z_]+=[^`\s]+)`", read("docs/platforms.md"))
env_lines = read("compose/.env-raspberrypi").splitlines()
check("docs/platforms.md env settings", settings, [s for s in settings if s in env_lines])

# image references of README.md
workflow = read(".github/workflows/build-images.yml")
channels = re.search(r"options: \[(alpha[^\]]*)\]", workflow).group(1).split(", ") + ["latest"]
registries = [re.search(r'^variable "REGISTRY"\s*\{ default = "([^"]+)"', bake, re.M).group(1),
              re.search(r"default: (ghcr\.io/\S+)", workflow).group(1)]
published = {f"{r}/ovos-{t}:{c}" for r in registries for t in targets for c in channels}
named = re.findall(r"(?:docker|ghcr)\.io/[\w./-]+:\w+", read("README.md"))
check("README.md image references", named, [n for n in named if n in published])

# list files of the entrypoints
actual = {}
for container, path in (("ovos_core", "core"), ("ovos_audio", "audio"), ("ovos_listener", "listener"),
                        ("ovos_phal", "phal"), ("ovos_phal_admin", "phal-admin")):
    text = read(f"{path}/files/entrypoint.sh")
    for name in re.findall(r'\.config/mycroft/([a-z_]+\.list)"', text):
        if name not in ("tts.list", "stt.list"):
            actual[name] = container
documented = {ticks(r[0])[0]: ticks(r[1])[0] for r in rows("docs/configuration.md", "File")}
check("configuration.md list files", documented, actual)

# image packages
documented = {ticks(r[0])[0]: ticks(r[2]) for r in rows("docs/images.md", "Image") if ticks(r[2])}
for image, packages in documented.items():
    directory = image.removeprefix("ovos-")
    if directory == "skill-base":
        directory = "skills/skill-base"
    if image == "ovos-phal-admin":
        continue
    requirements = ROOT / directory / "files" / "requirements.txt"
    listed = []
    if requirements.exists():
        for line in requirements.read_text().splitlines():
            line = line.split("#")[0].strip()
            if line:
                name = line.rstrip("/").rsplit("/", 1)[-1].removesuffix(".git")
                listed.append(name.split("[")[0])
    else:
        dockerfile = read(f"{directory}/Dockerfile")
        source = "\n".join(l for l in dockerfile.splitlines() if not l.lstrip().startswith("#"))
        if image == "ovos-base":
            listed = re.findall(r'uv pip install "([a-z]+)[<"]', source) + re.findall(r'" (websocket-client)', source)
        elif image == "ovos-sound-base":
            listed = re.findall(r"pip wheel (\w+)", source)
        elif image == "ovos-messagebus":
            listed = re.findall(r"uv pip install ([a-z-]+) -c", source)
        elif image == "ovos-skill-base":
            listed = ["ovos-core"] + re.search(r'"\$\{core_extra\}" (.*?) -c', source).group(1).split()
    check(f"images.md packages of {image}", sorted(packages), sorted(set(listed)))

# image parents
contexts = {}
for name, body in re.findall(r'^target "([a-z-]+)" \{(.*?)^\}', bake, re.M | re.S):
    parent = re.search(r'contexts\s*=\s*\{ "(ovos-[a-z-]+)"', body)
    if name not in ("common", "skill"):
        contexts[f"ovos-{name}"] = parent.group(1) if parent else "Python slim"
documented = {ticks(r[0])[0]: (ticks(r[1]) or [r[1]])[0] for r in rows("docs/images.md", "Image")}
check("images.md image parents", dict(sorted(documented.items())), dict(sorted(contexts.items())))

# health checks
actual = {}
for target in targets:
    directory = {"skill-base": "skills/skill-base"}.get(target, f"skills/{target}" if target.startswith("skill-") else target)
    match = re.search(r"^HEALTHCHECK[^\n]*\\\n\s*CMD (.*)$", read(f"{directory}/Dockerfile"), re.M)
    if not match:
        continue
    command = match.group(1)
    if target.startswith("skill-"):
        key, value = "skill images", "ovos-hc -s" if command.startswith('ovos-hc -s "$(ovos-skill-id)"') else command
    elif command.startswith("curl"):
        key, value = f"ovos-{target}", re.search(r"127\.0\.0\.1:(\d+)", command).group(1)
    else:
        key, value = f"ovos-{target}", command.split(" ||")[0]
    actual[key] = value
documented = {}
lines = read("docs/images.md").split("## Health checks", 1)[1]
for line in lines.splitlines():
    if line.startswith("| ") and not line.startswith("| Image") and not line.startswith("|---"):
        image, probe = [c.strip() for c in line.strip("|").split("|")]
        key = ticks(image)[0] if ticks(image) else image
        documented[key] = ticks(probe)[-1]
check("images.md health checks", dict(sorted(documented.items())), dict(sorted(actual.items())))

# build variables
script = read("scripts/bake.sh")
actual = dict(re.findall(r'^variable "([A-Z_]+)"\s*\{ default = "([^"]*)" \}', bake, re.M))
actual.update(re.findall(r'^([A-Z_]+)="\$\{[A-Z_]+:-([^}$]*)\}"', script, re.M))
documented = {ticks(r[0])[0]: (ticks(r[1]) or [""])[0] for r in rows("docs/build.md", "Variable")}
# Not rows of the table: VERSION has its own paragraph, bake.sh sets BUILD_DATE and GIT_SHA,
# and options set PUSH, LOAD and CACHE_FROM.
not_in_table = {"VERSION", "BUILD_DATE", "GIT_SHA", "PUSH", "LOAD", "CACHE_FROM"}
check("build.md variable defaults", dict(sorted(documented.items())),
      {name: value for name, value in sorted(actual.items()) if name not in not_in_table})

# options of bake.sh
documented = [option for r in rows("docs/build.md", "Option") for option in ticks(r[0])]
case = script.split('case "$1" in', 1)[1].split("esac", 1)[0]
actual = [o for group in re.findall(r"^\s*(-[^)*]*)\)", case, re.M) for o in group.split("|")]
check("build.md bake.sh options", sorted(documented), sorted(actual))

# workflows
documented = sorted(ticks(r[0])[0] for r in rows("docs/publishing.md", "Workflow"))
check("publishing.md workflows", documented, sorted(p.name for p in (ROOT / ".github/workflows").glob("*.yml")))
crons = []
for name in ("on-constraints.yml", "scheduled-rebuild.yml"):
    crons += re.findall(r'cron: "([^"]+)"', read(f".github/workflows/{name}"))
check("publishing.md schedules", sorted(re.findall(r"`([\d*]+(?: [\d*]+){4})`", read("docs/publishing.md"))), sorted(crons))

# test commands of the pull request workflow
check("AGENTS.md test commands",
      re.findall(r"^python3 (scripts/\S+)$", read("AGENTS.md"), re.M),
      re.findall(r"run: python3 (scripts/\S+)$", read(".github/workflows/pull-request.yml"), re.M))

if failures:
    print("\n".join(failures))
    sys.exit(1)
print("all lists match the source")
