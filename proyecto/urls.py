from django.urls import path
from . import views

urlpatterns = [
    path('videos/', views.lista_videos, name='lista_videos'),
]