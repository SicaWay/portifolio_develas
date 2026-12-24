# Portfólio DevElas

Plataforma web parceira do **DevElas**, desenvolvida em **Python** e **Django**, que funciona como uma vitrine de projetos das candidatas para recrutadoras e se conecta com a **Academia Develas**. 

## Sobre o Projeto

Na academia você estuda o que mercado de trabalho solicita e é pedido nas vagas cadastradas no DevElas, já no **Portfólio DevElas**, você comprova seus conhecimentos por meio de projetos publicados por área, gerando uma vitrine pública.

- **Função:** Exibir uma vitrine de projetos com filtro por tecnologia (`?skill=`), páginas de detalhes com links de repositório/deploy e área administrativa para gerenciamento de portfólios e skills.
- **Linguagens:** Python, HTML5, CSS3 e JavaScript.
- **Framework e bibliotecas:** Django `6.1.4`, Pillow `13.0.0` (upload e exibição de imagens de capa) e Bootstrap `5.3`.

## Diário de Bordo

- **Etapa 1:** Criação da pasta `portfolio/`, configuração do ambiente virtual (`venv`), instalação do Django e do Pillow, criação do projeto `portfolio` e do app `projetos`. Configuração de `settings.py` , criação e migração dos models `Skill`, `PerfilDev`, `Projeto` e `EvidenciaMissao`, registro no Django Admin com miniatura da capa e criação da superusuária `coordenacao`. Configuração das rotas e views iniciais e criação dos templates `base.html`, `vitrine.html` e `detalhe.html`. *(Extra: aplicação do CSS personalizado em `projetos/static/projetos/portfolio.css` com a identidade visual oficial da DevElas.)*

- **Etapa 2:** Configuração de autenticação (`LOGIN_URL`, redirecionamentos e `MESSAGE_TAGS`) em `settings.py`, criação do `ProjetoForm` em `forms.py` e rotas/views de `cadastro`, `entrar`, `sair`, `meu_portfolio`, `criar_projeto` e `editar_projeto` com verificação de posse (`perfil=perfil`). Criação dos templates `partials/avisos.html`, `login.html`, `cadastro.html`, `form_projeto.html` e `meu_portfolio.html`. *(Extra: inclusão da logo no cabeçalho, botões de navegação/autenticação e rodapé personalizado.)*

- **Etapa 3:** Criação do fallback local em `projetos/data/fallback_academia.json` e configuração de `ACADEMIA_BASE_URL` e `ACADEMIA_TIMEOUT_SEGUNDOS` em `settings.py`. Implementação de `projetos/integracao_academia.py`, `projetos/servicos_academia.py`, rota/view `sincronizar_academia` (`@require_POST`) e atualização de `meu_portfolio.html` com selos de nível, XP e lista de evidências.

- **Etapa 4:** Criação do fallback local em `projetos/data/fallback_vagas.json` e configuração de `DEVELAS_BASE_URL` e `DEVELAS_TIMEOUT_SEGUNDOS` em `settings.py`. Implementação de `projetos/compatibilidade.py` (normalização de skills e cálculo de % de match), `projetos/integracao_develas.py` (leitura da porta `8000` com fallback), atualização de `detalhe_projeto` em `views.py` para ordenar vagas por aderência e adição do bloco "Vagas compatíveis na DevElas" em `detalhe.html`.  *(Extra: configuração do tema personalizado no admin e inclusão da logo.)*

- **Etapa 5:** Revisão e padronização do `.gitignore` (`venv/`, `db.sqlite3`, `__pycache__/`, `media/`, `.env`, `*.pyc`), criação do `.env.example`e geração do `requirements.txt`.

**Etapa 6:** Implementação das APIs JSON no DevElas (`/api/vagas-abertas/`) e na Academia DevElas (/api/vitrine/<username>/) para integração em tempo real com o Portfólio. Validação da sincronização ao vivo de XP, nível e evidências em `/meu-portfolio/`, do match de vagas reais em `detalhe.html` e da vitrine pública compartilhável em /u/<username>/. Versionamento dos repositórios develas, academia e portifolio_develas no GitHub.