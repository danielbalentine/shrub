#!/usr/bin/env bash
# Regenerate the dicts and fixtures in the shrub-dev container. Review with `git diff`.
# Order matters: each script reads what the one before it wrote.
set -euo pipefail

IMAGE=localhost/shrub-dev
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! podman image exists "$IMAGE"; then
    echo "error: image '$IMAGE' not found. Build it first:" >&2
    echo "  ./utils/build.sh" >&2
    exit 1
fi

run() {
    podman run --rm -v "$REPO:/shrub" -w /shrub "$IMAGE" "$@"
}

run python utils/generate_dicom_dict.py
run python utils/generate_phi_dict.py
run python utils/generate_fixtures.py
