import math
import os
import tkinter as tk
from tkinter import ttk, messagebox

SEPARADOR = "!"
RUTA_ARCHIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inventario.txt")


class InventarioError(Exception):
    pass


class Validaciones:
    @staticmethod
    def texto(valor: str, campo: str) -> str:
        valor = valor.strip()
        if not valor:
            raise InventarioError(f"El campo {campo} es obligatorio")
        if SEPARADOR in valor:
            raise InventarioError(f"El campo {campo} no puede contener el símbolo {SEPARADOR}")
        return valor

    @staticmethod
    def precio(valor: str) -> float:
        try:
            numero = float(valor.strip().replace(",", "."))
        except ValueError:
            raise InventarioError("El precio debe ser un número") from None
        if not math.isfinite(numero) or numero < 0:
            raise InventarioError("El precio debe ser un número mayor o igual a cero")
        return numero

    @staticmethod
    def cantidad(valor: str) -> int:
        try:
            numero = int(valor.strip())
        except ValueError:
            raise InventarioError("La cantidad debe ser un número entero") from None
        if numero < 0:
            raise InventarioError("La cantidad no puede ser negativa")
        return numero


class Producto:
    def __init__(self, codigo: str, nombre: str, precio: float, cantidad: int):
        self.codigo = codigo
        self.nombre = nombre
        self.precio = precio
        self.cantidad = cantidad

    def convertir_linea(self) -> str:
        return SEPARADOR.join((self.codigo, self.nombre, str(self.precio), str(self.cantidad)))

    def formatear_precio(self) -> str:
        texto = f"{self.precio:,.2f}"
        return "$ " + texto.replace(",", "#").replace(".", ",").replace("#", ".")

    @staticmethod
    def desde_linea(linea: str) -> "Producto":
        partes = linea.split(SEPARADOR)
        try:
            if len(partes) != 4:
                raise ValueError
            return Producto(partes[0], partes[1], float(partes[2]), int(partes[3]))
        except ValueError:
            raise InventarioError(f"Línea con formato inválido en el archivo: {linea}") from None


class Inventario:
    def __init__(self, ruta: str):
        self._ruta = ruta

    def leer_todos(self) -> list[Producto]:
        if not os.path.exists(self._ruta):
            return []
        try:
            with open(self._ruta, "r", encoding="utf-8-sig") as archivo:
                lineas = [linea.strip() for linea in archivo if linea.strip()]
        except OSError:
            raise InventarioError(f"No se pudo leer el archivo {os.path.basename(self._ruta)}") from None
        return [Producto.desde_linea(linea) for linea in lineas]

    def escribir_todos(self, productos: list[Producto]) -> None:
        temporal = self._ruta + ".tmp"
        try:
            with open(temporal, "w", encoding="utf-8") as archivo:
                for producto in productos:
                    archivo.write(producto.convertir_linea() + "\n")
            os.replace(temporal, self._ruta)
        except OSError:
            raise InventarioError(f"No se pudo escribir el archivo {os.path.basename(self._ruta)}") from None

    def buscar(self, codigo: str) -> Producto:
        for producto in self.leer_todos():
            if producto.codigo.lower() == codigo.lower():
                return producto
        raise InventarioError(f"El producto con código {codigo} no existe")

    def crear(self, producto: Producto) -> None:
        productos = self.leer_todos()
        if any(existente.codigo.lower() == producto.codigo.lower() for existente in productos):
            raise InventarioError(f"Ya existe un producto con el código {producto.codigo}")
        productos.append(producto)
        self.escribir_todos(productos)

    def actualizar(self, producto: Producto) -> None:
        productos = self.leer_todos()
        for existente in productos:
            if existente.codigo.lower() == producto.codigo.lower():
                existente.nombre = producto.nombre
                existente.precio = producto.precio
                existente.cantidad = producto.cantidad
                self.escribir_todos(productos)
                return
        raise InventarioError(f"El producto con código {producto.codigo} no existe")

    def eliminar(self, codigo: str) -> None:
        productos = self.leer_todos()
        restantes = [existente for existente in productos if existente.codigo.lower() != codigo.lower()]
        if len(restantes) == len(productos):
            raise InventarioError(f"El producto con código {codigo} no existe")
        self.escribir_todos(restantes)


