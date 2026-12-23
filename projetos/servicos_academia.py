from .integracao_academia import buscar_resumo_academia
from .models import EvidenciaMissao


def sincronizar_perfil_com_academia(perfil, username=None):
    alvo = username or perfil.usuario.username
    dados = buscar_resumo_academia(alvo)
    nivel = dados.get("nivel") or {}
    emoji = nivel.get("emoji", "").strip()
    nome_nivel = nivel.get("nome", "").strip()
    perfil.nivel_sincronizado = f"{emoji} {nome_nivel}".strip()
    perfil.xp_sincronizado = int(dados.get("xp_total", 0))
    perfil.save(update_fields=["nivel_sincronizado", "xp_sincronizado", "atualizado_em"])

    importadas = 0
    for item in dados.get("conclusoes", []):
        origem_id = str(item.get("id", "")).strip()
        if not origem_id:
            continue
        _, criada = EvidenciaMissao.objects.get_or_create(
            perfil=perfil,
            origem_externa_id=origem_id,
            defaults={
                "missao_titulo": item.get("missao", "Missão da Academia"),
                "trilha_nome": item.get("trilha", ""),
                "xp_ganho": int(item.get("xp", 0)),
                "resposta_ou_link": item.get("resposta", ""),
            },
        )
        if criada:
            importadas += 1

    return {
        "origem": dados.get("origem", "desconhecida"),
        "importadas": importadas,
        "medalhas": dados.get("medalhas_conquistadas", []),
    }
