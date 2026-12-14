# Happy Studio

A local archive of the 2015 Flash client. The Windows launcher loads the original welcome scene, login area, and email form using preserved assets and an archived startup response.

## Getting started

1. Double-click [Launch Happy Studio.cmd](./Launch%20Happy%20Studio.cmd). It uses Python 3 and the bundled Ruffle Windows player.
2. Wait for the email screen. The console logs requested files and their HTTP status codes. The local server stops when Ruffle closes.

[Browser Diagnostics.cmd](./Browser%20Diagnostics.cmd) opens the browser player and its request log at `127.0.0.1:8765`. The Windows player is the verified way to reach the email form.

## Project layout

| Path | Contents |
| --- | --- |
| `src/` | Local HTTP server and Ruffle Windows launcher |
| `web/` | Browser player and request log |
| `assets/base/` | SWF and JSON files from the original backup |
| `assets/captures/` | Archived files and responses preserved byte for byte |
| `assets/compat/` | Two SWF files with Ruffle compatibility fixes |
| `runtimes/` | Ruffle Windows and Ruffle Web, with their licenses |
| `state/` | Local Ruffle profile, created on first launch with English as the default language |

Git tracks source code, launchers, and documentation. To move a working installation to another computer, include the local `assets/` and `runtimes/` directories.

- [Client architecture and current limitations](./docs/architecture.md)
- [Capture index and file checksums](./docs/captures-2015-08-20.json)
