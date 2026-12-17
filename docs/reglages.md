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

## Le modèle
Chaque profil utilise le modèle réglé dans son `config.yaml` de Hermes, par le relais du contrôleur (`http://127.0.0.1:11500/v1`), avec 65 536 jetons de contexte.
