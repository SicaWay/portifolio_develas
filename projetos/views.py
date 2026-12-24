from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .compatibilidade import compatibilidade
from .forms import ProjetoForm
from .integracao_develas import buscar_vagas_abertas
from .models import EvidenciaMissao, PerfilDev, Projeto, Skill
from .servicos_academia import sincronizar_perfil_com_academia


def _obter_perfil(usuario):
    perfil, _ = PerfilDev.objects.get_or_create(
        usuario=usuario,
        defaults={"nome_exibicao": usuario.get_full_name() or usuario.username},
    )
    return perfil


def cadastro(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            usuaria = form.save()
            _obter_perfil(usuaria)
            login(request, usuaria)
            messages.success(request, "Conta criada! Bem-vinda ao seu portfólio.")
            return redirect("projetos:meu_portfolio")
    else:
        form = UserCreationForm()
    return render(request, "registration/cadastro.html", {"form": form})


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
    minhas_skills = [skill.nome for skill in projeto.skills.all()]
    vagas_raw, origem_vagas = buscar_vagas_abertas()
    vagas_compativeis = []
    for vaga in vagas_raw:
        skills_vaga = vaga.get("skills", [])
        percentual = compatibilidade(skills_vaga, minhas_skills)
        vagas_compativeis.append(
            {
                "id": vaga.get("id"),
                "titulo": vaga.get("titulo", "Vaga"),
                "empresa": vaga.get("empresa", ""),
                "modalidade": vaga.get("modalidade", ""),
                "skills": skills_vaga,
                "compatibilidade": percentual,
            }
        )
    vagas_compativeis.sort(key=lambda item: item["compatibilidade"], reverse=True)
    return render(
        request,
        "projetos/detalhe.html",
        {
            "projeto": projeto,
            "vagas_compativeis": vagas_compativeis,
            "origem_vagas": origem_vagas,
        },
    )


@login_required
def meu_portfolio(request):
    perfil = _obter_perfil(request.user)
    projetos = perfil.projetos.prefetch_related("skills")
    return render(
        request,
        "projetos/meu_portfolio.html",
        {
            "perfil": perfil,
            "projetos": projetos,
        },
    )


@login_required
def criar_projeto(request):
    perfil = _obter_perfil(request.user)
    if request.method == "POST":
        form = ProjetoForm(request.POST, request.FILES)
        if form.is_valid():
            projeto = form.save(commit=False)
            projeto.perfil = perfil
            projeto.save()
            form.save_m2m()
            messages.success(request, f"Projeto '{projeto.titulo}' publicado.")
            return redirect("projetos:meu_portfolio")
        messages.error(request, "Revise os campos obrigatórios antes de guardar.")
    else:
        form = ProjetoForm()
    return render(
        request,
        "projetos/form_projeto.html",
        {"form": form, "modo": "novo"},
    )


@login_required
def editar_projeto(request, pk):
    perfil = _obter_perfil(request.user)
    projeto = get_object_or_404(Projeto, pk=pk, perfil=perfil)
    if request.method == "POST":
        form = ProjetoForm(request.POST, request.FILES, instance=projeto)
        if form.is_valid():
            projeto = form.save()
            messages.success(request, f"Projeto '{projeto.titulo}' atualizado.")
            return redirect("projetos:meu_portfolio")
        messages.error(request, "Não foi possível guardar as alterações.")
    else:
        form = ProjetoForm(instance=projeto)
    return render(
        request,
        "projetos/form_projeto.html",
        {"form": form, "modo": "editar", "projeto": projeto},
    )


@login_required
@require_POST
def excluir_projeto(request, pk):
    perfil = _obter_perfil(request.user)
    projeto = get_object_or_404(Projeto, pk=pk, perfil=perfil)
    titulo = projeto.titulo
    projeto.delete()
    messages.success(request, f"Projeto '{titulo}' removido.")
    return redirect("projetos:meu_portfolio")


@login_required
@require_POST
def vincular_evidencia(request, evidencia_id):
    perfil = _obter_perfil(request.user)
    evidencia = get_object_or_404(EvidenciaMissao, pk=evidencia_id, perfil=perfil)
    projeto_id = request.POST.get("projeto_id")
    if projeto_id:
        projeto = get_object_or_404(Projeto, pk=projeto_id, perfil=perfil)
        evidencia.projeto = projeto
    else:
        evidencia.projeto = None
    evidencia.save(update_fields=["projeto"])
    messages.success(request, "Vínculo da evidência atualizado.")
    return redirect("projetos:meu_portfolio")


def perfil_publico(request, username):
    perfil = get_object_or_404(
        PerfilDev.objects.select_related("usuario").prefetch_related(
            "projetos__skills", "evidencias"
        ),
        usuario__username=username,
    )
    return render(
        request,
        "projetos/perfil_publico.html",
        {"perfil": perfil, "projetos": perfil.projetos.all()},
    )


@login_required
@require_POST
def sincronizar_academia(request):
    perfil = _obter_perfil(request.user)
    resultado = sincronizar_perfil_com_academia(perfil)
    origem_texto = "Academia (8002)" if resultado["origem"] == "academia" else "fallback local"
    messages.success(
        request,
        f"Sincronizado via {origem_texto}: {resultado['importadas']} nova(s) evidência(s).",
    )
    return redirect("projetos:meu_portfolio")
