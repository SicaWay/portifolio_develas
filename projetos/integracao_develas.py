import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
from django.conf import settings

FALLBACK_VAGAS_PATH = Path(__file__).resolve().parent / "data" / "fallback_vagas.json"


def carregar_fallback_vagas():
    dados = json.loads(FALLBACK_VAGAS_PATH.read_text(encoding="utf-8"))
    vagas = dados.get("vagas", [])
    return vagas, "fallback"


def buscar_vagas_abertas():
    url = f"{settings.DEVELAS_BASE_URL.rstrip('/')}/api/vagas-abertas/"
    try:
        with urlopen(url, timeout=settings.DEVELAS_TIMEOUT_SEGUNDOS) as resposta:
            dados = json.loads(resposta.read().decode("utf-8"))
            vagas = dados.get("vagas", [])
            return vagas, "develas"
    except (HTTPError, URLError, TimeoutError, ValueError):
        return carregar_fallback_vagas()