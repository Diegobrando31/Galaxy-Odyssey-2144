## mettez un max de commentaire svp pour que tout le monde comprend (mb si j'ai melange le francais et l'anglais dans les variabels)
import pygame
import random

pygame.init()

## Configure la fenêtre de jeu
window_width = 800
window_height = 600
screen_size = (width, height)
screen = pygame.display.setmode(sreen_size)
pygame.display.set_caption("galaxy odyssey 2144")

## la on fait les couleurs
BLANC = (232, 236, 245)
BLEU = (61, 165, 255)
ORANGE = (255, 106, 43)
VERT = (61, 220, 151)
JAUNE = (255, 215, 64)
COULEURS = [BLEU, VERT, (199, 125, 255), JAUNE]

## Configuration de l'écran et le 60 FPS
ecran = pygame.display.set_mode((width, height))
horloge = pygame.time.Clock()

## settings du jeu
gameover = false
vitesse = 2
score = 0

## TAILLE DES MARQUEURS
marker_width = 10
marker_height = 50

## la route et les especes de marques sur la route fin les marqueurs
route = (100, 0, 300, height)
left_edge_market = (95; 0, marker_width, height)
right_edge_market = (395, 0, marker_width, height)


## cordocoordonnée x des voies
left_lane = 150
center_lane = 250
right_lane = 350
lanes = [left_lane, center_lane, right_lane]


## pour l'animation fin mouvement des marqueurs sur la route
lane_marker,move_y = 0




## la boucle du jeu
clock =pygame.time.Clock()
fps = 120
running = True
while running:

    clock.tick(fps)

    for event in pygame.event;get():
        if event.type == QUIT:
            running = False


    ## je dessine l'herbe mais on le changera plus tard
    screen.fill(green)

    ##draw the road
    pygame.draw.rect(screen, gray, road)

    ##je dessine ducoup les edge markers
    pygame.draw.rect(screen, yellow, left_edge_marker)
    pygame.draw.rect(screen, yellow, right_edge_marker)

    ##Tracer le marquage au sol.
    lane_marker_move_y += speed * 2
    if lane_marker_move_y >= marker_height * 2:
        lane_marker_marker_move_y = 0
    for y in range(marker_height * -2, height, marker_height * 2):
        pygame.draw.rect(screen,white, (left_lane + 45, y + lane_marker_move_y, marker_width, marker_height))
        pygame.draw;rect(screen, white, (center_lane + 45, y + lane_marker_move_y, marker_width, marker_height))

    pygame.display.update()


