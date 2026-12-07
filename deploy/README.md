# deploy/: the server that runs Jenkins and the load view

Everything needed to rebuild our self-hosted side of the pipeline on one AWS instance: Jenkins and its build agent,
Caddy (HTTPS), Prometheus, Node Exporter and Grafana. GitHub Actions needs none of this; that difference is part of
our comparison of the two tools.

| File | What it does |
|---|---|
| `aws/create-project-server.ps1` | Creates the t3.medium (Amazon Linux 2023, 30 GB gp3, encrypted, IMDSv2), its security group (80/443 open, SSH from the team only) and the Elastic IP. Run once from a PC with the AWS CLI. |
| `aws/push-deploy.ps1` | Copies this folder to `~/project/deploy` on the server and hands over the team addresses; fixes the permissions and line endings that Windows `scp` produces. |
| `server/install-compose.sh` | Installs Docker Compose v5.7.2 and buildx v0.38.2, each checked against its published SHA-256 (the OS ships buildx 0.12.2, too old for Compose v5). |
| `server/setup-env.sh` | Creates `.env` and the secrets at silent prompts: `base` (Docker group, team addresses), `grafana` (admin password), `agent` (the Jenkins node secret). Nothing secret is ever echoed or stored in Git. |
| `.env.example` | Pinned image versions, the agent name and the two host names; copied to `.env` on the server. |
| `docker-compose.yml` | The six services. Only Caddy publishes ports (80, 443); the agent mounts the host's Docker socket to build images. |
| `Caddyfile` | Let's Encrypt certificates for both names. Jenkins and Grafana answer only the team's addresses; the public reaches the login pages and `/github-webhook/`, which is protected by the webhook's shared secret. Outside the team addresses the Jenkins login page loads but signing in gets 403 (the form posts to `/j_spring_security_check`, which is not public), so only the team can log in; add an address to `TEAM_IPS` for the demo if someone else must. |
| `jenkins/Dockerfile`, `jenkins/plugins.txt` | Jenkins 2.580.2 LTS with seven pinned plugins (GitHub, Pipeline, Git, Matrix Authorization, JUnit, Timestamper, Pipeline Graph View). |
| `agent/Dockerfile` | The build agent: the inbound-agent image plus Python, Graphviz, TeX Live with `latexmk` and the Docker CLI, so no build installs tools. |
| `prometheus/prometheus.yml` | Scrapes Prometheus and Node Exporter every 5 s (a build's stages take about 20 s). Node Exporter runs on the host's network (`network_mode: host`), so the Network panel shows the host's `ens5`; in a bridge network it saw only its own container. |
| `grafana/provisioning/` | The Prometheus data source and the dashboard *TwinTrack build load* (CPU, memory, load, swap, disk, network; refresh 5 s), loaded from files. |

## Rebuilding the server (in order)
1. `aws/create-project-server.ps1`, then point `pipeline.` and `load.` at the Elastic IP in DNS.
2. `aws/push-deploy.ps1`.
3. On the server: `sudo bash server/install-compose.sh`, then `bash server/setup-env.sh base` and `bash server/setup-env.sh grafana`.
4. `docker compose up -d --build` (Caddy obtains both certificates).
5. In Jenkins: create the node `build-agent-2` (label `build`, WebSocket), then `bash server/setup-env.sh agent` and
   `docker compose up -d jenkins-agent`.
6. Create the Pipeline job `twintrack` (Pipeline script from SCM, this repository, `*/main`, `Jenkinsfile`), add the
   webhook secret as a Secret text credential and as the GitHub plugin's shared secret, and add the webhook in GitHub
   (`https://pipeline.ssw590-g1.tech/github-webhook/`, `application/json`, push events only).

Never run `docker compose down -v`: it deletes the Jenkins home and the Grafana and Prometheus data.

## Known limits
- The agent's base image is pinned by digest and Jenkins by tag, but the agent's Debian packages (Graphviz, TeX Live, Git) are not pinned, so rebuilding the image can change their versions. The versions used in the evidence runs: Graphviz 2.42.4, TeX Live 2025 (Debian), Git 2.47.3, Docker CLI 25.0.5.
- The agent mounts the host's Docker socket, so a build has root-level control of the host. Jenkins builds only `main` of this repository, never pull requests from forks.
- `push-deploy.ps1` refuses to run if a local `.env` or `secrets/` exists in this folder, so it cannot overwrite the server's own.
