
import numpy as np
from config import GRID_WIDTH, GRID_HEIGHT


def lisser_bruit(bruit, iterations=8):
    """Adoucit les variations aléatoires du terrain."""
    for _ in range(iterations):
        padded = np.pad(bruit, 1, mode="edge")

        haut = padded[:-2, 1:-1]
        bas = padded[2:, 1:-1]
        gauche = padded[1:-1, :-2]
        droite = padded[1:-1, 2:]

        bruit = (
            bruit * 4 + haut + bas + gauche + droite
        ) / 8

    return bruit


def generer_terrain():
    # Coordonnées de chaque cellule
    y, x = np.indices((GRID_HEIGHT, GRID_WIDTH))

    centre_x = GRID_WIDTH // 2
    centre_y = GRID_HEIGHT // 2

    # Distance entre chaque cellule et le centre
    distance = np.sqrt(
        (x - centre_x) ** 2 +
        (y - centre_y) ** 2
    )

    # Distance maximale jusqu'aux coins
    distance_max = np.sqrt(
        centre_x ** 2 + centre_y ** 2
    )

    distance_normalisee = distance / distance_max

    # Pente volcanique : très haute au centre,
    # progressivement plus basse vers les extrémités
    relief = 100 * (1 - distance_normalisee) ** 1.5

    # Création d'irrégularités aléatoires
    bruit = np.random.uniform(-1, 1, (GRID_HEIGHT, GRID_WIDTH))
    bruit = lisser_bruit(bruit)

    # Ajout des irrégularités au relief
    relief += bruit * 18

    # Garantir que les altitudes restent dans [0, 100]
    relief = np.clip(relief, 0, 100)

    return relief
