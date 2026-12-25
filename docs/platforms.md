# Platforms

<!-- agent-hint
covers: What differs on a Raspberry Pi, with rootless Podman, on macOS and on Windows.
source: compose/docker-compose.raspberrypi.yml, compose/.env-raspberrypi, compose/docker-compose.macos.yml, compose/docker-compose.windows.yml, compose/docker-compose.yml
generated: no
verify: python3 docs/check_examples.py
see: compose.md
-->

This page tells you which files and settings your host needs.

The images are built for `amd64` and `arm64`.

## Raspberry Pi

Start from the Raspberry Pi env file, then add the Raspberry Pi compose file.

```shell
cp .env-raspberrypi .env
docker compose --env-file .env -f docker-compose.yml -f docker-compose.raspberrypi.yml up -d
```

Edit `.env` before the second command. Check the folders, the time zone and the group ids. Read
a group id with `getent group gpio`.

The compose file does these things:

- It gives lower memory limits to the services of the base stack.
- It disables their health checks.
- It adds the `gpio`, `i2c` and `spi` groups to `ovos_core`, `ovos_phal` and `ovos_phal_admin`.

`.env-raspberrypi` sets `CORE_MEMORY_LIMIT=512M`. This replaces the `1G` default of the
Raspberry Pi compose file.

## Rootless Podman

The services set `userns_mode: keep-id` with the ids of the image user. The host user that runs
Podman then owns the files that the containers write, also when its user id is not 1000. This
does not apply to `ovos_phal_admin`, which runs as `root`.
Set `OVOS_USER_UID` and `OVOS_USER_GID` only for images that you built with other ids.

A rootless container cannot get a lower OOM score than the process that starts it. The message
bus asks for `-500`, so the start fails with a `Permission denied` error on
`/proc/self/oom_score_adj`. Set `OVOS_MESSAGEBUS_OOM_SCORE_ADJ` to the OOM score of your user
session. The
[OVOS installer](https://github.com/OpenVoiceOS/ovos-installer) writes this variable into `.env`
for rootless Podman.

## macOS

Use `docker-compose.macos.yml` in place of `docker-compose.yml`. Its services send sound to the
PulseAudio server of the host, at `docker.for.mac.host.internal` unless `PULSE_SERVER` names
another address. The sound services get no `/dev/snd` device and no D-Bus or PipeWire socket.

The host setup is in [README_MACOS.md](../README_MACOS.md).

## Windows

Use `docker-compose.windows.yml` in WSL2 in place of `docker-compose.yml`. Its sound services
use the PulseAudio server of WSLg and mount `/mnt/wslg/`. `ovos_audio` also mounts the D-Bus
socket in `XDG_RUNTIME_DIR`, so set that variable in `.env`.

The host setup is in [README_WINDOWS.md](../README_WINDOWS.md).

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](build.md)
