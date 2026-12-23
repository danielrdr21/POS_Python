import customtkinter as ctk
from PIL import Image
from config import direccion_iconos


class Topbar(ctk.CTkFrame):
    """Barra superior con el título de la aplicación."""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color="#0d1b2a",
            corner_radius=0,
            height=60,
            **kwargs,
        )

        # Cargar icono del título (dentro del __init__)
        img_light = Image.open(direccion_iconos / "titulo.png").resize((512, 512))
        img_dark = Image.open(direccion_iconos / "titulo_dark.png").resize((512, 512))

        self.icono_titulo = ctk.CTkImage(
            light_image=img_light,
            dark_image=img_dark,
            size=(28, 28),
        )

        # Título
        self.titulo = ctk.CTkLabel(
            self,
            text="  POS",
            image=self.icono_titulo,
            compound="left",
            font=ctk.CTkFont(family="Arial", size=22, weight="bold"),
            text_color="white",
        )
        self.titulo.grid(row=0, column=0, padx=20, pady=12, sticky="w")

        self.columnconfigure(0, weight=1)
