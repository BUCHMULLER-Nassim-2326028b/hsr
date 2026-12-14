import io
import json
from collections import deque
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "web"
ASSETS = ROOT / "assets"
ARCHIVE = ASSETS / "archive" / "2015-08-20"
CDN = ARCHIVE / "cdn"
RUFFLE = ROOT / "vendor" / "ruffle"

ASSET_METADATA = CDN / "json" / "asset_metadata.json"
GAME_DATA = ARCHIVE / "GameData.json"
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
        metadata = ASSET_METADATA.read_bytes()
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
            return str((RUFFLE / "web").joinpath(*relative.parts[1:]))
        if directory in ASSET_DIRECTORIES:
            if len(relative.parts) == 2 and directory == "swf" and relative.name in COMPAT_SWFS:
                return str(ASSETS / "patched" / relative.name)
            captured_path = CDN / relative
            return str(captured_path if captured_path.is_file() else ASSETS / "base" / relative)
        return str(web_path)

    def send_head(self):
        request = urlsplit(self.path)
        path = request.path
        if path == "/services/FlashInit/GameData":
            body = GAME_DATA.read_bytes()
        elif path == "/services/user/children":
            # Exercise the email form with an empty result for a fictional address.
            if parse_qs(request.query, keep_blank_values=True).get("email") != ["test@example.com"]:
                self.send_error(404)
                return None
            body = b'{"users":[],"status":{"code":0,"message":"OK"}}'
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
