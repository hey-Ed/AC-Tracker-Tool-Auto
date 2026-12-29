"""
AC Bug Tracker — partie commune aux deux versions
=================================================
Lecture de la caméra virtuelle d'OBS, reconnaissance des prises, réglages,
et API appelée par les pages (fenêtre Paramètres, tracker).
Les prises sont diffusées sur ws://localhost:8765 : le tracker (fenêtre de la
version classique, ou source Navigateur OBS) les reçoit et coche la case.
"""

import base64
import os
import json
import logging
import sys
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

import cv2

from engine.broadcast import Broadcaster
from engine.bug_engine import ReferenceLibrary
from engine.recognizer_core import Recognizer

# Ressources (dans l'exe) vs dossier modifiable (à côté de l'exe)
if getattr(sys, "frozen", False):
    RES = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    HOME = Path(sys.executable).parent
else:
    RES = HOME = Path(__file__).parent


def _unblock_downloaded_files(folder):
    """Fichiers téléchargés depuis Internet : Windows leur ajoute une marque
    ("Zone.Identifier") et .NET refuse alors de charger les DLL de la fenêtre
    (erreur "Failed to resolve Python.Runtime.Loader.Initialize").
    On retire cette marque avant de charger quoi que ce soit."""
    if sys.platform != "win32":
        return
    for path in Path(folder).rglob("*"):
        if path.suffix.lower() in (".dll", ".exe", ".pyd"):
            try:
                os.remove(str(path) + ":Zone.Identifier")
            except OSError:
                pass


if getattr(sys, "frozen", False):
    _unblock_downloaded_files(RES)

SETTINGS = HOME / "settings.json"
DEBUG_DIR = HOME / "debug"
REF_DIR = RES / "references"
# Le tracker est copié à côté de l'exe (plus facile à sélectionner dans OBS) ; sinon celui des ressources
TRACKER_DIR = HOME / "tracker" if (HOME / "tracker" / "index.html").exists() else RES / "tracker"

logging.basicConfig(filename=str(HOME / "app.log"), level=logging.INFO, encoding="utf-8",
                    format="%(asctime)s %(message)s")
log = logging.getLogger("app")


def _log_uncaught(exc_type, exc, tb):
    log.error("Erreur non gérée", exc_info=(exc_type, exc, tb))


sys.excepthook = _log_uncaught
threading.excepthook = lambda a: log.error("Erreur dans un fil", exc_info=(a.exc_type, a.exc_value, a.exc_traceback))
try:
    import faulthandler
    _fh = open(HOME / "crash.log", "a", encoding="utf-8")
    faulthandler.enable(_fh)
except Exception:
    pass

CAPTURE_W, CAPTURE_H = 2560, 1440


