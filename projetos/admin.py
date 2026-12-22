from django.contrib import admin
from django.utils.html import format_html
from .models import EvidenciaMissao, PerfilDev, Projeto, Skill

admin.site.site_header = "Portfólio DevElas · painel"
admin.site.site_title = "Portfólio DevElas"


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ["nome", "slug"]
    prepopulated_fields = {"slug": ("nome",)}


@admin.register(PerfilDev)
class PerfilDevAdmin(admin.ModelAdmin):
    list_display = ["nome_exibicao", "usuario", "nivel_sincronizado", "xp_sincronizado"]


@admin.register(Projeto)
class ProjetoAdmin(admin.ModelAdmin):
    list_display = ["miniatura", "titulo", "perfil", "destaque", "criado_em"]
    list_display_links = ["miniatura", "titulo"]
    list_filter = ["destaque", "skills"]
    filter_horizontal = ["skills"]

    @admin.display(description="capa")
    def miniatura(self, projeto):
        if not projeto.imagem:
            return "—"
        return format_html(
            '<img src="{}" width="64" height="40" style="object-fit: cover;">',
            projeto.imagem.url,
        )


@admin.register(EvidenciaMissao)
class EvidenciaMissaoAdmin(admin.ModelAdmin):
    list_display = ["missao_titulo", "perfil", "trilha_nome", "xp_ganho"]
    list_filter = ["trilha_nome"]
    