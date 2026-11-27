#!/usr/bin/env bash
# Wrapper for the project-local GAP 4.16.1 install.
# Usage: tools/gap.sh [gap options] [files...]   (e.g. tools/gap.sh script.g < /dev/null)
GAPROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/gap" && pwd)"
exec "$GAPROOT/gap" -l "$GAPROOT" -q "$@"
