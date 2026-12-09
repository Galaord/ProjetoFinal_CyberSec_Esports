from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import connection, transaction, models, IntegrityError, DataError
from .models import Equipa, Utilizador, Torneio, PartidaTorneio
from datetime import date, datetime, time
import re

def get_equipa_utilizador_id(request):
    """Função auxiliar para obter o ID da equipa do utilizador autenticado para o dropdown do header."""
    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return None
    with connection.cursor() as cursor:
        cursor.execute("SELECT nickname FROM utilizadores WHERE id = %s", [utilizador_id])
        u_row = cursor.fetchone()
        if u_row:
            cursor.execute("""
                SELECT eq.id FROM equipas eq
                JOIN jogador_equipa je ON eq.id = je.equipa_id
                JOIN jogadores j ON je.jogador_id = j.id
                WHERE j.nickname = %s LIMIT 1
            """, [u_row[0]])
            e_row = cursor.fetchone()
            if e_row:
                return e_row[0]
    return None

def pagina_inicial(request):
    with connection.cursor() as cursor:
        # Top 5 Jogadores por KDA corrigido (sem duplicados)
        cursor.execute("""
            SELECT j.nickname, 
                   (COALESCE(SUM(e.kills), 0) + COALESCE(SUM(e.assists), 0)) / GREATEST(COALESCE(SUM(e.deaths), 1), 1) AS kda
            FROM jogadores j
            LEFT JOIN estatisticas_jogador e ON j.id = e.jogador_id
            GROUP BY j.id, j.nickname
            ORDER BY kda DESC 
            LIMIT 5
        """)
        top_jogadores = cursor.fetchall()

        # Contagem real de jogadores
        cursor.execute("SELECT COUNT(*) FROM jogadores")
        total_jogadores = cursor.fetchone()[0] or 0

        # Contagem real de torneios
        cursor.execute("SELECT COUNT(*) FROM torneios")
        total_torneios = cursor.fetchone()[0] or 0

        # Percentagem de Matchmaking concluído (Partidas com estado 'Concluida' / Total de partidas)
        cursor.execute("""
            SELECT 
                (SUM(CASE WHEN estado = 'Concluida' THEN 1 ELSE 0 END) * 100.0) / GREATEST(COUNT(*), 1)
            FROM partidas_torneio
        """)
        mm_row = cursor.fetchone()
        matchmaking_pct = round(mm_row[0]) if mm_row and mm_row[0] is not None else 100

    # Top 5 Equipas com winrate corrigido
    top_equipas = Equipa.objects.all().extra(
        select={'winrate': 'vitorias / GREATEST(vitorias + derrotas, 1) * 100'}
    ).order_by('-vitorias')[:5]

    torneios_recentes = Torneio.objects.all().order_by('-data_inicio')[:3]

    context = {
        'top_jogadores': top_jogadores,
        'top_equipas': top_equipas,
        'torneios_recentes': torneios_recentes,
        'total_jogadores': total_jogadores,
        'total_torneios': total_torneios,
        'matchmaking_pct': matchmaking_pct,
        'equipa_utilizador_id': get_equipa_utilizador_id(request),
    }
    
    return render(request, 'core/PaginaInicial.html', context)

def comunidade(request):
    with connection.cursor() as cursor:
        # Obter Equipas com contagem de membros
        cursor.execute("""
            SELECT e.id, e.nome, e.tag, e.pais, e.vitorias, e.derrotas, COUNT(je.id) AS num_membros
            FROM equipas e
            LEFT JOIN jogador_equipa je ON e.id = je.equipa_id
            GROUP BY e.id, e.nome, e.tag, e.pais, e.vitorias, e.derrotas
            ORDER BY e.vitorias DESC
        """)
        equipas_raw = cursor.fetchall()

    equipas = []
    for eq in equipas_raw:
        eq_id, nome, tag, pais, vitorias, derrotas, num_membros = eq
        
        # Buscar plantel detalhado da equipa
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT je.id, j.nickname, je.funcao, je.data_entrada, (je.jogador_id = (SELECT criador_id FROM equipas WHERE id = %s)) AS eh_capitao
                FROM jogador_equipa je
                JOIN jogadores j ON je.jogador_id = j.id
                WHERE je.equipa_id = %s
            """, [eq_id, eq_id])
            membros = [{'nickname': r[1], 'funcao': r[2], 'data_entrada': r[3], 'eh_capitao': r[4]} for r in cursor.fetchall()]

        # Contar torneios disputados pela equipa
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(DISTINCT torneio_id) FROM inscricoes_torneio WHERE equipa_id = %s", [eq_id])
            torneios_count = cursor.fetchone()[0] or 0

        # Próximos jogos da equipa
        proximos_jogos = PartidaTorneio.objects.filter(
            (models.Q(equipa1_id=eq_id) | models.Q(equipa2_id=eq_id)),
            estado='Agendada'
        ).select_related('torneio', 'equipa1', 'equipa2').order_by('data_jogo')[:3]

        equipas.append({
            'id': eq_id,
            'nome': nome,
            'tag': tag,
            'pais': pais or 'N/D',
            'vitorias': vitorias,
            'derrotas': derrotas,
            'num_membros': num_membros,
            'disponivel': num_membros < 5,
            'torneios_disputados': torneios_count,
            'membros': membros,
            'proximos_jogos': list(proximos_jogos)
        })

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT j.id, j.nickname, j.pais, eq.nome AS equipa_nome, je.funcao,
                   (COALESCE(SUM(es.kills), 0) + COALESCE(SUM(es.assists), 0)) / GREATEST(COALESCE(SUM(es.deaths), 1), 1) AS kda,
                   COALESCE(SUM(es.kills), 0) / GREATEST(COALESCE(SUM(es.deaths), 1), 1) AS kd_medio,
                   COUNT(DISTINCT CASE WHEN pt.estado = 'Concluida' THEN pt.id END) AS partidas_jogadas,
                   COUNT(DISTINCT CASE WHEN pt.estado = 'Concluida' AND pt.vencedor_id IS NOT NULL AND pt.vencedor_id = je.equipa_id THEN pt.id END) AS vitorias,
                   COUNT(DISTINCT CASE WHEN pt.estado = 'Concluida' THEN pt.torneio_id END) AS torneios_disputados,
                   eq.tag AS equipa_tag
            FROM jogadores j
            LEFT JOIN jogador_equipa je ON j.id = je.jogador_id
            LEFT JOIN equipas eq ON je.equipa_id = eq.id
            LEFT JOIN estatisticas_jogador es ON j.id = es.jogador_id
            LEFT JOIN partida_mapa pm ON es.partida_mapa_id = pm.id
            LEFT JOIN partidas_torneio pt ON pm.partida_id = pt.id
            GROUP BY j.id, j.nickname, j.pais, eq.nome, je.funcao, eq.tag
        """)
        jogadores_raw = cursor.fetchall()

    jogadores = []
    for r in jogadores_raw:
        j_id, nickname, pais, equipa_nome, funcao, kda, kd_medio, partidas_jogadas, vitorias, torneios_disp, equipa_tag = r
        taxa_vitoria = f"{round((vitorias / partidas_jogadas) * 100)}%" if partidas_jogadas > 0 else "--"
        kd_str = f"{float(kd_medio):.2f}" if partidas_jogadas > 0 else "0"
        jogadores.append({
            'id': j_id,
            'nickname': nickname,
            'pais': pais or '',
            'equipa_nome': equipa_nome,
            'equipa_tag': equipa_tag,
            'funcao': funcao or 'Rifler',
            'kda': float(kda) if kda is not None else 0.0,
            'kd_medio': kd_str,
            'partidas_jogadas': partidas_jogadas,
            'taxa_vitoria': taxa_vitoria,
            'torneios_disputados': torneios_disp,
        })

    regioes = Equipa.objects.exclude(pais__isnull=True).exclude(pais__exact='').values_list('pais', flat=True).distinct().order_by('pais')

    context = {
        'equipas': equipas,
        'jogadores': jogadores,
        'regioes': regioes,
        'equipa_utilizador_id': get_equipa_utilizador_id(request),
    }
    return render(request, 'core/Comunidade.html', context)

