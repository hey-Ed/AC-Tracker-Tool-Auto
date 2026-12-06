"""
Moteur de reconnaissance des prises d'insectes — AC City Folk (version japonaise)
=================================================================================

Principe (sans OCR) :
  1. Trouver la bulle de capture grâce à sa bordure jaune.
  2. Recadrer l'intérieur de la bulle et le ramener à une taille fixe.
  3. Isoler le texte : pixels nettement plus sombres que le fond local.
     -> on obtient une "empreinte" du texte, insensible au décor derrière la bulle.
  4. Comparer cette empreinte à celles de référence (une ou plusieurs par
     message connu), avec une petite tolérance de décalage.

Les références sont de simples fichiers PNG dans le dossier `references/`,
nommés "<étiquette>__<n'importe quoi>.png". Une étiquette qui commence par
"_" désigne un message à ignorer (hache cassée, piqûre, inventaire plein...).
"""

import json
from pathlib import Path

import cv2
import numpy as np

DETECT_WIDTH = 480
FP_W, FP_H = 640, 200          # taille normalisée de l'empreinte
SHIFT_X, SHIFT_Y = 16, 10      # tolérance de décalage (pixels d'empreinte)
HUE_MIN, HUE_MAX, SAT_MIN, VAL_MIN = 15, 30, 165, 150   # teinte OpenCV (0-180), saturation et luminosité (0-255)

# Seuils de décision
ACCEPT_SCORE = 0.88            # ressemblance minimale avec la meilleure référence
ACCEPT_MARGIN = 0.06           # écart minimal avec la meilleure référence d'un AUTRE message
LOW_SCORE, LOW_MARGIN = 0.80, 0.18
MIN_INK = 0.01                 # en dessous : bulle vide


# ─── Détection de la bulle ─────────────────────────────────────────────────
def yellow_mask(small):
    """Pixels de la couleur de la bordure : jaune doré saturé. En teinte/saturation plutôt
    qu'en RGB strict, pour tolérer les différences de carte de capture et de réglages
    (de (207,175,0) à (246,196,71) selon les runners)."""
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    return ((h >= HUE_MIN) & (h <= HUE_MAX) & (s >= SAT_MIN) & (v >= VAL_MIN)).astype(np.uint8)


def _check_box(x, y, w, h, area, W):
    if w < W * 0.15 or h < 8 or not (1.8 <= w / max(h, 1) <= 6.0):
        return False
    if area > w * h * 0.6:
        return False  # bloc plein (toit, chemin, case de tracker surlignée...) et pas un contour
    return True


