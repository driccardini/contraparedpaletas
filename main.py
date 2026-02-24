from __future__ import annotations

import base64
import csv
import re
from urllib.parse import quote
from pathlib import Path

import fitz
import streamlit as st
import streamlit.components.v1 as components
from pypdf import PdfReader

PDF_PATH = Path("Catalogo 2025 contrapared.pdf")
STOCK_CSV_PATH = Path("stock_productos.csv")

PRODUCT_IMAGE_MAP: dict[str, tuple[int, int]] = {
    "REAL": (2, 1),
    "REMERA DE ALGODON": (3, 11),
    "REMERA DE JUEGO": (3, 15),
    "BUZO NEGRO": (4, 4),
    "CAMPERA IMPERMEABLE": (4, 12),
    "SHORTS HOMBRE": (4, 6),
    "PANTALON NEGRO HOMBRE": (4, 13),
    "PREMIUM": (5, 5),
    "ESENCIAL": (5, 8),
    "ARGENTINA": (5, 11),
    "TOALLA": (6, 10),
    "RESINA": (6, 7),
    "MEDIAS": (6, 16),
    "MUÑEQUERA": (6, 12),
    "PROTECTOR": (6, 26),
    "GRIP": (6, 27),
}

PRODUCT_PAGE_MAP: dict[str, int] = {
    "REAL": 2,
    "REMERA DE ALGODON": 3,
    "REMERA DE JUEGO": 3,
    "BUZO NEGRO": 4,
    "CAMPERA IMPERMEABLE": 4,
    "SHORTS HOMBRE": 4,
    "PANTALON NEGRO HOMBRE": 4,
    "PREMIUM": 5,
    "ESENCIAL": 5,
    "ARGENTINA": 5,
    "TOALLA": 6,
    "RESINA": 6,
    "MEDIAS": 6,
    "MUÑEQUERA": 6,
    "PROTECTOR": 6,
    "GRIP": 6,
}


def _decode_segment(segment: str) -> str:
    segment = segment.strip()
    if not segment:
        return ""

    tokens = segment.split()
    if not tokens:
        return ""

    single_char_ratio = sum(1 for token in tokens if len(token) == 1) / len(tokens)
    if single_char_ratio > 0.6 or (len(tokens) > 3 and all(len(token) <= 2 for token in tokens)):
        return "".join(tokens)

    return " ".join(tokens)


def _decode_line(line: str) -> str:
    parts = [part for part in re.split(r"\s{2,}", line.strip()) if part.strip()]
    decoded_parts = [_decode_segment(part) for part in parts]
    text = " ".join(part for part in decoded_parts if part)
    text = re.sub(r"\s+([,.:;])", r"\1", text)
    return text.strip()


def extract_lines_by_page(pdf_path: Path) -> list[list[str]]:
    reader = PdfReader(str(pdf_path))
    pages: list[list[str]] = []

    for page in reader.pages:
        raw_lines = (page.extract_text() or "").splitlines()
        clean_lines = [_decode_line(line) for line in raw_lines]
        pages.append([line for line in clean_lines if line])

    return pages


def _first_price(lines: list[str], default: str) -> str:
    for line in lines:
        if re.match(r"^\$\d{1,3}(?:\.\d{3})*$", line):
            return line
    return default


def _price_near(lines: list[str], anchor: str, default: str, window: int = 8) -> str:
    for index, line in enumerate(lines):
        if line == anchor:
            start = max(0, index - window)
            end = min(len(lines), index + window + 1)
            for scan in lines[start:end]:
                if re.match(r"^\$\d{1,3}(?:\.\d{3})*$", scan):
                    return scan
    return default


