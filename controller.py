from bs4 import BeautifulSoup
import requests
import pandas as pd
import time
import random
import re
from urllib.parse import urljoin
from datetime import datetime
from models import ScrapingModel, Producto

class ScrapingController:
    """Controlador principal que coordina el scraping"""
    
    def __init__(self):
        self.model = ScrapingModel()
        self.productos = []
    
    def es_url_producto_valida(self, url, titulo):
        """Determina si una URL corresponde a un producto real"""
        url_lower = url.lower()
        titulo_lower = titulo.lower()
        
        # Excluir URLs no deseadas
        for excluir in self.model.palabras_excluir:
            if excluir in url_lower or excluir in titulo_lower:
                return False
        
        # Patrones de productos
        patrones_producto = [
            r'/\d+-', r'\.html$', r'/product/', r'-[\w-]+\.html$'
        ]
        
        for patron in patrones_producto:
            if re.search(patron, url_lower):
                return True
        
        # Verificar palabras clave
        for keyword in self.model.palabras_clave_productos:
            if keyword in titulo_lower:
                return True
        
        return False
    
    def obtener_categorias(self):
        """Obtiene categorías principales"""
        print("Extrayendo categorías principales...")
        try:
            response = self.model.session.get(self.model.base_url)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            
            categorias_validas = []
            
            # Buscar en diferentes selectores posibles
            selectores_menu = [
                '.mo_ma_level_0', 
                '.mo_ma_level_1',
                'nav a',
                '.menu a',
                '.navigation a'
            ]
            
            for selector in selectores_menu:
                menu_items = soup.select(selector)
                for item in menu_items:
                    href = item.get('href', '')
                    texto = item.get_text(strip=True)
                    
                    if (href and 
                        href.startswith('https://electronica.com.ve/') and
                        not any(excluir in href.lower() for excluir in self.model.palabras_excluir) and
                        len(texto) > 2 and
                        not texto.isdigit()):
                        
                        categorias_validas.append(href)
            
            # Si no encontramos categorías, usar algunas por defecto
            if not categorias_validas:
                print("No se encontraron categorías, usando categorías por defecto...")
                categorias_validas = [
                    "https://electronica.com.ve/8-automotriz",
                    "https://electronica.com.ve/33-audio",
                    "https://electronica.com.ve/2200-fuente-centralizada",
                    "https://electronica.com.ve/642-bombillos",
                    "https://electronica.com.ve/650-accesorios",
                    "https://electronica.com.ve/9-led",
                    "https://electronica.com.ve/10-monitores",
                    "https://electronica.com.ve/11-baterias",
                    "https://electronica.com.ve/12-transformadores",
                    "https://electronica.com.ve/13-cables"
                ]
            
            categorias_unicas = list(set(categorias_validas))[:15]
            print(f"Encontradas {len(categorias_unicas)} categorías válidas")
            
            return categorias_unicas
            
        except Exception as e:
            print(f"Error extrayendo categorías: {e}")
            # Retornar categorías por defecto en caso de error
            return [
                "https://electronica.com.ve/8-automotriz",
                "https://electronica.com.ve/33-audio", 
                "https://electronica.com.ve/642-bombillos",
                "https://electronica.com.ve/650-accesorios",
                "https://electronica.com.ve/9-led",
                "https://electronica.com.ve/10-monitores",
                "https://electronica.com.ve/11-baterias",
                "https://electronica.com.ve/12-transformadores"
            ]
    
    def extraer_productos_pagina(self, url_pagina):
        """Extrae productos válidos de una página"""
        try:
            print(f"Analizando: {url_pagina}")
            response = self.model.session.get(url_pagina, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            
            productos_encontrados = []
            
            # Estrategia 1: Buscar todos los enlaces y filtrar
            todos_enlaces = soup.find_all('a', href=True)
            
            for enlace in todos_enlaces:
                href = enlace.get('href', '')
                titulo = enlace.get('title', '') or enlace.get_text(strip=True)
                
                # Si es URL relativa, convertir a absoluta
                if href.startswith('/'):
                    href = urljoin(self.model.base_url, href)
                
                # Filtrar solo URLs del mismo dominio
                if 'electronica.com.ve' not in href:
                    continue
                
                # Validar si es producto
                if (href and titulo and 
                    self.es_url_producto_valida(href, titulo) and
                    len(titulo) > 5 and
                    not any(excluir in titulo.lower() for excluir in ['compartir', 'enviar', 'whatsapp'])):
                    
                    productos_encontrados.append({
                        'url': href,
                        'titulo_completo': titulo,
                        'fuente': 'enlace_general'
                    })
            
            # Eliminar duplicados por URL
            productos_unicos = {}
            for producto in productos_encontrados:
                url = producto['url']
                if url not in productos_unicos:
                    productos_unicos[url] = producto
                else:
                    # Mantener el que tenga título más largo (más descriptivo)
                    if len(producto['titulo_completo']) > len(productos_unicos[url]['titulo_completo']):
                        productos_unicos[url] = producto
            
            productos_filtrados = list(productos_unicos.values())
            print(f"Encontrados {len(productos_filtrados)} productos válidos en {url_pagina}")
            
            return productos_filtrados
            
        except requests.RequestException as e:
            print(f"Error de conexión en {url_pagina}: {e}")
            return []
        except Exception as e:
            print(f"Error procesando {url_pagina}: {e}")
            return []
    
    def extraer_detalles_producto(self, producto_info, numero):
        """Extrae información detallada de un producto"""
        try:
            url = producto_info['url']
            titulo_original = producto_info['titulo_completo']
            
            print(f"Extrayendo producto {numero}: {titulo_original[:60]}...")
            
            response = self.model.session.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Extraer nombre
            nombre_completo = titulo_original
            selectores_nombre = [
                'h1[itemprop="name"]', 
                '.product-name', 
                '.page-header h1', 
                'h1.h1',
                'h1',
                '.product_title',
                'title'
            ]
            
            for selector in selectores_nombre:
                elemento = soup.select_one(selector)
                if elemento:
                    nombre_actualizado = elemento.get_text(strip=True)
                    if (nombre_actualizado and 
                        len(nombre_actualizado) > len(nombre_completo) and
                        not any(excluir in nombre_actualizado.lower() for excluir in self.model.palabras_excluir)):
                        nombre_completo = nombre_actualizado
                        break

            # Extraer precio
            precio = "Consultar"
            selectores_precio = [
                '.current-price .price', 
                '.product-price .price', 
                '.price',
                '[itemprop="price"]', 
                '.current-price',
                '.price-product',
                '.our_price_display'
            ]
            
            for selector in selectores_precio:
                elemento = soup.select_one(selector)
                if elemento:
                    texto_precio = elemento.get_text(strip=True)
                    if texto_precio and any(c in texto_precio for c in ['$', '€', 'USD', 'Bs']):
                        precio = texto_precio.replace('\n', ' ').replace('  ', ' ').strip()
                        break

            # Extraer disponibilidad
            disponibilidad = "Disponible"
            selectores_stock = ['.product-availability', '.stock', '#product-availability', '.availability']
            for selector in selectores_stock:
                elemento = soup.select_one(selector)
                if elemento:
                    texto_stock = elemento.get_text(strip=True)
                    if texto_stock:
                        disponibilidad = texto_stock
                        break

            # Crear objeto Producto
            producto = Producto(
                numero=numero,
                nombre=nombre_completo,
                precio=precio,
                caracteristicas=self.extraer_caracteristicas(soup),
                descripcion=self.extraer_descripcion(soup),
                disponibilidad=disponibilidad,
                url=url,
                categoria=self.extraer_categoria(soup, url)
            )
            
            print(f"Producto {numero} extraído: {nombre_completo[:50]}... - {precio}")
            return producto

        except Exception as e:
            print(f"ERROR en producto {numero}: {e}")
            return Producto(
                numero=numero,
                nombre=producto_info['titulo_completo'],
                precio="Error",
                caracteristicas="Error en extracción",
                descripcion="Error en extracción",
                disponibilidad="Error",
                url=producto_info['url'],
                categoria="Error"
            )
    
    def extraer_caracteristicas(self, soup):
        """Extrae características técnicas"""
        try:
            caracteristicas = []
            
            # Buscar en diferentes secciones
            secciones = [
                '.product-features',
                '.product-specifications', 
                '.product-attributes',
                '.product-details',
                '[data-sheet="true"]',
                '.feature-list',
                '.attributes'
            ]
            
            for seccion in secciones:
                elementos = soup.select(seccion)
                for elemento in elementos:
                    # Buscar items en listas, tablas, etc.
                    items = elemento.find_all(['li', 'tr', 'p', 'div', 'span'])
                    for item in items:
                        texto = item.get_text(strip=True)
                        if (texto and len(texto) > 10 and 
                            not any(excluir in texto.lower() for excluir in self.model.palabras_excluir) and
                            any(keyword in texto.lower() for keyword in ['volt', 'amp', 'watt', 'color', 'tamaño', 'modelo'])):
                            caracteristicas.append(texto)
            
            return " | ".join(caracteristicas[:8]) if caracteristicas else "Características no especificadas"
        
        except Exception as e:
            print(f"Error extrayendo características: {e}")
            return "Error al extraer características"
    
    def extraer_descripcion(self, soup):
        """Extrae descripción del producto"""
        try:
            selectores = [
                '.product-description',
                '[itemprop="description"]', 
                '.product-description-short',
                '.description',
                '.product-desc'
            ]
            
            for selector in selectores:
                elemento = soup.select_one(selector)
                if elemento:
                    texto = elemento.get_text(strip=True)
                    if texto and len(texto) > 20:
                        # Limpiar texto y limitar longitud
                        texto_limpio = ' '.join(texto.split())
                        return texto_limpio[:300] + "..." if len(texto_limpio) > 300 else texto_limpio
            
            return "Descripción no disponible"
        
        except Exception as e:
            print(f"Error extrayendo descripción: {e}")
            return "Error al extraer descripción"
    
    def extraer_categoria(self, soup, url):
        """Extrae o infiere la categoría"""
        try:
            # Intentar desde breadcrumb
            breadcrumb = soup.select('.breadcrumb a, .breadcrumbs a, .navigation-path a')
            if breadcrumb and len(breadcrumb) > 1:
                categorias = [item.get_text(strip=True) for item in breadcrumb[1:-1]]
                if categorias:
                    return " > ".join(categorias)
            
            # Inferir desde URL
            if '/monitor' in url: return "Monitores"
            elif '/bateria' in url: return "Baterías"
            elif '/led' in url: return "LED"
            elif '/audio' in url: return "Audio"
            elif '/bombillo' in url: return "Bombillos"
            elif '/cable' in url: return "Cables"
            elif '/adaptador' in url: return "Adaptadores"
            elif '/automotriz' in url: return "Automotriz"
            elif '/fuente' in url: return "Fuentes"
            
            return "Electrónica General"
        
        except Exception as e:
            print(f"Error extrayendo categoría: {e}")
            return "Categoría no especificada"
    
    def guardar_resultados(self, productos):
        """Guarda los resultados en Excel"""
        if not productos:
            print("No se encontraron productos válidos para guardar")
            return False
        
        try:
            # Convertir a DataFrame
            datos = [producto.to_dict() for producto in productos if producto]
            df = pd.DataFrame(datos)
            
            # Ordenar columnas
            columnas = ['Número', 'Nombre_Producto', 'Precio_USD', 'Características', 
                       'Descripción', 'Disponibilidad', 'Categoría', 'URL_Producto']
            df = df[columnas]
            
            # Crear archivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"Productos_Electronica_{timestamp}.xlsx"
            
            with pd.ExcelWriter(nombre_archivo, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Productos', index=False)
                
                # Ajustar columnas
                worksheet = writer.sheets['Productos']
                worksheet.column_dimensions['A'].width = 8
                worksheet.column_dimensions['B'].width = 50
                worksheet.column_dimensions['C'].width = 15
                worksheet.column_dimensions['D'].width = 35
                worksheet.column_dimensions['E'].width = 40
                worksheet.column_dimensions['F'].width = 20
                worksheet.column_dimensions['G'].width = 25
                worksheet.column_dimensions['H'].width = 30
            
            print(f"ARCHIVO GUARDADO: {nombre_archivo}")
            print(f"TOTAL PRODUCTOS: {len(productos)}")
            return True
            
        except Exception as e:
            print(f"ERROR guardando archivo: {e}")
            return False
    
    def ejecutar_scraping(self):
        """Ejecuta el proceso completo de scraping"""
        print("INICIANDO SCRAPING FILTRADO")
        print("=" * 60)
        
        # Obtener categorías
        categorias = self.obtener_categorias()
        
        if not categorias:
            print("No se pudieron obtener categorías")
            return []
        
        print(f"Categorías a analizar: {len(categorias)}")
        
        # Extraer productos de cada categoría
        todos_productos = []
        
        for i, categoria in enumerate(categorias, 1):
            print(f"Categoría {i}/{len(categorias)}: {categoria}")
            productos = self.extraer_productos_pagina(categoria)
            todos_productos.extend(productos)
            
            # Pausa entre categorías
            time.sleep(random.uniform(1, 2))
            print(f"Acumulados: {len(todos_productos)} productos")
            
            # Límite de 100 productos
            if len(todos_productos) >= 100:
                print("Límite de 100 productos alcanzado")
                break
        
        # Eliminar duplicados finales
        productos_unicos = {}
        for producto in todos_productos:
            url = producto['url']
            if url not in productos_unicos:
                productos_unicos[url] = producto
        
        productos_finales = list(productos_unicos.values())[:100]
        
        if not productos_finales:
            print("No se encontraron productos válidos")
            return []
        
        print(f"EXTRAYENDO DETALLES DE {len(productos_finales)} PRODUCTOS...")
        
        # Extraer detalles completos
        productos_completos = []
        
        for i, producto in enumerate(productos_finales, 1):
            detalle = self.extraer_detalles_producto(producto, i)
            if detalle:
                productos_completos.append(detalle)
            
            # Pausa más larga entre productos
            time.sleep(random.uniform(2, 3))
            
            if i % 10 == 0:
                print(f"Progreso: {i}/{len(productos_finales)}")
        
        # Guardar resultados
        if productos_completos:
            self.guardar_resultados(productos_completos)
        
        return productos_completos