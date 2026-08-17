"""
MDP Lock - Generateur de mots de passe securise.

Aucune dependance externe : Python 3 + tkinter (inclus par defaut).
Lancement :  python mdp_lock.py
"""

import math
import secrets
import string
import tkinter as tk
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"

# --------------------------------------------------------------------------
# Palette "coffre-fort"
# --------------------------------------------------------------------------
BG = "#0B0F14"
PANEL = "#121A22"
PANEL_HI = "#1A2530"
BORDER = "#233140"
TEXT = "#E6EDF3"
MUTED = "#7D8B99"
ACCENT = "#22D3A6"
ACCENT_DIM = "#12705A"

NIVEAUX = [
    ("Très faible", "#FF4D4F"),
    ("Faible", "#FF7A45"),
    ("Correct", "#FFC53D"),
    ("Fort", "#52C41A"),
    ("Excellent", "#22D3A6"),
]

MINUSCULES = string.ascii_lowercase
MAJUSCULES = string.ascii_uppercase
CHIFFRES = string.digits
SYMBOLES = "!@#$%^&*()-_=+[]{};:,.?/"
AMBIGUS = "Il1|O0o`'\""

DELAI_PRESSE_PAPIERS = 30  # secondes avant effacement automatique


# --------------------------------------------------------------------------
# Coeur cryptographique
# --------------------------------------------------------------------------
def construire_alphabet(maj, mini, chiffres, symboles, sans_ambigus):
    """Retourne la liste des groupes de caracteres actifs."""
    groupes = []
    if mini:
        groupes.append(MINUSCULES)
    if maj:
        groupes.append(MAJUSCULES)
    if chiffres:
        groupes.append(CHIFFRES)
    if symboles:
        groupes.append(SYMBOLES)
    if sans_ambigus:
        nettoyes = ["".join(c for c in g if c not in AMBIGUS) for g in groupes]
        groupes = [g for g in nettoyes if g]
    return groupes


def generer(longueur, groupes):
    """Tire un mot de passe avec secrets (CSPRNG du systeme).

    Garantit au moins un caractere de chaque groupe actif, puis melange
    l'ensemble pour ne laisser aucune position previsible.
    """
    alphabet = "".join(groupes)
    if not alphabet:
        return ""

    if longueur >= len(groupes):
        chars = [secrets.choice(g) for g in groupes]
        chars += [secrets.choice(alphabet) for _ in range(longueur - len(groupes))]
    else:
        chars = [secrets.choice(alphabet) for _ in range(longueur)]

    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def entropie(longueur, taille_alphabet):
    """Entropie en bits d'un tirage uniforme."""
    if taille_alphabet < 2 or longueur < 1:
        return 0.0
    return longueur * math.log2(taille_alphabet)


def niveau(bits):
    """Index 0..4 dans NIVEAUX."""
    for i, seuil in enumerate((40, 60, 80, 110)):
        if bits < seuil:
            return i
    return 4


def duree_cassage(bits):
    """Estimation hors-ligne a 10^12 essais/seconde (GPU moderne)."""
    if bits <= 0:
        return "instantané"
    secondes = (2 ** (bits - 1)) / 1e12
    unites = (
        (1, "seconde"), (60, "minute"), (3600, "heure"), (86400, "jour"),
        (2_629_800, "mois"), (31_557_600, "an"),
    )
    if secondes < 1:
        return "instantané"
    valeur, nom = secondes, "seconde"
    for facteur, label in unites:
        if secondes >= facteur:
            valeur, nom = secondes / facteur, label
    if nom == "an" and valeur >= 1e6:
        exposant = int(math.log10(valeur))
        return f"~10^{exposant} ans"
    pluriel = "s" if valeur >= 2 and nom != "mois" else ""
    return f"~{valeur:.0f} {nom}{pluriel}"


# --------------------------------------------------------------------------
# Petits widgets dessines a la main
# --------------------------------------------------------------------------
def charger_png(chemin):
    """Charge un PNG en PhotoImage, ou None si absent/illisible.

    L'app doit rester utilisable meme si le dossier assets/ manque.
    """
    try:
        return tk.PhotoImage(file=str(chemin))
    except (tk.TclError, OSError):
        return None


def rect_arrondi(canvas, x1, y1, x2, y2, r, **kw):
    points = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
        x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kw)