class VentanaInventario:
    def __init__(self, root: tk.Tk, inventario: Inventario):
        self.root = root
        self.inventario = inventario
        self.campos = {}
        self.codigos = {}
        self.tabla = None
        self.lbl_estado = None
        self.root.title("Inventario de Productos")
        self.root.resizable(False, False)
        self.inicio()
        try:
            self.cargar_tabla()
        except InventarioError as error:
            self.mostrar_error(str(error))

    def inicio(self) -> None:
        marco = ttk.LabelFrame(self.root, text="Datos del producto", padding=15)
        marco.pack(fill="x", padx=20, pady=(20, 10))
        for fila, etiqueta in enumerate(("Código", "Nombre", "Precio", "Cantidad")):
            ttk.Label(marco, text=f"{etiqueta}:").grid(row=fila, column=0, sticky="w", pady=4)
            entrada = ttk.Entry(marco, width=40)
            entrada.grid(row=fila, column=1, sticky="w", padx=12)
            self.campos[etiqueta] = entrada
        botones = ttk.Frame(self.root)
        botones.pack(pady=6)
        for texto, comando in (("Crear (Create)", self.crear), ("Leer (Read)", self.leer),
                               ("Actualizar (Update)", self.actualizar), ("Eliminar (Delete)", self.eliminar),
                               ("Limpiar", self.limpiar)):
            ttk.Button(botones, text=texto, command=comando).pack(side="left", padx=4)
        contenedor = ttk.Frame(self.root)
        contenedor.pack(padx=20, pady=(10, 0))
        self.tabla = ttk.Treeview(contenedor, columns=("codigo", "nombre", "precio", "cantidad"),
                                  show="headings", height=10, selectmode="browse")
        for columna, titulo, ancho, ancla in (("codigo", "CÓDIGO", 90, "w"), ("nombre", "NOMBRE", 240, "w"),
                                              ("precio", "PRECIO", 110, "e"), ("cantidad", "CANTIDAD", 90, "e")):
            self.tabla.heading(columna, text=titulo)
            self.tabla.column(columna, width=ancho, anchor=ancla)
        barra = ttk.Scrollbar(contenedor, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=barra.set)
        self.tabla.pack(side="left")
        barra.pack(side="left", fill="y")
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
        self.lbl_estado = ttk.Label(self.root, text="")
        self.lbl_estado.pack(anchor="w", padx=20, pady=(10, 16))
        self.campos["Código"].focus_set()

    def leer_campos(self) -> Producto:
        codigo = Validaciones.texto(self.campos["Código"].get(), "Código")
        nombre = Validaciones.texto(self.campos["Nombre"].get(), "Nombre")
        precio = Validaciones.precio(self.campos["Precio"].get())
        cantidad = Validaciones.cantidad(self.campos["Cantidad"].get())
        return Producto(codigo, nombre, precio, cantidad)

    def cargar_tabla(self) -> int:
        productos = self.inventario.leer_todos()
        self.tabla.delete(*self.tabla.get_children())
        self.codigos.clear()
        for producto in productos:
            fila = self.tabla.insert("", tk.END, values=(producto.codigo, producto.nombre,
                                                         producto.formatear_precio(), producto.cantidad))
            self.codigos[fila] = producto.codigo
        return len(productos)

    def seleccionar_fila(self, codigo: str) -> None:
        for fila, codigo_fila in self.codigos.items():
            if codigo_fila.lower() == codigo.lower():
                self.tabla.selection_set(fila)
                self.tabla.see(fila)
                return

    def mostrar_producto(self, producto: Producto) -> None:
        precio = str(int(producto.precio)) if producto.precio.is_integer() else str(producto.precio)
        valores = {"Código": producto.codigo, "Nombre": producto.nombre,
                   "Precio": precio, "Cantidad": str(producto.cantidad)}
        for etiqueta, valor in valores.items():
            self.campos[etiqueta].delete(0, tk.END)
            self.campos[etiqueta].insert(0, valor)

    def mostrar_estado(self, mensaje: str) -> None:
        self.lbl_estado.config(text=mensaje, foreground="#1b7f3b")

    def mostrar_error(self, mensaje: str) -> None:
        messagebox.showerror("Error", mensaje, parent=self.root)

    def crear(self) -> None:
        try:
            producto = self.leer_campos()
            self.inventario.crear(producto)
            self.cargar_tabla()
        except InventarioError as error:
            self.mostrar_error(str(error))
            return
        self.limpiar()
        self.mostrar_estado(f"Producto {producto.codigo} creado correctamente")

    def leer(self) -> None:
        codigo = self.campos["Código"].get().strip()
        try:
            total = self.cargar_tabla()
            producto = self.inventario.buscar(codigo) if codigo else None
        except InventarioError as error:
            self.mostrar_error(str(error))
            return
        if producto is None:
            self.tabla.selection_remove(self.tabla.selection())
            self.mostrar_estado(f"{total} producto(s) en el inventario")
            return
        self.mostrar_producto(producto)
        self.seleccionar_fila(producto.codigo)
        self.mostrar_estado(f"Producto {producto.codigo} encontrado")

    def actualizar(self) -> None:
        try:
            producto = self.leer_campos()
            self.inventario.actualizar(producto)
            self.cargar_tabla()
        except InventarioError as error:
            self.mostrar_error(str(error))
            return
        self.seleccionar_fila(producto.codigo)
        self.mostrar_estado(f"Producto {producto.codigo} actualizado correctamente")

    def eliminar(self) -> None:
        try:
            codigo = Validaciones.texto(self.campos["Código"].get(), "Código")
            producto = self.inventario.buscar(codigo)
        except InventarioError as error:
            self.mostrar_error(str(error))
            return
        if not messagebox.askyesno("Confirmar", f"¿Eliminar el producto {producto.codigo} - {producto.nombre}?",
                                   parent=self.root):
            return
        try:
            self.inventario.eliminar(producto.codigo)
            self.cargar_tabla()
        except InventarioError as error:
            self.mostrar_error(str(error))
            return
        self.limpiar()
        self.mostrar_estado(f"Producto {producto.codigo} eliminado correctamente")

    def limpiar(self) -> None:
        for entrada in self.campos.values():
            entrada.delete(0, tk.END)
        self.tabla.selection_remove(self.tabla.selection())
        self.lbl_estado.config(text="")
        self.campos["Código"].focus_set()

    def seleccionar(self, evento: tk.Event) -> None:
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        try:
            producto = self.inventario.buscar(self.codigos[seleccion[0]])
        except InventarioError as error:
            self.mostrar_error(str(error))
            return
        self.mostrar_producto(producto)


class Principal:
    @staticmethod
    def main() -> None:
        root = tk.Tk()
        VentanaInventario(root, Inventario(RUTA_ARCHIVO))
        root.mainloop()


if __name__ == "__main__":
    Principal.main()
