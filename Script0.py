# =========================
# INICIALIZAR DJANGO
# =========================
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "miweb.settings")
django.setup()

# =========================
# MANEJO DE LOS SCRIPTS
# =========================

from Script1 import ejecutar_importacion
from Script2 import procesar_resumenes

def ejecutar_flujo_completo():
    print("=== INICIANDO FASE 1: IMPORTACIÓN DE VIDEOS ===")
    try:
        #Script 1
        ejecutar_importacion()
        print("\n Fase 1 finalizada con éxito.")
    except Exception as e:
        print(f"\n Error en la Fase 1: {e}")
        return

    print("\n" + "="*50)
    print("=== INICIANDO FASE 2: GENERACIÓN DE RESÚMENES CON IA ===")
    
    try:
        #Script 2
        total_resumidos = procesar_resumenes()
        print(f"\n Fase 2 finalizada. Se generaron {total_resumidos} resúmenes nuevos.")
    except Exception as e:
        print(f"\n Error en la Fase 2: {e}")

if __name__ == "__main__":
    ejecutar_flujo_completo()