def login_view(request):
    erro = None
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, nickname, password, role FROM utilizadores WHERE email = %s", [email])
            row = cursor.fetchone()
            
            if row and check_password(password, row[2]):
                # Finding 4.6 — gerar um novo ID de sessão no momento da autenticação
                # (mantendo os dados). Impede a fixação de sessão: um ID plantado por
                # um atacante antes do login deixa de ser válido depois do login.
                request.session.cycle_key()
                request.session['utilizador_id'] = row[0]
                request.session['utilizador_nickname'] = row[1]
                request.session['utilizador_role'] = row[3] or 'user'
                return redirect('pagina_inicial')
            else:
                erro = "E-mail ou palavra-passe incorretos."
                
    return render(request, 'core/login.html', {'error': erro})

def _is_admin(request):
    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return False

    role = request.session.get('utilizador_role')
    if role is None:
        with connection.cursor() as cursor:
            cursor.execute("SELECT role FROM utilizadores WHERE id = %s", [utilizador_id])
            row = cursor.fetchone()
            role = row[0] if row else 'user'
            request.session['utilizador_role'] = role

    return role == 'admin'

# Limites alinhados com as colunas da BD (finding 4.3)
NICKNAME_RE = re.compile(r'[A-Za-z0-9_-]{3,24}')   # utilizadores/jogadores.nickname VARCHAR(50)
EMAIL_MAX = 100                                     # utilizadores.email VARCHAR(100)
EQUIPA_NOME_MAX = 100                               # equipas.nome VARCHAR(100)
TORNEIO_NOME_MAX = 100                              # torneios.nome VARCHAR(100)
PAIS_MAX = 60                                       # equipas/jogadores.pais VARCHAR(60)

def _validar_nickname(nickname):
    if not NICKNAME_RE.fullmatch(nickname):
        return "O nome de jogador deve ter 3 a 24 caracteres (apenas letras, números, _ ou -)."
    return None

def _validar_email(email):
    if len(email) > EMAIL_MAX:
        return "E-mail inválido."
    try:
        validate_email(email)
    except ValidationError:
        return "E-mail inválido."
    return None

MENSAGENS_PASSWORD = {
    'password_too_short': "A palavra-passe tem de ter pelo menos 8 caracteres.",
    'password_too_similar': "A palavra-passe é demasiado parecida com o nome de jogador ou o e-mail.",
    'password_too_common': "A palavra-passe é demasiado comum.",
    'password_entirely_numeric': "A palavra-passe não pode ser apenas numérica.",
}

def _validar_politica_password(password, username, email):
    """Aplica os validadores de AUTH_PASSWORD_VALIDATORS (settings.py):
    comprimento mínimo (8), não demasiado parecida com o nickname/e-mail,
    não estar na lista de palavras-passe comuns e não ser só numérica.
    Devolve a mensagem de erro, ou None se a palavra-passe for aceite."""
    # Instância não guardada, usada apenas para o validador de semelhança
    # comparar a palavra-passe com o nickname e o e-mail.
    utilizador = Utilizador(nickname=username, email=email)
    try:
        validate_password(password, user=utilizador)
    except ValidationError as e:
        # Mensagens próprias em português, identificadas pelo código do validador
        # (a tradução do Django está incompleta e mudar o LANGUAGE_CODE global
        # alteraria o separador decimal usado pelo JavaScript dos templates).
        mensagens = []
        for erro in e.error_list:
            mensagem = MENSAGENS_PASSWORD.get(erro.code, "A palavra-passe não cumpre os requisitos de segurança.")
            if mensagem not in mensagens:
                mensagens.append(mensagem)
        return " ".join(mensagens)
    return None

def registo_view(request):
    erro = None
    if request.method == 'POST':
        username = (request.POST.get('username') or '').strip()
        email = (request.POST.get('email') or '').strip()
        password = request.POST.get('password') or ''
        confirm_password = request.POST.get('confirmPassword') or ''

        # Finding 4.3 — validar formato e comprimento antes de enviar para a BD
        # (o SQL em bruto não passa pelas validações do ORM/formulários).
        erro = _validar_nickname(username) or _validar_email(email)

        if not erro and password != confirm_password:
            erro = "As palavras-passe não coincidem."

        if not erro:
            # Finding 4.2 — política de palavra-passe aplicada no servidor
            # (a validação do HTML/JS pode ser contornada com curl).
            erro = _validar_politica_password(password, username, email)

        if not erro:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM utilizadores WHERE email = %s OR nickname = %s",
                    [email, username]
                )
                utilizador_existente = cursor.fetchone()

                cursor.execute(
                    "SELECT id FROM jogadores WHERE nickname = %s",
                    [username]
                )
                jogador_existente = cursor.fetchone()

                if utilizador_existente or jogador_existente:
                    erro = "O e-mail ou o nome de jogador já estão em uso."
                else:
                    hashed_password = make_password(password)
                    try:
                        # Os dois INSERT ficam numa transação: ou são criados os dois
                        # registos, ou nenhum (evita utilizadores sem jogador).
                        with transaction.atomic():
                            cursor.execute(
                                "INSERT INTO utilizadores (nickname, email, password) VALUES (%s, %s, %s)",
                                [username, email, hashed_password]
                            )
                            cursor.execute(
                                "INSERT INTO jogadores (nickname, pais) VALUES (%s, NULL)",
                                [username]
                            )
                    except (IntegrityError, DataError):
                        # Rede de segurança (ex.: dois registos simultâneos com o mesmo
                        # e-mail): mensagem controlada em vez de um erro 500.
                        erro = "Não foi possível criar a conta. Tenta novamente."
                    else:
                        return redirect('login')

    return render(request, 'core/registo.html', {'error': erro})

