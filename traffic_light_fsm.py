"""
Synchronous Traffic Light Controller (Moore Finite State Machine)
Author: Dina Larbi (Licence EEEA)
Description: Cycle-accurate simulation of a sequential digital circuit using
             D Flip-Flops, state transition logging, and timing diagrams.
"""


class DFlipFlop:
    """Modélise une bascule D matérielle (mémoire 1 bit synchrone)."""
    def __init__(self, initial_state=0):
        self.q = initial_state  # Sortie actuelle Q
        self.d = initial_state  # Entrée D (en attente du front d'horloge)

    def set_input(self, d_value):
        if d_value not in (0, 1):
            raise ValueError("Erreur logique : une bascule n'accepte que 0 ou 1.")
        self.d = d_value

    def clock_tick(self):
        """Au front montant de l'horloge, la sortie Q recopie l'entrée D."""
        self.q = self.d


class TrafficLightFSM:
    """Machine à états finis (Moore) pilotant un carrefour Voitures + Piétons."""
    def __init__(self):
        # Registre d'état : 2 bascules D pour coder 4 états (00, 01, 10, 11)
        self.q1 = DFlipFlop(0)
        self.q0 = DFlipFlop(0)

        # Compteur synchrone pour mesurer le temps passé dans chaque état
        self.timer = 0
        self.next_timer = 0

        # Historique des changements d'état
        self.history = []
        self._log_state(0)  # Enregistre l'état initial à t = 0

    def get_current_state(self):
        """Décode l'état binaire des deux bascules en nom lisible."""
        bits = (self.q1.q, self.q0.q)
        if bits == (0, 0): return "S0"
        if bits == (0, 1): return "S1"
        if bits == (1, 0): return "S2"
        if bits == (1, 1): return "S3"

    def _log_state(self, step):
        """Enregistre l'état actuel dans l'historique s'il y a un changement ou au départ."""
        state_name = self.get_current_state()
        # On n'ajoute à l'historique que s'il s'agit du premier enregistrement
        # ou si l'état actuel est différent du dernier état enregistré.
        if not self.history or self.history[-1]['state'] != state_name:
            self.history.append({
                "step": step,
                "state": state_name,
                "bits": f"{self.q1.q}{self.q0.q}"
            })

    def compute_next_state(self, button, rst):
        """
        1. LOGIQUE COMBINATOIRE (Transitions)
        Calcule le prochain état (D1, D0) et la prochaine valeur du timer
        en fonction de l'état actuel et des entrées (button, rst).
        """
        if rst == 1:
            self.q1.set_input(0)
            self.q0.set_input(0)
            self.next_timer = 0
            return

        state = self.get_current_state()

        if state == "S0":  # Voitures VERT, Piétons ROUGE
            if button == 1:
                self.q1.set_input(0)
                self.q0.set_input(1)  # Vers S1 (01)
                self.next_timer = 0
            else:
                self.q1.set_input(0)
                self.q0.set_input(0)  # Reste en S0 (00)
                self.next_timer = 0

        elif state == "S1":  # Voitures ORANGE, Piétons ROUGE (durée : 2s)
            if self.timer >= 2:
                self.q1.set_input(1)
                self.q0.set_input(0)  # Vers S2 (10)
                self.next_timer = 0
            else:
                self.q1.set_input(0)
                self.q0.set_input(1)  # Reste en S1 (01)
                self.next_timer = self.timer + 1

        elif state == "S2":  # Voitures ROUGE, Piétons VERT (durée : 5s)
            if self.timer >= 5:
                self.q1.set_input(1)
                self.q0.set_input(1)  # Vers S3 (11)
                self.next_timer = 0
            else:
                self.q1.set_input(1)
                self.q0.set_input(0)  # Reste en S2 (10)
                self.next_timer = self.timer + 1

        elif state == "S3":  # Sécurité TOUT ROUGE (durée : 1s)
            if self.timer >= 1:
                self.q1.set_input(0)
                self.q0.set_input(0)  # Retour à S0 (00)
                self.next_timer = 0
            else:
                self.q1.set_input(1)
                self.q0.set_input(1)  # Reste en S3 (11)
                self.next_timer = self.timer + 1

    def tick(self, step):
        """
        2. LOGIQUE SÉQUENTIELLE (Front montant d'horloge)
        Fait basculer toutes les mémoires simultanément.
        """
        self.q1.clock_tick()
        self.q0.clock_tick()
        self.timer = self.next_timer
        self._log_state(step)

    def get_outputs(self):
        """
        3. LOGIQUE DE SORTIE (Machine de Moore)
        Allume les lampes uniquement selon l'état actuel des bascules.
        """
        state = self.get_current_state()

        if state == "S0":
            return {"V_vert": 1, "V_orange": 0, "V_rouge": 0, "P_vert": 0, "P_rouge": 1}
        elif state == "S1":
            return {"V_vert": 0, "V_orange": 1, "V_rouge": 0, "P_vert": 0, "P_rouge": 1}
        elif state == "S2":
            return {"V_vert": 0, "V_orange": 0, "V_rouge": 1, "P_vert": 1, "P_rouge": 0}
        elif state == "S3":
            return {"V_vert": 0, "V_orange": 0, "V_rouge": 1, "P_vert": 0, "P_rouge": 1}

    def display_history(self):
        """Affiche proprement l'historique des changements d'état."""
        print("\n=== HISTORIQUE DES CHANGEMENTS D'ÉTAT ===")
        print("Étape  | État | Registres (Q1Q0) | Description de la transition")
        print("-" * 70)
        descriptions = {
            "S0": "Voitures VERT  / Piétons ROUGE (Repos)",
            "S1": "Voitures ORANGE / Piétons ROUGE (Transition)",
            "S2": "Voitures ROUGE  / Piétons VERT  (Passage Piétons)",
            "S3": "Voitures ROUGE  / Piétons ROUGE (Sécurité)"
        }
        for record in self.history:
            desc = descriptions.get(record['state'], "")
            print(f"t={record['step']:02d}s  |  {record['state']}  |       {record['bits']}       | {desc}")


