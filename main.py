import customtkinter as ctk
from database.data.db_conexion import iniciar_db
from vistas.view_main import Vistas


def main():
    # 1. Crear tablas si no existen
    iniciar_db()

    # 2. Crear y mostrar la ventana principal
    app = Vistas()
    app.mainloop()


if __name__ == "__main__":
    main()
