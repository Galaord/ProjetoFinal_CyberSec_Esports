from django.urls import path
from . import views

urlpatterns = [
    path('', views.pagina_inicial, name='pagina_inicial'),
    path('jogos/', views.jogos_view, name='jogos'),
    path('comunidade/', views.comunidade, name='comunidade'),
    path('login/', views.login_view, name='login'),
    path('registo/', views.registo_view, name='registo'),
    path('logout/', views.logout_view, name='logout'),
    path('torneios/', views.torneios, name='torneios'),
    path('torneios/criar/', views.criar_torneio_view, name='criar_torneio'),
    path('torneios/<int:torneio_id>/', views.detalhe_torneio_view, name='detalhe_torneio'),
    path('perfil/', views.perfil_view, name='perfil'),
    path('gestao-equipa/', views.gestao_equipa_view, name='gestao_equipa'),
    path('gestao-equipa/convidar/', views.convidar_jogador_view, name='convidar_jogador'),
    path('gestao-equipa/atualizar/', views.atualizar_equipa_view, name='atualizar_equipa'),
    path('gestao-equipa/alterar-funcao/<int:membro_id>/', views.alterar_funcao_membro_view, name='alterar_funcao_membro'),
    path('gestao-equipa/remover/<int:membro_id>/', views.remover_membro_view, name='remover_membro'),
    path('equipa/<int:equipa_id>/', views.ver_equipa_view, name='ver_equipa'),
    path('criar-equipa/', views.criar_equipa_view, name='criar_equipa'),
    path('equipa/minha/', views.minha_equipa_view, name='minha_equipa'),
    path('notificacoes/', views.notificacoes_view, name='notificacoes'),
    path('notificacoes/<int:notif_id>/<str:acao>/', views.responder_notificacao_view, name='responder_notificacao'),
]