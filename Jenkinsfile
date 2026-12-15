// CI/CD pipeline for the CSY3056 AS1 banking system.
// Agent: the Jenkins container itself (Linux, Python 3 + docker-cli;
// the host Docker socket is mounted for the image build stage).
//
// Stages:
//   1. Checkout            - pull the revision under test from the git repo
//   2. Set up Python venv  - isolated environment, deps from requirements.txt
//   3. Run tests (pytest)  - unit + integration + regression suites,
//                            failures fail the build (RED evidence)
//   4. Build Docker image  - containerised artifact, tagged :latest + build number
//   5. Smoke test image    - run the image; it executes the pytest suite inside
pipeline {
    agent any

    environment {
        IMAGE_NAME = 'csy3056-bank-system'
        VENV       = '.venv'   // inside the workspace (agent user can write here)
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Set up Python venv') {
            steps {
                sh """
                    python3 -m venv ${VENV}
                    ${VENV}/bin/pip install --quiet --upgrade pip
                    ${VENV}/bin/pip install --quiet -r requirements.txt
                """   // isolated venv per build, deps pinned in requirements.txt
            }
        }

        stage('Run tests (pytest)') {
            steps {
                sh "${VENV}/bin/python -m pytest -v --junitxml=test-report.xml"
            }
            post {
                always {
                    junit testResults: 'test-report.xml'
                }
            }
        }

        stage('Build Docker image') {
            steps {
                sh "docker build -t ${IMAGE_NAME}:latest -t ${IMAGE_NAME}:${BUILD_NUMBER} ."
            }
        }

        stage('Smoke test image') {
            steps {
                sh "docker run --rm ${IMAGE_NAME}:latest"
            }
        }
    }
}