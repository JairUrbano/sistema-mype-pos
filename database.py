import sqlite3
from datetime import datetime

DB_NAME = "mype_pos.db"

def obtener_conexion():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def inicializar_bd():
    conn = obtener_conexion()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL,
            stock INTEGER NOT NULL,
            categoria TEXT DEFAULT 'General'
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            total REAL NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS detalle_ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venta_id INTEGER NOT NULL,
            producto_id INTEGER NOT NULL,
            nombre_producto TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            precio_unitario REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (venta_id) REFERENCES ventas (id),
            FOREIGN KEY (producto_id) REFERENCES productos (id)
        )
    ''')

    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM productos")
    if cursor.fetchone()[0] == 0:
        productos_demo = [
            ("Arroz Extra 1kg", 4.50, 50, "Abarrotes"),
            ("Aceite Vegetal 1L", 8.90, 30, "Abarrotes"),
            ("Gaseosa 1.5L", 6.00, 20, "Bebidas"),
            ("Detergente 800g", 7.20, 15, "Limpieza")
        ]
        cursor.executemany('''
            INSERT INTO productos (nombre, precio, stock, categoria)
            VALUES (?, ?, ?, ?)
        ''', productos_demo)
        conn.commit()

    conn.close()

def obtener_todos_productos():
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM productos ORDER BY id DESC")
    filas = cursor.fetchall()
    conn.close()
    return [dict(f) for f in filas]

def agregar_producto(nombre, precio, stock, categoria):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO productos (nombre, precio, stock, categoria)
        VALUES (?, ?, ?, ?)
    ''', (nombre, precio, stock, categoria))
    conn.commit()
    conn.close()

def actualizar_stock_producto(producto_id, nuevo_stock):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("UPDATE productos SET stock = ? WHERE id = ?", (nuevo_stock, producto_id))
    conn.commit()
    conn.close()

def eliminar_producto(producto_id):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
    conn.commit()
    conn.close()

def registrar_venta(carrito):
    if not carrito:
        return False, "El carrito está vacío."

    conn = obtener_conexion()
    cursor = conn.cursor()

    try:
        for item in carrito:
            cursor.execute("SELECT stock FROM productos WHERE id = ?", (item['id'],))
            res = cursor.fetchone()
            if not res or res['stock'] < item['cantidad']:
                conn.close()
                return False, f"Stock insuficiente para '{item['nombre']}'."

        total_venta = sum(item['precio'] * item['cantidad'] for item in carrito)
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute('''
            INSERT INTO ventas (fecha, total) VALUES (?, ?)
        ''', (fecha_actual, total_venta))
        venta_id = cursor.lastrowid

        for item in carrito:
            subtotal = item['precio'] * item['cantidad']
            cursor.execute('''
                INSERT INTO detalle_ventas 
                (venta_id, producto_id, nombre_producto, cantidad, precio_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (venta_id, item['id'], item['nombre'], item['cantidad'], item['precio'], subtotal))

            cursor.execute('''
                UPDATE productos SET stock = stock - ? WHERE id = ?
            ''', (item['cantidad'], item['id']))

        conn.commit()
        conn.close()
        return True, f"¡Venta #{venta_id} procesada con éxito! Total: S/ {total_venta:.2f}"

    except Exception as e:
        conn.rollback()
        conn.close()
        return False, f"Error al procesar la venta: {str(e)}"

def obtener_historial_ventas():
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT v.id AS venta_id, v.fecha, v.total,
               dv.nombre_producto, dv.cantidad, dv.precio_unitario, dv.subtotal
        FROM ventas v
        JOIN detalle_ventas dv ON v.id = dv.venta_id
        ORDER BY v.id DESC
    ''')
    filas = cursor.fetchall()
    conn.close()
    return [dict(f) for f in filas]