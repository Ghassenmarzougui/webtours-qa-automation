
pipeline {
    agent any

    options {
        timestamps()
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Source code is available in the workspace'
            }
        }

        stage('Install') {
            steps {
                bat 'python --version'
                bat 'python -m venv .venv'
                bat '.venv\\Scripts\\python -m pip install --upgrade pip'
                bat '.venv\\Scripts\\python -m pip install -r requirements.txt'
                bat '.venv\\Scripts\\python -m playwright install chromium'
            }
        }

        stage('Check Web Tours') {
            steps {
                bat '''
                .venv\\Scripts\\python -c "import urllib.request; u='http://127.0.0.1:1080/WebTours/index.htm'; r=urllib.request.urlopen(u, timeout=10); print('Web Tours HTTP:', r.status)"
                '''
            }
        }

        stage('Test') {
            steps {
                bat '.venv\\Scripts\\python -m pytest --junitxml=results.xml'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'results.xml'

            archiveArtifacts(
                artifacts: 'results.xml,evidence/*.png',
                allowEmptyArchive: true
            )
        }

        success {
            echo 'Pipeline completed successfully.'
        }

        failure {
            echo 'Pipeline failed. Check the test report and console output.'
        }
    }
}
