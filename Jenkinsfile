pipeline {
    agent any

    options {
        skipDefaultCheckout()
    }

    stages {
        stage('Checkout'){
            steps{
                checkout scm
                // retreive source code using the repo config in jenkins
            }
        }
        stage('Build Test Image'){
            steps{
                bat 'docker build --target test -t loginsentinel:test-%BUILD_NUMBER% .'
                // build number comes from jenkins, helps identify corresponding jenkins execution
            }
        }
        stage('Security Analysis') {
            // run bandit on the test image
            steps {
                bat 'docker run --rm loginsentinel:test-%BUILD_NUMBER% python -m bandit -r src'
            }
        }
        stage('Automated Tests and Coverage'){
            steps{
                // 	fails execution when overall coverage falls below 95%
                bat 'docker run --rm -e PYTEST_ADDOPTS="--cov-fail-under=95 --cov-precision=2" loginsentinel:test-%BUILD_NUMBER%'
            }
        }
        stage('Package Release'){
            steps{
                // creates dist directory if it doesnt already exist
                bat 'if not exist dist mkdir dist'
                bat 'git archive --format=zip --output=dist/LoginSentinel-%BUILD_NUMBER%.zip HEAD'
            }
        }
        stage('Build Release Image') {
            steps {
                bat 'docker build --target runtime -t loginsentinel:release-%BUILD_NUMBER% .'
            }
        }
        // smoke test is a quick test to run the release container and verify if its functioning correctly
        stage('Smoke Test'){
            steps{
                bat 'docker run -d --name loginsentinel-smoke-%BUILD_NUMBER% loginsentinel:release-%BUILD_NUMBER%'

                retry(5) {
                    sleep time:2, unit: 'SECONDS'

                    bat '''docker exec loginsentinel-smoke-%BUILD_NUMBER% python -c "import urllib.request, json; response = urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3); assert response.status == 200 and json.load(response)['status'] == 'healthy'; print('Smoke test passed')"'''
                }
            }

            post {
                always {
                    bat 'docker rm -f loginsentinel-smoke-%BUILD_NUMBER%'
                }
            }
        }
        stage('Build Metadata') {
            steps{
                bat 'echo Application: LoginSentinel > dist/build-info.txt'
                bat 'echo Build Number: %BUILD_NUMBER% >> dist/build-info.txt'
                bat 'echo Git Commit: >> dist/build-info.txt'
                bat 'git rev-parse HEAD >> dist/build-info.txt'
                bat 'echo Build URL: %BUILD_URL% >> dist/build-info.txt'
                bat 'echo Docker Image: loginsentinel:release-%BUILD_NUMBER% >> dist/build-info.txt'
            }
        }
        stage('Archive Release') {
            steps {
                archiveArtifacts(
                    artifacts: "dist/LoginSentinel-${env.BUILD_NUMBER}.zip",
                    fingerprint: true
                )
                archiveArtifacts(
                    artifacts: "dist/build-info.txt",
                    fingerprint: true
                )
            }
        }
    }
}