def extract_catalog(pdf_path: Path) -> dict:
    pages = extract_lines_by_page(pdf_path)

    page2 = pages[1] if len(pages) > 1 else []
    page3 = pages[2] if len(pages) > 2 else []
    page4 = pages[3] if len(pages) > 3 else []
    page6 = pages[5] if len(pages) > 5 else []

    contacto = {
        "instagram": "@CONTRAPAREDPALETAS",
        "email": "CONTRAPAREDPALETAS@GMAIL.COM",
        "telefono": "+54 9 11 2751 6295",
    }
    for line in page6:
        if "@" in line and "GMAIL" not in line:
            contacto["instagram"] = line
        elif "GMAIL" in line:
            contacto["email"] = line
        elif line.startswith("+54"):
            contacto["telefono"] = line

    return {
        "titulo": "CATALOGO DE PRODUCTOS 2025",
        "marca": "CONTRA PARED",
        "categorias": [
            {
                "nombre": "Palas",
                "productos": [
                    {
                        "nombre": "REAL",
                        "precio": _first_price(page2, "$180.000"),
                        "detalles": [
                            "Forma diamante + balance alto: potencia explosiva con buena definición.",
                            "Carbono 12K + núcleo EVA + rugoso 3D para tacto profesional.",
                            "Terminación mate rugosa: mejor agarre en golpes con efecto.",
                            "Ideal para nivel intermedio a avanzado.",
                            "Perfil técnico: firme, potente y con excelente control.",
                        ],
                    }
                ],
            },
            {
                "nombre": "Indumentaria",
                "productos": [
                    {
                        "nombre": "REMERA DE ALGODON",
                        "precio": _price_near(page3, "REMERA DE ALGODON", "$25.000"),
                        "detalles": ["Tipo de tela: set"],
                        "talles": "S, M, L, XL, XXL, XXXL, XXXXL",
                    },
                    {
                        "nombre": "REMERA DE JUEGO",
                        "precio": _price_near(page3, "REMERA DE JUEGO", "$20.000"),
                        "detalles": ["Tipo de tela: set"],
                        "talles": "S, M, L, XL, XXL, XXXL, XXXXL",
                    },
                    {
                        "nombre": "BUZO NEGRO",
                        "precio": _price_near(page4, "BUZO NEGRO", "$28.000"),
                        "detalles": ["Tipo de tela: rústico"],
                        "talles": "S, M, L, XL, XXL, XXXL, XXXXL",
                    },
                    {
                        "nombre": "CAMPERA IMPERMEABLE",
                        "precio": _price_near(page4, "CAMPERA IMPERMEABLE", "$50.000"),
                        "detalles": ["Tipo de tela: impermeable"],
                        "talles": "S, M, L, XL, XXL, XXXL, XXXXL",
                    },
                    {
                        "nombre": "SHORTS HOMBRE",
                        "precio": _price_near(page4, "SHORTS HOMBRE", "$20.000"),
                        "detalles": ["Tipo de tela: set"],
                        "talles": "S, M, L, XL, XXL",
                    },
                    {
                        "nombre": "PANTALON NEGRO HOMBRE",
                        "precio": _price_near(page4, "PANTALON NEGRO HOMBRE", "$25.000"),
                        "detalles": ["Tipo de tela: poliester"],
                        "talles": "S, M, L, XL, XXL",
                    },
                ],
            },
            {
                "nombre": "Bolsos",
                "productos": [
                    {
                        "nombre": "PREMIUM",
                        "precio": "$80.000",
                        "detalles": [
                            "3 espacios de guardado.",
                            "1 bolsillo lateral + 1 zapatero.",
                            "Topes de base.",
                        ],
                    },
                    {
                        "nombre": "ESENCIAL",
                        "precio": "$70.000",
                        "detalles": [
                            "2 espacios de guardado.",
                            "2 bolsillos laterales.",
                            "1 bolsillo interior.",
                        ],
                    },
                    {
                        "nombre": "ARGENTINA",
                        "precio": "$25.000",
                        "detalles": [
                            "3 espacios de guardado.",
                            "1 bolsillo lateral + 1 zapatero.",
                            "Topes de base.",
                        ],
                    },
                ],
            },
            {
                "nombre": "Accesorios",
                "productos": [
                    {"nombre": "TOALLA", "precio": "$5.000"},
                    {"nombre": "RESINA", "precio": "$8.000"},
                    {
                        "nombre": "MEDIAS",
                        "precio": "$6.000",
                        "detalles": ["Algodón con talón y toalla."],
                    },
                    {"nombre": "MUÑEQUERA", "precio": "$5.000"},
                    {
                        "nombre": "PROTECTOR",
                        "precio": "$4.000",
                        "detalles": ["Poliester 3/4."],
                    },
                    {"nombre": "GRIP", "precio": "$3.000"},
                ],
            },
        ],
        "contacto": contacto,
    }


