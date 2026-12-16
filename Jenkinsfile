
pipeline {
    agent any

    environment {
        APP_NAME = 'devops-eks-app'
        IMAGE_TAG = "build-${BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Source code checked out from GitHub'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build -t ${APP_NAME}:${IMAGE_TAG} ./app
                '''
            }
        }

        stage('Test Docker Image') {
            steps {
                sh '''
                    docker image inspect ${APP_NAME}:${IMAGE_TAG}
                '''
            }
        }

        stage('Verify Application') {
            steps {
                sh '''
                    docker rm -f devops-eks-test 2>/dev/null || true

                    docker run -d \
                      --name devops-eks-test \
                      -p 5001:5000 \
                      ${APP_NAME}:${IMAGE_TAG}

                    sleep 5

                    docker exec devops-eks-test python -c \
                      "import urllib.request; print(urllib.request.urlopen('http://localhost:5000/health').read().decode())"

                    docker rm -f devops-eks-test
                '''
            }
        }
    }

    post {
        always {
            sh 'docker rm -f devops-eks-test 2>/dev/null || true'
        }

        success {
            echo 'CI Pipeline completed successfully!'
        }

        failure {
            echo 'CI Pipeline failed. Check the console output.'
        }
    }
}

