import customtkinter as ctk
from database.data.productos_repo import listar_productos
from tkinter import messagebox
from database.data.ventas_repo import registrar_venta 

class ventas(ctk.CTkFrame):
    def __init__(self, master,**kwargs):
        super().__init__(master, fg_color="transparent",**kwargs)

        self.rowconfigure(0,weight=0)
        self.rowconfigure(1,weight=1)

        self.columnconfigure(0,weight=3)
        self.columnconfigure(1,weight=2)

        self.carrito = []

        self.barra_busqueda = ctk.CTkFrame(self,fg_color="transparent")
        self.barra_busqueda.grid(row=0,column=0,columnspan=2,sticky="ew",padx=15,pady=(15,8))
        self.barra_busqueda.columnconfigure(0,weight=1)

        self.busqueda= ctk.CTkEntry(self.barra_busqueda,placeholder_text="codigo o nombre del producto",height=40,font=ctk.CTkFont(size=14))
        self.busqueda.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.busqueda.bind("<Return>", lambda e: self.buscar_producto())

        self.boton_buscar = ctk.CTkButton(self.barra_busqueda,text="Buscar",width=100,height=40,command=self.buscar_producto,)
        self.boton_buscar.grid(row=0, column=1)

        self.frame_lista = ctk.CTkFrame(self, corner_radius=10)
        self.frame_lista.grid(row=1, column=0, sticky="nsew", padx=(15, 8), pady=(0, 15))
        self.frame_lista.rowconfigure(1, weight=1)
        self.frame_lista.columnconfigure(0, weight=1)
        ctk.CTkLabel(self.frame_lista,text="Productos",font=ctk.CTkFont(size=16, weight="bold"),).grid(row=0, column=0, sticky="w", padx=15, pady=(12, 6))

        self.lista_productos = ctk.CTkScrollableFrame(self.frame_lista, fg_color="transparent")
        self.lista_productos.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 10))
        self.lista_productos.columnconfigure(0, weight=1)

        #           Panel derecho: carrito
        self.frame_carrito = ctk.CTkFrame(self, corner_radius=10)
        self.frame_carrito.grid(row=1, column=1, sticky="nsew", padx=(8, 15), pady=(0, 15))
        self.frame_carrito.rowconfigure(1, weight=1)
        self.frame_carrito.columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.frame_carrito,
            text="Carrito",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(12, 6))

        self.lista_carrito = ctk.CTkScrollableFrame(self.frame_carrito, fg_color="transparent")
        self.lista_carrito.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.lista_carrito.columnconfigure(0, weight=1)

        # Totales + botones
        self.frame_totales = ctk.CTkFrame(self.frame_carrito, fg_color="transparent")
        self.frame_totales.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 12))
        self.frame_totales.columnconfigure(0, weight=1)

        self.label_total = ctk.CTkLabel(
            self.frame_totales,
            text="Total: $0.00",
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="e",
        )
        self.label_total.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.boton_cobrar = ctk.CTkButton(
            self.frame_totales,
            text="Cobrar",
            height=42,
            fg_color=("#16A34A", "#22C55E"),
            hover_color=("#15803D", "#16A34A"),
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self.cobrar,
        )
        self.boton_cobrar.grid(row=1, column=0, sticky="ew", pady=(0, 6))

        self.boton_vaciar = ctk.CTkButton(
            self.frame_totales,
            text="Vaciar carrito",
            height=36,
            fg_color="transparent",
            border_width=1,
            border_color=("#DC2626", "#EF4444"),
            text_color=("#DC2626", "#EF4444"),
            hover_color=("#FEE2E2", "#450A0A"),
            command=self.vaciar_carrito,
        )
        self.boton_vaciar.grid(row=2, column=0, sticky="ew")

        # Mostrar todos los productos al inicio
        self.refrescar_productos()

        # ==================== LÓGICA ====================

    def mostrar_productos(self, lista):
        for widget in self.lista_productos.winfo_children():
                widget.destroy()

        if not lista:
            ctk.CTkLabel(
                self.lista_productos,
                text="No se encontraron productos",
                text_color="gray",
                ).grid(row=0, column=0, pady=20)
            return

        for i, p in enumerate(lista):
            fila = ctk.CTkFrame(self.lista_productos, corner_radius=8)
            fila.grid(row=i, column=0, sticky="ew", pady=4, padx=4)
            fila.columnconfigure(0, weight=1)

            texto = f"{p['nombre']}\n${p['precio']:.2f}  ·  Stock: {p['stock']}"
            ctk.CTkLabel(
                fila,
                text=texto,
                justify="left",
                anchor="w",
                font=ctk.CTkFont(size=13),
            ).grid(row=0, column=0, sticky="w", padx=12, pady=10)

            ctk.CTkButton(
            fila,
            text="+",
            width=40,
            height=32,
            command=lambda prod=p: self.agregar_al_carrito(prod),
        ).grid(row=0, column=1, padx=10, pady=8)

    def refrescar_productos(self, filtro: str = ""):
        """Dibuja la lista de productos en el panel izquierdo."""
        lista = listar_productos(filtro)
        self.mostrar_productos(lista)

       
    def buscar_producto(self):
        """Filtra por código o nombre."""
        texto = self.busqueda.get().strip()
        self.refrescar_productos(texto)

    def agregar_al_carrito(self, producto):
        stock_disponible = producto.get("stock", 0)

    # Cuánto ya hay en el carrito de este producto
        cantidad_en_carrito = 0
        for item in self.carrito:
            if item["producto"]["id"] == producto["id"]:
                cantidad_en_carrito = item["cantidad"]
                break

        if cantidad_en_carrito + 1 > stock_disponible:
            from tkinter import messagebox
            messagebox.showwarning(
                "Sin stock",
                f"No hay suficiente stock de '{producto['nombre']}'.\n"
                f"Disponible: {stock_disponible}",
            )
            return

        for item in self.carrito:
            if item["producto"]["id"] == producto["id"]:
                item["cantidad"] += 1
                self.actualizar_carrito()
                return

        self.carrito.append({"producto": producto, "cantidad": 1})
        self.actualizar_carrito()

    def actualizar_carrito(self):
        """Redibuja el carrito y el total."""
        for widget in self.lista_carrito.winfo_children():
            widget.destroy()

        total = 0.0

        for i, item in enumerate(self.carrito):
            p = item["producto"]
            cant = item["cantidad"]
            subtotal = p["precio"] * cant
            total += subtotal

            fila = ctk.CTkFrame(self.lista_carrito, corner_radius=8)
            fila.grid(row=i, column=0, sticky="ew", pady=3, padx=2)
            fila.columnconfigure(0, weight=1)

            ctk.CTkLabel(
                fila,
                text=f"{p['nombre']}  x{cant}",
                anchor="w",
                font=ctk.CTkFont(size=13),
            ).grid(row=0, column=0, sticky="w", padx=10, pady=(8, 0))

            ctk.CTkLabel(
                fila,
                text=f"${subtotal:.2f}",
                anchor="e",
                font=ctk.CTkFont(size=13, weight="bold"),
            ).grid(row=1, column=0, sticky="e", padx=10, pady=(0, 8))

            ctk.CTkButton(
                fila,
                text="−",
                width=32,
                height=28,
                fg_color=("#DC2626", "#EF4444"),
                hover_color=("#B91C1C", "#DC2626"),
                command=lambda prod_id=p["id"]: self.quitar_del_carrito(prod_id),
            ).grid(row=0, column=1, rowspan=2, padx=8, pady=6)

        self.label_total.configure(text=f"Total: ${total:.2f}")

    def quitar_del_carrito(self, producto_id):
        """Resta 1 unidad; si llega a 0, saca el producto."""
        for item in self.carrito:
            if item["producto"]["id"] == producto_id:
                item["cantidad"] -= 1
                if item["cantidad"] <= 0:
                    self.carrito.remove(item)
                break
        self.actualizar_carrito()

    def vaciar_carrito(self):
        self.carrito.clear()
        self.actualizar_carrito()

    def cobrar(self):
        if not self.carrito:
            messagebox.showwarning("Carrito vacío", "Agrega productos antes de cobrar.")
            return

        total = sum(
            i["producto"]["precio"] * i["cantidad"] for i in self.carrito
        )
        self.abrir_dialogo_cobro(total)

    def abrir_dialogo_cobro(self, total: float):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Cobrar")
        dialog.geometry("360x320")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()  # modal

        ctk.CTkLabel(
            dialog,
            text=f"Total a pagar: ${total:.2f}",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).pack(pady=(20, 12))

        ctk.CTkLabel(dialog, text="Método de pago").pack(anchor="w", padx=24)
        metodo = ctk.CTkComboBox(
            dialog,
            values=["Efectivo", "Punto de Venta", "Pago Móvil", "Transferencia", "Mixto"],
            width=300,
        )
        metodo.set("Efectivo")
        metodo.pack(padx=24, pady=(4, 12))

        ctk.CTkLabel(dialog, text="Monto recibido").pack(anchor="w", padx=24)
        entry_monto = ctk.CTkEntry(dialog, width=300, height=36)
        entry_monto.pack(padx=24, pady=(4, 8))
        entry_monto.insert(0, f"{total:.2f}")
        entry_monto.focus()

        label_cambio = ctk.CTkLabel(
            dialog,
            text=f"Cambio: $0.00",
            font=ctk.CTkFont(size=14),
        )
        label_cambio.pack(pady=8)

        def actualizar_cambio(*_):
            try:
                recibido = float(entry_monto.get().strip() or 0)
                cambio = max(0.0, recibido - total)
                label_cambio.configure(text=f"Cambio: ${cambio:.2f}")
            except ValueError:
                label_cambio.configure(text="Cambio: —")

        entry_monto.bind("<KeyRelease>", actualizar_cambio)
        actualizar_cambio()

        def confirmar():
            try:
                recibido = float(entry_monto.get().strip() or 0)
            except ValueError:
                messagebox.showerror("Error", "Monto inválido", parent=dialog)
                return

            if recibido < total:
                messagebox.showerror(
                    "Error",
                    "El monto recibido es menor que el total",
                    parent=dialog,
                )
                return

            try:
                resultado = registrar_venta(
                    carrito=self.carrito,
                    metodo_pago=metodo.get(),
                    monto_recibido=recibido,
                )
            except Exception as e:
                messagebox.showerror("Error al guardar", str(e), parent=dialog)
                return

            dialog.destroy()
            messagebox.showinfo(
                "Venta registrada",
                f"Factura: {resultado['numero_factura']}\n"
                f"Total: ${resultado['total']:.2f}\n"
                f"Cambio: ${resultado['cambio']:.2f}",
            )
            self.vaciar_carrito()
            self.refrescar_productos()  # stock actualizado en pantalla

        ctk.CTkButton(
            dialog,
            text="Confirmar cobro",
            height=40,
            fg_color=("#16A34A", "#22C55E"),
            hover_color=("#15803D", "#16A34A"),
            command=confirmar,
        ).pack(padx=24, pady=16, fill="x")
        
        total = sum(i["producto"]["precio"] * i["cantidad"] for i in self.carrito)
        print(f"Cobrar: ${total:.2f}")
