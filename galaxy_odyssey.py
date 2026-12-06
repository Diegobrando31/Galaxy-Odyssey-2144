## mettez un max de commentaire svp pour que tout le monde comprend (mb si j'ai melange le francais et l'anglais dans les variabels)
## j'avancerai encore un peu cet aprem
import pygame
import random

import pygame
import random
from pygame.locals import QUIT

pygame.init()

## Configure la fenêtre de jeu
width = 800
height = 600
screen_size = (width, height)
screen = pygame.display.set_mode(screen_size)
pygame.display.set_caption("galaxy odyssey 2144")

## les couleurs
gris = (100, 100, 100)
vert = (76, 208, 56)
rouge = (200, 0, 0)
blanc = (255, 255, 255)
jaune = (255, 232, 0)

## Configuration de l'horloge
horloge = pygame.time.Clock()

## settings du jeu
gameover = False
vitesse = 2
score = 0

## TAILLE DES MARQUEURS
marker_width = 10
marker_height = 50

## la route et les marqueurs sur les bords
route = (100, 0, 300, height)
left_edge_marker = (95, 0, marker_width, height)
right_edge_marker = (395, 0, marker_width, height)

## coordonnées x des voies
left_lane = 150
center_lane = 250
right_lane = 350
lanes = [left_lane, center_lane, right_lane]

## pour l'animation / mouvement des marqueurs sur la route
lane_marker_move_y = 0

## la boucle du jeu
fps = 120
running = True
while running:

    horloge.tick(fps)

    for event in pygame.event.get():
        if event.type == QUIT:
            running = False

    ## je dessine l'herbe mais on le changera plus tard
    screen.fill(vert)

    ## DESSINE LA ROUTE
    pygame.draw.rect(screen, gris, route)

    ## je dessine du coup les edge markers
    pygame.draw.rect(screen, jaune, left_edge_marker)
    pygame.draw.rect(screen, jaune, right_edge_marker)

    ## Tracer le marquage au sol.
    lane_marker_move_y += vitesse * 2
    if lane_marker_move_y >= marker_height * 2:
        lane_marker_move_y = 0
    for y in range(marker_height * -2, height, marker_height * 2):
        pygame.draw.rect(screen, blanc, (left_lane + 45, y + lane_marker_move_y, marker_width, marker_height))
        pygame.draw.rect(screen, blanc, (center_lane + 45, y + lane_marker_move_y, marker_width, marker_height))

    pygame.display.update()

pygame.quit()
