from django.urls import path
from . import views

app_name = "projetos"

urlpatterns = [
    path("", views.vitrine, name="vitrine"),
    path("projetos/<int:pk>/", views.detalhe_projeto, name="detalhe"),
]