def logout_view(request):
    request.session.flush()
    return redirect('pagina_inicial')

def torneios(request):
    todos_torneios = Torneio.objects.all().order_by('data_inicio')
    context = {
        'torneios': todos_torneios,
        'equipa_utilizador_id': get_equipa_utilizador_id(request),
        'is_admin': _is_admin(request),
    }
    return render(request, 'core/torneios.html', context)

from datetime import datetime

def criar_torneio_view(request):
    if not request.session.get('utilizador_id'):
        return redirect('login')

    if not _is_admin(request):
        return redirect('torneios')

    erro = None
    form_data = {
        'jogo': 'CS2',
        'formato': 'BO3',
    }
    partidas_data = []

    with connection.cursor() as cursor:
        cursor.execute("SELECT id, nome, tag FROM equipas ORDER BY nome ASC")
        equipas = [
            {'id': r[0], 'nome': r[1], 'tag': r[2]}
            for r in cursor.fetchall()
        ]

    equipas_ids_validos = {eq['id'] for eq in equipas}

    if request.method == 'POST':
        nome = (request.POST.get('nome') or '').strip()
        jogo = (request.POST.get('jogo') or '').strip()
        data_inicio = (request.POST.get('data_inicio') or '').strip()
        data_fim = (request.POST.get('data_fim') or '').strip() or None
        formato = (request.POST.get('formato') or '').strip()
        estado = 'Planeado'

        # Ler até 2 partidas enviadas no formulário
        for idx in (1, 2):
            eq1_raw = (request.POST.get(f'partida_{idx}_equipa1') or '').strip()
            eq2_raw = (request.POST.get(f'partida_{idx}_equipa2') or '').strip()
            data_jogo_raw = (request.POST.get(f'partida_{idx}_data_jogo') or '').strip()
            ativa = request.POST.get(f'partida_{idx}_ativa') == '1'

            if ativa or eq1_raw or eq2_raw or data_jogo_raw:
                partidas_data.append({
                    'index': idx,
                    'equipa1_id': eq1_raw,
                    'equipa2_id': eq2_raw,
                    'data_jogo': data_jogo_raw,
                })

        form_data = {
            'nome': nome,
            'jogo': jogo,
            'data_inicio': data_inicio,
            'data_fim': data_fim or '',
            'formato': formato,
        }

        jogos_validos = {'CS2', 'CS:GO'}
        formatos_validos = {'BO1', 'BO3', 'BO5'}

        if len(partidas_data) > 2:
            erro = "Só é possível adicionar até 2 partidas por torneio."
        elif not (3 <= len(nome) <= TORNEIO_NOME_MAX):
            erro = f"O nome do torneio deve ter entre 3 e {TORNEIO_NOME_MAX} caracteres."
        elif jogo not in jogos_validos:
            erro = "Seleciona um jogo válido."
        elif not data_inicio:
            erro = "A data de início é obrigatória."
        elif formato not in formatos_validos:
            erro = "Seleciona um formato válido (BO1, BO3 ou BO5)."
        else:
            try:
                dt_inicio = datetime.strptime(data_inicio, "%Y-%m-%d").date()
                dt_fim = datetime.strptime(data_fim, "%Y-%m-%d").date() if data_fim else None

                if dt_fim and dt_fim <= dt_inicio:
                    erro = "A data de fim tem de ser superior à data de início."
                else:
                    partidas_validas = []
                    inicio_dt = datetime.combine(dt_inicio, time.min)
                    fim_dt = datetime.combine(dt_fim, time.min) if dt_fim else None

                    for p in partidas_data:
                        if not p['equipa1_id'] or not p['equipa2_id'] or not p['data_jogo']:
                            erro = f"Preenche as duas equipas e a data da partida {p['index']}."
                            break

                        try:
                            eq1_id = int(p['equipa1_id'])
                            eq2_id = int(p['equipa2_id'])
                        except ValueError:
                            erro = f"Equipas inválidas na partida {p['index']}."
                            break

                        if eq1_id not in equipas_ids_validos or eq2_id not in equipas_ids_validos:
                            erro = f"Uma das equipas selecionadas na partida {p['index']} não existe."
                            break

                        if eq1_id == eq2_id:
                            erro = f"Na partida {p['index']}, as duas equipas têm de ser diferentes."
                            break

                        try:
                            if len(p['data_jogo']) == 10:
                                dt_jogo = datetime.combine(
                                    datetime.strptime(p['data_jogo'], "%Y-%m-%d").date(),
                                    time(15, 0)
                                )
                            else:
                                dt_jogo = datetime.strptime(p['data_jogo'], "%Y-%m-%dT%H:%M")
                        except ValueError:
                            erro = f"Data do jogo inválida na partida {p['index']}."
                            break

                        if not (dt_jogo > inicio_dt):
                            erro = f"A data da partida {p['index']} tem de ser superior à data de início do torneio."
                            break

                        if fim_dt is not None and not (dt_jogo < fim_dt):
                            erro = f"A data da partida {p['index']} tem de ser inferior à data de fim do torneio."
                            break

                        partidas_validas.append((eq1_id, eq2_id, dt_jogo))

                    if not erro:
                        with connection.cursor() as cursor:
                            cursor.execute(
                                "SELECT id FROM torneios WHERE LOWER(nome) = LOWER(%s)",
                                [nome]
                            )
                            if cursor.fetchone():
                                erro = "Já existe um torneio com esse nome."
                            else:
                                with transaction.atomic():
                                    cursor.execute(
                                        """
                                        INSERT INTO torneios (nome, jogo, data_inicio, data_fim, formato, estado)
                                        VALUES (%s, %s, %s, %s, %s, %s)
                                        """,
                                        [nome, jogo, dt_inicio, dt_fim, formato, estado]
                                    )
                                    torneio_id = cursor.lastrowid

                                    for eq1_id, eq2_id, dt_jogo in partidas_validas:
                                        cursor.execute(
                                            """
                                            INSERT INTO partidas_torneio (
                                                torneio_id, equipa1_id, equipa2_id, vencedor_id,
                                                data_jogo, fase, formato, estado,
                                                mapas_equipa1, mapas_equipa2
                                            )
                                            VALUES (%s, %s, %s, NULL, %s, %s, %s, %s, 0, 0)
                                            """,
                                            [
                                                torneio_id,
                                                eq1_id,
                                                eq2_id,
                                                dt_jogo,
                                                'meia final',
                                                formato,
                                                'Agendada',
                                            ]
                                        )

                                return redirect('torneios')
            except ValueError:
                erro = "Formato de data inválido."

    # Preparar estrutura fixa de 2 slots para o template
    partidas_slots = []
    mapa_enviadas = {item['index']: item for item in partidas_data}
    for idx in (1, 2):
        item = mapa_enviadas.get(idx)
        partidas_slots.append({
            'index': idx,
            'ativa': bool(item),
            'equipa1_id': item['equipa1_id'] if item else '',
            'equipa2_id': item['equipa2_id'] if item else '',
            'data_jogo': item['data_jogo'] if item else '',
        })

    return render(request, 'core/criar_torneio.html', {
        'error': erro,
        'form_data': form_data,
        'equipas': equipas,
        'partidas_slots': partidas_slots,
        'equipa_utilizador_id': get_equipa_utilizador_id(request),
        'is_admin': True,
    })

