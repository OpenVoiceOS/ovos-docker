# Build

<!-- agent-hint
covers: Local builds with scripts/bake.sh, its options and variables, and how to add a skill image.
source: scripts/bake.sh, docker-bake.hcl, skills/skill-base/files/skill-id.sh
generated: no
verify: python3 docs/check_examples.py
see: publishing.md
-->

This page shows how to build the images yourself.

You need Docker with Buildx. The builds need the network, for the base images and the
packages. Use Bake, not `docker build`: the images find their parents through Bake contexts.

To build one image and load it into Docker:

```shell
./scripts/bake.sh -T listener --load --no-push
```

> `scripts/bake.sh` pushes to the registry unless you give `--no-push`.

`--load` builds for `linux/amd64` only.

## Targets

Give one or more names to `-T`, separated by spaces in one argument. The groups are `default`,
`stack`, `services` and `skills`. A target name is an image name without `ovos-`, for example
`core` or `skill-weather`. `docker buildx bake --print skills` shows the targets of a group.

## Options

| Option | Effect |
|---|---|
| `-r`, `--registry` | Set `REGISTRY` |
| `-t`, `--tag` | Set `TAG` |
| `--latest-tag` | Set `LATEST_TAG` |
| `-v`, `--version` | Set `VERSION` |
| `-c`, `--channel` | Set `CHANNEL` |
| `--ovos-releases-ref` | Set `OVOS_RELEASES_REF` |
| `--cache-to` | Set `CACHE_TO` |
| `-p`, `--platforms` | Set `PLATFORMS` |
| `-T`, `--targets` | Set `TARGETS` |
| `--no-cache-from` | Build without the registry cache |
| `--no-push` | Do not push |
| `--load` | Load the image into Docker |
| `--ensure-binfmt` | Install the emulators for other architectures |
| `--no-binfmt` | Do not install them |
| `--builder` | Set the Buildx builder |
| `-h`, `--help` | Show the help |

## Variables

`scripts/bake.sh` and `docker-bake.hcl` read these variables from the environment.

| Variable | Default | Meaning |
|---|---|---|
| `REGISTRY` | `docker.io/smartgic` | Registry and namespace of the tags |
| `MIRROR_REGISTRY` | empty | A second registry for the same tags |
| `TAG` | `alpha` | Image tag |
| `LATEST_TAG` | `latest` | Second tag when `TAG` is `stable` |
| `CHANNEL` | `alpha` | Constraints file to use |
| `UV_PRERELEASE` | `allow` | Prerelease policy of the installs in `ovos-core`, `ovos-listener` and `ovos-skill-tunein`. The other images do not read it |
| `OVOS_RELEASES_REF` | `main` | Commit, branch or tag of `ovos-releases` |
| `CACHE_REPO` | `ghcr.io/openvoiceos/ovos-docker-cache` | Registry build cache |
| `CACHE_TO` | empty | `min` or `max` exports the cache |
| `PLATFORMS` | `linux/amd64,linux/arm64` | Platforms of a build without `--load` |
| `TARGETS` | `default` | Bake targets or groups |
| `ENSURE_BINFMT` | `auto` | `true`, `false` or `auto` |
| `BUILDER` | `ovos-bake` | Buildx builder name |
| `USER_UID` | `1000` | User id of the image user |
| `USER_GID` | `1000` | Group id of the image user |

`VERSION` is the version label of the image. When it is not set, `scripts/bake.sh` uses the
`TAG` environment variable, or `alpha`. The `-t` option does not change it, so give `-v` too.

For the `testing` and `stable` channels, set the channel, the tag and the prerelease policy
together:

```shell
TAG=stable CHANNEL=stable UV_PRERELEASE=if-necessary-or-explicit ./scripts/bake.sh -T core --load --no-push
```

A commit in `OVOS_RELEASES_REF` fixes the constraints file of a build.

The compose files name `docker.io/smartgic`. To run images from another registry, change their
`image:` lines.

## Add a skill image

1. Add `skills/skill-<name>/Dockerfile`. Copy the Dockerfile of another skill and change the
   package name.
2. Add `<name>` to the `SKILLS` list in `docker-bake.hcl`.
3. Add a service to a compose file.
4. Run `scripts/contract.py --write`.

The build of a skill image fails unless its packages register exactly one skill id. The image
saves this id, and the launcher and the health check read it.

---
[← Prev](platforms.md) · [Home](index.md) · [Next →](publishing.md)
