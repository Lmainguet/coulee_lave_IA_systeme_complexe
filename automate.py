
import numpy as np
import random
import time

from config import *


class Automate:

    def __init__(self, terrain):

        self.terrain = terrain

        # Grille contenant les états
        self.grille = np.zeros(
            (GRID_HEIGHT, GRID_WIDTH),
            dtype=int
        )

        # Temps de création de chaque cellule de lave
        self.ages = np.zeros(
            (GRID_HEIGHT, GRID_WIDTH)
        )

        # Centre du monde
        self.centre_x = GRID_HEIGHT // 2
        self.centre_y = GRID_WIDTH // 2

        # État de l'éruption
        self.eruption_active = False
        self.debut_eruption = 0

        self.nombre_lave = 0

    def demarrer_eruption(self):

        # Réinitialiser le monde
        self.grille.fill(TERRAIN)
        self.ages.fill(0)

        self.nombre_lave = 0

        self.eruption_active = True
        self.debut_eruption = time.time()

        # Première cellule au centre
        self.creer_cellule(
            self.centre_x,
            self.centre_y
        )

    
    def creer_cellule(self, x, y):

        # Une cellule ne peut être créée que sur du terrain gris
        if self.grille[x, y] == TERRAIN:

            self.grille[x, y] = LAVA
            self.ages[x, y] = 0

            self.nombre_lave += 1


    def generer_lave(self):

        # Génération uniquement pendant 5 secondes
        if not self.eruption_active:
            return

        temps = time.time() - self.debut_eruption

        if temps >= ERUPTION_DURATION:
            self.eruption_active = False
            return

        # Générer plusieurs cellules autour du volcan
        for _ in range(LAVA_GENERATION):

            dx = random.randint(-2, 2)
            dy = random.randint(-2, 2)

            x = self.centre_x + dx
            y = self.centre_y + dy

            if (
                0 <= x < GRID_HEIGHT
                and 0 <= y < GRID_WIDTH
            ):
                self.creer_cellule(x, y)

    def probabilite_direction(self, x, y, dx, dy):

        # Position de la cellule par rapport au centre
        vx = x - self.centre_x
        vy = y - self.centre_y

        # Produit scalaire entre la position
        # et la direction envisagée
        produit = vx * dx + vy * dy

        if produit > 0:
            return PROB_OUTWARD

        elif produit < 0:
            return PROB_INWARD

        return PROB_SIDEWAYS

    
    def propager(self):
        nouvelle_grille = self.grille.copy()
        nouveaux_ages = self.ages.copy()

        dt = 1 / SIMULATION_HZ
        # Temps écoulé depuis le début de l'éruption
        if self.eruption_active:
            temps = time.time() - self.debut_eruption
        else:
            temps = 0

        # Calcul de la vitesse de propagation
        vitesse = self.calculer_vitesse_lave(temps)

        directions = [
            (-1, 0),  # Haut
            (1, 0),   # Bas
            (0, -1),  # Gauche
            (0, 1)    # Droite
        ]

        # 1. Vieillissement et refroidissement de la lave
        positions_lave = np.argwhere(self.grille == LAVA)

        for x, y in positions_lave:

            # Compter les voisins encore rouges
            voisins_lave = 0

            for dx, dy in directions:
                nx = x + dx
                ny = y + dy

                if 0 <= nx < GRID_HEIGHT and 0 <= ny < GRID_WIDTH:
                    if self.grille[nx, ny] == LAVA:
                        voisins_lave += 1

            # Refroidissement progressif selon l'exposition
            if voisins_lave == 0:
                refroidissement = 3.0
            elif voisins_lave == 1:
                refroidissement = 2.0
            elif voisins_lave == 2:
                refroidissement = 1.5
            elif voisins_lave == 3:
                refroidissement = 1.2
            else:
                refroidissement = 1.0

            age = self.ages[x, y] + dt * refroidissement
            nouveaux_ages[x, y] = age

            # Solidification définitive
            if age >= LAVA_LIFETIME:
                nouvelle_grille[x, y] = ROCK

        # 2. Propagation de la lave
        for x, y in positions_lave:

            # Une cellule qui vient de se solidifier
            # ne peut plus propager de lave
            if nouvelle_grille[x, y] != LAVA:
                continue

            for dx, dy in directions:
                nx = x + dx
                ny = y + dy

                # Vérifier les limites de la grille
                if not (0 <= nx < GRID_HEIGHT and 0 <= ny < GRID_WIDTH):
                    continue

                # La destination doit être du terrain gris
                # ni rouge ni déjà solidifié
                if self.grille[nx, ny] != TERRAIN:
                    continue

                # Empêcher deux cellules de créer
                # une lave au même emplacement
                if nouvelle_grille[nx, ny] != TERRAIN:
                    continue

                # La lave ne remonte pas les pentes
                if self.terrain[nx, ny] > self.terrain[x, y]:
                    continue

                # Probabilité selon la direction
                # Probabilité selon la direction
                probabilite = self.probabilite_direction(
                    x, y, dx, dy
                )

                # Réduction progressive de la propagation
                probabilite *= vitesse

                if random.random() < probabilite:
                    nouvelle_grille[nx, ny] = LAVA
                    nouveaux_ages[nx, ny] = 0
                    self.nombre_lave += 1

        # 3. Appliquer les changements
        self.grille = nouvelle_grille
        self.ages = nouveaux_ages


    @staticmethod
    def calculer_vitesse_lave(temps, vitesse_initiale=1.0, refroidissement=0.015):
        """
        Calcule la vitesse de propagation de la lave.

        Plus le temps passe, plus la vitesse diminue.
        """
        vitesse = vitesse_initiale * np.exp(-refroidissement * temps)
        return vitesse


    def mise_a_jour(self):

        # Génération de la lave
        self.generer_lave()

        # Propagation
        self.propager()
