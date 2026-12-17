"""Rituel d'accueil : chaque agent de la Ruche se présente à son tour dans #présentations.
Nestor (son bot) passe la parole à chacun, attend sa réponse, puis passe au suivant ; Mentor la passe à Nestor à la fin.
Usage : python presentations.py"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import basalte as o

etat = o.charger()
salon = etat["salons"]["présentations"]
bots = etat["bots"]
ordre = [a for a in o.AGENTS if a["profil"] != "default"] + [next(a for a in o.AGENTS if a["profil"] == "default")]


def attendre(bot_id, apres, limite=480):
    fin = time.time() + limite
    while time.time() < fin:
        time.sleep(15)
        for m in o.appel("GET", f"/channels/{salon}/messages?after={apres}&limit=20", o.token("default")):
            if m["author"]["id"] == bot_id:
                return True
    return False


for i, a in enumerate(ordre):
    if i == 0:
        texte = (f"Bienvenue à tous dans la Ruche. Tour de table : chacun se présente en deux ou trois phrases, "
                 f"avec son caractère et ce qu'il apporte au Lab. <@{bots[a['profil']]['id']}>, tu commences ?")
    else:
        texte = f"Merci ! <@{bots[a['profil']]['id']}>, à toi."
    auteur = o.token("mentor") if a["profil"] == "default" else o.token("default")
    if a["profil"] == "default":
        texte = f"Et toi le chef, <@{bots['default']['id']}> ? Présente-toi aussi."
    msg = o.poster(auteur, salon, texte)
    debut = time.time()
    ok = attendre(bots[a["profil"]]["id"], msg["id"])
    print(f"{a['nom']:<11} {'a répondu' if ok else 'PAS DE RÉPONSE'} en {int(time.time() - debut)} s", flush=True)
