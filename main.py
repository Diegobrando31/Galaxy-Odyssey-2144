import random
import pygame
from pygame.locals import *

pygame.init()

# créer la fenêtre 
largeur = 1920
hauteur = 1080
taille_ecran = (largeur, hauteur)
ecran = pygame.display.set_mode(taille_ecran)
pygame.display.set_caption('Jeu de voiture')

# couleurs
gris = (100, 100, 100)
vert = (76, 208, 56)
rouge = (200, 0, 0)
blanc = (255, 255, 255)
jaune = (255, 232, 0)

# tailles de la route et des marquages 
largeur_route = 900
largeur_marqueur = 24
hauteur_marqueur = 120

# coordonnées des voies 
voie_gauche = 660
voie_centre = 960
voie_droite = 1260
voies = [voie_gauche, voie_centre, voie_droite]

# route et bordures
route = (510, 0, largeur_route, hauteur)
bordure_gauche = (490, 0, largeur_marqueur, hauteur)
bordure_droite = (1406, 0, largeur_marqueur, hauteur)

# pour animer le déplacement des marquages de voie
deplacement_marqueur_y = 0

# coordonnées de départ du joueur
joueur_x = voie_centre
joueur_y = 860

# paramètres d'images par seconde
horloge = pygame.time.Clock()
ips = 120

# paramètres du jeu
fin_de_partie = False
vitesse = 4
score = 0


class Vehicule(pygame.sprite.Sprite):

    def __init__(self, image, x, y):
        pygame.sprite.Sprite.__init__(self)

        # réduire l'image pour qu'elle tienne bien dans une voit
        echelle_image = 135 / image.get_rect().width
        nouvelle_largeur = image.get_rect().width * echelle_image
        nouvelle_hauteur = image.get_rect().height * echelle_image
        self.image = pygame.transform.scale(
            image, (int(nouvelle_largeur), int(nouvelle_hauteur))
        )

        self.rect = self.image.get_rect()
        self.rect.center = [x, y]


class VoitureJoueur(Vehicule):

    def __init__(self, x, y):
        image = pygame.image.load('images/car.png')
        super().__init__(image, x, y)


# groupe de sprites du joueur
groupe_joueur = pygame.sprite.Group()

# créer la voiture du joueur
joueur = VoitureJoueur(joueur_x, joueur_y)
groupe_joueur.add(joueur)

# boucle du jeu
en_cours = True
while en_cours:

    horloge.tick(ips)

    for evenement in pygame.event.get():
        if evenement.type == QUIT:
            en_cours = False

        # déplacer la voiture du joueur avec les flèches gauche/droite 
        if evenement.type == KEYDOWN:

            if evenement.key == K_LEFT and joueur.rect.center[0] > voie_gauche:
                joueur.rect.x -= 300
            elif evenement.key == K_RIGHT and joueur.rect.center[0] < voie_droite:
                joueur.rect.x += 300

    # dessiner l'herbe
    ecran.fill(vert)

    # dessiner la route
    pygame.draw.rect(ecran, gris, route)

    # dessiner les bordures
    pygame.draw.rect(ecran, jaune, bordure_gauche)
    pygame.draw.rect(ecran, jaune, bordure_droite)

    # dessiner les marquages de voie
    deplacement_marqueur_y += vitesse * 2
    if deplacement_marqueur_y >= hauteur_marqueur * 2:
        deplacement_marqueur_y = 0
    for y in range(hauteur_marqueur * -2, hauteur, hauteur_marqueur * 2):
        pygame.draw.rect(
            ecran,
            blanc,
            (
                810 - largeur_marqueur // 2,
                y + deplacement_marqueur_y,
                largeur_marqueur,
                hauteur_marqueur,
            ),
        )
        pygame.draw.rect(
            ecran,
            blanc,
            (
                1110 - largeur_marqueur // 2,
                y + deplacement_marqueur_y,
                largeur_marqueur,
                hauteur_marqueur,
            ),
        )

    # dessiner la voiture du joueur
    groupe_joueur.draw(ecran)

    # afficher le score 
    police = pygame.font.Font(pygame.font.get_default_font(), 36)
    texte = police.render('Score: ' + str(score), True, blanc)
    rect_texte = texte.get_rect()
    rect_texte.center = (250, 860)
    ecran.blit(texte, rect_texte)

    pygame.display.update()

    # attendre la réponse de l'utilisateur pour rejouer ou quitter
    while fin_de_partie:

        horloge.tick(ips)

        for evenement in pygame.event.get():

            if evenement.type == QUIT:
                fin_de_partie = False
                en_cours = False

            # récupérer la réponse de l'utilisateur 
            if evenement.type == KEYDOWN:
                if evenement.key == K_y:
                    # réinitialiser le jeu
                    fin_de_partie = False
                    vitesse = 4
                    score = 0
                    joueur.rect.center = [joueur_x, joueur_y]
                elif evenement.key == K_n:
                    # quitter les boucles
                    fin_de_partie = False
                    en_cours = False

pygame.quit()
