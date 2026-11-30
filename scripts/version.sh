#!/usr/bin/env bash
# Prints the version major.minor.changelist of the commit being built.
#   major.minor  comes from the file VERSION (changed by hand in a reviewed commit),
#   changelist   is the number of commits reachable from HEAD (git rev-list --count HEAD),
# so both pipelines (GitHub Actions and Jenkins) print the same version for the same commit,
# and every new commit on main raises the changelist by one. Needs the full history (no shallow clone).
set -euo pipefail
cd "$(dirname "$0")/.."
majmin="$(tr -d '[:space:]' < VERSION)"
[[ "$majmin" =~ ^[0-9]+\.[0-9]+$ ]] || { echo "VERSION must be major.minor, got '$majmin'" >&2; exit 1; }
if [ "$(git rev-parse --is-shallow-repository)" = "true" ]; then
  echo "shallow clone: the changelist would be wrong; fetch the full history (fetch-depth: 0)" >&2; exit 1
fi
echo "${majmin}.$(git rev-list --count HEAD)"
