pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout()
    }

    parameters {
        string(name: 'REPO_URL', defaultValue: 'https://github.com/adyamm/cicd-demo-app.git')
        string(name: 'GIT_BRANCH', defaultValue: 'lab2')
        booleanParam(name: 'RUN_TESTS', defaultValue: true)
        booleanParam(name: 'DEPLOY', defaultValue: false)
        string(name: 'APP_PORT', defaultValue: '18080')
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    if (!params.REPO_URL.trim() || !params.GIT_BRANCH.trim()) {
                        error('REPO_URL и GIT_BRANCH должны быть заполнены.')
                    }
                }
                deleteDir()
                git url: params.REPO_URL.trim(), branch: params.GIT_BRANCH.trim()
                echo "Branch=${params.GIT_BRANCH}, BUILD_NUMBER=${env.BUILD_NUMBER}"
                sh 'git rev-parse HEAD'
            }
        }

        stage('Validate') {
            steps {
                script {
                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error('Для DEPLOY=true необходимо включить RUN_TESTS.')
                    }
                    def port = params.APP_PORT.trim()
                    if (!(port ==~ /[0-9]{1,5}/) ||
                        port.toInteger() < 1024 || port.toInteger() > 65535) {
                        error('APP_PORT должен быть целым числом от 1024 до 65535.')
                    }
                    env.DEPLOY_PORT = port.toInteger().toString()
                }
                sh '''
                    for file in README.md requirements.txt Dockerfile .dockerignore ansible/deploy.yml; do
                        test -f "$file" || { echo "Не найден файл $file"; exit 1; }
                    done
                    for directory in src tests; do
                        test -d "$directory" || { echo "Не найден каталог $directory"; exit 1; }
                    done
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements.txt
                    .venv/bin/flake8 src tests
                '''
            }
        }

        stage('Test') {
            when {
                expression { params.RUN_TESTS }
            }
            steps {
                sh '''
                    test_status=0
                    .venv/bin/coverage run -m unittest discover -s tests -v || test_status=$?
                    .venv/bin/coverage xml -o coverage.xml
                    exit "$test_status"
                '''
            }
        }

        stage('Build Image') {
            steps {
                script {
                    def shortSha = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    env.APP_IMAGE = "student-app:${env.BUILD_NUMBER}-${shortSha}"
                }
                sh '''
                    docker build -t "$APP_IMAGE" .
                    echo "COMMIT_SHA=$(git rev-parse HEAD)" > build-info.txt
                    echo "GIT_BRANCH=$GIT_BRANCH" >> build-info.txt
                    echo "BUILD_NUMBER=$BUILD_NUMBER" >> build-info.txt
                    echo "APP_IMAGE=$APP_IMAGE" >> build-info.txt
                    cat build-info.txt
                '''
            }
        }

        stage('Deploy') {
            when {
                expression { params.DEPLOY }
            }
            steps {
                sh '''
                    ansible-playbook -i 'localhost,' --syntax-check ansible/deploy.yml
                    ansible-playbook -i 'localhost,' ansible/deploy.yml -e "app_image=$APP_IMAGE app_port=$DEPLOY_PORT"
                '''
            }
        }

        stage('Verify') {
            when {
                expression { params.DEPLOY }
            }
            steps {
                sh '''
                    docker ps --filter name=student-app
curl --fail --silent --show-error --include "http://127.0.0.1:$DEPLOY_PORT/health"
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'build-info.txt,coverage.xml', allowEmptyArchive: true
            echo "Результат сборки: ${currentBuild.currentResult}"
        }
    }
}
