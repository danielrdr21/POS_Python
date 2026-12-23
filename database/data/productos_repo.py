from database.data.db_conexion import conectar_BD


def listar_productos(filtro: str = ""):
    """Devuelve todos los productos activos, opcionalmente filtrados."""
    sql = """
        SELECT id, codigo_barra, nombre, precio_venta, stock_actual, stock_minimo, estado
        FROM productos
        WHERE estado = 'Activo'
    """
    params = []

    if filtro.strip():
        sql += " AND (nombre LIKE ? OR codigo_barra LIKE ?)"
        like = f"%{filtro.strip()}%"
        params.extend([like, like])

    sql += " ORDER BY nombre"

    with conectar_BD() as con:
        cur = con.cursor()
        cur.execute(sql, params)
        filas = cur.fetchall()

    return [
        {
            "id": f[0],
            "codigo": f[1],
            "nombre": f[2],
            "precio": f[3],
            "stock": f[4],
            "stock_minimo": f[5],
            "estado": f[6],
        }
        for f in filas
    ]


def obtener_producto(producto_id: int):
    with conectar_BD() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT id, codigo_barra, nombre, categoria_id, proveedor_id,
                   precio_compra, precio_venta, stock_actual, stock_minimo, estado
            FROM productos WHERE id = ?
            """,
            (producto_id,),
        )
        f = cur.fetchone()

    if not f:
        return None

    return {
        "id": f[0],
        "codigo": f[1],
        "nombre": f[2],
        "categoria_id": f[3],
        "proveedor_id": f[4],
        "precio_compra": f[5],
        "precio_venta": f[6],
        "stock": f[7],
        "stock_minimo": f[8],
        "estado": f[9],
    }


def crear_producto(codigo, nombre, precio_venta, stock=0, stock_minimo=5,
                   precio_compra=0.0, categoria_id=1, proveedor_id=None):
    with conectar_BD() as con:
        cur = con.cursor()
        cur.execute(
            """
            INSERT INTO productos
                (codigo_barra, nombre, categoria_id, proveedor_id,
                 precio_compra, precio_venta, stock_actual, stock_minimo, estado)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Activo')
            """,
            (codigo, nombre, categoria_id, proveedor_id,
             precio_compra, precio_venta, stock, stock_minimo),
        )
        con.commit()
        return cur.lastrowid


def actualizar_producto(producto_id, codigo, nombre, precio_venta, stock,
                        stock_minimo=5, precio_compra=0.0):
    with conectar_BD() as con:
        cur = con.cursor()
        cur.execute(
            """
            UPDATE productos
            SET codigo_barra = ?, nombre = ?, precio_venta = ?,
                stock_actual = ?, stock_minimo = ?, precio_compra = ?
            WHERE id = ?
            """,
            (codigo, nombre, precio_venta, stock, stock_minimo, precio_compra, producto_id),
        )
        con.commit()


def desactivar_producto(producto_id: int):
    """Borrado lógico: no elimina la fila, solo la marca Inactivo."""
    with conectar_BD() as con:
        cur = con.cursor()
        cur.execute(
            "UPDATE productos SET estado = 'Inactivo' WHERE id = ?",
            (producto_id,),
        )
        con.commit()


def asegurar_categoria_default():
    """Crea una categoría 'General' si no hay ninguna (necesario por el FK)."""
    with conectar_BD() as con:
        cur = con.cursor()
        cur.execute("SELECT id FROM categorias LIMIT 1")
        fila = cur.fetchone()
        if fila:
            return fila[0]

        cur.execute(
            "INSERT INTO categorias (nombre, descripcion) VALUES ('General', 'Categoría por defecto')"
        )
        con.commit()
        return cur.lastrowid