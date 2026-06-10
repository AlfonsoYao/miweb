import markdown
from django.shortcuts import render
from .models import Video

def lista_videos(request):
    # Traemos los videos
    videos = Video.objects.all().select_related('resumen')
    
    for video in videos:
        # Verificamos de forma segura si el video tiene el objeto resumen relacionado
        if hasattr(video, 'resumen') and video.resumen is not None:
            # Convertimos el markdown a HTML
            video.resumen_html = markdown.markdown(video.resumen.resumen)
        else:
            # Si no existe, definimos la variable como None o un texto vacío
            video.resumen_html = None
    
    return render(request, 'lista_videos.html', {'videos': videos})