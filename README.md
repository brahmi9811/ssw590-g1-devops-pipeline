# TwinTrack DevOps pipeline (SSW 590, Group 1)

TwinTrack is a small team task tracker (Python, standard library only). It exists to demonstrate one end-to-end DevOps
pipeline, run by **two CI/CD tools on the same commit**: **GitHub Actions** (hosted, `.github/workflows/pipeline.yml`) and
**Jenkins** (self-hosted on our AWS server, `Jenkinsfile`). Both produce the same versioned artifact
`twintrack-<major.minor.changelist>.zip` and the image `twintrack:<major.minor.changelist>`.
Group 1: Brahmi Dalvi and Sakshi Deshpande. Code changes go through an issue, a branch and a reviewed pull request (Rebase and merge, so `main` stays linear).

## Pipeline stages (identical names in both tools)
| Stage | What it does | Script or file |
|---|---|---|
| Checkout | full history (the changelist counts commits) | |
| Version | `major.minor` from `VERSION` + changelist = `git rev-list --count HEAD`, e.g. `1.0.12` | `scripts/version.sh` |
| Build | `python -m compileall src`; Docker image `twintrack:<version>` | `Dockerfile` |
| Test | 16 `unittest` tests; prints PASS or FAIL and writes a JUnit report; exit 1 on any failure | `scripts/run_tests.py` |
| Reverse documentation | pyreverse (Pylint) + Graphviz draw the class and package diagrams from `src/` | `scripts/reverse_doc.sh`, `requirements-dev.txt` |
| Compile LaTeX | the architecture document with the version and the generated diagrams | `docs/architecture.tex` |
| Package | `build/dist/twintrack-<version>.zip` (source, PDF, diagrams, test report, `VERSION.txt`, `SHA256SUMS`); smoke test of the image | `scripts/package.sh` |
| Archive | the ZIP as a build artifact (GitHub Actions artifact; Jenkins archived artifact) | |

## How the pipeline runs
A push to `main` starts both tools on the same commit, with no manual step:
- **GitHub Actions** runs on a GitHub-hosted runner (the repository's Actions tab).
- **Jenkins** is started by a GitHub webhook (push event only, signed with a shared secret) sent to
  `https://pipeline.ssw590-g1.tech/github-webhook/`. The job `twintrack` builds `main` on our build agent.
  Jenkins (`https://pipeline.ssw590-g1.tech`) and the Grafana load view (`https://load.ssw590-g1.tech`) answer only the
  team's addresses; the public reaches only the webhook path.

Both tools must report the same version for the same commit. Pull requests are built by GitHub Actions only; Jenkins builds
`main`, never code from forks.

## Run it locally
```bash
python3 scripts/run_tests.py                  # tests, PASS/FAIL, build/test-results.xml
scripts/version.sh                            # e.g. 1.0.12
PYTHONPATH=src python3 -m twintrack.api       # http://127.0.0.1:8000/health
```
Diagrams need `pip install -r requirements-dev.txt` and Graphviz; the PDF needs a TeX Live with `latexmk`.

## Layout
`src/twintrack/` the service · `tests/` unit tests · `docs/` LaTeX architecture document · `scripts/` pipeline scripts ·
`VERSION` major.minor · `Dockerfile` · `.github/workflows/pipeline.yml` · `Jenkinsfile` (BD) · `deploy/` server configuration (BD).
