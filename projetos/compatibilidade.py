def _normalizar_skills(skills):
    normalizadas = []
    for skill in skills or []:
        nome = str(skill).strip().lower()
        if nome and nome not in normalizadas:
            normalizadas.append(nome)
    return normalizadas


def compatibilidade(vaga, minhas):
    """Devolve a percentagem arredondada (0 a 100) das skills da vaga já cobertas."""
    skills_vaga = _normalizar_skills(vaga)
    if not skills_vaga:
        return 0
    minhas_skills = set(_normalizar_skills(minhas))
    cobertas = sum(1 for skill in skills_vaga if skill in minhas_skills)
    return round(100 * cobertas / len(skills_vaga))

