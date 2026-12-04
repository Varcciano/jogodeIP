import pygame as pg
from settings import (COR_PLAYER, GRAVIDADE, VEL_PULO, LARGURA, ALTURA, VEL_MAX_QUEDA,
                      TEMPO_DESCER, VEL_DESCER, COR_PLAYER_DASH, VEL_DASH, DASH_COOLDOWN,
                      TEMPO_DASH, TEMPO_COYOTE, PULOS_NO_AR, VEL_PULO_DUPLO, TEMPO_INVENCIVEL_DASH)


class Player:
    def __init__(self, x, y):
        # coordenada de spawn para ser feito o respawn quando necessario.
        self.spawn = pg.Vector2(x, y)
        # (retângulo) corpo prótotipo do player para colisão e para referencial.
        self.rect = pg.Rect(x, y, 20, 35)
        # vai ser usado para posição e representa a posição atual
        self.pos = pg.Vector2(x, y)
        # vai ser usado para velocidade e representa a velocidade atual
        self.vel = pg.Vector2(0, 0)
        self.velocidade = 150
        self.no_chao = False  # identificar pulo ou n
        self.na_plataforma = False  # vai se tornar verdadeiro quando o objeto for atravessável
        self.tempo_descer = 0
        self.pulo_antes = False
        self.w_antes = False
        self.direcao = 1  # identificação de direita e esquerda do personagem
        self.tempo_coyote = 0  # tempo de pulo coyote, o coyote time basicamente é uma mecânica classica de jogos plataforma para ajudar na jogabilidade
        # evita que o jogador caia da plataforma toda vez que vai tentar pular na borda
        self.dashando = False  # identificar se esta no dash ou n
        self.tempo_dash = 0  # o tempo do dash
        self.dash_cooldown = 0  # tempo de cooldown após o dash
        self.dash_disponivel = True  # checar se pode dashar
        # mesma logica do pulo para não dar varios de uma vez so de segurar o botão (A ou D e SHIFT).
        self.dash_antes = False
        self.direcao_dash = 1
        # quantos pulos extras (pulo duplo) ainda restam no ar
        self.pulos_no_ar = PULOS_NO_AR

    # limite_esq/limite_dir: até onde o player pode andar na horizontal.
    # por padrão é a tela, mas a sala atual pode passar a sua própria largura.
    # altura_mapa: altura da sala, usada para saber quando o player caiu para fora dela.
    def update(self, dt, solidos, plataformas, limite_esq=0, limite_dir=LARGURA, altura_mapa=ALTURA):
        # teclas
        # identificar pressionamento de tecla e qual tecla foi apertada
        teclas = pg.key.get_pressed()
        esquerda = teclas[pg.K_a] or teclas[pg.K_LEFT]
        direita = teclas[pg.K_d] or teclas[pg.K_RIGHT]
        baixo = teclas[pg.K_s] or teclas[pg.K_DOWN]
        espaco = teclas[pg.K_SPACE]
        w = teclas[pg.K_w]
        shift = teclas[pg.K_LSHIFT] or teclas[pg.K_RSHIFT]

        espaco_apertou = espaco and not self.pulo_antes
        w_apertou = w and not self.w_antes
        shift_apertou = shift and not self.dash_antes
        self.pulo_antes = espaco
        self.w_antes = w
        self.dash_antes = shift

        descer = baixo and espaco_apertou
        pulo = (espaco_apertou and not baixo) or w_apertou
        # ========================================
        # velocidade na horizontal (esquerda ou direita)
        self.vel.x = (direita - esquerda) * self.velocidade
        if self.tempo_descer > 0:
            self.tempo_descer -= dt
        if self.dash_cooldown > 0:  # cooldown do dash kk
            self.dash_cooldown -= dt

        if self.no_chao:  # bloco pra definir a logica do tempo de coyote
            self.tempo_coyote = TEMPO_COYOTE
            self.pulos_no_ar = PULOS_NO_AR  # ao tocar o chão, os pulos extras voltam
        else:
            self.tempo_coyote = max(0, self.tempo_coyote - dt)

        if self.no_chao and not self.dashando:  # permite que o dash so role no chão
            self.dash_disponivel = True

        # identificar o lado do player, se é esquerda (-1) ou direita (1)
        if direita != esquerda and not self.dashando:
            self.direcao = 1 if direita else -1

        pode_descer = descer and self.no_chao and self.na_plataforma
        pode_pular = pulo and self.tempo_coyote > 0
        pode_pulo_duplo = pulo and not pode_pular and self.pulos_no_ar > 0
        atacou = False

        if self.dashando and (pode_descer or pode_pular or atacou):
            self.terminar_dash()

        if pode_descer:
            self.tempo_descer = TEMPO_DESCER
            self.vel.y = VEL_DESCER
            self.no_chao = False
            # impede o pulo do coyote enquanto estiver descendo a plataforma ou descendo de modo geral
            self.tempo_coyote = 0
        elif pode_pular:
            self.vel.y = VEL_PULO
            self.tempo_coyote = 0
        elif pode_pulo_duplo:
            self.vel.y = VEL_PULO_DUPLO
            self.pulos_no_ar -= 1

        if (shift_apertou and self.dash_disponivel and self.dash_cooldown <= 0 and not self.dashando):
            # ditar quando é permitido dashar e estabelecer os estados do momento do dash.
            self.dashando = True
            self.tempo_dash = TEMPO_DASH
            self.dash_disponivel = False
            self.direcao_dash = self.direcao

        if self.dashando:
            # durante o dash, que podera ocorrer no ar, ainda terá efeito da gravidade sobre o player
            self.tempo_dash -= dt
            self.vel.x = self.direcao_dash * VEL_DASH
            if self.tempo_dash <= 0:
                self.terminar_dash()
        else:
            self.vel.x = (direita - esquerda) * self.velocidade

        # mecanica de gravidade pra o personagem voltar ao chão.
        self.vel.y += GRAVIDADE * dt
        # limite de velocidade na queda do player
        self.vel.y = min(self.vel.y, VEL_MAX_QUEDA)

        # toda ideia de mudança de posição partem de uma mesma premissa:
        # primeiro a velocidade altera conforme aperto da tecla de movimento.
        # segundo a posição é incrementada pela velocidade "60 vezes por segundo"
        # terceiro a posição é arredondada e atualiza a coordenada do retângulo na tela "60 vezes por segundo"

        # movimento na coordenada x, e colisões em sólidos no eixo x
        self.pos.x += self.vel.x * dt
        # evita que o retangulo saia do escopo da tela.
        self.pos.x = max(limite_esq, min(
            self.pos.x, limite_dir - self.rect.width))
        self.rect.x = round(self.pos.x)
        for s in solidos:
            # colliderect é uma função para identificar sobreposições entre formas na tela
            if self.rect.colliderect(s):
                # a ideia é usar para identificar a colisão de superfícies.

                if self.vel.x > 0:
                    self.rect.right = s.left
                elif self.vel.x < 0:
                    self.rect.left = s.right
                self.pos.x = self.rect.x

        # movimentos na coordenada y, colisões em solidos no eixo y e plataformas
        fundo_antes = self.rect.bottom
        self.pos.y += self.vel.y * dt
        self.rect.y = round(self.pos.y)

        for s in solidos:
            if self.rect.colliderect(s):
                if self.vel.y > 0:
                    self.rect.bottom = s.top
                elif self.vel.y < 0:
                    self.rect.top = s.bottom
                self.vel.y = 0
                self.pos.y = self.rect.y

        for p in plataformas:
            if (self.vel.y > 0 and self.tempo_descer <= 0 and fundo_antes <= p.top and self.rect.colliderect(p)):
                self.rect.bottom = p.top
                self.vel.y = 0
                self.pos.y = self.rect.y

        apoio = self._apoio(solidos, plataformas)
        self.no_chao = apoio is not None and self.vel.y >= 0
        self.na_plataforma = (apoio == "plataforma")

        if self.rect.top > altura_mapa + 200:
            self.respawn()

        if self.no_chao:
            self.vel.y = 0
            self.pos.y = self.rect.y

    def _apoio(self, solidos, plataformas):
        sensor = self.rect.move(0, 1)
        for s in solidos:
            if sensor.colliderect(s):
                return "solido"
        if self.tempo_descer <= 0:
            for p in plataformas:
                if sensor.colliderect(p) and self.rect.bottom <= p.top:
                    return "plataforma"
        return None

    def terminar_dash(self):
        self.dashando = False
        self.tempo_dash = 0
        self.dash_cooldown = DASH_COOLDOWN

    @property
    def invencivel(self):
        # fica invencivel com o rolamento exceto no finalzinho,, ai tem um negocinho...
        return self.dashando and (TEMPO_DASH - self.tempo_dash) < TEMPO_INVENCIVEL_DASH

    def receber_dano(self, qtd=1):
        if self.invencivel:
            return False
        self.respawn()
        return True

    def respawn(self):
        self.pos.update(self.spawn)
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))
        self.vel.update(0, 0)
        self.tempo_descer = 0
        self.tempo_coyote = 0
        self.dashando = False
        self.tempo_dash = 0
        self.dash_cooldown = 0

    # desenha os elementos postos no player e seus atributos na tela
    def draw(self, tela):
        cor = COR_PLAYER_DASH if self.dashando else COR_PLAYER
        pg.draw.rect(tela, cor, self.rect)
