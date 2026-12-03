import os
import time

import pymysql
from pymysql.cursors import DictCursor

# Códigos de error de MySQL/PyMySQL que significan "no hay conexión con la base"
# (servidor caído, conexión perdida, demasiadas conexiones, apagándose, etc.)
CODIGOS_CONEXION = {0, 1040, 1053, 1077, 1152, 1158, 1159, 1160, 1161,
                    2002, 2003, 2006, 2013, 2026, 2055}


def obtener_conexion():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "mysql-ce66135-hanna181207-4015.d.aivencloud.com"),
        user=os.getenv("DB_USER", "avnadmin"),
        password=os.getenv("DB_PASSWORD", "AVNS_8CQQ5abeTpCitG_hYeh"),  # mejor: ponla en .env
        database=os.getenv("DB_NAME", "defaultdb"),
        port=int(os.getenv("DB_PORT", "11161")),
        charset="utf8mb4",
        ssl={"ssl": {}} if os.getenv("DB_SSL", "1") != "0" else None,
        cursorclass=pymysql.cursors.DictCursor,
        # Si la base no responde, NO nos quedamos colgados: fallamos rápido
        # y la app se encarga de esperar y reintentar.
        connect_timeout=3,
        read_timeout=15,
        write_timeout=15,
    )


def es_error_de_conexion(e):
    """True si la excepción se debe a que la base de datos no está disponible."""
    if isinstance(e, pymysql.err.InterfaceError):
        return True
    if isinstance(e, pymysql.err.OperationalError):
        codigo = e.args[0] if e.args and isinstance(e.args[0], int) else 0
        return codigo in CODIGOS_CONEXION
    return isinstance(e, (ConnectionError, TimeoutError))


# Pequeño "semáforo": recuerda unos segundos si la base respondió o no,
# para que las páginas no esperen 3 s en cada consulta mientras está caída.
_estado = {"ok": True, "t": 0.0}


def bd_disponible(forzar=False, cache=2.0):
    ahora = time.monotonic()
    if not forzar and ahora - _estado["t"] < cache:
        return _estado["ok"]
    try:
        con = obtener_conexion()
        try:
            with con.cursor() as cur:
                cur.execute("SELECT 1")
        finally:
            con.close()
        _estado["ok"] = True
    except Exception:
        _estado["ok"] = False
    _estado["t"] = time.monotonic()
    return _estado["ok"]


def marcar_bd_caida():
    _estado["ok"] = False
    _estado["t"] = time.monotonic()
