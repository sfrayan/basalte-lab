"""Règle Hermes pour que les neuf agents travaillent en même temps (PC-NVIDIA).

Usage, sur PC-NVIDIA :
  python regler-ruche.py --places 4 --chef ruche-chef --equipe ruche-equipe      # applique
  python regler-ruche.py --voir                                                   # montre l'état, ne change rien

Ce que ça fait (après une copie de chaque fichier touché dans C:\\Users\\AI\\sauvegardes\\regler-ruche-<date>) :
- kanban.max_in_progress = places : autant de cartes en cours que le serveur d'IA a de places en parallèle ;
  kanban.max_in_progress_per_profile = 1 : chaque agent travaille sur une carte à la fois, dans son coin.
- le modèle de chaque profil : « chef » pour Nestor et Athéna (diriger, trancher, l'architecture),
  « equipe » pour les sept autres. Le relais du cluster (127.0.0.1:11500) traduit ces noms en vrais modèles.
- l'API locale de Hermes pour l'Atelier : API_SERVER_KEY (même clé dans les neuf .env), et pour la passerelle
  API_SERVER_HOST=127.0.0.1, API_SERVER_PORT=8642. La clé est créée sur place et ne quitte pas PC-NVIDIA.
Rien n'est redémarré : la passerelle Hermes prend les réglages à son prochain démarrage.
"""
from __future__ import annotations

import argparse
import datetime
import os
import re
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

HERMES_HOME = Path.home() / "AppData" / "Local" / "hermes"
HERMES = HERMES_HOME / "bin" / "hermes.exe"
PROFILS = ["default", "mentor", "architecte", "developpeur", "securite", "ecran", "designer", "redacteur", "chercheur"]
CHEFS = {"default", "architecte"}


def dossier(p: str) -> Path:
    return HERMES_HOME if p == "default" else HERMES_HOME / "profiles" / p


def hermes(p: str, *args: str) -> str:
    exe = str(HERMES) if HERMES.exists() else "hermes"
    env = dict(os.environ, USERDOMAIN=os.environ.get("COMPUTERNAME", ""), PYTHONIOENCODING="utf-8")
    r = subprocess.run([exe, "-p", p, *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=env, timeout=120)
    if r.returncode != 0:
        raise SystemExit(f"hermes -p {p} {' '.join(args)} a échoué : {r.stderr.strip() or r.stdout.strip()}")
    return r.stdout


def lire_env(f: Path) -> dict[str, str]:
    vals = {}
    if f.exists():
        for ligne in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*([A-Z0-9_]+)\s*=\s*(.*)", ligne)
            if m:
                vals[m.group(1)] = m.group(2).strip().strip('"')
    return vals


def poser_env(f: Path, cles: dict[str, str]):
    lignes = f.read_text(encoding="utf-8").splitlines() if f.exists() else []
    vues = set()
    for i, ligne in enumerate(lignes):
        m = re.match(r"\s*([A-Z0-9_]+)\s*=", ligne)
        if m and m.group(1) in cles:
            lignes[i] = f"{m.group(1)}={cles[m.group(1)]}"
            vues.add(m.group(1))
    lignes += [f"{k}={v}" for k, v in cles.items() if k not in vues]
    f.write_text("\n".join(lignes) + "\n", encoding="utf-8")


def modele_de(p: str) -> str:
    texte = (dossier(p) / "config.yaml").read_text(encoding="utf-8")
    m = re.search(r"^model:\s*\n(?:\s+.*\n)*?\s+default:\s*(\S+)", texte, re.M)
    return m.group(1) if m else "?"


def kanban_de(cle: str) -> str:
    texte = (dossier("default") / "config.yaml").read_text(encoding="utf-8")
    m = re.search(rf"^kanban:\s*\n(?:\s+.*\n)*?\s+{cle}:\s*(\S+)", texte, re.M)
    return m.group(1) if m else "non réglé"


def voir():
    print(f"kanban.max_in_progress = {kanban_de('max_in_progress')}, "
          f"par agent = {kanban_de('max_in_progress_per_profile')}")
    for p in PROFILS:
        env = lire_env(dossier(p) / ".env")
        api = "API locale prête" if len(env.get("API_SERVER_KEY", "")) >= 16 else "pas d'API locale"
        print(f"  {p:<12} modèle {modele_de(p):<22} {api}")


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--places", type=int, help="Places en parallèle du serveur d'IA pour les cartes")
    a.add_argument("--chef", help="Nom du modèle au relais pour Nestor et Athéna")
    a.add_argument("--equipe", help="Nom du modèle au relais pour les sept autres")
    a.add_argument("--sans-api", action="store_true", help="Ne pas toucher à l'API locale")
    a.add_argument("--voir", action="store_true")
    args = a.parse_args()
    if args.voir or not (args.places or args.chef or args.equipe):
        voir()
        return 0

    copie = Path.home() / "sauvegardes" / f"regler-ruche-{datetime.datetime.now():%Y%m%d-%H%M%S}"
    copie.mkdir(parents=True)
    for p in PROFILS:
        for nom in ("config.yaml", ".env"):
            f = dossier(p) / nom
            if f.exists():
                shutil.copy2(f, copie / f"{p}-{nom.lstrip('.')}")
    print(f"Copies dans {copie}")

    if args.places:
        hermes("default", "config", "set", "kanban.max_in_progress", str(args.places))
        hermes("default", "config", "set", "kanban.max_in_progress_per_profile", "1")
        print(f"Cartes en même temps : {args.places} au plus, une par agent")
    for p in PROFILS:
        nouveau = args.chef if p in CHEFS else args.equipe
        if nouveau:
            hermes(p, "config", "set", "model.default", nouveau)
            print(f"{p} : modèle {nouveau}")
    if not args.sans_api:
        cle = next((v for p in PROFILS if len(v := lire_env(dossier(p) / ".env").get("API_SERVER_KEY", "")) >= 16), None)
        cle = cle or secrets.token_urlsafe(36)
        for p in PROFILS:
            reglage = {"API_SERVER_KEY": cle}
            if p == "default":                          # une seule passerelle (profils multiplexés) : un seul port
                reglage.update(API_SERVER_HOST="127.0.0.1", API_SERVER_PORT="8642")
            poser_env(dossier(p) / ".env", reglage)
        print("API locale de Hermes réglée sur 127.0.0.1:8642 (même clé pour les neuf profils)")
    print("Fait. La passerelle Hermes prendra ces réglages à son prochain démarrage.")
    voir()
    return 0


if __name__ == "__main__":
    sys.exit(main())
