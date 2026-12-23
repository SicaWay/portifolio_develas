from django import forms
from .models import Projeto


class ProjetoForm(forms.ModelForm):
    class Meta:
        model = Projeto
        fields = [
            "titulo",
            "resumo",
            "descricao",
            "repositorio_url",
            "deploy_url",
            "imagem",
            "skills",
            "destaque",
        ]
        widgets = {
            "titulo": forms.TextInput(attrs={"class": "form-control"}),
            "resumo": forms.TextInput(attrs={"class": "form-control"}),
            "descricao": forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
            "repositorio_url": forms.URLInput(attrs={"class": "form-control"}),
            "deploy_url": forms.URLInput(attrs={"class": "form-control"}),
            "imagem": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "skills": forms.SelectMultiple(attrs={"class": "form-select"}),
        }
        