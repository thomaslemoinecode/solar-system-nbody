# main.py
"""
Script principal de la simulation N-Corps.
Orchestre l'initialisation, la boucle de calcul vectorisé et la visualisation 3D.

Usage:
    python main.py --date 2024-01-01 --bodies sun earth mars
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import RadioButtons, Slider
from astropy import units as u
from astropy.time import Time
from astropy import constants as const
import argparse
import sys

# Importation des modules du projet
from integrator import rk4_step_vectorized
from physics import compute_all_accelerations
from energy import calculate_total_energy
from config import (
    SIMULATION_DURATION_YEARS, TIME_STEP_DAYS, TRAIL_LENGTH, 
    N_BACKGROUND_STARS, CHECK_ENERGY_CONSERVATION, ENERGY_CHECK_FREQUENCY_STEPS,
    BODIES_TO_INCLUDE
)
from body import CelestialBody
from constants import initialize_bodies_with_ephemerides

# --- 1. Initialisation et Arguments ---
def parse_arguments():
    parser = argparse.ArgumentParser(description="Simulation N-corps interactive du Système Solaire.")
    parser.add_argument('--date', type=str, default='2024-01-01', help="Date de début (YYYY-MM-DD).")
    default_bodies = [k for k, v in BODIES_TO_INCLUDE.items() if v]
    parser.add_argument('--bodies', type=str, nargs='+', default=default_bodies, help="Liste des corps à simuler.")
    return parser.parse_args()

args = parse_arguments()
print(f"--- Démarrage de la simulation ---")
print(f"Date initiale : {args.date}")
print(f"Corps chargés : {args.bodies}")

try:
    BODIES = initialize_bodies_with_ephemerides(args.date, args.bodies)
except Exception as e:
    print(f"Erreur d'initialisation: {e}")
    sys.exit(1)

if not BODIES:
    print("Erreur: Aucun corps n'a été chargé.")
    sys.exit(1)

# --- 2. Préparation Temporelle ---
dt_obj = TIME_STEP_DAYS * u.day
dt_val = dt_obj.value # Valeur float pour le calcul NumPy (performance)
total_time = SIMULATION_DURATION_YEARS * u.year
n_steps = int((total_time / dt_obj).decompose())

# --- 3. Configuration Graphique (Matplotlib) ---
fig = plt.figure(figsize=(16, 10))
fig.patch.set_facecolor('black')
ax = fig.add_subplot(111, projection='3d', facecolor='black')

# Esthétique des axes
ax.xaxis.pane.fill = False; ax.yaxis.pane.fill = False; ax.zaxis.pane.fill = False
ax.xaxis.pane.set_edgecolor('white'); ax.yaxis.pane.set_edgecolor('white'); ax.zaxis.pane.set_edgecolor('white')
ax.tick_params(colors='white')
ax.grid(True, color='white', alpha=0.3, linestyle='--')

ax.set_xlabel("X (AU)", color='white', labelpad=10)
ax.set_ylabel("Y (AU)", color='white', labelpad=10)
ax.set_zlabel("Z (AU)", color='white', labelpad=10)

# Calcul des échelles initiales pour la caméra
# Utilisation de 'is not None' pour éviter l'erreur Astropy
max_dist_vals = [b.semi_major_axis.to(u.AU).value if b.semi_major_axis is not None else 1.0 for b in BODIES]
max_dist = max(max_dist_vals) if max_dist_vals else 1.0
max_range_helio = max_dist * 1.2 # Vue d'ensemble
max_range_geo = 2.0 # Vue zoomée Terre

# --- 4. Widgets d'Interface ---
ax.set_position([0.35, 0.1, 0.6, 0.8]) # Laisser de la place à gauche pour le HUD
widget_bg = '#2E2E2E'
def style_ax(ax_w):
    ax_w.set_facecolor(widget_bg)
    for s in ax_w.spines.values(): s.set_edgecolor('cyan')

# Sélecteur de Référentiel
rax = plt.axes([0.85, 0.75, 0.12, 0.12]) 
style_ax(rax)
radio = RadioButtons(rax, ('Héliocentrique', 'Géocentrique'), activecolor='lightblue')
current_ref_frame = 'héliocentrique'

def change_ref(label):
    global current_ref_frame
    current_ref_frame = label.lower()
radio.on_clicked(change_ref)

# Slider de Zoom
ax_zoom = plt.axes([0.85, 0.65, 0.12, 0.03])
style_ax(ax_zoom)
slider_zoom = Slider(ax_zoom, 'Zoom', 0.1, 5.0, valinit=1.0, color='lightblue')
zoom_factor = 1.0
def update_zoom(val): global zoom_factor; zoom_factor = val
slider_zoom.on_changed(update_zoom)

# --- 5. Initialisation des objets graphiques ---
# Utilisation de markersize dynamique défini dans constants.py
points = [ax.plot([], [], 'o', color=b.color, markersize=b.markersize)[0] for b in BODIES]
lines = [ax.plot([], [], '-', color=b.color, alpha=0.5)[0] for b in BODIES]
hud = fig.text(0.02, 0.98, "", color='white', fontsize=9, va='top', family='monospace')

# Étoiles de fond
stars = (np.random.rand(N_BACKGROUND_STARS, 3) - 0.5) * 2 * max_range_helio
ax.scatter(stars[:,0], stars[:,1], stars[:,2]*0.1, s=0.1, c='white')

# État initial énergétique
initial_energy = calculate_total_energy(BODIES)
current_energy = initial_energy

# --- 6. Boucle Principale d'Animation ---
def update(frame):
    global current_energy
    
    # --- PHASE 1 : EXTRACTION (Objets -> Matrices NumPy) ---
    # Pour la performance, on extrait les données brutes sans unités Astropy
    pos_array = np.array([b.position.to(u.AU).value for b in BODIES])
    vel_array = np.array([b.velocity.to(u.AU/u.day).value for b in BODIES])
    mass_array = np.array([b.mass.to(u.M_sun).value for b in BODIES]).reshape(-1, 1)

    # --- PHASE 2 : CALCUL (Moteur Vectorisé) ---
    # Appel à l'intégrateur RK4 qui utilise physics.compute_all_accelerations
    new_pos, new_vel = rk4_step_vectorized(pos_array, vel_array, mass_array, dt_val, compute_all_accelerations)

    # --- PHASE 3 : SYNCHRONISATION (Matrices -> Objets) ---
    # Mise à jour des objets pour stocker l'historique et gérer l'affichage
    for i, body in enumerate(BODIES):
        body.position = new_pos[i] * u.AU
        body.velocity = new_vel[i] * u.AU / u.day
        body.trajectory.append(body.position.copy())

    # --- PHASE 4 : AFFICHAGE ---
    current_time = Time(args.date) + frame * dt_obj
    ax.set_title(f"Simulation - {current_time.iso.split()[0]}", color='white', pad=20)

    # Gestion de la caméra (Référentiel)
    center = np.zeros(3)
    if current_ref_frame == 'géocentrique':
        try:
            earth_idx = next(i for i, b in enumerate(BODIES) if b.name.lower() == 'earth')
            center = new_pos[earth_idx]
            rng = max_range_geo / zoom_factor
        except StopIteration:
            rng = max_range_helio / zoom_factor
    else:
        rng = max_range_helio / zoom_factor

    # On centre la caméra sur (0,0,0) et on décale les objets
    ax.set_xlim([-rng, rng]); ax.set_ylim([-rng, rng]); ax.set_zlim([-rng/5, rng/5])

    for i, (p, l, body) in enumerate(zip(points, lines, BODIES)):
        # Calcul de la position relative au centre choisi
        rel_pos = body.position.to(u.AU).value - center
        
        p.set_data([rel_pos[0]], [rel_pos[1]])
        p.set_3d_properties([rel_pos[2]])
        
        # Gestion de la traînée (Trail)
        hist = np.array([t.to(u.AU).value for t in body.trajectory])
        if len(hist) > 1:
            rel_hist = hist - center # Appliquer le changement de repère à toute la traînée
            tail = rel_hist[-TRAIL_LENGTH:]
            l.set_data(tail[:,0], tail[:,1])
            l.set_3d_properties(tail[:,2])

    # --- PHASE 5 : HUD (Heads-Up Display) ---
    # Mise à jour moins fréquente pour économiser le CPU (texte = lent)
    if frame % 5 == 0:
        hud_txt = f"Date: {current_time.iso.split()[0]}\n"
        hud_txt += f"Corps: {len(BODIES)} | Ref: {current_ref_frame.capitalize()}\n"
        
        # Vérification conservation énergie
        if CHECK_ENERGY_CONSERVATION and frame % ENERGY_CHECK_FREQUENCY_STEPS == 0:
            current_energy = calculate_total_energy(BODIES)
        
        err = (current_energy - initial_energy)/initial_energy*100
        hud_txt += f"Err Énergie: {err:.2e}%\n"
        hud_txt += "=" * 35 + "\n"

        # Détails par corps
        for body in BODIES:
            hud_txt += f"{body.name:<10} | "
            # CORRECTION : Utilisation de 'is not None'
            if body.orbital_period is not None:
                hud_txt += f"P: {body.orbital_period.to(u.day):.0f}j"
            hud_txt += "\n"
            
            pos = body.position.to(u.AU).value
            vel = body.velocity.to(u.km / u.s).value
            
            hud_txt += f"  Pos(AU) : {pos[0]:+5.2f}, {pos[1]:+5.2f}, {pos[2]:+5.2f}\n"
            hud_txt += f"  Vel(km/s): {vel[0]:+5.1f}, {vel[1]:+5.1f}, {vel[2]:+5.1f}\n"
            hud_txt += "-" * 35 + "\n"

        hud.set_text(hud_txt)

    return points + lines + [hud]

# Lancement de l'animation
ani = FuncAnimation(fig, update, frames=n_steps, interval=1, blit=False)
plt.show()