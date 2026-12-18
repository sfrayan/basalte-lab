"""Allège ce que Hermes envoie au modèle à chaque tour, pour les neuf agents (PC-NVIDIA).

À chaque tour, Hermes envoie au modèle : l'âme, ses propres consignes, la liste complète des outils (avec leur mode
d'emploi) et l'historique. Avec qwen3.5 9B sur llama.cpp, un tour de 20 000 à 48 000 jetons prend jusqu'à 30 s
de lecture et ralentit toutes les autres réponses. Ce script :
- retire les outils que les agents n'utilisent jamais (navigateur, images, téléphone, voix de synthèse, vision,
  connexions, questions au fondateur) ; garde délégation, tâches planifiées et administration Discord pour Nestor et
  Athéna seulement ; ne touche pas à Talos (profil « ecran », il garde son écran) ;
- compresse l'historique plus tôt (à 35 % du contexte au lieu de 50 %) et garde 12 messages récents au lieu de 20.
Copie de chaque config.yaml dans C:\\Users\\AI\\sauvegardes\\alleger-<date> avant de toucher quoi que ce soit.
Usage : python alleger-agents.py [--voir]
"""
from __future__ import annotations

import datetime
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERMES_HOME = Path.home() / "AppData" / "Local" / "hermes"
HERMES = HERMES_HOME / "bin" / "hermes.exe"
PROFILS = ["default", "mentor", "architecte", "developpeur", "securite", "ecran", "designer", "redacteur", "chercheur"]
CHEFS = {"default", "architecte"}
INUTILES = {"browser", "image_gen", "mobile_device", "tts", "vision", "connections", "clarify"}
POUR_CHEFS = {"delegation", "cronjob", "discord_admin"}
PLATEFORMES = ("cli", "discord")


def dossier(p: str) -> Path:
    return HERMES_HOME if p == "default" else HERMES_HOME / "profiles" / p


def hermes(p: str, *args: str):
    env = dict(os.environ, USERDOMAIN=os.environ.get("COMPUTERNAME", ""), PYTHONIOENCODING="utf-8")
    r = subprocess.run([str(HERMES), "-p", p, *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env, timeout=120)
    if r.returncode != 0:
        raise SystemExit(f"hermes -p {p} {' '.join(args)} : {r.stderr.strip() or r.stdout.strip()}")


def outils(texte: str) -> dict[str, list[str]]:
    """Les listes d'outils de platform_toolsets, par plateforme."""
    bloc = re.search(r"^platform_toolsets:\n((?:[ \t]+.*\n)+)", texte, re.M)
    res: dict[str, list[str]] = {}
    if not bloc:
        return res
    courant = None
    for ligne in bloc.group(1).splitlines():
        m = re.match(r"^  ([a-z_]+):\s*$", ligne)
        if m:
            courant = m.group(1)
            res[courant] = []
        elif courant and (m := re.match(r"^    - (\S+)\s*$", ligne)):
            res[courant].append(m.group(1))
    return res


def alleger(texte: str, profil: str) -> tuple[str, list[str]]:
    a_retirer = INUTILES | (set() if profil in CHEFS else POUR_CHEFS)
    bloc = re.search(r"^platform_toolsets:\n((?:[ \t]+.*\n)+)", texte, re.M)
    if not bloc:
        return texte, []
    retires, sortie, courant = [], [], None
    for ligne in bloc.group(1).splitlines(keepends=True):
        m = re.match(r"^  ([a-z_]+):\s*$", ligne)
        if m:
            courant = m.group(1)
        elif courant in PLATEFORMES and (m := re.match(r"^    - (\S+)\s*$", ligne)) and m.group(1) in a_retirer:
            retires.append(f"{courant}:{m.group(1)}")
            continue
        sortie.append(ligne)
    return texte[:bloc.start(1)] + "".join(sortie) + texte[bloc.end(1):], retires


def main() -> int:
    voir = "--voir" in sys.argv
    copie = Path.home() / "sauvegardes" / f"alleger-{datetime.datetime.now():%Y%m%d-%H%M%S}"
    for p in PROFILS:
        f = dossier(p) / "config.yaml"
        texte = f.read_text(encoding="utf-8")
        avant = outils(texte)
        if p == "ecran" or any(o.startswith("hermes-") for k in PLATEFORMES for o in avant.get(k, [])):
            print(f"{p:<12} laissé tel quel (outils en bloc « hermes-… », il garde tout, dont son écran)")
            continue
        nouveau, retires = alleger(texte, p)
        apres = outils(nouveau)
        print(f"{p:<12} discord : {len(avant.get('discord', []))} → {len(apres.get('discord', []))} groupes d'outils, "
              f"cli : {len(avant.get('cli', []))} → {len(apres.get('cli', []))}")
        if voir or not retires:
            continue
        copie.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, copie / f"{p}-config.yaml")
        f.write_text(nouveau, encoding="utf-8")
    if not voir:
        for p in PROFILS:
            hermes(p, "config", "set", "compression.threshold", "0.35")
            hermes(p, "config", "set", "compression.protect_last_n", "12")
        print("Compression de l'historique : à 35 % du contexte, 12 messages récents gardés (neuf profils).")
        if copie.exists():
            print(f"Copies : {copie}")
        print("La passerelle Hermes prendra ces réglages à son prochain démarrage.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
