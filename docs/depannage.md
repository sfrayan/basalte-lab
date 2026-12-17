# Dépannage

| Ce que tu vois | La cause probable | Ce qu'il faut faire |
|---|---|---|
| Un bot est hors ligne | Token régénéré ou passerelle arrêtée | `basalte.py identites` le dit ; recolle le token avec `ajouter-tokens.ps1`, puis relance la passerelle |
| Les agents ne voient pas une nouvelle consigne | La conversation garde l'ancienne âme | `basalte.py ames`, puis `hermes -p <profil> sessions refresh-prompts` |
| Plus aucune carte ne démarre (« control-pipe timed out ») | La mémoire est saturée (souvent un `ggml-rpc-server` resté après une fusion) | Arrêter ce processus, puis `hermes gateway stop` et `schtasks /Run /TN Hermes_Gateway` au calme |
| `hermes gateway install` échoue en SSH | `USERDOMAIN` vaut WORKGROUP | `$env:USERDOMAIN = $env:COMPUTERNAME` avant |
| Talos ne voit pas l'écran | La passerelle tourne en session 0 (lancée depuis SSH) | La relancer par sa tâche planifiée |
| Une recherche d'offres s'arrête en plein milieu | Le contexte sature (trop de pages web) | La consigne limite à 3 ou 4 recherches de 5 résultats, sans ouvrir de page |
| Le modèle écrit des lettres cyrilliques dans les noms (« Talос ») | Défaut connu du modèle | Rien à faire ; Nestor relit avant d'annoncer |
| Une carte est réécrite et confiée à Nestor toute seule | Hermes met en tri une carte bloquée deux fois | Normal : son tri automatique la relance |
| Un réglage Discord (`.env`) n'est pas pris | La passerelle garde l'ancien | `hermes gateway stop`, puis `schtasks /Run /TN Hermes_Gateway` |
