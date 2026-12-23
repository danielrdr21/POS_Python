import customtkinter as ctk
from PIL import Image
from config import direccion_iconos


def cargar_icono(nombre_light: str, nombre_dark: str, tamaño=(22, 22)):
    """
    Carga un icono para modo claro y modo oscuro.
    - nombre_light: archivo del icono en modo claro
    - nombre_dark:  archivo del icono en modo oscuro
    - tamaño:       tamaño final del CTkImage
    """
    img_light = Image.open(direccion_iconos / nombre_light).resize((512, 512))
    img_dark = Image.open(direccion_iconos / nombre_dark).resize((512, 512))

    return ctk.CTkImage(
        light_image=img_light,
        dark_image=img_dark,
        size=tamaño,
    )


# Iconos del menú (se cargan una sola vez al importar el módulo)
icono_caja = cargar_icono("compras.png", "compras dark.png")
icono_productos = cargar_icono("package.png", "package.png")
icono_reportes = cargar_icono("reportes.png", "reportesdark.png")


class BotonMenu(ctk.CTkButton):
    """Botón personalizado del menú lateral."""

    def __init__(self, master, texto, command=None, **kwargs):
        super().__init__(
            master=master,
            text=texto,
            command=command,
            height=40,
            corner_radius=8,
            anchor="center",
            fg_color=("#1D4ED8", "#2563EB"),      # (light, dark)
            hover_color=("#1E40AF", "#1D4ED8"),
            text_color="white",
            **kwargs,
        )


class Sidebar(ctk.CTkFrame):
    """Menú lateral izquierdo de la aplicación."""

    def __init__(self, master, cambiar_vista=None, **kwargs):
        super().__init__(
            master,
            fg_color="#0d1b2a",
            corner_radius=0,
            width=200,
            **kwargs,
        )

        # El propio Sidebar es el frame, no hace falta self.boton_frame
        self.grid_propagate(False)  # mantiene el ancho fijo
        self.cambiar_vista=cambiar_vista

        # Título del menú
        self.titulo_menu = ctk.CTkLabel(
            self,
            text="MENÚ",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="white",
            fg_color="#609ddb",
            corner_radius=8,
            height=40,
        )
        self.titulo_menu.grid(row=0, column=0, padx=15, pady=(20, 10), sticky="ew")

        # Botones
        self.boton_ventas = BotonMenu(
            master=self,
            texto="  VENTAS",
            image=icono_caja,
            command=lambda: self.ir_a("ventas"),  # aquí conectarás la función más adelante
        )
        self.boton_ventas.grid(row=1, column=0, padx=15, pady=8, sticky="ew")

        self.boton_productos = BotonMenu(
            master=self,
            texto="  PRODUCTOS",
            image=icono_productos,
            command=lambda:self.ir_a("productos"),
        )
        self.boton_productos.grid(row=2, column=0, padx=15, pady=8, sticky="ew")

        self.boton_reportes = BotonMenu(
            master=self,
            texto="  REPORTES",
            image=icono_reportes,
            command=lambda:self.ir_a("reportes"),
        )
        self.boton_reportes.grid(row=3, column=0, padx=15, pady=8, sticky="ew")

        # Hace que la columna se estire horizontalmente
        self.columnconfigure(0, weight=1)
        
    def ir_a(self,nombre_vista: str):
        if self.cambiar_vista:
            self.cambiar_vista(nombre_vista)        
