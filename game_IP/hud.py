import pygame as pg
from settings import (COR_HUD_TEXTO, TAM_FONTE_HUD, MARGEM_HUD,
                      COR_SUCATA, TAM_COLETAVEL, TEMPO_TEXTO, VEL_TEXTO)

# ============================================================
# HUD: as informações fixas na tela
# (contador de sucata, e depois vida, armadura, arma...).
# ============================================================
class HUD:
    def __init__(self):
        # Cria a fonte UMA vez só, aqui no início.
        # None = usa a fonte padrão do pygame; o 2º valor é o tamanho.
        # Não criamos a fonte dentro do draw porque o draw roda 60x por
        # segundo, e criar fonte todo frame deixaria o jogo pesado.
        self.fonte = pg.font.Font(None, TAM_FONTE_HUD)

    # Desenha o HUD. Recebe a tela e o valor que precisa mostrar.
    # (o HUD só MOSTRA o número, quem guarda o número é o main.py)
    def draw(self, tela, sucata_total):

        # Ícone: um quadradinho da mesma cor e tamanho da sucata.
        # Assim o jogador associa "quadrado amarelo = sucata".
        # Fica no canto superior esquerdo, respeitando a margem.
        icone = pg.Rect(MARGEM_HUD, MARGEM_HUD, TAM_COLETAVEL, TAM_COLETAVEL)
        pg.draw.rect(tela, COR_SUCATA, icone)

        # render() transforma o texto em imagem.
        #  - f"x {sucata_total}" -> f-string: troca {sucata_total} pelo valor
        #    (se for 3, vira "x 3")
        #  - False -> sem suavização (antialias). Em pixel art, bordas
        #    nítidas ficam mais bonitas que bordas borradas.
        #  - COR_HUD_TEXTO -> cor das letras
        img_contador = self.fonte.render(f"x {sucata_total}", False, COR_HUD_TEXTO)

        # blit() cola a imagem do texto na tela, na posição (x, y).
        #  - x: logo à direita do ícone (+4 px de respiro)
        #  - y: alinhado ao centro vertical do ícone
        #    (centery = y do meio do ícone; subtraímos metade da altura
        #    do texto para o texto ficar centralizado nele)
        tela.blit(img_contador, (icone.right + 4,
                          icone.centery - img_contador.get_height() // 2))

# ============================================================
# TEXTO FLUTUANTE: a mensagem que sobe e dessaparece ao coletar um item.
# Vive no MUNDO (junto das sucatas), então acompanha a câmera.
# ============================================================
class TextoFlutuante:
    # x, y        -> onde o texto nasce (posição na SALA, não na tela)
    # mensagem    -> o que vai estar escrito
    # cor         -> cor das letras
    # fonte       -> reaproveitamos a do HUD
    # largura_max -> largura da sala, para o texto não sair pela borda
    def __init__(self, x, y, mensagem, cor, fonte, largura_sala):
        # O texto vira uma imagem só uma vez. Depois só move/apaga a imagem.
        self.imagem = fonte.render(mensagem, False, cor).convert_alpha()
        self.pos = pg.Vector2(x, y)     # float, pro movimento ficar suave
        self.largura_sala = largura_sala
        self.tempo = TEMPO_TEXTO        # tempo total do texto: começa com o valor máximo e vai diminuindo até chegar em zero.
        self.acabou = False             # quando vira True, o main.py remove da lista

    # Calcula o x onde o texto realmente vai ser desenhado (posição horizntal).
    # Ele tenta ficar centralizado no item, mas se estiver perto demais
    # da borda da sala, é empurrado pra dentro (senão ficaria cortado).
    def _x_dentro_da_sala(self):
        x_centralizado = self.pos.x - self.imagem.get_width() / 2
        limite_direito = self.largura_sala - self.imagem.get_width()
        return max(0, min(x_centralizado, limite_direito))

    # Retângulo que o texto ocupa agora. Serve pra descobrir se um texto
    # está em cima de outro (a gente usa isso pra empilhar as mensagens).
    def retangulo(self):
        return pg.Rect(round(self._x_dentro_da_sala()), round(self.pos.y),
                       self.imagem.get_width(), self.imagem.get_height())
    # dt = delta time (tempo desde o último frame)
    def update(self, dt):
        self.pos.y -= VEL_TEXTO * dt    # sobe (no pygame o y cresce pra baixo)
        self.tempo -= dt                # gasta tempo de vida
        if self.tempo <= 0:
            self.acabou = True

    def draw(self, tela):
        # Opacidade vai de 255 (visível) até 0 (invisível), acompanhando
        # o tempo que sobra. Assim o texto some aos poucos.
        self.imagem.set_alpha(max(0, int(255 * self.tempo / TEMPO_TEXTO)))
        tela.blit(self.imagem, (round(self._x_dentro_da_sala()),
                                round(self.pos.y)))