# Catálogo Contra Pared - E-commerce con Streamlit 🏓

Aplicación web de e-commerce construida con Streamlit que extrae automáticamente los productos del catálogo PDF 2025 de Contra Pared y permite a los usuarios:
- 🛍️ Ver productos con fotos y detalles
- 🛒 Agregar productos al carrito con selección de talle y cantidad
- 📊 Control de stock en tiempo real
- 💬 Procesar pedidos por WhatsApp
- 📱 Interfaz responsive con botones flotantes

## 🚀 Deploy en Streamlit Cloud

### Opción 1: Deploy desde GitHub (Recomendado)

1. **Sube tu repositorio a GitHub:**
   ```bash
   git add .
   git commit -m "Preparar para deploy"
   git push origin main
   ```

2. **Deploy en Streamlit Cloud:**
   - Ve a [share.streamlit.io](https://share.streamlit.io)
   - Haz clic en "New app"
   - Conecta tu repositorio de GitHub
   - Selecciona:
     - Repository: `tu-usuario/contraparedpaletas`
     - Branch: `main`
     - Main file path: `main.py`
   - Haz clic en "Deploy!"

3. **Archivos importantes para el deploy:**
   - ✅ `requirements.txt` - Dependencias Python
   - ✅ `.streamlit/config.toml` - Configuración de tema y servidor
   - ✅ `main.py` - Aplicación principal
   - ✅ `Catalogo 2025 contrapared.pdf` - Catálogo fuente
   - ✅ `stock_productos.csv` - Inventario

### Opción 2: Deploy Local con Docker

```bash
docker build -t contrapared-catalogo .
docker run -p 8501:8501 contrapared-catalogo
```

## 💻 Desarrollo Local

### Requisitos

- Python 3.9+

### Instalar dependencias

```bash
# Opción 1: Con pip
pip install -r requirements.txt

# Opción 2: Con pyproject.toml
pip install -e .
```

### Ejecutar la app localmente

```bash
streamlit run main.py
```

La app estará disponible en `http://localhost:8501`

## 📦 Características

### Catálogo de Productos
- **Palas**: Productos profesionales con detalles técnicos
- **Indumentaria**: Remeras, buzos, camperas, shorts y pantalones
- **Bolsos**: Premium, Esencial y Argentina
- **Accesorios**: Toallas, resina, medias, muñequeras, protectores y grips

### Funcionalidades E-commerce
- 🛒 **Carrito de compras**: Agregar/quitar productos con selección de talle
- 📊 **Control de stock**: Gestión de inventario desde `stock_productos.csv`
- 💰 **Cálculo de totales**: Precio unitario, subtotales y total general
- 📱 **Checkout por WhatsApp**: Envío automático del pedido formateado
- 🎨 **Diseño adaptativo**: Fondo tipo cancha, botones flotantes
- 📸 **Imágenes automáticas**: Extracción inteligente desde el PDF

## 📊 Gestión de Stock

Edita el archivo `stock_productos.csv` para actualizar el inventario:

```csv
producto,categoria,talle,stock
REAL,Palas,Único,5
REMERA DE ALGODON,Indumentaria,M,10
```

La app detecta automáticamente:
- Productos sin stock (deshabilita el botón "Agregar")
- Muestra stock disponible en el selector de talle
- Actualiza el stock en tiempo real al agregar/quitar del carrito

## 🎨 Personalización

### Cambiar tema
Edita `.streamlit/config.toml`:
```toml
[theme]
primaryColor = "#228B22"
backgroundColor = "#0C1218"
```

### Actualizar catálogo
Reemplaza `Catalogo 2025 contrapared.pdf` y la app extraerá automáticamente los nuevos productos.

### Modificar contacto
Los datos de contacto se extraen del PDF. Para cambiarlos, modifica la función `extract_catalog()` en `main.py`.

## 📂 Estructura del Proyecto

```
contraparedpaletas/
├── main.py                          # Aplicación principal
├── requirements.txt                 # Dependencias
├── stock_productos.csv             # Inventario
├── Catalogo 2025 contrapared.pdf   # Catálogo fuente
├── .streamlit/
│   └── config.toml                 # Config de producción
├── pyproject.toml                  # Config del proyecto
└── README.md                       # Este archivo
```

## 🔧 Tecnologías

- **Streamlit** - Framework web
- **PyPDF** - Extracción de texto del PDF
- **PyMuPDF (fitz)** - Extracción de imágenes
- **Python 3.9+** - Lenguaje base

## 📝 Notas de Deploy

- La app carga el PDF y el stock CSV al iniciar
- Las imágenes se cachean automáticamente para mejor performance
- El carrito usa `st.session_state` (se resetea al refrescar)
- Para producción, considera agregar persistencia con base de datos

## 🐛 Troubleshooting

**Error: "File not found"**
- Verifica que `Catalogo 2025 contrapared.pdf` y `stock_productos.csv` estén en la raíz

**El stock no se actualiza**
- El stock se gestiona en memoria. Reinicia la app para recargar desde CSV

**Imágenes no se muestran**
- Verifica que el PDF tenga imágenes embebidas válidas
- Revisa el mapeo en `PRODUCT_IMAGE_MAP` en `main.py`

## 📧 Soporte

- Instagram: [@CONTRAPAREDPALETAS](https://instagram.com/contraparedpaletas)
- Email: contraparedpaletas@gmail.com
- WhatsApp: +54 9 11 2751 6295
