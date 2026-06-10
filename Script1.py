# =========================
# INICIALIZAR DJANGO
# =========================

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "miweb.settings")  # ← CAMBIAR
django.setup()

# =========================
# IMPORTS
# =========================

from googleapiclient.discovery import build
from datetime import datetime, timezone
from dateutil import parser
import requests

from proyecto.models import Video

# =========================
# CONFIGURACIÓN
# =========================

API_KEY = #api de youtube
CHANNEL_HANDLE = "JoseLuisCavatv"
SERPAPI_KEY = #api de serpapi

# =========================
# YOUTUBE CLIENT
# =========================

def get_youtube_client():
    return build("youtube", "v3", developerKey=API_KEY)

# =========================
# OBTENER CANAL
# =========================

def get_channel_info(youtube, handle):
    request = youtube.channels().list(
        part="id,snippet,contentDetails",
        forHandle=handle
    )

    response = request.execute()

    if not response["items"]:
        raise Exception("No se encontró el canal")

    item = response["items"][0]

    channel_name = item["snippet"]["title"]
    uploads_playlist = item["contentDetails"]["relatedPlaylists"]["uploads"]

    return channel_name, uploads_playlist

# =========================
# OBTENER VIDEOS DESDE FECHA
# =========================

def get_videos_from_playlist(youtube, playlist_id, published_after):
    videos = []
    next_page_token = None

    while True:
        request = youtube.playlistItems().list(
            part="snippet",
            playlistId=playlist_id,
            maxResults=50,
            pageToken=next_page_token
        )

        response = request.execute()

        for item in response["items"]:
            snippet = item["snippet"]
            published_at = parser.isoparse(snippet["publishedAt"])

            if published_at < published_after:
                continue

            video_id = snippet["resourceId"]["videoId"]

            videos.append({
                "video_id": video_id,
                "fecha": published_at.date(),
                "canal": snippet["channelTitle"],
                "titulo": snippet["title"],
                "url": f"https://www.youtube.com/watch?v={video_id}",
            })

        next_page_token = response.get("nextPageToken")

        if not next_page_token:
            break

    return videos

# =========================
# OBTENER TRANSCRIPCIÓN
# =========================

def get_transcription(video_id):

    params = {
        "engine": "youtube_video_transcript",
        "v": video_id,
        "api_key": SERPAPI_KEY,
        "language_code": "es"
    }

    try:
        response = requests.get(
            "https://serpapi.com/search",
            params=params,
            timeout=35
        )

        data = response.json()
        transcript_list = data.get("transcript")

        if transcript_list:
            return " ".join(
                s.get("snippet", "") for s in transcript_list
            ).strip()

    except Exception as e:
        print(f"Error SerpApi ({video_id}): {e}")

    return None

# =========================
# INSERTAR VIDEOS + TRANSCRIPCIÓN
# =========================

def insert_videos(videos):

    print("Registros en BD antes:", Video.objects.count())

    nuevos = 0

    for v in videos:

        transcripcion = get_transcription(v["video_id"])

        obj, creado = Video.objects.get_or_create(
            titulo=v["titulo"],  # campo unique
            defaults={
                "fecha": v["fecha"],
                "canal": v["canal"],
                "url": v["url"],
                "transcripcion": transcripcion
            }
        )

        if creado:
            # --- MODIFICACIÓN AQUÍ ---
            # Extraemos los primeros 20 caracteres si existe la transcripción
            inicio_texto = (transcripcion[:20] + "...") if transcripcion else "Sin transcripción"
            
            print(f"Insertado: {v['titulo']}")
            print(f"Inicio transcripción: {inicio_texto}")
            # -------------------------
            nuevos += 1
        else:
            print("Ya existe:", v["titulo"])

    print("Registros en BD después:", Video.objects.count())

    return nuevos
# =========================
# MAIN
# =========================

def ejecutar_importacion():

    fecha_input = input("Introduce fecha (YYYY-MM-DD): ")

    try:
        published_after = datetime.strptime(
            fecha_input,
            "%Y-%m-%d"
        ).replace(tzinfo=timezone.utc)

    except ValueError:
        print("Formato incorrecto")
        return

    youtube = get_youtube_client()

    print("Resolviendo canal...")
    channel_name, uploads_playlist = get_channel_info(
        youtube,
        CHANNEL_HANDLE
    )

    print(f"Canal encontrado: {channel_name}")

    videos = get_videos_from_playlist(
        youtube,
        uploads_playlist,
        published_after
    )

    print(f"Vídeos encontrados: {len(videos)}")

    nuevos = insert_videos(videos)

    print(f"\nVídeos nuevos insertados: {nuevos}")
    print("Proceso finalizado.")

# =========================
# EJECUCIÓN DIRECTA
# =========================

if __name__ == "__main__":
    ejecutar_importacion()