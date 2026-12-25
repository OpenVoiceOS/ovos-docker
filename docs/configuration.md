# Configuration

<!-- agent-hint
covers: The variables of the compose files, the volumes, plugin list files, local skills, sound and the terminal client.
source: compose/, core/files/entrypoint.sh, audio/files/entrypoint.sh, listener/files/entrypoint.sh, phal/files/entrypoint.sh, phal-admin/files/entrypoint.sh, cli/Dockerfile
generated: no
verify: python3 docs/check_examples.py
see: compose.md
-->

This page lists what you can set for the containers and where each service reads it.

Put your `mycroft.conf` in the folder that `OVOS_CONFIG_FOLDER` names. The compose files mount
this folder at `/home/ovos/.config/mycroft`. Keep `OVOS_USER=ovos`, the user inside the
images. Keep `HIVEMIND_USER=hivemind`, the user inside the HiveMind images.

`ovos_phal_admin` runs as `root`, and its home is `/root`. The compose files mount your folders
under `/home/ovos`, so this service does not read your `mycroft.conf`.

## Variables

Set these variables in `.env`. "none" shows that the compose files give no default. The compose
files read no other variable.

| Variable | Default | What it sets |
|---|---|---|
| `VERSION` | none | Image tag of each service |
| `PULL_POLICY` | `always` | When compose pulls an image |
| `TZ` | `UTC` | Time zone of each service |
| `OVOS_USER` | none | User name in the mount paths |
| `OVOS_CONFIG_FOLDER` | none | Folder with `mycroft.conf` and the list files |
| `OVOS_CONFIG_PHAL_FOLDER` | none | Folder mounted at `~/.config/OpenVoiceOS` in the Linux PHAL services |
| `OVOS_PERSONA_FOLDER` | none | Persona files of `ovos_core` |
| `OVOS_SHARE_FOLDER` | none | Data folder of `ovos_core`, with your local skills |
| `TMP_FOLDER` | none | Shared `/tmp/mycroft` of the services |
| `XDG_RUNTIME_DIR` | none | Folder of the sound and D-Bus sockets on the host |
| `PULSE_SERVER` | `docker.for.mac.host.internal`, `/mnt/wslg/PulseServer` | Sound server address on macOS and on Windows |
| `OVOS_USER_UID` | `1000` | User id of the image user, for rootless Podman |
| `OVOS_USER_GID` | `1000` | Group id of the image user, for rootless Podman |
| `OVOS_MESSAGEBUS_OOM_SCORE_ADJ` | `-500` | OOM score adjustment of the message bus |
| `STANDARD_MEMORY_LIMIT` | `1G`, `512M` | Memory limit of most services |
| `LISTENER_MEMORY_LIMIT` | `STANDARD_MEMORY_LIMIT` | Memory limit of `ovos_listener` |
| `AUDIO_MEMORY_LIMIT` | `STANDARD_MEMORY_LIMIT` | Memory limit of `ovos_audio` |
| `CORE_MEMORY_LIMIT` | `2G`, `1G` | Memory limit of `ovos_core` |
| `LIGHT_MEMORY_LIMIT` | `512M`, `256M` | Memory limit of skills and HiveMind services, and on a Raspberry Pi of `ovos_cli` and `ovos_phal_admin` |
| `GUI_MEMORY_LIMIT` | `1G` | Memory limit of `ovos_gui` |
| `HIVEMIND_USER` | none | User name in the HiveMind mount paths |
| `HIVEMIND_CONFIG_FOLDER` | none | HiveMind configuration folder |
| `HIVEMIND_SHARE_FOLDER` | none | HiveMind data folder |
| `GPIO_GID` | none | `gpio` group id on a Raspberry Pi |
| `I2C_GID` | none | `i2c` group id on a Raspberry Pi |
| `SPI_GID` | none | `spi` group id on a Raspberry Pi |
| `INPUT_GID` | none | `input` group id for the display |
| `RENDER_GID` | none | `render` group id for the display |
| `VIDEO_GID` | none | `video` group id for the display |
| `DISPLAY` | none | X11 display |
| `WAYLAND_DISPLAY` | none | Wayland display |
| `QT_QPA_PLATFORM` | none | Qt platform of the display |
| `QT_QPA_EGLFS_INTEGRATION` | none | Qt EGLFS integration |
| `QT_QPA_EGLFS_KMS_CONFIG` | none | Qt EGLFS KMS file |

Where a row has two memory values, the second one is from the Raspberry Pi file. Some env
files also hold lines that no compose file reads. These lines have no effect.

## Volumes

The compose files keep this data in named volumes: wake word models (`ovos_models`), Vosk
models (`ovos_vosk`), on-device speech models (`ovos_stt_models`, `ovos_tts_models`), saved
recordings (`ovos_listener_records`), the speech cache (`ovos_tts_cache`), NLTK data
(`ovos_nltk`) and service state (`ovos_local_state`). The volumes stay when you make the
containers again.

## Add Python packages at start

Put a list file in `OVOS_CONFIG_FOLDER`. The format is that of a pip requirements file. The
container installs the list with the constraints of its channel, so it needs the internet. A
failed install stops the container.

| File | Container |
|---|---|
| `skills.list` | `ovos_core` |
| `audio.list` | `ovos_audio` |
| `listener.list` | `ovos_listener` |
| `phal.list` | `ovos_phal` |
| `phal_admin.list` | `ovos_phal_admin` |

The compose files do not mount `phal_admin.list` where `ovos_phal_admin` looks for it, which
is `/root/.config/mycroft`.

Do not make `tts.list` or `stt.list`. The entrypoints find these files, but install from
`audio.list` and `listener.list`.

A container installs a list only when the list differs from the copy in the volume
`ovos_local_state`. A container that you make again keeps the copy and loses the packages
([issue 220](https://github.com/OpenVoiceOS/ovos-docker/issues/220)). To install the list
again, delete the state file of the container and restart it. The state files are
`skills.state`, `audio.state`, `listener.state` and `phal.state`.

```shell
docker exec ovos_core rm /home/ovos/.local/state/mycroft/skills.state
docker restart ovos_core
```

## Local skills

Copy the folder of your skill into `skills/` under `OVOS_SHARE_FOLDER`. At each start,
`ovos_core` installs the `requirements.txt` of each folder, then runs `uv pip install .` in it.
Restart `ovos_core` after you add a skill.

## Sound

On Linux, the sound services mount the PulseAudio and PipeWire sockets of `XDG_RUNTIME_DIR` and
the file `~/.config/pulse/cookie` of the host. At start, `ovos_core`, `ovos_audio`,
`ovos_listener` and `ovos_phal` detect PipeWire or PulseAudio and write `~/.asoundrc`. To use your own ALSA setup,
put a file named `asoundrc`, with no dot, in `OVOS_CONFIG_FOLDER`.

## Terminal client

The `ovos-cli` image holds
[ovos-tui-client](https://github.com/andlo/ovos-tui-client). With it you type to OVOS without
a microphone.

```shell
docker exec -it ovos_cli ovos-tui
```

---
[← Prev](compose.md) · [Home](index.md) · [Next →](platforms.md)
