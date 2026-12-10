# Inventario de Productos: CRUD con interfaz gráfica y archivos de texto

Aplicación de escritorio en **Python (tkinter)** para administrar un inventario de productos. Los datos se guardan en un **archivo de texto plano** (`inventario.txt`) y se manejan desde un formulario con los cuatro botones de un CRUD: **Crear (Create)**, **Leer (Read)**, **Actualizar (Update)** y **Eliminar (Delete)**.

## Información académica

| | |
|---|---|
| **Universidad** | Universidad Nacional de Colombia, Sede Medellín |
| **Curso** | Programación Orientada a Objetos 2026-2S |
| **Actividad** | Actividad 6: Interfaz Gráfica y Archivos de Texto |
| **Estudiante** | Leonardo Angel Iriarte Arrieta |
| **Docente** | Walter Hugo Arboleda Mazo |
| **Fecha de entrega** | 10 de diciembre de 2026 |

## Funcionalidades

| Botón | Qué hace |
|---|---|
| **Crear (Create)** | Valida los datos del formulario y agrega el producto al final del archivo. No permite códigos repetidos. |
| **Leer (Read)** | Con el campo *Código* vacío, recarga el archivo y muestra todos los productos en la tabla. Con un código escrito, busca ese producto, lo selecciona en la tabla y rellena el formulario. |
| **Actualizar (Update)** | Busca el producto por su código y reemplaza su nombre, precio y cantidad con los valores del formulario. |
| **Eliminar (Delete)** | Busca el producto por su código, pide confirmación y lo borra del archivo. |
| **Limpiar** | Vacía el formulario y quita la selección de la tabla. |

Además, al hacer clic en una fila de la tabla sus datos se cargan en el formulario, lo que facilita actualizar o eliminar.

## Datos de cada producto

| Campo | Tipo | Regla |
|---|---|---|
| Código | texto | Obligatorio y único (no distingue mayúsculas de minúsculas). Identifica al producto. |
| Nombre | texto | Obligatorio. |
| Precio | número | Mayor o igual a cero. Acepta punto o coma como separador decimal. |
| Cantidad | entero | Mayor o igual a cero. |

Los campos de texto no pueden contener el símbolo `!`, porque es el separador del archivo. Cuando un dato no es válido, la aplicación muestra un mensaje de error y no modifica el archivo.

## Formato del archivo de datos

El archivo `inventario.txt` se crea automáticamente en la misma carpeta del programa cuando se guarda el primer producto. Cada línea es un producto, con los campos separados por `!`:

```
codigo!nombre!precio!cantidad
```

Ejemplo:

```
P001!Arroz 500 g!3500.0!40
P002!Leche entera 1 L!4200.5!25
```

Si se edita el archivo a mano, hay que respetar este formato. Si una línea es inválida, la aplicación avisa y no sobrescribe el archivo.

## Requisitos

- Python 3.9 o superior.
- tkinter, que viene incluido en el instalador oficial de Python para Windows y macOS. En Linux se instala con `sudo apt install python3-tk`.
- No se necesitan librerías externas.

## Ejecución

1. Clone o descargue este repositorio (botón **Code**, opción **Download ZIP**).
2. Abra una terminal en la carpeta del proyecto.
3. Ejecute:

```
python "Actividad 6 - Inventario.py"
```

## Estructura del código

| Clase | Responsabilidad |
|---|---|
| `Principal` | Punto de entrada: crea la ventana y arranca la aplicación. |
| `VentanaInventario` | Formulario, botones y tabla. Atiende los eventos de la interfaz. |
| `Inventario` | Lee y escribe `inventario.txt`; implementa las operaciones crear, leer, actualizar y eliminar. |
| `Producto` | Representa un producto y lo convierte desde y hacia una línea del archivo. |
| `Validaciones` | Métodos estáticos que validan los datos del formulario. |
| `InventarioError` | Excepción propia para los errores de validación, de datos y de archivo. |

## Contenido del repositorio

```
├── Actividad 6 - Inventario.py   Código fuente de la aplicación
└── README.md                     Este archivo
```

Los diagramas de clases y de casos de uso, junto con la captura de la aplicación funcionando, se encuentran en el informe en PDF entregado al docente.

## Autor

Leonardo Angel Iriarte Arrieta, estudiante de la Universidad Nacional de Colombia, Sede Medellín. Proyecto de uso académico.
