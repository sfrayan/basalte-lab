# Les réglages de la Ruche

## `ruche/equipe.json`
La source de tout le reste.

| Clé | Rôle |
|---|---|
| `entreprise`, `equipe`, `slogan`, `devise` | Le nom du serveur Discord, de l'équipe, et les textes de la bannière |
| `couleurs` | La palette (minuit, marine, cyan, bleu, violet, titane) |
| `agents[].profil` | Le nom du profil Hermes (`default` = Nestor) |
| `agents[].nom`, `pseudo`, `titre`, `groupe` | Ce qui s'affiche sur Discord |
| `agents[].accent`, `visiere`, `glyphe` | Le dessin de son avatar (`da/fabriquer-da.py`) |
| `agents[].salon` | Son salon d'attache (atelier) |
| `agents[].casquettes` | Ses métiers, repris dans son âme |

## Les âmes
- `ruche/ame-commune.md` : ce qui vaut pour tous (règles absolues, autonomie, comment débloquer, vie intérieure, réunions).
- `ruche/roles/<profil>.md` : le métier et le caractère.
- `python basalte.py ames` assemble les deux dans le `SOUL.md` de chaque profil, en gardant une copie de l'ancien.
- Puis `hermes -p <profil> sessions refresh-prompts` pour chacun des 9 : sans ça, une conversation en cours garde l'ancienne âme.

## Dans `ruche/basalte.py`
| Liste | Rôle |
|---|---|
| `AUTONOMIE` | Les rendez-vous autonomes de chaque agent (pilotage de Nestor, réunion du matin, journal de la semaine…). Créés comme tâches planifiées de Hermes. |
| `TACHES_LOCALES` | Les tâches qui travaillent seulement dans le bureau, sans message Discord (la recherche d'offres de Tirésias). `basalte.py taches` les crée. |
| `ACTIONS_DISCORD` | Ce que les agents ont le droit de faire sur le serveur : lire, épingler, créer des fils. Jamais supprimer ni toucher aux rôles. |

## Dans les `.env` de Hermes (sur le PC, jamais dans le dépôt)
| Variable | Rôle |
|---|---|
| `DISCORD_BOT_TOKEN` | Le token du bot de ce profil (écrit par `ajouter-tokens.ps1`) |
| `DISCORD_HOME_CHANNEL` | Le salon où il poste ses tâches planifiées |
| `DISCORD_ALLOW_BOTS=mentions` | Un bot ne lit un autre bot que s'il le mentionne (évite les boucles) |
| `API_SERVER_KEY` | Allume le serveur API de Hermes, utilisé par l'Atelier pour la parole directe |

## Les outils d'entretien (`ruche/entretien/`)
| Script | Ce qu'il règle |
|---|---|
| `regler-ruche.py --places 4 --chef ruche-chef --equipe ruche-equipe` | Le nombre de cartes en cours en même temps (une par agent), le modèle de chaque profil (« chef » pour Nestor et Athéna, « équipe » pour les autres), et le serveur API de Hermes pour l'Atelier. `--voir` montre sans rien changer. |
| `alleger-agents.py` | Retire les outils que les agents n'utilisent jamais (sauf pour Talos, qui garde son écran), compresse l'historique à 35 % du contexte et garde 12 messages récents. `--voir` montre sans rien changer. |
| `veilleur.py` | Pas de réglage : il tourne en continu (tâche `Basalte_Veilleur`) et note ce qu'il fait dans `veilleur.log`. |

Les deux premiers font une copie de chaque fichier touché avant de le modifier, et ne redémarrent rien : la passerelle de Hermes prend les réglages à son prochain démarrage.

## Le modèle
Chaque profil demande un rôle plutôt qu'un modèle précis : `ruche-chef` ou `ruche-equipe`, par le relais du contrôleur (`http://127.0.0.1:11500/v1`). Le relais choisit la carte. Aujourd'hui, c'est qwen3.5 9B sur llama.cpp, sur les deux PC.