def detalhe_torneio_view(request, torneio_id):
    torneio = get_object_or_404(Torneio, pk=torneio_id)
    partidas_raw = PartidaTorneio.objects.filter(torneio=torneio).select_related('equipa1', 'equipa2', 'vencedor').order_by('data_jogo')
    
    partidas_concluidas = []
    partidas_agendadas = []
    
    for p in partidas_raw:
        mapas_detalhes = []
        if p.estado == 'Concluida':
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT pm.id, pm.numero_mapa, m.nome as mapa_nome, pm.rondas_equipa1, pm.rondas_equipa2, pm.vencedor_id
                    FROM partida_mapa pm
                    JOIN mapas m ON pm.mapa_id = m.id
                    WHERE pm.partida_id = %s
                    ORDER BY pm.numero_mapa
                """, [p.id])
                mapas_rows = cursor.fetchall()
                
                for m_row in mapas_rows:
                    mapa_id, num_mapa, mapa_nome, r_eq1, r_eq2, vencedor_mapa_id = m_row
                    
                    cursor.execute("""
                        SELECT j.nickname, ej.kills, ej.deaths, ej.assists, ej.mvps, ej.dano_total,
                               (COALESCE(ej.kills, 0) + COALESCE(ej.assists, 0)) / GREATEST(COALESCE(ej.deaths, 1), 1) AS kda,
                               je.equipa_id
                        FROM estatisticas_jogador ej
                        JOIN jogadores j ON ej.jogador_id = j.id
                        LEFT JOIN jogador_equipa je ON j.id = je.jogador_id
                        WHERE ej.partida_mapa_id = %s
                        ORDER BY kda DESC
                    """, [mapa_id])
                    
                    estats_rows = cursor.fetchall()
                    jogadores_estats = []
                    for e_row in estats_rows:
                        nickname, kills, deaths, assists, mvps, dano_total, kda, eq_id = e_row
                        jogadores_estats.append({
                            'nickname': nickname,
                            'kills': kills,
                            'deaths': deaths,
                            'assists': assists,
                            'mvps': mvps,
                            'dano_total': dano_total,
                            'kda': float(kda) if kda is not None else 0.0,
                            'equipa_id': eq_id
                        })
                    
                    mapas_detalhes.append({
                        'id': mapa_id,
                        'numero_mapa': num_mapa,
                        'nome': mapa_nome,
                        'rondas_equipa1': r_eq1,
                        'rondas_equipa2': r_eq2,
                        'vencedor_id': vencedor_mapa_id,
                        'jogadores': jogadores_estats
                    })
        
        item = {
            'partida': p,
            'mapas': mapas_detalhes
        }
        
        if p.estado == 'Concluida':
            partidas_concluidas.append(item)
        else:
            partidas_agendadas.append(item)

    inscricoes = torneio.inscricoes_torneio_set.all() if hasattr(torneio, 'inscricoes_torneio_set') else []

    context = {
        'torneio': torneio,
        'partidas_concluidas': partidas_concluidas,
        'partidas_agendadas': partidas_agendadas,
        'inscricoes': inscricoes,
        'equipa_utilizador_id': get_equipa_utilizador_id(request),
    }
    return render(request, 'core/detalhe_torneio.html', context)

def jogos_view(request):
    partidas = PartidaTorneio.objects.select_related(
        'torneio', 'equipa1', 'equipa2', 'vencedor'
    ).all().order_by('-data_jogo')
    
    partidas_com_detalhes = []
    for p in partidas:
        mapas_detalhes = []
        if p.estado == 'Concluida':
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT pm.id, pm.numero_mapa, m.nome as mapa_nome, pm.rondas_equipa1, pm.rondas_equipa2, pm.vencedor_id
                    FROM partida_mapa pm
                    JOIN mapas m ON pm.mapa_id = m.id
                    WHERE pm.partida_id = %s
                    ORDER BY pm.numero_mapa
                """, [p.id])
                mapas_rows = cursor.fetchall()
                
                for m_row in mapas_rows:
                    mapa_id, num_mapa, mapa_nome, r_eq1, r_eq2, vencedor_mapa_id = m_row
                    
                    cursor.execute("""
                        SELECT j.nickname, ej.kills, ej.deaths, ej.assists, ej.mvps, ej.dano_total,
                               (COALESCE(ej.kills, 0) + COALESCE(ej.assists, 0)) / GREATEST(COALESCE(ej.deaths, 1), 1) AS kda,
                               je.equipa_id
                        FROM estatisticas_jogador ej
                        JOIN jogadores j ON ej.jogador_id = j.id
                        LEFT JOIN jogador_equipa je ON j.id = je.jogador_id
                        WHERE ej.partida_mapa_id = %s
                        ORDER BY kda DESC
                    """, [mapa_id])
                    
                    estats_rows = cursor.fetchall()
                    jogadores_estats = []
                    for e_row in estats_rows:
                        nickname, kills, deaths, assists, mvps, dano_total, kda, eq_id = e_row
                        jogadores_estats.append({
                            'nickname': nickname,
                            'kills': kills,
                            'deaths': deaths,
                            'assists': assists,
                            'mvps': mvps,
                            'dano_total': dano_total,
                            'kda': float(kda) if kda is not None else 0.0,
                            'equipa_id': eq_id
                        })
                    
                    mapas_detalhes.append({
                        'id': mapa_id,
                        'numero_mapa': num_mapa,
                        'nome': mapa_nome,
                        'rondas_equipa1': r_eq1,
                        'rondas_equipa2': r_eq2,
                        'vencedor_id': vencedor_mapa_id,
                        'jogadores': jogadores_estats
                    })
        
        partidas_com_detalhes.append({
            'partida': p,
            'mapas': mapas_detalhes
        })

    context = {
        'partidas_com_detalhes': partidas_com_detalhes,
        'equipa_utilizador_id': get_equipa_utilizador_id(request),
    }
    return render(request, 'core/jogos.html', context)

