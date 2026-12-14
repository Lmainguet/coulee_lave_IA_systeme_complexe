
# Dimensions de la fenêtre
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 750

# Dimensions de la grille
CELL_SIZE = 8

GRID_WIDTH = WINDOW_WIDTH // CELL_SIZE
GRID_HEIGHT = (WINDOW_HEIGHT - 100) // CELL_SIZE
# États des cellules
TERRAIN = 0
LAVA = 1
ROCK = 2

# Couleurs
COLOR_LAVA = (230, 35, 25)
COLOR_ROCK = (25, 25, 25)
COLOR_BACKGROUND = (90, 90, 90)
COLOR_BUTTON = (180, 60, 40)
COLOR_BUTTON_HOVER = (220, 80, 50)
COLOR_TEXT = (255, 255, 255)

# Paramètres de la simulation
ERUPTION_DURATION = 15.0
LAVA_LIFETIME = 10.0

# Refroidissement supplémentaire selon l'exposition
COOLING_EXPOSED = 2.0
COOLING_SURROUNDED = 1.0

# Nombre de nouvelles cellules générées
LAVA_GENERATION = 50

# Fréquence de calcul de l'automate
SIMULATION_HZ = 8

# Probabilités de propagation
PROB_OUTWARD = 0.95
PROB_SIDEWAYS = 0.75
PROB_INWARD = 0.40
