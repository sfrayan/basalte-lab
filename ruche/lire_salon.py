"""Lit les 40 derniers messages d un salon du serveur. Usage : python lire_salon.py <nom-du-salon>"""
import sys, datetime
sys.path.insert(0, r"C:\Users\AI\kit-lab")
import basalte as o
etat = o.charger()
salon = etat["salons"][sys.argv[1]]
noms = {b["id"]: next(a["nom"] for a in o.AGENTS if a["profil"] == p) for p, b in etat["bots"].items()}
msgs = o.appel("GET", f"/channels/{salon}/messages?limit=40", o.token("default"))
for m in reversed(msgs):
    t = m["timestamp"][11:19]
    print(f"--- {t} {noms.get(m['author']['id'], m['author']['username'])}:")
    print(m["content"][:900])
