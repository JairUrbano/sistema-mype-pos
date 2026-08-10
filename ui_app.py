import customtkinter as ctk
from tkinter import ttk, messagebox
import openpyxl
import database

# Configurar el estilo visual oscuro
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class SistemaMYPEApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configuración de la ventana principal
        self.title("Sistema de Gestión e Inventario MYPE - SENATI")
        self.geometry("950x650")
        self.resizable(False, False)

        # Inicializar la Base de Datos
        database.inicializar_bd()

        # Estado del Carrito de Compras
        self.carrito = []

        # Estructura de Pestañas
        self.tabview = ctk.CTkTabview(self, width=920, height=620)
        self.tabview.pack(padx=15, pady=10, fill="both", expand=True)

        self.tab_pos = self.tabview.add("🛒 Punto de Venta")
        self.tab_inventario = self.tabview.add("📦 Inventario / Productos")

        # Construir las pantallas
        self.setup_tab_pos()
        self.setup_tab_inventario()

        # Cargar datos iniciales
        self.cargar_datos_productos()

    # ==========================================
    # PESTAÑA 1: PUNTO DE VENTA (POS)
    # ==========================================
    def setup_tab_pos(self):
        # Panel Izquierdo: Selección de producto
        frame_left = ctk.CTkFrame(self.tab_pos, width=320)
        frame_left.pack(side="left", fill="y", padx=10, pady=10)

        ctk.CTkLabel(frame_left, text="Agregar a la Venta", font=("Arial", 18, "bold")).pack(pady=15)

        ctk.CTkLabel(frame_left, text="Seleccionar Producto:").pack(anchor="w", padx=15, pady=2)
        self.combo_productos = ctk.CTkComboBox(frame_left, width=280, values=[])
        self.combo_productos.pack(padx=15, pady=5)

        ctk.CTkLabel(frame_left, text="Cantidad a Vender:").pack(anchor="w", padx=15, pady=2)
        self.entry_cantidad_venta = ctk.CTkEntry(frame_left, width=280, placeholder_text="Ej. 2")
        self.entry_cantidad_venta.pack(padx=15, pady=5)

        btn_agregar = ctk.CTkButton(frame_left, text="➕ Agregar al Carrito", fg_color="#27ae60", hover_color="#219150", command=self.agregar_al_carrito)
        btn_agregar.pack(padx=15, pady=20)

        # Panel Derecho: Tabla del Carrito y Procesar Venta
        frame_right = ctk.CTkFrame(self.tab_pos)
        frame_right.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(frame_right, text="Carrito de Compras", font=("Arial", 18, "bold")).pack(pady=10)

        # Tabla del Carrito (Treeview)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2b2b2b", foreground="white", fieldbackground="#2b2b2b", rowheight=25)
        style.map("Treeview", background=[("selected", "#1f538d")])

        self.tree_carrito = ttk.Treeview(frame_right, columns=("ID", "Producto", "Precio", "Cant", "Subtotal"), show="headings", height=10)
        self.tree_carrito.heading("ID", text="ID")
        self.tree_carrito.heading("Producto", text="Producto")
        self.tree_carrito.heading("Precio", text="Precio (S/)")
        self.tree_carrito.heading("Cant", text="Cant.")
        self.tree_carrito.heading("Subtotal", text="Subtotal (S/)")

        self.tree_carrito.column("ID", width=40, anchor="center")
        self.tree_carrito.column("Producto", width=180)
        self.tree_carrito.column("Precio", width=80, anchor="e")
        self.tree_carrito.column("Cant", width=50, anchor="center")
        self.tree_carrito.column("Subtotal", width=90, anchor="e")
        self.tree_carrito.pack(padx=10, pady=5, fill="both", expand=True)

        # Total y Botones de Venta
        frame_total = ctk.CTkFrame(frame_right)
        frame_total.pack(fill="x", padx=10, pady=10)

        self.lbl_total = ctk.CTkLabel(frame_total, text="Total: S/ 0.00", font=("Arial", 20, "bold"), text_color="#2ecc71")
        self.lbl_total.pack(side="left", padx=15, pady=10)

        btn_procesar = ctk.CTkButton(frame_total, text="💳 Finalizar Venta", font=("Arial", 14, "bold"), fg_color="#2980b9", command=self.procesar_venta)
        btn_procesar.pack(side="right", padx=10, pady=10)

        btn_limpiar = ctk.CTkButton(frame_total, text="🗑️ Vaciar Carrito", fg_color="#e74c3c", hover_color="#c0392b", command=self.vaciar_carrito)
        btn_limpiar.pack(side="right", padx=5, pady=10)

    # ==========================================
    # PESTAÑA 2: INVENTARIO / PRODUCTOS (CRUD)
    # ==========================================
    def setup_tab_inventario(self):
        # Formulario para registrar producto
        frame_form = ctk.CTkFrame(self.tab_inventario)
        frame_form.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(frame_form, text="Registrar Nuevo Producto", font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=4, pady=10)

        self.entry_nom = ctk.CTkEntry(frame_form, placeholder_text="Nombre Producto")
        self.entry_nom.grid(row=1, column=0, padx=5, pady=5)

        self.entry_pre = ctk.CTkEntry(frame_form, placeholder_text="Precio (Ej. 5.50)")
        self.entry_pre.grid(row=1, column=1, padx=5, pady=5)

        self.entry_stock = ctk.CTkEntry(frame_form, placeholder_text="Stock Inicial")
        self.entry_stock.grid(row=1, column=2, padx=5, pady=5)

        self.entry_cat = ctk.CTkEntry(frame_form, placeholder_text="Categoría")
        self.entry_cat.grid(row=1, column=3, padx=5, pady=5)

        btn_guardar = ctk.CTkButton(frame_form, text="💾 Guardar Producto", fg_color="#27ae60", command=self.guardar_producto)
        btn_guardar.grid(row=2, column=0, columnspan=4, pady=10)

        # Tabla de Productos en Inventario
        self.tree_inventario = ttk.Treeview(self.tab_inventario, columns=("ID", "Nombre", "Precio", "Stock", "Categoría"), show="headings", height=10)
        self.tree_inventario.heading("ID", text="ID")
        self.tree_inventario.heading("Nombre", text="Nombre del Producto")
        self.tree_inventario.heading("Precio", text="Precio (S/)")
        self.tree_inventario.heading("Stock", text="Stock")
        self.tree_inventario.heading("Categoría", text="Categoría")

        self.tree_inventario.column("ID", width=50, anchor="center")
        self.tree_inventario.column("Nombre", width=250)
        self.tree_inventario.column("Precio", width=100, anchor="e")
        self.tree_inventario.column("Stock", width=80, anchor="center")
        self.tree_inventario.column("Categoría", width=150)
        self.tree_inventario.pack(padx=10, pady=10, fill="both", expand=True)

        # Acciones de Inventario
        frame_acciones = ctk.CTkFrame(self.tab_inventario)
        frame_acciones.pack(fill="x", padx=10, pady=5)

        btn_eliminar = ctk.CTkButton(frame_acciones, text="❌ Eliminar Seleccionado", fg_color="#e74c3c", command=self.eliminar_producto)
        btn_eliminar.pack(side="left", padx=10, pady=10)

        btn_excel = ctk.CTkButton(frame_acciones, text="📊 Exportar Ventas a Excel", fg_color="#1d6f42", hover_color="#145230", command=self.exportar_excel)
        btn_excel.pack(side="right", padx=10, pady=10)

    # ==========================================
    # LÓGICA DE EVENTOS Y OPERACIONES
    # ==========================================

    def cargar_datos_productos(self):
        """Carga la lista de productos en la tabla y en el desplegable del POS."""
        self.productos_lista = database.obtener_todos_productos()

        # Limpiar tabla inventario
        for item in self.tree_inventario.get_children():
            self.tree_inventario.delete(item)

        opciones_combo = []
        for p in self.productos_lista:
            # Llenar tabla inventario
            self.tree_inventario.insert("", "end", values=(p['id'], p['nombre'], f"S/ {p['precio']:.2f}", p['stock'], p['categoria']))
            # Formato combo: "ID - Nombre (Stock: X)"
            opciones_combo.append(f"{p['id']} - {p['nombre']} | Stock: {p['stock']} | S/ {p['precio']:.2f}")

        if opciones_combo:
            self.combo_productos.configure(values=opciones_combo)
            self.combo_productos.set(opciones_combo[0])
        else:
            self.combo_productos.configure(values=["No hay productos"])

    def agregar_al_carrito(self):
        val = self.combo_productos.get()
        cant_str = self.entry_cantidad_venta.get()

        if not val or "No hay productos" in val or not cant_str.isdigit():
            messagebox.showerror("Error", "Seleccione un producto e ingrese una cantidad válida.")
            return

        prod_id = int(val.split(" - ")[0])
        cantidad = int(cant_str)

        # Buscar el producto en la lista
        prod = next((p for p in self.productos_lista if p['id'] == prod_id), None)
        if not prod:
            return

        if cantidad > prod['stock']:
            messagebox.showwarning("Stock Insuficiente", f"Solo hay {prod['stock']} unidades disponibles de '{prod['nombre']}'.")
            return

        subtotal = prod['precio'] * cantidad
        self.carrito.append({'id': prod['id'], 'nombre': prod['nombre'], 'precio': prod['precio'], 'cantidad': cantidad, 'subtotal': subtotal})

        self.actualizar_vista_carrito()
        self.entry_cantidad_venta.delete(0, 'end')

    def actualizar_vista_carrito(self):
        for item in self.tree_carrito.get_children():
            self.tree_carrito.delete(item)

        total = 0
        for item in self.carrito:
            self.tree_carrito.insert("", "end", values=(item['id'], item['nombre'], f"S/ {item['precio']:.2f}", item['cantidad'], f"S/ {item['subtotal']:.2f}"))
            total += item['subtotal']

        self.lbl_total.configure(text=f"Total: S/ {total:.2f}")

    def vaciar_carrito(self):
        self.carrito.clear()
        self.actualizar_vista_carrito()

    def procesar_venta(self):
        exito, msj = database.registrar_venta(self.carrito)
        if exito:
            messagebox.showinfo("Éxito", msj)
            self.vaciar_carrito()
            self.cargar_datos_productos()  # Recargar inventario actualizado
        else:
            messagebox.showerror("Error", msj)

    def guardar_producto(self):
        nom = self.entry_nom.get().strip()
        pre = self.entry_pre.get().strip()
        stock = self.entry_stock.get().strip()
        cat = self.entry_cat.get().strip() or "General"

        try:
            precio_flt = float(pre)
            stock_int = int(stock)
            if not nom or precio_flt <= 0 or stock_int < 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "Ingrese datos válidos para el producto (Precio y Stock deben ser números positivos).")
            return

        database.agregar_producto(nom, precio_flt, stock_int, cat)
        messagebox.showinfo("Éxito", f"Producto '{nom}' guardado correctamente.")

        # Limpiar formulario
        self.entry_nom.delete(0, 'end')
        self.entry_pre.delete(0, 'end')
        self.entry_stock.delete(0, 'end')
        self.entry_cat.delete(0, 'end')

        self.cargar_datos_productos()

    def eliminar_producto(self):
        selected = self.tree_inventario.selection()
        if not selected:
            messagebox.showwarning("Atención", "Seleccione un producto de la tabla para eliminar.")
            return

        item_vals = self.tree_inventario.item(selected[0], "values")
        prod_id = item_vals[0]
        prod_nom = item_vals[1]

        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar el producto '{prod_nom}'?"):
            database.eliminar_producto(prod_id)
            self.cargar_datos_productos()

    def exportar_excel(self):
        historial = database.obtener_historial_ventas()
        if not historial:
            messagebox.showwarning("Atención", "No hay ventas registradas para exportar.")
            return

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Historial de Ventas"

        # Encabezados de la hoja de Excel
        ws.append(["ID Venta", "Fecha y Hora", "Producto", "Cantidad", "Precio Unit. (S/)", "Subtotal (S/)", "Total Venta (S/)"])

        for row in historial:
            ws.append([
                row["venta_id"], row["fecha"], row["nombre_producto"],
                row["cantidad"], row["precio_unitario"], row["subtotal"], row["total"]
            ])

        nombre_archivo = "Reporte_Ventas_MYPE.xlsx"
        wb.save(nombre_archivo)
        messagebox.showinfo("Éxito", f"Reporte exportado exitosamente como '{nombre_archivo}' en la carpeta del proyecto.")