"""Demander un aparté vocal entre collègues de la Ruche, sans le fondateur.

Usage (depuis PC-NVIDIA, par un agent) :
  python C:\\Users\\AI\\kit-lab\\aparte.py --de architecte --avec developpeur,securite "Choisir la base de données du projet X"
  python C:\\Users\\AI\\kit-lab\\aparte.py --liste

La demande est rangée dans C:\\Users\\AI\\salle\\sujets\\. La Salle de réunion la prend dès que la machine est libre
(pas de réunion en cours, heures de travail, pause entre deux apartés) et réunit les agents dans le salon vocal.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import time
import unicodedata
from pathlib import Path

SUJETS = Path.home() / "salle" / "sujets"
NOMS = {
    "default": "Nestor", "mentor": "Mentor", "architecte": "Athéna", "developpeur": "Héphaïstos",
    "securite": "Argos", "ecran": "Talos", "designer": "Dédale", "redacteur": "Calliope", "chercheur": "Tirésias",
}


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c)).strip()


def profil_de(mot: str) -> str | None:
    m = norm(mot).lstrip("@")
    if m in NOMS:
        return m
    for p, nom in NOMS.items():
        if norm(nom) == m:
            return p
    if m in ("nestor", "chef"):
        return "default"
    return None


def en_attente() -> list[dict]:
    sujets = []
    for f in sorted(SUJETS.glob("*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            d["_fichier"] = f.name
            sujets.append(d)
        except (OSError, ValueError):
            continue
    return sujets


def main() -> int:
    a = argparse.ArgumentParser(description="Demander un aparté vocal entre agents")
    a.add_argument("sujet", nargs="?", help="Le sujet, en une phrase")
    a.add_argument("--de", help="Ton profil (ex. architecte)")
    a.add_argument("--avec", default="", help="Les collègues, séparés par des virgules (profils ou prénoms)")
    a.add_argument("--carte", default="", help="La carte kanban concernée, s'il y en a une")
    a.add_argument("--urgent", action="store_true", help="Passe avant les autres apartés en attente")
    a.add_argument("--liste", action="store_true", help="Voir les apartés en attente")
    args = a.parse_args()
    SUJETS.mkdir(parents=True, exist_ok=True)

    if args.liste:
        sujets = en_attente()
        if not sujets:
            print("Aucun aparté en attente.")
        for d in sujets:
            avec = ", ".join(NOMS.get(p, p) for p in d.get("avec", []))
            print(f"- {NOMS.get(d['de'], d['de'])} avec {avec} : {d['sujet']} (demandé à {time.strftime('%H:%M', time.localtime(d['quand']))})")
        return 0

    de = profil_de(args.de or "")
    if de is None:
        print(f"--de doit être ton profil : {', '.join(NOMS)}.")
        return 2
    sujet = re.sub(r"\s+", " ", args.sujet or "").strip()
    if len(sujet) < 10:
        print("Donne le sujet en une phrase (au moins quelques mots).")
        return 2
    avec, inconnus = [], []
    for mot in re.split(r"[,;\s]+", args.avec):
        if not mot:
            continue
        p = profil_de(mot)
        if p is None:
            inconnus.append(mot)
        elif p != de and p not in avec:
            avec.append(p)
    if inconnus:
        print(f"Collègues inconnus : {', '.join(inconnus)}. Profils possibles : {', '.join(NOMS)}.")
        return 2
    if not avec:
        print("Dis avec qui (--avec), au moins un collègue.")
        return 2
    if len(avec) > 4:
        print("Un aparté, c'est cinq personnes au plus (toi compris). Pour toute l'équipe, c'est la réunion du matin.")
        return 2

    sujets = en_attente()
    for d in sujets:
        if difflib.SequenceMatcher(None, norm(d["sujet"]), norm(sujet)).ratio() >= 0.7:
            print(f"Un aparté presque identique attend déjà ({NOMS.get(d['de'], d['de'])} : « {d['sujet']} »). "
                  "Il aura lieu dès que la machine est libre.")
            return 0
    if sum(1 for d in sujets if d.get("de") == de) >= 2:
        print("Tu as déjà deux apartés en attente : attends qu'ils aient lieu.")
        return 0

    quand = time.time()
    d = {"de": de, "avec": avec, "sujet": sujet[:300], "carte": args.carte.strip(), "urgent": bool(args.urgent),
         "quand": quand}
    fichier = SUJETS / f"{'0' if args.urgent else '1'}-{int(quand)}-{de}.json"
    fichier.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Aparté demandé : {NOMS[de]} avec {', '.join(NOMS[p] for p in avec)}, sur « {sujet} ». "
          f"La Salle vous réunira en vocal dès que la machine est libre ({len(sujets)} aparté(s) avant celui-ci). "
          "Continue ton travail en attendant.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
