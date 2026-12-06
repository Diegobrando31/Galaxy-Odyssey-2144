# Galaxy Odyssey 2144 

import random
import sys
import pygame

pygame.init()

LARGEUR, HAUTEUR = 1200, 800     # fenetre (paysage)
ROUTE = 600                      # largeur de la route
X0 = (LARGEUR - ROUTE) // 2      # la route commence ici (centree)
VOIE = ROUTE // 3                # largeur d'une voie

BLANC = (232, 236, 245)
BLEU = (61, 165, 255)
ORANGE = (255, 106, 43)
VERT = (61, 220, 151)
JAUNE = (255, 215, 64)
COULEURS = [BLEU, VERT, (199, 125, 255), JAUNE]