# =====================================================================
# BANC DE TEST (Simulation sur 15 secondes)
# =====================================================================
if __name__ == "__main__":
    fsm = TrafficLightFSM()

    # Scénario d'entrée : un piéton appuie sur le bouton à t = 2s
    appuis_bouton = [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]

    print("Temps | Bouton | État (Q1Q0) | Timer | Voitures (V/O/R) | Piétons (V/R)")
    print("-" * 72)

    for t in range(len(appuis_bouton)):
        btn = appuis_bouton[t]

        # 1. On lit l'état et les sorties actuelles
        etat = fsm.get_current_state()
        feux = fsm.get_outputs()

        # Affichage propre dans la console
        v_str = f"{feux['V_vert']}/{feux['V_orange']}/{feux['V_rouge']}"
        p_str = f"{feux['P_vert']}/{feux['P_rouge']}"
        print(f"t={t:02d}s |   {btn}    |   {etat} ({fsm.q1.q}{fsm.q0.q})   |  {fsm.timer}s   |      {v_str}       |     {p_str}")

        # 2. Phase combinatoire : on prépare le prochain état
        fsm.compute_next_state(button=btn, rst=0)

        # 3. Front montant d'horloge : on valide le changement pour t+1 (étape t+1)
        fsm.tick(step=t+1)

    # Affichage final de l'historique
    fsm.display_history()

import matplotlib.pyplot as plt

# 1. Reconstruire l'état à chaque seconde de la simulation
# Nous allons rejouer la simulation ou lire l'historique pour l'associer à chaque instant t
temps = list(range(len(appuis_bouton)))
etats_par_seconde = []

# Pour chaque seconde t, on cherche l'état actif dans l'historique
for t in temps:
    # Trouver le dernier état enregistré dont le temps 'step' est inférieur ou égal à t
    etat_actif = fsm.history[0]['state']
    for record in fsm.history:
        if record['step'] <= t:
            etat_actif = record['state']
    etats_par_seconde.append(etat_actif)

# Mappage des états sous forme d'indices numériques pour l'affichage graphique (S0=0, S1=1, S2=2, S3=3)
mapping_etats = {"S0": 0, "S1": 1, "S2": 2, "S3": 3}
indices_etats = [mapping_etats[e] for e in etats_par_seconde]