def find_bubble(small):
    mask = yellow_mask(small)
    if mask.sum() < 150:
        return None
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    H, W = mask.shape
    # On teste les plus grandes zones jaunes une par une : la plus grande n'est pas
    # forcément la bulle (tracker surligné en jaune dans un layout, par exemple).
    order = sorted(range(1, n), key=lambda i: stats[i, cv2.CC_STAT_AREA], reverse=True)[:4]
    for i in order:
        x, y, w, h, area = stats[i]
        if area < 150:
            continue
        comp = (labels[y:y + h, x:x + w] == i).astype(np.uint8)
        # L'intérieur de la bulle = le plus grand "trou" de l'anneau jaune. Ce qui touche
        # la bordure de l'extérieur (poires, pièces, chemin de terre...) ne le modifie pas.
        cnts, hier = cv2.findContours(comp, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        if hier is not None:
            holes = [cv2.boundingRect(c) for c, hh in zip(cnts, hier[0]) if hh[3] != -1]
            holes = [hb for hb in holes if hb[2] >= W * 0.15 and 1.8 <= hb[2] / max(hb[3], 1) <= 6.0]
            if holes:
                hx, hy, hw, hh_ = max(holes, key=lambda hb: hb[2] * hb[3])
                return int(x + hx), int(y + hy), int(hw), int(hh_)
        # Anneau coupé (chrono, curseur... par-dessus la bordure) : on rogne ce qui dépasse
        if not _check_box(x, y, w, h, area, W):
            continue
        rows, cols = comp.sum(axis=1), comp.sum(axis=0)
        r_ok = np.where(rows >= rows.max() * 0.25)[0]
        c_ok = np.where(cols >= cols.max() * 0.25)[0]
        inner = comp[h // 4: 3 * h // 4, w // 4: 3 * w // 4]
        if inner.size and inner.mean() > 0.15:
            continue
        ox, oy = x + c_ok[0], y + r_ok[0]
        ow, oh = c_ok[-1] - c_ok[0] + 1, r_ok[-1] - r_ok[0] + 1
        # Contour extérieur -> intérieur estimé (épaisseur moyenne de la bordure),
        # pour cadrer comme quand l'anneau est complet.
        return int(ox + ow * 0.033), int(oy + oh * 0.043), int(ow * 0.938), int(oh * 0.914)
    return None


def locate_bubble(frame):
    """Retourne la boîte de la bulle en pixels de l'image complète, ou None."""
    Hf, Wf = frame.shape[:2]
    scale = DETECT_WIDTH / Wf
    small = cv2.resize(frame, (DETECT_WIDTH, int(Hf * scale)), interpolation=cv2.INTER_LINEAR)
    box = find_bubble(small)
    if not box:
        return None
    return tuple(int(v / scale) for v in box)


# ─── Empreinte du texte ────────────────────────────────────────────────────
def fingerprint(frame, box):
    """Empreinte normalisée (float32, FP_H x FP_W, valeurs 0..1) + quantité d'encre."""
    x, y, w, h = box
    inner = frame[y + int(h * 0.06): y + int(h * 0.94), x + int(w * 0.04): x + int(w * 0.96)]
    if inner.size == 0:
        return None, 0.0
    g = cv2.cvtColor(cv2.resize(inner, (FP_W, FP_H), interpolation=cv2.INTER_AREA),
                     cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.medianBlur(g.astype(np.uint8), 43).astype(np.float32)
    ink = np.clip((bg - g - 18.0) / 40.0, 0.0, 1.0)
    ink_amount = float((ink > 0.5).mean())
    fp = cv2.GaussianBlur(ink, (0, 0), 1.0)
    return fp, ink_amount


def quick_ink(frame, box):
    """Quantité de texte approximative, très rapide (pour suivre l'écriture image par image)."""
    x, y, w, h = box
    inner = frame[y + int(h * 0.06): y + int(h * 0.94), x + int(w * 0.04): x + int(w * 0.96)]
    if inner.size == 0:
        return 0.0
    g = cv2.cvtColor(cv2.resize(inner, (320, 100), interpolation=cv2.INTER_LINEAR), cv2.COLOR_BGR2GRAY)
    return float((g.astype(np.int16) < np.median(g) - 60).mean())


def similarity(fp_a, fp_b):
    """Ressemblance (-1..1) entre deux empreintes, avec tolérance de décalage."""
    tpl = fp_a[SHIFT_Y:FP_H - SHIFT_Y, SHIFT_X:FP_W - SHIFT_X]
    if tpl.std() < 1e-4 or fp_b.std() < 1e-4:
        return 0.0
    res = cv2.matchTemplate(fp_b, tpl, cv2.TM_CCOEFF_NORMED)
    return float(res.max())


def similarity_small(fp_a, fp_b):
    """Comme similarity(), sur des empreintes à demi-résolution (tri rapide)."""
    sx, sy = SHIFT_X // 2, SHIFT_Y // 2
    h, w = fp_a.shape
    tpl = fp_a[sy:h - sy, sx:w - sx]
    if tpl.std() < 1e-4 or fp_b.std() < 1e-4:
        return 0.0
    return float(cv2.matchTemplate(fp_b, tpl, cv2.TM_CCOEFF_NORMED).max())


# ─── Bibliothèque de références ───────────────────────────────────────────
class ReferenceLibrary:
    """Charge les empreintes de tous les packs trouvés.

    Un pack = un dossier contenant pack.json (jeu, catégorie, langue...) et un
    sous-dossier references/ d'images "<étiquette>__<n'importe quoi>.png".
    En interne, chaque étiquette est préfixée par l'identifiant du pack
    ("city-folk_ja_bugs::Moth") pour que deux jeux puissent avoir le même nom.
    """

    def __init__(self, packs_dirs):
        if isinstance(packs_dirs, (str, Path)):
            packs_dirs = [packs_dirs]
        self.packs_dirs = [Path(d) for d in packs_dirs]
        self.items = []  # (clé "pack::étiquette", empreinte, empreinte demi-résolution)
        self.packs = {}  # identifiant -> contenu de pack.json
        self.reload()

    def reload(self):
        self.items, self.packs = [], {}
        for root in self.packs_dirs:
            if not root.exists():
                continue
            for pack_dir in sorted(p for p in root.iterdir() if p.is_dir()):
                if pack_dir.name in self.packs:
                    continue  # même pack présent à deux endroits : on ne le charge qu'une fois
                meta_file = pack_dir / "pack.json"
                try:
                    meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
                except Exception:
                    meta = {}
                self.packs[pack_dir.name] = meta
                for p in sorted((pack_dir / "references").glob("*.png")):
                    label = p.stem.split("__")[0]
                    # np.fromfile + imdecode : cv2.imread ne gère pas tous les noms sous Windows
                    img = cv2.imdecode(np.fromfile(str(p), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
                    if img is None:
                        continue
                    ref = img.astype(np.float32) / 255.0
                    small = cv2.resize(ref, (FP_W // 2, FP_H // 2), interpolation=cv2.INTER_AREA)
                    self.items.append((f"{pack_dir.name}::{label}", ref, small))

    @staticmethod
    def save(folder, label, fp, tag):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        ok, buf = cv2.imencode(".png", np.clip(fp * 255, 0, 255).astype(np.uint8))
        buf.tofile(str(folder / f"{label}__{tag}.png"))

    def classify(self, fp, exclude_tag=None):
        """Retourne (label, score, marge, 2e_label). label=None si rien de sûr."""
        # 1) tri rapide à demi-résolution, 2) calcul précis sur les meilleurs candidats seulement
        small = cv2.resize(fp, (FP_W // 2, FP_H // 2), interpolation=cv2.INTER_AREA)
        coarse = []
        for idx, (label, ref, ref_small) in enumerate(self.items):
            coarse.append((similarity_small(small, ref_small), idx))
        coarse.sort(reverse=True)
        top = []
        for _, idx in coarse:
            if self.items[idx][0] not in top:
                top.append(self.items[idx][0])
            if len(top) >= 6:
                break
        best = {}
        for label, ref, _ in self.items:
            if label in top:
                v = similarity(fp, ref)
                if v > best.get(label, -1):
                    best[label] = v
        if not best:
            return None, 0.0, 0.0, None
        ranked = sorted(best.items(), key=lambda kv: kv[1], reverse=True)
        (l1, s1) = ranked[0]
        (l2, s2) = ranked[1] if len(ranked) > 1 else (None, 0.0)
        return l1, s1, s1 - s2, l2


def split_key(key):
    """"city-folk_ja_bugs::Moth" -> ("city-folk_ja_bugs", "Moth")"""
    if key and "::" in key:
        pack, label = key.split("::", 1)
        return pack, label
    return "", key or ""


def decide(label, score, margin):
    """Décision finale : nom de l'insecte à cocher, ou None."""
    if label is None or split_key(label)[1].startswith("_"):
        return None
    if score >= ACCEPT_SCORE and margin >= ACCEPT_MARGIN:
        return label
    # Bulle partiellement masquée (chrono, curseur...) : ressemblance un peu plus basse,
    # acceptée seulement si elle se détache très nettement de tous les autres messages.
    if score >= LOW_SCORE and margin >= LOW_MARGIN:
        return label
    return None
