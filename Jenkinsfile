pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 10, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    stages {
        stage('Preparar entorno') {
            steps {
                script {
                    if (isUnix()) {
                        sh '''
                            python3 -m venv --clear .venv
                            .venv/bin/pip install -r requirements.txt
                        '''
                    } else {
                        bat '''
                            python -m venv --clear .venv
                            .venv\\Scripts\\pip.exe install -r requirements.txt
                        '''
                    }
                }
            }
        }

        stage('Pruebas') {
            steps {
                script {
                    if (isUnix()) {
                        sh '''
                            mkdir -p reportes
                            .venv/bin/python -m pytest --junitxml=reportes/pruebas.xml
                        '''
                    } else {
                        bat '''
                            if not exist reportes mkdir reportes
                            .venv\\Scripts\\python.exe -m pytest --junitxml=reportes/pruebas.xml
                        '''
                    }
                }
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'reportes/pruebas.xml'
                }
            }
        }

        stage('Validar y cargar datos') {
            steps {
                script {
                    if (isUnix()) {
                        sh '.venv/bin/python -m src.etl'
                    } else {
                        bat '.venv\\Scripts\\python.exe -m src.etl'
                    }
                }
            }
        }

        stage('Publicar resultado') {
            steps {
                archiveArtifacts artifacts: 'salida/ventas.db', fingerprint: true
            }
        }
    }

    post {
        success {
            script {
                try {
                    mail to: 'joselazox123@gmail.com',
                         subject: "OK: ${env.JOB_NAME} #${env.BUILD_NUMBER}",
                         body: "El pipeline termino correctamente. ${env.BUILD_URL}"
                } catch (Exception e) {
                    echo "No se pudo enviar el correo de exito: ${e.message}"
                }
            }
        }
        failure {
            script {
                try {
                    mail to: 'joselazox123@gmail.com',
                         subject: "FALLO: ${env.JOB_NAME} #${env.BUILD_NUMBER}",
                         body: "Revisar el log: ${env.BUILD_URL}console"
                } catch (Exception e) {
                    echo "No se pudo enviar el correo de fallo: ${e.message}"
                }
            }
        }
        always {
            deleteDir()
        }
    }
}
