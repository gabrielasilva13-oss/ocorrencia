import mysql.connector


def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="ocorrencia",
        charset="utf8mb4",
        collation="utf8mb4_unicode_ci",
    )