import pymysql
from pymysql.cursors import DictCursor

def obtener_conexion():
    return pymysql.connect(
        host="mysql-ce66135-hanna181207-4015.d.aivencloud.com",
        user="avnadmin",
        password="TU_PASSWORD_AQUI",
        database="defaultdb",
        port=11161,
        charset="utf8mb4",
        ssl={"ssl": {}},
        connect_timeout=3,  # <-- Detecta rápido si la BD está detenida
        cursorclass=pymysql.cursors.DictCursor
    )