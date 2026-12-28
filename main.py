import random
from pathlib import Path
import pygame

# Initialisation de pygame et creation de la fenetre
pygame.init()
ecran = pygame.display.set_mode((1920, 1080))
pygame.display.set_caption("Jeu de voiture")

# Horloge pour limiter le nombre d'images par seconde (IPS)
horloge = pygame.time.Clock()
ips = 120
vitesse = 4
distance = 0  # distance parcourue par la route en pixels

# Coordonnees des 3 voies (indices 0, 1, 2 dans la liste)
voies = [660, 960, 1260]
voie = 1            # voie de depart (au milieu)
x = voies[voie]     # position horizontale de depart
y = 860             # position verticale fixe de la voiture

# Score et etats du jeu
score = 0
police = pygame.font.Font(pygame.font.get_default_font(), 36)
fin_de_partie = False
en_cours = True

# Recherche du dossier contenant les images
dossier = Path(__file__).resolve().parent
if not (dossier / "images").is_dir():
    dossier = dossier.parent.parent / "jeu"


def charger(nom):
    # Charge l'image en gardant la transparence
    image = pygame.image.load(dossier / "images" / nom)
    return image.convert_alpha()


# Chargement de l'image de la voiture avant la boucle
voiture = charger("polaire.png")


# Couleurs au format RGB
herbe = (76, 208, 56)
bitume = (100, 100, 100)
bordure = (255, 232, 0)
blanc = (255, 255, 255)


def dessiner_route(ecran, distance):
    # Fond vert puis route grise et bordures jaunes
    ecran.fill(herbe)
    pygame.draw.rect(ecran, bitume, (510, 0, 900, 1080))
    pygame.draw.rect(ecran, bordure, (490, 0, 24, 1080))
    pygame.draw.rect(ecran, bordure, (1406, 0, 24, 1080))

    # Decallage repetitif des pointilles blancs (motif de 240 px)
    decalage = distance % 240

    # Dessin des lignes blanches qui defilent vers le bas
    for haut in range(-240, 1080, 240):
        position = haut + decalage
        pygame.draw.rect(ecran, blanc, (810 - 12, position, 24, 120))
        pygame.draw.rect(ecran, blanc, (1110 - 12, position, 24, 120))
