# 

# Auditoria de Conformidade — Grupo 2 (Aplicação Web e Base de Dados)

**Projeto:** NEXUS ARENA  
**Equipa Auditada:** Grupo 2 (Aplicação Web e Base de Dados )  
**Auditoria:** Grupo 4 — Auditoria e Conformidade (Érica Freitas)  
**Referenciais Normativos:** ISO/IEC 27001:2022 (Anexo A) e Regulamento (UE) 2016/679 (RGPD)  
**Estado Documental:** Versão vulnerável&nbsp;

# 

| ID | Achado de Auditoria (Grupo 2 — Aplicação) | Evidência / Ficheiro Verificado | Norma / Artigo | Severidade | Classificação |
| :---: | :---- | :---- | :---- | :---: | :---: |
| AUD-A01 | Consultas SQL parametrizadas, hash de senhas e UTC | 88 `cursor.execute` com `%s` (`views.py`); `pbkdf2_sha256` 1,5M iterações e UTC (`bd_torneios.sql`, `settings.py`) | ISO/IEC 27001:2022 A.8.17, A.8.24, A.8.28 | — | Conforme |
| AUD-A02 | Proteção CSRF e autorização anti-IDOR no servidor | `CsrfViewMiddleware`, `{% csrf_token %}` nos formulários reais e validação de capitão/destinatário (`views.py`) | ISO/IEC 27001:2022 A.5.15, A.8.28 | — | Conforme |
| AUD-A03 | Hardening deficiente, BD root sem senha e bypass MariaDB | `DEBUG = True`, `SECRET_KEY` exposta, MySQL `root` sem senha, HTTP simples (`settings.py`) e bypass em `apps.py` | ISO/IEC 27001:2022 A.5.15, A.8.8, A.8.9, A.8.24 | Crítica | Não Conforme |
| AUD-A04 | Vetores de Stored XSS e falta de validação no servidor | `innerHTML` sem `escapejs` (`Comunidade.html`), `onsubmit` (`gestao_equipa.html`) e registo sem validação (`views.py`) | ISO/IEC 27001:2022 A.8.28 | Crítica | Não Conforme |
| AUD-A05 | Ausência total de logging aplicacional | Zero chamadas a `logging` em `views.py` (1.329 linhas) e ausência de `LOGGING` em `settings.py` | ISO/IEC 27001:2022 A.8.15 | Crítica | Não Conforme |
| AUD-A06 | Autenticação, sessão e rota `/admin/` exposta | Sem MFA/rate limiting, Session Fixation (`views.py`), `/admin/` ativo (`urls.py`) e conta `admin` em `bd_torneios.sql` | ISO/IEC 27001:2022 A.5.15, A.8.2, A.8.5 | Alta | Não Conforme |
| AUD-A07 | Exposição estrutural a DoS / Slowloris | Arranque via `manage.py runserver` (`README.md`) e consultas N+1 sem paginação (`views.py`) | ISO/IEC 27001:2022 A.8.6, A.8.28 | Alta | Não Conforme |
| AUD-A08 | Integridade referencial e gestão de configuração | `SET FOREIGN_KEY_CHECKS = 0` (`views.py`), ausência de FK `utilizadores–jogadores` e protótipos órfãos (`equipas.html`) | ISO/IEC 27001:2022 A.8.25, A.8.28 | Média/Alta | Não Conforme |
| AUD-A09 | Não conformidades estruturais com o RGPD | Consentimento só no navegador, links `href="#"` de Privacidade/Termos e sem eliminação de conta nem `CASCADE` | RGPD Arts. 7.º, 12.º, 13.º, 17.º, 20.º, 32.º | Alta | Não Conforme |
| AUD-A10 | Validação comparativa da versão segura do website | Declaração técnica do Grupo 2 (09/12): MFA não implementado (não conformidade definitiva) e escritas (`INSERT`/`UPDATE`/`DELETE`) mantidas em SQL em bruto (ORM apenas para leituras); restantes correções (AUD-A03 a AUD-A09) e parametrização a verificar na instância segura em 10/12 | ISO/IEC 27001:2022 A.8.5, A.8.28; RGPD Art. 32.º | Alta | Parcial / Pendente (10/12) |

*Nota.* Os registos **AUD-A01** a **AUD-A09** documentam a linha de base da versão vulnerável do repositório analisado; o registo **AUD-A10** incorpora a declaração técnica do Grupo 2 de 9 de dezembro de 2026 (ausência definitiva de MFA e recurso a SQL em bruto nas operações de escrita), ficando a validação integral das restantes correções da versão segura para o exercício oficial de 10 de dezembro.