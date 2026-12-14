
import pygame
import numpy as np
import time

from config import *
from terrain import generer_terrain
from automate import Automate
from physique import calculer_vitesse_lave

# Initialisation de Pygame
pygame.init()

fenetre = pygame.display.set_mode(
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

pygame.display.set_caption(
    "Simulation de coulee de lave"
)

horloge = pygame.time.Clock()

police = pygame.font.SysFont("Arial", 22)
petite_police = pygame.font.SysFont("Arial", 16)

# Dimensions de la zone de simulation
WORLD_HEIGHT = GRID_HEIGHT * CELL_SIZE

# Bouton
bouton = pygame.Rect(
    350,
    WORLD_HEIGHT + 20,
    300,
    50
)

# Génération du monde
terrain = generer_terrain()
automate = Automate(terrain)

running = True

accumulateur = 0
pas_simulation = 1 / SIMULATION_HZ


def afficher_monde():

    for x in range(GRID_HEIGHT):
        for y in range(GRID_WIDTH):

            etat = automate.grille[x, y]

            if etat == TERRAIN:

                # Altitude transformée en niveau de gris
                altitude = terrain[x, y]

                gris = int(75 + altitude * 0.8)

                couleur = (gris, gris, gris)

            elif etat == LAVA:

                couleur = COLOR_LAVA

            else:

                couleur = COLOR_ROCK

            pygame.draw.rect(
                fenetre,
                couleur,
                (
                    y * CELL_SIZE,
                    x * CELL_SIZE,
                    CELL_SIZE,
                    CELL_SIZE
                )
            )


def afficher_interface():

    souris = pygame.mouse.get_pos()

    # Bouton
    if bouton.collidepoint(souris):
        couleur = COLOR_BUTTON_HOVER
    else:
        couleur = COLOR_BUTTON

    pygame.draw.rect(
        fenetre,
        couleur,
        bouton,
        border_radius=10
    )

    texte = police.render(
        "Declencher une eruption",
        True,
        COLOR_TEXT
    )

    fenetre.blit(
        texte,
        texte.get_rect(center=bouton.center)
    )

    # Statistiques
    nombre_rouge = np.count_nonzero(
        automate.grille == LAVA
    )

    nombre_noir = np.count_nonzero(
        automate.grille == ROCK
    )

    texte_stats = petite_police.render(
        f"Lave : {nombre_rouge} | "
        f"Roche : {nombre_noir}",
        True,
        COLOR_TEXT
    )

    fenetre.blit(
        texte_stats,
        (20, WORLD_HEIGHT + 25)
    )

    # Temps restant de génération
    if automate.eruption_active:

        temps = time.time() - automate.debut_eruption

        restant = max(0, ERUPTION_DURATION - temps)

        statut = f"Eruption en cours : {restant:.1f} s"

    elif nombre_rouge > 0:

        statut = "Propagation et refroidissement"

    elif nombre_noir > 0:

        statut = "Eruption terminee"

    else:

        statut = "En attente d'une eruption"

    texte_statut = petite_police.render(
        statut,
        True,
        COLOR_TEXT
    )

    fenetre.blit(
        texte_statut,
        (20, WORLD_HEIGHT + 75)
    )


# Boucle principale
while running:

    dt = horloge.tick(60) / 1000

    # Gestion des événements
    for evenement in pygame.event.get():

        if evenement.type == pygame.QUIT:
            running = False

        if evenement.type == pygame.MOUSEBUTTONDOWN:

            if evenement.button == 1:

                if bouton.collidepoint(evenement.pos):

                    automate.demarrer_eruption()

                    accumulateur = 0

    # Mise à jour à fréquence fixe
    accumulateur += min(dt, 0.1)

    while accumulateur >= pas_simulation:

        automate.mise_a_jour()

        accumulateur -= pas_simulation

    # Affichage
    fenetre.fill((35, 35, 35))

    afficher_monde()
    afficher_interface()

    pygame.display.flip()


pygame.quit()
