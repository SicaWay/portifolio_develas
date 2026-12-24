from unittest.mock import patch
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .compatibilidade import compatibilidade
from .models import EvidenciaMissao, PerfilDev, Projeto, Skill
from .servicos_academia import sincronizar_perfil_com_academia


class PortfolioEtapa6Tests(TestCase):
    def test_compatibilidade_arredonda_percentual(self):
        self.assertEqual(compatibilidade(["Python", "SQL", "Git"], ["Python", "Git"]), 67)
        self.assertEqual(compatibilidade([], ["Python"]), 0)

    def test_aluna_nao_edita_projeto_de_outra_pessoa(self):
        ana = User.objects.create_user(username="ana", password="123")
        bia = User.objects.create_user(username="bia", password="123")
        perfil_bia = PerfilDev.objects.create(usuario=bia, nome_exibicao="Bia")
        projeto_bia = Projeto.objects.create(
            perfil=perfil_bia, titulo="Projeto Bia", resumo="Resumo"
        )
        self.client.force_login(ana)
        resposta = self.client.get(reverse("projetos:editar_projeto", args=[projeto_bia.pk]))
        self.assertEqual(resposta.status_code, 404)

    def test_aluna_nao_exclui_projeto_de_outra_pessoa(self):
        ana = User.objects.create_user(username="ana", password="123")
        bia = User.objects.create_user(username="bia", password="123")
        perfil_bia = PerfilDev.objects.create(usuario=bia, nome_exibicao="Bia")
        projeto_bia = Projeto.objects.create(
            perfil=perfil_bia, titulo="Projeto Bia", resumo="Resumo"
        )
        self.client.force_login(ana)
        resposta = self.client.post(reverse("projetos:excluir_projeto", args=[projeto_bia.pk]))
        self.assertEqual(resposta.status_code, 404)
        self.assertTrue(Projeto.objects.filter(pk=projeto_bia.pk).exists())

    @patch("projetos.views.buscar_vagas_abertas", return_value=([], "fallback"))
    def test_detalhe_usa_fallback_sem_quebrar(self, _mock_vagas):
        user = User.objects.create_user(username="carol", password="123")
        perfil = PerfilDev.objects.create(usuario=user, nome_exibicao="Carol")
        projeto = Projeto.objects.create(perfil=perfil, titulo="API", resumo="Resumo")
        resposta = self.client.get(reverse("projetos:detalhe", args=[projeto.pk]))
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.context["origem_vagas"], "fallback")

    @patch("projetos.servicos_academia.buscar_resumo_academia")
    def test_sincronizacao_nao_duplica_evidencia(self, mock_buscar):
        mock_buscar.return_value = {
            "origem": "fallback",
            "xp_total": 130,
            "nivel": {"nome": "Aprendiz", "emoji": "🔧"},
            "medalhas_conquistadas": ["Pythonista"],
            "conclusoes": [
                {
                    "id": 101,
                    "missao": "Olá, variáveis",
                    "trilha": "Python de bolso",
                    "xp": 10,
                    "resposta": "https://github.com/ana/ola.py",
                },
                {
                    "id": "",
                    "missao": "Sem ID",
                    "trilha": "Teste",
                    "xp": 5,
                    "resposta": "",
                },
            ],
        }
        user = User.objects.create_user(username="ana", password="123")
        perfil = PerfilDev.objects.create(usuario=user, nome_exibicao="Ana")
        r1 = sincronizar_perfil_com_academia(perfil)
        r2 = sincronizar_perfil_com_academia(perfil)
        self.assertEqual(r1["importadas"], 1)
        self.assertEqual(r2["importadas"], 0)
        self.assertEqual(EvidenciaMissao.objects.filter(perfil=perfil).count(), 1)

    def test_editar_projeto_atualiza_skills_many_to_many(self):
        ana = User.objects.create_user(username="ana", password="123")
        perfil = PerfilDev.objects.create(usuario=ana, nome_exibicao="Ana")
        python = Skill.objects.create(nome="Python", slug="python")
        sql = Skill.objects.create(nome="SQL", slug="sql")
        projeto = Projeto.objects.create(perfil=perfil, titulo="Vitrine", resumo="Resumo")
        projeto.skills.add(python)

        self.client.force_login(ana)
        resposta = self.client.post(
            reverse("projetos:editar_projeto", args=[projeto.pk]),
            data={
                "titulo": "Vitrine Atualizada",
                "resumo": "Resumo",
                "descricao": "",
                "repositorio_url": "",
                "deploy_url": "",
                "skills": [sql.pk],
                "destaque": False,
            },
        )
        self.assertRedirects(resposta, reverse("projetos:meu_portfolio"))
        projeto.refresh_from_db()
        self.assertEqual(list(projeto.skills.values_list("slug", flat=True)), ["sql"])

    def test_vincular_evidencia_propria_e_bloqueio_entre_alunas(self):
        ana = User.objects.create_user(username="ana", password="123")
        bia = User.objects.create_user(username="bia", password="123")
        perfil_ana = PerfilDev.objects.create(usuario=ana, nome_exibicao="Ana")
        perfil_bia = PerfilDev.objects.create(usuario=bia, nome_exibicao="Bia")
        projeto_ana = Projeto.objects.create(perfil=perfil_ana, titulo="App Ana", resumo="Resumo")
        projeto_bia = Projeto.objects.create(perfil=perfil_bia, titulo="App Bia", resumo="Resumo")
        evidencia_ana = EvidenciaMissao.objects.create(
            perfil=perfil_ana,
            missao_titulo="Missão 1",
            resposta_ou_link="commit 1",
            origem_externa_id="ext-1",
        )

        self.client.force_login(ana)
        ok = self.client.post(
            reverse("projetos:vincular_evidencia", args=[evidencia_ana.pk]),
            data={"projeto_id": projeto_ana.pk},
        )
        self.assertRedirects(ok, reverse("projetos:meu_portfolio"))
        evidencia_ana.refresh_from_db()
        self.assertEqual(evidencia_ana.projeto_id, projeto_ana.pk)

        bloqueio_projeto = self.client.post(
            reverse("projetos:vincular_evidencia", args=[evidencia_ana.pk]),
            data={"projeto_id": projeto_bia.pk},
        )
        self.assertEqual(bloqueio_projeto.status_code, 404)

        self.client.force_login(bia)
        bloqueio_evidencia = self.client.post(
            reverse("projetos:vincular_evidencia", args=[evidencia_ana.pk]),
            data={"projeto_id": projeto_bia.pk},
        )
        self.assertEqual(bloqueio_evidencia.status_code, 404)

    def test_perfil_publico_existente_e_inexistente(self):
        ana = User.objects.create_user(username="ana", password="123")
        PerfilDev.objects.create(usuario=ana, nome_exibicao="Ana")

        resposta_ok = self.client.get(reverse("projetos:perfil_publico", args=["ana"]))
        self.assertEqual(resposta_ok.status_code, 200)

        resposta_404 = self.client.get(reverse("projetos:perfil_publico", args=["nao-existe"]))
        self.assertEqual(resposta_404.status_code, 404)