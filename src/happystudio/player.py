import subprocess
from threading import Thread

from .server import ROOT, RUFFLE, player_config


DESKTOP = RUFFLE / "desktop"
RUFFLE_EXE = DESKTOP / "ruffle.exe"


def play(server):
    config = player_config(server.origin)
    state = ROOT / "state" / "ruffle"
    state.mkdir(parents=True, exist_ok=True)
    preferences = state / "preferences.toml"
    try:
        with preferences.open("x", encoding="utf-8") as file:
            file.write('language = "en-US"\n')
    except FileExistsError:
        pass
    command = [
        str(RUFFLE_EXE),
        "--config", str(state),
        "--tcp-connections", "deny",
        "--open-url-mode", "deny",
        "--max-execution-duration", "45",
        *[f"-P{key}={value}" for key, value in config["parameters"].items()],
        server.origin + config["url"],
    ]
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        return subprocess.run(command, cwd=DESKTOP).returncode
    finally:
        server.shutdown()
        thread.join()
