from django.contrib.auth.models import User
from django.db import models


class Skill(models.Model):
    nome = models.CharField(max_length=30, unique=True)
    slug = models.SlugField(max_length=40, unique=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class PerfilDev(models.Model):
    usuario = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="perfil_dev"
    )
    nome_exibicao = models.CharField("nome de exibição", max_length=80)
    bio = models.TextField("biografia", blank=True)
    github_url = models.URLField("GitHub", blank=True)
    linkedin_url = models.URLField("LinkedIn", blank=True)
    xp_sincronizado = models.PositiveIntegerField("XP (Academia)", default=0)
    nivel_sincronizado = models.CharField("nível (Academia)", max_length=40, blank=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nome_exibicao


class Projeto(models.Model):
    perfil = models.ForeignKey(
        PerfilDev, on_delete=models.CASCADE, related_name="projetos"
    )
    titulo = models.CharField("título", max_length=100)
    resumo = models.CharField("resumo", max_length=240)
    descricao = models.TextField("descrição", blank=True)
    repositorio_url = models.URLField("repositório", blank=True)
    deploy_url = models.URLField("link do ar", blank=True)
    imagem = models.ImageField("capa", upload_to="projetos/", blank=True)
    skills = models.ManyToManyField(Skill, related_name="projetos", blank=True)
    destaque = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-destaque", "-criado_em"]

    def __str__(self):
        return self.titulo


class EvidenciaMissao(models.Model):
    projeto = models.ForeignKey(
        Projeto,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="evidencias",
    )
    perfil = models.ForeignKey(
        PerfilDev, on_delete=models.CASCADE, related_name="evidencias"
    )
    missao_titulo = models.CharField("missão", max_length=120)
    trilha_nome = models.CharField("trilha", max_length=60, blank=True)
    xp_ganho = models.PositiveIntegerField("XP", default=0)
    resposta_ou_link = models.TextField("código, comando ou commit")
    origem_externa_id = models.CharField(
        "ID na Academia", max_length=64, blank=True, db_index=True
    )
    registrada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-registrada_em"]

    def __str__(self):
        return f"{self.missao_titulo} ({self.perfil})"
    