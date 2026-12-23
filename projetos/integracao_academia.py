import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
from django.conf import settings

FALLBACK_PATH = Path(__file__).resolve().parent / "data" / "fallback_academia.json"


def carregar_fallback_academia():
    dados = json.loads(FALLBACK_PATH.read_text(encoding="utf-8"))
    dados["origem"] = "fallback"
    return dados


def buscar_resumo_academia(username):
    url = f"{settings.ACADEMIA_BASE_URL.rstrip('/')}/api/vitrine/{username}/"
    try:
        with urlopen(url, timeout=settings.ACADEMIA_TIMEOUT_SEGUNDOS) as resposta:
            dados = json.loads(resposta.read().decode("utf-8"))
            dados["origem"] = "academia"
            return dados
    except (HTTPError, URLError, TimeoutError, ValueError):
        return carregar_fallback_academia()
    