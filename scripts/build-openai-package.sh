#!/usr/bin/env bash
# Builds dist/rocksoft-koda-openai-<version>.zip for the OpenAI Plugin Directory.
# Usage: scripts/build-openai-package.sh [--root DIR] [--out-dir DIR]
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$here/build_openai_package.py" "$@"