@st.cache_data(show_spinner=False)
def extract_product_images(pdf_path_str: str) -> dict[str, bytes]:
    pdf_path = Path(pdf_path_str)
    image_map: dict[str, bytes] = {}

    try:
        doc = fitz.open(str(pdf_path))
        page_candidates: dict[int, list[dict]] = {}

        for page_number in sorted(set(PRODUCT_PAGE_MAP.values())):
            page = doc[page_number - 1]
            page_area = page.rect.width * page.rect.height
            by_xref: dict[int, dict] = {}

            for image_info in page.get_images(full=True):
                xref = image_info[0]
                rects = page.get_image_rects(xref)
                if not rects:
                    continue
                rect = rects[0]
                area = rect.width * rect.height

                if area < 25_000 or area > (page_area * 0.85):
                    continue

                if xref in by_xref and by_xref[xref]["area"] >= area:
                    continue

                pixmap = fitz.Pixmap(doc, xref)
                if pixmap.alpha or pixmap.n > 4:
                    pixmap = fitz.Pixmap(fitz.csRGB, pixmap)
                image_bytes = pixmap.tobytes("png")

                by_xref[xref] = {
                    "xref": xref,
                    "rect": rect,
                    "area": area,
                    "bytes": image_bytes,
                }

            page_candidates[page_number] = list(by_xref.values())

        used_xref_by_page: dict[int, set[int]] = {page: set() for page in page_candidates}

        for product_name, page_number in PRODUCT_PAGE_MAP.items():
            candidates = page_candidates.get(page_number, [])
            if not candidates:
                continue

            page = doc[page_number - 1]
            matches = page.search_for(product_name)
            text_rect = matches[0] if matches else None

            best_candidate = None
            best_score = float("inf")

            for candidate in candidates:
                if candidate["xref"] in used_xref_by_page.get(page_number, set()):
                    continue

                rect = candidate["rect"]
                cx = (rect.x0 + rect.x1) / 2
                cy = (rect.y0 + rect.y1) / 2

                if text_rect:
                    tx = (text_rect.x0 + text_rect.x1) / 2
                    ty = (text_rect.y0 + text_rect.y1) / 2
                    distance = ((cx - tx) ** 2 + (cy - ty) ** 2) ** 0.5
                    above_penalty = 300 if rect.y1 < text_rect.y0 else 0
                    score = distance + above_penalty
                else:
                    score = -candidate["area"]

                if score < best_score:
                    best_score = score
                    best_candidate = candidate

            if best_candidate:
                image_map[product_name] = best_candidate["bytes"]
                used_xref_by_page[page_number].add(best_candidate["xref"])
    except Exception:
        pass

    if len(image_map) < len(PRODUCT_IMAGE_MAP):
        reader = PdfReader(str(pdf_path))
        for product_name, (page_number, image_index) in PRODUCT_IMAGE_MAP.items():
            if product_name in image_map:
                continue
            try:
                page_images = list(reader.pages[page_number - 1].images)
                if image_index - 1 < len(page_images):
                    image_map[product_name] = page_images[image_index - 1].data
            except Exception:
                continue

    return image_map


@st.cache_data(show_spinner=False)
def extract_page_background_base64(pdf_path_str: str) -> str | None:
    pdf_path = Path(pdf_path_str)

    try:
        reader = PdfReader(str(pdf_path))
        if not reader.pages:
            return None

        page_images = list(reader.pages[0].images)
        if not page_images:
            return None

        largest = max(page_images, key=lambda image_file: len(image_file.data))
        return base64.b64encode(largest.data).decode("utf-8")
    except Exception:
        return None


def render_product_details(producto: dict) -> None:
    st.markdown(f"### {producto['nombre']}")
    st.markdown(f"**Precio:** {producto.get('precio', 'Consultar')} ")

    detalles = producto.get("detalles")
    if detalles:
        st.markdown("**Detalles:**")
        st.markdown("\n".join([f"- {detalle}" for detalle in detalles]))

    if producto.get("talles"):
        st.markdown(f"**Talles:** {producto['talles']}")


def parse_sizes(producto: dict) -> list[str]:
    talles_raw = producto.get("talles", "")
    if not talles_raw:
        return ["Único"]

    sizes = []
    for size in talles_raw.split(","):
        clean_size = size.strip().replace(".", "")
        if clean_size:
            sizes.append(clean_size)

    return sizes or ["Único"]