# 2. Configuration du graphique Matplotlib
plt.figure(figsize=(12, 5))

# Tracer l'évolution avec un graphique en escalier (post-step)
plt.step(temps, indices_etats, where='post', color='b', linewidth=2, label="État de la FSM")

# Surligner l'instant d'appui sur le bouton (t=2s)
for t, btn in enumerate(appuis_bouton):
    if btn == 1:
        plt.axvline(x=t, color='r', linestyle='--', alpha=0.7, label="Appui bouton (Piéton)")

# Personnalisation des axes et de la grille
plt.title("Évolution temporelle et transitions d'états de la FSM (Feu Tricolore)", fontsize=12, fontweight='bold')
plt.xlabel("Temps (secondes)", fontsize=10)
plt.ylabel("États de la Machine", fontsize=10)
plt.xticks(temps)
plt.yticks([0, 1, 2, 3], [
    "S0 : Vert Voitures\n(Repos)",
    "S1 : Orange Voitures\n(2s)",
    "S2 : Vert Piétons\n(5s)",
    "S3 : Tout Rouge\n(1s)"
])

plt.grid(True, linestyle=':', alpha=0.6)
plt.legend(loc="upper right")
plt.tight_layout()
plt.show()

import matplotlib.pyplot as plt

# 1. Reconstruire l'état et la sortie 'Piéton Vert' à chaque seconde
temps = list(range(len(appuis_bouton)))
etats_par_seconde = []
pieton_vert_par_seconde = []

# Nous ré-instancions temporairement une FSM pour simuler proprement chaque seconde et lire ses sorties
fsm_simulation = TrafficLightFSM()
for t in temps:
    btn = appuis_bouton[t]
    etats_par_seconde.append(fsm_simulation.get_current_state())

    # Récupérer la valeur du feu piéton vert (0 ou 1)
    sorties = fsm_simulation.get_outputs()
    pieton_vert_par_seconde.append(sorties["P_vert"])

    # Évolution
    fsm_simulation.compute_next_state(button=btn, rst=0)
    fsm_simulation.tick(step=t+1)

# Mappage numérique des états
mapping_etats = {"S0": 0, "S1": 1, "S2": 2, "S3": 3}
indices_etats = [mapping_etats[e] for e in etats_par_seconde]

# 2. Configuration du graphique avec deux courbes
fig, ax1 = plt.subplots(figsize=(12, 6))

# Courbe 1 : États de la FSM (axe principal à gauche)
color_fsm = 'tab:blue'
ax1.set_xlabel('Temps (secondes)', fontsize=10)
ax1.set_ylabel('États de la FSM', color=color_fsm, fontsize=10)
step_fsm = ax1.step(temps, indices_etats, where='post', color=color_fsm, linewidth=2.5, label="État de la FSM")
ax1.tick_params(axis='y', labelcolor=color_fsm)
ax1.set_yticks([0, 1, 2, 3])
ax1.set_yticklabels([
    "S0 : Vert Voitures\n(Repos)",
    "S1 : Orange Voitures\n(2s)",
    "S2 : Vert Piétons\n(5s)",
    "S3 : Tout Rouge\n(1s)"
])

# Axe secondaire (droite) pour le signal Piéton Vert
ax2 = ax1.twinx()
color_p_vert = 'tab:green'
ax2.set_ylabel('Signal Piéton Vert (0/1)', color=color_p_vert, fontsize=10)
step_p_vert = ax2.step(temps, pieton_vert_par_seconde, where='post', color=color_p_vert, linewidth=2, linestyle='--', label="Sortie: Piéton Vert")
ax2.tick_params(axis='y', labelcolor=color_p_vert)
ax2.set_yticks([0, 1])
ax2.set_yticklabels(["Éteint (0)", "Allumé (1)"])

# Surligner l'appui sur le bouton
line_btn = None
for t, btn in enumerate(appuis_bouton):
    if btn == 1:
        line_btn = ax1.axvline(x=t, color='r', linestyle=':', alpha=0.8, label="Appui bouton (Piéton)")

