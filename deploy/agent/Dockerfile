# Build agent for the final-project demo pipeline (T6). Built on the project server from this file; no secrets.
# Same base and Docker CLI as the Assignment 8 agent (known to work), plus what SD's scripts need:
# python3 + venv + pip (requirements-dev.txt: pylint/pyreverse), Graphviz (dot), latexmk with
# texlive-latex-recommended and -extra (docs/architecture.tex), git (full clone for the changelist), zip.
# Docker CLI only: the agent uses the HOST's Docker through the mounted socket (root-equivalent; trusted agent,
# runs only this repository's pipeline). TeX Live from Debian packages keeps the image near 1 GB instead of the
# 5.8 GB full image of Assignment 5.
FROM jenkins/inbound-agent:3395.v6e5377b_0fb_3c-5-jdk21@sha256:2e84c389527b7d925510e610a7d76da59f16cc4a92c1bede2e0a033c60f1deb5

USER root

ARG DOCKER_CLI_VERSION=25.0.5
ARG DOCKER_CLI_SHA256=d5ff82e5fd469aab5ce73f01c27fa4ca8df85e5376d8245d012c73694dc2fc95

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      python3 python3-venv python3-pip git curl ca-certificates zip unzip \
      graphviz latexmk texlive-latex-base texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended lmodern \
 && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL -o /tmp/docker.tgz "https://download.docker.com/linux/static/stable/x86_64/docker-${DOCKER_CLI_VERSION}.tgz" \
 && echo "${DOCKER_CLI_SHA256}  /tmp/docker.tgz" | sha256sum -c - \
 && tar -xzf /tmp/docker.tgz -C /usr/local/bin --strip-components=1 docker/docker \
 && rm /tmp/docker.tgz

USER jenkins
