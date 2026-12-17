#!/usr/bin/env bash
# Runtime smoke test, executed inside a freshly built image (docker run … --entrypoint /bin/bash -s < smoke.sh).
# Proves the image can actually start: interpreter present, installed packages consistent, entrypoint
# script parses, the service binary it execs exists, the readiness probe's dependency imports.
set -euo pipefail

if ! command -v python > /dev/null; then
  echo "no python interpreter: not a Python image, nothing to check"
  exit 0
fi
python -V
pip check
python -c "import websocket"   # ovos-hc (HEALTHCHECK) dependency

# The user must own its home and its virtualenv, whatever ids the image was built with
# (USER_UID and USER_GID): the compose files map the host user onto it, so a home or a
# venv left to another id cannot be written to. An image that runs as root (phal-admin)
# can write to both whoever owns them, and inherits its venv from a non-root image.
if [ "$(id -u)" -eq 0 ]; then
  echo "image user is root: no ownership to check"
else
  for dir in "$HOME" "${VIRTUAL_ENV:-$HOME/.venv}"; do
    [ -d "$dir" ] || continue
    if [ "$(stat -c %u:%g "$dir")" != "$(id -u):$(id -g)" ]; then
      echo "$dir belongs to $(stat -c %u:%g "$dir"), not to the image user $(id -u):$(id -g)"
      exit 1
    fi
  done
  echo "image user $(id -u):$(id -g) owns its home and virtualenv"
fi

for f in /usr/local/bin/entrypoint.sh /usr/local/bin/skill-entrypoint.sh; do
  if [ -f "$f" ]; then
    bash -n "$f"
    echo "$f: syntax ok"
    bin=$(grep -oE '^exec [A-Za-z0-9_./-]+' "$f" | tail -1 | awk '{print $2}' || true)
    if [ -n "${bin:-}" ] && [ "$bin" != '"$@"' ]; then command -v "$bin" > /dev/null; echo "$f execs $bin: found"; fi
  fi
done

skill_id_file="${VIRTUAL_ENV:-/home/ovos/.venv}/ovos-skill-id"
# A skill image (SMOKE_SKILL=1, set by the workflow for every skill-* target but skill-base)
# must carry the helper and the id it saved at build time; without them it cannot start.
if [ "${SMOKE_SKILL:-0}" = 1 ]; then
  command -v ovos-skill-id > /dev/null || { echo "skill image without ovos-skill-id (is skill-base current?)"; exit 1; }
  [ -f "$skill_id_file" ] || { echo "skill image without a saved skill id ($skill_id_file)"; exit 1; }
fi
if command -v ovos-skill-id > /dev/null && [ -f "$skill_id_file" ]; then
  skill_id="$(ovos-skill-id)"
  command -v ovos-skill-launcher > /dev/null
  python -c "import ovos_workshop, ovos_bus_client"
  # The launcher finds the skill by the id its package registers. An id no package
  # registers makes the container exit at start ("unknown skill_id") and restart forever.
  python - "$skill_id" << 'REGISTERED'
import sys
from importlib.metadata import entry_points
wanted = sys.argv[1]
ids = sorted({ep.name for group in ("opm.skill", "ovos.plugin.skill") for ep in entry_points(group=group)})
if wanted not in ids:
    sys.exit(f"skill {wanted}: no installed package registers it; registered: {', '.join(ids) or 'none'}")
REGISTERED
  echo "skill ${skill_id}: launcher and workshop present, and its package registers that id"
fi
if [ -n "${SMOKE_BIN:-}" ]; then
  command -v "$SMOKE_BIN" > /dev/null
  echo "entrypoint binary ${SMOKE_BIN}: found"
fi
echo "smoke ok"
