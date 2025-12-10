# config.py
"""
Fichier de configuration global pour la simulation N-corps.
Permet de modifier les paramètres physiques et visuels sans toucher au code source.
"""

# --- Paramètres Temporels ---
# Durée totale de la simulation (en années terrestres)
SIMULATION_DURATION_YEARS = 2.0 
# Pas de temps pour l'intégration numérique (en jours)
# Un pas plus petit augmente la précision mais ralentit le calcul.
# 0.5 jour est un bon compromis pour le système solaire interne.
TIME_STEP_DAYS = 0.5

# --- Paramètres de Visualisation ---
# Longueur de la traînée orbitale (en nombre de points historiques)
TRAIL_LENGTH = 600
# Facteur d'échelle pour grossir visuellement les planètes par rapport à leur taille réelle
# (Sinon elles seraient invisibles à l'échelle du système solaire)
VISUAL_SCALE_FACTOR = 150
# Nombre d'étoiles générées aléatoirement pour le fond
N_BACKGROUND_STARS = 800

# --- Paramètres de Validation Scientifique ---
# Active le calcul de l'énergie totale (Cinétique + Potentielle)
CHECK_ENERGY_CONSERVATION = True
# Fréquence de vérification de l'énergie (tous les N pas de temps)
# Calculer l'énergie est coûteux (complexité N^2), on ne le fait pas à chaque frame.
ENERGY_CHECK_FREQUENCY_STEPS = 50

# --- Sélection des Corps Célestes ---
# Mettre à True pour inclure le corps dans la simulation
BODIES_TO_INCLUDE = {
    "sun": True,
    "mercury": True,
    "venus": True,
    "earth": True,
    "mars": True,
    "jupiter": True,
    "saturn": True,
    "uranus": True,
    "neptune": True,
    "moon": True,
}