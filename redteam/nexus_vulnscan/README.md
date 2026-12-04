# NEXUS ARENA v3 — Orquestrador Modular de Auditoria

O **NEXUS ARENA v3** é uma ferramenta modular em Python desenvolvida para fins académicos e de demonstração em ambiente de rede controlado. O seu objetivo é automatizar verificações de segurança numa aplicação web e na sua infraestrutura associada, normalizar todos os resultados por nível de severidade e gerar relatórios consolidados fáceis de analisar.

---

## Estrutura do Projeto

* **`nexus_menu.py`**: O ponto de entrada principal (orquestrador). Apresenta o menu interativo no terminal, executa os módulos escolhidos, calcula o índice de risco da sessão e regista tudo num ficheiro CSV.
* **`lib/config.py`**: Ficheiro central de configuração onde ficam definidos os parâmetros por defeito (alvo, portas, timeouts e referências de versões).
* **`lib/common.py`**: Biblioteca de apoio partilhada por todos os módulos. Gere pedidos HTTP, execução de comandos de sistema, gestão de sessões, gravação de logs/evidências e o formato padrão dos achados.
* **`modules/`**: Pasta que contém os 25 módulos independentes (`M00` a `M24`), cada um focado numa verificação específica.
* **`resultados/`**: Pasta criada automaticamente a cada execução (`sessao_AAAAMMDD_HHMMSS`), onde ficam guardados os logs, evidências e relatórios finais.



---

## Como Executar (Ajuda e Comandos)

O orquestrador pode ser usado em **modo interativo** (através de menu) ou em **modo automático** por linha de comandos.

### Argumentos de Linha de Comandos (`--help`)

| Opção | Descrição |
| --- | --- |
| *(sem argumentos)* | Abre o menu interativo no terminal. Se o alvo configurado não responder, aciona automaticamente a descoberta de rede (`M00`). |
| `--alvo IP[:porta]` | Define manualmente o endereço IP (e opcionalmente a porta) do alvo, saltando a descoberta automática. |
| `--rede CIDR` | Indica a sub-rede a pesquisar pelo módulo de descoberta (ex: `192.168.20.0/24`). |
| `--mods LISTA` | Executa apenas os módulos indicados e termina. Aceita módulos isolados (`M01,M03`) ou intervalos (`1-5`). |
| `--tudo` | Executa a bateria completa de módulos de forma sequencial, gera o relatório final (`M22`) e apresenta o resumo no ecrã.

 |

### Opções do Menu Interativo

* **`M00` a `M24**` (ou números como `1`, `1-5`, `M01,M05`): Executa um ou vários módulos específicos.
* **`A`**: Corre todos os módulos e gera o relatório consolidado.
* **`S`**: Mostra o resumo atual da sessão com a barra visual de risco e a lista de achados agrupados por severidade.
* **`Q`** (ou `0` / Enter): Termina a sessão e indica o caminho do ficheiro de resultados.



---

## Variáveis de Configuração (`lib/config.py`)

Estas são as variáveis principais que podem ser ajustadas antes de iniciar uma auditoria:

| Variável | Função |
| --- | --- |
| `TARGET_IP` | Endereço IP por defeito do servidor alvo. |
| `TARGET_PORT` | Porta principal da aplicação web (por defeito, `8000`). |
| `BASE_URL` | Endereço completo construído automaticamente a partir do IP e da porta. |
| `XAMPP_PORTS` | Lista de portas associadas ao servidor web secundário/XAMPP (ex: `80`, `8080`). |
| `MYSQL_HOST` / `MYSQL_PORT` | Endereço e porta do serviço de base de dados (por defeito, `3306`). |
| `DB_NAME` | Nome da base de dados da aplicação a analisar. |
| `DB_USERS` | Lista de pares de credenciais de teste usados na verificação de acesso à base de dados. |
| `KALI_IP` | Endereço IP da máquina de auditoria na rede de laboratório. |
| `HOST_HEADER` | Cabeçalho `Host` enviado nos pedidos HTTP (útil quando a aplicação restringe domínios aceites). |
| `USER_AGENT` | Identificação do cliente HTTP usada nos pedidos. |
| `PORTS_TOP` | Lista de portas TCP mais comuns a verificar na fase de reconhecimento. |
| `HTTP_TIMEOUT` | Tempo máximo de espera (em segundos) por cada pedido HTTP. |
| `MAX_OUTPUT` | Limite máximo de caracteres guardados no resumo de saída para evitar ficheiros excessivamente grandes. |
| `BRUTE_LIMIT` | Número máximo de tentativas permitidas no teste de robustez de palavras-passe. |
| `EOL` | Dicionário de referência com versões de software cujo suporte oficial já terminou.

 |

---

## Descrição dos Módulos

### Alvo e Reconhecimento

