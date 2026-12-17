# Installer la Ruche

Compte une heure la première fois, surtout pour créer les 9 bots Discord.

## Ce qu'il faut
- Un PC Windows avec une carte graphique (12 Go conseillés) qui reste allumé.
- [Ollama](https://ollama.com) avec un modèle capable d'appeler des outils, et un contexte de 64K minimum (Hermes l'exige).
- [Hermes Agent](https://github.com/NousResearch/hermes-agent) : voir `installation/installer-hermes.ps1` dans [basalte-outils](https://github.com/sfrayan/basalte-outils).
- Un serveur Discord à toi, et 9 applications Discord avec un bot chacune ([portail développeur](https://discord.com/developers/applications)). Active l'intention « Message Content » pour chaque bot.

## Étapes

1. **Copier le kit.** Copie le dossier `ruche/` sur le PC de l'IA, par exemple dans `C:\Users\<toi>\kit-lab`.
2. **Adapter l'équipe.** Dans `equipe.json`, garde ou change les noms, titres, couleurs et salons. Tout le reste en découle.
3. **Créer les profils.** Lance `monter-ruche.ps1`. Il crée les 8 profils Hermes qui manquent (le profil `default` existe déjà) et écrit leurs âmes.
4. **Donner les tokens.** Lance `ajouter-tokens.ps1` et colle le token de chaque bot quand il te le demande. Le script les écrit dans les `.env` de Hermes et ne les affiche jamais. Ne les mets dans aucun autre fichier.
5. **Repérer les bots.** `python basalte.py identites` note l'identifiant de chaque bot et prépare les liens d'invitation (dans `invitations.txt`, qui reste sur ton PC).
6. **Inviter les bots** sur ton serveur avec ces liens.
7. **Monter le serveur.** `python basalte.py serveur <ID du serveur>` crée les rôles, les catégories, les salons, met les avatars, les pseudos, la bannière et les messages d'accueil. Il ne supprime rien.
8. **Brancher Hermes.** `python basalte.py brancher` règle chaque profil (salon d'attache, actions Discord permises, mentions entre bots) et crée les tâches planifiées.
9. **Démarrer.** Lance la passerelle de Hermes par sa tâche planifiée (`schtasks /Run /TN Hermes_Gateway`), jamais depuis une session SSH.
10. **Dire bonjour.** `python presentations.py` fait faire le tour de table d'accueil.

## Vérifier
- Les 9 bots apparaissent en ligne sur Discord.
- Écris « Salut » dans #général : Mentor répond sans qu'on le mentionne.
- `hermes -p chercheur cron list` montre la recherche d'offres de 7 h.
