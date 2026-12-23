## mettez un max de commentaire svp pour que tout le monde comprend (mb si j'ai melange le francais et l'anglais dans les variabels)
## j'avancerai encore un peu cet aprem
import pygame
import random
from pygame.locals import QUIT

pygame.init()

## Configure la fenêtre de jeu
width = 1920
height = 1080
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
route_width = 800
route_x = (width - route_width) // 2

route = (route_x, 0, route_width, height)
left_edge_marker = (route_x - 5, 0, marker_width, height)
right_edge_marker = (route_x + route_width - 5, 0, marker_width, height)

## coordonnées x des voies
lane_width = route_width / 4

lanes = [
    int(route_x + lane_width * 0.5),
    int(route_x + lane_width * 1.5),
    int(route_x + lane_width * 2.5),
    int(route_x + lane_width * 3.5)
]

## pour l'animation / mouvement des marqueurs sur la route
lane_marker_move_y = 0


class Vehicle(pygame.sprite.Sprite):

    def __init__(self, image, x, y):
        pygame.sprite.Sprite.__init__(self)

        #Réduit la taille de l'image pour qu'elle tienne dans la voie.
        image_scale = 100 / image.get_rect().width
        new_width = int(image.get_rect().width * image_scale)
        new_height = int(image.get_rect().height * image_scale)
        self.image = pygame.transform.smoothscale(image, (new_width, new_height))

        self.rect = self.image.get_rect()
        self.rect.center = [x, y]


class PlayerVehicule(Vehicle):

    def __init__(self, x, y):
        image = pygame.image.load('images/car.png').convert_alpha()
        super().__init__(image, x, y)


##Cordonnées de départ du joueur
player_x = lanes[1]
player_y = 400

##CRÉER LA VOITURE DU JOUEUR
player_group = pygame.sprite.Group()
player = PlayerVehicule(player_x, player_y)
player_group.add(player)

## la boucle du jeu
fps = 60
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
        for i in range(1, 4):
            x = int(route_x + i * lane_width - marker_width // 2)

            pygame.draw.rect(
                screen,
                blanc,
                (x, y + lane_marker_move_y, marker_width, marker_height)
            )

    ##je desine la voiture du joueur
    player_group.draw(screen)

    pygame.display.update()

pygame.quit()
