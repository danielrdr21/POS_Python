from pathlib import Path

# Ruta base del proyecto (donde está este archivo config.py)
direccion_inicial = Path(__file__).resolve().parent

# Rutas de la base de datos
direccion_DB = direccion_inicial / "database" / "data" / "DB_POS.db"
direccion_schema = direccion_inicial / "database" / "schema.sql"

# Carpeta de iconos
direccion_iconos = direccion_inicial / "assets"


def obtener_icono(nombre_archivo: str) -> Path:
    """Devuelve la ruta completa de un icono."""
    return direccion_iconos / nombre_archivo
