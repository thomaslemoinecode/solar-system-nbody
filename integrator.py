# integrator.py
"""
Module d'intégration numérique.
Implémente la méthode de Runge-Kutta d'ordre 4 (RK4).
"""
import numpy as np

def rk4_step_vectorized(pos, vel, masses, dt, accel_func):
    """
    Effectue un pas de temps unique en utilisant l'intégrateur RK4.
    
    RK4 est beaucoup plus stable que la méthode d'Euler pour les systèmes orbitaux
    car il évalue la dérivée (accélération/vitesse) à 4 moments différents
    du pas de temps pour réduire l'erreur d'accumulation (Erreur en O(dt^5)).

    Args:
        pos (np.ndarray): Positions actuelles (N, 3).
        vel (np.ndarray): Vitesses actuelles (N, 3).
        masses (np.ndarray): Masses (N, 1).
        dt (float): Pas de temps.
        accel_func (callable): Fonction calculant l'accélération a(pos, masses).
        
    Returns:
        tuple: (nouvelles_positions, nouvelles_vitesses)
    """
    # k1 : Pente au début de l'intervalle
    k1_v = accel_func(pos, masses)
    k1_p = vel

    # k2 : Pente au milieu de l'intervalle (estimation utilisant k1)
    k2_pos = pos + 0.5 * dt * k1_p
    k2_vel = vel + 0.5 * dt * k1_v
    k2_v = accel_func(k2_pos, masses)
    k2_p = k2_vel

    # k3 : Pente au milieu (nouvelle estimation utilisant k2)
    k3_pos = pos + 0.5 * dt * k2_p
    k3_vel = vel + 0.5 * dt * k2_v
    k3_v = accel_func(k3_pos, masses)
    k3_p = k3_vel

    # k4 : Pente à la fin de l'intervalle
    k4_pos = pos + dt * k3_p
    k4_vel = vel + dt * k3_v
    k4_v = accel_func(k4_pos, masses)
    k4_p = k4_vel

    # Moyenne pondérée des pentes pour mettre à jour l'état
    # Poids : 1/6, 2/6, 2/6, 1/6
    new_pos = pos + (dt / 6.0) * (k1_p + 2*k2_p + 2*k3_p + k4_p)
    new_vel = vel + (dt / 6.0) * (k1_v + 2*k2_v + 2*k3_v + k4_v)

    return new_pos, new_vel