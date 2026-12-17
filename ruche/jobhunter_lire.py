"""Lire Job Hunter (sur PC-AMD) depuis PC-NVIDIA, en texte, en lecture seule.

Usage (terminal d'un agent) :  python C:\\Users\\AI\\kit-lab\\jobhunter_lire.py [chemin]
    chemin : /  (accueil, par défaut), /offres, /candidatures, /profil… (les pages du menu de Job Hunter)

Ne fait que des lectures (GET). Ne valide, n'envoie et ne modifie rien : l'envoi d'une candidature exige toujours
le PIN du fondateur, que la Ruche ne connaît pas.
Il faut que le fondateur ait autorisé PC-NVIDIA une fois (raccourci « Autoriser la Ruche dans Job Hunter » sur le
Bureau de PC-AMD). Sinon, ce script le dit clairement.
"""
import html
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

JOBHUNTER = "http://192.168.1.20:8000"
COOKIE = Path(__file__).resolve().parent / "jobhunter.cookie"
POUR_LE_FONDATEUR = ("Job Hunter n'a pas encore autorisé PC-NVIDIA. C'est au fondateur de le faire, une seule fois "
                     "(30 secondes) : sur PC-AMD, double-cliquer « Autoriser la Ruche dans Job Hunter » sur le Bureau, "
                     "puis taper son PIN de Job Hunter.")


class SansSuivre(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def texte(page: str) -> str:
    page = re.sub(r"(?is)<(script|style|svg|head)\b.*?</\1>", " ", page)
    page = re.sub(r"(?i)<br\s*/?>|</(p|div|li|tr|h[1-6]|section|article|header|footer|nav|form|label)>", "\n", page)
    page = re.sub(r"(?i)<a\b[^>]*href=\"(/[^\"]*)\"[^>]*>", r" [lien \1] ", page)
    page = re.sub(r"<[^>]+>", " ", page)
    page = html.unescape(page)
    lignes = [re.sub(r"[ \t\u00a0]+", " ", ligne).strip() for ligne in page.splitlines()]
    return "\n".join(ligne for ligne in lignes if ligne)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    chemin = sys.argv[1] if len(sys.argv) > 1 else "/"
    if not chemin.startswith("/") or "//" in chemin:
        print("Donne un chemin de page Job Hunter qui commence par / (par exemple /offres).")
        return 2
    if not COOKIE.exists():
        print(POUR_LE_FONDATEUR)
        return 1
    req = urllib.request.Request(JOBHUNTER + chemin, headers={"Cookie": "jh_appareil=" + COOKIE.read_text().strip()})
    try:
        with urllib.request.build_opener(SansSuivre).open(req, timeout=20) as r:
            print(texte(r.read().decode("utf-8", "replace"))[:20000])
            return 0
    except urllib.error.HTTPError as e:
        if e.code in (301, 302, 303, 307) and "/appareil" in (e.headers.get("Location") or ""):
            print(POUR_LE_FONDATEUR + " (L'ancienne autorisation n'est plus reconnue.)")
            return 1
        if e.code in (301, 302, 303, 307):
            print(f"Cette page renvoie vers {e.headers.get('Location')} : relance avec ce chemin.")
            return 0
        print(f"Job Hunter répond {e.code} pour {chemin}.")
        return 1
    except OSError as e:
        print(f"Job Hunter ne répond pas ({e}). PC-AMD est peut-être éteint ou en veille : c'est normal s'il dort. "
              "Réessaie plus tard ; s'il est allumé, préviens le fondateur que Job Hunter ne tourne plus.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
