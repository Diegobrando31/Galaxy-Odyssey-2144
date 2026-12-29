import random  # Génération de nombres aléatoires
from math import cos, exp, pi, sin  # Fonctions mathématiques utilisées
from pathlib import Path  # Gestion des chemins de fichiers

import pygame  # Bibliothèque principale pour le jeu 2D
from pygame.locals import *  # Constantes pygame (touches, événements)
from PIL import Image, ImageOps, ImageSequence  # Lecture des GIF et images
from decor import Decor  # Décor de la route (module local)

pygame.mixer.pre_init(44100, -16, 2, 512)  # Configure l'audio avant l'init
pygame.init()  # Initialise pygame
pygame.mixer.init()  # Démarre le mixer audio

# ---------- Fenêtre ----------
largeur, hauteur = 1920, 1080  # Dimensions de la fenêtre
ecran = pygame.display.set_mode((largeur, hauteur))  # Crée la fenêtre
pygame.display.set_caption('Jeu de voiture')  # Titre de la fenêtre
blanc = (255, 255, 255)  # Couleur blanche

# ---------- Route et voies ----------
largeur_marqueur, hauteur_marqueur = 24, 120  # Taille des traits de la route
voies = [660, 960, 1260]  # Positions X des 3 voies
route = (510, 0, 900, hauteur)  # Rectangle de la route
deplacement_marqueur_y = 0  # Décalage vertical des marqueurs
joueur_x, joueur_y = voies[1], 860  # Position de départ du joueur
horloge, ips = pygame.time.Clock(), 120  # Horloge et FPS visés

# ---------- État du jeu ----------
fin_de_partie = False  # Indique si la partie est terminée
vitesse, score, pieces_collectees = 4, 0, 0  # Vitesse, score et pièces
PV_MAX, DEGATS_COLLISION, DEGATS_METEORITE = 100, 25, 30  # Vie et dégâts
DUREE_INVULNERABILITE, MAX_METEORITES = 1.0, 2  # Invulnérabilité et limite météorites
joueur_pv, meteo_timer = PV_MAX, 6.0  # Vie actuelle et délai météorite
invulnerable_timer = flash_timer = shake_timer = shake_intensite = 0.0  # Timers d'effets
NB_VOITURES_FACE, meteorites = 4, []  # Nombre d'adversaires et liste météorites

DOSSIER_JEU = Path(__file__).resolve().parent  # Dossier du script
DOSSIER_ASSETS, DOSSIER_DECOR = DOSSIER_JEU / 'assets', DOSSIER_JEU / 'decor'  # Dossiers de fichiers

font_base = pygame.font.get_default_font()  # Police par défaut
police_score = pygame.font.Font(font_base, 36)  # Police du score
police_pieces = pygame.font.Font(font_base, 26)  # Police des pièces
police_pv = pygame.font.Font(font_base, 24)  # Police des PV
police_go = pygame.font.Font(font_base, 72)  # Police du GAME OVER
police_alerte = pygame.font.Font(font_base, 48)  # Police du "!" d'alerte


def trouver_fichier(nom):
    """Cherche un fichier dans assets ou decor."""
    for d in (DOSSIER_ASSETS, DOSSIER_DECOR):  # Parcourt les deux dossiers
        if (d / nom).exists():  # Si le fichier existe
            return d / nom  # Renvoie son chemin
    return DOSSIER_ASSETS / nom  # Chemin par défaut dans assets


def charger_son(nom, volume):
    """Charge un effet sonore depuis assets ou decor."""
    chemin = trouver_fichier(nom)  # Cherche le fichier audio
    if chemin.exists():  # Si le fichier existe
        son = pygame.mixer.Sound(str(chemin))  # Charge le son
        son.set_volume(volume)  # Règle le volume
        return son  # Renvoie l'objet Sound
    print(f"[Audio] Fichier {nom} introuvable")  # Prévient si absent
    return None  # Renvoie None


def lancer_musique_jeu():
    """Charge et joue en boucle la musique de fond."""
    chemin = trouver_fichier('son_jeu.mp3')  # Cherche la musique
    if chemin.exists():  # Si le fichier existe
        pygame.mixer.music.load(str(chemin))  # Charge la musique
        pygame.mixer.music.set_volume(0.16)  # Règle le volume bas
        pygame.mixer.music.play(-1)  # Joue en boucle


son_collision = charger_son('damage.wav', 0.9)  # Son de collision
son_piece = charger_son('coin_colect.mp3', 1.0)  # Son de ramassage de pièce
son_go = charger_son('game_over.wav', 0.85)  # Son de fin de partie


def construire_masque(surface, seuil_alpha=185, erosions=2):
    """Crée un masque de collision érodé fidèle aux contours."""
    masque = pygame.mask.from_surface(surface, seuil_alpha)  # Masque brut
    w, h = surface.get_size()  # Dimensions de l'image
    erode = masque.copy()  # Copie pour érosion
    for _ in range(erosions):  # Répète l'érosion
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):  # 4 directions voisines
            m = pygame.mask.Mask((w, h), fill=False)  # Masque temporaire
            m.draw(erode, (dx, dy))  # Décale le masque
            m.invert()  # Inverse pour garder les bords
            erode.erase(m, (0, 0))  # Retire les pixels de bord
        if erode.count() < 20:  # Sécurité si trop petit
            return masque  # Renvoie le masque brut
    return erode  # Renvoie le masque érodé


def collision_masques(rect_a, masque_a, rect_b, masque_b):
    """Teste la collision pixel-perfect entre deux objets."""
    if not rect_a.colliderect(rect_b):  # Test rapide par rectangles
        return False  # Pas de collision
    return masque_a.overlap(masque_b, (rect_b.left - rect_a.left, rect_b.top - rect_a.top)) is not None  # Chevauchement pixels


