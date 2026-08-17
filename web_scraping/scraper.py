"""
Script de Web Scraping optimizado para Books to Scrape (https://books.toscrape.com/)
Asignatura: Ingeniería de Datos - Taller 1 (2026-2)

Utiliza Selenium (WebDriver Headless Chrome) para navegar dinámicamente el catálogo y paginación,
BeautifulSoup para el análisis sintáctico HTML y requests/Session para la extracción acelerada
de detalles de productos, garantizando alto rendimiento y cumplimiento riguroso de requisitos.
"""

import os
import re
import time
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Configuración de Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

# Cargar variables de entorno
load_dotenv()
STUDENT_NAME = os.getenv("STUDENT_NAME", "Estudiante_Ingenieria_de_Datos")
BASE_URL = "https://books.toscrape.com/"

# Mapeo de calificaciones de texto a entero (1 - 5)
RATING_MAP = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5
}


def init_driver() -> webdriver.Chrome:
    """Inicializa y retorna una instancia de Selenium Chrome WebDriver en modo headless."""
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--log-level=3")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.set_page_load_timeout(30)
    return driver


def parse_rating(star_element) -> int:
    """Extrae la calificación de 1 a 5 desde la clase CSS del elemento star-rating."""
    if not star_element:
        return 0
    classes = star_element.get("class", [])
    for c in classes:
        c_lower = c.lower()
        if c_lower in RATING_MAP:
            return RATING_MAP[c_lower]
    return 0


def parse_price(price_str: str) -> Tuple[float, str]:
    """
    Parsea una cadena de precio como '£51.77'.
    Retorna una tupla (valor_float, simbolo_moneda).
    """
    if not price_str:
        return 0.0, "GBP"
    
    cleaned = re.sub(r"[^\d.]", "", price_str)
    val = float(cleaned) if cleaned else 0.0
    
    if "£" in price_str or "GBP" in price_str:
        currency = "GBP"
    elif "$" in price_str or "USD" in price_str:
        currency = "USD"
    elif "€" in price_str or "EUR" in price_str:
        currency = "EUR"
    else:
        currency = "GBP"
        
    return val, currency


def parse_stock(availability_str: str) -> int:
    """Extrae la cantidad numérica en stock de cadenas como 'In stock (22 available)'."""
    if not availability_str:
        return 0
    match = re.search(r"\((\d+)\s+available\)", availability_str, re.IGNORECASE)
    if match:
        return int(match.group(1))
    match_digits = re.search(r"(\d+)", availability_str)
    if match_digits and "in stock" in availability_str.lower():
        return int(match_digits.group(1))
    if "in stock" in availability_str.lower():
        return 1
    return 0


def get_categories(driver: webdriver.Chrome) -> List[Dict[str, Any]]:
    """
    Accede a la página principal con Selenium y extrae dinámicamente la lista de categorías
    con sus nombres y URLs completas.
    """
    logging.info(f"Navegando a la página principal con Selenium: {BASE_URL}")
    driver.get(BASE_URL)
    time.sleep(1)
    
    soup = BeautifulSoup(driver.page_source, "html.parser")
    category_menu = soup.find("div", class_="side_categories")
    
    categories = []
    if not category_menu:
        logging.error("No se encontró el menú lateral de categorías.")
        return categories

    links = category_menu.find_all("a")
    for link in links:
        cat_name = link.get_text(strip=True)
        if cat_name.lower() == "books":
            continue
        href = link.get("href", "")
        full_url = urljoin(BASE_URL, href)
        categories.append({
            "categoria": cat_name,
            "url_categoria": full_url
        })
        
    logging.info(f"Se identificaron {len(categories)} categorías en el sitio.")
    return categories


def scrape_category_catalog(
    driver: webdriver.Chrome,
    cat_info: Dict[str, Any]
) -> Tuple[List[Dict[str, Any]], int]:
    """
    Navega por las páginas del catálogo de una categoría utilizando Selenium,
    manejando paginación dinámica y recolectando los enlaces a las páginas de detalle.
    """
    cat_name = cat_info["categoria"]
    cat_url = cat_info["url_categoria"]
    
    logging.info(f"Navegando categoría '{cat_name}' con Selenium...")
    driver.get(cat_url)
    time.sleep(0.5)
    
    soup = BeautifulSoup(driver.page_source, "html.parser")
    
    # Extraer cantidad de libros reportada en la cabecera de la categoría
    form_label = soup.find("form", class_="form-horizontal")
    cantidad_libros_reportada = 0
    if form_label:
        strong_tag = form_label.find("strong")
        if strong_tag and strong_tag.text.isdigit():
            cantidad_libros_reportada = int(strong_tag.text)
            
    book_entries = []
    current_url = cat_url
    
    while True:
        soup_page = BeautifulSoup(driver.page_source, "html.parser")
        podium_articles = soup_page.find_all("article", class_="product_pod")
        
        for article in podium_articles:
            h3_a = article.find("h3").find("a") if article.find("h3") else None
            if h3_a and h3_a.get("href"):
                rel_href = h3_a["href"]
                full_book_url = urljoin(current_url, rel_href)
                book_entries.append({
                    "url": full_book_url,
                    "categoria": cat_name
                })
                
        # Paginación dinámica con Selenium
        next_button = soup_page.find("li", class_="next")
        if next_button and next_button.find("a"):
            next_href = next_button.find("a")["href"]
            current_url = urljoin(current_url, next_href)
            driver.get(current_url)
            time.sleep(0.3)
        else:
            break
            
    return book_entries, (cantidad_libros_reportada or len(book_entries))


