# DÉCOR DE LA ROUTE
# main.py appelle dessiner une fois par image. On commence par le fond.
# Chaque objet que l'on dessine ensuite recouvre ce qui se trouve dessous.

import pygame

# Les couleurs sont des triplets (rouge, vert, bleu) de 0 à 255.
herbe = (76, 208, 56)
bitume = (100, 100, 100)
bordure = (255, 232, 0)
blanc = (255, 255, 255)


def dessiner(ecran, distance, x, y, angle):
    # x, y et angle serviront plus tard pour les phares.
    # fill remplit tout le fond. La route vient par-dessus l'herbe.
    ecran.fill(herbe)

    # Un rectangle se décrit par (gauche, haut, largeur, hauteur).
    # La route occupe 900 pixels, soit 3 voies de 300 pixels.
    pygame.draw.rect(ecran, bitume, (510, 0, 900, 1080))
    pygame.draw.rect(ecran, bordure, (490, 0, 24, 1080))
    pygame.draw.rect(ecran, bordure, (1406, 0, 24, 1080))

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