* **`M00` (`m00_discover.py`)**: Procura automaticamente o servidor alvo na rede local, identificando dispositivos ativos e atribuindo uma pontuação consoante os serviços detetados.
* **`M01` (`m01_reach.py`)**: Verifica se o servidor está acessível na rede (conectividade básica) e identifica a rota utilizada para chegar até ele.
* **`M02` (`m02_ports.py`)**: Faz o levantamento das portas abertas e identifica os serviços e respetivas versões em execução no servidor.
* **`M03` (`m03_finger.py`)**: Analisa os cabeçalhos e respostas da aplicação web para identificar as tecnologias e a *framework* utilizadas.
* **`M04` (`m04_tls.py`)**: Verifica se o serviço utiliza ligações encriptadas (HTTPS), se existe redirecionamento automático e qual o estado do certificado.



### Configuração HTTP

* **`M05` (`m05_headers.py`)**: Verifica a presença de cabeçalhos de segurança recomendados pelos navegadores modernos (como CSP, HSTS, entre outros).
* **`M06` (`m06_cookies.py`)**: Avalia se os *cookies* de sessão e de proteção possuem as proteções adequadas para evitar interceção ou leitura indevida.
* **`M07` (`m07_methods.py`)**: Testa que tipos de pedidos HTTP (métodos) o servidor aceita ou bloqueia.
* **`M08` (`m08_clickjack.py`)**: Confirma se a aplicação está protegida contra a técnica de sobreposição visual noutras páginas (*clickjacking*).
* **`M09` (`m09_csrf.py`)**: Verifica se os formulários críticos (como início de sessão e registo) exigem validação anti-falsificação de pedidos.



### Exposição de Informação

* **`M10` (`m10_host.py`)**: Testa como a aplicação reage a cabeçalhos de destino alterados e verifica se páginas de erro expõem configurações internas.
* **`M11` (`m11_debug.py`)**: Verifica se erros internos da aplicação devolvem detalhes técnicos excessivos (como registos de erro ou consultas internas) que deveriam estar ocultos em produção.
* **`M12` (`m12_files.py`)**: Verifica se ficheiros sensíveis de configuração, cópias de segurança ou código-fonte estão acessíveis diretamente pelo navegador.
* **`M13` (`m13_paths.py`)**: Procura páginas e rotas da aplicação que possam estar acessíveis sem necessidade de autenticação.
* **`M14` (`m14_admin.py`)**: Verifica se o painel de administração da aplicação está exposto na rede.
* **`M15` (`m15_dump.py`)**: Avalia se existem páginas públicas a devolver listas de dados internos da base de dados sem exigir início de sessão.
* **`M16` (`m16_enum.py`)**: Testa se o comportamento da aplicação permite distinguir facilmente quais os nomes de utilizador que já existem registados.



### Autenticação, Dados e Stack

* **`M17` (`m17_brute.py`)**: Avalia a robustez do mecanismo de autenticação face a credenciais fracas e verifica se existe limite de tentativas.
* **`M18` (`m18_sqlmap.py`)**: Utiliza uma ferramenta automatizada para testar se os parâmetros da aplicação validam corretamente os dados antes de comunicarem com a base de dados.
* **`M19` (`m19_mysql.py`)**: Audita a exposição do serviço de base de dados na rede, verificando controlos de acesso, privilégios, armazenamento de palavras-passe e permissões de ficheiros.
* **`M20` (`m20_xampp.py`)**: Verifica a exposição de painéis auxiliares de desenvolvimento (como o painel XAMPP e o phpMyAdmin) e testa se eventuais restrições de acesso estão bem aplicadas.
* **`M23` (`m23_post.py`)**: Avalia o nível de acesso e a segurança da sessão após uma autenticação bem-sucedida.
* **`M24` (`m24_eol.py`)**: Compara as versões dos serviços detetados com a lista de software em fim de suporte (*End-of-Life*).



### Fecho e Relatório

* **`M21` (`m21_nikto.py`)**: Executa uma verificação complementar com um analisador web genérico para cruzar e validar os resultados obtidos pelos restantes módulos.
* **`M22` (`m22_report.py`)**: Consolida todos os achados da sessão, remove duplicados, calcula o índice de risco global (0 a 100) e gera os relatórios finais.



---

## Ficheiros Gerados por Sessão

No final de cada execução, a pasta da sessão em `resultados/` contém:

* **`resultados.csv`**: Registo estruturado de todos os achados, tempos de execução e severidades.
* **`relatorio.html`**: Relatório visual interativo (com cartões de resumo, filtros por severidade, pesquisa e formato preparado para impressão em PDF).
* **`relatorio.md`**: Versão em Markdown pronta a integrar em documentação ou relatórios escritos.
* **`resumo.txt`**: Sumário rápido com o índice de risco e as prioridades de remediação.
* **`logs/` e `evidencias/**`: Registos completos de saída de cada módulo e artefactos recolhidos durante a análise.