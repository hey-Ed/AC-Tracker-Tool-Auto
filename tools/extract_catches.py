"""
Extract Catches — AC City Folk
==============================
Parcourt un enregistrement de run et sauvegarde uniquement les images où la
bulle de capture (bordure jaune) est affichée. Résultat : un dossier + un zip
léger, à envoyer à Claude pour construire les empreintes de référence.

Utilisation : glisser la vidéo sur "Extraire les captures.bat".
"""

import shutil
import sys
import time
from pathlib import Path

import cv2
import numpy as np

# Largeur utilisée pour la détection (rapide). Les images sauvegardées
# restent en pleine résolution.
DETECT_WIDTH = 480

# Couleur de la bordure jaune, mesurée sur une capture : R~207, G~175, B~0.
# Tolérance volontairement un peu large (correcteur de couleur, carte différente).
R_MIN, G_MIN, G_MAX, B_MAX = 170, 140, 210, 70

GAP_TOLERANCE = 6        # images sans bulle tolérées avant de clore un épisode
MIN_INK = 0.01           # part minimale de pixels de texte pour qu'une bulle compte comme écrite
PAGE_DROP = 0.4          # le texte d'une page est effacé quand l'encre retombe sous 40 % du max
MAX_SAVES_PER_EPISODE = 12
JPEG_QUALITY = 92


def find_bubble(small):
    """Cherche la bulle de capture dans l'image réduite.
    Retourne (x, y, w, h) en coordonnées de l'image réduite, ou None."""
    b, g, r = small[:, :, 0].astype(np.int16), small[:, :, 1].astype(np.int16), small[:, :, 2].astype(np.int16)
    mask = ((r > R_MIN) & (g > G_MIN) & (g < G_MAX) & (b < B_MAX) & (r - b > 130)).astype(np.uint8)
    if mask.sum() < 150:
        return None
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None
    i = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    x, y, w, h, area = stats[i]
    H, W = mask.shape
    # La bulle est large, plutôt plate, et c'est un contour (intérieur pas jaune).
    if w < W * 0.15 or h < 8 or not (1.8 <= w / max(h, 1) <= 6.0):
        return None
    if area > w * h * 0.6:
        return None  # bloc plein (toit, chemin...) et pas un contour
    inner = mask[y + h // 4: y + 3 * h // 4, x + w // 4: x + 3 * w // 4]
    if inner.size and inner.mean() > 0.15:
        return None
    return int(x), int(y), int(w), int(h)


def text_ink(frame, box, scale):
    """Part de pixels sombres (le texte) à l'intérieur de la bulle, en pleine résolution.
    Bulle vide ou en train de s'ouvrir : ~0. Bulle écrite : quelques %."""
    x, y, w, h = [int(v / scale) for v in box]
    inner = frame[y + int(h * 0.15): y + int(h * 0.85), x + int(w * 0.12): x + int(w * 0.88)]
    if inner.size == 0:
        return 0.0
    g = cv2.cvtColor(inner, cv2.COLOR_BGR2GRAY).astype(np.int16)
    return float((g < np.median(g) - 60).mean())


def fmt_time(seconds):
    s = int(seconds)
    return f"{s // 3600:02d}h{(s % 3600) // 60:02d}m{s % 60:02d}s"


def main():
    if len(sys.argv) < 2:
        print("Glisse une vidéo sur le fichier .bat (ou passe son chemin en argument).")
        return
    video = Path(sys.argv[1])
    if not video.exists():
        print(f"Fichier introuvable : {video}")
        return

    # Décodage par la carte graphique si possible (plus rapide), sinon processeur.
    try:
        cap = cv2.VideoCapture(str(video), cv2.CAP_FFMPEG,
                               [cv2.CAP_PROP_HW_ACCELERATION, cv2.VIDEO_ACCELERATION_ANY])
    except Exception:
        cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        print("Impossible d'ouvrir la vidéo.")
        return
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 0

    out_dir = video.parent / f"captures_{video.stem}"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()

    print(f"Vidéo : {video.name}  ({fps:.2f} fps, {total} images)")
    print(f"Sortie : {out_dir}\n")

    episode = 0
    in_episode = False
    missing = 0
    saves = 0
    page_ink = 0.0
    page_frame = None
    page_time = 0.0
    frame_idx = 0
    t0 = time.time()
    log_lines = []

    def save_page():
        nonlocal saves, page_ink, page_frame
        if page_frame is not None and page_ink >= MIN_INK and saves < MAX_SAVES_PER_EPISODE:
            saves += 1
            name = f"ep{episode:03d}_{fmt_time(page_time)}_{saves:02d}.jpg"
            cv2.imwrite(str(out_dir / name), page_frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
        page_ink = 0.0
        page_frame = None

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame_idx += 1
        Hf, Wf = frame.shape[:2]
        scale = DETECT_WIDTH / Wf
        small = cv2.resize(frame, (DETECT_WIDTH, int(Hf * scale)), interpolation=cv2.INTER_AREA)
        box = find_bubble(small)

        if box:
            missing = 0
            if not in_episode:
                in_episode = True
                episode += 1
                saves = 0
                page_ink = 0.0
                page_frame = None
                log_lines.append(f"Episode {episode:03d} : {fmt_time(frame_idx / fps)}")
            ink = text_ink(frame, box, scale)
            if page_ink >= MIN_INK and ink < page_ink * PAGE_DROP:
                save_page()  # le texte a été effacé : la page précédente est complète
            if ink > page_ink:
                # Le texte s'écrit progressivement : on garde l'image la plus "remplie".
                page_ink = ink
                page_frame = frame.copy()
                page_time = frame_idx / fps
        elif in_episode:
            missing += 1
            if missing > GAP_TOLERANCE:
                save_page()
                in_episode = False

        if frame_idx % 3000 == 0:
            el = time.time() - t0
            speed = frame_idx / max(el, 1e-6)
            pct = f"{100 * frame_idx / total:5.1f}%" if total else ""
            eta = f", reste ~{(total - frame_idx) / speed / 60:.0f} min" if total else ""
            print(f"  {pct}  position {fmt_time(frame_idx / fps)}  |  {episode} bulles trouvées  ({speed:.0f} img/s{eta})")

    if in_episode:
        save_page()
    cap.release()
    (out_dir / "episodes.txt").write_text("\n".join(log_lines), encoding="utf-8")

    n_imgs = len(list(out_dir.glob("*.jpg")))
    print(f"\nTerminé : {episode} bulles, {n_imgs} images sauvegardées.")
    zip_path = shutil.make_archive(str(out_dir), "zip", out_dir)
    size_mb = Path(zip_path).stat().st_size / 1e6
    print(f"Zip créé : {zip_path}  ({size_mb:.0f} Mo)")


if __name__ == "__main__":
    main()
