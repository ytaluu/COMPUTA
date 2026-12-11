"""Launcher standalone do VoltFlow (duplo clique, 100% offline).

- Sobe o servidor local em 127.0.0.1 (não usa internet).
- Abre o Workbench numa janela de app (Edge/Chrome em modo --app) ou no navegador padrão.
- Tecla H (na janela do Workbench) abre o Mini-HUD; Esc fecha o Mini-HUD.
- Encerra sozinho quando a janela do Workbench e o HUD são fechados.
- Clicar de novo no app com ele já rodando só abre outra janela (não duplica o servidor).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

DEFAULT_PORT = 8765
IDLE_TIMEOUT_SEC = 180  # sem heartbeat da janela (e sem HUD aberto) por esse tempo -> encerra
HOST = "127.0.0.1"


def _frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def _is_voltflow(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://{HOST}:{port}/api/ping", timeout=0.8) as resp:
            return json.loads(resp.read().decode("utf-8")).get("app") == "voltflow"
    except Exception:
        return False


def _browser_candidates() -> list[str]:
    found: list[str] = []
    if sys.platform.startswith("win"):
        roots = [os.environ.get(k, "") for k in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData")]
        rel = [
            r"Microsoft\Edge\Application\msedge.exe",
            r"Google\Chrome\Application\chrome.exe",
            r"BraveSoftware\Brave-Browser\Application\brave.exe",
        ]
        for r in rel:
            for root in roots:
                if root and Path(root, r).exists():
                    found.append(str(Path(root, r)))
    else:
        for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                     "microsoft-edge", "brave-browser"):
            path = shutil.which(name)
            if path:
                found.append(path)
    return found


def open_window(url: str) -> None:
    """Abre o Workbench como janela de app; cai para o navegador padrão se não houver Chromium."""
    if sys.platform == "darwin":
        for app in ("Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium"):
            if Path(f"/Applications/{app}.app").exists():
                subprocess.Popen(["open", "-na", app, "--args", f"--app={url}", "--window-size=1280,860"])
                return
    else:
        for exe in _browser_candidates():
            try:
                subprocess.Popen([exe, f"--app={url}", "--window-size=1280,860"])
                return
            except OSError:
                continue
    webbrowser.open(url)


class HudManager:
    """Abre o Mini-HUD (Tkinter) como processo separado; evita abrir duas janelas."""

    def __init__(self) -> None:
        self._proc: subprocess.Popen | None = None
        self._lock = threading.Lock()

    def is_running(self) -> bool:
        return self._proc is not None and self._proc.poll() is None

    def open(self) -> bool:
        with self._lock:
            if self.is_running():
                return False
            if _frozen():
                cmd = [sys.executable, "--hud"]
                env = None
            else:
                cmd = [sys.executable, "-m", "voltflow.app", "--hud"]
                env = dict(os.environ)
                src = str(Path(__file__).resolve().parents[1])
                env["PYTHONPATH"] = src + os.pathsep + env.get("PYTHONPATH", "")
            self._proc = subprocess.Popen(cmd, env=env)
            return True


def _run_server(port: int) -> int:
    from voltflow.ui.web import create_server

    try:
        server = create_server(host=HOST, port=port)
    except OSError:
        server = create_server(host=HOST, port=0)  # porta ocupada por outro programa
    actual_port = server.server_address[1]
    url = f"http://{HOST}:{actual_port}"

    hud = HudManager()
    server.app.hud_opener = hud.open
    server.app.last_ping = time.monotonic()

    threading.Thread(target=server.serve_forever, daemon=True).start()
    open_window(url)

    try:
        while True:
            time.sleep(2)
            idle = time.monotonic() - server.app.last_ping
            if idle > IDLE_TIMEOUT_SEC and not hud.is_running():
                break
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        server.repo.close()
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)

    if "--hud" in argv:
        from voltflow.ui.hud import launch_hud

        launch_hud()
        return 0

    port = DEFAULT_PORT
    if _is_voltflow(port):  # já está rodando: só abre outra janela
        open_window(f"http://{HOST}:{port}")
        return 0
    return _run_server(port)


if __name__ == "__main__":
    raise SystemExit(main())
