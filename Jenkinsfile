
pipeline {
    agent any

    environment {
        APP_NAME = 'devops-eks-app'
        IMAGE_TAG = "build-${BUILD_NUMBER}"
        AWS_REGION = 'ap-southeast-1'
        ECR_REGISTRY = '267307198563.dkr.ecr.ap-southeast-1.amazonaws.com'
        ECR_REPOSITORY = '267307198563.dkr.ecr.ap-southeast-1.amazonaws.com/devops-eks-app'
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

        stage('Login to AWS ECR') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'aws-ecr-credentials',
                        usernameVariable: 'AWS_ACCESS_KEY_ID',
                        passwordVariable: 'AWS_SECRET_ACCESS_KEY'
                    )
                ]) {
                    sh '''
                        set +x
                        export AWS_DEFAULT_REGION=${AWS_REGION}

                        docker run --rm \
                          -e AWS_ACCESS_KEY_ID \
                          -e AWS_SECRET_ACCESS_KEY \
                          -e AWS_DEFAULT_REGION \
                          public.ecr.aws/aws-cli/aws-cli \
                          ecr get-login-password \
                          --region ${AWS_REGION} |
                        docker login \
                          --username AWS \
                          --password-stdin ${ECR_REGISTRY}
                    '''
                }
            }
        }

        stage('Push Image to ECR') {
            steps {
                sh '''
                    docker tag ${APP_NAME}:${IMAGE_TAG} \
                      ${ECR_REPOSITORY}:${IMAGE_TAG}

                    docker push ${ECR_REPOSITORY}:${IMAGE_TAG}
                '''
            }
        }

        stage('Update GitOps Manifest') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'github-push-credentials',
                        usernameVariable: 'GIT_USERNAME',
                        passwordVariable: 'GIT_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x
                        set -e

                        git config user.name "Jenkins"
                        git config user.email "jenkins@example.com"

                        sed -i "s|image: .*devops-eks-app:.*|image: ${ECR_REPOSITORY}:${IMAGE_TAG}|" kubernetes/deployment.yaml

                        git add kubernetes/deployment.yaml

                        if ! git diff --cached --quiet; then
                            git commit -m "Update image to ${IMAGE_TAG} [skip ci]"

                            ASKPASS_FILE=$(mktemp)
                            trap 'rm -f "$ASKPASS_FILE"' EXIT

                            cat > "$ASKPASS_FILE" <<'EOF'
#!/bin/sh
case "$1" in
    *Username*) printf '%s\n' "$GIT_USERNAME" ;;
    *Password*) printf '%s\n' "$GIT_TOKEN" ;;
    *) exit 1 ;;
esac
EOF

                            chmod 700 "$ASKPASS_FILE"
                            export GIT_ASKPASS="$ASKPASS_FILE"
                            export GIT_TERMINAL_PROMPT=0

                            git push origin HEAD:main
                        else
                            echo "No manifest changes to commit."
                        fi
                    '''
                }
            }
        }
    }

    post {
        always {
            sh '''
                docker rm -f devops-eks-test 2>/dev/null || true
                docker logout 267307198563.dkr.ecr.ap-southeast-1.amazonaws.com || true
            '''
        }

        success {
            echo 'CI/CD GitOps update completed successfully!'
            echo "Image pushed: ${ECR_REPOSITORY}:${IMAGE_TAG}"
        }

        failure {
            echo 'Pipeline failed. Check the console output.'
        }
    }
}

