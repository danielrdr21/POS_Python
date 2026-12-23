# Sistema POS de escritorio

Punto de venta desarrollado en **Python** con interfaz gráfica (**CustomTkinter**) y base de datos **SQLite**.

## Características

- Gestión de productos (alta, edición, desactivación y búsqueda)
- Módulo de ventas con carrito y cobro
- Métodos de pago y cálculo de cambio
- Actualización automática de stock al vender
- Reportes del día e historial con detalle por factura
- Arquitectura en capas (vistas / repositorios / SQLite)

## Requisitos

- Python 3.10+
- `customtkinter`
- `pillow`

## Instalación

```bash
git clone https://github.com/danielrdr21/POS_Python.git
cd POS_Python
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install customtkinter pillow
python main.py
