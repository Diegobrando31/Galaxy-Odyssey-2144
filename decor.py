"""Décor de l'autoroute suspendue. Tout est dessiné derrière le joueur."""
from math import exp, pi, cos
from pathlib import Path

import pygame


DOSSIER = Path(__file__).resolve().parent / 'decors'
CYAN = (0, 208, 255)
ROSE = (255, 40, 178)
METAL = (12, 21, 37)


def intensite(couleur, facteur):
    return tuple(round(c * facteur) for c in couleur)


def panorama(noms, largeur, hauteur, fondu):
    """Assembler les images au chargement, en raccordant aussi la fin au début."""
    fond = pygame.Surface((largeur, hauteur * len(noms))).convert()
    fins = []
    for i, nom in enumerate(noms):
        image = pygame.image.load(str(DOSSIER / nom)).convert()
        image = pygame.transform.smoothscale(image, (largeur, hauteur + fondu))
        fond.blit(image, (0, i * hauteur), (0, 0, largeur, hauteur))
        fins.append(image.subsurface((0, hauteur, largeur, fondu)).copy())

    # Les extrémités se recouvrent progressivement pour éviter une coupure nette.
    for i, fin in enumerate(fins):
        y = (i + 1) * hauteur % fond.get_height()
        for ligne in range(fondu):
            fin.set_alpha(round(255 * (1 + cos(pi * ligne / fondu)) / 2))
            fond.blit(fin, (0, y + ligne), (0, ligne, largeur, 1))
    return fond


def defiler(ecran, image, x, distance):
    """À la fin de la bande, sa première ligne reprend juste après la dernière."""
    y = distance % image.get_height()
    ecran.blit(image, (x, y))
    if y:
        ecran.blit(image, (x, y - image.get_height()))


