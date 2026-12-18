"""Le Veilleur : réveille la bonne personne dès qu'il se passe quelque chose sur le tableau de la Ruche (PC-NVIDIA).

Pas d'horaires : il lit les événements du tableau kanban de Hermes toutes les 3 secondes (lecture seule, sans IA)
et réagit tout de suite.
- Une carte « Idée : … » est créée, une carte est bloquée ou abandonnée, un agent finit sa dernière carte, toutes les
  parties d'une idée sont finies : il réveille Nestor (son « Pilotage de la Ruche ») avec la liste de ce qui s'est
  passé, dans Employe\\notes\\a-piloter.md. Les événements qui arrivent pendant que Nestor pilote attendent la fin de
  son pilotage, puis le relancent aussitôt.
- Une carte plantée par une panne de la machine (worker perdu, tuyau de contrôle) est relancée tout de suite
  (deux fois au plus), sans réveiller personne.
Lancement : pythonw veilleur.py (tâche planifiée « Basalte_Veilleur », à l'ouverture de session). Journal : veilleur.log.
"""
from __future__ import annotations

import datetime
import json
import logging
import logging.handlers
import os
import re
import socket
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

ICI = Path(__file__).resolve().parent
HERMES_HOME = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "hermes"
HERMES = HERMES_HOME / "bin" / "hermes.exe"
KANBAN = HERMES_HOME / "kanban.db"
EXECUTIONS = HERMES_HOME / "cron" / "executions.db"
BUREAU = Path.home() / "Employe"
A_PILOTER = BUREAU / "notes" / "a-piloter.md"
ETAT = BUREAU / "notes" / "veilleur.json"
PILOTAGE = "Pilotage de la Ruche"
NOMS = {"default": "Nestor", "mentor": "Mentor", "architecte": "Athéna", "developpeur": "Héphaïstos",
        "securite": "Argos", "ecran": "Talos", "designer": "Dédale", "redacteur": "Calliope", "chercheur": "Tirésias"}
PANNE = re.compile(r"control-pipe|managed_worker|Gateway connection|Gateway inaccessible|owner silent|worker lost|timed out"
                   r"|exited with code 130|settled interrupted|interrupted", re.I)
REGROUPER = 15          # secondes : les événements qui arrivent ensemble font un seul réveil
FILET = 30 * 60         # si des cartes attendent et que personne n'a piloté depuis 30 min, Nestor repasse
log = logging.getLogger("veilleur")


