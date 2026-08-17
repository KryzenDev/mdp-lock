<div align="center">

<img src="assets/logo_128.png" width="128" alt="Logo MDP Lock">

# MDP Lock

**Générateur de mots de passe sécurisé, local et sans dépendance.**

By KryzenDev

![Python](https://img.shields.io/badge/Python-3.8%2B-22D3A6?logo=python&logoColor=white)
![Dépendances](https://img.shields.io/badge/d%C3%A9pendances-aucune-22D3A6)
![Plateforme](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-233140)
![Licence](https://img.shields.io/badge/licence-MIT-233140)

<img src="assets/screenshot.png" width="420" alt="Aperçu de MDP Lock">

</div>

---

## Pourquoi

La plupart des générateurs en ligne vous demandent de faire confiance à un serveur pour
créer un secret. MDP Lock fait le contraire : tout est tiré **localement**, avec le
générateur cryptographique du système, et rien ne quitte votre machine.

L'interface affiche l'**entropie réelle** en bits plutôt qu'une vague barre « fort / faible »,
pour que vous sachiez ce que vaut vraiment le mot de passe que vous êtes en train de copier.

## Sécurité

| Choix technique | Pourquoi ça compte |
|---|---|
| Module `secrets` (CSPRNG du système) | Imprévisible, contrairement à `random` qui est rejouable à partir de sa graine |
| Au moins un caractère de chaque jeu actif, puis mélange complet | Aucune position n'est devinable, la contrainte ne crée pas de motif |
| Entropie affichée en bits (`longueur × log₂(alphabet)`) | Une mesure vérifiable, pas un score arbitraire |
| Estimation du cassage hors-ligne à 10¹² essais/s | Le scénario réaliste : une fuite de base de données, pas un formulaire de login |
| Presse-papiers vidé automatiquement après 30 s | Limite la fenêtre pendant laquelle le secret traîne en mémoire |
| Vidage conditionnel | Le presse-papiers n'est effacé que s'il contient encore *ce* mot de passe |
| Zéro réseau, zéro fichier écrit | Rien à intercepter, aucun historique sur le disque |

> L'entropie affichée est celle du **générateur**, pas d'un mot de passe que vous auriez
> choisi vous-même. Elle est exacte ici précisément parce que le tirage est uniforme.

## Fonctionnalités

- Longueur réglable de **6 à 64** caractères
- Jeux de caractères activables : minuscules, majuscules, chiffres, symboles
- Option **exclure les caractères ambigus** (`I l 1 | O 0 o` et guillemets)
- Jauge de force à 5 niveaux : Très faible → Excellent
- Copie en un clic, avec compte à rebours avant effacement automatique
- Impossible de désactiver le dernier jeu de caractères actif
- Interface sombre « coffre-fort », widgets dessinés à la main, effet de déchiffrement
  à chaque génération

## Installation

Aucune dépendance : **Python 3.8+** avec tkinter, inclus dans l'installateur officiel.

```bash
git clone https://github.com/KryzenDev/mdp-lock.git
cd mdp-lock
python mdp_lock.py
```

Sous Windows, vous pouvez aussi double-cliquer sur **`Lancer MDP Lock.bat`** : l'app
s'ouvre sans fenêtre de console.

### Un raccourci avec le logo en icône

Un fichier `.bat` ne peut pas porter d'icône personnalisée — Windows lui impose toujours
l'icône générique des fichiers de commandes. Pour obtenir un lanceur avec le logo :

```powershell
powershell -ExecutionPolicy Bypass -File tools\creer_raccourci.ps1
```

Cela crée un **`MDP Lock.lnk`** à la racine du projet, icône du cadenas comprise. Le
raccourci contient des chemins absolus, il est donc généré localement plutôt que
versionné (et ignoré par git). Copiez-le où vous voulez : bureau, menu Démarrer,
barre des tâches.

<details>
<summary>Linux : si tkinter manque</summary>

```bash
sudo apt install python3-tk
```
</details>

## Raccourcis clavier

| Touche | Action |
|---|---|
| `Entrée` ou `Espace` | Générer un nouveau mot de passe |
| `Ctrl` + `C` | Copier |
| `Échap` | Quitter |

## Structure du projet

```
mdp-lock/
├── mdp_lock.py                 # l'application complète, un seul fichier
├── Lancer MDP Lock.bat         # lanceur Windows sans console
├── assets/                     # logo, icône, capture d'écran
└── tools/
    ├── make_logo.py            # régénère le logo (nécessite Pillow, hors app)
    └── creer_raccourci.ps1     # crée le raccourci Windows avec l'icône
```

Le logo est généré par script et versionné. Pour le modifier :

```bash
pip install Pillow
python tools/make_logo.py
```

L'application ne dépend **pas** de Pillow : si le dossier `assets/` est absent, elle
retombe sur un cadenas dessiné directement en tkinter.

## Licence

[MIT](LICENSE) — © 2026 KryzenDev
