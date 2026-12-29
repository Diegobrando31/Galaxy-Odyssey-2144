import random
from pathlib import Path
import pygame

# Initialisation de pygame et creation de la fenetre
pygame.init()
ecran = pygame.display.set_mode((1920, 1080))
pygame.display.set_caption("Jeu de voiture")

# Horloge pour limiter le nombre d'images par seconde 
horloge = pygame.time.Clock()
ips = 120
vitesse = 4
distance = 0  # distance parcourue par la route en pixels

# Coordonnees des 3 voies (indices 0, 1, 2 dans la liste)
voies = [660, 960, 1260]
voie = 1            # voie de depart (au milieu)
x = voies[voie]     # position horizontale de depart
y = 860             # position verticale fixe de la voiture
repere = x          # point invisible suivi par la voiture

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

    # Decalage repetitif des pointilles blancs (motif de 240 px)
    decalage = distance % 240

    # Dessin des lignes blanches qui defilent vers le bas
    for haut in range(-240, 1080, 240):
        position = haut + decalage
        pygame.draw.rect(ecran, blanc, (810 - 12, position, 24, 120))
        pygame.draw.rect(ecran, blanc, (1110 - 12, position, 24, 120))


# Boucle principale du jeu
while en_cours:

    # Temps ecoule entre deux images (plafonne a 25 ms)
    duree = horloge.tick(ips)
    if duree > 25:
        duree = 25

    # Gestion des evenements (fermeture et touches)
    for evenement in pygame.event.get():
        if evenement.type == pygame.QUIT:
            en_cours = False

        if evenement.type == pygame.KEYDOWN:
            touche = evenement.key

            # Changer de voie sans sortir des bornes 0..2
            if touche == pygame.K_LEFT and voie > 0:
                voie = voie - 1
            elif touche == pygame.K_RIGHT and voie < 2:
                voie = voie + 1

    # Deplacement fluide de la voiture vers la voie cible
    cible = voies[voie]
    part = duree / 50
    repere = repere + (cible - repere) * part
    x = x + (repere - x) * part

    # Arret net au centre quand on est tres proche
    if abs(cible - x) < 0.5 and abs(cible - repere) < 0.5:
        x = cible
        repere = cible

    # Mise a jour de la route et affichage des elements
    distance = distance + vitesse * 2
    dessiner_route(ecran, distance)

    image = voiture

    # Placement de la voiture centre sur (round(x), y)
    cadre = image.get_rect()
    cadre.center = (round(x), y)
    ecran.blit(image, cadre)

    # Affichage du score
    texte = police.render("Score: " + str(score), True, (255, 255, 255))
    cadre_score = texte.get_rect()
    cadre_score.center = (250, 860)
    ecran.blit(texte, cadre_score)

    # Rafraichissement de l'ecran
    pygame.display.update()

    # Boucle d'attente en fin de partie (Y pour rejouer, N pour quitter)
    while fin_de_partie:
        horloge.tick(ips)
        for evenement in pygame.event.get():
            if evenement.type == pygame.QUIT:
                fin_de_partie = False
                en_cours = False
            if evenement.type == pygame.KEYDOWN:
                if evenement.key == pygame.K_y:
                    # Reinitialisation des variables
                    fin_de_partie = False
                    score = 0
                    vitesse = 4
                    voie = 1
                    x = voies[voie]
                    repere = x
                elif evenement.key == pygame.K_n:
                    fin_de_partie = False
                    en_cours = False

pygame.quit()
