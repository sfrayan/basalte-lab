# Basalte Lab : le serveur Discord de la Ruche

Neuf agents Hermes tournent sur PC-NVIDIA. Chacun a son bot Discord, son atelier, sa personnalité. Le fondateur est le seul humain.

| Agent | Profil Hermes | Rôle | Atelier |
|---|---|---|---|
| Nestor | default | Chef de projet | #réunion |
| Mentor | mentor | Bras droit du fondateur | #général |
| Athéna | architecte | Architecte & CTO | #architecture |
| Héphaïstos | developpeur | Développeur | #dev |
| Argos | securite | Sécurité & QA | #sécurité-qa |
| Talos | ecran | Écran & systèmes (seul à voir l'écran) | #écran-ops |
| Dédale | designer | Design & DA | #design |
| Calliope | redacteur | Rédaction & CM | #rédaction |
| Tirésias | chercheur | Recherche & data | #recherche |

## Fichiers

- `equipe.json` : l'équipe (noms, rôles, couleurs, ateliers). La source de tout le reste.
- `ame-commune.md` + `roles/<profil>.md` : la personnalité de chaque agent. `basalte.py ames` en fait les `SOUL.md`.
- `da/` : la direction artistique. `fabriquer-da.py` dessine le logo, la bannière et les avatars (SVG puis PNG avec Edge).
- `basalte.py` : `identites` (ID des bots, liens d'invitation), `serveur` (rôles, salons, avatars, accueil), `brancher` (réglages Hermes, tâches planifiées), `ames`, `taches` (tâches qui travaillent seulement dans le bureau).
- `latence.py` : mesure la vitesse du modèle (`latence.py qwen4-uncensored`).
- `monter-ruche.ps1` : crée les profils qui manquent. `ajouter-tokens.ps1` : le fondateur y colle les tokens des bots (jamais ailleurs).
- `presentations.py` : le tour de table d'accueil.

Sur PC-NVIDIA, le kit est dans `C:\Users\AI\kit-lab`. Les commandes Python passent par le Python d'Hermes (`%LOCALAPPDATA%\hermes\tools\python-*\python.exe`).

**La référence est le dépôt git local de PC-AMD** (`Documents\jobhunter\pc-nvidia`, jamais poussé sur GitHub). On modifie là-bas, on enregistre (`git commit`), puis `deploiement.ps1` compare avec PC-NVIDIA, et `deploiement.ps1 -Appliquer` copie ce qui diffère après avoir sauvegardé les anciennes versions. Chaque déploiement est noté dans `kit-lab\DEPLOIEMENT.txt`. Ne pas modifier le kit directement sur PC-NVIDIA. `etat-discord.json` et `invitations.txt` sont propres à PC-NVIDIA : ils ne sont pas dans le dépôt.

**Sauvegarde :** chaque semaine, toute seule, par la tâche `Basalte_Sauvegarde` de PC-AMD (dossier `sauvegarde/` du dépôt). Les archives vont dans `D:\Sauvegardes\Basalte\hebdo` et sont vérifiées à chaque passage. La procédure de restauration est dans `sauvegarde/RESTAURER.md`.

## Changer quelque chose

- Une personnalité : modifier `ame-commune.md` ou `roles/<profil>.md`, copier sur PC-NVIDIA, puis `basalte.py ames` et `hermes -p <profil> sessions refresh-prompts` pour chaque profil. Sans ce dernier, une conversation déjà commencée garde l'ancienne âme. Pas besoin de redémarrer.
- Un réglage Discord (`.env` d'un profil) : redémarrer la passerelle avec `hermes gateway stop` puis `schtasks /Run /TN Hermes_Gateway` (pas `gateway start` en SSH : il tournerait en session 0).
- Les rendez-vous autonomes : liste `AUTONOMIE` dans `basalte.py` ; `hermes -p <profil> cron list` pour les voir.
- Les tâches sans message Discord : liste `TACHES_LOCALES` dans `basalte.py`, puis `basalte.py taches`. Depuis le 16/12, la recherche d'offres de 7 h est à Tirésias (`chercheur`) ; Nestor garde le rapport de 7 h 45. Sa tâche d'avant est en pause, pas supprimée.
- Ne plus lancer `employe/preparer-employe.ps1` : il écraserait l'âme de Nestor. Il refuse désormais de tourner quand la Ruche est en place.
- Les photos de profil : portraits de `da/portraits/`, découpés de la planche par `da/decouper-portraits.py` (cadrage réglable dans `CADRES`), puis `basalte.py avatars`. Discord limite les changements d'avatar trop rapprochés.

## Garde-fous

- Les règles absolues de `ame-commune.md` valent pour tous. Approbations manuelles, jamais `--yolo`.
- `discord.server_actions` : les agents lisent le serveur, épinglent et créent des fils ; ils ne suppriment rien et ne touchent pas aux rôles.
- Entre bots, un message n'est lu que s'il mentionne le bot (`DISCORD_ALLOW_BOTS=mentions`). Le garde-fou d'Hermes coupe un salon après 20 messages de bots en 5 minutes.
- Seul Talos peut voir et cliquer à l'écran, dans sa liste d'applis.

## Salle de réunion vocale (`salle/`)

Le fondateur parle aux agents de vive voix dans un salon vocal ; ils l'écoutent et lui répondent à voix haute. Programme : `salle/salle.py`, copié dans `C:\Users\AI\salle` sur PC-NVIDIA. Il tourne seul grâce à la tâche planifiée « Basalte_Salle » (`installer-tache.ps1`), et écrit son journal dans `salle.log`.

**Faire venir les agents.** Ça ne marche que si le fondateur est déjà dans un salon vocal. Sinon tout reste à l'écrit, dans le salon concerné, comme avant.
- Un message avec @everyone fait venir toute l'équipe.
- Un message qui nomme des agents (avec ou sans @) et parle de vocal (« viens », « rejoins », « en vocal »…) fait venir ceux-là. Le bot ajoute 🎙️ au message.

**En réunion.**
- « Athéna, … » : Athéna répond. « Tour de table », « chacun » : tout le monde, à tour de rôle. « Daily » ou « où vous en êtes » : le point du jour. « Présentez-vous un par un » : chacun se présente.
- Une question à toute l'équipe (« vous en pensez quoi ? », « je vous écoute ») : deux ou trois agents répondent, en réagissant les uns aux autres.
- « Parlez entre vous », « débattez », « contredisez-vous » : une vraie discussion d'environ huit répliques. La parole va à celui qu'on interpelle, sinon à quelqu'un qui a moins parlé. Nestor conclut avec ce que le fondateur doit trancher.
- Sans nom et sans « vous », c'est le dernier qui a parlé qui répond (sinon Nestor). Un agent peut passer la parole en finissant par « Athéna, ton avis ? ».
- « Talos, viens » fait venir Talos. « Talos, tu peux y aller » ou « Talos et Argos, sortez » les fait partir. « Tout le monde part sauf Nestor » ou « juste Nestor qui reste » : les autres partent.
- « Quittez le vocal », « fin de la réunion » ou « merci à tous » termine. La réunion finit aussi 30 secondes après le départ du fondateur.
- Si le fondateur parle pendant qu'un agent parle, l'agent se tait.
- Tout est écrit dans le chat du salon vocal. Ce que le fondateur y tape compte comme s'il l'avait dit.
- À la fin, la transcription va dans `Employe\reunions\`. Calliope poste le compte rendu dans #réunion, et Nestor transforme en tâches les actions décidées par le fondateur.

**Des personnes, pas des robots.**
- Chaque rôle a une partie « Qui tu es, en vrai » : façon de parler, ce que l'agent veut, ce qui l'agace, son défaut, ses relations avec les collègues. L'âme commune a une partie « Ta vie intérieure ».
- À chaque réunion, chaque agent tire une humeur du jour (taquine, sceptique, à plat…). Elle colore sa façon de parler sans être annoncée.
- Une réplique qui copie un collègue (« moi c'est pareil », « rien de neuf », même début de phrase) ou qui récite ses consignes est refaite une fois.
- Après une réunion où le fondateur a parlé, chaque agent qui a parlé écrit dans son carnet, `Employe\carnets\<profil>.md` (les 12 dernières notes) : ce qu'il retient, ce qu'il pense de ses collègues, ce qu'il veut pousser. Le carnet est relu à la réunion suivante, et les agents le lisent aussi à l'écrit.
- Après une modification des âmes : `basalte.py ames`, puis `hermes -p <profil> sessions refresh-prompts` pour chacun des neuf (sinon une conversation en cours garde l'ancienne âme).

**Comment ça marche.**
- Oreille : Whisper « small » sur le processeur, en français. Seule la voix du fondateur est écoutée.
- Cerveau : le même modèle qu'Hermes (`qwen4-uncensored`, sans réflexion, répliques de trois phrases au plus). Il reçoit l'âme de l'agent, ses tâches du kanban et les derniers messages de #réunion.
- Voix : Microsoft Edge, gratuites et sans calcul sur le PC. En échange, le texte des répliques part chez Microsoft pour être lu.
- Chaque agent se connecte avec son propre bot, seulement le temps de la réunion. Nestor guette en permanence.
- Réglages (voix, débit, hauteur, modèle) : `salle/voix.json`. Après une modification, relancer la tâche : `schtasks /End /TN Basalte_Salle` puis `schtasks /Run /TN Basalte_Salle`.

**À savoir.**
- Une réplique arrive environ 4 à 8 secondes après la fin de la phrase. C'est plus long si un agent est en train de travailler à l'écrit, parce que le PC n'a qu'une carte graphique.
- Pour convoquer, mieux vaut écrire les noms sans @, ou écrire dans le chat du salon vocal. Une @mention fait aussi répondre l'agent à l'écrit, ce qui occupe la carte graphique.
- Ne pas utiliser `/voice join` d'Hermes : il ferait répondre les neuf bots à chaque phrase.
- `recepteur.py` est une copie du récepteur vocal d'Hermes Agent (licence MIT, Nous Research).
- La bibliothèque de chiffrement vocal `davey` reste en 0.1.7, comme dans Hermes. Avec davey 0.2, discord.py 2.7.1 ne crée jamais les clés pour déchiffrer le fondateur : la Salle n'entend rien.
- Qui parle : l'événement SPEAKING de Discord, sinon tout flux qui n'est pas celui d'un agent est attribué au seul humain du salon. Si deux humains sont en vocal sans que Discord dise qui parle, rien n'est transcrit.
