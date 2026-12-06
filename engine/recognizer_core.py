"""Suivi des bulles image par image et décision de prise (indépendant de la source vidéo)."""

import queue
import threading
from datetime import datetime
from pathlib import Path

import cv2

from .bug_engine import MIN_INK, decide, fingerprint, locate_bubble, quick_ink, split_key

GAP_TOLERANCE = 6       # images sans bulle avant de clore l'épisode
PAGE_DROP = 0.4         # texte effacé = nouvelle page
STABLE_FRAMES = 6       # texte inchangé pendant N images = page terminée
SHRINK = 0.97           # bulle plus petite que 97 % de sa taille max = animation de fermeture


def fmt(t):
    t = int(t)
    return f"{t // 3600:02d}:{(t % 3600) // 60:02d}:{t % 60:02d}"


class Recognizer:
    def __init__(self, library, on_catch=None, on_log=None, debug_dir=None):
        self.lib = library
        self.on_catch = on_catch or (lambda name, score: None)
        self.on_log = on_log or (lambda line: None)
        self.session = None
        if debug_dir:
            self.session = Path(debug_dir) / datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            self.session.mkdir(parents=True, exist_ok=True)
        self.caught = set()
        self.in_ep, self.missing, self.ep_n, self.ep_max_w = False, 0, 0, 0
        self.page = None
        self.ep_caught = {}  # épisode -> insectes déjà cochés dans cet épisode
        # La comparaison aux références (~0,1 s) tourne dans un fil séparé :
        # le suivi image par image n'est jamais bloqué.
        self.jobs = queue.Queue()
        threading.Thread(target=self._classifier, daemon=True).start()

    # ── analyse d'une page de texte terminée ──
    def _analyse(self, when):
        pg = self.page
        self.jobs.put((pg["frame"], pg["box"], when, self.ep_n))

    def _classifier(self):
        while True:
            frame, box, when, ep = self.jobs.get()
            try:
                fp, _ = fingerprint(frame, box)
                label, score, margin, second = self.lib.classify(fp)
                result = decide(label, score, margin)
                self.on_log(f"[{fmt(when)}] ep{ep:03d} meilleur={label} {score:.2f} marge={margin:.2f} (2e: {second})")
                if self.session:
                    shown = split_key(label)[1] if label else "vide"
                    name = f"ep{ep:03d}_{fmt(when).replace(':', '')}_{shown}_{score:.2f}.jpg"
                    ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    buf.tofile(str(self.session / name))
                done = self.ep_caught.setdefault(ep, set())
                if result and result not in done:
                    done.add(result)
                    self.caught.add(result)
                    self.on_catch(result, score)
            except Exception:
                pass

    def _close_page(self, when):
        if self.page and not self.page["done"] and self.page["ink"] >= MIN_INK:
            self._analyse(when)
            self.page["done"] = True

    # ── à appeler pour chaque image ──
    def process(self, frame, when):
        box = locate_bubble(frame)
        if box:
            self.missing = 0
            if not self.in_ep:
                self.in_ep, self.ep_n, self.page = True, self.ep_n + 1, None
                self.ep_max_w = 0
            self.ep_max_w = max(self.ep_max_w, box[2])
            if box[2] < self.ep_max_w * SHRINK:
                self._close_page(when)
                return box
            ink = quick_ink(frame, box)
            pg = self.page
            if pg and pg["ink"] >= MIN_INK and ink < pg["ink"] * PAGE_DROP:
                self._close_page(when)
                self.page = pg = None
            if pg is None:
                self.page = pg = {"ink": 0.0, "frame": None, "box": None, "stable": 0, "done": False}
            if ink > pg["ink"] * 1.01:
                pg.update(ink=ink, frame=frame.copy(), box=box, stable=0, done=False)
            else:
                pg["stable"] += 1
                if not pg["done"] and pg["ink"] >= MIN_INK and pg["stable"] >= STABLE_FRAMES:
                    self._analyse(when)
                    pg["done"] = True
        elif self.in_ep:
            self.missing += 1
            if self.missing > GAP_TOLERANCE:
                self._close_page(when)
                self.in_ep, self.page = False, None
        return box
