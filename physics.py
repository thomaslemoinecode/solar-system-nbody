# physics.py
"""
Module de calcul physique vectorisé.
Utilise l'algèbre linéaire (NumPy) pour calculer les interactions gravitationnelles
entre N corps simultanément, sans boucles Python lentes.
"""
import numpy as np
from astropy import constants as const
from astropy import units as u

# Pré-calcul de la constante gravitationnelle G dans les unités de simulation
# Unité cible : AU^3 / (M_sun * day^2)
# Cela évite de convertir G à chaque pas de temps.
G_VAL = const.G.to(u.AU**3 / (u.M_sun * u.day**2)).value

def compute_all_accelerations(positions, masses):
    """
    Calcule les accélérations gravitationnelles de TOUS les corps simultanément.
    
    Mathématiques:
        F_ij = G * m_i * m_j / r_ij^3 * vec(r_ij)
        a_i = Sum(F_ij) / m_i = Sum(G * m_j / r_ij^3 * vec(r_ij))

    Args:
        positions (np.ndarray): Matrice (N, 3) des positions [x, y, z] en AU.
        masses (np.ndarray): Vecteur (N, 1) des masses en masses solaires.
        
    Returns:
        np.ndarray: Matrice (N, 3) des accélérations [ax, ay, az] en AU/day^2.
    """
    # 1. Matrice des vecteurs différences (N, N, 3)
    # diff[i, j] est le vecteur pointant de i vers j
    # Broadcasting: (1, N, 3) - (N, 1, 3) crée une grille de toutes les combinaisons
    diff = positions[None, :, :] - positions[:, None, :]
    
    # 2. Matrice des distances au carré (N, N)
    dist_sq = np.sum(diff**2, axis=2)
    
    # "Softening" : Ajout d'une petite valeur epsilon pour éviter la division par zéro
    # si deux corps entrent en collision ou pour l'auto-interaction (i=j)
    softening = 1e-9 
    dist = np.sqrt(dist_sq + softening)
    
    # 3. Calcul de la magnitude des forces pondérées par la distance (1/r^3)
    inv_r3 = 1.0 / (dist**3)
    
    # On annule l'auto-interaction (un corps ne s'attire pas lui-même)
    np.fill_diagonal(inv_r3, 0.0)
    
    # Facteur scalaire : G * m_j / r^3
    # On multiplie par masses.T (transposée) pour que chaque colonne j contienne la masse de la source j
    forces_scalar = G_VAL * (inv_r3 * masses.T)
    
    # 4. Calcul final des accélérations vectorielles
    # On projette le scalaire sur les vecteurs distances (diff)
    # Somme sur l'axe 1 (somme des influences de tous les corps j sur i)
    accelerations = np.sum(forces_scalar[:, :, None] * diff, axis=1)
    
    return accelerations