from controller import ScrapingController
from view import ScrapingView

def main():
    """Función principal"""
    # Inicializar componentes MVC
    vista = ScrapingView()
    controlador = ScrapingController()
    
    # Mostrar interfaz
    vista.mostrar_bienvenida()
    vista.solicitar_inicio()
    
    try:
        # Ejecutar scraping
        productos = controlador.ejecutar_scraping()
        vista.mostrar_exito("SCRAPING COMPLETADO EXITOSAMENTE!")
        vista.mostrar_exito("Revisa el archivo Excel con productos reales")
        
    except Exception as e:
        vista.mostrar_error(f"Error durante el scraping: {e}")

if __name__ == "__main__":
    main()