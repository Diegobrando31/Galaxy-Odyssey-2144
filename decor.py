# DÉCOR DE LA ROUTE
# main.py appelle dessiner une fois par image. On commence par le fond.
# Chaque objet que l'on dessine ensuite recouvre ce qui se trouve dessous.

from pathlib import Path
import pygame

# __file__ désigne ce fichier. Son dossier contient les images du jeu.
dossier = Path(__file__).resolve().parent

# Dans l'archive, les étapes partagent les mêmes images pour gagner de la place.
# Depuis versions/M02, par exemple, on remonte deux fois pour trouver jeu.
if not (dossier / "images").is_dir():
    dossier = dossier.parent.parent / "jeu"


def charger(nom):
    # On prépare les éléments du décor avant le premier tour de boucle.
    # Cela évite de relire les fichiers à chaque image.
    image = pygame.image.load(dossier / "decors" / nom)
    return image.convert()


bitume = charger("bitume.png")

nuit = (8, 15, 33)
cyan = (0, 208, 255)
rose = (255, 40, 178)
blanc = (255, 255, 255)


def dessiner_route(ecran, distance):
    # Le bitume est une image de 900 pixels de large et 1920 de haut.
    # Si elle descend de 8 pixels, un espace vide apparaît tout en haut.
    # La deuxième copie commence à 8 - 1920 et remplit exactement cet espace.
    haut = distance % 1920
    ecran.blit(bitume, (510, haut))
    ecran.blit(bitume, (510, haut - 1920))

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
