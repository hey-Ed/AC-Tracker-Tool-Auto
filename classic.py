"""
AC Bug Tracker — version classique
==================================
Une fenêtre qui affiche le tracker et le coche toute seule. La reconnaissance
tourne en arrière-plan ; le bouton roue dentée ouvre les Paramètres (caméra).
Pour l'afficher sur un stream : capture de fenêtre dans OBS, puis rognage.
"""

import core
from core import HOME, RES, TRACKER_DIR, Api, already_running, load_settings, log


def main():
    import webview
    if already_running():
        log.info("déjà lancé : fermeture de cette instance")
        return
    api = Api("classic")
    first_run = "camera_index" not in load_settings()

    tracker = webview.create_window("AC Bug Tracker", str(TRACKER_DIR / "index.html"),
                                    js_api=api, width=820, height=1000, min_size=(500, 600))
    settings = webview.create_window("AC Bug Tracker - Settings", str(RES / "ui" / "settings.html"),
                                     js_api=api, width=560, height=700, resizable=True,
                                     hidden=not first_run, on_top=True)
    api._window = settings
    state = {"quitting": False}

    def on_settings_closing():
        # La croix des Paramètres les masque seulement ; c'est la fenêtre du tracker qui ferme l'app.
        if state["quitting"]:
            return True
        api.hide_settings()
        return False

    def on_tracker_closed():
        state["quitting"] = True
        api._pipeline.close()
        try:
            settings.destroy()
        except Exception:
            pass

    settings.events.closing += on_settings_closing
    tracker.events.closed += on_tracker_closed

    def on_started():
        if not first_run:
            log.info("démarrage : %s", api.start())

    storage = HOME / "webdata"
    storage.mkdir(exist_ok=True)
    # private_mode=False : la progression du tracker (localStorage) est conservée entre les lancements
    webview.start(on_started, private_mode=False, storage_path=str(storage))
    api._pipeline.close()
    core.wait_sheet_sends()


if __name__ == "__main__":
    main()
