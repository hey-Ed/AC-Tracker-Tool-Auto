"""Diffusion des prises sur ws://localhost:8765 (pour un tracker ouvert dans OBS)."""
import asyncio
import json
import threading


class Broadcaster:
    def __init__(self, port=8765, on_message=None):
        self.clients = set()
        self.on_message = on_message  # messages envoyés par un tracker (ex. case cochée à la main)
        self.loop = None
        try:
            import websockets  # noqa: F401
        except ImportError:
            pass  # "[WS] module 'websockets' absent : envoi au tracker désactivé."
            return
        threading.Thread(target=self._run, args=(port,), daemon=True).start()

    def _run(self, port):
        import websockets

        async def handler(ws):
            self.clients.add(ws)
            pass  # f"[WS] tracker connecté ({len(self.clients)})"
            try:
                async for raw in ws:
                    if self.on_message and len(raw) < 1000:
                        try:
                            self.on_message(json.loads(raw))
                        except Exception:
                            pass
            except Exception:
                pass
            finally:
                self.clients.discard(ws)

        async def main():
            async with websockets.serve(handler, "localhost", port):
                await asyncio.Future()

        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(main())

    def send(self, message):
        if not self.loop or not self.clients:
            return
        data = json.dumps(message, ensure_ascii=False)

        async def _send():
            await asyncio.gather(*(c.send(data) for c in list(self.clients)), return_exceptions=True)

        asyncio.run_coroutine_threadsafe(_send(), self.loop)