def halo(largeur, hauteur, couleur):
    # Un dégradé elliptique adoucit l’ombre sous la voiture.
    reflet = pygame.Surface((largeur, hauteur)).convert()
    for i in range(100, 0, -1):
        zone = pygame.Rect(0, 0, largeur * i // 100, hauteur * i // 100)
        zone.center = reflet.get_rect().center
        pygame.draw.ellipse(reflet, intensite(couleur, (1 - (i/100)**2)**3), zone)
    return reflet


def glissiere(couleur):
    """Un module de 480 pixels avec des plaques de métal et un tube lumineux."""
    mur = pygame.Surface((80, 480)).convert()
    mur.fill((4, 9, 20))
    for x, largeur, teinte in [
        (2, 1, (71, 100, 129)), (5, 6, (24, 39, 61)), (8, 1, (65, 87, 107)),
        (15, 42, (17, 26, 44)), (58, 2, (69, 86, 109)), (65, 12, (33, 54, 74)),
    ]:
        mur.fill(teinte, (x, 0, largeur, 480))

    # Plaques biseautées, attaches et réflecteurs sur la partie extérieure.
    for y in range(0, 480, 120):
        plaque = [(15, y+1), (44, y+1), (55, y+12), (55, y+117),
                  (26, y+117), (15, y+106)]
        pygame.draw.polygon(mur, (34, 52, 74), plaque)
        pygame.draw.lines(mur, (76, 97, 122), False, plaque[:3], 2)
        pygame.draw.lines(mur, (6, 11, 24), False, plaque[2:], 3)
        for h in (y+12, y+103):
            pygame.draw.circle(mur, (10, 18, 30), (34, h), 4)
            pygame.draw.circle(mur, (103, 125, 141), (34, h-1), 2)
        for h in range(y+21, y+94, 10):
            pygame.draw.line(mur, (10, 22, 38), (20, h), (49, h+6), 4)
    for y in (0, 240):
        pygame.draw.rect(mur, METAL, (12, y+15, 44, 85), border_radius=6)
        for h in (y+24, y+46, y+68):
            pygame.draw.polygon(mur, couleur, [(20,h+12),(34,h),(48,h+12),
                                                (48,h+20),(34,h+8),(20,h+20)])
        mur.fill(couleur, (7, y+138, 4, 78))

    # Rétroéclairage du rail et interruptions courtes entre les sections.
    for x in range(15, 80):
        force = 0.60 * exp(-abs(x - 69) / 11)
        mur.fill(intensite(couleur, force), (x, 0, 1, 480), pygame.BLEND_RGB_ADD)
    for y in (0, 240):
        mur.fill(couleur, (63, y+5, 12, 230))
        mur.fill((235, 254, 255), (67, y+8, 4, 224))
    return mur


def balise(largeur, hauteur):
    """Marquage lumineux dont le centre reste exactement entre les deux voies."""
    trait = pygame.Surface((largeur + 64, hauteur + 64)).convert()
    centre = trait.get_rect().center
    for marge in range(32, -1, -1):
        rect = pygame.Rect(0, 0, largeur + 2*marge, hauteur + 2*marge)
        rect.center = centre
        pygame.draw.rect(trait, intensite((12, 62, 95), exp(-marge / 7)),
                         rect, border_radius=marge+4)
    pygame.draw.rect(trait, (74, 152, 187), (34, 32, largeur-4, hauteur), border_radius=4)
    pygame.draw.rect(trait, (161, 206, 214), (37, 34, largeur-10, hauteur-4), border_radius=2)
    return trait


def creer_piste(largeur_route, largeur_marqueur, hauteur_marqueur):
    # Huit intervalles complets gardent le rythme de 120 pixels de trait et 120 de vide.
    hauteur = 16 * hauteur_marqueur
    piste = pygame.Surface((largeur_route + 160, hauteur)).convert()
    sol = panorama(['asphalte.png'], largeur_route, hauteur, 96)
    piste.blit(sol, (80, 0))
    for droite, couleur in enumerate((CYAN, ROSE)):
        mur = glissiere(couleur)
        if droite:
            mur = pygame.transform.flip(mur, True, False)
        x = piste.get_width() - 80 if droite else 0
        for y in range(0, hauteur, mur.get_height()):
            piste.blit(mur, (x, y))

        # Éclairage rasant, plus intense au pied de la glissière.
        for d in range(135):
            x = 80 + (largeur_route - 1 - d if droite else d)
            reflet = intensite(couleur, 0.37 * exp(-d / 34))
            piste.fill(reflet, (x, 0, 1, hauteur), pygame.BLEND_RGB_ADD)
        x = 80 + (largeur_route - 24 if droite else 20)
        piste.fill(intensite(couleur, .55), (x, 0, 4, hauteur), pygame.BLEND_RGB_ADD)

    # La lueur dépasse le bord supérieur. On la reporte en bas pour boucler.
    trait = balise(largeur_marqueur, hauteur_marqueur)
    for voie in (1, 2):
        x = 80 + voie * largeur_route // 3 - trait.get_width() // 2
        for y in range(0, hauteur + 1, hauteur_marqueur * 2):
            piste.blit(trait, (x, y - 32), special_flags=pygame.BLEND_RGB_ADD)
    return piste


def eclairage(angle_max):
    # Deux faisceaux de phares. La lumière se disperse et diminue vers l'avant.
    feux = pygame.Surface((284, 240)).convert()
    for y in range(240):
        distance = 239 - y
        ouverture = 12 + distance * 0.21
        puissance = (y / 239) ** 1.6 * min(1, distance / 14)
        for x in range(284):
            ecart = abs(x - 142) - (42 + distance * 0.07)
            force = puissance * exp(-(ecart / ouverture) ** 2)
            feux.set_at((x, y), intensite((55, 102, 144), force))
    return {a: pygame.transform.rotate(feux, a) for a in range(-angle_max, angle_max + 1)}


def metro(largeur):
    """Le train passe d'un quartier à l'autre, sous la route du joueur."""
    pont = pygame.Surface((largeur, 76), pygame.SRCALPHA)
    for y, h, teinte in [(9, 67, (1, 5, 16, 115)), (4, 60, METAL), (6, 2, (79, 128, 164)),
                         (12, 44, (26, 42, 63)), (51, 2, (61, 102, 141)), (57, 2, (6, 132, 190))]:
        pont.fill(teinte, (0, y, largeur, h))
    for x in range(0, largeur, 20):
        pont.fill((9, 20, 42), (x, 13, 5, 36))
        if x % 100 == 0:
            pont.fill((95, 231, 255), (x, 56, 38, 4))
    for y in (16, 43):
        pont.fill((64, 87, 111), (0, y, largeur, 5))
        pont.fill((107, 172, 207), (0, y, largeur, 1))

    # Le PNG transparent est ajusté à la largeur des rails une seule fois.
    train = pygame.image.load(str(DOSSIER / 'metro.png')).convert_alpha()
    train = train.subsurface(train.get_bounding_rect(min_alpha=96))
    taille = train.get_rect().fit(pygame.Rect(0, 0, 660, 51)).size
    rame = pygame.transform.smoothscale(train, taille)
    return pont, rame


class Decor:
    HAUTEUR_QUARTIER = 1320

    def __init__(self, ecran, route, largeur_marqueur, hauteur_marqueur, angle_max):
        # La route garde sa largeur de 900 pixels. Les garde-corps sont à l'extérieur.
        self.x = route[0] - 80
        self.piste = creer_piste(route[2], largeur_marqueur, hauteur_marqueur)
        quartiers = panorama(['ville.png', 'baie.png', 'jardins.png'],
                             2 * self.x, self.HAUTEUR_QUARTIER, 144)
        # Atténuer l'arrière-plan pour que les voitures se détachent de la ville.
        quartiers.fill((163, 177, 201), special_flags=pygame.BLEND_RGB_MULT)
        self.vues = []
        for cote in range(2):
            vue = quartiers.subsurface((cote*self.x, 0, self.x, quartiers.get_height()))
            for d in range(90):
                x = d if cote else self.x - 1 - d
                ombre = round(255 - 175 * exp(-d / 29))
                vue.fill((ombre, ombre, ombre), (x, 0, 1, vue.get_height()), pygame.BLEND_RGB_MULT)
            self.vues.append(vue)

        # Les faisceaux suivent le braquage, tous les angles sont préparés à l'avance.
        self.phares = eclairage(angle_max)
        self.ombre = halo(204, 330, (26, 30, 32))
        self.pont, self.rame = metro(ecran.get_width())

    def dessiner(self, ecran, distance, joueur):
        # Les quartiers en contrebas avancent quatre fois moins vite. Les rails,
        # le bitume et les pointillés avancent tous à la vitesse initiale du jeu.
        fond_y = distance // 4 - 144
        defiler(ecran, self.vues[0], 0, fond_y)
        defiler(ecran, self.vues[1], ecran.get_width() - self.x, fond_y)
        # À chaque raccord de quartier, le métro traverse sous le viaduc.
        # Sa position horizontale est liée à celle de sa voie dans le panorama.
        y = (fond_y + 72) % self.HAUTEUR_QUARTIER
        if y > self.HAUTEUR_QUARTIER - 80:
            y -= self.HAUTEUR_QUARTIER
        x = round(y * 2.3) - 620
        ecran.blit(self.pont, (0, y - 34))
        ecran.blit(self.rame, self.rame.get_rect(midleft=(x, y)))
        defiler(ecran, self.piste, self.x, distance)

        ombre = self.ombre.get_rect(center=joueur.rect.center)
        ecran.blit(self.ombre, ombre, special_flags=pygame.BLEND_RGB_SUB)
        angle = round(joueur.angle)
        faisceau = self.phares[angle]
        centre = pygame.Vector2(0, -222).rotate(-angle) + joueur.rect.center
        ecran.blit(faisceau, faisceau.get_rect(center=centre), special_flags=pygame.BLEND_RGB_ADD)

        # Conserver le score à sa place et le rendre lisible sur tous les décors.
        pygame.draw.polygon(ecran, (7, 17, 32), [(115,824),(369,824),(385,840),
                                                (385,896),(131,896),(115,880)])
        pygame.draw.lines(ecran, CYAN, False, [(115,855),(115,880),(131,896),(224,896)], 3)
        pygame.draw.lines(ecran, CYAN, False, [(275,824),(369,824),(385,840),(385,865)], 3)