def perfil_view(request):
    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return redirect('login')

    erro = None
    sucesso = None

    with connection.cursor() as cursor:
        cursor.execute("SELECT id, nickname FROM utilizadores WHERE id = %s", [utilizador_id])
        user_row = cursor.fetchone()
        if not user_row:
            return redirect('login')

        current_nickname = user_row[1]

        cursor.execute(
            "SELECT id, nickname, pais FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1",
            [current_nickname]
        )
        jogador_row = cursor.fetchone()

    if request.method == 'POST':
        novo_nickname = (request.POST.get('nickname') or '').strip()
        novo_pais = (request.POST.get('country') or '').strip() or None

        # Finding 4.3 — mesmas regras do registo + limite da coluna pais
        erro = _validar_nickname(novo_nickname)
        if not erro and novo_pais and len(novo_pais) > PAIS_MAX:
            erro = "País inválido."
        if not erro:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM utilizadores WHERE LOWER(nickname) = LOWER(%s) AND id != %s",
                    [novo_nickname, utilizador_id]
                )
                existe_utilizador = cursor.fetchone()

                if jogador_row:
                    cursor.execute(
                        "SELECT id FROM jogadores WHERE LOWER(nickname) = LOWER(%s) AND id != %s",
                        [novo_nickname, jogador_row[0]]
                    )
                else:
                    cursor.execute(
                        "SELECT id FROM jogadores WHERE LOWER(nickname) = LOWER(%s)",
                        [novo_nickname]
                    )
                existe_jogador = cursor.fetchone()

                if existe_utilizador or existe_jogador:
                    erro = "Esse nickname já está a ser utilizado por outro jogador."
                else:
                    with transaction.atomic():
                        cursor.execute(
                            "UPDATE utilizadores SET nickname = %s WHERE id = %s",
                            [novo_nickname, utilizador_id]
                        )
                        if jogador_row:
                            cursor.execute(
                                "UPDATE jogadores SET nickname = %s, pais = %s WHERE id = %s",
                                [novo_nickname, novo_pais, jogador_row[0]]
                            )
                        else:
                            cursor.execute(
                                "INSERT INTO jogadores (nickname, pais) VALUES (%s, %s)",
                                [novo_nickname, novo_pais]
                            )

                    request.session['utilizador_nickname'] = novo_nickname
                    current_nickname = novo_nickname
                    sucesso = "Alterações guardadas com sucesso."

    jogador = {'nickname': current_nickname, 'pais': ''}
    equipa = None
    stats = {
        'partidas_jogadas': 0,
        'taxa_vitoria': '--',
        'kd_medio': '0',
        'torneios_disputados': 0,
    }

    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT id, nickname, pais FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1",
            [current_nickname]
        )
        j_row = cursor.fetchone()

        if j_row:
            jogador_id = j_row[0]
            jogador = {
                'id': jogador_id,
                'nickname': j_row[1],
                'pais': j_row[2] or '',
            }

            cursor.execute("""
                SELECT eq.id, eq.nome, eq.tag, eq.pais
                FROM equipas eq
                JOIN jogador_equipa je ON eq.id = je.equipa_id
                WHERE je.jogador_id = %s
                LIMIT 1
            """, [jogador_id])
            eq_row = cursor.fetchone()
            if eq_row:
                equipa = {
                    'id': eq_row[0],
                    'nome': eq_row[1],
                    'tag': eq_row[2],
                    'pais': eq_row[3],
                }

            cursor.execute("""
                SELECT
                    COUNT(DISTINCT pt.id) AS partidas_jogadas,
                    COUNT(DISTINCT CASE WHEN pt.vencedor_id IS NOT NULL AND pt.vencedor_id = je.equipa_id THEN pt.id END) AS vitorias,
                    COUNT(DISTINCT pt.torneio_id) AS torneios_disputados
                FROM estatisticas_jogador ej
                JOIN partida_mapa pm ON ej.partida_mapa_id = pm.id
                JOIN partidas_torneio pt ON pm.partida_id = pt.id
                LEFT JOIN jogador_equipa je ON ej.jogador_id = je.jogador_id
                WHERE ej.jogador_id = %s AND pt.estado = 'Concluida'
            """, [jogador_id])
            partidas_row = cursor.fetchone()

            if partidas_row and partidas_row[0] > 0:
                partidas_jogadas = partidas_row[0]
                vitorias = partidas_row[1] or 0
                torneios_disputados = partidas_row[2] or 0
                taxa_vitoria = f"{round((vitorias / partidas_jogadas) * 100)}%"

                stats['partidas_jogadas'] = partidas_jogadas
                stats['taxa_vitoria'] = taxa_vitoria
                stats['torneios_disputados'] = torneios_disputados

            cursor.execute("""
                SELECT COALESCE(SUM(kills), 0), COALESCE(SUM(deaths), 0), COUNT(id)
                FROM estatisticas_jogador
                WHERE jogador_id = %s
            """, [jogador_id])
            kd_row = cursor.fetchone()
            if kd_row and kd_row[2] > 0:
                total_kills, total_deaths = kd_row[0], kd_row[1]
                kd_val = total_kills / max(total_deaths, 1)
                stats['kd_medio'] = f"{kd_val:.2f}"

    return render(request, 'core/perfil.html', {
        'jogador': jogador,
        'equipa': equipa,
        'stats': stats,
        'error': erro,
        'success': sucesso,
        'equipa_utilizador_id': equipa['id'] if equipa else get_equipa_utilizador_id(request),
    })