class Interrupteur(tk.Canvas):
    """Toggle on/off style iOS."""

    L, H = 44, 24

    def __init__(self, parent, actif=True, commande=None):
        super().__init__(parent, width=self.L, height=self.H, bg=PANEL,
                         highlightthickness=0, cursor="hand2")
        self.actif = actif
        self.commande = commande
        self.bind("<Button-1>", self._basculer)
        self._dessiner()

    def _basculer(self, _=None):
        self.actif = not self.actif
        self._dessiner()
        if self.commande and self.commande(self.actif) is False:
            self.actif = not self.actif  # refus : on revient en arriere
            self._dessiner()

    def set(self, valeur):
        self.actif = valeur
        self._dessiner()

    def _dessiner(self):
        self.delete("all")
        fond = ACCENT_DIM if self.actif else "#26313D"
        bord = ACCENT if self.actif else BORDER
        rect_arrondi(self, 1, 1, self.L - 1, self.H - 1, 11, fill=fond, outline=bord)
        cx = self.L - 13 if self.actif else 13
        couleur = ACCENT if self.actif else MUTED
        self.create_oval(cx - 8, 4, cx + 8, self.H - 4, fill=couleur, outline="")


class Curseur(tk.Canvas):
    """Slider horizontal."""

    def __init__(self, parent, mini, maxi, valeur, commande, largeur=300, hauteur=30):
        super().__init__(parent, width=largeur, height=hauteur, bg=PANEL,
                         highlightthickness=0, cursor="hand2")
        self.mini, self.maxi = mini, maxi
        self.valeur = valeur
        self.commande = commande
        self.largeur, self.hauteur = largeur, hauteur
        self.marge = 12
        self.bind("<Button-1>", self._pointer)
        self.bind("<B1-Motion>", self._pointer)
        self._dessiner()

    def _pointer(self, event):
        piste = self.largeur - 2 * self.marge
        ratio = min(1.0, max(0.0, (event.x - self.marge) / piste))
        nouvelle = round(self.mini + ratio * (self.maxi - self.mini))
        if nouvelle != self.valeur:
            self.valeur = nouvelle
            self._dessiner()
            self.commande(nouvelle)
        else:
            self._dessiner()

    def _dessiner(self):
        self.delete("all")
        y = self.hauteur // 2
        x1, x2 = self.marge, self.largeur - self.marge
        ratio = (self.valeur - self.mini) / (self.maxi - self.mini)
        xk = x1 + ratio * (x2 - x1)
        self.create_line(x1, y, x2, y, fill="#26313D", width=6, capstyle=tk.ROUND)
        if xk > x1:
            self.create_line(x1, y, xk, y, fill=ACCENT, width=6, capstyle=tk.ROUND)
        self.create_oval(xk - 9, y - 9, xk + 9, y + 9, fill=TEXT, outline=ACCENT, width=2)


class Bouton(tk.Canvas):
    """Bouton plat, plein ou contour."""

    def __init__(self, parent, texte, commande, largeur=200, hauteur=44, plein=True):
        super().__init__(parent, width=largeur, height=hauteur, bg=PANEL,
                         highlightthickness=0, cursor="hand2")
        self.texte, self.commande = texte, commande
        self.largeur, self.hauteur, self.plein = largeur, hauteur, plein
        self.survol = False
        self.bind("<Button-1>", lambda e: self.commande())
        self.bind("<Enter>", self._entrer)
        self.bind("<Leave>", self._sortir)
        self._dessiner()

    def _entrer(self, _):
        self.survol = True
        self._dessiner()

    def _sortir(self, _):
        self.survol = False
        self._dessiner()

    def libelle(self, texte):
        self.texte = texte
        self._dessiner()

    def _dessiner(self):
        self.delete("all")
        if self.plein:
            fond = "#2AE9B8" if self.survol else ACCENT
            encre = "#06120E"
        else:
            fond = PANEL_HI if self.survol else PANEL
            encre = TEXT
        rect_arrondi(self, 1, 1, self.largeur - 1, self.hauteur - 1, 10,
                     fill=fond, outline=ACCENT if self.plein else BORDER)
        self.create_text(self.largeur / 2, self.hauteur / 2, text=self.texte,
                         fill=encre, font=("Segoe UI Semibold", 11))


