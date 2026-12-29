"""
AC Bug Tracker — version OBS
============================
Tourne en arrière-plan (icône près de l'horloge Windows). Le tracker est
affiché dans OBS via une source Navigateur (tracker/index.html), qui reçoit les
prises sur ws://localhost:8765. Au premier lancement, la fenêtre Paramètres
s'ouvre pour choisir la caméra.
"""

import os
import threading
import time

import core
from core import RES, Api, autostart_get, autostart_set, already_running, load_settings, log


# ─── Icône près de l'horloge ───────────────────────────────────────────────
def run_tray(api, window, quit_app):
    try:
        import pystray
        from PIL import Image
    except Exception:
        log.exception("icône (pystray) indisponible")
        return

    def open_settings(icon=None, item=None):
        api.open_settings()

    def reset(icon=None, item=None):
        api._ws.send({"type": "reset"})
        if api._pipeline.recognizer:
            api._pipeline.recognizer.caught.clear()

    def open_browser(icon=None, item=None):
        os.startfile(api.tracker_path())

    def toggle_autostart(icon, item):
        autostart_set(not autostart_get())

    def do_quit(icon, item):
        icon.stop()
        quit_app()

    menu = pystray.Menu(
        pystray.MenuItem("Settings", open_settings, default=True),
        pystray.MenuItem("Reset tracker", reset),
        pystray.MenuItem("Open tracker in browser", open_browser),
        pystray.MenuItem("Start with Windows", toggle_autostart, checked=lambda item: autostart_get()),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit", do_quit),
    )
    base = Image.open(RES / "ui" / "favicon.png").convert("RGBA").resize((64, 64))
    icon = pystray.Icon("AC Bug Tracker", base, "AC Bug Tracker", menu)

    def status_loop():
        while True:
            time.sleep(2)
            try:
                st = api.get_status()
                if st["running"] and st["has_frames"]:
                    icon.title = f"AC Bug Tracker - running ({st['caught']}/64)"
                elif st["running"]:
                    icon.title = "AC Bug Tracker - no image (is the OBS Virtual Camera started?)"
                else:
                    icon.title = "AC Bug Tracker - waiting for setup"
            except Exception:
                pass

    threading.Thread(target=status_loop, daemon=True).start()
    icon.run()


def main():
    import webview
    if already_running():
        log.info("déjà lancé : fermeture de cette instance")
        return
    api = Api("obs")
    first_run = "camera_index" not in load_settings()
    window = webview.create_window("AC Bug Tracker - Settings", str(RES / "ui" / "settings.html"),
                                   js_api=api, width=560, height=880, resizable=True,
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
    core.wait_sheet_sends()


if __name__ == "__main__":
    main()
