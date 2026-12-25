# Open Voice OS containers

<!-- agent-hint
covers: Reading order of the pages.
source: docker-bake.hcl, compose/
generated: no
verify: python3 docs/check_examples.py
see: images.md
-->

Run each Open Voice OS service and skill in its own container. The Bake definition of this
repository has 31 image targets.

The [README](../README.md#quickstart) has the quickstart. Read the pages in this order.

| Page | What you get there |
|---|---|
| [Images](images.md) | The image list, what each image holds, tags and health checks |
| [Compose files](compose.md) | The stacks, their services and their skills |
| [Configuration](configuration.md) | Variables, plugin lists, local skills, sound and the terminal client |
| [Platforms](platforms.md) | Raspberry Pi, rootless Podman, macOS and Windows |
| [Build](build.md) | Local builds, build variables and how to add a skill image |
| [Publishing](publishing.md) | The workflows that build, check, sign and publish |
