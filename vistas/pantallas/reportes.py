import customtkinter as ctk
from tkinter import messagebox
from database.data.ventas_repo import (
    listar_ventas_recientes,
    total_ventas_hoy,
    detalle_de_venta,
)


class reportes(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.rowconfigure(2, weight=1)
        self.columnconfigure(0, weight=1)

        # Título
        ctk.CTkLabel(
            self,
            text="Reportes de ventas",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(15, 8))

        # Resumen del día
        self.frame_resumen = ctk.CTkFrame(self, corner_radius=10)
        self.frame_resumen.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 10))
        self.frame_resumen.columnconfigure((0, 1, 2), weight=1)

        self.label_cantidad = ctk.CTkLabel(
            self.frame_resumen,
            text="Ventas hoy: 0",
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.label_cantidad.grid(row=0, column=0, padx=15, pady=14)

        self.label_total_hoy = ctk.CTkLabel(
            self.frame_resumen,
            text="Total hoy: $0.00",
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.label_total_hoy.grid(row=0, column=1, padx=15, pady=14)

        ctk.CTkButton(
            self.frame_resumen,
            text="Actualizar",
            width=120,
            command=self.refrescar,
        ).grid(row=0, column=2, padx=15, pady=14)

        # Lista de ventas
        self.frame_lista = ctk.CTkFrame(self, corner_radius=10)
        self.frame_lista.grid(row=2, column=0, sticky="nsew", padx=15, pady=(0, 15))
        self.frame_lista.rowconfigure(1, weight=1)
        self.frame_lista.columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.frame_lista,
            text="Últimas ventas",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(12, 6))

        self.lista = ctk.CTkScrollableFrame(self.frame_lista, fg_color="transparent")
        self.lista.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 12))
        self.lista.columnconfigure(0, weight=1)

        self.refrescar()

    def refrescar(self):
        resumen = total_ventas_hoy()
        self.label_cantidad.configure(text=f"Ventas hoy: {resumen['cantidad']}")
        self.label_total_hoy.configure(text=f"Total hoy: ${resumen['total']:.2f}")

        for w in self.lista.winfo_children():
            w.destroy()

        ventas = listar_ventas_recientes(50)

        if not ventas:
            ctk.CTkLabel(
                self.lista, text="Aún no hay ventas registradas", text_color="gray"
            ).grid(row=0, column=0, pady=20)
            return

        for i, v in enumerate(ventas):
            fila = ctk.CTkFrame(self.lista, corner_radius=8)
            fila.grid(row=i, column=0, sticky="ew", pady=4, padx=4)
            fila.columnconfigure(0, weight=1)

            texto = (
                f"{v['numero']}  ·  {v['fecha']}\n"
                f"{v['metodo']}  ·  Total ${v['total']:.2f}  ·  Cambio ${v['cambio']:.2f}"
            )
            ctk.CTkLabel(fila, text=texto, justify="left", anchor="w").grid(
                row=0, column=0, sticky="w", padx=12, pady=10
            )

            ctk.CTkButton(
                fila,
                text="Detalle",
                width=80,
                height=32,
                command=lambda vid=v["id"], num=v["numero"]: self.ver_detalle(vid, num),
            ).grid(row=0, column=1, padx=10, pady=8)

    def ver_detalle(self, venta_id: int, numero: str):
        lineas = detalle_de_venta(venta_id)
        if not lineas:
            messagebox.showinfo("Detalle", "Sin líneas de detalle")
            return

        texto = f"Factura {numero}\n\n"
        for l in lineas:
            texto += (
                f"• {l['nombre']}  x{l['cantidad']}  "
                f"(${l['precio']:.2f})  = ${l['subtotal']:.2f}\n"
            )

        messagebox.showinfo("Detalle de venta", texto)