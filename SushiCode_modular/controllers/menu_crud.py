"""CRUD de las tablas `menu`, `platillos` y `platillos_menu`."""


def menus(db):
    cur = db.cursor()
    cur.execute("SELECT id_menu,nombre,descripcion,disponibilidad FROM menu ORDER BY id_menu")
    return cur.fetchall()


def platillos(db, disponibles=False):
    cur = db.cursor()
    sql = ("SELECT p.id_platillo,p.nombre,p.categoria,p.precio,p.descripcion,p.disponibilidad,m.nombre,p.id_menu "
           "FROM platillos p JOIN menu m ON m.id_menu=p.id_menu")
    if disponibles:
        sql += " WHERE p.disponibilidad=1 AND m.disponibilidad=1"
    sql += " ORDER BY p.id_platillo"
    cur.execute(sql)
    return cur.fetchall()


def agregar_menu(nombre, descripcion, db):
    cur = db.cursor()
    cur.execute("INSERT INTO menu(nombre,descripcion,disponibilidad) VALUES(%s,%s,1)", (nombre, descripcion))
    db.commit()
    return cur.lastrowid


def agregar_platillo(id_menu, nombre, descripcion, categoria, precio, disponible, db):
    """Inserta el platillo y su relación con el menú en una sola transacción."""
    cur = db.cursor()
    try:
        cur.execute("SELECT id_menu FROM menu WHERE id_menu=%s", (id_menu,))
        if cur.fetchone() is None:
            raise ValueError("El menú seleccionado no existe. Actualiza la lista de menús.")
        cur.execute("INSERT INTO platillos(id_menu,nombre,descripcion,categoria,precio,disponibilidad) "
                    "VALUES(%s,%s,%s,%s,%s,%s)",
                    (id_menu, nombre, descripcion, categoria, precio, 1 if disponible else 0))
        ident = cur.lastrowid
        cur.execute("INSERT INTO platillos_menu(id_platillo,id_menu) VALUES(%s,%s)", (ident, id_menu))
        db.commit()
        return ident
    except Exception:
        db.rollback()
        raise


def cambiar_disponibilidad(ident, disponible, db):
    cur = db.cursor()
    cur.execute("UPDATE platillos SET disponibilidad=%s WHERE id_platillo=%s", (1 if disponible else 0, ident))
    db.commit()
    return cur.rowcount > 0


def eliminar_platillo(ident, db):
    cur = db.cursor()
    try:
        cur.execute("DELETE FROM platillos WHERE id_platillo=%s", (ident,))
        db.commit()
    except Exception as e:
        db.rollback()
        # 1451 = el platillo aparece en algún pedido (llave foránea de detallepedido)
        if getattr(e, "errno", None) == 1451:
            raise ValueError("Este platillo ya aparece en pedidos registrados, por eso no se puede "
                             "eliminar. Puedes marcarlo como «No disponible» para ocultarlo del menú.") from e
        raise
    return cur.rowcount > 0
