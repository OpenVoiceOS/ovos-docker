# Publishing

<!-- agent-hint
covers: The GitHub workflows, how they select targets, what they check before they publish, and the build-state branch.
source: .github/workflows/, scripts/affected.py, scripts/ci/smoke.sh, scripts/ci/record-state.py
generated: no
verify: python3 docs/check_examples.py
see: build.md
-->

This page tells you when an image is built again and what it passes before it is published.

## Workflows

| Workflow | Trigger | What it builds |
|---|---|---|
| `on-push.yml` | A commit on `dev` | The targets whose build folder changed since the last successful publish, and the targets built on them, for each channel |
| `on-constraints.yml` | A `constraints-updated` event, the schedule `25 * * * *`, or a manual run | The images that hold a package whose constraint changed, and the images with no build record |
| `scheduled-rebuild.yml` | Monday: `0 3 * * 1` (alpha), `0 5 * * 1` (testing), `0 7 * * 1` (stable), or a manual run | Each target of the channel |
| `pull-request.yml` | A pull request to `dev` | The affected targets of the `alpha` channel, with no push |
| `build-images.yml` | The workflows above, or a manual run | The shared build |
| `record-state.yml` | The end of a publishing run | No image: it writes the `build-state` branch |
| `ci.yml` | A push to the `documentation` branch | The documentation site |

The schedule times are UTC. `scripts/affected.py` selects the targets. A change of
`docker-bake.hcl` selects each target.

## What the shared build does

A pull request stops after step 1, because it pushes no image.

1. It builds each architecture on a runner of that architecture.
2. It checks the platform and the constraints label of each pushed image.
3. It runs `scripts/ci/smoke.sh` in each image. The script checks the installed packages with
   `pip check`, the user ownership and the programs that the image starts.
4. It scans the `amd64` images for critical and high vulnerabilities that have a fix. The
   result does not stop the publish.
5. For each image that passed on the two architectures, it makes the channel tag and the
   `<channel>-YYYYMMDD` tag.
6. It signs the image with cosign, with the GitHub identity of the run and no key.

An image that fails a check keeps its previous tag, and the run fails. The other images are
published.

## Build state

The `build-state` branch has one file for each channel, `state/<channel>.json`. For each image
it records the repository, the digest, the `ovos-releases` commit, the Python packages and the
build time. `on-constraints.yml` compares these records with the constraints files.

```shell
git fetch origin build-state
git show origin/build-state:state/stable.json
```

---
[← Prev](build.md) · [Home](index.md)
