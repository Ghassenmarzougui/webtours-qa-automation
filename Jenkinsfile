pipeline {
  agent any
  stages {
    stage('Install') {
      steps {
        bat 'python -m venv .venv'
        bat '.venv\\Scripts\\python -m pip install -r requirements.txt'
        bat '.venv\\Scripts\\python -m playwright install chromium'
      }
    }
    stage('Test') { steps { bat '.venv\\Scripts\\python -m pytest --junitxml=results.xml' } }
  }
  post {
    always {
      junit 'results.xml'
      archiveArtifacts artifacts: 'evidence/*.png', allowEmptyArchive: true
    }
  }
}
