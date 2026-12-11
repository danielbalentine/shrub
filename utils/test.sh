#!/usr/bin/env bash
# Run pytest in the shrub-dev container. Arguments go to pytest, for example:
#   ./utils/test.sh tests/test_action_codes.py::test_remove -v
set -euo pipefail

IMAGE=localhost/shrub-dev
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! podman image exists "$IMAGE"; then
    echo "error: image '$IMAGE' not found. Build it first:" >&2
    echo "  ./utils/build.sh" >&2
    exit 1
fi

if [ "$#" -eq 0 ]; then
    set -- tests/
fi

podman run --rm -v "$REPO:/shrub" -w /shrub "$IMAGE" python -m pytest "$@"
