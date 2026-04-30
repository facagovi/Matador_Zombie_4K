import pygame
from sys import exit
import math
import random

from spawn import spawn
from spawn import qual_zumbi

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Matador zombie 4K!")
ck = pygame.time.Clock()

# carregando o player e mobs com hitbox e alguns redimensionamentos
player_surf = pygame.image.load("graphics/player.png").convert_alpha()
player_original = player_surf
player_rect = player_surf.get_rect(center=(400, 300))

buxa_surf = pygame.image.load("graphics/buxa.png").convert_alpha()
buxa_surf = pygame.transform.scale(buxa_surf, (100, 100))
buxa_speed = 2

zumbi_surf = pygame.image.load("graphics/zumbi.png").convert_alpha()
zumbi_surf = pygame.transform.scale(zumbi_surf, (80, 80))

runner_surf = pygame.image.load("graphics/runner.png").convert_alpha()
runner_surf = pygame.transform.scale(runner_surf, (120, 120))

# zumbis spanwnados vão ficar aqui para quando morrerem serem removidos do jogo
zumbis=[]

#mira calibrada e escondida
aim_surf = pygame.image.load("graphics/aim.png").convert_alpha()
aim_surf = pygame.transform.scale(aim_surf, (50, 50))
pygame.mouse.set_visible(False)

map_surf = pygame.image.load("graphics/mapa.png")

# tempo de jogo e surface de ganhador
init = pygame.time.get_ticks()
limit = 150000 

winner_surf = pygame.image.load("graphics/winner.png").convert_alpha()
winner_surf = pygame.transform.scale(winner_surf, (800, 600))

ganhou = False

# timer para spawnar os zumbis
timer = 0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        # variável pra controlar movimento do player
        keys = pygame.key.get_pressed()
        # movimentação doplayer
        if keys[pygame.K_a]:
            player_rect.x -= 5
        if keys[pygame.K_d]:
            player_rect.x += 5
        if keys[pygame.K_w]:
            player_rect.y -= 5
        if keys[pygame.K_s]:
            player_rect.y += 5
        # limita player na area de jogo
        player_rect.clamp_ip(screen.get_rect())

        # aqui achamos o angulo entre o player e o mouse pra rotacionar
        # e acompanhar a mira
        mouse_x, mouse_y = pygame.mouse.get_pos()
        player_x, player_y = player_rect.center

        dx = mouse_x - player_x
        dy = mouse_y - player_y

        angle = math.degrees(math.atan2(-dy, dx))

        player_surf = pygame.transform.rotate(player_original, angle)
        player_rect = player_surf.get_rect(center=player_rect.center)

        # se encostar no zombie, DEAD
        for z in zumbis:
            if player_rect.colliderect(z["rect"]):
                pygame.quit()
                exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            for z in zumbis[:]:
                if z["rect"].collidepoint(event.pos) and z["tipo"] == "buxa":
                    zumbis.remove(z)
                elif z["tipo"] == "zumbi" or z["tipo"] == "runner":
                    if not screen.get_rect().colliderect(z["rect"]):
                        zumbis.remove(z)

    # contabilizando o tempo de jogo
    time = pygame.time.get_ticks()
    if time - init > limit and not ganhou:
        ganhou = True

    # cada 1 segundo nasce um zumbi, o tipo é aleatório mas com uma proporção devida
    timer += 1
    if timer > 20:
        tipo = qual_zumbi()
        # aqui houve uma refatoração absurda em que, já com a atribuição
        # são lhe dadas as características de cada zumbi (direção do zumbi normal e comportamento do runner)
        spawn_pos = spawn()

        if tipo == "buxa":
            mob_surf = buxa_surf
            mob_rect = mob_surf.get_rect(center=spawn_pos)

            mob_data = {
                "tipo": tipo,
                "rect": mob_rect,
                "surf": mob_surf
            }

        elif tipo == "zumbi":
            mob_surf = zumbi_surf
            mob_rect = mob_surf.get_rect(center=spawn_pos)

            # direção reta
            x, y = spawn_pos

            if x < 0:
                direcao = pygame.math.Vector2(1, 0)
            elif x > 800:
                direcao = pygame.math.Vector2(-1, 0)
            elif y < 0:
                direcao = pygame.math.Vector2(0, 1)
            else:
                direcao = pygame.math.Vector2(0, -1)

            mob_data = {
                "tipo": tipo,
                "rect": mob_rect,
                "surf": mob_surf,
                "dir": direcao
            }

        elif tipo == "runner":
            mob_surf = runner_surf
            mob_rect = mob_surf.get_rect(center=spawn_pos)

            mob_data = {
                "tipo": tipo,
                "rect": mob_rect,
                "surf": mob_surf,

                # 🔥 comportamento do runner já aqui
                "centro": pygame.math.Vector2(player_rect.center),
                "angulo": random.uniform(0, 360),
                "raio": random.randint(80, 150),
                "vel": 4
            }
        zumbis.append(mob_data)
        timer = 0


    # desenha o mapa de fundo
    screen.blit(map_surf, (0, 0))

    # spawna o player e zumbis
    screen.blit(player_surf, player_rect)
    for z in zumbis:
        screen.blit(z["surf"], z["rect"])

    # Mira seguindo o mouse aqui porque precisa atualizar no loop
    mouse_pos = pygame.mouse.get_pos()
    mira_rect = aim_surf.get_rect(center=mouse_pos)
    screen.blit(aim_surf, mira_rect)

    # movimentacao buxa, segue o player constantemente por uma diferença de vetores
    for mob in zumbis:
        if mob["tipo"] == "buxa":
            mob_pos = pygame.math.Vector2(mob["rect"].center)
            player_pos = pygame.math.Vector2(player_rect.center)

            direcao = player_pos - mob_pos

            if direcao.length() > 0:
                direcao = direcao.normalize()
                mob["rect"].center += direcao * 2

    # movimentação zumbi ele só anda direto
    for mob in zumbis:
        if mob["tipo"] == "zumbi":
            mob["rect"].center += mob["dir"] * 3

    # movimentacao runner
    for mob in zumbis:
        if mob["tipo"] == "runner":
            mob["angulo"] += mob["vel"]

            rad = math.radians(mob["angulo"])

            cx, cy = mob["centro"]

            x = cx + math.cos(rad) * mob["raio"]
            y = cy + math.sin(rad) * mob["raio"]

            mob["rect"].center = (x, y)
    
    # condição de vitoria
    if ganhou:
        screen.blit(winner_surf, (0, 0))

    pygame.display.update()
    ck.tick(60)