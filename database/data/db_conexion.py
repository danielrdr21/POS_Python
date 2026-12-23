import sqlite3
from config import direccion_DB, direccion_schema


def conectar_BD():
    """Abre una conexión a la base de datos SQLite."""
    return sqlite3.connect(direccion_DB, timeout=15)


def iniciar_db():
    """Crea las tablas si no existen, usando el schema.sql."""
    with open(direccion_schema, "r", encoding="utf-8") as archivo:
        schema = archivo.read()

    with conectar_BD() as conexion:
        cursor = conexion.cursor()
        cursor.executescript(schema)
        conexion.commit()
        print("Base de datos inicializada correctamente")