# Titre et Grille
plt.title("Corrélation entre l'état de la FSM et le signal 'Piéton Vert'", fontsize=12, fontweight='bold')
ax1.set_xticks(temps)
ax1.grid(True, linestyle=':', alpha=0.5)

# Regrouper les légendes des deux axes
lines = step_fsm + step_p_vert + ([line_btn] if line_btn else [])
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='upper right')

plt.tight_layout()
plt.show()

import ipywidgets as widgets
from IPython.display import display, clear_output
import matplotlib.pyplot as plt

# Variables de contrôle de la simulation interactive
interactive_fsm = TrafficLightFSM()
current_time = 0
button_pressed_latched = 0

# Historique pour le graphique en temps réel
hist_temps = [0]
hist_etats = [0] # S0 = 0
hist_p_vert = [0]
hist_appuis = [0]

# Composants d'interface (Widgets)
out = widgets.Output()
btn_pedestrian = widgets.Button(description="🚨 Appui Bouton Piéton", button_style='warning', layout=widgets.Layout(width='180px'))
btn_tick = widgets.Button(description="➡️ Passer à t + 1s", button_style='primary', layout=widgets.Layout(width='150px'))
btn_reset = widgets.Button(description="🔄 Réinitialiser", button_style='danger', layout=widgets.Layout(width='120px'))

def update_view():
    global current_time, button_pressed_latched
    with out:
        clear_output(wait=True)

        # Récupération de l'état actuel et des sorties
        etat = interactive_fsm.get_current_state()
        feux = interactive_fsm.get_outputs()

        # Création d'un affichage textuel stylisé pour les feux actuels
        v_light = "🟢 VERT" if feux['V_vert'] else ("🟡 ORANGE" if feux['V_orange'] else "🔴 ROUGE")
        p_light = "🟢 VERT" if feux['P_vert'] else "🔴 ROUGE"

        print(f"================ SIMULATION INTERACTIVE (t = {current_time}s) ================")
        print(f"État de la FSM             : {etat} (Bascules Q1Q0 = {interactive_fsm.q1.q}{interactive_fsm.q0.q})")
        print(f"Timer interne de l'état    : {interactive_fsm.timer}s")
        print(f"Entrée Bouton mémorisée    : {'[OUY] Demande en cours' if button_pressed_latched else '[NON] Aucun appel'}")
        print("-" * 70)
        print(f"🚦 FEU VOITURES : {v_light}")
        print(f"🚶 FEU PIÉTONS  : {p_light}")
        print("=================================================================\n")

        # Dessiner le graphique actualisé en temps réel
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 5), sharex=True)

        # Graphique des états de la FSM
        ax1.step(hist_temps, hist_etats, where='post', color='tab:blue', linewidth=2, label="État FSM")
        ax1.set_yticks([0, 1, 2, 3])
        ax1.set_yticklabels(["S0 (Repos)", "S1 (Orange)", "S2 (Vert P.)", "S3 (Sécurité)"])
        ax1.grid(True, linestyle=':', alpha=0.5)
        ax1.legend(loc="upper left")
        ax1.set_title("Chronogrammes de la simulation interactive")

        # Graphique du feu piéton vert
        ax2.step(hist_temps, hist_p_vert, where='post', color='tab:green', linewidth=2, label="Feu Piéton Vert (Sortie)")
        ax2.set_yticks([0, 1])
        ax2.set_yticklabels(["Rouge", "Vert"])
        ax2.set_xlabel("Temps (secondes)")
        ax2.grid(True, linestyle=':', alpha=0.5)
        ax2.legend(loc="upper left")

        # Marquer les instants où le bouton a été pressé
        for idx, press in enumerate(hist_appuis):
            if press == 1:
                ax1.axvline(x=idx, color='red', linestyle=':', alpha=0.6)
                ax2.axvline(x=idx, color='red', linestyle=':', alpha=0.6)

        plt.tight_layout()
        plt.show()

def on_pedestrian_clicked(b):
    global button_pressed_latched
    button_pressed_latched = 1
    update_view()

