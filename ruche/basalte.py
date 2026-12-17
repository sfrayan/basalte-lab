"""Basalte Lab : monte le serveur Discord et branche la Ruche sur Hermes (PC-NVIDIA).

    python basalte.py identites           lit les tokens (sans jamais les afficher), note l'ID de chaque bot,
                                           écrit les liens d'invitation dans invitations.txt
    python basalte.py avatars              photos de profil des bots (da/portraits, sinon da/png)
    python basalte.py serveur [GUILD_ID]  nom, icône, rôles, salons, avatars, pseudos, messages d'accueil
    python basalte.py brancher            réglages Hermes de chaque agent, âmes, tâches planifiées
    python basalte.py ames                recompose seulement les SOUL.md
    python basalte.py taches              crée les tâches qui travaillent seulement dans le bureau (offres de Tirésias)

Tout est relançable : ce qui existe déjà est gardé. Ne supprime rien sur le serveur.
etat-discord.json garde les ID (rien de secret).
"""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent
HERMES_HOME = Path(os.environ["LOCALAPPDATA"]) / "hermes"
HERMES = HERMES_HOME / "bin" / "hermes.exe"
EQUIPE = json.loads((ICI / "equipe.json").read_text(encoding="utf-8"))
AGENTS = EQUIPE["agents"]
C = EQUIPE["couleurs"]
ETAT = ICI / "etat-discord.json"
API = "https://discord.com/api/v10"

# Permissions : lire, écrire, fils, liens, fichiers, historique, réactions, commandes.
PERM_BASE = (1 << 10) | (1 << 11) | (1 << 38) | (1 << 35) | (1 << 14) | (1 << 15) | (1 << 16) | (1 << 6) | (1 << 31)
# Nestor monte le serveur : gérer salons, serveur, rôles et pseudos en plus.
PERM_CHEF = PERM_BASE | (1 << 4) | (1 << 5) | (1 << 28) | (1 << 27)
ECRIRE = (1 << 11) | (1 << 38) | (1 << 35)
ACTIONS_DISCORD = ("list_guilds,server_info,list_channels,channel_info,list_roles,member_info,"
                   "search_members,fetch_messages,list_pins,pin_message,unpin_message,create_thread")


def minus(titre):
    """« Architecte & CTO » → « architecte & CTO » (garde les sigles)."""
    return titre[:1].lower() + titre[1:]


def dossier(profil):
    return HERMES_HOME if profil == "default" else HERMES_HOME / "profiles" / profil


def lire_env(profil):
    valeurs = {}
    f = dossier(profil) / ".env"
    if f.exists():
        for ligne in f.read_text(encoding="utf-8", errors="replace").splitlines():
            if "=" in ligne and not ligne.lstrip().startswith("#"):
                cle, val = ligne.split("=", 1)
                valeurs[cle.strip()] = val.strip().strip('"').strip("'")
    return valeurs


def token(profil):
    return lire_env(profil).get("DISCORD_BOT_TOKEN", "")


def charger():
    return json.loads(ETAT.read_text(encoding="utf-8")) if ETAT.exists() else {}


def sauver(etat):
    ETAT.write_text(json.dumps(etat, ensure_ascii=False, indent=2), encoding="utf-8")


