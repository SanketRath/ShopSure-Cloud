pipeline {
  agent any
  options { skipDefaultCheckout(true); timestamps(); timeout(time: 20, unit: 'MINUTES') }
  triggers { pollSCM('H/2 * * * *') }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Test backend') {
      steps {
        sh '''
          python3 -m venv .venv
          . .venv/bin/activate
          pip install -r backend/requirements.txt
          cd backend
          export PYTHONPATH="$PWD"
          pytest -q --junitxml=test-results.xml tests
        '''
      }
    }
    stage('Build Docker images') {
      steps {
        sh '''
          docker build -t shopsure-backend:${BUILD_NUMBER} ./backend
          docker build -t shopsure-frontend:${BUILD_NUMBER} ./frontend
        '''
      }
    }
    stage('Deploy ShopSure') {
      steps {
        sh '''
          docker network inspect shopsure-net >/dev/null 2>&1 || docker network create shopsure-net
          docker rm -f shopsure-frontend shopsure-backend >/dev/null 2>&1 || true
          docker run -d --name shopsure-backend --network shopsure-net --restart unless-stopped shopsure-backend:${BUILD_NUMBER}
          docker run -d --name shopsure-frontend --network shopsure-net --restart unless-stopped -p 80:80 shopsure-frontend:${BUILD_NUMBER}
        '''
      }
    }
    stage('Smoke test') {
      steps {
        sh '''
          for attempt in $(seq 1 20); do
            if curl -fsS http://localhost/api/health; then exit 0; fi
            sleep 3
          done
          docker logs shopsure-frontend
          docker logs shopsure-backend
          exit 1
        '''
      }
    }
  }
  post {
    always { junit allowEmptyResults: true, testResults: 'backend/test-results.xml' }
    success { echo 'ShopSure deployed. Open the EC2 app URL on port 80.' }
  }
}
