# Open Voice OS container images

<!-- agent-hint
covers: What the repository builds, how to start the stack with compose, and where each page is.
source: docker-bake.hcl, compose/, contract.yml, .github/workflows/build-images.yml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

[![Registry](https://img.shields.io/badge/Registry-docker.io%2Fsmartgic-2e7d32)](https://hub.docker.com/u/smartgic)
[![Chat](https://img.shields.io/matrix/openvoiceos:matrix.org)](https://matrix.to/#/#OpenVoiceOS:matrix.org)
[![Codacy Badge](https://app.codacy.com/project/badge/Grade/ebeee74fb69f43b0b255416208f884de)](https://app.codacy.com/gh/OpenVoiceOS/ovos-docker/dashboard?utm_source=gh&utm_medium=referral&utm_content=&utm_campaign=Badge_grade)

[![Open Voice OS logo](https://openvoiceos.github.io/ovos-docker/assets/logo.png)](https://openvoiceos.org/)

This repository holds the Dockerfiles, the Docker Buildx Bake definition and the compose files
for the container images of [Open Voice OS](https://openvoiceos.org/), an open-source voice
assistant platform. Each service and each skill has its own image. GitHub Actions builds the
images for `amd64` and `arm64`.

## Run images

The images run on Docker and on Podman.

- Docker: `docker pull docker.io/smartgic/ovos-core:stable`
- Podman: `podman pull docker.io/smartgic/ovos-core:stable`

The tag is the release channel: `alpha`, `testing` or `stable`. `latest` is the same image as
`stable`. The same images are on the mirror `ghcr.io/openvoiceos/ovos-docker`, for example
`ghcr.io/openvoiceos/ovos-docker/ovos-core:stable`.

## Quickstart

This starts the core services and the first set of skills on Linux. The host needs a running
PulseAudio or PipeWire server.

```shell
git clone https://github.com/OpenVoiceOS/ovos-docker.git
cd ovos-docker/compose
cp .env.example .env
mkdir -p ~/ovos/config/phal ~/ovos/config/persona ~/ovos/share ~/ovos/tmp
```

Edit `.env`. Set each `OVOS_..._FOLDER` and `TMP_FOLDER` to the full path of the folders that
you made. Set `XDG_RUNTIME_DIR` to the value of your user. Set `VERSION` to the channel that
you want. The containers run as user id 1000 (`ovos_phal_admin` runs as `root`), so with Docker
that user needs read and write access to the folders.

```shell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.skills.yml up -d
```

For a Raspberry Pi, macOS or Windows, read [Platforms](docs/platforms.md) first.

## Documentation

| Page | What you get there |
|---|---|
| [Images](docs/images.md) | The image list, what each image holds, tags and health checks |
| [Compose files](docs/compose.md) | The stacks, their services and their skills |
| [Configuration](docs/configuration.md) | Variables, plugin lists, local skills, sound and the terminal client |
| [Platforms](docs/platforms.md) | Raspberry Pi, rootless Podman, macOS and Windows |
| [Build](docs/build.md) | Local builds, build variables and how to add a skill image |
| [Publishing](docs/publishing.md) | The workflows that build, check, sign and publish |
| [Running OVOS in Containers](https://openvoiceos.github.io/beta-technical-manual/docker-deployment/) | The OVOS technical manual: networking, server and satellite layouts, speech containers |
| [Container documentation site](https://openvoiceos.github.io/ovos-docker/) | The site that the `documentation` branch of this repository builds |

## Compose files are an interface

Other projects run the files in `compose/`. The
[OVOS installer](https://github.com/OpenVoiceOS/ovos-installer) clones this repository at a
release tag and runs them. `contract.yml` declares the compose file names, the container names,
the variables and the images. After you edit `compose/`, run `scripts/contract.py --write`.
A check on each pull request fails when `contract.yml` and the compose files disagree.

## Related projects

- [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core): the core service that the `ovos-core` image holds
- [OpenVoiceOS/ovos-installer](https://github.com/OpenVoiceOS/ovos-installer): installs Open Voice OS with these images, or in a virtual environment
- [OpenVoiceOS/ovos-releases](https://github.com/OpenVoiceOS/ovos-releases): the constraints files that pin the packages of each channel
- [OpenVoiceOS/ovos-docker-stt](https://github.com/OpenVoiceOS/ovos-docker-stt): speech-to-text container images
- [OpenVoiceOS/ovos-docker-tts](https://github.com/OpenVoiceOS/ovos-docker-tts): text-to-speech container images
- [JarbasHiveMind/hivemind-docker](https://github.com/JarbasHiveMind/hivemind-docker): HiveMind container images

## Support

- [Matrix channel](https://matrix.to/#/#openvoiceos:matrix.org)
- [Contribute to Open Voice OS](https://www.openvoiceos.org/contribution)
- [Report bugs related to these container images](https://github.com/OpenVoiceOS/ovos-docker/issues)

## License

This repository is under the [Apache License 2.0](LICENSE).