def creer_trainee(teinte, longueur):
    """Crée un ruban lumineux néon de la couleur et longueur données."""
    ruban = pygame.Surface((41, longueur), pygame.SRCALPHA)  # Surface transparente
    for y in range(longueur):  # Pour chaque ligne
        intensite = 1 - y / longueur  # Intensité décroissante
        for x in range(-20, 21):  # Pour chaque colonne
            dist = x / (0.4 + 0.6 * intensite)  # Distance au centre ajustée
            coeur, halo = exp(-(dist / 4) ** 2), exp(-(dist / 12) ** 2)  # Cœur et halo
            couleur = tuple(int(c + (255 - c) * coeur * 0.88) for c in teinte)  # Teinte éclaircie
            ruban.set_at((20 + x, y), (*couleur, int(255 * intensite * min(1, coeur + 0.65 * halo))))  # Écrit le pixel
    return ruban  # Renvoie le ruban


def decouper_planche_piece(surface):
    """Découpe coin.png en faces avant/arrière et tranches."""
    w, h = surface.get_size()  # Dimensions de la planche

    def extraire(rx, ry, rw, rh, taille):
        """Extrait, rogne et redimensionne une zone relative."""
        rect = pygame.Rect(int(w * rx), int(h * ry), int(w * rw), int(h * rh)).clip(surface.get_rect())  # Zone en pixels
        zone = surface.subsurface(rect).copy()  # Copie la zone
        cadre = zone.get_bounding_rect(min_alpha=24)  # Cadre visible
        if cadre.width > 1 and cadre.height > 1:  # Si non vide
            zone = zone.subsurface(cadre).copy()  # Rogne les bords
        return pygame.transform.smoothscale(zone, taille)  # Redimensionne

    return (  # Renvoie les 4 vues
        extraire(0.03, 0.02, 0.46, 0.45, (42, 42)),  # Face avant
        extraire(0.51, 0.02, 0.46, 0.45, (42, 42)),  # Face arrière
        extraire(0.06, 0.64, 0.16, 0.33, (11, 118)),  # Tranche gauche
        extraire(0.24, 0.64, 0.16, 0.33, (11, 118)),  # Tranche droite
    )


class PieceACollecter(pygame.sprite.Sprite):
    """Pièce qui tourne en 3D (face, tranche, dos, tranche)."""

    VUES = None  # Sprites partagés

    def __init__(self, x, y, phase=0.0):
        """Crée une pièce à la position donnée."""
        super().__init__()  # Initialise le Sprite
        if PieceACollecter.VUES is None:  # Si pas encore chargée
            planche = pygame.image.load(str(trouver_fichier('coin.png'))).convert_alpha()  # Charge coin.png
            PieceACollecter.VUES = decouper_planche_piece(planche)  # Découpe la planche
        self.avant, self.arriere, self.tranche_a, self.tranche_b = PieceACollecter.VUES  # Stocke les vues
        self.x_base, self.y_base, self.angle = float(x), float(y), phase  # Position et angle
        self.image = self.avant  # Image affichée
        self.rect = self.image.get_rect(center=(int(x), int(y)))  # Rectangle
        self.effet_timer, self.effet_pos = 0.0, (0, 0)  # Effet de ramassage

    def reinitialiser_devant(self, pieces, voitures):
        """Replace la pièce devant le joueur, loin des obstacles."""
        for _ in range(16):  # Jusqu'à 16 essais
            voie, yc = random.choice(voies), random.randint(-1500, -240)  # Position candidate
            ok_v = all(not (v.rect.centerx == voie and abs(v.rect.centery - yc) < 280) for v in voitures)  # Loin des voitures
            ok_p = all(p is self or not (abs(p.x_base - voie) < 20 and abs(p.y_base - yc) < 280) for p in pieces)  # Loin des pièces
            if ok_v and ok_p:  # Si libre
                break  # Garde cette position
        self.x_base, self.y_base, self.angle = float(voie), float(yc), random.uniform(0, 2 * pi)  # Applique la position
        self.rect.center = (round(self.x_base), round(self.y_base))  # Met à jour le rect

    def mettre_a_jour(self, dt, vitesse_route, pieces, voitures):
        """Fait avancer et tourner la pièce puis met à jour son masque."""
        self.effet_timer = max(0.0, self.effet_timer - dt)  # Réduit le timer d'effet
        self.angle = (self.angle + 4.2 * dt) % (2 * pi)  # Rotation continue
        self.y_base += vitesse_route * 2.4 * dt * 120  # Descente avec le trafic
        if self.y_base - 80 > joueur_y + 140:  # Si sortie en bas
            self.reinitialiser_devant(pieces, voitures)  # Replace en haut
        c = cos(self.angle)  # Cosinus pour l'effet 3D
        if abs(c) < 0.22:  # Vue de tranche
            tranche = self.tranche_a if sin(self.angle) >= 0 else self.tranche_b  # Choix de la tranche
            self.image = pygame.transform.smoothscale(tranche, (12, int(42 * (0.94 + 0.06 * abs(sin(self.angle))))))  # Tranche
        else:  # Vue de face ou dos
            self.image = pygame.transform.smoothscale(self.avant if c >= 0 else self.arriere, (max(10, int(42 * abs(c))), 42))  # Face écrasée
        self.rect = self.image.get_rect(center=(round(self.x_base), round(self.y_base)))  # Met à jour le rect
        self.mask = construire_masque(self.image, 150, 1)  # Met à jour le masque

    def dessiner_halo_et_effet(self, surface):
        """Dessine le halo bleu et l'anneau de ramassage."""
        halo = pygame.Surface((56, 56), pygame.SRCALPHA)  # Surface du halo
        pygame.draw.circle(halo, (0, 205, 255, 34), (28, 28), 22)  # Cercle bleu léger
        surface.blit(halo, halo.get_rect(center=self.rect.center))  # Affiche le halo
        if self.effet_timer > 0:  # Si effet actif
            t = 1.0 - self.effet_timer / 0.35  # Progression de l'anneau
            r = max(4, int(12 + t * 28))  # Rayon grandissant
            anneau = pygame.Surface((r * 2 + 8, r * 2 + 8), pygame.SRCALPHA)  # Surface de l'anneau
            pygame.draw.circle(anneau, (60, 235, 255), (r + 4, r + 4), r, min(3, r))  # Dessine l'anneau
            anneau.set_alpha(max(0, min(255, int(220 * (1.0 - t)))))  # Fondu de transparence
            surface.blit(anneau, anneau.get_rect(center=self.effet_pos))  # Affiche l'anneau


