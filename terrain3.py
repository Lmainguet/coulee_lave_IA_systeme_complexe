
import numpy as np
from config import GRID_WIDTH, GRID_HEIGHT


def lisser_bruit(bruit, iterations=6):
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

    y, x = np.indices((GRID_HEIGHT, GRID_WIDTH))

    x = x / GRID_WIDTH
    y = y / GRID_HEIGHT

    # 1. Plateau superieur
    # Grande zone haute sur la partie superieure.
    transition = 1 / (
        1 + np.exp((y - 0.43) * 35)
    )

    relief = 30 + 55 * transition

    # 2. Falaise avec un bord irregulier
    bord_falaise = (
        0.43
        + 0.025 * np.sin(x * 13)
        + 0.012 * np.sin(x * 29)
    )

    falaise = np.exp(
        -((y - bord_falaise) ** 2) / (2 * 0.025 ** 2)
    )

    relief += falaise * 12

    # 3. Canyon traversant la falaise
    # Le canyon serpente legerement.
    centre_canyon = (
        0.52 + 0.07 * np.sin(y * 5)
    )

    distance_canyon = np.abs(x - centre_canyon)

    canyon = np.exp(
        -(distance_canyon ** 2) / (2 * 0.045 ** 2)
    )

    # Le canyon creuse le plateau et la falaise.
    relief -= canyon * 38

    # 4. Parois du canyon
    # Deux petites elevations encadrent la gorge.

    for decalage in [-0.075, 0.075]:

        paroi = np.exp(
            -(
                (x - centre_canyon - decalage) ** 2
                / (2 * 0.035 ** 2)
            )
            -(
                (y - 0.50) ** 2
                / (2 * 0.18 ** 2)
            )
        )

        relief += paroi * 18

    # 5. Plaine basse avec un bassin
    bassin = np.exp(
        -(
            ((x - 0.52) ** 2 / (2 * 0.25 ** 2))
            + ((y - 0.82) ** 2 / (2 * 0.16 ** 2))
        )
    )

    relief -= bassin * 18

    # 6. Petites depressions et irregularites
    bruit = np.random.uniform(
        -1, 1, (GRID_HEIGHT, GRID_WIDTH)
    )

    bruit = lisser_bruit(bruit, 6)

    relief += bruit * 5

    # 7. Normalisation
    relief -= relief.min()
    relief = relief / relief.max() * 100

    return np.clip(relief, 0, 100)
