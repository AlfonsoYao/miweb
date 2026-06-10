Ejecutar el script 1: 
- Abrir terminal
- cd C:\Users\Usuario\Desktop\Datos\proyecto\miweb
- python manage.py shell
- from proyecto.services.youtube_import import ejecutar_importacion
- ejecutar_importacion()



Borrar video
- cd C:\Users\Usuario\Desktop\Datos\proyecto\miweb
- python manage.py Shell
- from proyecto.models import Video
- Video.objects.filter(id=x).delete()