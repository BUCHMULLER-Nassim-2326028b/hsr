import argparse
import webbrowser

from .player import RUFFLE_EXE, play
from .server import ASSETS, ASSET_METADATA, COMPAT_SWFS, GAME_DATA, ROOT, RUFFLE, ReplayServer


def main():
    parser = argparse.ArgumentParser(
        prog="python -m happystudio", description="Run the local Happy Studio Flash archive."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("play", help="Open the archive in Ruffle Desktop.")
    web = commands.add_parser("web", help="Start the browser player and request log.")
    web.add_argument("--port", type=int, default=8765)
    web.add_argument("--no-browser", action="store_true", help="Start the server without opening a tab.")
    options = parser.parse_args()

    desktop = options.command == "play"
    required_files = [
        ASSET_METADATA,
        GAME_DATA,
        *(ASSETS / "patched" / name for name in sorted(COMPAT_SWFS)),
    ]
    if desktop:
        required_files.append(RUFFLE_EXE)
    elif not options.no_browser:
        required_files.append(RUFFLE / "web" / "ruffle.js")
    for path in required_files:
        if not path.is_file():
            parser.error(f"Missing file: {path.relative_to(ROOT)}")

    try:
        with ReplayServer(0 if desktop else options.port) as server:
            print(f"Happy Studio - {server.origin}/", flush=True)
            print("Press Ctrl+C to stop the server.", flush=True)
            if desktop:
                return play(server)
            if not options.no_browser:
                webbrowser.open(server.origin + "/")
            server.serve_forever()
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