def criar_equipa_view(request):
    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return redirect('login')

    erro = None
    form_data = {}

    with connection.cursor() as cursor:
        cursor.execute("SELECT nickname FROM utilizadores WHERE id = %s", [utilizador_id])
        user_row = cursor.fetchone()
        if not user_row:
            return redirect('login')

        nickname = user_row[0]

        cursor.execute(
            "SELECT id, nickname, pais FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1",
            [nickname]
        )
        jogador_row = cursor.fetchone()

        if not jogador_row:
            cursor.execute("INSERT INTO jogadores (nickname, pais) VALUES (%s, NULL)", [nickname])
            jogador_id = cursor.lastrowid
            jogador = {'id': jogador_id, 'nickname': nickname, 'pais': None}
        else:
            jogador_id = jogador_row[0]
            jogador = {'id': jogador_row[0], 'nickname': jogador_row[1], 'pais': jogador_row[2]}

        cursor.execute("SELECT equipa_id FROM jogador_equipa WHERE jogador_id = %s LIMIT 1", [jogador_id])
        if cursor.fetchone():
            return redirect('perfil')

    if request.method == 'POST':
        nome = (request.POST.get('nome') or '').strip()
        tag = (request.POST.get('tag') or '').strip().upper()
        pais = (request.POST.get('pais') or '').strip() or None
        funcao = (request.POST.get('funcao') or 'IGL').strip()

        funcoes_validas = {'IGL', 'AWPer', 'Entry Fragger', 'Lurker', 'Support', 'Coach'}
        if funcao not in funcoes_validas:
            funcao = 'Lurker'

        form_data = {
            'nome': nome,
            'tag': tag,
            'pais': pais or '',
            'funcao': funcao,
        }

        if not (3 <= len(nome) <= EQUIPA_NOME_MAX):
            erro = f"O nome da equipa deve ter entre 3 e {EQUIPA_NOME_MAX} caracteres."
        elif len(tag) != 3:
            erro = "A tag da equipa deve ter exatamente 3 caracteres."
        elif pais and len(pais) > PAIS_MAX:
            erro = "País inválido."
        else:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM equipas WHERE LOWER(nome) = LOWER(%s) OR LOWER(tag) = LOWER(%s)",
                    [nome, tag]
                )
                if cursor.fetchone():
                    erro = "Já existe uma equipa com esse nome ou tag."
                else:
                    with transaction.atomic():
                        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
                        try:
                            cursor.execute(
                                """
                                INSERT INTO equipas (nome, tag, pais, vitorias, derrotas, criador_id)
                                VALUES (%s, %s, %s, 0, 0, %s)
                                """,
                                [nome, tag, pais, jogador_id]
                            )
                            equipa_id = cursor.lastrowid

                            cursor.execute(
                                """
                                INSERT INTO jogador_equipa (jogador_id, equipa_id, funcao, data_entrada)
                                VALUES (%s, %s, %s, %s)
                                """,
                                [jogador_id, equipa_id, funcao, date.today()]
                            )
                        finally:
                            cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

                    return redirect('perfil')

    return render(request, 'core/criar_equipa.html', {
        'jogador': jogador,
        'error': erro,
        'form_data': form_data,
        'equipa_utilizador_id': get_equipa_utilizador_id(request),
    })

def gestao_equipa_view(request):
    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return redirect('login')

    with connection.cursor() as cursor:
        cursor.execute("SELECT nickname FROM utilizadores WHERE id = %s", [utilizador_id])
        user_row = cursor.fetchone()
        if not user_row:
            return redirect('login')

        nickname = user_row[0]

        cursor.execute(
            "SELECT id FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1",
            [nickname]
        )
        jogador_row = cursor.fetchone()
        if not jogador_row:
            return redirect('perfil')

        jogador_id = jogador_row[0]

        cursor.execute("""
            SELECT eq.id, eq.nome, eq.tag, eq.pais, eq.vitorias, eq.derrotas, eq.criador_id
            FROM equipas eq
            JOIN jogador_equipa je ON eq.id = je.equipa_id
            WHERE je.jogador_id = %s
            LIMIT 1
        """, [jogador_id])
        eq_row = cursor.fetchone()

        if not eq_row:
            return redirect('perfil')

        equipa = {
            'id': eq_row[0],
            'nome': eq_row[1],
            'tag': eq_row[2],
            'pais': eq_row[3] or '',
            'vitorias': eq_row[4],
            'derrotas': eq_row[5],
            'criador_id': eq_row[6],
        }

        cursor.execute("""
            SELECT je.id, je.jogador_id, j.nickname, je.funcao, je.data_entrada
            FROM jogador_equipa je
            JOIN jogadores j ON je.jogador_id = j.id
            WHERE je.equipa_id = %s
            ORDER BY (je.jogador_id = %s) DESC, je.data_entrada ASC
        """, [equipa['id'], equipa['criador_id']])
        membros = [
            {
                'id': r[0],
                'jogador_id': r[1],
                'jogador': {'nickname': r[2]},
                'funcao': r[3],
                'data_entrada': r[4],
            }
            for r in cursor.fetchall()
        ]

        cursor.execute("""
            SELECT COUNT(DISTINCT torneio_id)
            FROM inscricoes_torneio
            WHERE equipa_id = %s
        """, [equipa['id']])
        torneios_disputados = cursor.fetchone()[0] or 0

    erro = request.session.pop('gestao_erro', None)
    sucesso = request.session.pop('gestao_sucesso', None)

    return render(request, 'core/gestao_equipa.html', {
        'equipa': equipa,
        'membros': membros,
        'torneios_disputados': torneios_disputados,
        'jogador_atual_id': jogador_id,
        'error': erro,
        'success': sucesso,
        'equipa_utilizador_id': equipa['id'],
    })


def convidar_jogador_view(request):
    if request.method != 'POST':
        return redirect('gestao_equipa')

    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return redirect('login')

    nickname_convidado = (request.POST.get('nickname') or '').strip()

    with connection.cursor() as cursor:
        cursor.execute("SELECT nickname FROM utilizadores WHERE id = %s", [utilizador_id])
        user_row = cursor.fetchone()
        if not user_row:
            return redirect('login')

        cursor.execute("SELECT id FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1", [user_row[0]])
        remetente_row = cursor.fetchone()
        if not remetente_row:
            return redirect('perfil')
        remetente_id = remetente_row[0]

        cursor.execute("SELECT id FROM equipas WHERE criador_id = %s LIMIT 1", [remetente_id])
        eq_row = cursor.fetchone()
        if not eq_row:
            request.session['gestao_erro'] = "Apenas o capitão pode enviar convites."
            return redirect('gestao_equipa')
        equipa_id = eq_row[0]

        cursor.execute("SELECT COUNT(*) FROM jogador_equipa WHERE equipa_id = %s", [equipa_id])
        if cursor.fetchone()[0] >= 5:
            request.session['gestao_erro'] = "A equipa já atingiu o limite máximo de 5 jogadores."
            return redirect('gestao_equipa')

        cursor.execute("SELECT id, nickname FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1", [nickname_convidado])
        dest_row = cursor.fetchone()
        if not dest_row:
            request.session['gestao_erro'] = f"O jogador '{nickname_convidado}' não foi encontrado."
            return redirect('gestao_equipa')
        destinatario_id = dest_row[0]

        cursor.execute("SELECT id FROM jogador_equipa WHERE jogador_id = %s LIMIT 1", [destinatario_id])
        if cursor.fetchone():
            request.session['gestao_erro'] = "Esse jogador já pertence a uma equipa."
            return redirect('gestao_equipa')

        cursor.execute(
            "SELECT id FROM convites_equipa WHERE equipa_id = %s AND destinatario_id = %s AND tipo = 0 LIMIT 1",
            [equipa_id, destinatario_id]
        )
        if cursor.fetchone():
            request.session['gestao_erro'] = "Já existe um convite pendente para esse jogador."
            return redirect('gestao_equipa')

        cursor.execute("""
            INSERT INTO convites_equipa (equipa_id, remetente_id, destinatario_id, tipo)
            VALUES (%s, %s, %s, 0)
        """, [equipa_id, remetente_id, destinatario_id])

    request.session['gestao_sucesso'] = f"Convite enviado para {dest_row[1]}."
    return redirect('gestao_equipa')