@st.cache_data(show_spinner=False)
def load_stock_from_csv(csv_path_str: str) -> dict[tuple[str, str], int]:
    csv_path = Path(csv_path_str)
    stock_map: dict[tuple[str, str], int] = {}

    if not csv_path.exists():
        return stock_map

    try:
        with csv_path.open("r", encoding="utf-8", newline="") as stock_file:
            reader = csv.DictReader(stock_file)
            for row in reader:
                product = (row.get("producto") or "").strip()
                size = (row.get("talle") or "").strip()
                stock_raw = (row.get("stock") or "0").strip()
                if not product or not size:
                    continue
                try:
                    stock_value = int(stock_raw)
                except ValueError:
                    stock_value = 0
                stock_map[(product, size)] = max(0, stock_value)
    except Exception:
        return {}

    return stock_map


def parse_price_to_int(price_text: str | None) -> int:
    if not price_text:
        return 0
    digits = re.sub(r"[^0-9]", "", price_text)
    return int(digits) if digits else 0


def format_ars(value: int) -> str:
    return "$" + f"{value:,}".replace(",", ".")


def add_to_cart(producto: dict, selected_size: str, quantity: int, stock_map: dict[tuple[str, str], int]) -> tuple[bool, str]:
    cart: list[dict] = st.session_state.setdefault("cart", [])
    unit_price = parse_price_to_int(producto.get("precio"))
    stock_key = (producto["nombre"], selected_size)
    available_stock = stock_map.get(stock_key, 0)

    if available_stock <= 0:
        return False, "Sin stock para ese talle"
    if quantity > available_stock:
        return False, f"Solo hay {available_stock} unidad(es) disponibles"

    stock_map[stock_key] = available_stock - quantity

    for item in cart:
        if item["nombre"] == producto["nombre"] and item["talle"] == selected_size:
            item["cantidad"] += quantity
            return True, "Producto agregado al carrito"

    cart.append(
        {
            "nombre": producto["nombre"],
            "talle": selected_size,
            "cantidad": quantity,
            "precio_unitario": unit_price,
            "precio_unitario_texto": producto.get("precio", "Consultar"),
        }
    )
    return True, "Producto agregado al carrito"


def normalize_whatsapp_number(phone: str) -> str:
    return re.sub(r"[^0-9]", "", phone)


def build_checkout_message(cart: list[dict], customer_info: dict[str, str] | None = None) -> str:
    lines = ["Hola! Quiero realizar este pedido:", ""]

    if customer_info:
        nombre = customer_info.get("nombre", "").strip()
        telefono = customer_info.get("telefono", "").strip()
        entrega = customer_info.get("entrega", "").strip()
        nota = customer_info.get("nota", "").strip()

        if nombre:
            lines.append(f"Cliente: {nombre}")
        if telefono:
            lines.append(f"Teléfono de contacto: {telefono}")
        if entrega:
            lines.append(f"Modalidad: {entrega}")
        if nota:
            lines.append(f"Nota: {nota}")
        if nombre or telefono or entrega or nota:
            lines.append("")
    total = 0

    for item in cart:
        subtotal = item["precio_unitario"] * item["cantidad"]
        total += subtotal
        unit_label = item["precio_unitario_texto"] if item["precio_unitario"] == 0 else format_ars(item["precio_unitario"])
        subtotal_label = "Consultar" if item["precio_unitario"] == 0 else format_ars(subtotal)
        lines.append(
            f"- {item['nombre']} | Talle: {item['talle']} | Cant: {item['cantidad']} | Unit: {unit_label} | Subtotal: {subtotal_label}"
        )

    lines.extend(["", f"Total: {format_ars(total)}", "", "Gracias!"])
    return "\n".join(lines)


