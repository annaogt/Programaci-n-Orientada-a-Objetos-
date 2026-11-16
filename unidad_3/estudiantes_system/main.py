from estudiante import Estudiantes  # Asegúrate de cambiar 'estudiantes' por el nombre del archivo donde guardaste tu clase
from tkinter import Tk, Label, Entry, Button, messagebox

class App:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Gestión de Estudiantes")
        self.ventana.geometry("600x600")
        self.ventana.resizable(0, 0)
        self.main()
    
    # .... Vistas o Views del Sistema ....
    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()
    
    def main(self):
        self.borrarPantalla()
        Label(self.ventana, text="::: MENU PRINCIPAL - ESTUDIANTES :::", font=("Arial", 14, "bold")).pack(pady=20)
        Button(self.ventana, text="1.- Estudiantes", width=20, command=self.menu_acciones).pack(pady=10)
        Button(self.ventana, text="2.- Salir", width=20, command=self.ventana.quit).pack(pady=10)
    
    def menu_acciones(self):
        self.borrarPantalla()
        Label(self.ventana, text="...::: Menú de Acciones :::...", font=("Arial", 12, "bold")).pack(pady=10)
        Button(self.ventana, text="1.- Agregar Estudiante", width=25, command=self.insertar_estudiante_view).pack(pady=8)
        Button(self.ventana, text="2.- Borrar Estudiante", width=25, command=self.eliminar_estudiante_view).pack(pady=8)
        Button(self.ventana, text="3.- Modificar Estudiante", width=25, command=self.modificar_estudiante_view).pack(pady=8)
        Button(self.ventana, text="4.- Mostrar Estudiantes", width=25, command=self.consultar_estudiante_view).pack(pady=8)
        Button(self.ventana, text="5.- Regresar", width=25, command=self.main).pack(pady=8)
        
    def insertar_estudiante_view(self):
        self.borrarPantalla()
        Label(self.ventana, text="...Ingresar los datos del Estudiante", font=("Arial", 11, "bold")).pack(pady=10)
        
        Label(self.ventana, text="Nombre: ").pack(pady=5)
        self.nombre = Entry(self.ventana)
        self.nombre.focus()
        self.nombre.pack(pady=5)
        
        Label(self.ventana, text="Nota: ").pack(pady=5)
        self.nota = Entry(self.ventana)
        self.nota.pack(pady=5)
        
        Button(self.ventana, text=":: Agregar ::", command=self.insertar_estudiante_controller).pack(pady=10)
        Button(self.ventana, text=":: Regresar ::", command=self.menu_acciones).pack(pady=5)
       
    def eliminar_estudiante_view(self):
        self.borrarPantalla()
        Label(self.ventana, text="...Ingresar el ID del estudiante a eliminar", font=("Arial", 11, "bold")).pack(pady=10)
        
        Label(self.ventana, text="ID: ").pack(pady=5)
        self.id_estudiante = Entry(self.ventana)
        self.id_estudiante.focus()
        self.id_estudiante.pack(pady=5)
        
        Button(self.ventana, text=":: Eliminar ::", command=self.eliminar_estudiante_controller).pack(pady=10)
        Button(self.ventana, text=":: Regresar ::", command=self.menu_acciones).pack(pady=5)
        
    def consultar_estudiante_view(self):
        self.borrarPantalla()
        Label(self.ventana, text="..:: Consultar Estudiantes ::..", font=("Arial", 11, "bold")).pack(pady=10)
        filas = ""
        filas = self.consultar_estudiante_controller(filas)
        Label(self.ventana, text=f"{filas}", justify="left").pack(pady=5)
        Button(self.ventana, text=":: Regresar ::", command=self.menu_acciones).pack(pady=10)
    
    def modificar_estudiante_view(self):
        self.borrarPantalla()
        Label(self.ventana, text="...Ingresar el ID del estudiante a modificar", font=("Arial", 11, "bold")).pack(pady=10)
        
        Label(self.ventana, text="ID: ").pack(pady=5)
        self.id_estudiante = Entry(self.ventana)
        self.id_estudiante.focus()
        self.id_estudiante.pack(pady=5)
        
        Label(self.ventana, text="...Nuevos Datos del Estudiante", font=("Arial", 11, "bold")).pack(pady=10)
        
        Label(self.ventana, text="Nombre: ").pack(pady=5)
        self.nombre = Entry(self.ventana)
        self.nombre.pack(pady=5)
        
        Label(self.ventana, text="Nota: ").pack(pady=5)
        self.nota = Entry(self.ventana)
        self.nota.pack(pady=5)
        
        Button(self.ventana, text=":: Modificar ::", command=self.modificar_estudiante_controller).pack(pady=10)
        Button(self.ventana, text=":: Regresar ::", command=self.menu_acciones).pack(pady=5)
        
    # .... Controlador o Controller del Sistema ....
    def respuesta_sql(self, respuesta):
        if respuesta:
            messagebox.showinfo(title=":: Exitoso ::", message="...¡Acción Realizada con Éxito!...")
        else:
            messagebox.showerror(title=":: Verifique por favor ::", message="...¡Esta Acción no pudo realizarse en este momento!...")
    
    def insertar_estudiante_controller(self):
        estudiante = Estudiantes(self.nombre.get(), self.nota.get())                   
        respuesta = estudiante.insertar()
        self.respuesta_sql(respuesta)
        del estudiante   
       
    def eliminar_estudiante_controller(self):
        respuesta = Estudiantes.eliminar(self.id_estudiante.get())
        self.respuesta_sql(respuesta)
        
    def consultar_estudiante_controller(self, filas):
        registros = Estudiantes.consultar()
        num = 1
        if len(registros) > 0:
            for fila in registros:
                filas = filas + f"\n\tEstudiante #: {num}\nID: {fila[0]}\tNombre: {fila[1]}\tNota: {fila[2]}\n"
                num += 1
        else:
            filas = "¡No se encontró información en la BD!..."
        return filas    
      
    def modificar_estudiante_controller(self):
        id_val = self.id_estudiante.get()
        estudiante = Estudiantes(self.nombre.get(), self.nota.get())  
        respuesta = estudiante.actualizar(id_val)
        self.respuesta_sql(respuesta)
        del estudiante

if __name__ == "__main__":
    ventana = Tk()
    app = App(ventana)
    ventana.mainloop()
























