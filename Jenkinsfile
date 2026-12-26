pipeline {
    agent any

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
                bat '.venv\\Scripts\\python -m bandit -r src -ll'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'results.xml'
        }
    }
}