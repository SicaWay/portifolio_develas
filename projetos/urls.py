from django.urls import path
from . import views

app_name = "projetos"

urlpatterns = [
    path("", views.vitrine, name="vitrine"),
    path("projetos/<int:pk>/", views.detalhe_projeto, name="detalhe"),
    path("meu-portfolio/", views.meu_portfolio, name="meu_portfolio"),
    path("meu-portfolio/novo/", views.criar_projeto, name="criar_projeto"),
    path("meu-portfolio/<int:pk>/editar/", views.editar_projeto, name="editar_projeto"),
    path("meu-portfolio/<int:pk>/excluir/", views.excluir_projeto, name="excluir_projeto"),
    path("meu-portfolio/sincronizar/", views.sincronizar_academia, name="sincronizar_academia"),
    path("meu-portfolio/evidencias/<int:evidencia_id>/vincular/", views.vincular_evidencia, name="vincular_evidencia"),
    path("u/<str:username>/", views.perfil_publico, name="perfil_publico"),
]