# energy.py
"""
Module pour le calcul et la vérification de l'énergie mécanique du système.
Dans un système gravitationnel isolé (système Hamiltonien), l'énergie totale 
(Cinétique + Potentielle) est une constante du mouvement.

Toute variation significative de cette énergie indique une erreur numérique
dans l'intégrateur (pas de temps trop grand, instabilité).
"""
import numpy as np
from astropy import units as u
from astropy import constants as const
from typing import List
from body import CelestialBody

def calculate_kinetic_energy(body: CelestialBody) -> u.Quantity:
    """Calcul de l'énergie cinétique : Ec = 1/2 * m * v^2"""
    v_squared = np.dot(body.velocity, body.velocity)
    return 0.5 * body.mass * v_squared

def calculate_potential_energy(body: CelestialBody, all_bodies: List[CelestialBody]) -> u.Quantity:
    """
    Calcul de l'énergie potentielle gravitationnelle ressentie par un corps.
    Ep = - sum(G * m1 * m2 / r)
    """
    potential_energy = 0.0 * u.J
    for other_body in all_bodies:
        if body == other_body:
            continue
            
        r_vec = other_body.position - body.position
        distance = np.linalg.norm(r_vec)
        
        if distance > 0:
            potential_energy -= const.G * body.mass * other_body.mass / distance
            
    return potential_energy

def calculate_total_energy(bodies: List[CelestialBody]) -> u.Quantity:
    """
    Calcule l'énergie totale du système.
    
    Note: Lors de la somme des énergies potentielles sur tous les corps,
    chaque paire (i, j) est comptée deux fois (une fois pour i, une fois pour j).
    On divise donc le terme potentiel total par 2.
    """
    total_kinetic = 0.0 * u.J
    total_potential = 0.0 * u.J

    for body in bodies:
        total_kinetic += calculate_kinetic_energy(body)
        total_potential += calculate_potential_energy(body, bodies)
        
    return total_kinetic + (total_potential / 2)