def load_settings():
    try:
        return json.loads(SETTINGS.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_settings(data):
    SETTINGS.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def sheet_call(url, params, timeout=20):
    """Appel du script Google Sheets (Web app). Renvoie sa réponse JSON, ou une erreur."""
    try:
        full = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
        req = urllib.request.Request(full, headers={"User-Agent": "AC-Bug-Tracker"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode("utf-8", "replace")
        try:
            return json.loads(body)
        except ValueError:
            # Page HTML au lieu de JSON : déploiement non public ou adresse incorrecte
            return {"ok": False, "reason": "not_a_web_app"}
    except Exception as e:
        return {"ok": False, "reason": "network", "detail": str(e)[:200]}


def send_to_sheet(url, name):
    for attempt in range(2):
        res = sheet_call(url, {"name": name})
        log.info("Google Sheet : %s -> %s", name, res)
        if res.get("ok") or res.get("reason") in ("setup_not_validated", "unknown_bug", "not_a_web_app"):
            return
        time.sleep(2)


_sheet_threads = set()


def start_sheet_send(url, name):
    """Envoie la prise à la feuille en arrière-plan (sans bloquer la reconnaissance)."""
    t = threading.Thread(target=send_to_sheet, args=(url, name), daemon=True)
    _sheet_threads.add(t)
    t.start()


def wait_sheet_sends(timeout=20):
    """À la fermeture : laisse finir les envois en cours (sinon la dernière prise serait perdue)."""
    end = time.time() + timeout
    for t in list(_sheet_threads):
        t.join(max(0, end - time.time()))
        if t.is_alive():
            log.warning("Google Sheet : envoi encore en cours à la fermeture")


def list_cameras():
    try:
        from pygrabber.dshow_graph import FilterGraph
        return FilterGraph().get_input_devices()
    except Exception:
        log.exception("liste des caméras")
        return []


# ─── Lecture caméra + reconnaissance en arrière-plan ───────────────────────
class Pipeline:
    def __init__(self, on_catch):
        self.on_catch = on_catch
        self.lib = ReferenceLibrary(REF_DIR)
        log.info("%d références chargées depuis %s", len(self.lib.items), REF_DIR)
        self.cap = None
        self.cam_index = None
        self.latest = None          # (frame, seq)
        self.seq = 0
        self.lock = threading.Lock()
        self.running = False
        self.recognize = False
        self.last_box = None
        self.fps = 0.0
        self.recognizer = None

    def open(self, index):
        self.close()
        cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAPTURE_W)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAPTURE_H)
        if not cap.isOpened():
            log.info("caméra %s : ouverture impossible", index)
            return False
        self.cap, self.cam_index, self.running = cap, index, True
        threading.Thread(target=self._reader, daemon=True).start()
        threading.Thread(target=self._worker, daemon=True).start()
        log.info("caméra %s ouverte", index)
        return True

    def close(self):
        self.running = False
        time.sleep(0.15)
        if self.cap is not None:
            self.cap.release()
        self.cap, self.latest = None, None

    def start_recognition(self):
        if self.recognizer is not None:
            self.recognize = True
            return
        self.recognizer = Recognizer(self.lib, on_catch=self.on_catch,
                                     on_log=lambda l: log.info(l), debug_dir=DEBUG_DIR)
        self.recognize = True

    def _reader(self):
        cap = self.cap
        while self.running and cap is self.cap:
            ok, frame = cap.read()
            if ok:
                with self.lock:
                    self.seq += 1
                    self.latest = (frame, self.seq)
            else:
                time.sleep(0.01)

    def _worker(self):
        last_seq, t0, n = 0, time.time(), 0
        while self.running:
            with self.lock:
                item = self.latest
            if item is None or item[1] == last_seq:
                time.sleep(0.003)
                continue
            frame, last_seq = item
            try:
                if self.recognize and self.recognizer:
                    self.last_box = self.recognizer.process(frame, time.time())
                else:
                    from engine.bug_engine import locate_bubble
                    self.last_box = locate_bubble(frame)
            except Exception:
                log.exception("analyse d'image")
            n += 1
            if time.time() - t0 >= 1.0:
                self.fps, n, t0 = n / (time.time() - t0), 0, time.time()

    def preview(self):
        with self.lock:
            item = self.latest
        if item is None:
            return None
        frame = item[0]
        h, w = frame.shape[:2]
        pv = cv2.resize(frame, (480, int(h * 480 / w)))
        box = self.last_box
        if box:
            k = 480 / w
            x, y, bw, bh = (int(v * k) for v in box)
            cv2.rectangle(pv, (x, y), (x + bw, y + bh), (0, 200, 0), 2)
        ok, buf = cv2.imencode(".jpg", pv, [cv2.IMWRITE_JPEG_QUALITY, 70])
        return {"img": "data:image/jpeg;base64," + base64.b64encode(buf).decode(),
                "size": f"{w}x{h}", "bubble": bool(box)}


# ─── API appelée depuis la page (JavaScript) ───────────────────────────────
class Api:
    # IMPORTANT : pywebview explore tous les attributs publics de cet objet pour les
    # exposer au JavaScript (y compris la fenêtre elle-même et la caméra), ce qui
    # bloquait le démarrage. Tous les attributs internes commencent donc par "_".
    def __init__(self, mode):
        self._mode = mode          # "classic" (fenêtre du tracker) ou "obs" (arrière-plan)
        self._window = None        # fenêtre Paramètres
        self._pipeline = Pipeline(on_catch=self._on_catch)
        self._ws = Broadcaster(on_message=self._on_tracker_message)  # un tracker ouvert dans OBS reçoit aussi les prises

    def _on_tracker_message(self, msg):
        """Case cochée à la main dans le tracker : on la reporte aussi sur la Google Sheet."""
        if msg.get("type") != "manual_check" or not isinstance(msg.get("name"), str):
            return
        url = load_settings().get("sheet_url")
        if url:
            log.info("Coche manuelle : %s", msg["name"])
            start_sheet_send(url, msg["name"][:60])

    def _on_catch(self, name, score):
        log.info("PRISE : %s (%.2f)", name, score)
        self._ws.send({"type": "creature_caught", "name": name, "game": "cf", "category": "bugs"})
        url = load_settings().get("sheet_url")
        if url:
            start_sheet_send(url, name)

    def list_cameras(self):
        return [{"index": i, "name": n} for i, n in enumerate(list_cameras())]

    def get_settings(self):
        return load_settings()

    def preview_camera(self, index):
        """Ouvre une caméra pour l'aperçu de configuration (sans reconnaissance)."""
        self._pipeline.recognize = False
        return self._pipeline.open(int(index))

    def get_preview(self):
        return self._pipeline.preview()

    def save_camera(self, index, name):
        s = load_settings()
        s.update({"camera_index": int(index), "camera_name": name})
        save_settings(s)
        return self.start()

    # ── Google Sheet (facultatif) ──
    def get_sheet_url(self):
        return load_settings().get("sheet_url", "")

    def set_sheet_url(self, url):
        url = (url or "").strip()
        s = load_settings()
        if url:
            s["sheet_url"] = url
        else:
            s.pop("sheet_url", None)
        save_settings(s)
        return url

    def test_sheet(self, url):
        """Demande au script de la feuille s'il est joignable et configuré."""
        url = (url or "").strip()
        if not url.startswith("https://script.google.com/"):
            return {"ok": False, "reason": "bad_url"}
        return sheet_call(url, {"ping": "1"})

    def start(self):
        """Démarre la reconnaissance avec la caméra enregistrée."""
        s = load_settings()
        if "camera_index" not in s:
            return {"ok": False, "reason": "no_camera"}
        index = s["camera_index"]
        # Si l'ordre des caméras a changé, on la retrouve par son nom
        names = list_cameras()
        if s.get("camera_name") in names:
            index = names.index(s["camera_name"])
        if self._pipeline.cam_index != index or not self._pipeline.running:
            if not self._pipeline.open(index):
                return {"ok": False, "reason": "open_failed"}
        self._pipeline.start_recognition()
        return {"ok": True}

    def get_status(self):
        p = self._pipeline
        caught = len(p.recognizer.caught) if p.recognizer else 0
        return {"running": bool(p.running and p.recognize), "fps": round(p.fps), "mode": self._mode,
                "has_frames": p.latest is not None, "caught": caught,
                "camera": load_settings().get("camera_name", "")}

    # ── fenêtre Paramètres ──
    def get_mode(self):
        return self._mode

    def open_settings(self):
        if self._window:
            self._window.show()
            self._window.evaluate_js("window.openSetup && window.openSetup()")

    def hide_settings(self):
        if self._window:
            self._window.hide()
        self.start()

    def tracker_path(self):
        return str(TRACKER_DIR / "index.html")

    def get_autostart(self):
        return autostart_get()

    def set_autostart(self, enabled):
        autostart_set(bool(enabled))
        return autostart_get()


# ─── Lancement avec Windows (clé "Run" de l'utilisateur) ───────────────────
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "AC Bug Tracker"


def _launch_command():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    pyw = Path(sys.executable).with_name("pythonw.exe")
    return f'"{pyw if pyw.exists() else sys.executable}" "{Path(__file__).resolve()}"'


def autostart_get():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, RUN_NAME)
            return True
    except Exception:
        return False


def autostart_set(enabled):
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            if enabled:
                winreg.SetValueEx(k, RUN_NAME, 0, winreg.REG_SZ, _launch_command())
            else:
                try:
                    winreg.DeleteValue(k, RUN_NAME)
                except FileNotFoundError:
                    pass
    except Exception:
        log.exception("lancement avec Windows")


def already_running():
    """Une autre instance occupe déjà le port du tracker ?"""
    import socket
    with socket.socket() as sk:
        sk.settimeout(0.3)
        return sk.connect_ex(("127.0.0.1", 8765)) == 0