COULEURS_TRAINEES = [(0, 216, 255), (255, 70, 5), (255, 162, 0), (255, 0, 159), (114, 255, 0), (0, 108, 255)]  # Couleurs néon
_CACHE_TRAINEES = {}  # Cache des traînées adverses


class VoitureFace(pygame.sprite.Sprite):
    """Voiture adverse qui arrive en sens inverse."""

    FICHIERS = [f'v{i}.png' for i in range(1, 7)]  # Fichiers v1.png à v6.png

    def __init__(self, x, y, idx, taille):
        """Crée une voiture adverse à la position donnée."""
        super().__init__()  # Initialise le Sprite
        idx %= len(self.FICHIERS)  # Indice valide
        brute = pygame.image.load(str(trouver_fichier(self.FICHIERS[idx]))).convert_alpha()  # Charge l'image
        w, h = brute.get_size()  # Dimensions
        rognee = brute.subsurface(pygame.Rect(48, 36, max(1, w - 96), max(1, h - 64))).copy()  # Retire les bords
        face = pygame.transform.rotate(rognee, 180)  # Retourne face au joueur
        self.image = pygame.transform.smoothscale(face, taille)  # Redimensionne
        self.rect = self.image.get_rect(center=[x, y])  # Position initiale
        self.mask = construire_masque(self.image, 185, 2)  # Masque de collision
        self.vitesse_relative = vitesse * 1.4  # Vitesse propre
        self.depasse_compte, self.temps = False, random.uniform(0, 10)  # État et scintillement
        if idx not in _CACHE_TRAINEES:  # Si traînée pas encore en cache
            _CACHE_TRAINEES[idx] = pygame.transform.flip(creer_trainee(COULEURS_TRAINEES[idx], 130), False, True)  # Crée et inverse
        self.trainee = _CACHE_TRAINEES[idx]  # Associe la traînée

    def reinitialiser_devant(self, autres):
        """Replace la voiture devant le joueur sur une voie peu occupée."""
        comptes = {v: sum(1 for a in autres if a is not self and a.rect.centerx == v) for v in voies}  # Compte par voie
        voie = random.choice([v for v, c in comptes.items() if c == min(comptes.values())])  # Voie la moins occupée
        yd = random.randint(-1500, -450)  # Hauteur initiale
        for _ in range(14):  # Jusqu'à 14 essais
            if not any(a is not self and ((a.rect.centerx == voie and abs(a.rect.centery - yd) < 620) or abs(a.rect.centery - yd) < 340) for a in autres):  # Espace libre
                break  # Garde la hauteur
            yd -= 420  # Sinon monte plus haut
        self.rect.center, self.depasse_compte = [voie, yd], False  # Applique la position

    def mettre_a_jour(self, dt, vitesse_route, autres):
        """Fait descendre la voiture et la replace quand elle sort."""
        self.temps += dt  # Avance l'animation
        self.rect.centery += int(round((vitesse_route + self.vitesse_relative) * dt * 120))  # Déplacement vertical
        if self.rect.top > joueur_y + 120:  # Si sortie en bas
            self.reinitialiser_devant(autres)  # Replace en haut

    def dessiner_trainees(self, surface):
        """Dessine les deux traînées néon derrière la voiture."""
        self.trainee.set_alpha(round(235 + 20 * sin(4 * pi * self.temps)))  # Scintillement
        dx, y = int(self.rect.width * 0.15), self.rect.top + 12  # Écart et départ
        for x in (self.rect.centerx - dx, self.rect.centerx + dx):  # Gauche et droite
            surface.blit(self.trainee, self.trainee.get_rect(midbottom=(x, y)))  # Affiche la traînée


