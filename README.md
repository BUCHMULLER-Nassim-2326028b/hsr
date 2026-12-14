# Happy Studio

Local archive of the 2015 Flash client. The Windows player reaches the original email form using preserved assets and the archived startup response.

## Run

- [play.cmd](./play.cmd) launches Ruffle Desktop. Use this to reach the login screen.
- [web.cmd](./web.cmd) opens the browser player and request log at `127.0.0.1:8765`.

Both launchers use Python 3 and the copies of Ruffle in `vendor/ruffle/`. The desktop launcher stops the local server when Ruffle closes.

## Development

From PowerShell in the project root:

```powershell
cd src
python -m happystudio play
python -m happystudio web --no-browser --port 8765
```

| Path | Contents |
| --- | --- |
| `src/happystudio/` | CLI, local HTTP server, and desktop player integration |
| `web/` | Browser player and request log |
| `assets/base/` | Files from the backup |
| `assets/archive/2015-08-20/` | Archived startup response and matching CDN files |
| `assets/patched/` | SWF copies with Ruffle compatibility fixes |
| `vendor/ruffle/` | Desktop and web builds of Ruffle, with licenses |
| `state/ruffle/` | Local player preferences |
| `docs/` | [Architecture](./docs/architecture.md) and [capture checksums](./docs/captures-2015-08-20.json) |

A Git checkout contains the source and documentation. To move a working installation, copy `assets/` and `vendor/` as well.
