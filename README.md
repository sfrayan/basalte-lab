![Basalte Lab](assets/banniere.png)

<p align="center"><img alt="Licence MIT" src="https://img.shields.io/badge/licence-MIT-386BFF"> <img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-00D9FF"> <img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-925CFF"> <img alt="IA 100 % locale" src="https://img.shields.io/badge/IA-100%25%20locale-111B2B"></p>

<p align="center"><b>Neuf agents IA, chacun avec son métier, son caractère et son bot Discord, qui travaillent ensemble sans qu'on ait besoin d'intervenir.</b></p>

---

## Sommaire
- [La Ruche](#la-ruche)
- [Ce qu'elle sait faire](#ce-quelle-sait-faire)
- [Comment ça marche](#comment-ça-marche)
- [Ce qu'il y a dans le dépôt](#ce-quil-y-a-dans-le-dépôt)
- [Démarrage rapide](#démarrage-rapide)
- [Documentation](#documentation)

## La Ruche

![La Ruche](assets/la-ruche.png)

| Agent | Métier | Salon | En une phrase |
|---|---|---|---|
| **Nestor** | Chef de projet | #réunion | Le doyen posé qui découpe, relance et tranche |
| **Mentor** | Bras droit | #général | Le pote du fondateur, qui confie tout de suite le travail |
| **Athéna** | Architecte et CTO | #architecture | Exigeante, elle pose les contraintes avant de dessiner |
| **Héphaïstos** | Développeur | #dev | Le forgeron qui préfère montrer du code qui marche |
| **Argos** | Sécurité et qualité | #sécurité-qa | Rien ne lui échappe, il dit non quand c'est risqué |
| **Talos** | Écran et systèmes | #écran-ops | Le seul qui voit et clique à l'écran, laconique et fiable |
| **Dédale** | Design | #design | L'artiste qui explore trois pistes et défend la sienne |
| **Calliope** | Rédaction | #rédaction | La voix du Lab, comptes rendus et documentation |
| **Tirésias** | Recherche | #recherche | Le veilleur, offres d'emploi chaque matin à 7 h |

Le portrait complet de chacun : [docs/les-agents.md](docs/les-agents.md).

## Ce qu'elle sait faire

- 💬 **Répondre sur Discord** : Mentor répond dans #général sans qu'on le mentionne, chaque agent dans son salon.
- 🗂️ **Se répartir le travail** sur le tableau de Hermes : Nestor découpe, chacun avance sur ses cartes **en même temps** (jusqu'à 6 ou 7 à la fois sur les deux PC), dans son coin.
- 👁️ **Réagir tout de suite** : le Veilleur réveille Nestor dès qu'une idée arrive, qu'une carte bloque ou qu'un agent a fini. Pas d'horaires fixes.
- 💡 **Transformer les idées en travail** : une idée devient une carte, Nestor l'arbitre à son pilotage, sans attendre le fondateur.
- 🎙️ **Se réunir en vocal**, avec le fondateur ou en aparté entre agents ([basalte-salle](https://github.com/sfrayan/basalte-salle)).
- ⏰ **Travailler seule** : rapport du matin, recherche d'offres, gardien du PC, cartes plantées relancées toutes seules.
- 🔒 **Demander l'accord** avant ce qui ne se rattrape pas : envoyer, supprimer, installer, changer un réglage.

## Comment ça marche

```mermaid
flowchart TB
  F([Fondateur]) -->|message, mission, idée| M[Mentor / Nestor]
  M -->|cartes| K[(Kanban de Hermes)]
  K --> A1[Athéna] & A2[Héphaïstos] & A3[Dédale] & A4[Calliope] & A5[Tirésias]
  A1 & A2 & A3 & A4 & A5 -->|livrables| P[dossier projets]
  P --> R[Argos relit · Nestor vérifie]
  R -->|annonce| F
  A2 <-. aparté vocal .-> A1
```

Chaque agent est un profil de [Hermes Agent](https://github.com/NousResearch/hermes-agent) avec une âme (`ame-commune.md` + son rôle), son bot Discord et ses tâches planifiées. Les demandes d'IA passent par le contrôleur ([basalte-cluster](https://github.com/sfrayan/basalte-cluster)). Détails : [docs/fonctionnement.md](docs/fonctionnement.md).

## Ce qu'il y a dans le dépôt

```
basalte-lab/
├── ruche/                  ← le kit à copier sur le PC de l'IA
│   ├── equipe.json         qui est qui : noms, rôles, couleurs, salons
│   ├── ame-commune.md      les règles et la vie intérieure de tous
│   ├── roles/              le métier et le caractère de chacun (9 fichiers)
│   ├── basalte.py          monte le serveur Discord, branche Hermes, écrit les âmes, crée les tâches
│   ├── aparte.py           demande un aparté vocal entre agents
│   ├── monter-ruche.ps1    crée les profils Hermes
│   ├── ajouter-tokens.ps1  tu y colles les tokens des bots (ils restent sur ton PC)
│   ├── jobhunter_lire.py   lecture seule de Job Hunter pour les agents
│   ├── lire_salon.py, presentations.py, latence.py
│   ├── entretien/          outils toujours en service sur le PC de l'IA
│   │   ├── veilleur.py         réveille Nestor dès qu'il se passe quelque chose sur le tableau
│   │   ├── regler-ruche.py     règle Hermes pour que les agents travaillent en même temps
│   │   └── alleger-agents.py   allège ce que Hermes envoie au modèle à chaque tour
│   └── da/                 logo, bannière, avatars, portraits
├── historique/
│   ├── v1-employe/         la première version : un seul « employé IA »
│   └── v2-equipe/          la deuxième : une équipe de 4 profils
├── docs/                   la documentation
└── assets/                 les images du README
```

## Démarrage rapide

```powershell
# sur le PC de l'IA, avec Ollama et Hermes installés
cd ruche
.\monter-ruche.ps1                 # crée les profils
.\ajouter-tokens.ps1               # colle les tokens des 9 bots
python basalte.py identites         # repère les bots, prépare les invitations
python basalte.py serveur <ID>      # monte le serveur Discord
python basalte.py brancher          # règle Hermes et crée les tâches
schtasks /Run /TN Hermes_Gateway    # démarre
```

Le pas à pas complet : [docs/installation.md](docs/installation.md).

## Documentation

| Page | Contenu |
|---|---|
| [Installation](docs/installation.md) | Du serveur Discord vide aux 9 bots en ligne |
| [Fonctionnement](docs/fonctionnement.md) | Le cycle d'une idée, les coins, les apartés, une journée type, la mémoire |
| [Les agents](docs/les-agents.md) | Le portrait de chacun : métier, caractère, envies, défaut |
| [Réglages](docs/reglages.md) | `equipe.json`, les âmes, les listes de `basalte.py`, les `.env` |
| [Garde-fous](docs/garde-fous.md) | Les règles absolues et ce qui reste au fondateur |
| [Dépannage](docs/depannage.md) | Les problèmes déjà rencontrés et leur remède |
| [Historique](docs/historique.md) | Employé, équipe, Ruche : les trois versions |
| [Notes techniques](docs/notes-techniques.md) | Le carnet détaillé du kit et de la Salle |

> Les adresses dans les fichiers sont des exemples : `192.168.1.10` = le PC de l'IA (PC-NVIDIA), `192.168.1.20` = le second PC (PC-AMD). Aucun token, code, identifiant Discord ni donnée personnelle n'est dans ce dépôt.

## Les autres parties de Basalte

| | Dépôt | Ce que c'est |
|---|---|---|
| 🗺️ | [basalte](https://github.com/sfrayan/basalte) | La carte du projet : architecture, matériel, historique |
| 🐝 | [basalte-lab](https://github.com/sfrayan/basalte-lab) | La Ruche : 9 agents Hermes sur Discord |
| 🎙️ | [basalte-salle](https://github.com/sfrayan/basalte-salle) | Les réunions vocales avec les agents |
| ⚡ | [basalte-cluster](https://github.com/sfrayan/basalte-cluster) | Le contrôleur d'IA à deux PC |
| 🛠️ | [basalte-atelier](https://github.com/sfrayan/basalte-atelier) | Le poste de travail pour suivre et piloter les agents |
| 🧰 | [basalte-outils](https://github.com/sfrayan/basalte-outils) | Installation, accès, sauvegarde, déploiement |
| 💼 | [jobhunter](https://github.com/sfrayan/jobhunter) | Job Hunter, l'appli de recherche d'emploi (projet à part) |

## Licence

[MIT](LICENSE)
