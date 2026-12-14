import numpy as np

def calculer_vitesse_lave(
    temps,
    vitesse_initiale=1.0,
    refroidissement=0.015
):
    vitesse = vitesse_initiale * np.exp(
        -refroidissement * temps
    )

    return vitesse