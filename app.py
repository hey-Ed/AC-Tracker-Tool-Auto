"""
AC Bug Tracker — application unique
===================================
Tourne en arrière-plan (icône près de l'horloge Windows), lit la caméra
virtuelle d'OBS, reconnaît les prises d'insectes et les envoie au tracker
affiché dans une source Navigateur d'OBS (ws://localhost:8765).
Au premier lancement, la fenêtre Paramètres s'ouvre pour choisir la caméra.
"""

import base64
import json
import logging
import sys
import threading
import time
from pathlib import Path

import cv2

from engine.broadcast import Broadcaster
from engine.bug_engine import ReferenceLibrary, split_key
from engine.recognizer_core import Recognizer

# Ressources (dans l'exe) vs dossier modifiable (à côté de l'exe)
if getattr(sys, "frozen", False):
    RES = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    HOME = Path(sys.executable).parent
else:
    RES = HOME = Path(__file__).parent

SETTINGS = HOME / "settings.json"
DEBUG_DIR = HOME / "debug"
# Packs fournis avec l'application + packs ajoutés par l'utilisateur à côté de l'exe
PACKS_DIRS = [HOME / "packs", RES / "packs"]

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
        self.lib = ReferenceLibrary(PACKS_DIRS)
        log.info("%d références chargées, packs : %s", len(self.lib.items), ", ".join(self.lib.packs) or "aucun")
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
    def __init__(self):
        self._window = None
        self._pipeline = Pipeline(on_catch=self._on_catch)
        self._ws = Broadcaster()  # un tracker ouvert dans OBS reçoit aussi les prises

    def _on_catch(self, key, score):
        pack, name = split_key(key)
        meta = self._pipeline.lib.packs.get(pack, {})
        log.info("PRISE : %s (%.2f) [%s]", name, score, pack)
        self._ws.send({"type": "creature_caught", "name": name,
                       "game": meta.get("game", ""), "category": meta.get("category", "")})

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
        save_settings({"camera_index": int(index), "camera_name": name})
        return self.start()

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
        return {"running": bool(p.running and p.recognize), "fps": round(p.fps),
                "has_frames": p.latest is not None, "caught": caught,
                "camera": load_settings().get("camera_name", "")}

    # ── fenêtre Paramètres ──
    def hide_settings(self):
        if self._window:
            self._window.hide()
        self.start()

    def tracker_path(self):
        return str(RES / "tracker" / "index.html")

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


# ─── Icône près de l'horloge ───────────────────────────────────────────────
def run_tray(api, window, quit_app):
    try:
        import pystray
        from PIL import Image
    except Exception:
        log.exception("icône (pystray) indisponible")
        return

    def open_settings(icon=None, item=None):
        window.show()
        window.evaluate_js("window.openSetup && window.openSetup()")

    def reset(icon=None, item=None):
        api._ws.send({"type": "reset"})
        if api._pipeline.recognizer:
            api._pipeline.recognizer.caught.clear()

    def open_browser(icon=None, item=None):
        import os
        os.startfile(api.tracker_path())

    def toggle_autostart(icon, item):
        autostart_set(not autostart_get())

    def do_quit(icon, item):
        icon.stop()
        quit_app()

    menu = pystray.Menu(
        pystray.MenuItem("Paramètres", open_settings, default=True),
        pystray.MenuItem("Remettre le tracker à zéro", reset),
        pystray.MenuItem("Ouvrir le tracker dans le navigateur", open_browser),
        pystray.MenuItem("Lancer avec Windows", toggle_autostart, checked=lambda item: autostart_get()),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quitter", do_quit),
    )
    base = Image.open(RES / "ui" / "favicon.png").convert("RGBA").resize((64, 64))
    icon = pystray.Icon("AC Bug Tracker", base, "AC Bug Tracker", menu)

    def status_loop():
        while True:
            time.sleep(2)
            try:
                st = api.get_status()
                if st["running"] and st["has_frames"]:
                    icon.title = f"AC Bug Tracker - actif ({st['caught']}/64)"
                elif st["running"]:
                    icon.title = "AC Bug Tracker - caméra sans image (caméra virtuelle OBS démarrée ?)"
                else:
                    icon.title = "AC Bug Tracker - en attente de configuration"
            except Exception:
                pass

    threading.Thread(target=status_loop, daemon=True).start()
    icon.run()


def main():
    import webview
    if already_running():
        log.info("déjà lancé : fermeture de cette instance")
        return
    api = Api()
    first_run = "camera_index" not in load_settings()
    window = webview.create_window("AC Bug Tracker - Paramètres", str(RES / "ui" / "settings.html"),
                                   js_api=api, width=560, height=740, resizable=True,
                                   hidden=not first_run)
    api._window = window
    state = {"quitting": False}

    def on_closing():
        # La croix de la fenêtre la masque seulement : l'outil continue de tourner.
        if state["quitting"]:
            return True
        api.hide_settings()
        return False

    window.events.closing += on_closing

    def quit_app():
        state["quitting"] = True
        api._pipeline.close()
        window.destroy()

    def on_started():
        if not first_run:
            r = api.start()
            log.info("démarrage : %s", r)
        threading.Thread(target=run_tray, args=(api, window, quit_app), daemon=True).start()

    webview.start(on_started)
    api._pipeline.close()


if __name__ == "__main__":
    main()
