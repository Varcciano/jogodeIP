import pygame as pg
from settings import (COR_HUD_TEXTO, TAM_FONTE_HUD, MARGEM_HUD,
                      COR_SUCATA, TAM_COLETAVEL, TEMPO_TEXTO, VEL_TEXTO, LARGURA)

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
        #    nítidas.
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
# TEXTO FLUTUANTE: mensagem que sobe e some quando pegamos um item.
# ============================================================
class TextoFlutuante:
    # x, y   -> onde o texto nasce (indica a posição do item)
    # mensagem  -> o que vai ser escrito ao pegar o item.
    # cor    -> cor das letras (a mesma cor do item, pra associar)
    # fonte  -> a fonte já criada (reaproveitamos a do HUD)
    def __init__(self, x, y, mensagem, cor, fonte):

        # Renderizamos o texto UMA vez só (vira uma imagem) e só
        # movemos/apagamos essa imagem depois. Mais leve do que
        # renderizar o texto de novo a cada frame.
        # convert_alpha() deixa a imagem preparada para transparência.
        self.imagem = fonte.render(mensagem, False, cor).convert_alpha()

        # Vector2 guarda x e y juntos (igual o self.pos do player.py).
        # Usamos float aqui para o movimento ficar suave".
        self.pos = pg.Vector2(x, y)

        # Cronômetro: começa cheio e vai diminuindo até zero.
        self.tempo = TEMPO_TEXTO

        # Indica se o tempo de exibição do texto acabou: quando vira True, o main.py remove.
        self.acabou = False

    # dt = delta time (tempo desde o último frame), igual no player.update
    def update(self, dt):
        # Sobe: y diminui porque, no pygame, o y cresce PRA BAIXO.
        # velocidade * dt = quantos pixels andar neste frame.
        self.pos.y -= VEL_TEXTO * dt

        # Gasta um pouco do tempo de vida.
        self.tempo -= dt
        if self.tempo <= 0:
            self.acabou = True   # Indica que o tempo de exibição do texto acabou
    
    def draw(self, tela):
        # Transparência: 255 = totalmente visível, 0 = invisível.
        # self.tempo / TEMPO_TEXTO vai de 1.0 (começo) até 0.0 (fim),
        # então multiplicar por 255 faz o texto sumir aos poucos.
        # max(0, ...) evita número negativo no último frame.
        self.imagem.set_alpha(max(0, int(255 * self.tempo / TEMPO_TEXTO)))

        # Centralizamos o texto no x: subtraímos metade da largura da imagem,
        # senão o texto começaria no x e ficaria torto para a direita.
        
        # centraliza o texto no item
        x = self.pos.x - self.imagem.get_width() / 2
        
        
        # "Trava" o x pra o texto não sair da tela:
        # min() segura na borda direita, max() segura na esquerda.
        x = max(0, min(x, LARGURA - self.imagem.get_width()))

        tela.blit(self.imagem, (round(x), round(self.pos.y)))