# Solar System N-Body Simulation

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Astropy](https://img.shields.io/badge/Science-Astropy-orange)
![NumPy](https://img.shields.io/badge/Computing-NumPy-blueviolet)

Une simulation numérique haute performance du système solaire en temps réel, développée pour illustrer l'application de méthodes physiques rigoureuses dans une architecture logicielle moderne.

Ce projet sert de **Preuve de Concept (PoC)** démontrant une double compétence en **Physique Théorique** (Intégration RK4, Conservation de l'Énergie) et en **Développement Logiciel** (Optimisation Vectorielle, Architecture Modulaire).

---

## Fonctionnalités Clés

### Physique & Mathématiques
* **Intégrateur Runge-Kutta 4 (RK4) :** Utilisation d'un solveur d'ordre 4 pour garantir la stabilité orbitale sur de longues périodes (contrairement à la méthode d'Euler).
* **Données Réelles (JPL/NASA) :** Initialisation des corps célestes via les éphémérides DE421 du JPL (via la librairie `skyfield`), garantissant des positions et vitesses exactes à la date de simulation.
* **Validation Énergétique :** Surveillance en temps réel de l'Hamiltonien du système (Énergie Cinétique + Potentielle) pour valider la précision numérique.

### Ingénierie & Performance
* **Moteur Vectorisé (NumPy) :** Calculs des interactions gravitationnelles ($N^2$) entièrement vectorisés, permettant de simuler un grand nombre de corps sans boucles Python lentes.
* **Architecture "Sandwich" :** Séparation stricte entre la couche de données (Objets/Unités), la couche de calcul (Matrices pures) et la couche de présentation.
* **Gestion Robuste des Unités :** Utilisation d'`astropy.units` pour garantir la cohérence dimensionnelle (analyse dimensionnelle automatique).

### Visualisation Interactive
* **Rendu 3D Matplotlib :** Visualisation fluide avec traînées orbitales.
* **Caméra Dynamique :** Basculement temps réel entre repère Héliocentrique et Géocentrique.
* **Scaling Visuel :** Taille des planètes proportionnelle à $M^{1/3}$ pour respecter la hiérarchie des masses tout en restant visible.
* **HUD Détaillé :** Affichage des vecteurs d'état et métriques de simulation.

---

## Installation

1.  **Cloner le dépôt :**
    ```bash
    git clone [https://github.com/thomaslemoinecode/solar-system-nbody.git](https://github.com/thomaslemoinecode/solar-system-nbody.git)
    cd solar-system-nbody
    ```

2.  **Créer un environnement virtuel :**
    ```bash
    python -m venv venv
    # Activation (Windows) :
    .\venv\Scripts\activate
    # Activation (Mac/Linux) :
    source venv/bin/activate
    ```

3.  **Installer les dépendances :**
    ```bash
    pip install -r requirements.txt
    ```

---

## Utilisation

Lancez la simulation par défaut (démarre aujourd'hui avec les planètes principales) :
```bash
python main.py