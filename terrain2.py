
import numpy as np
from config import GRID_WIDTH, GRID_HEIGHT


def lisser_bruit(bruit, iterations=5):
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

    # Coordonnees normalisees
    x = x / GRID_WIDTH
    y = y / GRID_HEIGHT

    # 1. Pente generale :
    # terrain haut en haut de la carte,
    # terrain bas en bas de la carte.
    relief = 72 - 40 * y

    # 2. Construction des deux montagnes
    # Elles forment une barriere avec une ouverture au centre.

    montagnes = [
        (0.32, 0.38, 65, 0.12, 0.17),
        (0.68, 0.38, 65, 0.12, 0.17)
    ]

    for sx, sy, hauteur, largeur_x, largeur_y in montagnes:

        montagne = hauteur * np.exp(
            -(
                ((x - sx) ** 2 / (2 * largeur_x ** 2)) +
                ((y - sy) ** 2 / (2 * largeur_y ** 2))
            )
        )

        relief += montagne

    # 3. Ouverture entre les deux montagnes
    # On creuse un passage au centre de la barriere.

    passage = np.exp(
        -((x - 0.50) ** 2 / (2 * 0.055 ** 2))
        -((y - 0.38) ** 2 / (2 * 0.10 ** 2))
    )

    relief -= passage * 35

    # 4. Creation d'une vallee apres le passage
    # La vallee descend vers le bas de la carte.

    centre_vallee = 0.50 + 0.08 * np.sin(y * 5)

    distance_vallee = np.abs(x - centre_vallee)

    vallee = np.exp(
        -(distance_vallee ** 2) / (2 * 0.065 ** 2)
    )

    # La vallee se creuse progressivement apres les montagnes.
    ouverture_progressive = np.clip(
        (y - 0.38) / 0.20, 0, 1
    )

    relief -= vallee * 32 * ouverture_progressive

    # 5. Bassin bas au bout de la vallee

    bassin = np.exp(
        -(
            ((x - 0.50) ** 2 / (2 * 0.22 ** 2)) +
            ((y - 0.88) ** 2 / (2 * 0.13 ** 2))
        )
    )

    relief -= bassin * 15

    # 6. Petites irregularites naturelles

    bruit = np.random.uniform(
        -1, 1, (GRID_HEIGHT, GRID_WIDTH)
    )

    bruit = lisser_bruit(bruit, iterations=5)

    relief += bruit * 4

    # 7. Limitation des altitudes

    relief = np.clip(relief, 0, 100)

    return relief
