"""
Aqui serão dispostas todas as constantes que seram utilizadas para funcionamento do jogo
desde proporções até quantidade ou intensidades, ou IDs de cores, enfim tudo o que a gente quer que seja
por padrão uma quantidade x, a gente põe aqui e importa para os outros arquivos principalemente o de player.py
e de inimigos.py.
"""
# Proporções de tela e FPS do game
ESCALA = 1
LARGURA = 480
ALTURA = 270
FPS = 60
#

# Mapa / salas
LARGURA_SALA_LATERAL = LARGURA * 3  # salas de teste com 3 telas de largura
ALTURA_CHAO = 20  # espessura do chão das salas
# distância (px) da borda onde o player aparece ao entrar numa sala
MARGEM_ENTRADA = 16
ESPESSURA_PAREDE = 16  # espessura das paredes e tetos das salas
ALTURA_PORTA = 60  # altura da passagem nas paredes laterais com saída
#

# Cor do player e da tela de fundo.
COR_FUNDO = (20, 25, 35)
COR_PLAYER = (0, 200, 255)
COR_CHAO = (60, 80, 110)
COR_PLATAFORMA = (90, 130, 160)
#

# Física do game
GRAVIDADE = 900
VEL_PULO = -325
VEL_MAX_QUEDA = 500
TEMPO_DESCER = 0.2
VEL_DESCER = 75

# cor do menu do jogo
COR_TITULO = (230, 230, 255)
COR_TEXTO = (150, 160, 180)
COR_SELECIONADO = (255, 210, 80)

# Colecionáveis
TAM_COLETAVEL = 8          # tamanho (px) do quadradinho do item (moeda)
COR_SUCATA = (255, 200, 60)  # cor amarela para a moeda
VALOR_SUCATA = 1           # quanto cada sucata (moeda) vale

# HUD (interface)
COR_HUD_TEXTO = (220, 235, 245)  # cor do texto (branco azulado)
# tamanho da letra (o canvas é pequeno: 480x270)
TAM_FONTE_HUD = 14
MARGEM_HUD = 6                   # distância (px) entre o HUD e a borda da tela

# Texto flutuante (aparece ao coletar um item)
TEMPO_TEXTO = 3   # quanto tempo (segundos) o texto fica na tela
VEL_TEXTO = 40      # quão rápido ele sobe (px por segundo)

# Mensagens que aparecem ao coletar itens (o "+valor" é colocado na frente pelo código)
MSG_SUCATA = "Sucata coletada"

# Inimigos (valores base)
COR_INIMIGO = (220, 60, 60)  # inimigo de cor vermelha
VEL_INIMIGO = 65  # velocidade do inimigo
