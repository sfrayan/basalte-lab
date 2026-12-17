"""Découpe la planche de portraits (portraits/planche-portraits.webp, 3 × 3 cartes) en photos de profil carrées
pour les bots Discord : portraits/avatar-<profil>.png (512 × 512), cadrées sur le visage, sans le texte des cartes."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ICI = Path(__file__).resolve().parent / "portraits"
# (centre x, centre y, côté) du carré, en pixels de la planche 1536 × 1024
CADRES = {
    "default":     (205, 128, 250),   # Nestor
    "mentor":      (690, 115, 240),
    "architecte":  (1175, 120, 250),  # Athéna
    "developpeur": (215, 455, 230),   # Héphaïstos
    "securite":    (700, 450, 230),   # Argos
    "ecran":       (1185, 455, 230),  # Talos
    "designer":    (220, 790, 230),   # Dédale
    "redacteur":   (745, 785, 230),   # Calliope
    "chercheur":   (1180, 790, 230),  # Tirésias
}

planche = Image.open(ICI / "planche-portraits.webp").convert("RGB")
apercu = Image.new("RGB", (3 * 260, 3 * 260), "black")
for i, (profil, (cx, cy, c)) in enumerate(CADRES.items()):
    boite = (max(0, cx - c // 2), max(0, cy - c // 2), cx - c // 2 + c, cy - c // 2 + c)
    img = planche.crop(boite).resize((512, 512), Image.LANCZOS)
    img.save(ICI / f"avatar-{profil}.png")
    rond = img.resize((250, 250), Image.LANCZOS)
    masque = Image.new("L", (250, 250), 0)
    ImageDraw.Draw(masque).ellipse((0, 0, 249, 249), fill=255)
    apercu.paste(rond, ((i % 3) * 260 + 5, (i // 3) * 260 + 5), masque)
apercu.save(ICI / "apercu-ronds.png")
print("ok", len(CADRES))