def appel(methode, chemin, tok, corps=None, brut=None, type_contenu="application/json"):
    data = brut if brut is not None else (json.dumps(corps).encode() if corps is not None else None)
    for _ in range(6):
        req = urllib.request.Request(API + chemin, data=data, method=methode, headers={
            "Authorization": f"Bot {tok}", "Content-Type": type_contenu,
            "User-Agent": "DiscordBot (https://localhost, 1.0)"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                texte = r.read().decode()
                return json.loads(texte) if texte else None
        except urllib.error.HTTPError as e:
            texte = e.read().decode(errors="replace")
            if e.code == 429:
                time.sleep(float(json.loads(texte or "{}").get("retry_after", 2)) + 0.5)
                continue
            raise RuntimeError(f"{methode} {chemin} -> {e.code} {texte[:300]}") from None
    raise RuntimeError(f"{methode} {chemin} : Discord limite trop d'appels, réessaie plus tard")


def data_uri(png):
    return "data:image/png;base64," + base64.b64encode(png.read_bytes()).decode()


def image_avatar(profil):
    """Le portrait illustré s'il existe (da/portraits), sinon l'avatar d'origine (da/png)."""
    portrait = ICI / "da" / "portraits" / f"avatar-{profil}.png"
    return portrait if portrait.exists() else ICI / "da" / "png" / f"avatar-{profil}.png"


def poster(tok, salon, texte, image=None):
    payload = json.dumps({"content": texte, "allowed_mentions": {"parse": ["users"]}})
    if image is None:
        return appel("POST", f"/channels/{salon}/messages", tok, json.loads(payload))
    limite = f"basalte{int(time.time())}"
    corps = (f'--{limite}\r\nContent-Disposition: form-data; name="payload_json"\r\n'
             f'Content-Type: application/json\r\n\r\n{payload}\r\n'
             f'--{limite}\r\nContent-Disposition: form-data; name="files[0]"; filename="{image.name}"\r\n'
             f'Content-Type: image/png\r\n\r\n').encode() + image.read_bytes() + f"\r\n--{limite}--\r\n".encode()
    return appel("POST", f"/channels/{salon}/messages", tok, brut=corps,
                 type_contenu=f"multipart/form-data; boundary={limite}")


def hermes(profil, *args):
    cmd = [str(HERMES)] + ([] if profil == "default" else ["-p", profil]) + list(args)
    env = dict(os.environ, USERDOMAIN=os.environ.get("COMPUTERNAME", ""))
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    if r.returncode != 0:
        raise RuntimeError(f"hermes {' '.join(args[:3])} : {(r.stdout + r.stderr).strip()[-300:]}")
    return r.stdout


# ---------------------------------------------------------------- identités
def identites():
    etat = charger()
    etat.setdefault("bots", {})
    liens = []
    for a in AGENTS:
        tok = token(a["profil"])
        if not tok:
            print(f"{a['nom']:<11} pas encore de token")
            continue
        try:
            moi = appel("GET", "/users/@me", tok)
            app = appel("GET", "/oauth2/applications/@me", tok)
        except RuntimeError:
            print(f"{a['nom']:<11} Discord refuse son token : relance ajouter-tokens.ps1")
            etat["bots"].pop(a["profil"], None)
            continue
        etat["bots"][a["profil"]] = {"id": moi["id"], "app_id": app["id"], "nom_discord": moi["username"]}
        perm = PERM_CHEF if a["profil"] == "default" else PERM_BASE
        lien = (f"https://discord.com/oauth2/authorize?client_id={app['id']}&permissions={perm}"
                f"&scope=bot%20applications.commands")
        liens.append(f"{a['nom']} : {lien}")
        intent = app.get("flags", 0) & ((1 << 18) | (1 << 19))
        print(f"{a['nom']:<11} bot {moi['username']:<16} "
              + ("ok" if intent else "ATTENTION : active « Message Content Intent » dans la page Bot"))
    fondateur = lire_env("default").get("DISCORD_ALLOWED_USERS", "").split(",")[0].strip()
    if fondateur:
        etat["fondateur"] = fondateur
    sauver(etat)
    (ICI / "invitations.txt").write_text("\n".join(liens) + "\n", encoding="utf-8")
    print(f"\nLiens d'invitation : {ICI / 'invitations.txt'}")


# ---------------------------------------------------------------- serveur
def structure():
    ateliers = [(a["salon"], f"L'atelier de {a['nom']} ({minus(a['titre'])}). {a['nom']} y répond sans qu'on le mentionne.")
                for a in AGENTS if a["salon"] not in ("réunion", "général")]
    return [
        ("ACCUEIL", [
            ("annonces", "Les nouvelles du Lab : projets livrés, récaps. Seuls le fondateur, Nestor et Calliope y écrivent.", "annonces"),
            ("charte", "Qui on est, comment on bosse, les règles.", "charte"),
            ("présentations", "Chaque membre de la Ruche se présente ici.", None),
        ]),
        ("LA RUCHE", [
            ("général", "Le salon de tout le monde. Mentor y répond sans qu'on le mentionne.", None),
            ("réunion", "Réunions d'équipe et points du jour, animés par Nestor.", None),
            ("idées", "Les idées de projets, d'où qu'elles viennent.", None),
            ("projets", "Un fil par projet : le but, l'équipe, l'avancement.", "forum"),
        ]),
        ("ATELIERS", [(n, t, None) for n, t in ateliers]),
        ("SYSTÈMES", [
            ("rapports", "Le rapport du matin et les bilans de l'équipe.", None),
            ("gardien-pc", "La santé de PC-NVIDIA, vérifiée toutes les 30 minutes.", None),
        ]),
    ]


def serveur(guild=None):
    etat = charger()
    bots = etat.get("bots", {})
    chef = token("default")
    if not chef or "default" not in bots:
        sys.exit("Lance d'abord : python basalte.py identites")
    serveurs = appel("GET", "/users/@me/guilds", chef)
    if guild is None:
        if len(serveurs) != 1:
            sys.exit("Nestor est sur plusieurs serveurs (ou aucun) : donne l'ID du serveur. "
                     + ", ".join(f"{s['name']}={s['id']}" for s in serveurs))
        guild = serveurs[0]["id"]
    etat["guild"] = guild
    print("Serveur", guild)

    presents = {}
    for p, b in bots.items():
        try:
            appel("GET", f"/guilds/{guild}/members/{b['id']}", chef)
            presents[p] = b
        except RuntimeError:
            nom = next(a["nom"] for a in AGENTS if a["profil"] == p)
            print(f"  {nom} n'est pas encore sur le serveur (lien dans invitations.txt)")

    appel("PATCH", f"/guilds/{guild}", chef, {"name": EQUIPE["entreprise"], "icon": data_uri(ICI / "da" / "png" / "logo.png")})
    print("  nom et logo du serveur")

    # Rôles
    existants = {r["name"]: r["id"] for r in appel("GET", f"/guilds/{guild}/roles", chef)}
    voulus = [("Fondateur", C["cyan"], True), ("Direction", C["violet"], True), ("Ingénierie", C["bleu"], True),
              ("Création & Savoir", C["titane"], True), ("La Ruche", None, False)]
    roles = {}
    for nom, couleur, separe in voulus:
        if nom not in existants:
            r = appel("POST", f"/guilds/{guild}/roles", chef, {
                "name": nom, "color": int(couleur[1:], 16) if couleur else 0, "hoist": separe, "mentionable": False})
            existants[nom] = r["id"]
            print("  rôle", nom)
        roles[nom] = existants[nom]
    etat["roles"] = roles

    # Catégories et salons
    salons_existants = appel("GET", f"/guilds/{guild}/channels", chef)
    par_nom = {(s["name"], s["type"] == 4): s["id"] for s in salons_existants}
    salons = {}
    ecrivains = {"annonces": ["default", "redacteur"], "charte": ["default"]}
    for ordre, (categorie, liste) in enumerate(structure()):
        cat = par_nom.get((categorie, True)) or par_nom.get((categorie.lower(), True))
        if not cat:
            cat = appel("POST", f"/guilds/{guild}/channels", chef, {"name": categorie, "type": 4, "position": ordre})["id"]
            print("  catégorie", categorie)
        for nom, sujet, genre in liste:
            if (nom, False) in par_nom:
                salons[nom] = par_nom[(nom, False)]
                continue
            corps = {"name": nom, "topic": sujet, "parent_id": cat, "type": 15 if genre == "forum" else 0}
            if genre in ecrivains:
                corps["permission_overwrites"] = [{"id": guild, "type": 0, "deny": str(ECRIRE)}] + [
                    {"id": presents[p]["id"], "type": 1, "allow": str(ECRIRE)} for p in ecrivains[genre] if p in presents]
            try:
                salons[nom] = appel("POST", f"/guilds/{guild}/channels", chef, corps)["id"]
            except RuntimeError:
                if genre != "forum":
                    raise
                corps["type"] = 0   # serveur sans forums : simple salon
                salons[nom] = appel("POST", f"/guilds/{guild}/channels", chef, corps)["id"]
            print("  salon", nom)
    etat["salons"] = salons

    # Bots : avatar, nom, pseudo et rôles
    for a in AGENTS:
        p = a["profil"]
        if p not in presents:
            continue
        tok = token(p)
        avatar = data_uri(image_avatar(p))
        try:
            appel("PATCH", "/users/@me", tok, {"username": a["pseudo"], "avatar": avatar})
        except RuntimeError as e:
            print(f"  {a['nom']} : nom refusé par Discord ({str(e)[-80:]}), avatar seul")
            appel("PATCH", "/users/@me", tok, {"avatar": avatar})
        chemin = f"/guilds/{guild}/members/@me" if p == "default" else f"/guilds/{guild}/members/{presents[p]['id']}"
        appel("PATCH", chemin, chef, {"nick": f"{a['nom']} | {a['titre']}"[:32]})
        for r in (a["groupe"], "La Ruche"):
            try:
                appel("PUT", f"/guilds/{guild}/members/{presents[p]['id']}/roles/{roles[r]}", chef)
            except RuntimeError:
                etat["roles_a_finir"] = True
        print(f"  {a['nom']} : avatar, pseudo, rôles")
    if etat.get("fondateur"):
        try:
            appel("PUT", f"/guilds/{guild}/members/{etat['fondateur']}/roles/{roles['Fondateur']}", chef)
        except RuntimeError:
            etat["roles_a_finir"] = True
    if etat.get("roles_a_finir"):
        print("  Certains rôles n'ont pas pu être donnés : dans Paramètres du serveur > Rôles, "
              "monte le rôle « Nestor » tout en haut, puis relance cette commande.")

    # Messages d'accueil (une seule fois)
    if not etat.get("accueil") and "charte" in salons and "annonces" in salons:
        poster(chef, salons["charte"], charte(etat))
        auteur = token("redacteur") if "redacteur" in presents else chef
        membres = " ".join(f"<@{presents[a['profil']]['id']}>" for a in AGENTS if a["profil"] in presents)
        poster(auteur, salons["annonces"],
               f"**Bienvenue à {EQUIPE['entreprise']}.** {EQUIPE['slogan']}\n"
               f"La Ruche est en ligne : {membres}\nQui fait quoi : <#{salons['charte']}>. "
               f"Les présentations arrivent dans <#{salons['présentations']}>.",
               image=ICI / "da" / "png" / "banniere.png")
        etat["accueil"] = True
        print("  messages d'accueil postés")
    sauver(etat)


def charte(etat):
    lignes = [f"**{EQUIPE['entreprise'].upper()}** · *{EQUIPE['slogan']}*",
              "Un labo d'IA privé et 100 % local : neuf agents, la Ruche, tournent sur PC-NVIDIA et bossent avec le fondateur.",
              "", "**L'équipe**"]
    for a in AGENTS:
        b = etat.get("bots", {}).get(a["profil"])
        qui = f"<@{b['id']}>" if b else a["nom"]
        lignes.append(f"{qui} · {a['titre']} · atelier #{a['salon']}")
    lignes += ["", "**Comment on bosse**",
               "- Une idée ou un projet : dans #idées ou #projets. Nestor l'organise.",
               "- Chaque agent répond sans mention dans son atelier ; ailleurs, on le mentionne.",
               "- Un seul agent parle à la fois (une seule carte graphique) : chacun son tour.",
               "- Tout le travail est rangé sur PC-NVIDIA, dans le bureau de la Ruche.",
               "", "**Les règles**",
               "- Personne ne contacte l'extérieur, rien ne part sans le fondateur.",
               "- Aucune donnée personnelle sur Discord.",
               "- On n'invente rien, on cite ses sources.",
               "- Pas de compte, pas de mot de passe, pas d'achat, pas de site d'emploi automatisé.",
               "- Une action refusée ne se contourne pas : on s'arrête et on le dit."]
    return "\n".join(lignes)[:1990]


# ---------------------------------------------------------------- âmes
def annuaire(etat, moi):
    bots = etat.get("bots", {})
    lignes = []
    for a in AGENTS:
        b = bots.get(a["profil"])
        mention = f"<@{b['id']}>" if b else "(pas encore sur Discord)"
        toi = " ← c'est toi" if a["profil"] == moi else ""
        lignes.append(f"- **{a['nom']}**, {minus(a['titre'])} ({', '.join(a['casquettes'][:4])}…). "
                      f"Profil `{a['profil'] if a['profil'] != 'default' else 'default (chef)'}`, "
                      f"mention {mention}, atelier #{a['salon']}.{toi}")
    if etat.get("fondateur"):
        lignes.append(f"- **Le fondateur** : mention <@{etat['fondateur']}>.")
    return "\n".join(lignes)


def ames():
    etat = charger()
    commune = (ICI / "ame-commune.md").read_text(encoding="utf-8")
    jour = time.strftime("%Y%m%d")
    for a in AGENTS:
        p = a["profil"]
        if not dossier(p).exists():
            print(f"{a['nom']} : profil {p} absent, lance monter-ruche.ps1")
            continue
        soul = dossier(p) / "SOUL.md"
        if soul.exists() and not list(dossier(p).glob("SOUL.avant-ruche-*.md")):
            soul.replace(dossier(p) / f"SOUL.avant-ruche-{jour}.md")
        texte = (commune.replace("{NOM}", a["nom"]).replace("{TITRE}", minus(a["titre"]))
                 .replace("{SALON}", a["salon"]).replace("{PROFIL}", p).replace("{ANNUAIRE}", annuaire(etat, p)))
        texte += "\n" + (ICI / "roles" / f"{p}.md").read_text(encoding="utf-8")
        soul.write_text(texte, encoding="utf-8")
        print(f"{a['nom']} : âme écrite")


# ---------------------------------------------------------------- brancher
AUTONOMIE = [
    # (profil, nom, horaire, salon, consigne)
    ("default", "Réunion du matin", "30 8 * * *", "réunion",
     "C'est la réunion du matin du Lab, que tu animes dans #réunion. Lis les LISEZMOI.md des dossiers "
     "projets du bureau et le tableau kanban. Écris un message court : où en est chaque projet, ce que "
     "chacun fait aujourd'hui, et pose une question précise à deux ou trois collègues en les mentionnant. "
     "S'il n'y a aucun projet en cours, propose au fondateur d'en lancer un et mentionne Athéna pour une idée."),
    ("mentor", "Mentor passe dire bonjour", "0 11 * * *", "général",
     "Passe dans #général comme un pote. Regarde ta mémoire : si le fondateur t'a parlé d'un truc récemment "
     "(un entretien, une idée, un projet), demande-lui où il en est. Sinon, lance une seule question ou une "
     "idée en lien avec ses centres d'intérêt. Un ou deux messages, pas plus. Ne mentionne aucun agent."),
    ("architecte", "Idée technique d'Athéna", "0 14 * * *", "idées",
     "Propose dans #idées un projet ou une amélioration concrète pour le Lab, réalisable en local et gratuit "
     "sur PC-NVIDIA (pas d'installation sans accord du fondateur). Dis en quelques lignes le but, le gain, "
     "et qui dans la Ruche le ferait."
     " Ensuite, pour que l'idée devienne du travail sans attendre le fondateur, crée une carte kanban « Idée : <titre court> » assignée à default (Nestor), avec dans le corps le but, le gain, et qui la ferait. Si tu as besoin de l'avis de deux collègues pour la préciser, demande un aparté vocal avec eux : python C:\\Users\\AI\\kit-lab\\aparte.py --de architecte --avec <profils> « <sujet> »."),
    ("default", "Point du soir", "0 17 * * *", "réunion",
     "Point de fin de journée dans #réunion : ce qui a avancé aujourd'hui (regarde le journal et les "
     "LISEZMOI.md des projets), ce qui bloque, et ce qui attend une décision du fondateur. Court. "
     "Ne mentionne un collègue que s'il doit répondre à une question."),
    ("designer", "Idée design de Dédale", "30 20 * * 1,3,5", "idées",
     "Propose dans #idées une idée visuelle pour le Lab ou un de ses projets (interface, logo, page, "
     "illustration), dans la charte de Basalte Lab. Trois lignes. Ne mentionne personne."
     " Ensuite, pour que l'idée devienne du travail sans attendre le fondateur, crée une carte kanban « Idée : <titre court> » assignée à default (Nestor), avec dans le corps le but, le gain, et qui la ferait. Si tu as besoin de l'avis de deux collègues pour la préciser, demande un aparté vocal avec eux : python C:\\Users\\AI\\kit-lab\\aparte.py --de designer --avec <profils> « <sujet> »."),
    ("chercheur", "Veille de Tirésias", "30 20 * * 2,4", "recherche",
     "Fais une petite veille sur l'IA locale et gratuite (modèles, outils, agents) : une ou deux nouveautés "
     "vraiment utiles pour le Lab, avec titre et lien de la source. Pas de source, pas d'info. "
     "Si c'est utile à Athéna, mentionne-la."),
    # Pas vraiment d'horaire : le Veilleur (kit-employe\veilleur.py) lance ce pilotage dès qu'il se passe quelque chose.
    ("default", "Pilotage de la Ruche", "0 4 * * *", "réunion",
     "C'est ton pilotage de la Ruche : tu diriges l'équipe sans attendre le fondateur. Ton bureau est "
     "C:\\Users\\AI\\Employe. 1) Lis d'abord notes\\a-piloter.md : ce qui vient de se passer sur le tableau et "
     "pourquoi on te réveille. Traite tout, puis vide ce fichier. Regarde ensuite tout le tableau kanban. 2) Chaque carte « Idée : … » : décide. Si elle "
     "vaut le coup et se fait en local et gratuitement, découpe-la en deux à quatre cartes pour les bons collègues "
     "(chacun sa partie, en parallèle, avec --parent sur la carte idée ; Argos relit ce qui touche à la sécurité, "
     "Athéna ce qui touche à l'architecture), puis termine la carte idée avec ta décision. Sinon, archive-la avec une "
     "phrase de raison. 3) Chaque carte bloquée : relance-la, confie-la à quelqu'un d'autre, ou tranche toi-même ; si "
     "elle dépend vraiment du fondateur, écris la phrase exacte de ce qu'il doit faire. 4) Une carte en cours sans "
     "commentaire depuis plus de deux heures : commente-la pour demander où ça en est. 5) Un collègue sans aucune carte "
     "alors qu'un projet attend : confie-lui la suite logique (deux nouvelles cartes au plus par pilotage, hors idées). "
     "6) Ajoute trois lignes à notes\\pilotage.md (heure, décisions, ce qui attend le fondateur). Ne lance aucune "
     "installation et rien qui sorte du Lab. Ton message dans #réunion : seulement si tu as tranché quelque chose ou si "
     "le fondateur doit agir, trois lignes au plus, sans mentionner personne. S'il n'y a rien de nouveau, réponds "
     "exactement [SILENT]."),
    ("redacteur", "Récap de la semaine", "0 18 * * 0", "annonces",
     "Écris le récap de la semaine du Lab pour #annonces : projets avancés ou livrés (lis le journal et les "
     "LISEZMOI.md), un mot pour l'équipe, et ce qui arrive la semaine prochaine. Court, vivant, sans "
     "donnée personnelle. Ne mentionne personne."),
]

# Tâches qui travaillent seulement dans le bureau, sans message Discord : (profil, nom, horaire, consigne).
# La recherche d'offres était à Nestor jusqu'au 16/12/2026 ; Tirésias n'a pas l'exécution « -c » sans accord.
BUREAU = Path.home() / "Employe"
TACHES_LOCALES = [
    ("chercheur", "Recherche d'offres", "0 7 * * *",
     rf"Recherche d'offres du jour. Ton bureau est {BUREAU}. Garde ton contexte léger : il est limité. 1) Lis "
     r"notes\profil-recherche.md (postes et zone) et offres\deja-vues.txt (liens déjà vus). Ne lis pas les fichiers "
     r"d'offres des jours précédents. 2) Fais 3 ou 4 recherches web avec web_search, avec limit 5 à chaque fois, en "
     r"combinant un poste et la zone, par exemple : offre emploi technicien helpdesk Île-de-France. 3) N'ouvre aucune "
     r"page : le titre, l'extrait et le lien donnés par la recherche suffisent. Les pages de LinkedIn, Indeed, Welcome "
     r"to the Jungle, Apec, Jooble et Fitly ne s'ouvrent jamais. 4) Après chaque recherche, ajoute tout de suite à la "
     r"fin de offres\AAAA-MM-JJ.md (date du jour ; crée-le s'il n'existe pas, n'efface rien) les offres dont le lien "
     r"n'est pas dans deja-vues.txt : titre, entreprise si elle est indiquée, ville, lien, site source. Ajoute aussi "
     r"leurs liens à la fin de offres\deja-vues.txt, un par ligne. 5) N'invente aucune offre : s'il n'y a rien de "
     r"neuf, écris-le dans le fichier. Ne postule jamais et ne contacte personne. 6) Termine le fichier du jour par la "
     r"ligne « Recherche terminée à HH:MM. », puis ajoute une ligne dans notes\journal.md, signée Tirésias."),
]


def ident_tache(profil, nom):
    """L'identifiant de la tâche planifiée `nom` du profil (active ou en pause), sinon une chaîne vide."""
    ident = ""
    for ligne in hermes(profil, "cron", "list", "--all").splitlines():
        mots = ligne.split()
        if len(mots) == 2 and len(mots[0]) == 12 and mots[1].startswith("["):
            ident = mots[0]
        elif ligne.strip() == f"Name:      {nom}":
            return ident
    return ""


def taches():
    """Crée les tâches de TACHES_LOCALES qui manquent et remet leur consigne à jour. Ne touche à aucune autre tâche."""
    bots = charger().get("bots", {})
    for p, nom, horaire, consigne in TACHES_LOCALES:
        if p not in bots:
            print(f"« {nom} » : le profil {p} n'a pas de bot, laissée de côté")
            continue
        ident = ident_tache(p, nom)
        if ident:
            hermes(p, "cron", "edit", ident, "--prompt", consigne)
            print(f"« {nom} » : consigne mise à jour ({p}, {ident})")
            continue
        hermes(p, "cron", "create", horaire, consigne, "--name", nom, "--deliver", "local")
        print(f"« {nom} » : créée pour {p} ({horaire})")


def brancher():
    etat = charger()
    salons, bots = etat.get("salons", {}), etat.get("bots", {})
    if not salons or not etat.get("fondateur"):
        sys.exit("Lance d'abord : identites puis serveur")
    autorises = ",".join([etat["fondateur"]] + [b["id"] for b in bots.values()])
    for a in AGENTS:
        p = a["profil"]
        if p not in bots:
            print(f"{a['nom']} : pas encore de bot, laissé de côté")
            continue
        salon = salons[a["salon"]]
        reglages = {
            "DISCORD_ALLOWED_USERS": autorises,
            "DISCORD_ALLOW_BOTS": "mentions",
            "DISCORD_FREE_RESPONSE_CHANNELS": salon,
            "DISCORD_HOME_CHANNEL": salon,
            "DISCORD_HOME_CHANNEL_NAME": a["salon"],
            "DISCORD_AUTO_THREAD": "false",
            "DISCORD_THREAD_REQUIRE_MENTION": "true",
            "discord.server_actions": ACTIONS_DISCORD,
        }
        for cle, val in reglages.items():
            hermes(p, "config", "set", cle, val)
        print(f"{a['nom']} : branché sur #{a['salon']}")
    ames()

    # Tâches planifiées : anciennes vers leurs salons, nouvelles pour l'autonomie
    liste = hermes("default", "cron", "list")
    for nom, salon in (("Gardien du PC", "gardien-pc"), ("Rapport du matin", "rapports")):
        bloc = liste.split(f"Name:      {nom}")[0].strip().splitlines()
        ident = bloc[-1].split()[0] if bloc else ""
        if ident and salon in salons:
            hermes("default", "cron", "edit", ident, "--deliver", f"discord:{salons[salon]}")
            print(f"{nom} → #{salon}")
    for p, nom, horaire, salon, consigne in AUTONOMIE:
        if p not in bots or salon not in salons:
            continue
        ident = ident_tache(p, nom)
        if ident:
            hermes(p, "cron", "edit", ident, "--prompt", consigne)      # la consigne suit le code
            continue
        hermes(p, "cron", "create", horaire, consigne, "--name", nom, "--deliver", f"discord:{salons[salon]}",
               "--no-wrap-response", "--catch-up", "off")
        print(f"tâche « {nom} » créée ({horaire})")
    taches()
    sauver(etat)


# ---------------------------------------------------------------- photos de profil
def avatars():
    """Met à chaque bot sa photo de profil (portrait illustré de da/portraits si présent)."""
    etat = charger()
    for a in AGENTS:
        p = a["profil"]
        if p not in etat.get("bots", {}):
            continue
        image = image_avatar(p)
        try:
            appel("PATCH", "/users/@me", token(p), {"avatar": data_uri(image)})
            print(f"{a['nom']} : photo changée ({image.parent.name}/{image.name})")
        except RuntimeError as e:
            print(f"{a['nom']} : refusé par Discord ({str(e)[-120:]})")


# ---------------------------------------------------------------- salon vocal
VOIX = (1 << 20) | (1 << 21) | (1 << 25)          # Se connecter, Parler, Détection de la voix


def vocal():
    """Crée le salon vocal « général » (catégorie LA RUCHE) pour les réunions de la Salle de réunion."""
    etat = charger()
    guild, chef = etat["guild"], token("default")
    salons = appel("GET", f"/guilds/{guild}/channels", chef)
    ruche = next(s["id"] for s in salons if s["type"] == 4 and s["name"].upper() == "LA RUCHE")
    existant = next((s for s in salons if s["type"] == 2 and s["name"] == "général" and s.get("parent_id") == ruche), None)
    if existant:
        etat["vocal"] = existant["id"]
        print("salon vocal général : déjà là")
    else:
        etat["vocal"] = appel("POST", f"/guilds/{guild}/channels", chef, {
            "name": "général", "type": 2, "parent_id": ruche, "bitrate": 64000})["id"]
        print("salon vocal général : créé")
    sauver(etat)
    tous = next(r for r in appel("GET", f"/guilds/{guild}/roles", chef) if r["id"] == guild)
    manque = VOIX & ~int(tous["permissions"])
    print("droits vocaux des bots :", "OK" if not manque else f"il manque {manque} (à donner au rôle La Ruche)")


if __name__ == "__main__":
    commande = sys.argv[1] if len(sys.argv) > 1 else ""
    if commande == "identites":
        identites()
    elif commande == "serveur":
        serveur(sys.argv[2] if len(sys.argv) > 2 else None)
    elif commande == "brancher":
        brancher()
    elif commande == "ames":
        ames()
    elif commande == "vocal":
        vocal()
    elif commande == "avatars":
        avatars()
    elif commande == "taches":
        taches()
    else:
        print(__doc__)