def atualizar_equipa_view(request):
    if request.method != 'POST':
        return redirect('gestao_equipa')

    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return redirect('login')

    nome = (request.POST.get('nome') or '').strip()
    tag = (request.POST.get('tag') or '').strip().upper()
    pais = (request.POST.get('pais') or '').strip() or None

    with connection.cursor() as cursor:
        cursor.execute("SELECT nickname FROM utilizadores WHERE id = %s", [utilizador_id])
        user_row = cursor.fetchone()
        if not user_row:
            return redirect('login')

        cursor.execute("SELECT id FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1", [user_row[0]])
        jogador_row = cursor.fetchone()
        if not jogador_row:
            return redirect('perfil')

        cursor.execute("SELECT id FROM equipas WHERE criador_id = %s LIMIT 1", [jogador_row[0]])
        eq_row = cursor.fetchone()
        if not eq_row:
            request.session['gestao_erro'] = "Apenas o capitão pode editar os dados da equipa."
            return redirect('gestao_equipa')
        equipa_id = eq_row[0]

        if not (3 <= len(nome) <= EQUIPA_NOME_MAX) or len(tag) != 3:
            request.session['gestao_erro'] = f"O nome deve ter entre 3 e {EQUIPA_NOME_MAX} caracteres e a tag deve ter exatamente 3 caracteres."
            return redirect('gestao_equipa')

        if pais and len(pais) > PAIS_MAX:
            request.session['gestao_erro'] = "País inválido."
            return redirect('gestao_equipa')

        cursor.execute(
            "SELECT id FROM equipas WHERE (LOWER(nome) = LOWER(%s) OR LOWER(tag) = LOWER(%s)) AND id != %s",
            [nome, tag, equipa_id]
        )
        if cursor.fetchone():
            request.session['gestao_erro'] = "Já existe outra equipa com esse nome ou tag."
            return redirect('gestao_equipa')

        cursor.execute(
            "UPDATE equipas SET nome = %s, tag = %s, pais = %s WHERE id = %s",
            [nome, tag, pais, equipa_id]
        )

    request.session['gestao_sucesso'] = "Dados da equipa atualizados com sucesso."
    return redirect('gestao_equipa')

def alterar_funcao_membro_view(request, membro_id):
    if request.method != 'POST':
        return redirect('gestao_equipa')

    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return redirect('login')

    nova_funcao = (request.POST.get('funcao') or '').strip()
    funcoes_validas = {'IGL', 'AWPer', 'Entry Fragger', 'Lurker', 'Support'}

    if nova_funcao not in funcoes_validas:
        request.session['gestao_erro'] = "Função inválida."
        return redirect('gestao_equipa')

    with connection.cursor() as cursor:
        cursor.execute("SELECT nickname FROM utilizadores WHERE id = %s", [utilizador_id])
        user_row = cursor.fetchone()
        if not user_row:
            return redirect('login')

        cursor.execute("SELECT id FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1", [user_row[0]])
        jogador_row = cursor.fetchone()
        if not jogador_row:
            return redirect('perfil')
        capitao_id = jogador_row[0]

        cursor.execute("""
            SELECT je.id
            FROM jogador_equipa je
            JOIN equipas eq ON je.equipa_id = eq.id
            WHERE je.id = %s AND eq.criador_id = %s
        """, [membro_id, capitao_id])
        if cursor.fetchone():
            cursor.execute("UPDATE jogador_equipa SET funcao = %s WHERE id = %s", [nova_funcao, membro_id])
            request.session['gestao_sucesso'] = "Função atualizada com sucesso."
        else:
            request.session['gestao_erro'] = "Não tens permissão para alterar a função deste membro."

    return redirect('gestao_equipa')

def remover_membro_view(request, membro_id):
    if request.method != 'POST':
        return redirect('gestao_equipa')

    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return redirect('login')

    with connection.cursor() as cursor:
        cursor.execute("SELECT nickname FROM utilizadores WHERE id = %s", [utilizador_id])
        user_row = cursor.fetchone()
        if not user_row:
            return redirect('login')

        cursor.execute("SELECT id FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1", [user_row[0]])
        jogador_row = cursor.fetchone()
        if not jogador_row:
            return redirect('perfil')
        capitao_id = jogador_row[0]

        cursor.execute("""
            SELECT je.id
            FROM jogador_equipa je
            JOIN equipas eq ON je.equipa_id = eq.id
            WHERE je.id = %s AND eq.criador_id = %s AND je.jogador_id != %s
        """, [membro_id, capitao_id, capitao_id])
        if cursor.fetchone():
            cursor.execute("DELETE FROM jogador_equipa WHERE id = %s", [membro_id])
            request.session['gestao_sucesso'] = "Jogador removido do plantel."
        else:
            request.session['gestao_erro'] = "Não foi possível remover o jogador."

    return redirect('gestao_equipa')