def render_product_card(
    producto: dict,
    image_bytes: bytes | None = None,
    image_on_right: bool = True,
    key_prefix: str = "",
    stock_map: dict[tuple[str, str], int] | None = None,
) -> None:
    with st.container(border=True):
        if image_bytes:
            if image_on_right:
                text_col, image_col = st.columns([0.95, 1.65], gap="large")
            else:
                image_col, text_col = st.columns([1.65, 0.95], gap="large")

            with image_col:
                st.image(image_bytes, use_container_width=True)
            with text_col:
                render_product_details(producto)
        else:
            render_product_details(producto)

        st.divider()
        stock_map = stock_map or {}
        size_options = parse_sizes(producto)
        option_labels = {}
        for size in size_options:
            available = stock_map.get((producto["nombre"], size), 0)
            label = f"{size} ({available})" if available > 0 else f"{size} (Sin stock)"
            option_labels[size] = label

        add_col_1, add_col_2, add_col_3 = st.columns([1.4, 1, 1])
        with add_col_1:
            selected_size = st.selectbox(
                "Talle",
                size_options,
                key=f"size_{key_prefix}",
                format_func=lambda size: option_labels.get(size, size),
            )

        available_for_selected = stock_map.get((producto["nombre"], selected_size), 0)
        qty_disabled = available_for_selected <= 0
        qty_max = max(1, available_for_selected)

        with add_col_2:
            quantity = st.number_input(
                "Cantidad",
                min_value=1,
                max_value=qty_max,
                value=1,
                step=1,
                key=f"qty_{key_prefix}",
                disabled=qty_disabled,
            )
        with add_col_3:
            st.write("")
            add_disabled = available_for_selected <= 0
            if st.button("Agregar", key=f"add_{key_prefix}", use_container_width=True, disabled=add_disabled):
                ok, msg = add_to_cart(producto, selected_size, int(quantity), stock_map)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.warning(msg)