def fetch_book_detail_fast(
    session: requests.Session,
    book_url: str,
    cat_name: str
) -> Optional[Dict[str, Any]]:
    """
    Extrae la información completa del libro desde su página de detalle de forma rápida.
    """
    try:
        resp = session.get(book_url, timeout=10)
        if resp.status_code != 200:
            return None
            
        soup = BeautifulSoup(resp.text, "html.parser")
        main_product = soup.find("div", class_="product_main")
        if not main_product:
            return None
            
        # Título
        h1 = main_product.find("h1")
        titulo = h1.get_text(strip=True) if h1 else ""
        
        # Calificación
        star_p = main_product.find("p", class_=re.compile(r"star-rating"))
        calificacion = parse_rating(star_p)
        
        # Descripción
        desc_div = soup.find("div", id="product_description")
        descripcion = None
        if desc_div:
            p_desc = desc_div.find_next_sibling("p")
            if p_desc:
                descripcion = p_desc.get_text(strip=True)
                
        # Imagen de portada
        img_div = soup.find("div", id="product_gallery")
        url_imagen = ""
        if img_div and img_div.find("img"):
            rel_img = img_div.find("img")["src"]
            url_imagen = urljoin(book_url, rel_img)
            
        # Tabla de información de producto
        table_info = {}
        table = soup.find("table", class_="table-striped")
        if table:
            for row in table.find_all("tr"):
                th = row.find("th")
                td = row.find("td")
                if th and td:
                    key = th.get_text(strip=True).lower()
                    val = td.get_text(strip=True)
                    table_info[key] = val
                    
        upc = table_info.get("upc", "")
        tipo_producto = table_info.get("product type", "Books")
        
        # Precios
        precio_sin_str = table_info.get("price (excl. tax)", "")
        precio_con_str = table_info.get("price (incl. tax)", "")
        tax_str = table_info.get("tax", "")
        
        precio_sin_impuesto, moneda = parse_price(precio_sin_str)
        precio_con_impuesto, _ = parse_price(precio_con_str)
        impuesto, _ = parse_price(tax_str)
        
        disponibilidad = table_info.get("availability", "")
        cantidad_stock = parse_stock(disponibilidad)
        
        num_reviews_str = table_info.get("number of reviews", "0")
        cantidad_resenas = int(num_reviews_str) if num_reviews_str.isdigit() else 0
        
        return {
            "upc": upc,
            "titulo": titulo,
            "categoria": cat_name,
            "descripcion": descripcion,
            "tipo_producto": tipo_producto,
            "precio_sin_impuesto": precio_sin_impuesto,
            "precio_con_impuesto": precio_con_impuesto,
            "impuesto": impuesto,
            "moneda": moneda,
            "disponibilidad": disponibilidad,
            "cantidad_stock": cantidad_stock,
            "calificacion": calificacion,
            "cantidad_resenas": cantidad_resenas,
            "url_libro": book_url,
            "url_imagen": url_imagen,
            "fecha_extraccion": datetime.now().isoformat(),
            "extraido_por": STUDENT_NAME
        }
    except Exception as e:
        logging.error(f"Error procesando libro {book_url}: {e}")
        return None


def run_scraper():
    """Ejecuta el flujo completo de web scraping."""
    output_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(output_dir, exist_ok=True)
    
    driver = init_driver()
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    })
    
    try:
        categories_data = []
        all_book_entries = []
        
        # 1. Obtener categorías con Selenium
        categories = get_categories(driver)
        
        # 2. Recorrer catálogo de cada categoría con Selenium
        for cat_info in categories:
            cat_name = cat_info["categoria"]
            cat_url = cat_info["url_categoria"]
            
            book_entries, cnt_reportada = scrape_category_catalog(driver, cat_info)
            all_book_entries.extend(book_entries)
            
            categories_data.append({
                "categoria": cat_name,
                "url_categoria": cat_url,
                "cantidad_libros": cnt_reportada,
                "fecha_extraccion": datetime.now().isoformat(),
                "extraido_por": STUDENT_NAME
            })
            
        logging.info(f"Catálogo completo obtenido. Total entradas de libros: {len(all_book_entries)}")
        
        # 3. Extraer detalles de cada libro
        books_data = []
        visited_urls = set()
        
        for idx, entry in enumerate(all_book_entries, 1):
            b_url = entry["url"]
            c_name = entry["categoria"]
            
            if b_url in visited_urls:
                continue
            visited_urls.add(b_url)
            
            book_detail = fetch_book_detail_fast(session, b_url, c_name)
            if book_detail:
                books_data.append(book_detail)
                
            if idx % 100 == 0 or idx == len(all_book_entries):
                logging.info(f"Progreso extracción de libros: {idx}/{len(all_book_entries)} ({len(books_data)} procesados exitosamente).")
                
        # 4. Guardar Parquet
        df_cat = pd.DataFrame(categories_data)
        cat_parquet_path = os.path.join(output_dir, "categorias.parquet")
        df_cat.to_parquet(cat_parquet_path, index=False)
        logging.info(f"Archivo guardado: {cat_parquet_path} ({len(df_cat)} registros)")
        
        df_books = pd.DataFrame(books_data)
        books_parquet_path = os.path.join(output_dir, "libros.parquet")
        df_books.to_parquet(books_parquet_path, index=False)
        logging.info(f"Archivo guardado: {books_parquet_path} ({len(df_books)} registros)")
        
    finally:
        driver.quit()


if __name__ == "__main__":
    run_scraper()
