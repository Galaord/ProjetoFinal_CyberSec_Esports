# Auditoria de Conformidade — Grupo 2 (Versão Segura)

**Projeto:** NEXUS ARENA  
**Equipa Auditada:** Grupo 2 (Aplicação Web Django e Base de Dados MariaDB)  
**Equipa Auditora:** Grupo 4 — Auditoria e Conformidade (Perfil *Read-Only*)  
**Referenciais Normativos:** ISO/IEC 27001:2022 (Anexo A) e Regulamento (UE) 2016/679 (RGPD)  
**Âmbito:** Inspeção estática integral do pacote `ProjetoSeg` (`settings.py`, `urls.py`, `models.py`, `apps.py`, `views.py`, `core/urls.py`, *templates* HTML, `Correções Implementadas.txt` e `To do list - Website.txt`).

---

## Tabela 6A — Registo Consolidado de Achados da Auditoria à Versão Segura (`ProjetoSeg`)

| ID | Achado de Auditoria (Grupo 2 — Versão Segura) | Evidência / Ficheiro Verificado | Norma / Artigo | Severidade | Classificação |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **AUD-AS01** | Gestão de segredos via ambiente e menor privilégio no desenho da BD | `settings.py` lê `DJANGO_SECRET_KEY`, `DB_USER` e `DB_PASSWORD` via `.env` (`_env_obrigatoria()`); utilizador `nexus_app` em `127.0.0.1` restrito a `SELECT, INSERT, UPDATE, DELETE` em `bd_torneios_seg` | ISO/IEC 27001:2022 A.5.15, A.8.2, A.8.9 | — | Conforme |
| **AUD-AS02** | Política de palavras-passe no servidor | `AUTH_PASSWORD_VALIDATORS` ativos em `settings.py` e invocados via `validate_password` em `views.py`, com `make_password`/`check_password` | ISO/IEC 27001:2022 A.5.17, A.8.5 | — | Conforme |
| **AUD-AS03** | Validação de entrada, transações atómicas e remoção de `/teste/` | Limites máximos validados no servidor, 5 blocos `transaction.atomic`, tratamento de `IntegrityError`/`DataError` (`views.py`) e remoção de `/teste/` (`core/urls.py`) | ISO/IEC 27001:2022 A.5.15, A.8.26; RGPD Art. 5.º | — | Conforme |
| **AUD-AS04** | *Hardening* de produção (`DEBUG=False`), erros genéricos e *logging* de exceções | `DEBUG=False` por omissão, `ALLOWED_HOSTS` restrito (`settings.py`), páginas genéricas `404.html` e `500.html` e *logger* `django.request` em consola | ISO/IEC 27001:2022 A.8.9, A.8.15 | — | Conforme |
| **AUD-AS05** | Mitigação de fixação de sessão (*Session Fixation*) | Invocação de `request.session.cycle_key()` em `login_view` (`views.py`) antes de gravar o utilizador na sessão | ISO/IEC 27001:2022 A.8.5 | — | Conforme |
| **AUD-AS06** | Controlos base contra CSRF, Clickjacking e *auto-escaping* padrão | `CsrfViewMiddleware` e `XFrameOptionsMiddleware` ativos (`settings.py`); ausência de `|safe`, `autoescape off`, `mark_safe` ou `format_html` nos *templates* e em `views.py` | ISO/IEC 27001:2022 A.8.26, A.8.28 | — | Conforme |
| **AUD-AS07** | Enumeração de utilizadores no registo | Mensagem explícita mantida em `registo_view` por decisão documentada de usabilidade (`Correções Implementadas.txt`, ponto 4.5) na ausência de servidor de e-mail | ISO/IEC 27001:2022 A.5.17 | Baixa | Risco Aceite |
| **AUD-AS08** | Vetores de *Stored XSS* não corrigidos | `Comunidade.html` mantém 2 ocorrências de `innerHTML` sem `json_script`/`escapejs`; `gestao_equipa.html` mantém interpolação em `onsubmit="return confirm('...')"` | ISO/IEC 27001:2022 A.8.28 | Crítica | Não Conforme |
| **AUD-AS09** | Ausência de *logging* de eventos de segurança em `views.py` | Bloco `LOGGING` em `settings.py` cobre apenas `django.request` (erros 500); zero chamadas a `logging`/`logger` em `core/views.py` para logins falhados, registos ou ações administrativas | ISO/IEC 27001:2022 A.8.15 | Crítica | Não Conforme |
| **AUD-AS10** | Exposição de segredos e palavra-passe fraca reutilizada em texto limpo | `To do list - Website.txt` expõe `DJANGO_SECRET_KEY` e credenciais de `root` e `nexus_app` com a mesma palavra-passe fraca (`BDPassword`) | ISO/IEC 27001:2022 A.5.17, A.8.9 | Alta | Não Conforme |
| **AUD-AS11** | Ausência de HTTPS/TLS e diretivas de segurança de *cookies* e cabeçalhos | `settings.py` sem `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_SSL_REDIRECT`, `SECURE_HSTS_SECONDS` nem CSP (justificado pelo ambiente local) | ISO/IEC 27001:2022 A.8.24; RGPD Art. 32.º | Alta | Não Conforme (em produção) |
| **AUD-AS12** | Ausência de MFA (implementação futura) e de *rate limiting* na autenticação | Inexistência de `ratelimit` ou bloqueio progressivo em `/login/` (`core/views.py`); MFA remetido no relatório do Grupo 2 para implementação futura | ISO/IEC 27001:2022 A.8.5 | Alta | Não Conforme (remediação planeada — MFA) |
| **AUD-AS13** | Não conformidades estruturais com o RGPD mantidas | `registo.html` sem páginas/rotas reais de Política de Privacidade e Termos em `core/urls.py`; `perfil.html` e `perfil_view` sem eliminação de conta ou exportação de dados | RGPD Arts. 7.º, 12.º, 13.º, 17.º, 20.º | Alta | Não Conforme |
| **AUD-AS14** | Rota `/admin/` ativa, estáticos com `insecure=True` e *bypass* do MariaDB | `path('admin/', admin.site.urls)` ativa em `nexus_arena/urls.py` (apesar de prevista para remoção), `servir_estatico` com `{'insecure': True}` para `runserver` e *bypass* `check_database_version_supported` mantido em `apps.py` | ISO/IEC 27001:2022 A.8.6, A.8.8, A.8.9; RGPD Art. 32.º | Média/Alta | Não Conforme |
| **AUD-AS15** | Desativação de chaves estrangeiras em execução e *logout* via `GET` | `SET FOREIGN_KEY_CHECKS = 0` mantido (2 ocorrências em `core/views.py`) e `logout_view` executa `request.session.flush()` sem exigir método `POST` | ISO/IEC 27001:2022 A.8.25, A.8.28 | Média | Não Conforme |

*Nota:* Os registos `AUD-AS01` a `AUD-AS15` sintetizam a auditoria estática independente ao código e à documentação do pacote `ProjetoSeg`, complementando o registo consolidado `AUD-A10` (Tabela 6). A validação operacional em rede e sob ataque (porta 3306, força bruta e Slowloris) será concluída no exercício oficial de 10 de dezembro de 2026\.

---

## Resumo de Conformidade (`Seguro`)

* **Conformes:** 6 (`AUD-AS01` a `AUD-AS06`)  
* **Risco Aceite:** 1 (`AUD-AS07`)  
* **Não Conformes / Riscos Residuais:** 8 (`AUD-AS08` a `AUD-AS15`, dos quais 2 de severidade Crítica, 4 de severidade Alta, 1 de severidade Média/Alta e 1 de severidade Média)  
* **Parecer Global:** **Conformidade Parcial** (melhoria substancial face à versão vulnerável, condicionada à correção dos vetores de *Stored XSS*, ativação de *logging* de segurança, rotação de segredos expostos, remoção de `/admin/`, implementação de *rate limiting*/MFA, adequação RGPD e terminação HTTPS/TLS em produção).