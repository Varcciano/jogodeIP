import pygame as pg
from settings import (LARGURA, ALTURA, COR_CHAO, COR_PLATAFORMA,
                      LARGURA_SALA_LATERAL, MARGEM_ENTRADA, ALTURA_CHAO,
                      ESPESSURA_PAREDE, ALTURA_PORTA)
from inimigos import Patrulheiro, Atirador

P = ESPESSURA_PAREDE  # apelido curto, usado muito nos layouts abaixo


# Classe base de todas as salas do mapa.
# Cada sala tem a sua largura e altura (podem ser maiores que a tela, e aí a
# câmera rola), seus sólidos, plataformas, inimigos e as saídas para outras salas.
class Sala:
    def __init__(self, largura, solidos, plataformas, inimigos, saidas,
                 altura=ALTURA, entradas=None):
        self.largura = largura
        self.altura = altura
        self.solidos = solidos  # estruturas que não são possíveis de atravessar
        self.plataformas = plataformas  # atravessáveis de lado e por baixo
        self.inimigos = inimigos
        self.projeteis_inimigos = []  # util para inimigos atiradores futuramente
        # saidas: {"esquerda"/"direita"/"cima"/"baixo": nome_da_sala}
        # um lado que não está no dicionário é fechado.
        self.saidas = saidas
        # entradas: {lado: (x, y)} posição segura do player ao chegar por aquele lado.
        # obrigatória para "cima"/"baixo"; nas laterais, se faltar, usa o chão da borda.
        self.entradas = entradas or {}

        # os inimigos ficam presos dentro da largura da sala (e não da tela)
        for inimigo in self.inimigos:
            inimigo.largura_mapa = self.largura
            inimigo.altura_mapa = self.altura  # o laser do atirador usa a altura real da sala

    # limites horizontais do player nesta sala.
    # se o lado tem saída, o player pode passar da borda para atravessá-la.
    def limites_x(self):
        esq = -MARGEM_ENTRADA if "esquerda" in self.saidas else 0
        dir = self.largura + MARGEM_ENTRADA if "direita" in self.saidas else self.largura
        return esq, dir

    # retorna o lado da saída que o player cruzou ou None.
    # laterais e topo: quando o centro do player passa da borda da sala.
    # baixo: quando o player cai inteiro para fora da sala (pelo buraco).
    def saida_cruzada(self, rect):
        if "esquerda" in self.saidas and rect.centerx < 0:
            return "esquerda"
        if "direita" in self.saidas and rect.centerx > self.largura:
            return "direita"
        if "cima" in self.saidas and rect.centery < 0:
            return "cima"
        if "baixo" in self.saidas and rect.top > self.altura:
            return "baixo"
        return None

    # posição (x, y) do player ao entrar pelo lado indicado.
    def posicao_entrada(self, lado, larg_player, alt_player):
        if lado in self.entradas:
            return self.entradas[lado]
        y = self.altura - ALTURA_CHAO - alt_player  # em pé no chão da borda
        if lado == "esquerda":
            return MARGEM_ENTRADA, y
        return self.largura - MARGEM_ENTRADA - larg_player, y

    def draw(self, tela):
        for s in self.solidos:
            pg.draw.rect(tela, COR_CHAO, s)
        for p in self.plataformas:
            pg.draw.rect(tela, COR_PLATAFORMA, p)
        for inimigo in self.inimigos:
            inimigo.draw(tela)
        for proj in self.projeteis_inimigos:
            proj.draw(tela)

# Sala inicial (central): do tamanho da tela, com saídas para os dois lados.
class Level1(Sala):
    def __init__(self):
        super().__init__(
            largura=LARGURA,
            solidos=[pg.Rect(0, ALTURA - ALTURA_CHAO, LARGURA, ALTURA_CHAO)],
            plataformas=[  # plataformas so pra teste
                pg.Rect(50, 200, 75, 8),
                pg.Rect(150, 150, 75, 8),
                pg.Rect(250, 100, 75, 8),
                pg.Rect(250, 200, 75, 8),
                pg.Rect(360, 165, 75, 8),
            ],
            inimigos=[  # inimigos em cima das plataformas
                Patrulheiro(260, 170),
                Patrulheiro(275, 70),
                Patrulheiro(300, 220),
            ],
            saidas={"esquerda": "esquerda", "direita": "direita"},
        )


