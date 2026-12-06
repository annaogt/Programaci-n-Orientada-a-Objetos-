"""CRUD de la tabla `clientes`.

Columnas de la base: id_cliente, nombre, apellido_paterno, apellido_materno,
telefono (BIGINT), correo, calle, numero_exterior (SMALLINT), colonia, ciudad, estado.
"""


def _a_entero(valor):
    """Convierte texto a entero para columnas numéricas; vacío -> NULL.
    Del teléfono se toman solo los dígitos (acepta '618 123 4567' o '618-123-4567')."""
    digitos = "".join(ch for ch in str(valor or "") if ch.isdigit())
    return int(digitos) if digitos else None


def _valores(c):
    return (c.nombre, c.apellido_paterno, c.apellido_materno, _a_entero(c.telefono), c.correo,
            c.calle, _a_entero(c.numero_exterior), c.colonia, c.ciudad, c.estado)


def insertar(c, db):
    cur = db.cursor()
    cur.execute("""INSERT INTO clientes
    (nombre,apellido_paterno,apellido_materno,telefono,correo,calle,numero_exterior,colonia,ciudad,estado)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", _valores(c))
    db.commit()
    return cur.lastrowid


def consultar(db):
    cur = db.cursor()
    cur.execute("SELECT id_cliente,nombre,apellido_paterno,apellido_materno,telefono,correo,ciudad,estado "
                "FROM clientes ORDER BY id_cliente")
    return cur.fetchall()


def buscar(ident, db):
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM clientes WHERE id_cliente=%s", (ident,))
    return cur.fetchone()


def buscar_por_datos(nombre, apellido, telefono, db):
    """Devuelve el id de un cliente ya registrado con los mismos datos, o None."""
    tel = _a_entero(telefono)
    cur = db.cursor()
    if tel is None:
        cur.execute("SELECT id_cliente FROM clientes WHERE nombre=%s AND apellido_paterno=%s "
                    "AND (telefono IS NULL OR telefono=0) ORDER BY id_cliente LIMIT 1", (nombre, apellido))
    else:
        cur.execute("SELECT id_cliente FROM clientes WHERE nombre=%s AND apellido_paterno=%s "
                    "AND telefono=%s ORDER BY id_cliente LIMIT 1", (nombre, apellido, tel))
    fila = cur.fetchone()
    return fila[0] if fila else None


def actualizar(c, ident, db):
    cur = db.cursor()
    cur.execute("""UPDATE clientes SET nombre=%s,apellido_paterno=%s,apellido_materno=%s,telefono=%s,correo=%s,
    calle=%s,numero_exterior=%s,colonia=%s,ciudad=%s,estado=%s WHERE id_cliente=%s""", _valores(c) + (ident,))
    db.commit()
    return cur.rowcount > 0


def eliminar(ident, db):
    cur = db.cursor()
    try:
        cur.execute("DELETE FROM clientes WHERE id_cliente=%s", (ident,))
        db.commit()
    except Exception as e:
        db.rollback()
        if getattr(e, "errno", None) == 1451:
            raise ValueError("No se puede eliminar el cliente porque tiene pedidos registrados.") from e
        raise
    return cur.rowcount > 0
