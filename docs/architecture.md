# Archived client architecture

## From launch to the email form

1. `play.cmd` starts a loopback HTTP server and opens `happy_studio_login_framework_lite.swf` in Ruffle. The launch parameters tell Flash where to find SWF files, JSON data, and the original web service routes. The client uses the English locale for Malta, matching the archived session.
2. The lite SWF reads the asset catalog, then loads its preloader assets and `framework_core.swf`. The local server serves those files. When it returns the asset catalog, it rewrites the original CDN URL to the local server address.
3. The core reads the configuration and loads its initial dependencies. It also calls `FlashInit/GameData`. The server replays the public response archived on August 20, 2015 at 18:38:42 UTC. That response contains country and language options, game settings, inventory definitions, and visual effect definitions.
4. The client loads the fonts, localized text, and `LoginArea.sea` scene. It opens the login area and requests `view_emailinput.swf`, the original email form.

The CDN capture of that startup sequence supplied 15 files that were missing from the backup or differed from its copies. The archived `happy_studio_config.json` and `core_dependencies.json` describe the assets used by the August 2015 client. The original CDN files are stored in `assets/archive/2015-08-20/cdn/`. The server uses those files first and falls back to `assets/base/` for files the backup already contains. The [capture index](./captures-2015-08-20.json) records the URLs, timestamps, and SHA-1 checksums of the 15 files. The SHA-256 checksum of `assets/archive/2015-08-20/GameData.json` is `d48f0b8184a93d37f75b5aa23be1161ef69d58686055d8cb682f2a9f7000539f`.

## What happened after entering an email address

The archived core bytecode shows the original login sequence.

| Step | Component | Current project status |
| --- | --- | --- |
| Enter an email address | `EmailInputView` uses `UserChildrenService`, which calls `user/children` | The form loads. Account lookup requires the original HTTP service. |
| Choose a profile and enter a password | `AvatarLoginView` passes the login request to `LoginService` | This step requires the account lookup response and a successful login response from Photon. |
| Enter the world | `PostLoginFlowControl` calls `FlashInit/PostLoginData` and `FlashInit/PostLoginUserData` | The session and player data still have to be recovered from the original project owners. |

The local server replays the public `GameData` response and serves static assets. It has no account database, session service, or Photon server. Ruffle Windows runs with TCP socket connections disabled for local playback. To try the form, use a fictional address such as `test@example.invalid`.

Continuing the original client beyond the form would require an authorized export of the HTTP services and Photon application, or a test capture with no personal data that documents the next steps.

## Compatibility changes

- **Windows player.** Processing the full `GameData` response exceeded the browser player's 15-second limit during testing. The Windows launcher runs Ruffle 0.8.0 with a 45-second limit and reaches the form in local tests.
- **Lite SWF.** During font discovery, `ReflectionUtils.getAllObjectsOfType` skips the `textSnapshot` getter, which threw an exception in Ruffle.
- **Core SWF.** `Away3DManager.onRender` and `destroy` use the worker manager only when `Mutex.isSupported` is true. This prevents repeated rendering exceptions when Flash workers are unavailable and lets the regular rendering code continue.
- **Captures.** The original archived core is available for comparison. The CDN URL is rewritten at runtime to use the port assigned to the local session.

## Verify a launch

The console should show `200` for `/services/FlashInit/GameData`, `/3d/zones/LoginArea/LoginArea.sea`, and `/swf/views/user/login/view_emailinput.swf`. A `404` identifies the requested path of a missing resource. The request log records paths and status codes and omits query parameters.
