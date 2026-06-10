# =========================
# INICIALIZAR DJANGO
# =========================
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "miweb.settings")
django.setup()

# =========================
# IMPORTS
# =========================
from google import genai
from proyecto.models import Video, Resumen

# =========================
# CONFIGURACIÓN
# =========================
GEMINI_API_KEY = #api de gemini

# Inicializar el cliente
client = genai.Client(api_key=GEMINI_API_KEY)

# MODEL_ID = "models/gemini-2.5-flash"  
MODEL_ID = "gemini-2.5-flash-lite" 

# =========================
# FUNCIÓN AUXILIAR: VER MODELOS
# =========================
# def listar_modelos_disponibles():
#     print("--- Modelos disponibles para tu API Key ---")
#     try:
#         for m in client.models.list():
#             if "generateContent" in m.supported_actions:
#                 print(f"ID: {m.name}")
#     except Exception as e:
#         print(f"No se pudo listar: {e}")
#     print("-------------------------------------------\n")

# =========================
# RESUMEN CON GEMINI
# =========================

def generar_resumen_ia(titulo, transcripcion):
    if not transcripcion or len(transcripcion) < 100:
        return None

    prompt = f"""
    Eres un analista financiero experto. 
    Resume el siguiente video de José Luis Cava titulado: "{titulo}".
    Haz un resumen ejecutivo en español, con puntos clave y niveles técnicos.
    
    Transcripción:
    {transcripcion}
    """

    try:
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt
        )
        print(f"   [Tokens: {response.usage_metadata.total_token_count}]")
        return response.text
    except Exception as e:
        print(f"Error en {MODEL_ID}: {e}")
        return None

# =========================
# PROCESAMIENTO
# =========================

def procesar_resumenes():
    videos_sin_resumen = Video.objects.exclude(resumen__isnull=False)
    total = videos_sin_resumen.count()
    print(f"Videos pendientes: {total}")

    exitos = 0
    for video in videos_sin_resumen:
        print(f"\n--- Procesando: {video.titulo} ---")
        texto_resumen = generar_resumen_ia(video.titulo, video.transcripcion)

        if texto_resumen:
            Resumen.objects.create(video=video, resumen=texto_resumen)
            
            # --- MODIFICACIÓN AQUÍ ---
            # Extraemos los primeros 20 caracteres del resumen generado
            inicio_resumen = (texto_resumen[:20] + "...") if texto_resumen else "Resumen vacío"
            
            print("Guardado.")
            print(f"Inicio del resumen: {inicio_resumen}")
            # -------------------------
            
            exitos += 1
    return exitos

if __name__ == "__main__":
    # listar_modelos_disponibles() # Esto te dirá qué nombres usar si falla
    procesar_resumenes()