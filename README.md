# Basalte Lab : la Ruche

Une petite entreprise d'agents IA qui vit sur un PC de la maison. Neuf agents [Hermes](https://github.com/NousResearch/hermes-agent), chacun avec son nom, son métier, son caractère et son propre bot Discord. Ils se parlent, se confient du travail, et rendent compte au fondateur (le seul humain) sur un serveur Discord privé.

Tout tourne en local avec Ollama : aucune IA payante, rien dans le cloud.

![La Ruche](lab/da/png/planche-basalte-lab.png)

| Agent | Profil Hermes | Métier | Salon |
|---|---|---|---|
| Nestor | default | Chef de projet : répartit et suit les missions | #réunion |
| Mentor | mentor | Bras droit et pote du fondateur | #général |
| Athéna | architecte | Architecte et CTO | #architecture |
| Héphaïstos | developpeur | Développeur | #dev |
| Argos | securite | Sécurité et relecture | #sécurité-qa |
| Talos | ecran | Écran et systèmes (le seul qui voit l'écran) | #écran-ops |
| Dédale | designer | Design et direction artistique | #design |
| Calliope | redacteur | Rédaction, comptes rendus | #rédaction |
| Tirésias | chercheur | Recherche et veille (offres d'emploi chaque matin) | #recherche |

## Comment ça marche

```mermaid
flowchart TB
  F([Fondateur]) -->|message ou mention| M[Mentor ou Nestor]
  M -->|crée des cartes| K[(Kanban de Hermes)]
  K --> A1[Athéna] & A2[Héphaïstos] & A3[Dédale] & A4[Calliope] & A5[Tirésias]
  A1 & A2 & A3 & A4 & A5 -->|résultat| N[Nestor relit]
  N -->|livré, avec les fichiers| F
  G[Gardien du PC, toutes les 30 min] -->|alertes| D[#gardien-pc]
```

- **Une âme par agent.** `ame-commune.md` (les règles de tous) + `roles/<profil>.md` (son métier et sa personnalité : ce qu'il veut, ce qui l'agace, son défaut, ses relations avec les autres). `basalte.py ames` assemble les deux dans le `SOUL.md` de chaque profil.
- **Ils agissent sans demander la permission.** Ils annoncent leur choix en une ligne et le font. Ils se confient le travail entre eux. Ils ne posent une question que s'ils sont vraiment bloqués.
- **Mais jamais l'irréversible sans accord écrit** : rien n'est envoyé hors de la maison, rien n'est supprimé, aucun réglage n'est changé et rien n'est installé sans l'accord du fondateur. Une action refusée ne se contourne pas.
- **Un bureau à eux.** Chaque agent travaille dans `%USERPROFILE%\Employe` (projets, sorties, carnets). Ailleurs, il demande.
- **Des tâches planifiées** : rapport du matin (7 h 45), offres d'emploi par Tirésias (7 h), gardien du PC (toutes les 30 min, sans IA), et des tâches d'autonomie.

## Ce qu'il y a dedans

- `lab/` : la Ruche d'aujourd'hui.
  - `equipe.json` : qui est qui (noms, rôles, couleurs, salons). Tout le reste en découle.
  - `ame-commune.md` et `roles/` : les règles et la personnalité.
  - `basalte.py` : `identites` (lit les tokens sans les afficher), `serveur` (salons, rôles, avatars, accueil), `brancher` (réglages Hermes et tâches), `ames`, `taches`, `avatars`.
  - `monter-ruche.ps1` : crée les profils Hermes. `ajouter-tokens.ps1` : tu y colles toi-même les tokens des bots, ils restent sur ton PC.
  - `jobhunter_lire.py` : lecture seule de Job Hunter pour les agents. `lire_salon.py`, `presentations.py`, `latence.py` : petits outils.
  - `da/` : logo, bannière, avatars et portraits.
- `employe/` : la première version (15/12), un seul « employé IA » avec son contrat de travail (`SOUL.md`), le rapport du matin et le gardien du PC (`gardien.py`).
- `equipe/` : la deuxième version, 4 profils (chef, chercheur, rédacteur, écran), et la liste des applis que l'agent écran a le droit de toucher.

Les détails techniques et les commandes sont dans `lab/LISEZMOI.md`.

## Pour l'essayer

Il te faut Windows, [Ollama](https://ollama.com) avec un modèle (un contexte de 64K minimum pour Hermes), Hermes, et un bot Discord par agent (créé sur le portail développeur de Discord).

1. Installe Hermes (`installer-hermes.ps1` dans [basalte-outils](https://github.com/sfrayan/basalte-outils)).
2. Copie ce dépôt sur le PC de l'IA, puis lance `lab\monter-ruche.ps1`.
3. Colle les tokens de tes bots avec `lab\ajouter-tokens.ps1`. Ne les mets jamais dans un fichier du dépôt.
4. Lance `basalte.py identites`, `basalte.py serveur`, puis `basalte.py brancher`.
5. Après chaque changement d'âme : `basalte.py ames`, puis `hermes -p <profil> sessions refresh-prompts` pour que la conversation en cours le voie.

## Limites connues

- Un seul modèle sur une seule carte : les agents attendent leur tour (plusieurs minutes quand tout le monde travaille). Le contrôleur ([basalte-cluster](https://github.com/sfrayan/basalte-cluster)) aide en ajoutant la carte du second PC.
- Le modèle se trompe parfois (noms écorchés, lettres cyrilliques, brouillons au lieu de réponses) : Nestor relit avant d'annoncer.
- Trop de recherches web d'un coup saturent le contexte : la consigne des offres est volontairement courte (3 ou 4 recherches).

Rien de secret n'est dans ce dépôt : pas de token, pas d'identifiant Discord, pas de donnée perso. Les adresses dans les fichiers sont des exemples : `192.168.1.10` = le PC de l'IA (PC-NVIDIA), `192.168.1.20` = le second PC (PC-AMD). Remplace-les par les tiennes.

## Les autres parties de Basalte

| Dépôt | Ce que c'est |
|---|---|
| [basalte](https://github.com/sfrayan/basalte) | La carte de tout le projet : schéma, historique, par où commencer |
| [basalte-lab](https://github.com/sfrayan/basalte-lab) | La Ruche : 9 agents Hermes, chacun son bot Discord |
| [basalte-salle](https://github.com/sfrayan/basalte-salle) | La Salle : réunions vocales avec les agents sur Discord |
| [basalte-cluster](https://github.com/sfrayan/basalte-cluster) | Le contrôleur d'IA : relais, page de contrôle, secours, mode jeu, fusion des 2 cartes |
| [basalte-atelier](https://github.com/sfrayan/basalte-atelier) | L'Atelier : le poste de travail pour suivre et piloter les agents |
| [basalte-outils](https://github.com/sfrayan/basalte-outils) | Les outils autour : accès à distance, installation, sauvegarde, déploiement |
| [jobhunter](https://github.com/sfrayan/jobhunter) | Job Hunter : l'appli de recherche d'emploi, projet à part |

## Licence

MIT
