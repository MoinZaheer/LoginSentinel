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
        stage('Automated Tests'){
            steps{
                bat 'docker run --rm loginsentinel:test-%BUILD_NUMBER%'
            }
        }
    }
}