def journalisation():
    h = logging.handlers.RotatingFileHandler(ICI / "veilleur.log", maxBytes=1_000_000, backupCount=2, encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s : %(message)s", "%d/%m %H:%M:%S"))
    logging.getLogger().addHandler(h)
    logging.getLogger().setLevel(logging.INFO)


def hermes(*args: str, profil: str = "default", delai: int = 120) -> str:
    env = dict(os.environ, USERDOMAIN=os.environ.get("COMPUTERNAME", ""), PYTHONIOENCODING="utf-8")
    r = subprocess.run([str(HERMES), "-p", profil, *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env, timeout=delai, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return r.stdout + r.stderr


def lancer(*args: str, profil: str = "default"):
    """Lance une commande Hermes sans l'attendre (« cron run » peut mettre plusieurs minutes à rendre la main)."""
    env = dict(os.environ, USERDOMAIN=os.environ.get("COMPUTERNAME", ""), PYTHONIOENCODING="utf-8")
    subprocess.Popen([str(HERMES), "-p", profil, *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env,
                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def lire(db: Path, sql: str, params=()) -> list[sqlite3.Row]:
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=10)
    c.row_factory = sqlite3.Row
    try:
        return c.execute(sql, params).fetchall()
    finally:
        c.close()


def charger_etat() -> dict:
    try:
        return json.loads(ETAT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def sauver_etat(etat: dict):
    ETAT.parent.mkdir(parents=True, exist_ok=True)
    ETAT.write_text(json.dumps(etat, ensure_ascii=False, indent=1), encoding="utf-8")


def ident_pilotage() -> str:
    ident = ""
    for ligne in hermes("cron", "list", "--all").splitlines():
        mots = ligne.split()
        if len(mots) == 2 and len(mots[0]) == 12 and mots[1].startswith("["):
            ident = mots[0]
        elif ligne.strip() == f"Name:      {PILOTAGE}":
            return ident
    return ""


def pilotage_en_cours(ident: str) -> bool:
    if not ident or not EXECUTIONS.exists():
        return False
    lignes = lire(EXECUTIONS, "select status, claimed_at from executions where job_id=? order by claimed_at desc limit 1",
                  (ident,))
    return bool(lignes) and lignes[0]["status"] in ("claimed", "running")


def tache(tid: str) -> sqlite3.Row | None:
    r = lire(KANBAN, "select * from tasks where id=?", (tid,))
    return r[0] if r else None


def raisons_pour(ev: sqlite3.Row, etat: dict) -> list[str]:
    """Ce que Nestor doit savoir de cet événement (rien si ça ne le regarde pas)."""
    t = tache(ev["task_id"])
    if t is None:
        return []
    titre, qui = t["title"], NOMS.get(t["assignee"] or "", t["assignee"] or "personne")
    kind = ev["kind"]
    if kind == "created" and re.match(r"\s*id[ée]e\s*:", titre, re.I):
        return [f"Nouvelle idée à arbitrer : « {titre} » ({t['id']}, proposée par {NOMS.get(t['created_by'] or '', t['created_by'])})."]
    if kind in ("blocked", "gave_up", "block_loop_detected"):
        if t["status"] in ("done", "archived", "running"):
            return []                                 # déjà réglé depuis
        try:
            raison = json.loads(ev["payload"] or "{}").get("reason") or ""
        except ValueError:
            raison = ev["payload"] or ""
        if re.search(r"(pause|annul|validation|valider).{0,60}|fondateur", raison, re.I):
            return []                                 # c'est le fondateur qui l'a mise en pause, ou elle attend son accord
        erreur = raison or (t["last_failure_error"] if "last_failure_error" in t.keys() else "") or ""
        if PANNE.search(erreur + " " + (t["last_failure_error"] or "")):
            relances = etat.setdefault("relances", {})
            n = relances.get(t["id"], 0)
            if n < 2:
                relances[t["id"]] = n + 1
                hermes("kanban", "comment", t["id"], "--author", "veilleur",
                       "Le Veilleur relance cette carte : elle a planté à cause d'une panne de la machine "
                       f"({erreur[:120]}), pas du travail. Reprends où tu en étais.")
                hermes("kanban", "unblock", t["id"])
                log.info("Carte %s relancée (panne machine, %d/2)", t["id"], n + 1)
                return []
        motif = re.sub(r"\s+", " ", erreur)[:160] or "sans message"
        return [f"Carte bloquée : « {titre} » ({t['id']}, {qui}) : {motif}. Débloque-la, confie-la ou tranche."]
    if kind == "completed":
        raisons = []
        reste = lire(KANBAN, "select count(*) n from tasks where assignee=? and status not in ('done','archived')",
                     (t["assignee"],))[0]["n"] if t["assignee"] else 1
        if reste == 0:
            raisons.append(f"{qui} vient de finir « {titre} » ({t['id']}) et n'a plus aucune carte : confie-lui la suite.")
        for (parent,) in [(r["parent_id"],) for r in lire(KANBAN, "select parent_id from task_links where child_id=?", (t["id"],))]:
            freres = lire(KANBAN, "select status from tasks t join task_links l on l.child_id=t.id where l.parent_id=?", (parent,))
            if freres and all(f["status"] in ("done", "archived") for f in freres):
                p = tache(parent)
                if p is not None and p["status"] not in ("done", "archived"):
                    raisons.append(f"Toutes les parties de « {p['title']} » ({parent}) sont finies : vérifie le résultat "
                                   "et termine-la, ou lance la suite.")
        return raisons
    return []


def noter(raisons: list[str]):
    A_PILOTER.parent.mkdir(parents=True, exist_ok=True)
    heure = datetime.datetime.now().strftime("%d/%m %H:%M")
    with A_PILOTER.open("a", encoding="utf-8") as f:
        for r in raisons:
            f.write(f"- {heure} : {r}\n")


def cartes_ouvertes() -> int:
    return lire(KANBAN, "select count(*) n from tasks where status in ('todo','ready','blocked','triage','review')")[0]["n"]


def boucle():
    etat = charger_etat()
    if "dernier" not in etat:                         # premier démarrage : on ne rejoue pas l'historique
        etat["dernier"] = lire(KANBAN, "select coalesce(max(id),0) m from task_events")[0]["m"]
        sauver_etat(etat)
    ident = ident_pilotage()
    log.info("Veilleur prêt (événement %s, pilotage %s)", etat["dernier"], ident or "introuvable")
    en_attente: list[str] = []
    premier = 0.0
    dernier_reveil = float(etat.get("dernier_reveil", 0))
    while True:
        time.sleep(3)
        try:
            evs = lire(KANBAN, "select * from task_events where id>? and kind!='heartbeat' order by id", (etat["dernier"],))
            for ev in evs:
                etat["dernier"] = ev["id"]
                for r in raisons_pour(ev, etat):
                    if r not in en_attente:
                        en_attente.append(r)
                        premier = premier or time.time()
            if evs:
                sauver_etat(etat)
            maintenant = time.time()
            if not en_attente and maintenant - dernier_reveil > FILET and cartes_ouvertes():
                en_attente.append("Passage de contrôle : des cartes attendent et personne n'a piloté depuis 30 minutes.")
                premier = maintenant - REGROUPER
            if en_attente and maintenant - premier >= REGROUPER:
                ident = ident or ident_pilotage()
                if not ident or pilotage_en_cours(ident):
                    continue                          # Nestor pilote déjà : on le relance dès qu'il a fini
                noter(en_attente)
                lancer("cron", "run", ident)
                log.info("Nestor réveillé : %s", " | ".join(en_attente))
                en_attente, premier = [], 0.0
                dernier_reveil = maintenant
                etat["dernier_reveil"] = dernier_reveil
                sauver_etat(etat)
                time.sleep(20)                        # laisse au pilotage le temps de démarrer
        except Exception:
            log.exception("Veilleur")
            dernier_reveil = time.time()              # pas de rafale de réveils après une erreur
            time.sleep(10)


def instance_unique() -> socket.socket:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", 47392))
    except OSError:
        sys.exit("Le Veilleur tourne déjà.")
    return s


if __name__ == "__main__":
    verrou = instance_unique()
    journalisation()
    boucle()
