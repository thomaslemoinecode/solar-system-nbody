# constants.py
"""
Gestion des données astronomiques et initialisation des corps.
Ce module utilise 'skyfield' pour récupérer les éphémérides précises (JPL DE421)
afin de positionner les planètes correctement à la date donnée.
"""
import numpy as np
from astropy import units as u
from astropy import constants as const
from skyfield.api import load
from body import CelestialBody
from config import VISUAL_SCALE_FACTOR

# Chargement du fichier d'éphémérides du JPL (NASA)
# Ce fichier contient les positions des planètes de 1900 à 2050
try:
    eph = load('de421.bsp')
except Exception as e:
    print("Erreur critique : Impossible de charger 'de421.bsp'.")
    raise e

# Mapping entre les noms communs et les identifiants kernels SPICE
SKYFIELD_PLANETS = {
    'mercury': eph['mercury'],
    'venus': eph['venus'],
    'earth': eph['earth'],
    'mars': eph['mars'],
    'jupiter': eph['jupiter barycenter'],
    'saturn': eph['saturn barycenter'],
    'uranus': eph['uranus barycenter'],
    'neptune': eph['neptune barycenter'],
}
SKYFIELD_SUN = eph['sun']
SKYFIELD_MOON = eph['moon']

# Données physiques statiques pour compléter les éphémérides
# (Masses, périodes pour l'affichage, couleurs)
PLANETARY_DATA = {
    'mercury': {'mass': 0.0553 * const.M_earth, 'period': 87.97 * u.day, 'semi_major_axis': 0.387 * u.AU, 'color': 'gray'},
    'venus': {'mass': 0.815 * const.M_earth, 'period': 224.70 * u.day, 'semi_major_axis': 0.723 * u.AU, 'color': 'gold'},
    'earth': {'mass': const.M_earth, 'period': 365.26 * u.day, 'semi_major_axis': 1.0 * u.AU, 'color': 'blue'},
    'mars': {'mass': 0.107 * const.M_earth, 'period': 686.98 * u.day, 'semi_major_axis': 1.524 * u.AU, 'color': 'red'},
    'jupiter': {'mass': 317.8 * const.M_earth, 'period': 4332.59 * u.day, 'semi_major_axis': 5.204 * u.AU, 'color': 'orange'},
    'saturn': {'mass': 95.2 * const.M_earth, 'period': 10759.22 * u.day, 'semi_major_axis': 9.583 * u.AU, 'color': 'khaki'},
    'uranus': {'mass': 14.5 * const.M_earth, 'period': 30688.5 * u.day, 'semi_major_axis': 19.191 * u.AU, 'color': 'lightblue'},
    'neptune': {'mass': 17.1 * const.M_earth, 'period': 60182.0 * u.day, 'semi_major_axis': 30.07 * u.AU, 'color': 'darkblue'},
    'moon': {'mass': 0.0123 * const.M_earth, 'period': 27.32 * u.day, 'semi_major_axis': 384400 * u.km, 'color': 'lightgray', 'parent': 'earth'},
}

def calculate_visual_size(mass_obj, mass_ref=const.M_sun, ref_size=25.0, min_size=3.5):
    """
    Calcule une taille visuelle pour le graphique 3D.
    
    Nous utilisons une loi de puissance (racine cubique) au lieu d'une loi linéaire.
    Raison : Le volume est proportionnel à la masse (à densité constante).
    Donc Rayon ~ Masse^(1/3).
    Cela permet de voir Jupiter sans qu'elle ne soit 1000x plus petite que le Soleil,
    tout en gardant une hiérarchie visuelle cohérente.
    """
    ratio = (mass_obj / mass_ref).decompose().value
    size = ref_size * (ratio ** (1/3))
    return max(size, min_size)

def initialize_bodies_with_ephemerides(start_date_str: str, bodies_to_include: list[str]) -> list[CelestialBody]:
    """
    Génère la liste des objets CelestialBody initialisés à la date demandée.
    Interroge Skyfield pour obtenir les vecteurs d'état (Position, Vitesse).
    """
    ts = load.timescale()
    try:
        year, month, day = map(int, start_date_str.split('-'))
        t = ts.utc(year, month, day, 0, 0, 0)
    except ValueError:
        print(f"Format de date invalide ({start_date_str}). Utilisation par défaut : 2024-01-01.")
        t = ts.utc(2024, 1, 1)

    bodies = []
    
    # 1. Ajout du Soleil (Centre du repère pour Skyfield, mais dynamique dans la simu)
    sun_pos = SKYFIELD_SUN.at(t).position.km
    sun_vel = SKYFIELD_SUN.at(t).velocity.km_per_s
    
    bodies.append(CelestialBody(
        name="Soleil",
        mass=const.M_sun,
        position=sun_pos * u.km,
        velocity=sun_vel * u.km / u.s,
        color='yellow',
        radius=None,
        markersize=25.0 
    ))

    # 2. Ajout des planètes et satellites
    for name in bodies_to_include:
        name_lower = name.lower()
        if name_lower == 'sun': continue

        # Vérification d'existence
        is_planet = name_lower in SKYFIELD_PLANETS
        is_satellite = name_lower in PLANETARY_DATA and 'parent' in PLANETARY_DATA[name_lower]
        
        if not is_planet and not is_satellite: continue
        
        data = PLANETARY_DATA.get(name_lower, {})
        mass = data.get('mass', const.M_earth)
        
        # Récupération Position/Vitesse
        if is_satellite:
            # Pour la Lune, on calcule sa position relative à la Terre + position Terre
            parent_name = data['parent']
            parent_body = next((b for b in bodies if b.name.lower() == parent_name), None)
            if not parent_body: continue

            parent_obj = SKYFIELD_PLANETS[parent_name]
            astrometric = parent_obj.at(t).observe(SKYFIELD_MOON)
            
            # Position Absolue = Pos Parent + Pos Relative
            pos = parent_body.position.to(u.km).value + astrometric.position.km
            vel = parent_body.velocity.to(u.km/u.s).value + astrometric.velocity.km_per_s
        else:
            # Planète standard
            planet = SKYFIELD_PLANETS[name_lower]
            pos = planet.at(t).position.km
            vel = planet.at(t).velocity.km_per_s

        # Calcul de la taille d'affichage
        m_size = calculate_visual_size(mass)

        bodies.append(CelestialBody(
            name=name.capitalize(),
            mass=mass,
            position=pos * u.km,
            velocity=vel * u.km / u.s,
            color=data.get('color', 'white'),
            radius=None,
            markersize=m_size
        ))
        
        # Ajout métadonnées
        bodies[-1].orbital_period = data.get('period')
        bodies[-1].semi_major_axis = data.get('semi_major_axis')

    return bodies