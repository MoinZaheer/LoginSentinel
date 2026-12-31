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
        stage('Automated Tests and Coverage'){
            steps{
                // 	fails execution when overall coverage falls below 95%
                bat 'docker run --rm -e PYTEST_ADDOPTS="--cov-fail-under=95 --cov-precision=2" loginsentinel:test-%BUILD_NUMBER%'
            }
        }
    }
}