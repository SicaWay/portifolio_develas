from django.shortcuts import get_object_or_404, render
from .models import Projeto, Skill


def vitrine(request):
    skill_slug = request.GET.get("skill")
    projetos = Projeto.objects.select_related("perfil").prefetch_related("skills")
    if skill_slug:
        projetos = projetos.filter(skills__slug=skill_slug)
    skills = Skill.objects.all()
    return render(
        request,
        "projetos/vitrine.html",
        {
            "projetos": projetos,
            "skills": skills,
            "skill_ativa": skill_slug,
        },
    )


def detalhe_projeto(request, pk):
    projeto = get_object_or_404(
        Projeto.objects.select_related("perfil").prefetch_related("skills", "evidencias"),
        pk=pk,
    )
    return render(
        request,
        "projetos/detalhe.html",
        {
            "projeto": projeto,
        },
    )
