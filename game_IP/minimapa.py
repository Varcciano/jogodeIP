import pygame as pg
from settings import (LARGURA, ALTURA, MARGEM_HUD, MINIMAPA_LARGURA, MINIMAPA_ALTURA,
                      MINIMAPA_ESCALA, COR_MINIMAPA_FUNDO, COR_MINIMAPA_BORDA,
                      COR_MINIMAPA_SALA, COR_MINIMAPA_SALA_ATUAL, COR_MINIMAPA_SOLIDO,
                      COR_MINIMAPA_PLATAFORMA, COR_MINIMAPA_PASSAGEM, COR_MINIMAPA_PLAYER)

# lado por onde se entra na sala vizinha, dado o lado por onde se saiu
OPOSTO = {"esquerda": "direita", "direita": "esquerda", "cima": "baixo", "baixo": "cima"}


# ============================================================
# MINIMAPA: gerado a partir dos dados reais das salas
# (largura, altura, sólidos, plataformas e saídas). Se o cenário
# mudar em levels.py, o minimapa muda junto.
# ============================================================
class Minimapa:
    def __init__(self, salas, sala_inicial="inicial"):
        self.salas = salas
        # posição (x, y) de cada sala no "mapa do mundo", em pixels de sala
        self.origens = self._montar_layout(sala_inicial)

        # retângulo que envolve o mapa inteiro
        x0 = min(x for x, _ in self.origens.values())
        y0 = min(y for _, y in self.origens.values())
        x1 = max(x + salas[n].largura for n, (x, _) in self.origens.items())
        y1 = max(y + salas[n].altura for n, (_, y) in self.origens.items())
        self.limites = pg.Rect(x0, y0, x1 - x0, y1 - y0)
        # passagens entre salas, em coordenadas do mundo (uma por conexão)
        self.passagens = self._montar_passagens()

        # modo compacto: escala fixa, centrado no player, no canto superior direito
        self.caixa_compacta = pg.Rect(LARGURA - MARGEM_HUD - MINIMAPA_LARGURA, MARGEM_HUD,
                                      MINIMAPA_LARGURA, MINIMAPA_ALTURA)
        self.esc_compacta = MINIMAPA_ESCALA
        self.base_compacta = self._desenhar_base(self.esc_compacta, detalhado=False)

        # modo expandido (Tab): o mapa inteiro cabe na tela
        area = pg.Rect(0, 0, LARGURA, ALTURA).inflate(-4 * MARGEM_HUD, -4 * MARGEM_HUD)
        self.esc_expandida = min(area.width / self.limites.width,
                                 area.height / self.limites.height)
        self.base_expandida = self._desenhar_base(self.esc_expandida, detalhado=True)
        self.caixa_expandida = self.base_expandida.get_rect(center=area.center)
        # véu escuro por trás do mapa expandido (o jogo continua visível por baixo)
        self.veu = pg.Surface((LARGURA, ALTURA), pg.SRCALPHA)
        self.veu.fill((0, 0, 0, 150))

    # ---------- montagem do mapa ----------

    # trecho aberto (sem sólido) de uma borda da sala, como (início, fim).
    # é por esse trecho que o player atravessa a saída daquele lado.
    def _abertura(self, sala, lado):
        if lado in ("esquerda", "direita"):
            x = 0 if lado == "esquerda" else sala.largura - 1
            pontos = [(x, i) for i in range(sala.altura)]
        else:
            y = 0 if lado == "cima" else sala.altura - 1
            pontos = [(i, y) for i in range(sala.largura)]
        livre = [not any(s.collidepoint(p) for s in sala.solidos) for p in pontos]

        # pega o maior trecho livre contínuo
        melhor, inicio = (0, len(livre)), None
        tamanho_melhor = 0
        for i, ok in enumerate(livre + [False]):
            if ok and inicio is None:
                inicio = i
            elif not ok and inicio is not None:
                if i - inicio > tamanho_melhor:
                    melhor, tamanho_melhor = (inicio, i), i - inicio
                inicio = None
        return melhor

    # posiciona cada sala ao lado da vizinha, encaixando as passagens:
    # portas laterais alinhadas pelo chão, passagens verticais pelo centro.
    def _montar_layout(self, sala_inicial):
        origens = {sala_inicial: (0, 0)}
        fila = [sala_inicial]
        while fila:
            nome = fila.pop(0)
            a = self.salas[nome]
            ax, ay = origens[nome]
            for lado, destino in a.saidas.items():
                if destino in origens:
                    continue
                b = self.salas[destino]
                ga = self._abertura(a, lado)
                gb = self._abertura(b, OPOSTO[lado])
                if lado in ("esquerda", "direita"):
                    bx = ax + a.largura if lado == "direita" else ax - b.largura
                    by = ay + ga[1] - gb[1]
                else:
                    by = ay - b.altura if lado == "cima" else ay + a.altura
                    bx = ax + (ga[0] + ga[1]) // 2 - (gb[0] + gb[1]) // 2
                origens[destino] = (bx, by)
                fila.append(destino)
        return origens

    # cada passagem é o trecho comum entre a abertura de uma sala e a da vizinha.
    # retorna (x, y, divisa_vertical, comprimento) em coordenadas do mundo.
    def _montar_passagens(self):
        passagens, vistas = [], set()
        for nome, (ax, ay) in self.origens.items():
            a = self.salas[nome]
            for lado, destino in a.saidas.items():
                par = frozenset((nome, destino))
                if par in vistas or destino not in self.origens:
                    continue
                vistas.add(par)
                b = self.salas[destino]
                bx, by = self.origens[destino]
                ga = self._abertura(a, lado)
                gb = self._abertura(b, OPOSTO[lado])
                if lado in ("esquerda", "direita"):
                    x = ax + a.largura if lado == "direita" else ax
                    y0, y1 = max(ay + ga[0], by + gb[0]), min(ay + ga[1], by + gb[1])
                    passagens.append((x, y0, True, max(1, y1 - y0)))
                else:
                    y = ay if lado == "cima" else ay + a.altura
                    x0, x1 = max(ax + ga[0], bx + gb[0]), min(ax + ga[1], bx + gb[1])
                    passagens.append((x0, y, False, max(1, x1 - x0)))
        return passagens

    # ---------- desenho ----------

    # converte um retângulo de uma sala para pixels do minimapa
    def _converter(self, nome, rect, esc):
        ox, oy = self.origens[nome]
        return self._converter_mundo(rect.move(ox, oy), esc)

    # converte um retângulo em coordenadas do mundo para pixels do minimapa
    def _converter_mundo(self, rect, esc):
        x = (rect.x - self.limites.x) * esc
        y = (rect.y - self.limites.y) * esc
        return pg.Rect(round(x), round(y),
                       max(1, round(rect.width * esc)), max(1, round(rect.height * esc)))

    # imagem fixa do mapa (salas, e no modo detalhado, sólidos e plataformas).
    # feita uma vez só no início, para não pesar o jogo.
    def _desenhar_base(self, esc, detalhado):
        base = pg.Surface((max(1, round(self.limites.width * esc)) + 1,
                           max(1, round(self.limites.height * esc)) + 1))
        base.fill(COR_MINIMAPA_FUNDO)
        for nome, sala in self.salas.items():
            if nome not in self.origens:
                continue
            caixa_sala = self._converter(nome, pg.Rect(0, 0, sala.largura, sala.altura), esc)
            pg.draw.rect(base, COR_MINIMAPA_SALA, caixa_sala)
            if detalhado:
                for s in sala.solidos:
                    pg.draw.rect(base, COR_MINIMAPA_SOLIDO, self._converter(nome, s, esc))
                for p in sala.plataformas:
                    pg.draw.rect(base, COR_MINIMAPA_PLATAFORMA, self._converter(nome, p, esc))
        # contorno de cada sala, para separar salas vizinhas
        for nome, sala in self.salas.items():
            if nome in self.origens:
                pg.draw.rect(base, COR_MINIMAPA_SOLIDO,
                             self._converter(nome, pg.Rect(0, 0, sala.largura, sala.altura), esc), 1)
        # passagens entre salas (horizontais e verticais), por cima da divisa
        t = max(2, round(3 / esc))  # espessura em pixels do mundo (~3 px no minimapa)
        for (bx, by, vertical, comprimento) in self.passagens:
            if vertical:  # divisa vertical = passagem lateral (porta)
                r = pg.Rect(bx - t // 2, by, t, comprimento)
            else:  # divisa horizontal = abertura no teto / buraco no chão
                r = pg.Rect(bx, by - t // 2, comprimento, t)
            pg.draw.rect(base, COR_MINIMAPA_PASSAGEM, self._converter_mundo(r, esc))
        return base

    # posição do player no minimapa (em pixels da imagem base)
    def _ponto_player(self, sala_atual, player_rect, esc):
        ox, oy = self.origens[sala_atual]
        return ((ox + player_rect.centerx - self.limites.x) * esc,
                (oy + player_rect.centery - self.limites.y) * esc)

    def draw(self, tela, sala_atual, player_rect, expandido):
        if expandido:
            tela.blit(self.veu, (0, 0))
            caixa, base, esc = self.caixa_expandida, self.base_expandida, self.esc_expandida
            desloc = caixa.topleft  # o mapa inteiro aparece, sem rolagem
            area = None
        else:
            caixa, base, esc = self.caixa_compacta, self.base_compacta, self.esc_compacta
            # centraliza o recorte no player
            px, py = self._ponto_player(sala_atual, player_rect, esc)
            desloc = (round(caixa.centerx - px), round(caixa.centery - py))
            area = caixa

        tela.set_clip(area)  # no modo compacto, nada é desenhado fora da caixa
        pg.draw.rect(tela, COR_MINIMAPA_FUNDO, caixa)
        tela.blit(base, desloc)

        # sala atual em destaque (contorno)
        sala = self.salas[sala_atual]
        r = self._converter(sala_atual, pg.Rect(0, 0, sala.largura, sala.altura), esc)
        pg.draw.rect(tela, COR_MINIMAPA_SALA_ATUAL, r.move(desloc), 1)

        # ponto vermelho do player
        px, py = self._ponto_player(sala_atual, player_rect, esc)
        ponto = (round(px + desloc[0]), round(py + desloc[1]))
        pg.draw.circle(tela, COR_MINIMAPA_PLAYER, ponto, 2)
        tela.set_clip(None)

        pg.draw.rect(tela, COR_MINIMAPA_BORDA, caixa, 1)  # moldura
