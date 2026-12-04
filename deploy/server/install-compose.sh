#!/bin/bash
# T13 step 3a: install the Docker Compose and buildx plugins on the project server.
# Amazon Linux 2023 ships Docker 25 with buildx 0.12.2 and no Compose; Compose v5 needs buildx 0.17 or later to build images
# (found on Nov 30, 2026: "compose build requires buildx 0.17.0 or later"). Both binaries are checked against the SHA-256
# published with the release before they are installed into /usr/local/lib/docker/cli-plugins, which the Docker CLI searches
# before the distribution's /usr/libexec/docker/cli-plugins. Safe to run again.
# Run by BD on the server:  sudo bash ~/project/deploy/server/install-compose.sh
set -euo pipefail
DIR=/usr/local/lib/docker/cli-plugins
mkdir -p "$DIR"

install_plugin() {   # install_plugin NAME URL SHA256
  curl -fsSL -o "/tmp/$1" "$2"
  echo "$3  /tmp/$1" | sha256sum -c -
  install -m 0755 "/tmp/$1" "$DIR/$1"
  rm -f "/tmp/$1"
}

# Docker Compose v5.7.2 (released Nov 17, 2026)
install_plugin docker-compose \
  https://github.com/docker/compose/releases/download/v5.7.2/docker-compose-linux-x86_64 \
  e14235d9c622c5bd57eb8adeed4a0f7308c7f3862e6812dd843f6fe27f1307cc

# Docker buildx v0.38.2 (released Nov 3, 2026)
install_plugin docker-buildx \
  https://github.com/docker/buildx/releases/download/v0.38.2/buildx-v0.38.2.linux-amd64 \
  7992ec09413b80ff57ba4e081f56fc833d7bac1d5e71143c6c809e7e6065f6d6

docker compose version
docker buildx version
