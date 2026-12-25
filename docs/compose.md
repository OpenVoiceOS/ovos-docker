# Compose files

<!-- agent-hint
covers: Each compose file, its services, how to combine the files, the skills, HiveMind and the display files.
source: compose/, docker-bake.hcl, skills/, contract.yml
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page helps you to choose the compose files for your device and to start them.

Give each file to `docker compose` with `-f`. Run the commands in `compose/`, after you made
`.env` as the [README quickstart](../README.md#quickstart) shows.

```shell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.skills.yml -f docker-compose.skills-extra.yml up -d
```

Each service uses `network_mode: host`, so the containers reach each other through the network
of the host. The restart policy is `unless-stopped`.

## Files and services

| Compose file | Use | Services |
|---|---|---|
| `docker-compose.yml` | Linux base stack | `ovos_messagebus`, `ovos_phal`, `ovos_phal_admin`, `ovos_listener`, `ovos_audio`, `ovos_core`, `ovos_cli` |
| `docker-compose.macos.yml` | macOS base stack | `ovos_messagebus`, `ovos_phal`, `ovos_phal_admin`, `ovos_listener`, `ovos_audio`, `ovos_core`, `ovos_cli` |
| `docker-compose.windows.yml` | Windows base stack | `ovos_messagebus`, `ovos_phal`, `ovos_phal_admin`, `ovos_listener`, `ovos_audio`, `ovos_core`, `ovos_cli` |
| `docker-compose.server.yml` | Server without sound devices | `ovos_messagebus`, `ovos_core`, `hivemind_listener`, `hivemind_cli` |
| `docker-compose.raspberrypi.yml` | Addition to the Linux base stack | `ovos_messagebus`, `ovos_phal`, `ovos_phal_admin`, `ovos_listener`, `ovos_audio`, `ovos_core`, `ovos_cli` |
| `docker-compose.skills.yml` | Addition: skills | see [Skills](#skills) |
| `docker-compose.skills-extra.yml` | Addition: more skills | see [Skills](#skills) |
| `docker-compose.hivemind.yml` | Addition: HiveMind | `hivemind_listener`, `hivemind_cli` |
| `docker-compose.gui.yml` | Addition: display | `ovos_gui_websocket`, `ovos_gui`, `ovos_skill_homescreen` |
| `docker-compose.raspberrypi.gui.yml` | Addition to the display file on a Raspberry Pi | `ovos_gui_websocket`, `ovos_gui`, `ovos_skill_homescreen` |

A file marked as an addition does not start alone. Put a base stack before it. The skill files
also work after the server file. The server file has the HiveMind services itself.

The container name of each service is the service name.

## Skills

Each skill runs in its own container with `ovos-skill-launcher`. A skill container depends on
`ovos_core`.

| Image | Python package | Compose file |
|---|---|---|
| `ovos-skill-alerts` | `ovos-skill-alerts` | `docker-compose.skills.yml` |
| `ovos-skill-date-time` | `ovos-skill-date-time` | `docker-compose.skills.yml` |
| `ovos-skill-duckduckgo` | `ovos-skill-ddg` | `docker-compose.skills.yml` |
| `ovos-skill-fallback-unknown` | `ovos-skill-fallback-unknown` | `docker-compose.skills.yml` |
| `ovos-skill-ggwave` | `ovos-skill-ggwave` | `docker-compose.skills.yml` |
| `ovos-skill-hello-world` | `ovos-skill-hello-world` | `docker-compose.skills.yml` |
| `ovos-skill-personal` | `ovos-skill-personal` | `docker-compose.skills.yml` |
| `ovos-skill-volume` | `ovos-skill-volume` | `docker-compose.skills.yml` |
| `ovos-skill-weather` | `ovos-skill-weather` | `docker-compose.skills.yml` |
| `ovos-skill-wikipedia` | `ovos-skill-wikipedia` | `docker-compose.skills.yml` |
| `ovos-skill-wordnet` | `ovos-skill-wordnet` | `docker-compose.skills.yml` |
| `ovos-skill-camera` | `ovos-skill-camera` | `docker-compose.skills-extra.yml` |
| `ovos-skill-easter-eggs` | `skill-easter-eggs` | `docker-compose.skills-extra.yml` |
| `ovos-skill-homeassistant` | `skill-homeassistant` | `docker-compose.skills-extra.yml` |
| `ovos-skill-jokes` | `ovos-skill-icanhazdadjokes` | `docker-compose.skills-extra.yml` |
| `ovos-skill-parrot` | `ovos-skill-parrot` | `docker-compose.skills-extra.yml` |
| `ovos-skill-randomness` | `ovos-skill-randomness` | `docker-compose.skills-extra.yml` |
| `ovos-skill-wikihow` | `ovos-skill-wikihow` | `docker-compose.skills-extra.yml` |
| `ovos-skill-wolfie` | `ovos-skill-wolfie` | `docker-compose.skills-extra.yml` |
| `ovos-skill-tunein` | `ovos-skill-tunein` | none |

## HiveMind

This repository does not build the HiveMind images. The compose files pull
`hivemind-listener` and `hivemind-cli`, which
[hivemind-docker](https://github.com/JarbasHiveMind/hivemind-docker) builds. A satellite
connects to `hivemind_listener`. Use `hivemind_cli` to run the HiveMind commands:

```shell
docker exec -it hivemind_cli bash
```

The two containers share the volumes `hivemind_core_config` and `hivemind_core_share`. These
volumes keep the server settings and the client database. The health check of
`hivemind_listener` reads the ports from `server.json`, and uses `5678` when the file sets no
transport.

Set the `HIVEMIND_...` variables in `.env` before you start these services.

To add HiveMind to the Linux stack:

```shell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.hivemind.yml up -d
```

To run a server without sound devices:

```shell
docker compose --env-file .env -f docker-compose.server.yml -f docker-compose.skills.yml up -d
```

## Display files

`docker-compose.gui.yml` names the images `ovos-gui-shell` and `ovos-skill-homescreen`. No
Bake target builds them, so no workflow of this repository publishes or updates them. The
`ovos-gui-websocket` image does have a Bake target.

The Dockerfiles are in `gui/` and `skills/skill-homescreen/`.

---
[← Prev](images.md) · [Home](index.md) · [Next →](configuration.md)
