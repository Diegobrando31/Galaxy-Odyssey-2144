# DÉCOR DE LA ROUTE
# main.py appelle dessiner une fois par image. On commence par le fond.
# Chaque objet que l'on dessine ensuite recouvre ce qui se trouve dessous.

import pygame

nuit = (8, 15, 33)
bitume = (38, 48, 65)
cyan = (0, 208, 255)
rose = (255, 40, 178)
blanc = (255, 255, 255)


def dessiner_route(ecran, distance):
    # La largeur et les trois centres de voie restent ceux du début.
    pygame.draw.rect(ecran, bitume, (510, 0, 900, 1080))

    # Deux couleurs différentes permettent de reconnaître chaque bord.
    pygame.draw.rect(ecran, cyan, (490, 0, 24, 1080))
    pygame.draw.rect(ecran, rose, (1406, 0, 24, 1080))

    # Un trait de 120 pixels puis 120 pixels de vide font un motif de 240.
    # % donne le reste de la division. À 248 pixels, on retrouve 8.
    decalage = distance % 240

    # range part de -240, ajoute 240 à chaque tour et s'arrête avant 1080.
    # Le premier trait part au-dessus de l'écran pour apparaître peu à peu.
    for haut in range(-240, 1080, 240):
        position = haut + decalage
        # Le trait fait 24 pixels de large. On enlève 12 pour le centrer.
        pygame.draw.rect(ecran, blanc, (810 - 12, position, 24, 120))
        pygame.draw.rect(ecran, blanc, (1110 - 12, position, 24, 120))


def dessiner(ecran, distance, x, y, angle):
    # L'ordre compte. Les éléments les plus éloignés sont dessinés en premier.
    ecran.fill(nuit)
    dessiner_route(ecran, distance)
