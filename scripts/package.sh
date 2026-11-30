#!/usr/bin/env bash
# Packages the deployable output as build/dist/twintrack-<version>.zip:
#   the service source (src/), VERSION.txt (version, commit, build time, builder), the compiled architecture PDF,
#   the reverse-documentation diagrams, the JUnit test report, and SHA256SUMS of the contents.
# Usage: scripts/package.sh <version> <builder>   e.g. scripts/package.sh 1.0.7 github-actions
set -euo pipefail
cd "$(dirname "$0")/.."
version="${1:?version}"; builder="${2:-local}"
name="twintrack-${version}"
stage="build/package/${name}"
rm -rf build/package "build/dist/${name}.zip"; mkdir -p "$stage" build/dist
cp -R src "$stage/src"
find "$stage/src" -name "__pycache__" -prune -exec rm -rf {} +
cp README.md LICENSE "$stage/"
cp build/docs/architecture.pdf "$stage/architecture-${version}.pdf"
mkdir -p "$stage/diagrams" && cp build/diagrams/*.png build/diagrams/*.dot "$stage/diagrams/"
cp build/test-results.xml "$stage/test-results.xml"
{ echo "name: twintrack"; echo "version: ${version}"; echo "commit: $(git rev-parse HEAD)";
  echo "built: $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "builder: ${builder}"; } > "$stage/VERSION.txt"
if command -v sha256sum >/dev/null; then sum="sha256sum"; else sum="shasum -a 256"; fi
( cd "$stage" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 $sum > SHA256SUMS )
# python's zipfile instead of the zip tool, so the same script runs on GitHub's runner and on the Jenkins agent
( cd build/package && python3 -m zipfile -c "../dist/${name}.zip" "${name}" )
ls -l "build/dist/${name}.zip"
python3 -m zipfile -l "build/dist/${name}.zip"