def on_tick_clicked(b):
    global current_time, button_pressed_latched

    # Enregistrer la valeur actuelle pour l'historique de l'étape en cours
    # 1. Calcul du prochain état de la FSM basé sur l'entrée échantillonnée
    interactive_fsm.compute_next_state(button=button_pressed_latched, rst=0)

    # Une fois l'entrée consommée à l'état S0 pour lancer la transition, on la reset
    if interactive_fsm.get_current_state() == "S0" and button_pressed_latched == 1:
        # Consommation immédiate après avoir déclenché la transition logique
        button_pressed_latched = 0

    # 2. On applique le tick d'horloge pour passer au pas de temps suivant
    current_time += 1
    interactive_fsm.tick(step=current_time)

    # 3. Enregistrement des données actuelles pour mise à jour du graphe
    mapping = {"S0": 0, "S1": 1, "S2": 2, "S3": 3}
    hist_temps.append(current_time)
    hist_etats.append(mapping[interactive_fsm.get_current_state()])
    hist_p_vert.append(interactive_fsm.get_outputs()["P_vert"])
    hist_appuis.append(button_pressed_latched)

    update_view()

def on_reset_clicked(b):
    global interactive_fsm, current_time, button_pressed_latched, hist_temps, hist_etats, hist_p_vert, hist_appuis
    interactive_fsm = TrafficLightFSM()
    current_time = 0
    button_pressed_latched = 0
    hist_temps = [0]
    hist_etats = [0]
    hist_p_vert = [0]
    hist_appuis = [0]
    update_view()

# Liaison des événements aux boutons
btn_pedestrian.on_click(on_pedestrian_clicked)
btn_tick.on_click(on_tick_clicked)
btn_reset.on_click(on_reset_clicked)

# Rendu de l'interface graphique
layout_boutons = widgets.HBox([btn_pedestrian, btn_tick, btn_reset])
display(layout_boutons, out)

# Initialisation de la vue
update_view()

"""# 🚦 Traffic-Light-FSM : Simulateur Synchrone de Feu Tricolore avec Bascules D

Ce projet implémente une **Machine à États Finis (FSM)** de type Moore modélisant un carrefour routier intelligent équipé d'un passage piéton à bouton-poussoir.

La particularité de cette simulation est de reproduire le comportement matériel réaliste d'un circuit logique séquentiel en modélisant des **bascules D (D Flip-Flops)** comme registres de mémorisation d'état.

---

## 📝 Caractéristiques du Projet

- **Modélisation Matérielle Abstraite :** Implémentation d'une classe `DFlipFlop` simulant le comportement synchrone sur front montant d'horloge.
- **Machine de Moore à 4 États :**
  - `S0` (00) : Feu vert voitures / feu rouge piétons (État de repos).
  - `S1` (01) : Feu orange voitures (durée : 2s) / feu rouge piétons.
  - `S2` (10) : Feu rouge voitures / feu vert piétons (durée : 5s).
  - `S3` (11) : Tout rouge de sécurité (durée : 1s).
- **Gestion des Événements :** Prise en compte asynchrone d'un appui bouton piéton déclenchant le cycle de transition.
- **Historique des États :** Enregistrement et affichage formaté de toutes les transitions effectives dans la console.
- **Visualisation Graphique :** Chronogrammes générés avec `Matplotlib` mettant en relation l'évolution des états de la FSM et l'état de la sortie physique (Feu Vert Piéton) au fil du temps.

---

## 📊 Graphique et Corrélation Temporelle

Le script génère un graphique double axe montrant l'interaction entre les signaux :
- **Courbe Bleue (continue) :** L'état actuel décodé de la FSM (S0 à S3).
- **Courbe Verte (pointillée) :** Le signal de commande envoyé à la lampe verte du piéton (`P_vert`).
- **Ligne Rouge (pointillée) :** L'événement d'appui sur le bouton d'appel piéton.

---

## 🚀 Comment l'utiliser ?

### Prérequis
Assurez-vous d'avoir installé les dépendances nécessaires :
```bash
pip install matplotlib
```

### Exécution du script
Lancez simplement le script Python principal pour observer la simulation dans votre terminal et générer le graphique :
```bash
python traffic_light_fsm.py
```
"""
