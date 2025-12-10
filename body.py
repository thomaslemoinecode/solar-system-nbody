# body.py
import numpy as np
from astropy import units as u
from typing import List, Optional

class CelestialBody:
    """
    Représente un corps céleste (étoile, planète, satellite) dans la simulation.
    Sert de conteneur de données pour l'état physique et les propriétés visuelles.
    """
    
    def __init__(self, name: str, mass: u.Quantity, position: u.Quantity, 
                 velocity: u.Quantity, color: str = 'blue', 
                 radius: Optional[u.Quantity] = None,
                 markersize: float = 5.0):
        """
        Initialise un corps céleste.

        Args:
            name (str): Nom de l'astre (ex: "Earth").
            mass (u.Quantity): Masse avec unité (ex: kg ou M_sun).
            position (u.Quantity): Vecteur position [x, y, z] (ex: AU).
            velocity (u.Quantity): Vecteur vitesse [vx, vy, vz] (ex: km/s).
            color (str): Couleur pour matplotlib.
            radius (u.Quantity, optional): Rayon physique (pour info ou collision).
            markersize (float): Taille visuelle du point dans le graphique (calculée selon la masse).
        """
        self.name = name
        self.mass = mass
        self.position = position
        self.velocity = velocity
        self.color = color
        self.radius = radius
        self.markersize = markersize 
        
        # Historique de la trajectoire pour le traçage (liste de positions)
        self.trajectory: List[u.Quantity] = [self.position.copy()]
        
        # Métadonnées optionnelles (pour le HUD)
        self.orbital_period: Optional[u.Quantity] = None
        self.semi_major_axis: Optional[u.Quantity] = None

    def __repr__(self) -> str:
        return f"<CelestialBody {self.name} (M={self.mass:.2e})>"