# ============================================================================
# SALA GRANDE DA ESQUERDA (1440 x 540)
# Porta para a sala inicial embaixo, à direita. Buraco no chão no meio da sala.
# No canto esquerdo, uma torre de plataformas em zigue-zague sobe até a
# abertura do teto (x 205..265).
# ============================================================================
class SalaEsquerda(Sala):
    def __init__(self):
        L, H = LARGURA_SALA_LATERAL, 2 * ALTURA
        chao = H - ALTURA_CHAO  # y do topo do chão (520)
        super().__init__(
            largura=L,
            altura=H,
            solidos=[
                pg.Rect(0, chao, 900, ALTURA_CHAO),  # chão (buraco em x 900..960)
                pg.Rect(960, chao, L - 960, ALTURA_CHAO),
                pg.Rect(0, 0, 205, P),  # teto (abertura em x 205..265)
                pg.Rect(265, 0, L - 265, P),
                pg.Rect(0, 0, P, chao),  # parede esquerda (fechada)
                pg.Rect(L - P, 0, P, chao - ALTURA_PORTA),  # parede direita com porta embaixo
                pg.Rect(1200, chao - 30, 40, 30),  # obstáculo baixo no chão
            ],
            plataformas=[
                # torre em zigue-zague (degraus de 46 px)
                pg.Rect(560, 474, 80, 8),
                pg.Rect(450, 428, 80, 8),
                pg.Rect(560, 382, 80, 8),
                pg.Rect(450, 336, 80, 8),
                pg.Rect(340, 290, 80, 8),
                pg.Rect(230, 244, 80, 8),
                pg.Rect(120, 198, 80, 8),
                pg.Rect(230, 152, 80, 8),
                pg.Rect(320, 106, 80, 8),
                pg.Rect(170, 60, 130, 8),  # plataforma logo abaixo da abertura do teto
                # plataforma solta à direita (onde fica um dos inimigos)
                pg.Rect(1000, 400, 200, 8),
            ],
            inimigos=[  # longe das entradas e fora da torre
                Patrulheiro(1050, chao - 30),  # no chão, entre o buraco e o obstáculo
                Atirador(1120, 370),  # na plataforma solta
            ],
            saidas={"direita": "inicial", "cima": "esquerda_cima",
                    "baixo": "esquerda_baixo"},
            entradas={
                "cima": (225, 25),  # em pé na plataforma sob a abertura
                "baixo": (840, chao - 35),  # no chão, à esquerda do buraco
            },
        )


# Sala acima da sala esquerda (960 x 270): só rolagem horizontal.
# A volta é pelo buraco no chão (x 300..360).
class SalaEsquerdaCima(Sala):
    def __init__(self):
        L, H = 2 * LARGURA, ALTURA
        chao = H - ALTURA_CHAO
        super().__init__(
            largura=L,
            altura=H,
            solidos=[
                pg.Rect(0, chao, 300, ALTURA_CHAO),  # chão (buraco em x 300..360)
                pg.Rect(360, chao, L - 360, ALTURA_CHAO),
                pg.Rect(0, 0, L, P),  # teto
                pg.Rect(0, 0, P, chao),  # paredes
                pg.Rect(L - P, 0, P, chao),
            ],
            plataformas=[
                pg.Rect(500, 205, 80, 8),
                pg.Rect(620, 160, 80, 8),
                pg.Rect(760, 205, 100, 8),
                pg.Rect(120, 200, 100, 8),
            ],
            inimigos=[
                Atirador(650, 130, alcance=260)
            ],
            saidas={"baixo": "esquerda"},
            entradas={"baixo": (400, chao - 35)},  # no chão, à direita do buraco
        )


# Sala abaixo da sala esquerda (480 x 540): só rolagem vertical.
# Chega-se pela abertura do teto (x 200..260) e volta-se subindo pelas
# plataformas alternadas em duas colunas.
class SalaEsquerdaBaixo(Sala):
    def __init__(self):
        L, H = LARGURA, 2 * ALTURA
        chao = H - ALTURA_CHAO
        A, B = 100, 260  # x das duas colunas de plataformas
        super().__init__(
            largura=L,
            altura=H,
            solidos=[
                pg.Rect(0, chao, L, ALTURA_CHAO),  # chão
                pg.Rect(0, 0, 200, P),  # teto (abertura em x 200..260)
                pg.Rect(260, 0, L - 260, P),
                pg.Rect(0, 0, P, chao),  # paredes
                pg.Rect(L - P, 0, P, chao),
            ],
            plataformas=[
                pg.Rect(B, 474, 100, 8),
                pg.Rect(A, 428, 120, 8),
                pg.Rect(B, 382, 100, 8),
                pg.Rect(A, 336, 120, 8),
                pg.Rect(B, 290, 100, 8),
                pg.Rect(A, 244, 120, 8),
                pg.Rect(B, 198, 100, 8),
                pg.Rect(A, 152, 120, 8),
                pg.Rect(B, 106, 100, 8),
                pg.Rect(170, 60, 120, 8),  # plataforma logo abaixo da abertura do teto
            ],
            inimigos=[],
            saidas={"cima": "esquerda"},
            entradas={"cima": (220, 25)},  # em pé na plataforma sob a abertura
        )


