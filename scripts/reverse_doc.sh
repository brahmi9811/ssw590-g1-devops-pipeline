#!/usr/bin/env bash
# Reverse architecture documentation (bonus): pyreverse (part of pylint) reads the source code in src/twintrack
# and writes a class diagram and a package diagram; Graphviz renders them. The files go to build/diagrams/
# and are used by the LaTeX document (docs/) and copied into the release ZIP.
set -euo pipefail
cd "$(dirname "$0")/.."
out=build/diagrams
mkdir -p "$out"
pyreverse --version | head -1
dot -V 2>&1
# -o png: render with Graphviz; -p: project name used in the file names; -A -S: show ancestors and associated classes
pyreverse -o png -p twintrack -A -S -d "$out" src/twintrack
pyreverse -o dot -p twintrack -A -S -d "$out" src/twintrack   # the textual graph, kept for review
ls -l "$out"
