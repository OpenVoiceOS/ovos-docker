# ovos-docker

Dockerfiles, a Docker Buildx Bake definition and compose files for the Open Voice OS container
images. This is not a Python package.

## Map

| Path | Content |
|---|---|
| `docker-bake.hcl` | Targets, groups, the `SKILLS` list, build variables |
| `base/`, `sound-base/`, `skills/skill-base/` | Parent images |
| `core/`, `audio/`, `listener/`, `messagebus/`, `cli/`, `phal/`, `phal-admin/`, `gui-websocket/` | Service images |
| `skills/skill-*/` | One Dockerfile for each skill |
| `gui/` | Display Dockerfiles with no Bake target |
| `compose/` | Compose files and env files |
| `contract.yml` | The interface that other projects use, made from `compose/` |
| `scripts/` | `bake.sh`, `affected.py`, `contract.py`, the tests and `ci/` |
| `.github/workflows/` | Build, publish and check workflows |
| `docs/` | Reference pages. Start at `docs/index.md` |

## Tests

`.github/workflows/pull-request.yml` runs these, after it installs PyYAML.

```shell
python3 scripts/contract.py
python3 scripts/test_contract.py
python3 scripts/test_compose_healthcheck.py
python3 scripts/test_dockerfile_ids.py
python3 scripts/test_compose_rootless.py
python3 scripts/test_compose_hivemind.py
python3 scripts/test_smoke.py
```

The same workflow builds the affected targets with no push. No workflow runs the docs check:

```shell
python3 docs/check_examples.py
```

## Rules that the tests and the build enforce

- After a change in `compose/`, run `python3 scripts/contract.py --write`.
- No Dockerfile writes `/home/ovos` or a numeric user id. Use `/home/${USER}`, `${USER_UID}`
  and `${USER_GID}`. `useradd` and `groupadd` take these ids. The default ids are 1000.
- Each `userns_mode` line maps to `OVOS_USER_UID` and `OVOS_USER_GID`.
- `oom_score_adj` of the message bus is `${OVOS_MESSAGEBUS_OOM_SCORE_ADJ:--500}`. No compose
  file writes a negative number.
- Each compose health check has a command, or is disabled.
- The `hivemind_listener` health check is the same in `docker-compose.hivemind.yml` and
  `docker-compose.server.yml`.
- `hivemind_listener` and `hivemind_cli` mount the volumes of `hivemind-core`.
- A skill image registers exactly one skill id, and `ovos-skill-id --save` records it.
