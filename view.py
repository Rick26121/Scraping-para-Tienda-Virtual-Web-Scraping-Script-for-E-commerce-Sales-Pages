class ScrapingView:
    """Vista para interactuar con el usuario"""
    
    @staticmethod
    def mostrar_bienvenida():
        """Muestra mensaje de bienvenida"""
        print("SCRAPER ELECTRONICA - FILTRADO AVANZADO")
        print("=" * 50)
        print("Filtrado de productos reales")
        print("Excluye: WhatsApp, Facebook, Telegram, etc.")
        print("=" * 50)
    
    @staticmethod
    def solicitar_inicio():
        """Solicita confirmación para iniciar"""
        input("Presiona Enter para iniciar...")
    
    @staticmethod
    def mostrar_error(mensaje):
        """Muestra mensaje de error"""
        print(f"ERROR: {mensaje}")
    
    @staticmethod
    def mostrar_exito(mensaje):
        """Muestra mensaje de éxito"""
        print(f"ÉXITO: {mensaje}")
    
    @staticmethod
    def mostrar_progreso(mensaje):
        """Muestra progreso actual"""
        print(f"➤ {mensaje}")