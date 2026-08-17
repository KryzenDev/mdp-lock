"""
Genere les assets du logo MDP Lock (cadenas mint sur carre sombre).

Script d'outillage uniquement : il n'est PAS necessaire pour lancer l'app.
Les fichiers produits sont versionnes dans assets/.

    pip install Pillow
    python tools/make_logo.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

RACINE = Path(__file__).resolve().parent.parent
ASSETS = RACINE / "assets"

S = 4          # facteur de suréchantillonnage (anti-aliasing)
TAILLE = 512   # taille finale du logo

FOND = (11, 15, 20, 255)        # #0B0F14
FOND_HAUT = (18, 26, 34, 255)   # #121A22
ACCENT = (34, 211, 166, 255)    # #22D3A6
ACCENT_SOMBRE = (18, 112, 90, 255)


def echelle(*valeurs):
    return tuple(v * S for v in valeurs)


def degrade_vertical(taille, haut, bas):
    """Fond en degrade doux du haut vers le bas."""
    img = Image.new("RGBA", (1, taille), haut)
    px = img.load()
    for y in range(taille):
        t = y / (taille - 1)
        px[0, y] = tuple(round(h + (b - h) * t) for h, b in zip(haut, bas))
    return img.resize((taille, taille))


def dessiner_logo(avec_fond=True):
    """Retourne le logo en RGBA, rendu a TAILLE x TAILLE."""
    n = TAILLE * S
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))

    if avec_fond:
        fond = degrade_vertical(n, FOND_HAUT, FOND)
        masque = Image.new("L", (n, n), 0)
        ImageDraw.Draw(masque).rounded_rectangle(echelle(0, 0, 512, 512),
                                                 radius=112 * S, fill=255)
        img.paste(fond, (0, 0), masque)

        bord = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        ImageDraw.Draw(bord).rounded_rectangle(
            echelle(11, 11, 501, 501), radius=104 * S,
            outline=ACCENT_SOMBRE, width=3 * S)
        img.alpha_composite(bord)

    # Halo diffus derriere le cadenas
    halo = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse(echelle(126, 126, 386, 386),
                                 fill=(*ACCENT[:3], 46))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(28 * S)))

    calque = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(calque)

    # Anse du cadenas : demi-anneau epais
    d.arc(echelle(170, 126, 342, 298), start=180, end=360,
          fill=ACCENT, width=30 * S)

    # Corps du cadenas
    d.rounded_rectangle(echelle(140, 212, 372, 388), radius=30 * S, fill=ACCENT)

    # Trou de serrure, decoupe dans le corps
    trou = Image.new("L", (n, n), 0)
    dt = ImageDraw.Draw(trou)
    dt.ellipse(echelle(230, 260, 282, 312), fill=255)          # tete ronde
    dt.polygon([echelle(244, 294), echelle(268, 294),
                echelle(275, 340), echelle(237, 340)], fill=255)  # fente evasee
    dt.ellipse(echelle(237, 328, 275, 352), fill=255)          # base arrondie
    calque.putalpha(Image.composite(Image.new("L", (n, n), 0),
                                    calque.getchannel("A"), trou))

    img.alpha_composite(calque)
    return img.resize((TAILLE, TAILLE), Image.LANCZOS)


def main():
    ASSETS.mkdir(exist_ok=True)

    logo = dessiner_logo(avec_fond=True)
    logo.save(ASSETS / "logo.png")
    print("assets/logo.png          512x512")

    for taille in (48, 64, 128):
        logo.resize((taille, taille), Image.LANCZOS).save(ASSETS / f"logo_{taille}.png")
        print(f"assets/logo_{taille}.png       {taille}x{taille}")

    logo.save(ASSETS / "icon.ico",
              sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64),
                     (128, 128), (256, 256)])
    print("assets/icon.ico          multi-tailles")

    # Variante transparente, utile pour un README a fond clair
    dessiner_logo(avec_fond=False).save(ASSETS / "logo_transparent.png")
    print("assets/logo_transparent.png")


if __name__ == "__main__":
    main()
