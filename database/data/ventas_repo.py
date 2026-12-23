from database.data.db_conexion import conectar_BD
from datetime import datetime


def asegurar_usuario_default():
    """Crea un cajero por defecto si no hay usuarios (usuario_id es obligatorio)."""
    with conectar_BD() as con:
        cur = con.cursor()
        cur.execute("SELECT id FROM usuarios LIMIT 1")
        fila = cur.fetchone()
        if fila:
            return fila[0]

        cur.execute(
            """
            INSERT INTO usuarios (nombre, usuario, contraseña, rol, estado)
            VALUES ('Cajero Demo', 'cajero', '1234', 'Cajero', 'Activo')
            """
        )
        con.commit()
        return cur.lastrowid


def generar_numero_factura():
    """Ejemplo: FAC-20261216-143052"""
    return "FAC-" + datetime.now().strftime("%Y%m%d-%H%M%S")


def registrar_venta(carrito, metodo_pago, monto_recibido, descuento=0.0, impuesto=0.0):
    """
    carrito: lista de {"producto": {...}, "cantidad": int}
    producto debe tener id, precio, nombre
    """
    if not carrito:
        raise ValueError("El carrito está vacío")

    # Verificar stock actual en BD
    with conectar_BD() as con:
        cur = con.cursor()
        for item in carrito:
            p = item["producto"]
            cant = item["cantidad"]
            cur.execute(
                "SELECT nombre, stock_actual FROM productos WHERE id = ? AND estado = 'Activo'",
                (p["id"],),
            )
            fila = cur.fetchone()
            if not fila:
                raise ValueError(f"El producto id={p['id']} no existe o está inactivo")
            nombre, stock = fila
            if cant > stock:
                raise ValueError(
                    f"Stock insuficiente de '{nombre}': hay {stock}, pediste {cant}"
                )

    # ... el resto igual (subtotal, INSERT, etc.)
    subtotal = sum(i["producto"]["precio"] * i["cantidad"] for i in carrito)
    total = subtotal - descuento + impuesto
    cambio = max(0.0, monto_recibido - total)
    usuario_id = asegurar_usuario_default()
    numero = generar_numero_factura()

    with conectar_BD() as con:
        cur = con.cursor()

        # 1) Cabecera
        cur.execute(
            """
            INSERT INTO ventas (
                numero_factura, usuario_id, cliente_id,
                subtotal, impuesto, descuento, total,
                metodo_pago, monto_recibido, cambio_devuelto
            ) VALUES (?, ?, NULL, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                numero,
                usuario_id,
                subtotal,
                impuesto,
                descuento,
                total,
                metodo_pago,
                monto_recibido,
                cambio,
            ),
        )
        venta_id = cur.lastrowid

        # 2) Detalle + stock + movimiento
        for item in carrito:
            p = item["producto"]
            cant = item["cantidad"]
            precio = p["precio"]
            subtotal_linea = precio * cant

            cur.execute(
                """
                INSERT INTO detalle_ventas
                    (venta_id, producto_id, cantidad, precio_unitario, subtotal_linea)
                VALUES (?, ?, ?, ?, ?)
                """,
                (venta_id, p["id"], cant, precio, subtotal_linea),
            )

            cur.execute(
                """
                UPDATE productos
                SET stock_actual = stock_actual - ?
                WHERE id = ?
                """,
                (cant, p["id"]),
            )

            cur.execute(
                """
                INSERT INTO movimientos_inventario
                    (producto_id, usuario_id, tipo_movimiento, cantidad, motivo)
                VALUES (?, ?, 'Salida por Venta', ?, ?)
                """,
                (p["id"], usuario_id, cant, f"Venta {numero}"),
            )

        con.commit()

    return {
        "venta_id": venta_id,
        "numero_factura": numero,
        "subtotal": subtotal,
        "total": total,
        "cambio": cambio,
    }
    
def listar_ventas_recientes(limite: int = 50):
    with conectar_BD() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT id, numero_factura, total, metodo_pago, monto_recibido,
                   cambio_devuelto, fecha_hora
            FROM ventas
            ORDER BY datetime(fecha_hora) DESC
            LIMIT ?
            """,
            (limite,),
        )
        filas = cur.fetchall()

    return [
        {
            "id": f[0],
            "numero": f[1],
            "total": f[2],
            "metodo": f[3],
            "recibido": f[4],
            "cambio": f[5],
            "fecha": f[6],
        }
        for f in filas
    ]


def total_ventas_hoy():
    with conectar_BD() as con:
        cur = con.cursor()
        # Compara la fecha local de la venta con la fecha local de ahora
        cur.execute(
            """
            SELECT COUNT(*), COALESCE(SUM(total), 0)
            FROM ventas
            WHERE date(fecha_hora, 'localtime') = date('now', 'localtime')
            """
        )
        cantidad, total = cur.fetchone()
    return {"cantidad": cantidad or 0, "total": float(total or 0)}


def detalle_de_venta(venta_id: int):
    with conectar_BD() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT p.nombre, d.cantidad, d.precio_unitario, d.subtotal_linea
            FROM detalle_ventas d
            JOIN productos p ON p.id = d.producto_id
            WHERE d.venta_id = ?
            """,
            (venta_id,),
        )
        filas = cur.fetchall()

    return [
        {
            "nombre": f[0],
            "cantidad": f[1],
            "precio": f[2],
            "subtotal": f[3],
        }
        for f in filas
    ]