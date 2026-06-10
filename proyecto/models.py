from django.db import models

class Video(models.Model):
    fecha = models.DateField()
    canal = models.CharField(max_length=255)
    titulo = models.CharField(max_length=500, unique=True)
    url = models.CharField(max_length=1000)
    transcripcion = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.titulo
    
class Resumen(models.Model):
    video = models.OneToOneField(
        Video,
        on_delete=models.CASCADE,
        primary_key=True
    )
    resumen = models.TextField()

    def __str__(self):
        return f"Resumen de {self.video.titulo}"