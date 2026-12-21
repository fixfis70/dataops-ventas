pipeline {
    agent any

    options {
        timeout(time: 15, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Preparar entorno') {
            steps {
                script {
                    if (isUnix()) {
                        sh 'python3 --version'
                    } else {
                        bat 'python --version'
                    }
                }
            }
        }

        stage('Ejecutar ETL') {
            steps {
                script {
                    if (isUnix()) {
                        sh 'python3 src/etl.py'
                    } else {
                        bat 'python src/etl.py'
                    }
                }
            }
        }

        stage('Verificar resultado') {
            steps {
                script {
                    if (isUnix()) {
                        sh 'test -f salida/ventas.db && echo "OK: salida/ventas.db generado"'
                    } else {
                        bat 'if not exist salida\\ventas.db (echo ERROR: no se genero salida\\ventas.db && exit 1) else (echo OK: salida\\ventas.db generado)'
                    }
                }
            }
        }
    }

    post {
        always {
            deleteDir()
        }
    }
}
