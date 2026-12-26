pipeline {
    agent any

    options {
        timeout(time: 15, unit: 'MINUTES')
    }

    stages {
        stage('Setup') {
            steps {
                bat 'python --version'
                bat 'python -m venv .venv'
                bat '.venv\\Scripts\\python -m pip install -r requirements.txt'
            }
        }

        stage('Test') {
            steps {
                bat '.venv\\Scripts\\python -m pytest --junitxml=results.xml --cov=src --cov-branch'
            }
        }

        stage('Coverage Gate') {
            steps {
                bat '.venv\\Scripts\\python -m coverage report -m --fail-under=90'
            }
        }

        stage('Security Scan') {
            steps {
                bat '.venv\\Scripts\\python -m bandit -r src scripts -ll'
            }
        }

        stage('Plan Release') {
            steps {
                bat 'git fetch --tags'
                script {
                    // @ hides the command itself, so only the version is captured
                    def version = bat(returnStdout: true, script: '@.venv\\Scripts\\python -m src').trim()
                    env.RELEASE_VERSION = "${version}-build.${env.BUILD_NUMBER}-${env.GIT_COMMIT.substring(0, 7)}"
                }
                echo "Release version: ${env.RELEASE_VERSION}"
            }
        }

        stage('Package') {
            steps {
                bat '.venv\\Scripts\\python scripts\\package_release.py'
            }
        }

        stage('Build Image') {
            steps {
                bat 'docker build -t release-planner:%RELEASE_VERSION% .'
                bat 'docker run --rm -v "%WORKSPACE%:/repo" release-planner:%RELEASE_VERSION%'
            }
        }

        stage('Archive') {
            steps {
                archiveArtifacts artifacts: 'dist/*', fingerprint: true
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'results.xml'
        }
    }
}