class Meteorite:
    """Météorite : alerte, chute (GIF), puis fumée (GIF) après l'impact."""

    DUREE_ALERTE, DUREE_CHUTE, DUREE_EXPLOSION = 1.2, 0.4, 0.5  # Durées des phases
    DUREE_FUMEE, DUREE_FONDU_FUMEE, HAUTEUR_FUMEE = 3.5, 0.6, 240  # Paramètres de la fumée
    IMAGES = MASQUES = DUREES = FUMEE_IMAGES = FUMEE_DUREES = None  # Ressources partagées

    @classmethod
    def charger_tout(cls):
        """Charge meteorite.gif et fumee.gif."""
        chemin_m = trouver_fichier('meteorite.gif')  # Cherche meteorite.gif
        if chemin_m.exists():  # Si trouvé
            imgs, msks, durs = [], [], []  # Listes temporaires
            for f in ImageSequence.Iterator(Image.open(str(chemin_m))):  # Chaque image du GIF
                rgba = f.convert('RGBA')  # Convertit en RGBA
                s = pygame.transform.smoothscale(pygame.image.fromstring(rgba.tobytes(), rgba.size, 'RGBA').convert_alpha(), (140, 140))  # Redimensionne
                imgs.append(s)  # Ajoute l'image
                msks.append(construire_masque(s, 150, 1))  # Ajoute le masque
                durs.append(max(0.02, f.info.get('duration', 60) / 1000))  # Ajoute la durée
            cls.IMAGES, cls.MASQUES, cls.DUREES = imgs, msks, durs  # Stocke les données
        chemin_f = trouver_fichier('fumee.gif')  # Cherche fumee.gif
        if chemin_f.exists():  # Si trouvé
            gif = Image.open(str(chemin_f))  # Ouvre le GIF
            a_alpha = gif.mode in ('RGBA', 'LA') or 'transparency' in gif.info  # Vérifie la transparence
            imgs, durs = [], []  # Listes temporaires
            for f in ImageSequence.Iterator(gif):  # Chaque image du GIF
                rgba = f.convert('RGBA')  # Convertit en RGBA
                if not a_alpha:  # Si fond opaque
                    rgba.putalpha(ImageOps.invert(rgba.convert('L')).point(lambda p: min(255, int(p * 1.8))))  # Rend le blanc transparent
                s = pygame.image.fromstring(rgba.tobytes(), rgba.size, 'RGBA').convert_alpha()  # Crée la surface
                imgs.append(pygame.transform.smoothscale(s, (max(1, int(s.get_width() * cls.HAUTEUR_FUMEE / s.get_height())), cls.HAUTEUR_FUMEE)))  # Redimensionne
                durs.append(max(0.02, f.info.get('duration', 70) / 1000))  # Ajoute la durée
            cls.FUMEE_IMAGES, cls.FUMEE_DUREES = imgs, durs  # Stocke les données

    def __init__(self):
        """Crée une météorite sur une voie au hasard."""
        if Meteorite.IMAGES is None:  # Si pas encore chargée
            Meteorite.charger_tout()  # Charge les GIFs
        self.image, self.mask = Meteorite.IMAGES[0], Meteorite.MASQUES[0]  # Image et masque initiaux
        self.idx_img = self.idx_fum = 0  # Indices d'animation
        self.chrono_img = self.chrono_fum = self.temps_fum = self.timer = self.explosion_timer = 0.0  # Chronos
        self.x, self.cible_y = random.choice(voies), random.randint(300, 760)  # Cible d'impact
        self.depart, self.cible = pygame.Vector2(self.x + 420, self.cible_y - 1100), pygame.Vector2(self.x, self.cible_y)  # Trajectoire
        self.y, self.etat, self.fini, self.impact = float(self.cible_y), 'alerte', False, False  # État initial
        self.explosion_pos = (self.x, self.cible_y)  # Position de l'onde
        self.rect = self.image.get_rect(center=(self.x, -400))  # Rectangle hors écran

    def dangereux(self):
        """Indique si la météorite peut blesser."""
        return self.etat == 'chute' or self.impact  # Dangereuse en chute ou à l'impact

    def exploser(self):
        """Détruit la météorite après contact avec le joueur."""
        self.explosion_pos, self.explosion_timer, self.etat, self.impact = self.rect.center, self.DUREE_EXPLOSION, 'detruit', False  # Passe en détruit

    def mettre_a_jour(self, dt, vitesse_route):
        """Met à jour l'état, la position et les animations."""
        global shake_timer, shake_intensite  # Accès au tremblement
        self.timer, self.impact = self.timer + dt, False  # Avance le chrono
        self.explosion_timer = max(0.0, self.explosion_timer - dt)  # Réduit l'onde
        if Meteorite.IMAGES and self.etat in ('alerte', 'chute'):  # Anime la météorite
            self.chrono_img += dt  # Avance le chrono GIF
            while self.chrono_img >= Meteorite.DUREES[self.idx_img]:  # Changement d'image
                self.chrono_img -= Meteorite.DUREES[self.idx_img]  # Retire la durée
                self.idx_img = (self.idx_img + 1) % len(Meteorite.IMAGES)  # Image suivante
            self.image, self.mask = Meteorite.IMAGES[self.idx_img], Meteorite.MASQUES[self.idx_img]  # Met à jour
        if self.etat == 'alerte' and self.timer >= self.DUREE_ALERTE:  # Fin de l'alerte
            self.etat, self.timer = 'chute', 0.0  # Démarre la chute
        elif self.etat == 'chute':  # Phase de chute
            t = min(1.0, self.timer / self.DUREE_CHUTE)  # Progression
            pos = self.depart.lerp(self.cible, t * t)  # Position accélérée
            self.rect = self.image.get_rect(center=(round(pos.x), round(pos.y)))  # Met à jour le rect
            if t >= 1.0:  # Impact
                self.etat, self.impact, self.explosion_timer = 'rocher', True, self.DUREE_EXPLOSION  # Passe à la fumée
                self.y, self.explosion_pos = float(self.cible_y), (self.x, self.cible_y)  # Fixe la position
                shake_timer, shake_intensite = max(shake_timer, 0.2), max(shake_intensite, 8.0)  # Tremblement
        elif self.etat == 'rocher':  # Phase fumée
            self.y += vitesse_route * dt * 120  # Défile avec la route
            self.temps_fum += dt  # Avance le temps de fumée
            if Meteorite.FUMEE_IMAGES:  # Anime la fumée
                self.chrono_fum += dt  # Avance le chrono GIF
                while self.chrono_fum >= Meteorite.FUMEE_DUREES[self.idx_fum]:  # Changement d'image
                    self.chrono_fum -= Meteorite.FUMEE_DUREES[self.idx_fum]  # Retire la durée
                    self.idx_fum = (self.idx_fum + 1) % len(Meteorite.FUMEE_IMAGES)  # Image suivante
            if self.temps_fum >= self.DUREE_FUMEE or self.y - 200 > hauteur:  # Fin ou sortie
                self.fini = True  # À supprimer
        elif self.etat == 'detruit' and self.explosion_timer <= 0:  # Détruite et onde finie
            self.fini = True  # À supprimer

    def dessiner(self, surface):
        """Dessine la météorite selon son état."""
        if self.etat == 'alerte':  # Phase d'avertissement
            pulse = 0.5 + 0.5 * sin(self.timer * 14)  # Pulsation
            s = pygame.Surface((180, 180), pygame.SRCALPHA)  # Surface d'alerte
            pygame.draw.circle(s, (255, 40, 60, int(50 + 70 * pulse)), (90, 90), 75)  # Disque rouge
            pygame.draw.circle(s, (255, 60, 80, int(140 + 100 * pulse)), (90, 90), 75, 5)  # Contour rouge
            surface.blit(s, s.get_rect(center=(self.x, self.cible_y)))  # Affiche la zone
            pt = police_alerte.render('!', True, (255, 230, 230))  # Point d'exclamation
            surface.blit(pt, pt.get_rect(center=(self.x, self.cible_y)))  # Affiche le "!"
        elif self.etat == 'chute':  # Phase de chute
            d = (self.depart - self.cible).normalize()  # Direction de la traînée
            s = pygame.Surface((500, 500), pygame.SRCALPHA)  # Surface de feu
            for i in range(1, 12):  # 11 cercles de feu
                pygame.draw.circle(s, (255, 150 - i * 8, 20, max(0, 190 - i * 15)), (250 + d.x * i * 22, 250 + d.y * i * 22), max(4, 46 - i * 3))  # Cercle
            surface.blit(s, s.get_rect(center=self.rect.center))  # Affiche la traînée
            surface.blit(self.image, self.rect)  # Affiche la météorite
        elif self.etat == 'rocher' and Meteorite.FUMEE_IMAGES:  # Phase fumée
            frame = Meteorite.FUMEE_IMAGES[self.idx_fum]  # Image courante
            reste = self.DUREE_FUMEE - self.temps_fum  # Temps restant
            frame.set_alpha(max(0, int(255 * reste / self.DUREE_FONDU_FUMEE)) if reste < self.DUREE_FONDU_FUMEE else 255)  # Fondu final
            surface.blit(frame, frame.get_rect(midbottom=(self.x, round(self.y) + 60)))  # Affiche la fumée
        if self.explosion_timer > 0:  # Onde d'impact
            t = 1.0 - self.explosion_timer / self.DUREE_EXPLOSION  # Progression
            r, a = int(25 + t * 110), max(0, int(230 * (1 - t)))  # Rayon et alpha
            s = pygame.Surface((r * 2 + 10, r * 2 + 10), pygame.SRCALPHA)  # Surface
            pygame.draw.circle(s, (255, 140, 30, a // 2), (r + 5, r + 5), r)  # Disque orange
            pygame.draw.circle(s, (255, 220, 120, a), (r + 5, r + 5), r, 6)  # Anneau clair
            surface.blit(s, s.get_rect(center=self.explosion_pos))  # Affiche l'onde


class VoitureJoueur(pygame.sprite.Sprite):
    """Voiture contrôlée par le joueur, avec garage et traînée."""

    REACTIVITE, ANGLE_MAX, LONGUEUR_TRAINEE, PAS_TRAINEE = 19, 14, 96, 8  # Constantes de conduite
    MODELES = [  # Noms exacts des modèles joueur
        ('01_polaire.png', (0.199, 0.956), (0, 216, 255)),  # Polaire
        ('02_braise.png',  (0.118, 0.976), (255, 70, 5)),  # Braise
        ('03_spectre.png', (0.193, 0.982), (255, 0, 159)),  # Spectre
        ('04_venin.png',   (0.074, 0.973), (114, 255, 0)),  # Venin
        ('05_titan.png',   (0.096, 0.975), (255, 162, 0)),  # Titan
        ('06_azur.png',    (0.064, 0.987), (0, 108, 255)),  # Azur
    ]

    def __init__(self, x, y):
        """Prépare le garage et place la voiture."""
        super().__init__()  # Initialise le Sprite
        self.garage = [self.preparer_modele(*m) for m in self.MODELES]  # Prépare chaque modèle
        self.modele = None  # Aucun modèle sélectionné
        self.choisir_modele(0)  # Sélectionne le premier modèle
        self.reinitialiser(x, y)  # Place la voiture
        self.planche = pygame.image.load(str(trouver_fichier('garage.png'))).convert()  # Image du garage
        self.cadre = self.planche.get_rect(midtop=(largeur // 2, 46))  # Position du garage
        self.garage_ouvert = False  # Garage fermé au départ
        self.emplacements = [pygame.Rect(self.cadre.x + 30 + 216 * i, self.cadre.y + 96, 216, 512) for i in range(len(self.garage))]  # Zones cliquables

    def preparer_modele(self, nom, sorties, couleur):
        """Prépare images, masques, propulseurs et traînée d'un modèle."""
        img = pygame.image.load(str(trouver_fichier(nom))).convert_alpha()  # Charge l'image
        img = img.subsurface(img.get_bounding_rect(min_alpha=128))  # Rogne les bords vides
        base = pygame.transform.smoothscale(img, img.get_rect().fit(pygame.Rect(0, 0, 135, 270)).size)  # Taille de jeu
        rots = {i: pygame.transform.rotozoom(base, i / 2, 1) for i in range(-2 * self.ANGLE_MAX, 2 * self.ANGLE_MAX + 1)}  # Pré-rotations
        rots[0] = base  # Angle 0 intact
        msks = {i: construire_masque(sp, 185, 2) for i, sp in rots.items()}  # Masques associés
        dx, dy = base.get_width() * sorties[0], base.get_height() * (sorties[1] - 0.5)  # Position propulseurs
        return rots, msks, [pygame.Vector2(-dx, dy), pygame.Vector2(dx, dy)], creer_trainee(couleur, self.LONGUEUR_TRAINEE)  # Renvoie les données

    def choisir_modele(self, indice):
        """Sélectionne le modèle d'indice donné."""
        if indice != self.modele:  # Si différent du courant
            self.modele, self.historique = indice, []  # Change et vide la traînée
            self.rotations, self.masques, self.propulseurs, self.trainee = self.garage[indice]  # Charge le modèle

    def touche_modele(self, ev):
        """Gère les touches du garage."""
        if ev.key == K_g:  # Touche G
            self.garage_ouvert = not self.garage_ouvert  # Ouvre/ferme le garage
        elif ev.key == K_ESCAPE:  # Touche Échap
            self.garage_ouvert = False  # Ferme le garage
        elif ev.key == K_TAB:  # Touche Tab
            self.choisir_modele((self.modele + 1) % len(self.garage))  # Modèle suivant
        elif K_1 <= ev.key <= K_6:  # Touches 1 à 6
            self.choisir_modele(ev.key - K_1)  # Modèle choisi
        elif K_KP1 <= ev.key <= K_KP6:  # Pavé numérique 1 à 6
            self.choisir_modele(ev.key - K_KP1)  # Modèle choisi

    def clic_garage(self, pos):
        """Sélectionne un modèle par clic dans le garage."""
        if self.garage_ouvert:  # Si garage ouvert
            for i, zone in enumerate(self.emplacements):  # Pour chaque zone
                if zone.collidepoint(pos):  # Si cliquée
                    self.choisir_modele(i)  # Sélectionne le modèle
                    self.garage_ouvert = False  # Ferme le garage
                    break  # Stoppe la boucle

    def dessiner_garage(self, surface):
        """Affiche le garage et encadre le modèle actif."""
        if self.garage_ouvert:  # Si garage ouvert
            surface.blit(self.planche, self.cadre)  # Affiche le garage
            pygame.draw.rect(surface, blanc, self.emplacements[self.modele].inflate(-14, -12), 2, border_radius=10)  # Cadre blanc

    def reinitialiser(self, x, y):
        """Remet la voiture à son état initial."""
        self.voie_cible, self.x, self.vitesse_x, self.angle, self.temps = voies.index(x), float(x), 0.0, 0.0, 0.0  # Réinitialise l'état
        self.image, self.mask, self.historique = self.rotations[0], self.masques[0], []  # Image droite et traînée vide
        self.rect = self.image.get_rect(center=(x, y))  # Rectangle de départ

    def changer_voie(self, direction):
        """Change de voie vers la gauche (-1) ou la droite (+1)."""
        self.voie_cible = max(0, min(len(voies) - 1, self.voie_cible + direction))  # Limite aux 3 voies

    def mettre_a_jour(self, dt):
        """Met à jour position, inclinaison et traînée."""
        cible, ecart = voies[self.voie_cible], self.x - voies[self.voie_cible]  # Cible et écart
        corr, amort = (self.vitesse_x + self.REACTIVITE * ecart) * dt, exp(-self.REACTIVITE * dt)  # Ressort amorti
        self.x, self.vitesse_x = cible + (ecart + corr) * amort, (self.vitesse_x - self.REACTIVITE * corr) * amort  # Nouvelle position
        if abs(self.x - cible) < 0.5 and abs(self.vitesse_x) < 10:  # Si presque arrivé
            self.x, self.vitesse_x = float(cible), 0.0  # Cale sur la voie
        self.angle += (max(-self.ANGLE_MAX, min(self.ANGLE_MAX, -self.vitesse_x / 150)) - self.angle) * (1 - exp(-30 * dt))  # Angle lissé
        idx = round(self.angle * 2)  # Indice de rotation
        self.image, self.mask = self.rotations[idx], self.masques[idx]  # Sprite et masque
        self.rect = self.image.get_rect(center=(round(self.x), self.rect.centery))  # Met à jour le rect
        self.historique.insert(0, [p.rotate(-self.angle) + (self.x, self.rect.centery) for p in self.propulseurs])  # Ajoute les sorties
        del self.historique[1 + self.LONGUEUR_TRAINEE // self.PAS_TRAINEE:]  # Limite la longueur
        self.temps += dt  # Avance le temps
        self.trainee.set_alpha(round(235 + 20 * sin(4 * pi * self.temps)))  # Scintillement

    def dessiner_trainee(self, surface):
        """Dessine la traînée lumineuse derrière les propulseurs."""
        w = self.trainee.get_width()  # Largeur du ruban
        for i in range(len(self.historique) - 1):  # Pour chaque segment
            recul = i * self.PAS_TRAINEE  # Distance arrière
            for d, f in zip(self.historique[i], self.historique[i + 1]):  # Pour chaque propulseur
                y, nb = round(d.y) + recul, round(f.y) + recul + self.PAS_TRAINEE - (round(d.y) + recul)  # Lignes
                for ligne in range(nb):  # Trace chaque ligne
                    t = ligne / nb  # Progression
                    surface.blit(self.trainee, (round(d.x + (f.x - d.x) * t) - w // 2, y + ligne), (0, recul + int(t * self.PAS_TRAINEE), w, 1))  # Blit la ligne


def generer_trainees_pieces(voitures, nb=5, longueur=6):
    """Génère des lignes de pièces alignées sur une voie."""
    nouvelles, esp = [], 74  # Liste et espacement vertical
    for _ in range(nb):  # Pour chaque ligne
        for _ in range(16):  # Jusqu'à 16 essais
            voie, yd = random.choice(voies), random.randint(-2400, -140)  # Voie et hauteur
            ok_v = all(not (v.rect.centerx == voie and v.rect.bottom > yd - longueur * esp - 120 and v.rect.top < yd + 140) for v in voitures)  # Loin des voitures
            ok_p = all(not (abs(p.x_base - voie) < 20 and abs(p.y_base - (yd - i * esp)) < 150) for p in nouvelles for i in range(longueur))  # Loin des pièces
            if ok_v and ok_p:  # Si valide
                break  # Garde la position
        phase = random.uniform(0, 2 * pi)  # Phase de départ
        nouvelles.extend(PieceACollecter(voie, yd - i * esp, phase + i * 0.22) for i in range(longueur))  # Ajoute la ligne
    return nouvelles  # Renvoie les pièces


joueur = VoitureJoueur(joueur_x, joueur_y)  # Voiture du joueur
groupe_joueur = pygame.sprite.GroupSingle(joueur)  # Groupe du joueur
taille_j = (joueur.rect.width, joueur.rect.height)  # Taille des voitures
groupe_voitures_face = pygame.sprite.Group(VoitureFace(voies[i % 3], -280 - i * 680, i, taille_j) for i in range(NB_VOITURES_FACE))  # Adversaires
pieces = generer_trainees_pieces(groupe_voitures_face)  # Pièces de départ
decor = Decor(ecran, route, largeur_marqueur, hauteur_marqueur, joueur.ANGLE_MAX)  # Décor
Meteorite.charger_tout()  # Précharge les GIFs
lancer_musique_jeu()  # Lance la musique

en_cours = True  # Boucle active
while en_cours:  # Boucle principale
    dt = min(horloge.tick(ips) / 1000, 0.05)  # Temps écoulé plafonné
    for ev in pygame.event.get():  # Événements
        if ev.type == QUIT:  # Fermeture fenêtre
            en_cours = False  # Arrête le jeu
        elif ev.type == MOUSEBUTTONDOWN and ev.button == 1:  # Clic gauche
            joueur.clic_garage(ev.pos)  # Clic garage
        elif ev.type == KEYDOWN:  # Touche pressée
            if ev.key in (K_LEFT, K_RIGHT):  # Flèches gauche/droite
                joueur.changer_voie(-1 if ev.key == K_LEFT else 1)  # Change de voie
            else:  # Autre touche
                joueur.touche_modele(ev)  # Gère le garage

    invulnerable_timer = max(0.0, invulnerable_timer - dt)  # Timer invulnérabilité
    flash_timer = max(0.0, flash_timer - dt)  # Timer flash
    shake_timer = max(0.0, shake_timer - dt)  # Timer tremblement
    joueur.mettre_a_jour(dt)  # Met à jour le joueur

    for v in groupe_voitures_face:  # Voitures adverses
        v.mettre_a_jour(dt, vitesse, groupe_voitures_face)  # Déplace la voiture
        if not v.depasse_compte and v.rect.top > joueur.rect.bottom:  # Si dépassée
            v.depasse_compte, score = True, score + 1  # +1 point
            if score % 10 == 0:  # Tous les 10 points
                vitesse = min(12, vitesse + 0.5)  # Accélère

    for p in pieces:  # Pièces
        p.mettre_a_jour(dt, vitesse, pieces, groupe_voitures_face)  # Déplace et tourne
        if collision_masques(joueur.rect, joueur.mask, p.rect, p.mask):  # Si ramassée
            pieces_collectees, score = pieces_collectees + 1, score + 5  # +1 pièce, +5 pts
            if son_piece:  # Si son prêt
                son_piece.play()  # Joue le son
            p.effet_pos, p.effet_timer = p.rect.center, 0.35  # Effet de ramassage
            p.reinitialiser_devant(pieces, groupe_voitures_face)  # Replace la pièce

    meteo_timer -= dt  # Compte à rebours météorite
    if meteo_timer <= 0:  # Si écoulé
        if len(meteorites) < MAX_METEORITES:  # Si sous la limite
            meteorites.append(Meteorite())  # Ajoute une météorite
        meteo_timer = random.uniform(3.5, 7.0) * 4 / vitesse  # Nouveau délai
    for m in meteorites:  # Met à jour les météorites
        m.mettre_a_jour(dt, vitesse)  # Mise à jour
    meteorites[:] = [m for m in meteorites if not m.fini]  # Retire les terminées

    if invulnerable_timer <= 0:  # Si vulnérable
        for obs in list(groupe_voitures_face) + [m for m in meteorites if m.dangereux()]:  # Obstacles
            if collision_masques(joueur.rect, joueur.mask, obs.rect, obs.mask):  # Si collision
                if isinstance(obs, Meteorite):  # Collision météorite
                    joueur_pv = max(0, joueur_pv - DEGATS_METEORITE)  # Retire PV
                    obs.exploser()  # Explose la météorite
                else:  # Collision voiture
                    joueur_pv = max(0, joueur_pv - DEGATS_COLLISION)  # Retire PV
                    obs.reinitialiser_devant(groupe_voitures_face)  # Replace la voiture
                if son_collision:  # Si son prêt
                    son_collision.play()  # Joue le son
                invulnerable_timer, flash_timer, shake_timer, shake_intensite = DUREE_INVULNERABILITE, 0.22, 0.28, 14.0  # Effets choc
                if joueur_pv <= 0:  # Si plus de vie
                    fin_de_partie = True  # Fin de partie
                    pygame.mixer.music.stop()  # Stoppe la musique
                    if son_go:  # Si son prêt
                        son_go.play()  # Joue game_over.wav
                break  # Un choc max par image

    deplacement_marqueur_y += vitesse * 2  # Défilement des marqueurs
    decor.dessiner(ecran, deplacement_marqueur_y, joueur)  # Dessine le décor
    joueur.dessiner_trainee(ecran)  # Traînée du joueur
    for p in pieces:  # Dessine les pièces
        p.dessiner_halo_et_effet(ecran)  # Halo et anneau
        ecran.blit(p.image, p.rect)  # Image de la pièce
    for v in groupe_voitures_face:  # Traînées adverses
        v.dessiner_trainees(ecran)  # Affiche les traînées
    groupe_voitures_face.draw(ecran)  # Dessine les adversaires
    for m in meteorites:  # Dessine les météorites
        m.dessiner(ecran)  # Affichage météorite
    if invulnerable_timer <= 0 or int(invulnerable_timer * 16) % 2 == 0:  # Clignotement
        groupe_joueur.draw(ecran)  # Dessine le joueur
        if flash_timer > 0:  # Flash rouge
            ecran.blit(joueur.mask.to_surface(setcolor=(255, 30, 60, int(185 * (flash_timer / 0.22))), unsetcolor=(0, 0, 0, 0)), joueur.rect.topleft)  # Silhouette rouge
    joueur.dessiner_garage(ecran)  # Garage si ouvert

    ecran.blit(police_score.render(f'Score: {score}', True, blanc), police_score.render(f'Score: {score}', True, blanc).get_rect(center=(250, 860)))  # Score
    txt_p = police_pieces.render(f'Pieces 2144: {pieces_collectees}', True, (65, 225, 255))  # Texte pièces
    ecran.blit(txt_p, txt_p.get_rect(center=(250, 916)))  # Affiche les pièces
    barre, ratio = pygame.Rect(90, 780, 320, 34), joueur_pv / PV_MAX  # Barre et ratio PV
    pygame.draw.rect(ecran, (30, 36, 52), barre, border_radius=8)  # Fond de la barre
    coul = (0, 220, 140) if ratio > 0.5 else ((255, 180, 0) if ratio > 0.25 else (255, 45, 75))  # Couleur PV
    if ratio > 0:  # Si vie restante
        pygame.draw.rect(ecran, coul, (barre.x + 3, barre.y + 3, int((barre.width - 6) * ratio), barre.height - 6), border_radius=6)  # Remplissage
    pygame.draw.rect(ecran, blanc, barre, 2, border_radius=8)  # Contour blanc
    txt_pv = police_pv.render(f'PV: {joueur_pv}/{PV_MAX}', True, blanc)  # Texte PV
    ecran.blit(txt_pv, txt_pv.get_rect(center=barre.center))  # Affiche les PV

    if shake_timer > 0:  # Tremblement d'écran
        copie, si = ecran.copy(), int(shake_intensite)  # Copie et intensité
        ecran.fill((0, 0, 0))  # Efface
        ecran.blit(copie, (random.randint(-si, si), random.randint(-si, si)))  # Réaffiche décalé

    if fin_de_partie:  # Écran de fin
        voile = pygame.Surface((largeur, hauteur), pygame.SRCALPHA)  # Voile sombre
        voile.fill((8, 10, 18, 185))  # Transparence sombre
        ecran.blit(voile, (0, 0))  # Affiche le voile
        s_go = police_go.render('GAME OVER', True, (255, 55, 95))  # Titre
        s_sub = police_score.render(f'Score final: {score}  -  Rejouer ? [Y] Oui / [N] Non', True, blanc)  # Sous-titre
        ecran.blit(s_go, s_go.get_rect(center=(largeur // 2, hauteur // 2 - 40)))  # Affiche titre
        ecran.blit(s_sub, s_sub.get_rect(center=(largeur // 2, hauteur // 2 + 45)))  # Affiche sous-titre

    pygame.display.update()  

    while fin_de_partie:  # Attente choix rejouer/quitter
        horloge.tick(ips)  # Limite les FPS
        for ev in pygame.event.get():  # Événements
            if ev.type == QUIT or (ev.type == KEYDOWN and ev.key == K_n):  # Quitter
                fin_de_partie = en_cours = False  # Sort des boucles
            elif ev.type == KEYDOWN and ev.key == K_y:  # Rejouer
                fin_de_partie, vitesse, score, pieces_collectees, joueur_pv, meteo_timer = False, 4, 0, 0, PV_MAX, 6.0  # Réinitialise le jeu
                invulnerable_timer = flash_timer = shake_timer = 0.0  # Coupe les effets
                meteorites.clear()  # Vide les météorites
                joueur.reinitialiser(joueur_x, joueur_y)  # Replace le joueur
                for i, v in enumerate(groupe_voitures_face):  # Replace les adversaires
                    v.rect.center, v.depasse_compte = [voies[i % 3], -280 - i * 680], False  # Position initiale
                pieces = generer_trainees_pieces(groupe_voitures_face)  # Régénère les pièces
                lancer_musique_jeu()  # Relance la musique

pygame.quit() 