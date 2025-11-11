import requests

class Producto:
    """Modelo para representar un producto"""
    
    def __init__(self, numero, nombre, precio, caracteristicas, descripcion, disponibilidad, url, categoria):
        self.numero = numero
        self.nombre = nombre
        self.precio = precio
        self.caracteristicas = caracteristicas
        self.descripcion = descripcion
        self.disponibilidad = disponibilidad
        self.url = url
        self.categoria = categoria
    
    def to_dict(self):
        """Convierte el producto a diccionario"""
        return {
            'Número': self.numero,
            'Nombre_Producto': self.nombre,
            'Precio_USD': self.precio,
            'Características': self.caracteristicas,
            'Descripción': self.descripcion,
            'Disponibilidad': self.disponibilidad,
            'URL_Producto': self.url,
            'Categoría': self.categoria
        }

class ScrapingModel:
    """Modelo principal para el scraping"""
    
    def __init__(self):
        self.base_url = "https://electronica.com.ve/"
        self.session = requests.Session()
        self.configurar_session()
        
        # Listas de filtrado
        self.palabras_clave_productos = [
            'monitor', 'led', 'bateria', 'transformador', 'fuente', 'cable', 'adaptador',
            'corneta', 'audio', 'alarma', 'fusible', 'faro', 'barra', 'bluetooth',
            'aspiradora', 'cargador', 'compresor', 'ventilador', 'gps', 'extintor',
            'bombillo', 'lampara', 'luz', 'sensor', 'motor', 'switch'
        ]
        
        self.palabras_excluir = [
            'whatsapp', 'facebook', 'telegram', 'compartir', 'enviar', 'share',
            'iniciar-sesion', 'contacto', 'buscar', 'carrito', 'cuenta', 'wishlist',
            'comparar', 'me-gusta', 'registrarse', 'login', 'logout', 'admin'
        ]
    
    def configurar_session(self):
        """Configura la sesión HTTP"""
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8',
        })