def ver_equipa_view(request, equipa_id):
    equipa_obj = get_object_or_404(Equipa, pk=equipa_id)

    nickname_atual = request.session.get('utilizador_nickname')
    is_criador = False

    with connection.cursor() as cursor:
        # 1. Buscar dados da equipa e o criador_id diretamente por SQL
        cursor.execute("SELECT id, nome, tag, pais, vitorias, derrotas, criador_id FROM equipas WHERE id = %s", [equipa_id])
        eq_row = cursor.fetchone()
        if not eq_row:
            return redirect('pagina_inicial')
        
        equipa = {
            'id': eq_row[0],
            'nome': eq_row[1],
            'tag': eq_row[2],
            'pais': eq_row[3] or '',
            'vitorias': eq_row[4],
            'derrotas': eq_row[5],
            'criador_id': eq_row[6],
        }
        criador_id_val = eq_row[6] # Este é o ID do jogador criador na tabela 'jogadores'

        # 2. Encontrar o ID do jogador logado com base no nickname da sessão
        if nickname_atual:
            cursor.execute("SELECT id FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1", [nickname_atual])
            j_row = cursor.fetchone()
            if j_row:
                jogador_atual_id = j_row[0]
                # Comparar o ID do jogador logado com o criador_id da equipa
                if criador_id_val and int(criador_id_val) == int(jogador_atual_id):
                    is_criador = True
            else:
                jogador_atual_id = None
        else:
            jogador_atual_id = None

        # 3. Buscar membros atuais do plantel
        cursor.execute("""
            SELECT je.id, je.jogador_id, j.nickname, je.funcao, je.data_entrada
            FROM jogador_equipa je
            JOIN jogadores j ON je.jogador_id = j.id
            WHERE je.equipa_id = %s
            ORDER BY (je.jogador_id = %s) DESC, je.data_entrada ASC
        """, [equipa['id'], equipa['criador_id']])
        membros = [
            {
                'id': r[0],
                'jogador_id': r[1],
                'jogador': {'nickname': r[2]},
                'funcao': r[3],
                'data_entrada': r[4],
            }
            for r in cursor.fetchall()
        ]

        # 4. Contar torneios disputados
        cursor.execute("""
            SELECT COUNT(DISTINCT torneio_id)
            FROM inscricoes_torneio
            WHERE equipa_id = %s
        """, [equipa['id']])
        torneios_disputados = cursor.fetchone()[0] or 0

    # 5. Próximos jogos agendados
    proximos_jogos = PartidaTorneio.objects.filter(
        (models.Q(equipa1=equipa_obj) | models.Q(equipa2=equipa_obj)),
        estado='Agendada'
    ).select_related('torneio', 'equipa1', 'equipa2').order_by('data_jogo')[:3]

    return render(request, 'core/ver_equipa.html', {
        'equipa': equipa,
        'membros': membros,
        'torneios_disputados': torneios_disputados,
        'proximos_jogos': proximos_jogos,
        'equipa_utilizador_id': get_equipa_utilizador_id(request),
        'is_criador': is_criador,
    })

def minha_equipa_view(request):
    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return redirect('login')
    
    equipa_id = get_equipa_utilizador_id(request)
    if equipa_id:
        return redirect('ver_equipa', equipa_id=equipa_id)
    else:
        return redirect('criar_equipa')

def notificacoes_view(request):
    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return redirect('login')

    with connection.cursor() as cursor:
        cursor.execute("SELECT nickname FROM utilizadores WHERE id = %s", [utilizador_id])
        user_row = cursor.fetchone()
        if not user_row:
            return redirect('login')

        cursor.execute("SELECT id FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1", [user_row[0]])
        jogador_row = cursor.fetchone()
        if not jogador_row:
            return redirect('perfil')
        jogador_id = jogador_row[0]

        # Buscar convites/pedidos onde o utilizador logado é o destinatário
        cursor.execute("""
            SELECT c.id, c.equipa_id, eq.nome AS equipa_nome, c.remetente_id, r.nickname AS remetente_nickname, c.tipo
            FROM convites_equipa c
            JOIN equipas eq ON c.equipa_id = eq.id
            JOIN jogadores r ON c.remetente_id = r.id
            WHERE c.destinatario_id = %s
        """, [jogador_id])
        
        notificacoes_rows = cursor.fetchall()
        notificacoes = [
            {
                'id': r[0],
                'equipa_id': r[1],
                'equipa_nome': r[2],
                'remetente_id': r[3],
                'remetente_nickname': r[4],
                'tipo': r[5], # 0 = Convite para equipa, 1 = Pedido de adesão
            }
            for r in notificacoes_rows
        ]

    erro = request.session.pop('notif_erro', None)
    sucesso = request.session.pop('notif_sucesso', None)

    return render(request, 'core/notificacoes.html', {
        'notificacoes': notificacoes,
        'equipa_utilizador_id': get_equipa_utilizador_id(request),
        'error': erro,
        'success': sucesso,
    })

def responder_notificacao_view(request, notif_id, acao):
    if request.method != 'POST':
        return redirect('notificacoes')

    utilizador_id = request.session.get('utilizador_id')
    if not utilizador_id:
        return redirect('login')

    with connection.cursor() as cursor:
        cursor.execute("SELECT nickname FROM utilizadores WHERE id = %s", [utilizador_id])
        user_row = cursor.fetchone()
        if not user_row:
            return redirect('login')

        cursor.execute("SELECT id FROM jogadores WHERE LOWER(nickname) = LOWER(%s) LIMIT 1", [user_row[0]])
        jogador_row = cursor.fetchone()
        if not jogador_row:
            return redirect('perfil')
        jogador_id = jogador_row[0]

        # Obter o convite/notificação
        cursor.execute("""
            SELECT id, equipa_id, remetente_id, destinatario_id, tipo
            FROM convites_equipa
            WHERE id = %s AND destinatario_id = %s
        """, [notif_id, jogador_id])
        notif = cursor.fetchone()

        if not notif:
            request.session['notif_erro'] = "Notificação não encontrada ou sem permissão."
            return redirect('notificacoes')

        _, equipa_id, remetente_id, destinatario_id, tipo = notif

        if acao == 'aceitar':
            # Se tipo == 0 (convite): o destinatário (jogador atual) entra na equipa.
            # Se tipo == 1 (pedido de adesão): o remetente entra na equipa.
            alvo_id = jogador_id if tipo == 0 else remetente_id

            # Verificar se o alvo já tem equipa
            cursor.execute("SELECT id FROM jogador_equipa WHERE jogador_id = %s LIMIT 1", [alvo_id])
            if cursor.fetchone():
                request.session['notif_erro'] = "O jogador já pertence a uma equipa."
                cursor.execute("DELETE FROM convites_equipa WHERE id = %s", [notif_id])
                return redirect('notificacoes')

            # Verificar limite de 5 membros na equipa
            cursor.execute("SELECT COUNT(*) FROM jogador_equipa WHERE equipa_id = %s", [equipa_id])
            if cursor.fetchone()[0] >= 5:
                request.session['notif_erro'] = "A equipa já atingiu o limite máximo de 5 jogadores."
                cursor.execute("DELETE FROM convites_equipa WHERE id = %s", [notif_id])
                return redirect('notificacoes')

            with transaction.atomic():
                cursor.execute("""
                    INSERT INTO jogador_equipa (jogador_id, equipa_id, funcao, data_entrada)
                    VALUES (%s, %s, 'Support', CURDATE())
                """, [alvo_id, equipa_id])
                cursor.execute("DELETE FROM convites_equipa WHERE id = %s", [notif_id])
            
            request.session['notif_sucesso'] = "Convite/Pedido aceite com sucesso!"

        elif acao == 'recusar':
            cursor.execute("DELETE FROM convites_equipa WHERE id = %s", [notif_id])
            request.session['notif_sucesso'] = "Notificação eliminada."

    return redirect('notificacoes')