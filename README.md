```markdown
# 🚦 Traffic-Light-FSM : Simulateur Synchrone de Feu Tricolore avec Bascules D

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
- **Gestion des Événements :** Prise en compte d'un appui bouton piéton déclenchant le cycle de transition.
- **Historique des États :** Enregistrement et affichage formaté de toutes les transitions effectives dans la console.
- **Interface Interactive :** Un tableau de bord dynamique utilisant `ipywidgets` pour piloter la simulation en temps réel.
- **Visualisation Graphique :** Chronogrammes générés avec `Matplotlib` mettant en relation l'évolution des états de la FSM et l'état de la sortie physique (Feu Vert Piéton) au fil du temps.

---

## 🚀 Comment l'utiliser ?

### Prérequis
Assurez-vous d'avoir installé les dépendances nécessaires :
```bash
pip install matplotlib ipywidgets
```

### Structure des fichiers à uploader
1. `traffic_light_fsm.py` : Contient tout le code source Python (les classes `DFlipFlop`, `TrafficLightFSM` et la logique de simulation).
2. `README.md` : Ce fichier de description.
```