# ============================================================================
# SALA GRANDE DA DIREITA (1440 x 405)
# Porta para a sala inicial embaixo, à esquerda. Buraco no chão perto da porta.
# Subida em "escada" de plataformas largas e um pilar sólido que vai para a
# direita, até a abertura do teto no fim da sala (x 1240..1300).
# ============================================================================
class SalaDireita(Sala):
    def __init__(self):
        L, H = LARGURA_SALA_LATERAL, ALTURA + ALTURA // 2
        chao = H - ALTURA_CHAO  # y do topo do chão (385)
        super().__init__(
            largura=L,
            altura=H,
            solidos=[
                pg.Rect(0, chao, 380, ALTURA_CHAO),  # chão (buraco em x 380..450)
                pg.Rect(450, chao, L - 450, ALTURA_CHAO),
                pg.Rect(0, 0, 1240, P),  # teto (abertura em x 1240..1300)
                pg.Rect(1300, 0, L - 1300, P),
                pg.Rect(0, 0, P, chao - ALTURA_PORTA),  # parede esquerda com porta embaixo
                pg.Rect(L - P, 0, P, chao),  # parede direita (fechada)
                pg.Rect(900, 247, 80, chao - 247),  # pilar sólido (faz parte da subida)
            ],
            plataformas=[
                pg.Rect(560, 339, 140, 8),
                pg.Rect(740, 293, 120, 8),
                # (pilar sólido em y 247)
                pg.Rect(1020, 201, 100, 8),
                pg.Rect(1160, 155, 100, 8),
                pg.Rect(1060, 109, 80, 8),
                pg.Rect(1180, 60, 160, 8),  # plataforma logo abaixo da abertura do teto
            ],
            inimigos=[  # longe das entradas e da subida
                Patrulheiro(600, chao - 30),  # no chão, entre o buraco e o pilar
                Patrulheiro(1100, chao - 30),  # no chão, entre o pilar e a parede
                Atirador(1060, 171, cadencia=1.5),
            ],
            saidas={"esquerda": "inicial", "cima": "direita_cima",
                    "baixo": "direita_baixo"},
            entradas={
                "cima": (1260, 25),  # em pé na plataforma sob a abertura
                "baixo": (320, chao - 35),  # no chão, à esquerda do buraco
            },
        )


# Sala acima da sala direita (720 x 405): rolagem nos dois eixos.
# A volta é pelo buraco no chão (x 500..560).
class SalaDireitaCima(Sala):
    def __init__(self):
        L, H = LARGURA + LARGURA // 2, ALTURA + ALTURA // 2
        chao = H - ALTURA_CHAO
        super().__init__(
            largura=L,
            altura=H,
            solidos=[
                pg.Rect(0, chao, 500, ALTURA_CHAO),  # chão (buraco em x 500..560)
                pg.Rect(560, chao, L - 560, ALTURA_CHAO),
                pg.Rect(0, 0, L, P),  # teto
                pg.Rect(0, 0, P, chao),  # paredes
                pg.Rect(L - P, 0, P, chao),
            ],
            plataformas=[
                pg.Rect(300, 340, 100, 8),
                pg.Rect(170, 295, 100, 8),
                pg.Rect(40, 250, 100, 8),
                pg.Rect(170, 205, 100, 8),
                pg.Rect(320, 160, 120, 8),
                pg.Rect(500, 115, 120, 8),
            ],
            inimigos=[],
            saidas={"baixo": "direita"},
            entradas={"baixo": (440, chao - 35)},  # no chão, à esquerda do buraco
        )


# Sala abaixo da sala direita (960 x 270): só rolagem horizontal.
# Chega-se pela abertura do teto (x 600..660) e volta-se por uma escadinha.
class SalaDireitaBaixo(Sala):
    def __init__(self):
        L, H = 2 * LARGURA, ALTURA
        chao = H - ALTURA_CHAO
        super().__init__(
            largura=L,
            altura=H,
            solidos=[
                pg.Rect(0, chao, L, ALTURA_CHAO),  # chão
                pg.Rect(0, 0, 600, P),  # teto (abertura em x 600..660)
                pg.Rect(660, 0, L - 660, P),
                pg.Rect(0, 0, P, chao),  # paredes
                pg.Rect(L - P, 0, P, chao),
                pg.Rect(150, chao - 40, 60, 40),  # bloco no chão
            ],
            plataformas=[
                pg.Rect(440, 212, 80, 8),
                pg.Rect(330, 174, 80, 8),
                pg.Rect(440, 136, 80, 8),
                pg.Rect(550, 98, 80, 8),
                pg.Rect(570, 60, 120, 8),  # plataforma logo abaixo da abertura do teto
                pg.Rect(780, 190, 120, 8),
            ],
            inimigos=[],
            saidas={"cima": "direita"},
            entradas={"cima": (620, 25)},  # em pé na plataforma sob a abertura
        )