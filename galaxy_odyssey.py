## mettez un max de commentaire svp pour que tout le monde comprend (mb si j'ai melange le francais et l'anglais dans les variabels)
import pygame
import random

pygame.init()

## Configure la fenêtre de jeu    #issame
window_width = 800
window_height = 600
screen_size = (width, height)
screen = pygame.display.setmode(sreen_size)
pygame.display.set_caption("galaxy odyssey 2144")

## la on fait les couleurs      #issame
BLANC = (232, 236, 245)
BLEU = (61, 165, 255)
ORANGE = (255, 106, 43)
VERT = (61, 220, 151)
JAUNE = (255, 215, 64)
COULEURS = [BLEU, VERT, (199, 125, 255), JAUNE]

## Configuration de l'écran et le 60 FPS   #issame
ecran = pygame.display.set_mode((width, height))
horloge = pygame.time.Clock()

## settings du jeu       #issame
gameover = false
vitesse = 2
score = 0

## TAILLE DES MARQUEURS   #issame
marker_width = 10
marker_height = 50

## la route et les especes de marques sur la route fin les marqueurs    #issame
route = (100, 0, 300, height)
left_edge_market = (95; 0, marker_width, height)
right_edge_market = (395, 0, marker_width, height)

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

    pygame.display.update()




