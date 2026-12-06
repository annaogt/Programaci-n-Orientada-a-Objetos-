import os
import mysql.connector
from mysql.connector import Error

HOST = "127.0.0.1"
PUERTO = 3306          # puerto de MySQL/MariaDB (XAMPP usa 3306)
USUARIO = "root"
PASSWORD = ""
BASE_DATOS = "bd_sushicode"

def borrarPantalla():
    os.system("cls" if os.name == "nt" else "clear")

def espereTecla():
    input("\nPresiona ENTER para continuar...")

def conectar():
    try:
        # charset/collation explícitos: las versiones nuevas de mysql-connector usan por defecto
        # 'utf8mb4_0900_ai_ci', que MariaDB (XAMPP) no conoce y marca error al conectar.
        return mysql.connector.connect(host=HOST, port=PUERTO, user=USUARIO, password=PASSWORD,
                                       database=BASE_DATOS, charset="utf8mb4",
                                       collation="utf8mb4_unicode_ci", use_unicode=True)
    except Error as e:
        print(f"No se pudo conectar: {e}")
        print("Enciende MySQL (XAMPP), importa bd.sql y revisa las credenciales en conexionBD.py.")
        return None

def leer_entero(mensaje, minimo=None):
    while True:
        try:
            valor = int(input(mensaje))
            if minimo is not None and valor < minimo:
                raise ValueError
            return valor
        except ValueError:
            print("Ingresa un número entero válido.")

def leer_decimal(mensaje, minimo=0):
    while True:
        try:
            valor = float(input(mensaje))
            if valor < minimo:
                raise ValueError
            return valor
        except ValueError:
            print("Ingresa una cantidad válida.")

def si_no(mensaje):
    return input(mensaje + " (s/n): ").strip().lower() in ("s", "si", "sí")
