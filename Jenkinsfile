pipeline {
    agent { label 'lab8-docker' }
    options { skipDefaultCheckout(true); disableConcurrentBuilds(); timestamps() }
    parameters {
        string(name: 'DOCKER_USER', defaultValue: 'nguyen263', description: 'Docker Hub username')
        string(name: 'SOURCE_COMMIT', defaultValue: '', description: 'Optional exact commit tested by CI')
    }
    environment {
        DOCKER_IMAGE = "${params.DOCKER_USER}/devops-lab8-app"
        DOCKER_TAG = "${env.BUILD_NUMBER}"
        CONTAINER_NAME = 'lab8-cd-production'
        APP_PORT = '3002'
    }
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    if (params.SOURCE_COMMIT) {
                        if (!(params.SOURCE_COMMIT ==~ /[a-f0-9]{40}/)) {
                            error('SOURCE_COMMIT must be a full Git SHA.')
                        }
                        withEnv(["TESTED_SOURCE_COMMIT=${params.SOURCE_COMMIT}"]) {
                            sh 'git checkout "$TESTED_SOURCE_COMMIT"'
                        }
                    }
                    if (!(params.DOCKER_USER ==~ /[a-z0-9][a-z0-9_-]*/)) {
                        error('Set DOCKER_USER to your Docker Hub username.')
                    }
                }
            }
        }
        stage('Docker Build') {
            steps {
                sh 'docker build -t "$DOCKER_IMAGE:$DOCKER_TAG" -t "$DOCKER_IMAGE:latest" .'
            }
        }
        stage('Docker Scan') {
            steps {
                sh 'docker scout quickview "$DOCKER_IMAGE:$DOCKER_TAG" || echo "Optional Scout scan unavailable; no scan result claimed."'
            }
        }
        stage('Push to Registry') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'docker-hub-credentials_1', usernameVariable: 'HUB_USER', passwordVariable: 'HUB_PASS')]) {
                    sh '''
                        set +x
                        export DOCKER_CONFIG=$(mktemp -d)
                        trap 'rm -rf "$DOCKER_CONFIG"' EXIT
                        printf '%s' "$HUB_PASS" | docker login -u "$HUB_USER" --password-stdin
                        docker push "$DOCKER_IMAGE:$DOCKER_TAG"
                        docker push "$DOCKER_IMAGE:latest"
                    '''
                }
            }
        }
        stage('Deploy Container') {
            steps {
                sh '''
                    docker pull "$DOCKER_IMAGE:$DOCKER_TAG"
                    if docker container inspect "$CONTAINER_NAME" >/dev/null 2>&1; then
                        docker stop "$CONTAINER_NAME"
                        docker rm "$CONTAINER_NAME"
                    fi
                    docker run -d --name "$CONTAINER_NAME" -p "$APP_PORT:3000" \
                      -e NODE_ENV=production --restart unless-stopped "$DOCKER_IMAGE:$DOCKER_TAG"
                '''
            }
        }
        stage('Verify Deploy') {
            steps {
                sh '''
                    for attempt in $(seq 1 30); do
                        state=$(docker inspect --format '{{.State.Health.Status}}' "$CONTAINER_NAME")
                        if [ "$state" = healthy ]; then break; fi
                        sleep 2
                    done
                    test "$state" = healthy
                    curl --fail --retry 5 --retry-connrefused http://host.docker.internal:$APP_PORT/health
                    curl --fail http://host.docker.internal:$APP_PORT/
                '''
            }
        }
    }
    post {
        success { echo "CD PIPELINE SUCCESS - Deployed ${DOCKER_IMAGE}:${DOCKER_TAG}" }
        failure { echo 'CD PIPELINE FAILED - Check logs.' }
        always { deleteDir() }
    }
}
