import customtkinter as ctk
from tkinter import messagebox
from  database.data.productos_repo import (
    listar_productos,
    crear_producto,
    actualizar_producto,
    desactivar_producto,
    asegurar_categoria_default,
)


class productos(ctk.CTkFrame):
    def __init__(self, master,**kwargs):
        super().__init__(master, fg_color= "transparent", **kwargs)
        
        self.producto_editando = None
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        
        #    Cabecera 
        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 8))
        cab.columnconfigure(0, weight=1)

        ctk.CTkLabel(
            cab, text="Productos", font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(cab, text="+ Nuevo", width=110, command=self.modo_nuevo).grid(
            row=0, column=1, padx=(8, 0)
        )
        
        #  Cuerpo: formulario | lista 
        cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        cuerpo.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.columnconfigure(1, weight=2)
        cuerpo.rowconfigure(0, weight=1)
        
        # Formulario
        self.frame_form = ctk.CTkFrame(cuerpo, corner_radius=10)
        self.frame_form.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(
            self.frame_form, text="Datos del producto",
            font=ctk.CTkFont(size=15, weight="bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=15, pady=(15, 10))

        self.entradas = {}
        campos = [
            ("codigo", "Código de barras"),
            ("nombre", "Nombre"),
            ("precio_venta", "Precio venta"),
            ("precio_compra", "Precio compra"),
            ("stock", "Stock actual"),
            ("stock_minimo", "Stock mínimo"),
        ]

        for i, (clave, etiqueta) in enumerate(campos, start=1):
            ctk.CTkLabel(self.frame_form, text=etiqueta).grid(
                row=i, column=0, sticky="w", padx=15, pady=4
            )
            entry = ctk.CTkEntry(self.frame_form, height=34)
            entry.grid(row=i, column=1, sticky="ew", padx=(0, 15), pady=4)
            self.entradas[clave] = entry

        self.frame_form.columnconfigure(1, weight=1)

        self.boton_guardar = ctk.CTkButton(
            self.frame_form, text="Guardar", height=38, command=self.guardar
        )
        self.boton_guardar.grid(
            row=len(campos) + 1, column=0, columnspan=2,
            sticky="ew", padx=15, pady=(15, 8)
        )

        self.boton_cancelar = ctk.CTkButton(
            self.frame_form,
            text="Cancelar edición",
            height=34,
            fg_color="transparent",
            border_width=1,
            command=self.modo_nuevo,
        )
        self.boton_cancelar.grid(
            row=len(campos) + 2, column=0, columnspan=2,
            sticky="ew", padx=15, pady=(0, 15)
        )
        
        # Lista
        self.frame_lista = ctk.CTkFrame(cuerpo, corner_radius=10)
        self.frame_lista.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self.frame_lista.rowconfigure(1, weight=1)
        self.frame_lista.columnconfigure(0, weight=1)
        
        # Buscador de la lista
        self.busqueda = ctk.CTkEntry(
            self.frame_lista, placeholder_text="Buscar en inventario...", height=36
        )
        self.busqueda.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        self.busqueda.bind("<KeyRelease>", lambda e: self.refrescar_lista())

        self.lista = ctk.CTkScrollableFrame(self.frame_lista, fg_color="transparent")
        self.lista.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 12))
        self.lista.columnconfigure(0, weight=1)

        asegurar_categoria_default()
        self.modo_nuevo()
        self.refrescar_lista()
        
        # ---------- UI helpers ----------

    def modo_nuevo(self):
        self.producto_editando = None
        self.boton_guardar.configure(text="Guardar producto")
        for entry in self.entradas.values():
            entry.delete(0, "end")
        self.entradas["stock"].insert(0, "0")
        self.entradas["stock_minimo"].insert(0, "5")
        self.entradas["precio_compra"].insert(0, "0")

    def cargar_en_formulario(self, p):
        self.producto_editando = p["id"]
        self.boton_guardar.configure(text="Actualizar producto")
        valores = {
            "codigo": p["codigo"],
            "nombre": p["nombre"],
            "precio_venta": str(p["precio"]),
            "precio_compra": str(p.get("precio_compra", 0)),
            "stock": str(p["stock"]),
            "stock_minimo": str(p.get("stock_minimo", 5)),
        }
        for clave, valor in valores.items():
            self.entradas[clave].delete(0, "end")
            self.entradas[clave].insert(0, valor)

    def refrescar_lista(self):
        for w in self.lista.winfo_children():
            w.destroy()

        filtro = self.busqueda.get().strip()
        items = listar_productos(filtro)

        if not items:
            ctk.CTkLabel(self.lista, text="No hay productos", text_color="gray").grid(
                row=0, column=0, pady=20
            )
            return

        for i, p in enumerate(items):
            fila = ctk.CTkFrame(self.lista, corner_radius=8)
            fila.grid(row=i, column=0, sticky="ew", pady=4, padx=4)
            fila.columnconfigure(0, weight=1)

            texto = f"{p['nombre']}\n{p['codigo']}  ·  ${p['precio']:.2f}  ·  Stock: {p['stock']}"
            ctk.CTkLabel(fila, text=texto, justify="left", anchor="w").grid(
                row=0, column=0, sticky="w", padx=12, pady=10
            )

            ctk.CTkButton(
                fila, text="Editar", width=70, height=30,
                command=lambda prod=p: self.cargar_en_formulario(prod),
            ).grid(row=0, column=1, padx=(4, 4), pady=8)

            ctk.CTkButton(
                fila, text="Quitar", width=70, height=30,
                fg_color=("#DC2626", "#EF4444"),
                hover_color=("#B91C1C", "#DC2626"),
                command=lambda pid=p["id"]: self.quitar(pid),
            ).grid(row=0, column=2, padx=(0, 10), pady=8)
            
            # ---------- Acciones ----------

    def guardar(self):
        try:
            codigo = self.entradas["codigo"].get().strip()
            nombre = self.entradas["nombre"].get().strip()
            precio_venta = float(self.entradas["precio_venta"].get().strip() or 0)
            precio_compra = float(self.entradas["precio_compra"].get().strip() or 0)
            stock = int(self.entradas["stock"].get().strip() or 0)
            stock_minimo = int(self.entradas["stock_minimo"].get().strip() or 5)
        except ValueError:
            messagebox.showerror("Error", "Precio y stock deben ser números válidos")
            return

        if not codigo or not nombre:
            messagebox.showerror("Error", "Código y nombre son obligatorios")
            return

        try:
            if self.producto_editando is None:
                cat_id = asegurar_categoria_default()
                crear_producto(
                    codigo, nombre, precio_venta, stock, stock_minimo,
                    precio_compra, categoria_id=cat_id,
                )
            else:
                actualizar_producto(
                    self.producto_editando, codigo, nombre, precio_venta,
                    stock, stock_minimo, precio_compra,
                )
        except Exception as e:
            messagebox.showerror("Error al guardar", str(e))
            return

        self.modo_nuevo()
        self.refrescar_lista()

    def quitar(self, producto_id: int):
        if not messagebox.askyesno("Confirmar", "¿Desactivar este producto?"):
            return
        desactivar_producto(producto_id)
        if self.producto_editando == producto_id:
            self.modo_nuevo()
        self.refrescar_lista()