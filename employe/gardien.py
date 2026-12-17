"""Gardien de PC-NVIDIA, lancé par Hermes toutes les 30 minutes (cron sans IA).

Écrit l'état du PC dans le bureau de l'employé (notes/etat-pc.json) pour le rapport du matin.
N'affiche quelque chose (donc n'envoie un message Discord) que lorsqu'un problème apparaît ou disparaît.
Ne change rien sur le PC. Seule action : une carte kanban qui a planté à cause d'une panne de la machine (et pas de
son travail) est relancée, deux fois au plus ; une carte bloquée pour une autre raison est signalée une fois.
"""
import ctypes, json, os, re, shutil, subprocess, sys, time, urllib.request, winreg
from pathlib import Path

BUREAU = Path(os.environ.get("JH_BUREAU") or Path.home() / "Employe")
ETAT = BUREAU / "notes" / "etat-pc.json"
TEMP_MAX = 85          # degrés : au-delà, la carte graphique ralentit pour se protéger
DISQUE_MIN = 20        # Go libres sur C:
OLLAMA = "http://127.0.0.1:11434"
HERMES = Path(os.environ.get("LOCALAPPDATA", "")) / "hermes" / "bin" / "hermes.exe"
RELANCES = BUREAU / "notes" / "cartes-relancees.json"
PANNE = re.compile(r"control-pipe|managed_worker|worker lost|Gateway connection failed|owner silent|owner refused"
                   r"|CUDA error|exit code 130", re.I)
NOMS = {"default": "Nestor", "mentor": "Mentor", "architecte": "Athéna", "developpeur": "Héphaïstos", "securite": "Argos",
        "ecran": "Talos", "designer": "Dédale", "redacteur": "Calliope", "chercheur": "Tirésias"}


def kanban(*args):
    env = dict(os.environ, USERDOMAIN=os.environ.get("COMPUTERNAME", ""))
    return subprocess.run([str(HERMES), "kanban", *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=env, timeout=120, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def cartes_bloquees(machine_ok):
    """Relance les cartes plantées par une panne de la machine ; signale une fois les autres cartes bloquées."""
    sortie = kanban("list", "--json").stdout
    cartes = json.loads(sortie[sortie.find("["):]) if "[" in sortie else []
    try:
        vus = json.loads(RELANCES.read_text(encoding="utf-8"))
    except Exception:
        vus = {}
    lignes = []
    for c in cartes:
        if c.get("status") != "blocked":
            continue
        info = vus.setdefault(c["id"], {"relances": 0, "signale": False})
        titre, qui = c.get("title", "?"), NOMS.get(c.get("assignee"), c.get("assignee"))
        err = re.sub(r"\s+", " ", c.get("last_failure_error") or "")
        if PANNE.search(err) and info["relances"] < 2:
            if not machine_ok:
                continue                                  # on attend que la machine aille mieux
            kanban("comment", "--author", "Gardien", c["id"],
                   "Relance automatique : la carte a planté à cause d'une panne de la machine (" + err[:160] +
                   "), pas de ton travail. On reprend.")
            if kanban("unblock", c["id"]).returncode == 0:
                info["relances"] += 1
                lignes.append(f"🔁 Carte relancée : « {titre} » ({qui}). Elle avait planté à cause de la machine.")
        elif not info["signale"]:
            info["signale"] = True
            lignes.append(f"🧱 Carte bloquée : « {titre} » ({qui}) : {err[:200] or 'l’agent attend quelque chose'}.")
    RELANCES.write_text(json.dumps(vus, ensure_ascii=False, indent=1), encoding="utf-8")
    return lignes


def carte():
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu,memory.used,memory.total,utilization.gpu",
                            "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        t, used, total, util = (float(x) for x in r.stdout.strip().splitlines()[0].split(","))
        return {"temperature": t, "memoire_go": round(used / 1024, 1), "memoire_totale_go": round(total / 1024, 1), "charge_pct": util}
    except Exception:
        return None


def memoire_vive():
    class M(ctypes.Structure):
        _fields_ = [("l", ctypes.c_ulong), ("charge", ctypes.c_ulong), ("total", ctypes.c_ulonglong), ("libre", ctypes.c_ulonglong),
                    ("a", ctypes.c_ulonglong), ("b", ctypes.c_ulonglong), ("c", ctypes.c_ulonglong), ("d", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
    m = M(); m.l = ctypes.sizeof(M)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return {"libre_go": round(m.libre / 2**30, 1), "totale_go": round(m.total / 2**30, 1)}


def ollama():
    try:
        with urllib.request.urlopen(OLLAMA + "/api/ps", timeout=10) as r:
            return {"repond": True, "modeles_charges": [m["name"] for m in json.load(r).get("models", [])]}
    except Exception:
        return {"repond": False, "modeles_charges": []}


def redemarrage_en_attente():
    for cle in (r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired",
                r"SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending"):
        try:
            winreg.CloseKey(winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, cle))
            return True
        except OSError:
            pass
    return False


def main():
    disque = shutil.disk_usage("C:\\")
    etat = {"heure": time.strftime("%Y-%m-%d %H:%M"), "carte_graphique": carte(), "memoire_vive": memoire_vive(),
            "disque_c_libre_go": round(disque.free / 1e9), "ollama": ollama(), "redemarrage_windows_en_attente": redemarrage_en_attente()}
    problemes = {}
    if etat["carte_graphique"] is None:
        problemes["carte"] = "la carte graphique ne répond pas (nvidia-smi)"
    elif etat["carte_graphique"]["temperature"] >= TEMP_MAX:
        problemes["chaleur"] = f"la carte graphique chauffe : {etat['carte_graphique']['temperature']:.0f} °C"
    if etat["disque_c_libre_go"] < DISQUE_MIN:
        problemes["disque"] = f"il reste {etat['disque_c_libre_go']} Go libres sur C:"
    if not etat["ollama"]["repond"]:
        problemes["ollama"] = "Ollama ne répond pas : l'IA est à l'arrêt"
    try:
        avant = json.loads(ETAT.read_text(encoding="utf-8")).get("problemes", {})
    except Exception:
        avant = {}
    etat["problemes"] = problemes
    ETAT.parent.mkdir(parents=True, exist_ok=True)
    ETAT.write_text(json.dumps(etat, ensure_ascii=False, indent=2), encoding="utf-8")
    nouveaux = [v for k, v in problemes.items() if k not in avant]
    regles = [v for k, v in avant.items() if k not in problemes]
    lignes = [f"⚠️ PC-NVIDIA : {v}." for v in nouveaux] + [f"✅ PC-NVIDIA : réglé ({v})." for v in regles]
    try:
        lignes += cartes_bloquees(machine_ok=not problemes and etat["memoire_vive"]["libre_go"] >= 1.0)
    except Exception as e:
        lignes.append(f"⚠️ Le gardien n'a pas pu relire le tableau des cartes : {type(e).__name__}.")
    if lignes:
        print("\n".join(lignes))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Discord reçoit de l'UTF-8, quelle que soit la console
    try:
        main()
    except Exception as e:  # un gardien en panne doit le dire, sans faire échouer la tâche
        print(f"⚠️ Le gardien de PC-NVIDIA n'a pas pu faire sa ronde : {type(e).__name__}.")
    sys.exit(0)
