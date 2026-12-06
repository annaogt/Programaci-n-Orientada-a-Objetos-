"""CRUD de las tablas `pedidos` y `detallepedido`.

En la base, `pedidos.estado` es ENUM('en preparacion','listo').
La interfaz muestra «En preparación» / «Listo», así que aquí se traduce en ambos sentidos.
"""

# valor en la base  ->  texto que ve el usuario
ESTADOS = {"en preparacion": "En preparación", "listo": "Listo"}
ESTADO_INICIAL = "en preparacion"


def estado_a_texto(valor_bd):
    return ESTADOS.get(str(valor_bd or "").lower(), str(valor_bd or ""))


def estado_a_bd(texto):
    """Acepta 'En preparación', 'en preparacion', 'Listo', 'listo', etc."""
    limpio = str(texto or "").strip().lower().replace("ó", "o")
    if limpio in ESTADOS:
        return limpio
    for valor, mostrado in ESTADOS.items():
        if mostrado.lower() == str(texto or "").strip().lower():
            return valor
    raise ValueError("Estado no válido. Usa: " + ", ".join(ESTADOS.values()))


def crear_pedido(id_cliente, detalles, db):
    cur = db.cursor()
    try:
        cur.execute("INSERT INTO pedidos(id_cliente,estado,total) VALUES(%s,%s,0)", (id_cliente, ESTADO_INICIAL))
        pedido_id = cur.lastrowid
        total = 0
        for id_platillo, cantidad, precio in detalles:
            subtotal = round(cantidad * precio, 2)
            cur.execute("INSERT INTO detallepedido(id_pedido,id_platillo,cantidad,costo_unitario,subtotal) "
                        "VALUES(%s,%s,%s,%s,%s)", (pedido_id, id_platillo, cantidad, precio, subtotal))
            total += subtotal
        total = round(total, 2)
        cur.execute("UPDATE pedidos SET total=%s WHERE id_pedido=%s", (total, pedido_id))
        db.commit()
        return pedido_id, total
    except Exception:
        db.rollback()
        raise


def consultar(db):
    cur = db.cursor()
    cur.execute("""SELECT p.id_pedido,c.nombre,c.apellido_paterno,p.fecha_hora,p.estado,p.total
    FROM pedidos p JOIN clientes c ON c.id_cliente=p.id_cliente ORDER BY p.id_pedido""")
    return [(r[0], r[1], r[2], r[3], estado_a_texto(r[4]), r[5]) for r in cur.fetchall()]


def pedidos_de_cliente(id_cliente, db):
    cur = db.cursor()
    cur.execute("SELECT id_pedido,fecha_hora,estado,total FROM pedidos WHERE id_cliente=%s "
                "ORDER BY fecha_hora DESC", (id_cliente,))
    return [(r[0], r[1], estado_a_texto(r[2]), r[3]) for r in cur.fetchall()]


def detalle(ident, db):
    cur = db.cursor()
    cur.execute("""SELECT d.id_detalle,d.id_platillo,pl.nombre,d.cantidad,d.costo_unitario,d.subtotal
    FROM detallepedido d JOIN platillos pl ON pl.id_platillo=d.id_platillo WHERE d.id_pedido=%s
    ORDER BY d.id_detalle""", (ident,))
    return cur.fetchall()


def cambiar_estado(ident, estado, db):
    cur = db.cursor()
    cur.execute("UPDATE pedidos SET estado=%s WHERE id_pedido=%s", (estado_a_bd(estado), ident))
    db.commit()
    return cur.rowcount > 0


def eliminar(ident, db):
    cur = db.cursor()
    cur.execute("DELETE FROM pedidos WHERE id_pedido=%s", (ident,))
    db.commit()
    return cur.rowcount > 0