# --------------------------------------------------------------------------
# Application
# --------------------------------------------------------------------------
class MdpLock(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MDP Lock")
        self.configure(bg=BG)
        self.resizable(False, False)
        self._icone_fenetre()

        self.longueur = 20
        self.options = {"maj": True, "min": True, "chiffres": True,
                        "symboles": True, "ambigus": False}
        self.mdp = ""
        self.anim_id = None
        self.compte_id = None
        self.restant = 0

        self._construire()
        self.bind("<Return>", lambda e: self.generer())
        self.bind("<space>", lambda e: self.generer())
        self.bind("<Control-c>", lambda e: self.copier())
        self.bind("<Escape>", lambda e: self.destroy())
        self.generer()
        self.eval("tk::PlaceWindow . center")

    # -- construction de l'interface ------------------------------------
    def _construire(self):
        cadre = tk.Frame(self, bg=BG, padx=26, pady=22)
        cadre.pack(fill="both", expand=True)

        self._entete(cadre)
        self._zone_mdp(cadre)
        self._zone_force(cadre)
        self._zone_reglages(cadre)
        self._zone_actions(cadre)

        tk.Label(cadre, text="Généré localement avec le module secrets — rien ne sort de ce PC",
                 bg=BG, fg="#4C5A68", font=("Segoe UI", 8)).pack(pady=(14, 0))

    def _entete(self, parent):
        ligne = tk.Frame(parent, bg=BG)
        ligne.pack(fill="x", pady=(0, 16))
        self._logo_entete(ligne)

        titres = tk.Frame(ligne, bg=BG)
        titres.pack(side="left")
        tk.Label(titres, text="MDP LOCK", bg=BG, fg=TEXT,
                 font=("Segoe UI Black", 17)).pack(anchor="w")
        tk.Label(titres, text="By KryzenDev", bg=BG, fg=ACCENT,
                 font=("Segoe UI Semibold", 9)).pack(anchor="w")
        tk.Label(titres, text="Générateur de mots de passe sécurisé", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w")

    def _logo_entete(self, parent):
        """Logo de l'en-tete : le PNG si present, sinon un cadenas dessine."""
        self.img_logo = charger_png(ASSETS / "logo_48.png")
        if self.img_logo is not None:
            tk.Label(parent, image=self.img_logo, bg=BG).pack(side="left", padx=(0, 12))
            return

        cadenas = tk.Canvas(parent, width=38, height=42, bg=BG, highlightthickness=0)
        cadenas.pack(side="left", padx=(0, 12))
        cadenas.create_arc(10, 4, 28, 24, start=0, extent=180, style=tk.ARC,
                           outline=ACCENT, width=3)
        rect_arrondi(cadenas, 5, 17, 33, 38, 5, fill=ACCENT, outline="")
        cadenas.create_oval(17, 24, 22, 29, fill="#06120E", outline="")
        cadenas.create_line(19.5, 27, 19.5, 32, fill="#06120E", width=2)

    def _icone_fenetre(self):
        """Icone de la barre des taches et du bandeau de titre."""
        ico = ASSETS / "icon.ico"
        try:
            if ico.exists():
                self.iconbitmap(default=str(ico))
                return
        except tk.TclError:
            pass
        self.img_icone = charger_png(ASSETS / "logo_64.png")
        if self.img_icone is not None:
            self.iconphoto(True, self.img_icone)

    def _panneau(self, parent, pady=(0, 12)):
        boite = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER,
                         highlightthickness=1, padx=16, pady=14)
        boite.pack(fill="x", pady=pady)
        return boite

    def _zone_mdp(self, parent):
        boite = self._panneau(parent)
        self.champ = tk.Entry(boite, font=("Consolas", 15), bg=PANEL, fg=ACCENT,
                              readonlybackground=PANEL, relief="flat", justify="center",
                              insertbackground=ACCENT, selectbackground=PANEL_HI,
                              selectforeground=TEXT, width=26)
        self.champ.pack(fill="x", pady=4)
        self.champ.configure(state="readonly")

    def _zone_force(self, parent):
        boite = self._panneau(parent)

        ligne = tk.Frame(boite, bg=PANEL)
        ligne.pack(fill="x")
        self.lbl_niveau = tk.Label(ligne, text="", bg=PANEL, fg=ACCENT,
                                   font=("Segoe UI Semibold", 11))
        self.lbl_niveau.pack(side="left")
        self.lbl_bits = tk.Label(ligne, text="", bg=PANEL, fg=MUTED, font=("Consolas", 9))
        self.lbl_bits.pack(side="right")

        self.jauge = tk.Canvas(boite, width=396, height=10, bg=PANEL, highlightthickness=0)
        self.jauge.pack(fill="x", pady=(9, 8))

        self.lbl_delai = tk.Label(boite, text="", bg=PANEL, fg=MUTED, font=("Segoe UI", 9))
        self.lbl_delai.pack(anchor="w")

    def _zone_reglages(self, parent):
        boite = self._panneau(parent)

        entete = tk.Frame(boite, bg=PANEL)
        entete.pack(fill="x")
        tk.Label(entete, text="Longueur", bg=PANEL, fg=TEXT,
                 font=("Segoe UI Semibold", 10)).pack(side="left")
        self.lbl_longueur = tk.Label(entete, text=str(self.longueur), bg=PANEL, fg=ACCENT,
                                     font=("Consolas", 13, "bold"))
        self.lbl_longueur.pack(side="right")

        self.curseur = Curseur(boite, 6, 64, self.longueur, self._changer_longueur,
                               largeur=396)
        self.curseur.pack(fill="x", pady=(2, 10))

        tk.Frame(boite, bg=BORDER, height=1).pack(fill="x", pady=(0, 10))

        self.interrupteurs = {}
        for cle, libelle in (
            ("min", "Minuscules   a-z"),
            ("maj", "Majuscules   A-Z"),
            ("chiffres", "Chiffres   0-9"),
            ("symboles", "Symboles   !@#$"),
            ("ambigus", "Exclure les caractères ambigus   Il1O0"),
        ):
            ligne = tk.Frame(boite, bg=PANEL)
            ligne.pack(fill="x", pady=3)
            tk.Label(ligne, text=libelle, bg=PANEL, fg=TEXT,
                     font=("Segoe UI", 10)).pack(side="left")
            inter = Interrupteur(ligne, self.options[cle],
                                 lambda v, c=cle: self._changer_option(c, v))
            inter.pack(side="right")
            self.interrupteurs[cle] = inter

    def _zone_actions(self, parent):
        ligne = tk.Frame(parent, bg=BG)
        ligne.pack(fill="x")
        self.btn_generer = Bouton(ligne, "Générer", self.generer, largeur=250, plein=True)
        self.btn_generer.configure(bg=BG)
        self.btn_generer.pack(side="left")
        self.btn_copier = Bouton(ligne, "Copier", self.copier, largeur=140, plein=False)
        self.btn_copier.configure(bg=BG)
        self.btn_copier.pack(side="right")

    # -- callbacks -------------------------------------------------------
    def _changer_longueur(self, valeur):
        self.longueur = valeur
        self.lbl_longueur.config(text=str(valeur))
        self.generer()

    def _changer_option(self, cle, valeur):
        ancienne = self.options[cle]
        self.options[cle] = valeur
        if not construire_alphabet(self.options["maj"], self.options["min"],
                                   self.options["chiffres"], self.options["symboles"],
                                   self.options["ambigus"]):
            self.options[cle] = ancienne  # au moins un jeu doit rester actif
            return False
        self.generer()
        return True

    def generer(self):
        groupes = construire_alphabet(self.options["maj"], self.options["min"],
                                      self.options["chiffres"], self.options["symboles"],
                                      self.options["ambigus"])
        self.mdp = generer(self.longueur, groupes)
        self._maj_force(len("".join(groupes)))
        self.btn_copier.libelle("Copier")
        if self.anim_id:
            self.after_cancel(self.anim_id)
            self.anim_id = None
        self._animer(0, "".join(groupes))

    def _animer(self, etape, alphabet):
        """Petit effet de dechiffrement au moment de la revelation."""
        if etape > len(self.mdp):
            self.anim_id = None
            return
        brouillage = "".join(secrets.choice(alphabet) for _ in range(len(self.mdp) - etape))
        self._afficher(self.mdp[:etape] + brouillage)
        delai = max(6, int(260 / max(1, len(self.mdp))))
        self.anim_id = self.after(delai, self._animer, etape + 1, alphabet)

    def _afficher(self, texte):
        self.champ.configure(state="normal")
        self.champ.delete(0, "end")
        self.champ.insert(0, texte)
        self.champ.configure(state="readonly")

    def _maj_force(self, taille_alphabet):
        bits = entropie(self.longueur, taille_alphabet)
        idx = niveau(bits)
        libelle, couleur = NIVEAUX[idx]

        self.lbl_niveau.config(text=libelle, fg=couleur)
        self.lbl_bits.config(text=f"{bits:.0f} bits  |  {taille_alphabet} caractères possibles")
        self.lbl_delai.config(text=f"Cassage hors-ligne estimé : {duree_cassage(bits)}"
                                   "   (10^12 essais/s)")

        self.jauge.delete("all")
        largeur = 396
        segment = (largeur - 4 * 6) / 5
        for i in range(5):
            x = i * (segment + 6)
            actif = i <= idx
            rect_arrondi(self.jauge, x, 1, x + segment, 9, 4,
                         fill=couleur if actif else "#26313D", outline="")

    def copier(self):
        if not self.mdp:
            return
        self.clipboard_clear()
        self.clipboard_append(self.mdp)
        self.update()
        self.restant = DELAI_PRESSE_PAPIERS
        if self.compte_id:
            self.after_cancel(self.compte_id)
        self._decompte()

    def _decompte(self):
        if self.restant <= 0:
            self._vider_presse_papiers()
            self.btn_copier.libelle("Copier")
            self.compte_id = None
            return
        self.btn_copier.libelle(f"Copié · {self.restant}s")
        self.restant -= 1
        self.compte_id = self.after(1000, self._decompte)

    def _vider_presse_papiers(self):
        """N'efface que si le presse-papiers contient encore notre mot de passe."""
        try:
            if self.clipboard_get() == self.mdp:
                self.clipboard_clear()
                self.clipboard_append("")
                self.update()
        except tk.TclError:
            pass


if __name__ == "__main__":
    MdpLock().mainloop()