def main() -> None:
    st.set_page_config(page_title="Catálogo 2025 | Contra Pared", page_icon="🏓", layout="wide")

    st.title("Catálogo 2025 - Contra Pared")
    st.caption("Productos extraídos del PDF del catálogo.")

    if "cart" not in st.session_state:
        st.session_state["cart"] = []
    if "stock_map" not in st.session_state:
        st.session_state["stock_map"] = load_stock_from_csv(str(STOCK_CSV_PATH))

    cart_count = len(st.session_state.get("cart", []))
    st.markdown(
        f"""
        <style>
            .floating-top-btn {{
                position: fixed;
                top: 0.95rem;
                z-index: 9999;
                background: rgba(18, 26, 34, 0.92);
                color: white !important;
                padding: 0.55rem 0.85rem;
                border-radius: 999px;
                text-decoration: none !important;
                font-weight: 600;
                border: 1px solid rgba(255, 255, 255, 0.22);
                box-shadow: 0 3px 14px rgba(0, 0, 0, 0.25);
                opacity: 0;
                pointer-events: none;
                transform: translateY(-8px);
                transition: opacity 0.2s ease, transform 0.2s ease;
            }}
            .floating-top-btn.cart-btn {{
                right: 1.25rem;
            }}
            .floating-top-btn.checkout-btn {{
                right: 12.5rem;
                background: rgba(34, 139, 34, 0.92);
            }}
            .floating-top-btn.checkout-btn:hover {{
                background: rgba(50, 160, 50, 0.95);
            }}
            .floating-top-btn.show {{
                opacity: 1;
                pointer-events: auto;
                transform: translateY(0);
            }}
            .floating-top-btn:hover {{
                background: rgba(34, 44, 55, 0.95);
            }}
            
            .floating-cart-btn {{
                position: fixed;
                bottom: 2rem;
                right: 2rem;
                z-index: 10000;
                width: 65px;
                height: 65px;
                background: linear-gradient(135deg, #228B22, #32CD32);
                color: white !important;
                border-radius: 50%;
                text-decoration: none !important;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                box-shadow: 0 4px 20px rgba(34, 139, 34, 0.5);
                transition: all 0.3s ease;
                border: 3px solid rgba(255, 255, 255, 0.3);
            }}
            .floating-cart-btn:hover {{
                transform: scale(1.1);
                box-shadow: 0 6px 30px rgba(34, 139, 34, 0.7);
            }}
            .floating-cart-btn .cart-icon {{
                font-size: 24px;
                margin-bottom: -2px;
            }}
            .floating-cart-btn .cart-count {{
                position: absolute;
                top: 4px;
                right: 4px;
                background: #FF4444;
                color: white;
                border-radius: 50%;
                width: 22px;
                height: 22px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 11px;
                font-weight: bold;
                border: 2px solid white;
            }}
        </style>
        <a class="floating-top-btn checkout-btn" href="#contacto-section">✅ Checkout</a>
        <a class="floating-top-btn cart-btn" href="#carrito-section">🛒 Carrito ({cart_count})</a>
        <a class="floating-cart-btn" href="#carrito-section">
            <span class="cart-icon">🛒</span>
            <span class="cart-count">{cart_count if cart_count > 0 else 0}</span>
        </a>
        <script>
            (function () {{
                const computeThreshold = () => {{
                    const firstCard = window.parent.document.querySelector('div[data-testid="stVerticalBlockBorderWrapper"]');
                    if (firstCard) {{
                        const rect = firstCard.getBoundingClientRect();
                        return Math.max(120, rect.top + window.parent.scrollY - 140);
                    }}
                    return 220;
                }};

                let threshold = computeThreshold();
                const toggleCartBtn = () => {{
                    const buttons = window.parent.document.querySelectorAll('.floating-top-btn');
                    if (!buttons.length) return;
                    buttons.forEach((btn) => {{
                        if (window.parent.scrollY > threshold) btn.classList.add('show');
                        else btn.classList.remove('show');
                    }});
                }};

                toggleCartBtn();
                window.parent.addEventListener('scroll', toggleCartBtn, {{ passive: true }});
                window.parent.addEventListener('resize', () => {{
                    threshold = computeThreshold();
                    toggleCartBtn();
                }}, {{ passive: true }});
            }})();
        </script>
        """,
        unsafe_allow_html=True,
    )

    background_base64 = extract_page_background_base64(str(PDF_PATH)) if PDF_PATH.exists() else None
    if background_base64:
        st.markdown(
            f"""
            <style>
                .stApp {{
                    background-image:
                        linear-gradient(rgba(12, 18, 24, 0.78), rgba(12, 18, 24, 0.72)),
                        url("data:image/png;base64,{background_base64}");
                    background-size: cover;
                    background-position: center;
                    background-attachment: fixed;
                }}
                section[data-testid="stSidebar"] {{
                    background-color: rgba(15, 22, 30, 0.85);
                }}
                div[data-testid="stVerticalBlockBorderWrapper"] {{
                    background: rgba(255, 255, 255, 0.88);
                    border-radius: 0.75rem;
                }}
            </style>
            """,
            unsafe_allow_html=True,
        )
    st.markdown(
        """
        <style>
            h3 {
                margin-top: 0.2rem !important;
                margin-bottom: 0.35rem !important;
            }
            p, li {
                margin-bottom: 0.2rem !important;
                line-height: 1.25 !important;
            }
            div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stHorizontalBlock"]) {
                padding-top: 0.1rem;
                padding-bottom: 0.1rem;
            }
            div[data-testid="stImage"] img {
                max-height: 520px;
                object-fit: contain;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if not PDF_PATH.exists():
        st.error(f"No se encontró el archivo: {PDF_PATH}")
        st.stop()

    pdf_bytes = PDF_PATH.read_bytes()
    catalogo = extract_catalog(PDF_PATH)
    contacto = catalogo["contacto"]
    product_images = extract_product_images(str(PDF_PATH))
    stock_map: dict[tuple[str, str], int] = st.session_state.get("stock_map", {})
    product_row_index = 0

    for categoria in catalogo["categorias"]:
        st.subheader(categoria["nombre"])
        productos = categoria["productos"]
        for index, producto in enumerate(productos):
            image_on_right = product_row_index % 2 == 0
            render_product_card(
                producto,
                product_images.get(producto["nombre"]),
                image_on_right=image_on_right,
                key_prefix=f"{categoria['nombre']}_{index}_{product_row_index}",
                stock_map=stock_map,
            )
            product_row_index += 1

    st.markdown('<div id="carrito-section"></div>', unsafe_allow_html=True)
    
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, rgba(34, 139, 34, 0.15), rgba(50, 160, 50, 0.08)); 
                    padding: 1.5rem; border-radius: 1rem; border: 2px solid rgba(34, 139, 34, 0.3);
                    margin: 2rem 0;">
            <h2 style="margin: 0; color: #228B22;">🛒 Tu Carrito de Compras</h2>
            <p style="margin: 0.5rem 0 0 0; opacity: 0.85;">Revisa tus productos y completa los datos para finalizar tu pedido</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    cart: list[dict] = st.session_state.get("cart", [])
    if not cart:
        st.info("🛍️ Tu carrito está vacío. Agrega productos desde el catálogo.")
    else:
        with st.container(border=True):
            st.markdown("### 📦 Productos en tu carrito")
            total_amount = 0
            for item_index, item in enumerate(cart):
                subtotal = item["precio_unitario"] * item["cantidad"]
                total_amount += subtotal

                item_cols = st.columns([2.2, 1, 1, 1.2, 0.8])
                with item_cols[0]:
                    st.markdown(f"**{item['nombre']}**")
                    st.caption(f"Talle: {item['talle']}")
                with item_cols[1]:
                    st.write(f"Cant: {item['cantidad']}")
                with item_cols[2]:
                    unit_display = item["precio_unitario_texto"] if item["precio_unitario"] == 0 else format_ars(item["precio_unitario"])
                    st.write(f"Unit: {unit_display}")
                with item_cols[3]:
                    subtotal_display = "Consultar" if item["precio_unitario"] == 0 else format_ars(subtotal)
                    st.write(f"Subtotal: {subtotal_display}")
                with item_cols[4]:
                    if st.button("Quitar", key=f"remove_cart_{item_index}"):
                        stock_key = (item["nombre"], item["talle"])
                        stock_map[stock_key] = stock_map.get(stock_key, 0) + int(item["cantidad"])
                        st.session_state["cart"].pop(item_index)
                        st.rerun()
                
                if item_index < len(cart) - 1:
                    st.divider()

            st.markdown("---")
            st.markdown(f"### 💰 Total: {format_ars(total_amount)}")

        st.markdown("<br>", unsafe_allow_html=True)
        
        with st.container(border=True):
            st.markdown("### ✏️ Completa tus datos para finalizar")
            st.caption("Necesitamos esta información para procesar tu pedido por WhatsApp")
            
            info_col_1, info_col_2 = st.columns(2)
            with info_col_1:
                customer_name = st.text_input("Nombre y apellido *", placeholder="Ej: Juan Pérez")
                customer_phone = st.text_input("Tu teléfono *", placeholder="Ej: +54 9 11 1234 5678")
            with info_col_2:
                delivery_mode = st.selectbox("Entrega *", ["Retiro", "Envío", "A coordinar"], index=0)
                order_note = st.text_input("Nota (opcional)", placeholder="Color, horario, dirección, etc.")

            st.markdown("<br>", unsafe_allow_html=True)
            checkout_cols = st.columns([1.2, 1])
            with checkout_cols[0]:
                whatsapp_number = normalize_whatsapp_number(contacto["telefono"])
                checkout_message = build_checkout_message(
                    cart,
                    {
                        "nombre": customer_name,
                        "telefono": customer_phone,
                        "entrega": delivery_mode,
                        "nota": order_note,
                    },
                )
                whatsapp_url = f"https://wa.me/{whatsapp_number}?text={quote(checkout_message)}"
                st.link_button("✅ Procesar checkout por WhatsApp", whatsapp_url, use_container_width=True, type="primary")
            with checkout_cols[1]:
                if st.button("🗑️ Vaciar carrito", use_container_width=True):
                    for item in st.session_state["cart"]:
                        stock_key = (item["nombre"], item["talle"])
                        stock_map[stock_key] = stock_map.get(stock_key, 0) + int(item["cantidad"])
                    st.session_state["cart"] = []
                    st.rerun()

    st.markdown('<div id="contacto-section"></div>', unsafe_allow_html=True)
    st.subheader("Contacto")
    st.write(f"Instagram: {contacto['instagram']}")
    st.write(f"Email: {contacto['email']}")
    st.write(f"Teléfono: {contacto['telefono']}")

    st.divider()
    st.subheader("Catálogo PDF")
    st.download_button(
        label="Descargar catálogo PDF",
        data=pdf_bytes,
        file_name=PDF_PATH.name,
        mime="application/pdf",
    )

    with st.expander("Vista previa del PDF"):
        pdf_base64 = base64.b64encode(pdf_bytes).decode("utf-8")
        components.html(
            f'<iframe src="data:application/pdf;base64,{pdf_base64}" width="100%" height="900" type="application/pdf"></iframe>',
            height=920,
        )

    if st.button("⬆️ Volver arriba"):
        st.rerun()


if __name__ == "__main__":
    main()
