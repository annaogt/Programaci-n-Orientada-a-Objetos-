# SushiCode

Sistema de pedidos y administración de un restaurante de sushi, con interfaz gráfica en **Tkinter** y base de datos MySQL.

## Estructura (MVC)
- `main.py`: inicia la aplicación gráfica.
- `conexionBD.py`: conexión MySQL (HOST, USUARIO, PASSWORD) y funciones auxiliares.
- `bd.sql`: base de datos `bd_sushicode` exportada de phpMyAdmin (tablas `clientes`, `menu`, `platillos`, `platillos_menu`, `pedidos`, `detallepedido` con sus datos).
- `models/`: clases (`cliente.py`, `menu.py`, `platillo.py`, `pedido.py`, `detalle_pedido.py`).
- `controllers/`: operaciones CRUD (`clientes_crud.py`, `menu_crud.py`, `pedidos_crud.py`).
- `views/`: `interface.py` (ventanas Tkinter), `imagenes.py` (logo y fondo del login en base64) y `clientes.py`, `menu.py`, `pedidos.py` (capturas por consola).

## Navegación
- Barra de menú superior: **Inicio**, **Cliente** (menú y mi pedido), **Administrador** (inicia sesión; ya con sesión: panel, menú y platillos, pedidos, cerrar sesión) y **Salir**.
- **F11** activa o quita la pantalla completa (útil al proyectar). La ventana abre en 1000×728.
- En el menú del cliente cada platillo muestra su descripción como `subtítulo | ingrediente 1, ingrediente 2, ...`; los ingredientes salen como lista.

## Diseño de los botones
Los botones son un componente propio (`Boton` en `views/interface.py`) hecho con `Label`, porque el `tk.Button` nativo ignora los colores en macOS. Hay tres estilos: **principal** (rojo), **secundario** (blanco con borde) y **peligro** (texto y borde rojos, para eliminar y cancelar). Cambian de color al pasar el mouse y al presionarlos, se pueden usar con el teclado (Tab, Enter, espacio) y se ven apagados cuando están desactivados.

## Permisos
- **Administrador:** usuario `admin`, contraseña `admin123`. Puede crear menús, agregar platillos, consultar platillos, cambiar su disponibilidad, eliminarlos y administrar pedidos.
- **Cliente:** no inicia sesión. Solo puede consultar los platillos disponibles y realizar pedidos. No tiene acceso a las pantallas de administración.

Las acciones que modifican información solicitan confirmación. Después de guardar un menú o platillo, el formulario queda limpio para capturar otro. Después de realizar un pedido aparece una pantalla de confirmación con opción de hacer otro pedido.

## Logo
El logo de SushiCode está incrustado en `views/imagenes.py` (PNG con fondo transparente en varios tamaños) y también la foto del fondo del login, así que no hace falta ningún archivo externo. Se usa en los encabezados, la pantalla de inicio, el login y como ícono de la ventana.

## Control de versiones (Git)
Se trabaja con dos ramas, como pidió el profesor:
- `test`: aquí se hace el commit de cada versión y se prueba.
- `main`: versión estable. Cuando la versión ya funciona, se une `test` a `main` y se le pone una etiqueta (`v1`, `v2`, ...).

| Etiqueta | Qué agrega |
|---|---|
| `v1` | `bd.sql`, `conexionBD.py`, `models/` y un `main.py` que prueba la conexión |
| `v2` | CRUD de menús, clientes y pedidos (`controllers/`) con menús de consola |
| `v3` | Interfaz gráfica con Tkinter; `main.py` abre la ventana |
| `v4` | Logo de SushiCode y foto de sushi como fondo del login (`views/imagenes.py`) |
| `v5` | Botones nuevos y mejoras visuales (tablas, tarjetas, paneles y campos) |

Comandos útiles:
- `git log --oneline --graph --all`: historial de commits (queda en línea recta).
- `git tag -n1`: lista de versiones.
- `git checkout v3`: ver cómo estaba el proyecto en la versión 3 (Git avisa que estás en «detached HEAD»; es normal).
- `git checkout main`: volver a la última versión estable. Para seguir trabajando usa `git checkout test`.

## Instalación y ejecución
1. Instala Python 3.10 o superior (con Tkinter).
2. Instala el conector: `pip install mysql-connector-python`.
3. Enciende **Apache y MySQL** en el panel de XAMPP.
4. Importa la base: en phpMyAdmin entra a **Importar**, elige `bd.sql` y pulsa **Continuar**
   (o desde consola: `mysql -u root < bd.sql`). El archivo crea `bd_sushicode` si no existe
   y **reemplaza** sus tablas con los datos del archivo.
5. Revisa `HOST`, `PUERTO`, `USUARIO` y `PASSWORD` en `conexionBD.py` (en XAMPP normalmente
   son `127.0.0.1`, `3306`, `root` y contraseña vacía, que ya vienen así).
6. Ejecuta `python main.py` desde esta carpeta.

Tkinter normalmente viene incluido con Python. En algunas distribuciones de Linux puede ser necesario instalar el paquete `python3-tk`.

## Ajustes hechos para la base de datos de phpMyAdmin
- Los nombres de las tablas en el código ahora son los de la base, en minúsculas (`clientes`, `pedidos`, `detallepedido`, ...).
- La tabla `clientes` ya no tiene RFC, número interior ni código postal; se quitaron del modelo `Cliente` y de las consultas.
  El teléfono y el número exterior son números: el código toma solo los dígitos (acepta `618 123 4567` o `618-123-4567`) y guarda NULL si van vacíos.
- `pedidos.estado` es `ENUM('en preparacion','listo')`. En la pantalla se sigue viendo «En preparación» / «Listo»;
  `controllers/pedidos_crud.py` traduce entre lo que ve el usuario y lo que se guarda.
- La conexión fija `charset=utf8mb4` y `collation=utf8mb4_unicode_ci`, porque las versiones nuevas de
  mysql-connector usan una collation que MariaDB (XAMPP) no reconoce y la conexión falla.
- Si intentas eliminar un platillo que ya está en algún pedido, aparece un mensaje claro sugiriendo marcarlo como «No disponible».

## Acceso de demostración
- Usuario: `admin`
- Contraseña: `admin123`

Cambia estas credenciales antes de utilizar el sistema en un entorno real.
