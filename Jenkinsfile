// TwinTrack pipeline on Jenkins (one of the two CI/CD tools we compare; GitHub Actions runs .github/workflows/pipeline.yml).
// Same stage names and order as the workflow: Checkout, Version, Build, Test, Reverse documentation, Compile LaTeX, Package, Archive.
// Every stage calls the same repository scripts, so both tools build twintrack-<major.minor.changelist>.zip from the same commit.
// Runs on the project server's build agent (label "build"); started by the GitHub webhook (push) or "Build Now".
// Job type: a plain Pipeline job ("Pipeline script from SCM", branch main), not multibranch, so Jenkins never builds a
// temporary PR merge commit and the version equals the workflow's for the same commit. If a multibranch job is ever used,
// set its PR discovery to "the current pull request revision" (not "merging the pull request with the target branch").
// Needs seven plugins (pinned in deploy/jenkins/plugins.txt): github, git, workflow-aggregator, junit, timestamper, matrix-auth and
// pipeline-graph-view; the agent needs python3, python3-venv,
// Graphviz, latexmk with texlive-latex-recommended and -extra, git and the Docker CLI (deploy/agent/Dockerfile).
pipeline {
    agent { label 'build' }

    options {
        skipDefaultCheckout(true)          // the Checkout stage makes a FULL clone (the changelist is the commit count)
        timestamps()
        timeout(time: 20, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '30', artifactNumToKeepStr: '10'))
        disableConcurrentBuilds()
    }

    triggers {
        githubPush()                       // GitHub webhook -> /github-webhook/
    }

    environment {
        VENV = "${WORKSPACE}/.venv"
    }

    stages {
        stage('Checkout') {
            steps {
                // The branch's own commit (no merge with another branch), full history, clean workspace.
                checkout([
                    $class: 'GitSCM',
                    branches: scm.branches,
                    userRemoteConfigs: scm.userRemoteConfigs,
                    extensions: [
                        [$class: 'CloneOption', shallow: false, noTags: false, timeout: 5],
                        [$class: 'CleanBeforeCheckout']
                    ]
                ])
                sh '''
                    set -eu
                    if [ "$(git rev-parse --is-shallow-repository)" = "true" ]; then git fetch --unshallow; fi
                    git log -1 --format='commit %H%nauthor %an%ndate   %cI%n    %s'
                '''
            }
        }

        stage('Version') {
            steps {
                script {
                    env.APP_VERSION = sh(script: 'scripts/version.sh', returnStdout: true).trim()
                    env.APP_COMMIT  = sh(script: 'git rev-parse --short=7 HEAD', returnStdout: true).trim()
                    currentBuild.displayName = "#${env.BUILD_NUMBER} ${env.APP_VERSION}"
                    currentBuild.description = "commit ${env.APP_COMMIT}"
                }
                echo "Building TwinTrack ${env.APP_VERSION} from commit ${env.APP_COMMIT}"
            }
        }

        stage('Build') {
            steps {
                sh '''
                    set -eu
                    python3 -m compileall -q src            # compile every module (syntax check of the source)
                    docker build --build-arg APP_VERSION="$APP_VERSION" -t "twintrack:$APP_VERSION" .
                    docker image ls twintrack
                '''
            }
        }

        stage('Test') {
            steps {
                sh 'python3 scripts/run_tests.py build/test-results.xml'
            }
            post {
                always { junit allowEmptyResults: false, testResults: 'build/test-results.xml' }
            }
        }

        stage('Reverse documentation') {
            steps {
                sh '''
                    set -eu
                    python3 -m venv "$VENV"                 # Graphviz is in the agent image; pylint (pyreverse) goes in a venv
                    "$VENV/bin/pip" install -q --disable-pip-version-check -r requirements-dev.txt
                    PATH="$VENV/bin:$PATH" scripts/reverse_doc.sh
                '''
            }
        }

        stage('Compile LaTeX') {
            steps {
                sh '''
                    set -eu
                    printf '\\\\renewcommand{\\\\TTversion}{%s}\\n\\\\renewcommand{\\\\TTcommit}{%s}\\n\\\\renewcommand{\\\\TTbuilder}{%s}\\n' \
                        "$APP_VERSION" "$APP_COMMIT" "Jenkins build $BUILD_NUMBER" > build/version.tex
                    cat build/version.tex
                    latexmk -pdf -interaction=nonstopmode -halt-on-error -output-directory=build/docs docs/architecture.tex
                    ls -l build/docs/architecture.pdf
                '''
            }
        }

        stage('Package') {
            steps {
                sh '''
                    set -eu
                    scripts/package.sh "$APP_VERSION" "jenkins-build-$BUILD_NUMBER"
                    # smoke test of the image built in the Build stage: it must start and report the same version.
                    # The agent talks to the host's Docker, so the check runs inside the container (no published port).
                    name="tt-smoke-$BUILD_NUMBER"
                    docker rm -f "$name" >/dev/null 2>&1 || true
                    docker run -d --name "$name" "twintrack:$APP_VERSION"
                    got=""
                    for i in $(seq 1 20); do
                        got="$(docker exec "$name" python -c 'import json,urllib.request;print(json.load(urllib.request.urlopen("http://127.0.0.1:8000/health",timeout=2))["version"])' 2>/dev/null)" && break
                        sleep 1
                    done
                    docker rm -f "$name" >/dev/null
                    echo "health reports version $got"
                    test "$got" = "$APP_VERSION"
                '''
            }
        }

        stage('Archive') {
            steps {
                archiveArtifacts artifacts: "build/dist/twintrack-${env.APP_VERSION}.zip", fingerprint: true, onlyIfSuccessful: true
                sh 'cd build/dist && sha256sum "twintrack-$APP_VERSION.zip"'
            }
        }
    }

    post {
        always {
            sh 'docker rm -f "tt-smoke-$BUILD_NUMBER" >/dev/null 2>&1 || true; docker image rm "twintrack:${APP_VERSION:-none}" >/dev/null 2>&1 || true'
        }
        success { echo "twintrack-${env.APP_VERSION}.zip archived (commit ${env.APP_COMMIT})" }
    }
}
