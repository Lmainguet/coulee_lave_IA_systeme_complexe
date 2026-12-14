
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

        # Copie de la grille pour éviter
        # une propagation instantanée en chaîne
        nouvelle_grille = self.grille.copy()
        nouveaux_ages = self.ages.copy()

        dt = 1 / SIMULATION_HZ

        directions = [
            (-1, 0),  # Haut
            (1, 0),   # Bas
            (0, -1),  # Gauche
            (0, 1)    # Droite
        ]

        # Vieillissement et solidification
        for x in range(GRID_HEIGHT):
            for y in range(GRID_WIDTH):

                if self.grille[x, y] == LAVA:

                    age = self.ages[x, y] + dt

                    if age >= LAVA_LIFETIME:
                        nouvelle_grille[x, y] = ROCK

                    nouveaux_ages[x, y] = age

        # Propagation depuis les anciennes cellules rouges
        positions_lave = np.argwhere(
            self.grille == LAVA
        )

        for x, y in positions_lave:

            # Une cellule qui va se solidifier
            # ne peut plus propager
            if self.ages[x, y] + dt >= LAVA_LIFETIME:
                continue

            for dx, dy in directions:

                nx = x + dx
                ny = y + dy

                # Vérifier les limites
                if not (
                    0 <= nx < GRID_HEIGHT
                    and 0 <= ny < GRID_WIDTH
                ):
                    continue

                # Le voisin doit être du terrain intact
                if self.grille[nx, ny] != TERRAIN:
                    continue

                # Vérifier le dénivelé
                if self.terrain[nx, ny] > self.terrain[x, y]:
                    continue

                # Calculer la probabilité
                probabilite = self.probabilite_direction(
                    x, y, dx, dy
                )

                # Décider aléatoirement
                if random.random() < probabilite:

                    if nouvelle_grille[nx, ny] == TERRAIN:

                        nouvelle_grille[nx, ny] = LAVA
                        nouveaux_ages[nx, ny] = 0

                        self.nombre_lave += 1

        # Mise à jour simultanée
        self.grille = nouvelle_grille
        self.ages = nouveaux_ages

    def mise_a_jour(self):

        # Génération de la lave
        self.generer_lave()

        # Propagation
        self.propager()
