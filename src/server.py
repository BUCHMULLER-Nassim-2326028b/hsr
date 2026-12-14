import argparse
import io
import json
import subprocess
import webbrowser
from collections import deque
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock, Thread
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
ASSETS = ROOT / "assets"
CAPTURES = ASSETS / "captures"
SESSION = CAPTURES / "2015-08-20"
RUNTIMES = ROOT / "runtimes"
RUFFLE_WINDOWS = RUNTIMES / "windows"
COMPAT_SWFS = {
    "happy_studio_login_framework_lite.swf",
    "happy_studio_login_framework_core.swf",
}
LOGIN_SWF = "/swf/happy_studio_login_framework_lite.swf"
ASSET_DIRECTORIES = {"swf", "json", "3d", "xml", "image"}
ORIGINAL_ASSET_ORIGIN = b"http://cdn02flash01.happystudio.com"


def player_config(origin):
    return {
        "url": LOGIN_SWF,
        "parameters": {
            "asseturl": origin + "/",
            "json_url": origin + "/json/",
            "image_url": origin + "/image/",
            "service_url": origin + "/services/",
            "enable_gzip": "false",
            "enable_asset_metadata": "true",
            "country_id": "26",
            "countrycode": "mt",
            "langcode": "en",
            "regversion": "2",
            "app_name": "live1",
        },
    }


class ReplayServer(ThreadingHTTPServer):
    def __init__(self, port):
        self.requests = deque(maxlen=150)
        self.requests_lock = Lock()
        metadata = (SESSION / "json" / "asset_metadata.json").read_bytes()
        super().__init__(("127.0.0.1", port), partial(ReplayHandler, directory=WEB))
        self.origin = f"http://127.0.0.1:{self.server_port}"
        self.asset_metadata = metadata.replace(ORIGINAL_ASSET_ORIGIN, self.origin.encode("ascii"))


class ReplayHandler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".wasm": "application/wasm"}

    def translate_path(self, path):
        web_path = Path(super().translate_path(path))
        relative = web_path.relative_to(WEB)
        if not relative.parts:
            return str(web_path)

        directory = relative.parts[0]
        if directory == "ruffle":
            return str((RUNTIMES / "web").joinpath(*relative.parts[1:]))
        if directory in ASSET_DIRECTORIES:
            if len(relative.parts) == 2 and directory == "swf" and relative.name in COMPAT_SWFS:
                return str(ASSETS / "compat" / relative.name)
            captured_path = SESSION / relative
            return str(captured_path if captured_path.is_file() else ASSETS / "base" / relative)
        return str(web_path)

    def send_head(self):
        path = urlsplit(self.path).path
        if path == "/services/FlashInit/GameData":
            body = (CAPTURES / "GameData-2015-08-20.json").read_bytes()
        elif path == "/json/asset_metadata.json":
            body = self.server.asset_metadata
        elif path == "/diagnostic/config":
            body = json.dumps(player_config(self.server.origin)).encode()
        elif path == "/diagnostic/requests":
            with self.server.requests_lock:
                body = json.dumps(list(self.server.requests)).encode()
        else:
            return super().send_head()

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        return io.BytesIO(body)

    def log_request(self, code="-", size="-"):
        path = urlsplit(self.path).path
        directory = path.lstrip("/").partition("/")[0]
        if directory in ASSET_DIRECTORIES or directory == "services":
            status = int(code)
            with self.server.requests_lock:
                self.server.requests.append({"path": path, "status": status})
            self.log_message("%s %s", status, path)

    def end_headers(self):
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; connect-src 'self'; "
            "script-src 'self' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' blob: data:; media-src 'self' blob: data:; "
            "worker-src 'self' blob:; object-src 'none'",
        )
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def launch_desktop(server):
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
        str(RUFFLE_WINDOWS / "ruffle.exe"),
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
        return subprocess.run(command, cwd=RUFFLE_WINDOWS).returncode
    finally:
        server.shutdown()
        thread.join()


def main():
    parser = argparse.ArgumentParser(description="Run the local Happy Studio Flash archive.")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--desktop", action="store_true")
    modes.add_argument("--no-browser", action="store_true")
    parser.add_argument("--port", type=int, default=8765)
    options = parser.parse_args()
    required_files = [
        SESSION / "json" / "asset_metadata.json",
        CAPTURES / "GameData-2015-08-20.json",
        *(ASSETS / "compat" / name for name in sorted(COMPAT_SWFS)),
    ]
    if options.desktop:
        required_files.append(RUFFLE_WINDOWS / "ruffle.exe")
    elif not options.no_browser:
        required_files.append(RUNTIMES / "web" / "ruffle.js")
    for path in required_files:
        if not path.is_file():
            parser.error(f"Missing file: {path.relative_to(ROOT)}")

    try:
        with ReplayServer(0 if options.desktop else options.port) as server:
            print(f"Happy Studio · {server.origin}/", flush=True)
            print("Ctrl+C pour arrêter le serveur.", flush=True)
            if options.desktop:
                return launch_desktop(server)
            if not options.no_browser:
                webbrowser.open(server.origin + "/")
            server.serve_forever()
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
