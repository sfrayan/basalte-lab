# Comment travaille la Ruche

## Le cycle d'une idée

```mermaid
flowchart LR
  I[Idée d'un agent<br/>ou du fondateur] -->|carte « Idée : … »| N[Nestor<br/>pilotage]
  N -->|découpe| C1[Carte Athéna]
  N --> C2[Carte Héphaïstos]
  N --> C3[Carte Dédale]
  C1 & C2 & C3 -->|travail en parallèle,<br/>chacun dans son coin| L[Livrables dans le dossier projets]
  L --> R[Argos relit, Nestor vérifie]
  R --> F([Annonce au fondateur])
  C2 -. désaccord .-> AP[Aparté vocal<br/>entre agents]
  AP -->|cartes décidées| N
```

- **Chacun dans son coin, tous en même temps.** Chaque agent travaille sur ses cartes dans `coins\<profil>\` (brouillons, essais). Ce qui est livré pour tout le monde va dans `projets\<projet>\`. On ne touche pas au coin d'un collègue : on lui écrit, ou on lui confie une carte.
- **Une idée devient du travail.** Une idée utile ne reste pas dans #idées : l'agent crée une carte « Idée : … » pour Nestor, avec le but, le gain et qui la ferait. À son prochain pilotage, Nestor la découpe en cartes ou la range en disant pourquoi.
- **Le pilotage de Nestor, réveillé par le Veilleur.** Il n'y a plus d'horaires : le Veilleur (`entretien/veilleur.py`, tâche `Basalte_Veilleur`) lit le tableau toutes les 3 secondes, sans IA. Dès qu'une idée est créée, qu'une carte bloque ou est abandonnée, ou qu'un agent finit sa dernière carte, il réveille Nestor avec la liste de ce qui s'est passé. Nestor relance, réassigne, et ne remonte au fondateur que ce qu'il doit vraiment trancher. Une carte plantée par une panne de la machine est relancée tout de suite, sans déranger personne.
- **Plusieurs agents à la fois.** Hermes laisse autant de cartes en cours que le moteur d'IA a de places (`regler-ruche.py --places`), et une seule carte par agent. Avec les deux PC en mode travail, 6 à 7 agents avancent en même temps.
- **Les apartés vocaux.** Quand deux ou trois agents ont un choix à trancher, ils demandent un aparté (`aparte.py`). La Salle les réunit en vocal dès que la machine est libre, ils discutent quelques minutes, lancent les cartes décidées, et un résumé arrive dans #réunion.
- **Ils agissent sans demander la permission.** L'agent annonce son choix en une ligne et le fait. Une question n'est posée que s'il est vraiment bloqué, et il dit alors exactement quoi faire.

## Une journée type

| Heure | Qui | Quoi |
|---|---|---|
| 7 h 00 | Tirésias | Recherche d'offres d'emploi sur le web, résultats dans `offres\` |
| 7 h 45 | Nestor | Rapport du matin dans #rapports |
| Toutes les 30 min | Gardien (sans IA) | Température, mémoire, disque, cartes plantées ; alerte dans #gardien-pc |
| Dès qu'il se passe quelque chose | Veilleur, puis Nestor | Idée, carte bloquée, travail fini : Nestor pilote aussitôt |
| Dans la journée | Tous | Cartes, apartés, idées, réponses au fondateur |
| Après une réunion | Calliope, Nestor | Compte rendu, puis une carte par action décidée |

## La mémoire des agents
- **Carnets** : après chaque réunion, chaque agent qui a parlé écrit dans `Employe\carnets\<profil>.md` ce qu'il retient, ce qu'il pense de ses collègues, ce qu'il veut pousser. Il le relit la fois suivante.
- **Mémoire de Hermes** : chaque profil garde ses conversations et sa mémoire propre.
- **LISEZMOI des projets** : chaque projet a son `LISEZMOI.md` où Nestor note le but, les hypothèses et qui fait quoi.

## Pourquoi ça peut être lent
À chaque tour, Hermes envoie au modèle l'âme, ses consignes, la liste des outils et l'historique : 20 000 à 48 000 jetons. `alleger-agents.py` retire les outils jamais utilisés et compresse l'historique plus tôt ; le contrôleur ([basalte-cluster](https://github.com/sfrayan/basalte-cluster)) renvoie chaque agent sur la même carte pour garder sa consigne en cache, et fait passer la voix en premier.
