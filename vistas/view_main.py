import customtkinter as ctk
from vistas.componentes_main.sidebar import Sidebar
from vistas.componentes_main.topbar import Topbar
from vistas.pantallas.ventas import ventas
from vistas.pantallas.productos import productos
from vistas.pantallas.reportes import reportes

class Vistas(ctk.CTk):
    """Ventana principal de la aplicación POS."""

    def __init__(self):
        super().__init__()

        # Configuración básica de la ventana
        self.title("APP POS - Punto de Venta")
        self.geometry("1000x700")
        self.minsize(800, 500)

        # Apariencia
        ctk.set_appearance_mode("dark")  # "light", "dark" o "system"
        ctk.set_default_color_theme("blue")

        # ---------------- Layout principal ----------------
        # Fila 0 → barra superior
        # Fila 1 → contenido (sidebar + área principal)
        self.rowconfigure(0, weight=0)   # topbar no se estira
        self.rowconfigure(1, weight=1)   # contenido sí se estira
        self.columnconfigure(0, weight=0)  # sidebar ancho fijo
        self.columnconfigure(1, weight=1)  # área principal se estira

        # Barra superior (ocupa las 2 columnas)
        self.topbar = Topbar(master=self)
        self.topbar.grid(row=0, column=0, columnspan=2, sticky="ew")

        # Menú lateral
        self.sidebar = Sidebar(master=self, cambiar_vista=self.mostrar_vista)
        self.sidebar.grid(row=1, column=0, sticky="nsw")

        # Área de contenido (aquí irán las pantallas de Ventas, Productos, etc.)
        self.contenido = ctk.CTkFrame(self, fg_color=("#E5E7EB", "#1B263B"), corner_radius=0)
        self.contenido.grid(row=1, column=1, sticky="nsew")
        self.contenido.rowconfigure(0, weight=1)
        self.contenido.columnconfigure(0, weight=1)
        
        self.vistas={
            "ventas": ventas(self.contenido),
            "productos": productos(self.contenido),
            "reportes": reportes(self.contenido)
        }
        for vista in self.vistas.values():
            vista.grid(row=0, column=0,sticky="nsew")
            
        self.vista_actual = None
        self.mostrar_vista("ventas")
            
    def mostrar_vista(self, nombre:str):
        if nombre not in self.vistas:
            return
    
        for vista in self.vistas.values():
            vista.grid_remove()
        
        self.vistas[nombre].grid()
        self.vista_actual = nombre         
            

      