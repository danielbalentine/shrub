#!/usr/bin/env bash
# Build localhost/shrub-dev. Only needed when Containerfile or requirements-dev.txt changes.
set -euo pipefail

IMAGE=localhost/shrub-dev
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

podman build -t "$IMAGE" "$REPO"
