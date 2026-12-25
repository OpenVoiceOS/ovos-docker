# Images

<!-- agent-hint
covers: The images, their parents and packages, registries, tags, the image user and the health checks.
source: docker-bake.hcl, base/Dockerfile, sound-base/Dockerfile, core/, audio/, listener/, messagebus/, cli/, phal/, phal-admin/, gui-websocket/, skills/skill-base/
generated: no
verify: python3 docs/check_examples.py
see: compose.md
-->

This page tells you what each image holds and how the images depend on each other.

All images of the Bake definition start from `ovos-base`: a Debian slim Python image with a virtual environment in
`/home/ovos/.venv` and [uv](https://github.com/astral-sh/uv). The arrows show which image each
one is built from.

```mermaid
graph LR
  base[ovos-base] --> sound[ovos-sound-base]
  base --> bus[ovos-messagebus]
  base --> cli[ovos-cli]
  base --> gui[ovos-gui-websocket]
  base --> sb[ovos-skill-base]
  sound --> core[ovos-core]
  sound --> audio[ovos-audio]
  sound --> listener[ovos-listener]
  sound --> phal[ovos-phal]
  phal --> admin[ovos-phal-admin]
  sb --> skills[ovos-skill-*]
```

## Image contents

Except in `ovos-base` and `ovos-sound-base`, the builds install the Python packages with the
constraints file of the channel, `constraints-<channel>.txt` from
[ovos-releases](https://github.com/OpenVoiceOS/ovos-releases).

| Image | Built from | Main Python packages |
|---|---|---|
| `ovos-base` | Python slim | `setuptools`, `websocket-client` |
| `ovos-sound-base` | `ovos-base` | `pyalsaaudio` |
| `ovos-core` | `ovos-sound-base` | `bitstruct`, `ovos-core`, `ovos-skill-boot-finished` |
| `ovos-audio` | `ovos-sound-base` | `ovos-audio`, `ovos-bidirectional-translation-plugin`, `ovos-tts-plugin-polly`, `ovos-workshop` |
| `ovos-listener` | `ovos-sound-base` | `ovos-dinkum-listener`, `ovos-vad-plugin-webrtcvad`, `ovos-vad-plugin-noise` |
| `ovos-messagebus` | `ovos-base` | `ovos-messagebus` |
| `ovos-cli` | `ovos-base` | `ovos-config`, `ovos-docs-viewer`, `ovos-plugin-manager`, `ovos-tui-client` |
| `ovos-phal` | `ovos-sound-base` | `ovos-PHAL`, `ovos-PHAL-plugin-ipgeo`, `pillow`, `RPi.GPIO`, `smbus2`, `spidev` |
| `ovos-phal-admin` | `ovos-phal` | the packages of `ovos-phal` |
| `ovos-gui-websocket` | `ovos-base` | `ovos-gui`, `ovos-gui-plugin-shell-companion`, `ovos-plugin-manager` |
| `ovos-skill-base` | `ovos-base` | `ovos-core`, `ovos-translate-server-plugin`, `ahocorasick-ner` |

The `ovos-sound-base` image also holds the ALSA, PulseAudio and PipeWire tools, `mpg123` and
`sox`. The `ovos-audio` image adds `mpv` and `espeak-ng`. The `ovos-phal` image adds `ddcutil`
and NetworkManager.

The `ovos-listener` image installs the listener plugin extras that the channel can resolve. In
the `alpha` channel the build also tries to install `ovos-stt-plugin-onnx-asr`, for speech
recognition on the device. The `testing` and `stable` builds do not.

Each skill has its own image, built from `ovos-skill-base`. The list is on the
[compose page](compose.md#skills).

## Registries and tags

| Registry | Example |
|---|---|
| Docker Hub | `docker.io/smartgic/ovos-core:stable` |
| GHCR mirror | `ghcr.io/openvoiceos/ovos-docker/ovos-core:stable` |

| Tag | Content |
|---|---|
| `alpha` | Built from `constraints-alpha.txt`, with prereleases |
| `testing` | Built from `constraints-testing.txt` |
| `stable` | Built from `constraints-stable.txt` |
| `latest` | The same image as `stable` |
| `<channel>-YYYYMMDD` | The channel image of one build day, for a rollback |

The label `io.openvoiceos.constraints.ref` names the `ovos-releases` commit that supplied the
constraints of an image.

## Image user

The images run as user `ovos`, with user id and group id 1000. The `USER_UID` and `USER_GID`
build arguments set these ids. `ovos-phal-admin` runs as `root`.

## Health checks

| Image | Health check |
|---|---|
| `ovos-core` | `ovos-hc -s skills` |
| `ovos-audio` | `ovos-hc -s audio` |
| `ovos-listener` | `ovos-hc -s voice` |
| `ovos-phal` | `ovos-hc -s PHAL` |
| `ovos-phal-admin` | `ovos-hc -s PHAL.admin` |
| `ovos-messagebus` | `curl` to port `8181` |
| `ovos-gui-websocket` | `curl` to port `18181` |
| skill images | `ovos-hc -s` with the skill id |

`ovos-base`, `ovos-sound-base`, `ovos-skill-base` and `ovos-cli` have no health check.

`ovos-hc` sends a readiness question on the message bus at `ws://127.0.0.1:8181/core`. Set
`OVOS_BUS_URL` to use another address. When the check of `ovos-messagebus` or
`ovos-gui-websocket` fails, it runs `kill 1` to stop the container. A compose file can replace
or disable these checks.

---
[← Prev](index.md) · [Home](index.md) · [Next →](compose.md)
