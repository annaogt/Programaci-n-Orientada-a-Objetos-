"""Interfaz gráfica de SushiCode desarrollada con Tkinter."""
import tkinter as tk
from tkinter import ttk, messagebox

import conexionBD as funciones
from controllers import menu_crud
from controllers import pedidos_crud
from controllers import clientes_crud
from models import Cliente
from views import imagenes


ROJO = "#c90000"
ROJO_OSCURO = "#a90000"
FONDO = "#f3f3f3"
BLANCO = "#ffffff"
TEXTO = "#292929"
GRIS = "#777777"
VERDE = "#24bf60"
BORDE = "#d9d9d9"
FILA_ALTERNA = "#fbf3f3"      # filas pares de las tablas

# Estados que el administrador puede asignar a un pedido.
ESTADOS_PEDIDO = ["En preparación", "Listo"]

# El administrador ya no registra pedidos desde su panel (pon True para volver a mostrarlo).
ADMIN_PUEDE_REGISTRAR_PEDIDO = False


class Boton(tk.Label):
    """Botón plano hecho con un Label.

    Un tk.Button nativo ignora los colores en macOS (queda blanco con letras blancas),
    en cambio un Label se ve igual en Windows, macOS y Linux.
    """
    # estilo: (fondo, color del texto, fondo al pasar el mouse, fondo al presionar, color del borde)
    ESTILOS = {
        "primario": (ROJO, BLANCO, ROJO_OSCURO, "#8a0000", ROJO),
        "secundario": (BLANCO, TEXTO, "#f6e4e4", "#ecd0d0", "#c9c9c9"),
        "peligro": (BLANCO, ROJO, "#fbe3e3", "#f6c9c9", ROJO),
    }

    def __init__(self, parent, texto, comando, estilo="primario", grande=False):
        base, color_texto, hover, presionado, borde = self.ESTILOS[estilo]
        super().__init__(parent, text=texto, bg=base, fg=color_texto,
                         padx=24 if grande else 14, pady=10 if grande else 7,
                         font=("Segoe UI", 11 if grande else 9, "bold"),
                         cursor="hand2", highlightthickness=1, disabledforeground="#9a9a9a",
                         highlightbackground=borde, highlightcolor=ROJO_OSCURO, takefocus=True)
        self.comando = comando
        self._base, self._hover, self._presionado, self._borde = base, hover, presionado, borde
        self.bind("<Enter>", lambda e: self._pintar(self._hover))
        self.bind("<Leave>", lambda e: self._pintar(self._base))
        self.bind("<ButtonPress-1>", lambda e: self._pintar(self._presionado))
        self.bind("<ButtonRelease-1>", self._soltar)
        for tecla in ("<Return>", "<space>"):      # también se puede usar con el teclado (Tab)
            self.bind(tecla, lambda e: self._invocar())

    def _pintar(self, color):
        if str(self["state"]) == "normal":
            self.config(bg=color)

    def _soltar(self, event):
        """Ejecuta el comando solo si se soltó el clic encima del botón."""
        dentro = 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height()
        if dentro:
            self._pintar(self._hover)
            self._invocar()
        else:
            self._pintar(self._base)

    def _invocar(self):
        if str(self["state"]) == "normal":
            self.comando()


class SushiCodeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SushiCode")
        self._icono_ventana()
        self.root.geometry("1000x728")
        self.root.minsize(960, 640)
        self.root.configure(bg=FONDO)
        self.db = funciones.conectar()
        self.usuario_admin = "admin"
        self.password_admin = "admin123"
        self.carrito = {}        # {id_platillo: cantidad}
        self.admin_activo = False  # True cuando el administrador inició sesión
        self._menubar = None
        self._tab_admin = 0      # pestaña de menú que estaba abierta en el panel admin
        self._estilos()
        self._construir_menubar()
        self.root.bind("<F11>", self._pantalla_completa)
        if self.db is None:
            messagebox.showerror("Error de conexión",
                "No fue posible conectar con MySQL.\nRevisa conexionBD.py y ejecuta bd.sql.")
            self.root.after(100, self.salir)
            return
        self.mostrar_inicio()

    # ------------------------------------------------------------------ estilos y componentes
    def _estilos(self):
        s = ttk.Style()
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass
        s.configure("Treeview", background=BLANCO, fieldbackground=BLANCO,
                    foreground=TEXTO, rowheight=28, font=("Segoe UI", 9))
        s.configure("Treeview.Heading", background="#f4e3e3", foreground=ROJO_OSCURO,
                    font=("Segoe UI", 9, "bold"), padding=6)
        s.map("Treeview", background=[("selected", "#f2cccc")],
              foreground=[("selected", TEXTO)])
        s.configure("TEntry", padding=6)
        s.configure("TCombobox", padding=6)
        s.map("TEntry", bordercolor=[("focus", ROJO)], lightcolor=[("focus", ROJO)])
        s.map("TCombobox", bordercolor=[("focus", ROJO)], lightcolor=[("focus", ROJO)])
        s.configure("TNotebook", background=FONDO, borderwidth=0)
        s.configure("TNotebook.Tab", padding=(20, 10), font=("Segoe UI", 10, "bold"),
                    background="#e6e6e6", foreground=GRIS)
        s.map("TNotebook.Tab", background=[("selected", BLANCO), ("active", "#f4e3e3")],
              foreground=[("selected", ROJO), ("active", ROJO_OSCURO)])

    def limpiar(self):
        for w in self.root.winfo_children():
            if isinstance(w, tk.Menu):
                continue          # la barra de menú se conserva entre pantallas
            w.destroy()

    # ------------------------------------------------------------------ barra de menú
    def _construir_menubar(self):
        """Barra de menú superior para navegar rápido entre pantallas."""
        barra = tk.Menu(self.root)
        barra.add_command(label="Inicio", command=lambda: self._ir(self.mostrar_inicio))
        m_cliente = tk.Menu(barra, tearoff=0)
        m_cliente.add_command(label="Ver menú y elegir platillos", command=lambda: self._ir(self.menu_cliente))
        m_cliente.add_command(label="Mi pedido", command=lambda: self._ir(self.form_pedido_cliente))
        barra.add_cascade(label="Cliente", menu=m_cliente)
        m_admin = tk.Menu(barra, tearoff=0)
        if self.admin_activo:
            m_admin.add_command(label="Panel principal", command=lambda: self._ir(self.menu_admin))
            m_admin.add_command(label="Menú y platillos", command=lambda: self._ir(self.admin_menu))
            m_admin.add_command(label="Pedidos", command=lambda: self._ir(self.admin_pedidos))
            m_admin.add_separator()
            m_admin.add_command(label="Cerrar sesión", command=lambda: self._ir(self.cerrar_sesion))
        else:
            m_admin.add_command(label="Iniciar sesión", command=lambda: self._ir(self.mostrar_login))
        barra.add_cascade(label="Administrador", menu=m_admin)
        barra.add_command(label="Salir", command=lambda: self._ir(self.salir))
        anterior = self._menubar
        self._menubar = barra
        self.root.config(menu=barra)
        if anterior is not None:
            try:
                anterior.destroy()
            except tk.TclError:
                pass

    def _ir(self, destino):
        if self.db is None:      # el sistema ya se está cerrando
            return
        destino()

    def _pantalla_completa(self, event=None):
        actual = bool(self.root.attributes("-fullscreen"))
        self.root.attributes("-fullscreen", not actual)

    def cerrar_sesion(self):
        self.admin_activo = False
        self._construir_menubar()
        self.mostrar_inicio()

    def _icono_ventana(self):
        """Usa el logo de SushiCode como icono de la ventana."""
        try:
            self._icono = tk.PhotoImage(data=imagenes.LOGOS[110])
            self.root.iconphoto(True, self._icono)
        except tk.TclError:
            pass

    def logo(self, parent, size=48, bg=BLANCO):
        """Logo de SushiCode (views/imagenes.py); si no se puede cargar, dibuja un maki."""
        try:
            tam = min(imagenes.LOGOS, key=lambda t: abs(t - size))
            img = tk.PhotoImage(data=imagenes.LOGOS[tam])
            lbl = tk.Label(parent, image=img, bg=bg)
            lbl.image = img
            return lbl
        except (tk.TclError, ValueError):
            return self._roll(parent, size, bg)

    def _roll(self, parent, size, bg=BLANCO, relleno="#ff7a59"):
        """Dibujo de un maki (alga, arroz, relleno y pepino) hecho con Tkinter."""
        c = tk.Canvas(parent, width=size, height=size, bg=bg, highlightthickness=0)
        for margen, color in ((2, "#1f2a24"), (size * .13, BLANCO),
                              (size * .27, relleno), (size * .40, "#7fbf4d")):
            c.create_oval(margen, margen, size - margen, size - margen,
                          fill=color, outline="#d9d9d9" if color == BLANCO else "")
        c.create_oval(size * .46, size * .46, size * .54, size * .54, fill=ROJO, outline="")
        return c

    def fondo(self, parent):
        """Fondo del inicio de sesión: foto desenfocada de sushi (views/imagenes.py), centrada."""
        try:
            foto = tk.PhotoImage(data=imagenes.FONDO_LOGIN).zoom(3)   # 640x360 -> 1920x1080
        except (tk.TclError, AttributeError):
            return self._fondo_patron(parent)
        c = tk.Canvas(parent, bg="#1c1c1c", highlightthickness=0)
        c.foto = foto
        c.create_image(0, 0, image=foto, anchor="center", tags="foto")
        c.bind("<Configure>", lambda e: c.coords("foto", e.width // 2, e.height // 2))
        return c

    def _fondo_patron(self, parent):
        """Respaldo: fondo rojo decorado con un patrón de makis (se usa si la foto no carga)."""
        c = tk.Canvas(parent, bg=ROJO, highlightthickness=0)

        def pintar(event=None):
            c.delete("patron")
            ancho, alto, paso = c.winfo_width(), c.winfo_height(), 84
            for fila, y in enumerate(range(-paso, alto + paso, paso)):
                inicio = -paso + (paso // 2 if fila % 2 else 0)
                for x in range(inicio, ancho + paso, paso):
                    c.create_oval(x - 22, y - 22, x + 22, y + 22, outline="#d82a2a", width=4, tags="patron")
                    c.create_oval(x - 8, y - 8, x + 8, y + 8, fill="#d82a2a", outline="", tags="patron")
        c.bind("<Configure>", pintar)
        return c

    def encabezado(self, titulo, subtitulo=None):
        top = tk.Frame(self.root, bg=BLANCO, height=64)
        top.pack(fill="x")
        top.pack_propagate(False)
        self.logo(top, 40).pack(side="left", padx=(18, 0))
        tk.Label(top, text="SushiCode", bg=BLANCO, fg=ROJO,
                 font=("Segoe UI", 18, "bold")).pack(side="left", padx=(10, 20))
        tk.Label(top, text=titulo, bg=BLANCO, fg=TEXTO,
                 font=("Segoe UI", 14, "bold")).pack(side="left", padx=20)
        if subtitulo:
            tk.Label(top, text=subtitulo, bg=BLANCO, fg=GRIS,
                     font=("Segoe UI", 9)).pack(side="left", padx=4)
        tk.Frame(self.root, bg=ROJO, height=3).pack(fill="x")

    def boton(self, parent, texto, comando, secundario=False, grande=False, peligro=False):
        """Crea un botón: rojo (principal), blanco con borde (secundario=True) o de peligro."""
        estilo = "peligro" if peligro else ("secundario" if secundario else "primario")
        return Boton(parent, texto, comando, estilo, grande)

    def activar(self, boton, activo):
        """Habilita o deshabilita un botón creado con self.boton()."""
        boton.config(state="normal" if activo else "disabled",
                     bg=boton._base if activo else "#e6e6e6",
                     highlightbackground=boton._borde if activo else "#d0d0d0",
                     cursor="hand2" if activo else "arrow")

    def flecha(self, parent, comando):
        """Botón de regreso «←»."""
        b = self.boton(parent, "←", comando, True)
        b.config(font=("Segoe UI", 15, "bold"), padx=14, pady=2)
        return b

    def check_grande(self, parent, texto, var, bg=BLANCO):
        """Casilla de verificación más grande que la nativa."""
        f = tk.Frame(parent, bg=bg, cursor="hand2")
        caja = tk.Label(f, bg=bg, fg=ROJO, font=("Segoe UI Symbol", 22))
        caja.pack(side="left")
        etiqueta = tk.Label(f, text=texto, bg=bg, fg=TEXTO, font=("Segoe UI", 12))
        etiqueta.pack(side="left", padx=8)

        def pintar(*args):
            caja.config(text="☑" if var.get() else "☐")

        def alternar(event=None):
            var.set(not var.get())
        var.trace_add("write", pintar)
        pintar()
        for w in (f, caja, etiqueta):
            w.bind("<Button-1>", alternar)
        return f

    def icono_basura(self, parent, comando, bg=BLANCO):
        """Botecito de basura dibujado en un Canvas (no depende de fuentes con emojis)."""
        c = tk.Canvas(parent, width=30, height=30, bg=bg, highlightthickness=0, cursor="hand2")
        trazos = [
            c.create_rectangle(9, 11, 21, 25, outline=GRIS, width=2),          # cuerpo
            c.create_line(6, 9, 24, 9, fill=GRIS, width=2),                    # tapa
            c.create_line(12, 9, 12, 6, 18, 6, 18, 9, fill=GRIS, width=2),     # asa
            c.create_line(13, 14, 13, 22, fill=GRIS, width=1),
            c.create_line(17, 14, 17, 22, fill=GRIS, width=1),
        ]

        def color(valor):
            for t in trazos:
                c.itemconfigure(t, **({"fill": valor} if c.type(t) == "line" else {"outline": valor}))
        c.bind("<Enter>", lambda e: color(ROJO))
        c.bind("<Leave>", lambda e: color(GRIS))
        c.bind("<Button-1>", lambda e: comando())
        return c

    def tarjeta(self, parent, titulo, descripcion, comando, grande=False):
        """Tarjeta con franja roja arriba; el borde se pone rojo al pasar el mouse."""
        f = tk.Frame(parent, bg=BLANCO, highlightbackground=BORDE, highlightthickness=1)
        tk.Frame(f, bg=ROJO, height=5).pack(fill="x")
        cuerpo = tk.Frame(f, bg=BLANCO, padx=26 if grande else 18, pady=20 if grande else 16)
        cuerpo.pack(fill="both", expand=True)
        tk.Label(cuerpo, text="■", fg=ROJO, bg=BLANCO,
                 font=("Segoe UI", 22 if grande else 17)).pack(anchor="w")
        tk.Label(cuerpo, text=titulo, fg=TEXTO, bg=BLANCO,
                 font=("Segoe UI", 18 if grande else 13, "bold")).pack(anchor="w", pady=(8, 4))
        tk.Label(cuerpo, text=descripcion, fg=GRIS, bg=BLANCO,
                 font=("Segoe UI", 11 if grande else 9),
                 wraplength=260 if grande else 210, justify="left").pack(anchor="w", pady=(0, 16))
        self.boton(cuerpo, "Ir ahora  ›", comando, grande=grande).pack(fill="x")

        def fuera(event):
            try:
                bajo = f.winfo_containing(event.x_root, event.y_root)
            except (KeyError, tk.TclError):
                bajo = None
            if bajo is None or not str(bajo).startswith(str(f)):      # el mouse salió de la tarjeta
                f.config(highlightbackground=BORDE)
        f.bind("<Enter>", lambda e: f.config(highlightbackground=ROJO))
        f.bind("<Leave>", fuera)
        return f

    def _area_scroll(self, parent, bg=FONDO):
        """Zona con barra de desplazamiento. Devuelve el frame interior donde se colocan los widgets."""
        wrap = tk.Frame(parent, bg=bg)
        wrap.pack(fill="both", expand=True)
        canvas = tk.Canvas(wrap, bg=bg, highlightthickness=0)
        sb = ttk.Scrollbar(wrap, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        interior = tk.Frame(canvas, bg=bg)
        ventana = canvas.create_window((0, 0), window=interior, anchor="nw")
        interior.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(ventana, width=e.width))

        def rueda(e):
            try:
                if e.num == 4:
                    d = -1
                elif e.num == 5:
                    d = 1
                else:
                    d = -1 if e.delta > 0 else 1
                canvas.yview_scroll(d, "units")
            except tk.TclError:
                pass  # el canvas ya fue destruido al cambiar de pantalla
        for secuencia in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            canvas.bind_all(secuencia, rueda)
        return interior

    def _contador(self, parent, texto_var, comando, bg=BLANCO, fg=TEXTO):
        """Control «−  cantidad  +». comando(delta) recibe -1 o +1."""
        f = tk.Frame(parent, bg=bg)
        menos = self.boton(f, "−", lambda: comando(-1), True)
        mas = self.boton(f, "+", lambda: comando(1))
        for b in (menos, mas):
            b.config(font=("Segoe UI", 13, "bold"), padx=11, pady=2)
        menos.pack(side="left")
        tk.Label(f, textvariable=texto_var, width=4, bg=bg, fg=fg,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        mas.pack(side="left")
        return f

    # ------------------------------------------------------------------ inicio y sesión
    def mostrar_inicio(self):
        self.carrito = {}
        self.limpiar()
        self.encabezado("Inicio", "Selecciona cómo deseas ingresar")
        area = tk.Frame(self.root, bg=FONDO)
        area.pack(fill="both", expand=True)
        centro = tk.Frame(area, bg=FONDO)
        centro.place(relx=.5, rely=.5, anchor="center")
        self.logo(centro, 90, FONDO).pack()
        tk.Label(centro, text="Bienvenido a SushiCode", bg=FONDO, fg=TEXTO,
                 font=("Segoe UI", 28, "bold")).pack(pady=(8, 0))
        tk.Label(centro, text="Sistema de administración y pedidos de sushi",
                 bg=FONDO, fg=GRIS, font=("Segoe UI", 12)).pack(pady=(2, 20))
        cards = tk.Frame(centro, bg=FONDO)
        cards.pack()
        self.tarjeta(cards, "Administrador", "Inicia sesión para administrar menús, platillos y pedidos.",
                     self.mostrar_login, True).grid(row=0, column=0, padx=16, sticky="n")
        self.tarjeta(cards, "Cliente", "Consulta los platillos disponibles y crea tu pedido.",
                     lambda: self.iniciar_pedido(False), True).grid(row=0, column=1, padx=16, sticky="n")
        self.boton(centro, "Salir del sistema", self.salir, True, True).pack(pady=22)

    def mostrar_login(self):
        if self.admin_activo:
            self.menu_admin()
            return
        self.limpiar()
        self.encabezado("Inicio de sesión", "Acceso exclusivo para administradores")
        fondo = self.fondo(self.root)
        fondo.pack(fill="both", expand=True)
        tarjeta_login = tk.Frame(fondo, bg=BLANCO, highlightbackground="#dddddd", highlightthickness=1)
        tarjeta_login.place(relx=.5, rely=.5, anchor="center", width=440)
        tk.Frame(tarjeta_login, bg=ROJO, height=5).pack(fill="x")      # franja roja superior
        panel = tk.Frame(tarjeta_login, bg=BLANCO, padx=34, pady=24)
        panel.pack(fill="both", expand=True)
        self.flecha(panel, self.mostrar_inicio).pack(anchor="w")
        self.logo(panel, 84).pack(pady=(2, 6))
        tk.Label(panel, text="Inicia sesión", bg=BLANCO, fg=TEXTO,
                 font=("Segoe UI", 17, "bold")).pack()
        tk.Label(panel, text="Ingresa tus credenciales de administrador.",
                 bg=BLANCO, fg=GRIS, font=("Segoe UI", 9)).pack(pady=(2, 18))
        tk.Label(panel, text="Usuario", bg=BLANCO, fg=TEXTO).pack(anchor="w")
        usuario = ttk.Entry(panel)
        usuario.pack(fill="x", pady=(4, 13))
        tk.Label(panel, text="Contraseña", bg=BLANCO, fg=TEXTO).pack(anchor="w")
        password = ttk.Entry(panel, show="•")
        password.pack(fill="x", pady=(4, 20))

        def entrar(event=None):
            if usuario.get().strip() == self.usuario_admin and password.get() == self.password_admin:
                self.admin_activo = True
                self._construir_menubar()
                self.menu_admin()
            else:
                messagebox.showerror("Acceso denegado", "Usuario o contraseña incorrectos.")
                password.delete(0, "end")
                password.focus_set()
        self.boton(panel, "Iniciar sesión", entrar, grande=True).pack(fill="x")
        password.bind("<Return>", entrar)
        usuario.bind("<Return>", lambda e: password.focus_set())
        usuario.focus_set()

    def menu_admin(self):
        self.limpiar()
        self.encabezado("Contenido principal", "Panel del administrador")
        area = tk.Frame(self.root, bg=FONDO)
        area.pack(fill="both", expand=True)
        centro = tk.Frame(area, bg=FONDO)
        centro.place(relx=.5, rely=.5, anchor="center")
        tk.Label(centro, text="¿Qué quieres gestionar?", bg=FONDO, fg=TEXTO,
                 font=("Segoe UI", 24, "bold")).pack(pady=(0, 20))
        cards = tk.Frame(centro, bg=FONDO)
        cards.pack()
        self.tarjeta(cards, "Menú", "Crea menús, agrega platillos, consulta y actualiza su disponibilidad.",
                     self.admin_menu, True).grid(row=0, column=0, padx=16, sticky="n")
        self.tarjeta(cards, "Pedidos", "Consulta los pedidos, revisa sus detalles y administra sus estados.",
                     self.admin_pedidos, True).grid(row=0, column=1, padx=16, sticky="n")
        self.boton(centro, "Cerrar sesión", self.cerrar_sesion, True, True).pack(pady=24)

    def _pagina(self, titulo, volver, bg=FONDO):
        self.limpiar()
        self.encabezado(titulo)
        cont = tk.Frame(self.root, bg=bg, padx=22, pady=14)
        cont.pack(fill="both", expand=True)
        self.flecha(cont, volver).pack(anchor="w", pady=(0, 8))
        return cont

    def _tabla(self, parent, columnas, encabezados=None, height=12, selectmode="browse"):
        wrap = tk.Frame(parent, bg=BLANCO, padx=8, pady=8)
        wrap.pack(fill="both", expand=True, pady=8)
        tree = ttk.Treeview(wrap, columns=columnas, show="headings", height=height,
                            selectmode=selectmode)
        for col, label in zip(columnas, encabezados or columnas):
            tree.heading(col, text=label)
            tree.column(col, width=120, anchor="w")
        tree.tag_configure("par", background=BLANCO)
        tree.tag_configure("impar", background=FILA_ALTERNA)
        sy = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sy.set)
        tree.pack(side="left", fill="both", expand=True)
        sy.pack(side="right", fill="y")
        return tree

    def _fila(self, tree, valores):
        """Agrega una fila a la tabla alternando el color de fondo (filas pares e impares)."""
        etiqueta = "impar" if len(tree.get_children()) % 2 else "par"
        tree.insert("", "end", values=valores, tags=(etiqueta,))

    def _campo(self, parent, etiqueta, ancho=28, valor=""):
        f = tk.Frame(parent, bg=BLANCO)
        tk.Label(f, text=etiqueta, bg=BLANCO, fg=TEXTO,
                 font=("Segoe UI", 9)).pack(anchor="w")
        e = ttk.Entry(f, width=ancho)
        if valor:
            e.insert(0, valor)
        e.pack(fill="x", pady=(3, 8))
        return f, e

    # ------------------------------------------------------------------ administrador: menú
    def admin_menu(self):
        cont = self._pagina("Menú y platillos", self.menu_admin)
        acciones = tk.Frame(cont, bg=FONDO)
        acciones.pack(fill="x")
        self.boton(acciones, "Crear menú", self.form_menu).pack(side="left", padx=(0, 10))
        self.boton(acciones, "Agregar platillo", self.form_platillo).pack(side="left", padx=10)
        self.boton(acciones, "Actualizar disponibilidad", self.actualizar_disponibilidad, True).pack(side="left", padx=10)
        self.boton(acciones, "Eliminar platillo", self.eliminar_platillo, peligro=True).pack(side="left", padx=10)
        self.boton(acciones, "Actualizar lista", self.actualizar_lista_menu).pack(side="right")
        ttk.Separator(cont, orient="horizontal").pack(fill="x", pady=14)
        try:
            menus = menu_crud.menus(self.db)
            platillos = menu_crud.platillos(self.db)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        if not menus:
            tk.Label(cont, text="Todavía no hay menús. Crea uno con «Crear menú».",
                     bg=FONDO, fg=GRIS, font=("Segoe UI", 11)).pack(pady=30)
            return
        # Un «pequeño menú» (pestaña) por cada menú: Menú infantil, Menú, etc.
        nb = ttk.Notebook(cont)
        nb.pack(fill="both", expand=True)
        for m in menus:
            pestana = tk.Frame(nb, bg=BLANCO)
            nb.add(pestana, text=m[1] + ("" if m[3] else "  (oculto)"))
            tree = self._tabla(pestana, ("id", "nombre", "categoria", "precio", "descripcion", "disponible"),
                               ("ID", "Platillo", "Categoría", "Precio", "Descripción", "Disponible"),
                               selectmode="none")   # filas no seleccionables
            for p in platillos:
                if p[7] == m[0]:
                    self._fila(tree, (p[0], p[1], p[2], f"${float(p[3]):.2f}",
                                                   p[4], "Sí" if p[5] else "No"))
            if not tree.get_children():
                tk.Label(pestana, text="Este menú todavía no tiene platillos.",
                         bg=BLANCO, fg=GRIS).pack(side="bottom", pady=12)
        nb.select(min(self._tab_admin, len(menus) - 1))
        nb.bind("<<NotebookTabChanged>>", lambda e: setattr(self, "_tab_admin", nb.index(nb.select())))

    def actualizar_lista_menu(self):
        self.admin_menu()
        messagebox.showinfo("Lista actualizada", "La información del menú se actualizó correctamente.")

    def form_menu(self):
        self._form_simple("Crear menú", [("Nombre", "nombre"), ("Descripción", "descripcion")],
            lambda v: menu_crud.agregar_menu(v["nombre"], v["descripcion"], self.db),
            "Menú guardado correctamente.")

    def form_platillo(self):
        menus = menu_crud.menus(self.db)
        if not menus:
            messagebox.showwarning("Falta un menú", "Primero crea un menú para poder agregar platillos.")
            return
        self.limpiar()
        self.encabezado("Agregar platillo")
        panel = tk.Frame(self.root, bg=BLANCO, padx=24, pady=20)
        panel.pack(fill="both", expand=True, padx=24, pady=20)
        self.flecha(panel, self.admin_menu).pack(anchor="w")
        tk.Label(panel, text="Datos del platillo", bg=BLANCO, fg=TEXTO,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(10, 14))
        labels = [("Nombre", "nombre"), ("Descripción (opcional: subtítulo | ingrediente 1, ingrediente 2, ...)", "descripcion"), ("Categoría", "categoria"), ("Precio", "precio")]
        entries = {}
        for label, key in labels:
            f, e = self._campo(panel, label)
            f.pack(fill="x")
            entries[key] = e
        tk.Label(panel, text="Menú al que pertenece", bg=BLANCO).pack(anchor="w")
        opciones = [f"{m[0]} - {m[1]}" for m in menus]
        combo = ttk.Combobox(panel, values=opciones, state="readonly")
        combo.pack(fill="x", pady=(3, 12))
        combo.current(0)
        disponible = tk.BooleanVar(value=True)
        self.check_grande(panel, "Disponible", disponible).pack(anchor="w", pady=5)

        def guardar():
            try:
                nombre = entries["nombre"].get().strip()
                precio = float(entries["precio"].get())
                if not nombre or precio < 0:
                    raise ValueError("Escribe un nombre y un precio válido.")
                id_menu = int(combo.get().split(" - ", 1)[0])
                if not messagebox.askyesno("Confirmar", "¿Estás seguro de agregar este platillo?"):
                    return
                ident = menu_crud.agregar_platillo(id_menu, nombre, entries["descripcion"].get(),
                    entries["categoria"].get(), precio, disponible.get(), self.db)
                messagebox.showinfo("Guardado", f"Platillo agregado correctamente. ID: {ident}")
                for e in entries.values():
                    e.delete(0, "end")
                entries["nombre"].focus_set()
                combo.current(0)
                disponible.set(True)
            except Exception as e:
                messagebox.showerror("No se pudo guardar", str(e))
        self.boton(panel, "Guardar platillo", guardar).pack(anchor="w", pady=12)

    def _form_simple(self, titulo, campos, guardar_fn, mensaje):
        self.limpiar()
        self.encabezado(titulo)
        panel = tk.Frame(self.root, bg=BLANCO, padx=26, pady=22)
        panel.pack(fill="both", expand=True, padx=24, pady=20)
        self.flecha(panel, self.admin_menu).pack(anchor="w", pady=(0, 10))
        entries = {}
        for label, key in campos:
            f, e = self._campo(panel, label)
            f.pack(fill="x")
            entries[key] = e

        def guardar():
            valores = {k: e.get().strip() for k, e in entries.items()}
            if any(not x for x in valores.values()):
                messagebox.showwarning("Datos incompletos", "Completa todos los campos.")
                return
            if not messagebox.askyesno("Confirmar", f"¿Estás seguro de guardar {titulo.lower()}?"):
                return
            try:
                guardar_fn(valores)
                messagebox.showinfo("Correcto", mensaje)
                for e in entries.values():
                    e.delete(0, "end")
                next(iter(entries.values())).focus_set()
            except Exception as e:
                messagebox.showerror("Error", str(e))
        self.boton(panel, "Guardar", guardar).pack(anchor="w", pady=10)

    def _seleccion_id(self, tree, titulo):
        sel = tree.selection()
        if not sel:
            messagebox.showwarning(titulo, "Selecciona primero un registro de la tabla.")
            return None
        return tree.item(sel[0], "values")[0]

    def actualizar_disponibilidad(self):
        rows = menu_crud.platillos(self.db)
        if not rows:
            messagebox.showinfo("Platillos", "No hay platillos registrados.")
            return
        win = tk.Toplevel(self.root)
        win.title("Actualizar disponibilidad")
        win.configure(bg=BLANCO)
        win.geometry("400x230")
        win.transient(self.root)
        win.grab_set()
        tk.Label(win, text="Selecciona un platillo", bg=BLANCO).pack(anchor="w", padx=18, pady=(18, 5))
        cb = ttk.Combobox(win, state="readonly",
                          values=[f"{r[0]} - {r[1]} ({'Disponible' if r[5] else 'No disponible'})" for r in rows])
        cb.pack(fill="x", padx=18)
        cb.current(0)
        var = tk.BooleanVar(value=bool(rows[0][5]))

        def cambio(event=None):
            var.set(bool(rows[cb.current()][5]))
        cb.bind("<<ComboboxSelected>>", cambio)
        self.check_grande(win, "Disponible", var).pack(anchor="w", padx=18, pady=10)

        def guardar():
            if not messagebox.askyesno("Confirmar", "¿Estás seguro de actualizar la disponibilidad?", parent=win):
                return
            try:
                menu_crud.cambiar_disponibilidad(rows[cb.current()][0], var.get(), self.db)
                win.destroy()
                self.admin_menu()
                messagebox.showinfo("Correcto", "Disponibilidad actualizada.")
            except Exception as e:
                self.db.rollback()
                messagebox.showerror("Error", str(e), parent=win)
        self.boton(win, "Guardar cambios", guardar).pack(pady=6)

    def eliminar_platillo(self):
        rows = menu_crud.platillos(self.db)
        if not rows:
            messagebox.showinfo("Platillos", "No hay platillos registrados.")
            return
        win = tk.Toplevel(self.root)
        win.title("Eliminar platillo")
        win.geometry("390x150")
        win.configure(bg=BLANCO)
        win.transient(self.root)
        win.grab_set()
        tk.Label(win, text="Platillo que deseas eliminar", bg=BLANCO).pack(anchor="w", padx=18, pady=(18, 5))
        cb = ttk.Combobox(win, state="readonly", values=[f"{r[0]} - {r[1]}" for r in rows])
        cb.pack(fill="x", padx=18)
        cb.current(0)

        def borrar():
            if not messagebox.askyesno("Confirmar eliminación",
                    "¿Estás seguro de eliminar este platillo? Esta acción no se puede deshacer.", parent=win):
                return
            try:
                menu_crud.eliminar_platillo(rows[cb.current()][0], self.db)
                win.destroy()
                self.admin_menu()
                messagebox.showinfo("Correcto", "Platillo eliminado.")
            except Exception as e:
                messagebox.showerror("No se pudo eliminar", str(e), parent=win)
        self.boton(win, "Eliminar", borrar, peligro=True).pack(pady=10)

    # ------------------------------------------------------------------ cliente: menú y pedido
    def iniciar_pedido(self, admin=False):
        """Empieza un pedido nuevo (carrito vacío) y abre el menú para elegir platillos."""
        self.carrito = {}
        self.menu_cliente(admin)

    def salir_de_pedido(self, admin=False):
        self.carrito = {}
        (self.admin_pedidos if admin else self.mostrar_inicio)()

    def _partes_descripcion(self, texto):
        """Separa «subtítulo | ingrediente 1, ingrediente 2» en (subtítulo, [ingredientes])."""
        texto = (texto or "").strip()
        subtitulo = ""
        if "|" in texto:
            subtitulo, texto = [x.strip() for x in texto.split("|", 1)]
        return subtitulo, [x.strip() for x in texto.split(",") if x.strip()]

    def menu_cliente(self, admin=False):
        """Menú sencillo: lista de platillos por menú, con «−» y «+» para elegir cuántos quiere.
        Siempre muestra la información actual de la base de datos."""
        cont = self._pagina("Menú disponible", lambda: self.salir_de_pedido(admin))
        try:
            platillos = menu_crud.platillos(self.db, True)
            menus = [m for m in menu_crud.menus(self.db) if m[3]]
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        if not platillos:
            tk.Label(cont, text="No hay platillos disponibles por el momento.",
                     bg=FONDO, fg=GRIS, font=("Segoe UI", 12)).pack(pady=30)
            return
        precios = {p[0]: float(p[3]) for p in platillos}
        # Se descartan del carrito los platillos que ya no estén disponibles.
        self.carrito = {pid: q for pid, q in self.carrito.items() if pid in precios}

        barra = tk.Frame(cont, bg=BLANCO, padx=18, pady=10,
                         highlightbackground="#dddddd", highlightthickness=1)
        barra.pack(side="bottom", fill="x", pady=(8, 0))
        resumen = tk.StringVar()
        tk.Label(barra, textvariable=resumen, bg=BLANCO, fg=TEXTO,
                 font=("Segoe UI", 11, "bold")).pack(side="left")
        btn_crear = self.boton(barra, "Crear pedido", lambda: self.form_pedido_cliente(admin), grande=True)
        btn_crear.pack(side="right")

        def actualizar_barra():
            n = sum(self.carrito.values())
            total = sum(q * precios[pid] for pid, q in self.carrito.items())
            resumen.set(f"{n} platillo(s)  |  Total: ${total:.2f}" if n else "No has seleccionado platillos")
            self.activar(btn_crear, n > 0)

        interior = self._area_scroll(cont)
        variables = {}

        def cambiar(pid, delta):
            nueva = max(0, min(99, self.carrito.get(pid, 0) + delta))
            if nueva:
                self.carrito[pid] = nueva
            else:
                self.carrito.pop(pid, None)
            variables[pid].set(str(nueva))
            actualizar_barra()

        for m in menus:
            delmenu = [p for p in platillos if p[7] == m[0]]
            if not delmenu:
                continue
            tk.Label(interior, text=m[1], bg=FONDO, fg=ROJO,
                     font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(12, 0))
            if m[2]:
                tk.Label(interior, text=m[2], bg=FONDO, fg=GRIS, font=("Segoe UI", 9)).pack(anchor="w")
            tk.Frame(interior, bg="#d9d9d9", height=1).pack(fill="x", pady=(3, 4))
            for p in delmenu:
                self._fila_platillo(interior, p, precios[p[0]], variables, cambiar)
        actualizar_barra()

    def _fila_platillo(self, parent, p, precio, variables, cambiar):
        """Una fila del menú: nombre, descripción corta, precio y −/+."""
        pid = p[0]
        fila = tk.Frame(parent, bg=BLANCO, padx=14, pady=8)
        fila.pack(fill="x", pady=2)
        info = tk.Frame(fila, bg=BLANCO)
        info.pack(side="left", fill="x", expand=True)
        tk.Label(info, text=p[1], bg=BLANCO, fg=TEXTO, font=("Segoe UI", 11, "bold")).pack(anchor="w")
        subtitulo, ingredientes = self._partes_descripcion(p[4])
        detalle = subtitulo or ", ".join(ingredientes[:3])
        if detalle:
            tk.Label(info, text=detalle, bg=BLANCO, fg=GRIS, font=("Segoe UI", 9),
                     wraplength=520, justify="left").pack(anchor="w")
        controles = tk.Frame(fila, bg=BLANCO)
        controles.pack(side="right")
        tk.Label(controles, text=f"${precio:.2f}", bg=BLANCO, fg=ROJO, width=9,
                 font=("Segoe UI", 11, "bold")).pack(side="left", padx=(0, 10))
        variables[pid] = tk.StringVar(value=str(self.carrito.get(pid, 0)))
        self._contador(controles, variables[pid], lambda d, pid=pid: cambiar(pid, d)).pack(side="left")

    def form_pedido_cliente(self, admin=False):
        """Pantalla del pedido: se pueden agregar y quitar platillos y se capturan los datos del cliente."""
        try:
            disp = {p[0]: p for p in menu_crud.platillos(self.db, True)}
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        quitados = [pid for pid in self.carrito if pid not in disp]
        for pid in quitados:
            self.carrito.pop(pid)
        if quitados:
            messagebox.showwarning("Platillos no disponibles",
                "Algunos platillos ya no están disponibles y se quitaron de tu pedido.")
        if not self.carrito:
            messagebox.showinfo("Pedido vacío", "Selecciona al menos un platillo.")
            self.menu_cliente(admin)
            return

        self.limpiar()
        self.encabezado("Tu pedido", "Revisa, agrega o quita platillos y completa tus datos")
        main = tk.Frame(self.root, bg=FONDO, padx=20, pady=14)
        main.pack(fill="both", expand=True)
        left = tk.Frame(main, bg=BLANCO, padx=14, pady=12)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right = tk.Frame(main, bg=BLANCO, padx=14, pady=12)
        right.pack(side="right", fill="y")

        cab = tk.Frame(left, bg=BLANCO)
        cab.pack(fill="x", pady=(0, 8))
        self.flecha(cab, lambda: self.menu_cliente(admin)).pack(side="left")
        tk.Label(cab, text="1. Tu pedido", bg=BLANCO, fg=TEXTO,
                 font=("Segoe UI", 13, "bold")).pack(side="left", padx=12)
        self.boton(left, "+  Agregar más platillos", lambda: self.menu_cliente(admin), True
                   ).pack(side="bottom", anchor="w", pady=(10, 0))
        lista = self._area_scroll(left, BLANCO)

        # ---- panel derecho: datos del cliente, total y confirmación
        tk.Label(right, text="2. Cliente y entrega", bg=BLANCO,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 10))
        fields = {}
        for label, key in [("Nombre", "nombre"), ("Apellido paterno", "apellido"),
                           ("Teléfono", "telefono"), ("Ciudad", "ciudad"), ("Estado", "estado")]:
            f, e = self._campo(right, label, 24)
            f.pack(fill="x")
            fields[key] = e
        totalvar = tk.StringVar()
        tk.Label(right, textvariable=totalvar, bg=BLANCO, fg=ROJO,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=14)

        def registrar():
            if not self.carrito:
                messagebox.showwarning("Pedido vacío", "Agrega al menos un platillo.")
                return
            requeridos = ["nombre", "apellido", "ciudad", "estado"]
            if any(not fields[k].get().strip() for k in requeridos):
                messagebox.showwarning("Datos incompletos",
                                       "Completa nombre, apellido paterno, ciudad y estado.")
                return
            if not messagebox.askyesno("Confirmar pedido", "¿Estás seguro de realizar este pedido?"):
                return
            try:
                nombre = fields["nombre"].get().strip()
                apellido = fields["apellido"].get().strip()
                telefono = fields["telefono"].get().strip()
                # Si ya existe un cliente con los mismos datos se reutiliza; si no, se registra.
                id_cliente = clientes_crud.buscar_por_datos(nombre, apellido, telefono, self.db)
                if not id_cliente:
                    cliente = Cliente(nombre, apellido, telefono=telefono,
                                      ciudad=fields["ciudad"].get(), estado=fields["estado"].get())
                    id_cliente = clientes_crud.insertar(cliente, self.db)
                detalles = [(pid, cant, float(disp[pid][3])) for pid, cant in self.carrito.items()]
                pedido_id, total = pedidos_crud.crear_pedido(id_cliente, detalles, self.db)
                self.carrito = {}
                self.mensaje_exito(pedido_id, total,
                                   volver=self.admin_pedidos if admin else self.mostrar_inicio,
                                   otro=lambda: self.iniciar_pedido(admin))
            except Exception as e:
                messagebox.showerror("No se pudo realizar el pedido", str(e))
        btn_confirmar = self.boton(right, "Confirmar pedido", registrar, grande=True)
        btn_confirmar.pack(fill="x")
        self.boton(right, "Cancelar pedido", lambda: self.salir_de_pedido(admin), peligro=True
                   ).pack(fill="x", pady=(8, 0))

        def render():
            for w in lista.winfo_children():
                w.destroy()
            if not self.carrito:
                tk.Label(lista, text="Tu pedido está vacío.\nUsa «Agregar más platillos» para elegir.",
                         bg=BLANCO, fg=GRIS, font=("Segoe UI", 11), justify="center").pack(pady=40)
            for pid, cant in list(self.carrito.items()):
                p = disp[pid]
                precio = float(p[3])
                fila = tk.Frame(lista, bg=BLANCO, pady=8)
                fila.pack(fill="x")
                info = tk.Frame(fila, bg=BLANCO)
                info.pack(side="left", fill="x", expand=True)
                tk.Label(info, text=p[1], bg=BLANCO, fg=TEXTO,
                         font=("Segoe UI", 11, "bold")).pack(anchor="w")
                tk.Label(info, text=f"${precio:.2f} c/u", bg=BLANCO, fg=GRIS,
                         font=("Segoe UI", 9)).pack(anchor="w")
                self.icono_basura(fila, lambda pid=pid: quitar(pid)).pack(side="right", padx=(10, 0))
                tk.Label(fila, text=f"${cant * precio:.2f}", bg=BLANCO, fg=ROJO, width=9,
                         font=("Segoe UI", 12, "bold")).pack(side="right")
                self._contador(fila, tk.StringVar(value=str(cant)),
                               lambda d, pid=pid: cambiar(pid, d)).pack(side="right", padx=10)
                tk.Frame(lista, bg="#eeeeee", height=1).pack(fill="x")
            total = sum(c * float(disp[pid][3]) for pid, c in self.carrito.items())
            totalvar.set(f"Total: ${total:.2f}")
            self.activar(btn_confirmar, bool(self.carrito))

        def cambiar(pid, delta):
            self.carrito[pid] = max(1, min(99, self.carrito[pid] + delta))
            render()

        def quitar(pid):
            self.carrito.pop(pid, None)
            render()
        render()

    # ------------------------------------------------------------------ administrador: pedidos
    def admin_pedidos(self):
        cont = self._pagina("Administración de pedidos", self.menu_admin)
        bar = tk.Frame(cont, bg=FONDO)
        bar.pack(fill="x")
        if ADMIN_PUEDE_REGISTRAR_PEDIDO:
            self.boton(bar, "Registrar pedido", lambda: self.iniciar_pedido(True)).pack(side="left", padx=(0, 10))
        self.boton(bar, "Ver detalle", lambda: self.ver_detalle(tree), True).pack(side="left", padx=(0, 10))
        self.boton(bar, "Cambiar estado", lambda: self.cambiar_estado(tree), True).pack(side="left", padx=10)
        self.boton(bar, "Eliminar pedido", lambda: self.eliminar_pedido(tree), peligro=True).pack(side="left", padx=10)
        self.boton(bar, "Actualizar", self.admin_pedidos).pack(side="right")
        tree = self._tabla(cont, ("id", "cliente", "fecha", "estado", "total"),
                           ("Pedido", "Cliente", "Fecha", "Estado", "Total"))
        try:
            for r in pedidos_crud.consultar(self.db):
                self._fila(tree, (r[0], f"{r[1]} {r[2]}", r[3], r[4], f"${float(r[5]):.2f}"))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def ver_detalle(self, tree):
        ident = self._seleccion_id(tree, "Detalle")
        if not ident:
            return
        rows = pedidos_crud.detalle(ident, self.db)
        win = tk.Toplevel(self.root)
        win.title(f"Detalle del pedido {ident}")
        win.geometry("650x360")
        t = self._tabla(win, ("id", "platillo", "cantidad", "precio", "subtotal"),
                        ("ID", "Platillo", "Cantidad", "Precio unitario", "Subtotal"))
        for r in rows:
            self._fila(t, (r[0], r[2], r[3], f"${float(r[4]):.2f}", f"${float(r[5]):.2f}"))

    def cambiar_estado(self, tree):
        ident = self._seleccion_id(tree, "Actualizar pedido")
        if not ident:
            return
        estado_actual = tree.item(tree.selection()[0], "values")[3]
        win = tk.Toplevel(self.root)
        win.title("Cambiar estado")
        win.geometry("350x190")
        win.configure(bg=BLANCO)
        tk.Label(win, text=f"Nuevo estado del pedido #{ident}", bg=BLANCO).pack(pady=(22, 8))
        cb = ttk.Combobox(win, state="readonly", values=ESTADOS_PEDIDO)
        cb.pack(fill="x", padx=22)
        cb.current(ESTADOS_PEDIDO.index(estado_actual) if estado_actual in ESTADOS_PEDIDO else 0)

        def guardar():
            if not messagebox.askyesno("Confirmar", "¿Estás seguro de actualizar el estado?", parent=win):
                return
            try:
                pedidos_crud.cambiar_estado(ident, cb.get(), self.db)
                win.destroy()
                self.admin_pedidos()
                messagebox.showinfo("Correcto", "Estado actualizado.")
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=win)
        self.boton(win, "Guardar cambios", guardar).pack(pady=14)

    def eliminar_pedido(self, tree):
        ident = self._seleccion_id(tree, "Eliminar pedido")
        if not ident:
            return
        if not messagebox.askyesno("Confirmar eliminación",
                f"¿Estás seguro de eliminar el pedido #{ident}? Se eliminarán también sus detalles."):
            return
        try:
            pedidos_crud.eliminar(ident, self.db)
            self.admin_pedidos()
            messagebox.showinfo("Correcto", "Pedido eliminado.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ------------------------------------------------------------------ pantallas finales
    def mensaje_exito(self, pedido_id, total, volver, otro=None):
        self.limpiar()
        self.encabezado("Página de mensaje")
        panel = tk.Frame(self.root, bg=BLANCO, highlightbackground="#dddddd", highlightthickness=1)
        panel.place(relx=.5, rely=.52, anchor="center")
        tk.Frame(panel, bg=VERDE, height=5).pack(fill="x")             # franja verde de éxito
        self.logo(panel, 70).pack(pady=(20, 2))
        tk.Label(panel, text="¡Tu pedido fue realizado con éxito!", bg=BLANCO,
                 fg=TEXTO, font=("Segoe UI", 18, "bold")).pack(padx=60, pady=(6, 10))
        check = tk.Canvas(panel, width=100, height=100, bg=BLANCO, highlightthickness=0)
        check.create_oval(4, 4, 96, 96, fill=VERDE, outline="")
        check.create_line(28, 52, 44, 68, 74, 34, fill=BLANCO, width=9,
                          capstyle="round", joinstyle="round")
        check.pack(pady=8)
        tk.Label(panel, text=f"Pedido #{pedido_id}  |  Total: ${total:.2f}",
                 bg=BLANCO, fg=GRIS, font=("Segoe UI", 12)).pack(pady=8)
        if otro:
            self.boton(panel, "Realizar otro pedido", otro, grande=True).pack(fill="x", padx=50, pady=(12, 6))
        self.boton(panel, "Página principal", volver, True, True).pack(fill="x", padx=50, pady=(0, 28))

    def salir(self):
        if self.db is not None:
            try:
                self.db.close()
            except Exception:
                pass
            self.db = None
        try:
            self.root.config(menu="")
        except tk.TclError:
            pass
        self.limpiar()
        self.root.configure(bg=BLANCO)
        panel = tk.Frame(self.root, bg=BLANCO)
        panel.place(relx=.5, rely=.5, anchor="center")
        self.logo(panel, 110).pack(pady=(0, 10))      # logo arriba del nombre
        tk.Label(panel, text="SushiCode", bg=BLANCO, fg=ROJO,
                 font=("Segoe UI", 28, "bold")).pack(pady=8)
        tk.Label(panel, text="Muchas gracias por utilizar SushiCode",
                 bg=BLANCO, fg=TEXTO, font=("Segoe UI", 15)).pack(pady=12)
        self.root.after(2600, self.root.destroy)


def iniciar():
    root = tk.Tk()
    app = SushiCodeApp(root)
    root.protocol("WM_DELETE_WINDOW", app.salir)
    root.mainloop()


if __name__ == "__main__":
    iniciar()
