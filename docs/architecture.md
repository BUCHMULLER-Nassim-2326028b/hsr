# Archived client architecture

## From launch to the email form

1. `play.cmd` starts a loopback HTTP server and opens `happy_studio_login_framework_lite.swf` in Ruffle. The launch parameters tell Flash where to find SWF files, JSON data, and the original web service routes. The client uses the English locale for Malta, matching the archived session.
2. The lite SWF reads the asset catalog, then loads its preloader assets and `framework_core.swf`. The local server serves those files. When it returns the asset catalog, it rewrites the original CDN URL to the local server address.
3. The core reads the configuration and loads its initial dependencies. It also calls `FlashInit/GameData`. The server replays the public response archived on August 20, 2015 at 18:38:42 UTC. That response contains country and language options, game settings, inventory definitions, and visual effect definitions.
4. The client loads the fonts, localized text, and `LoginArea.sea` scene. It opens the login area and requests `view_emailinput.swf`, the original email form.

The CDN capture of that startup sequence supplied 15 files that were missing from the backup or differed from its copies. The archived `happy_studio_config.json` and `core_dependencies.json` describe the assets used by the August 2015 client. The original CDN files are stored in `assets/archive/2015-08-20/cdn/`. The server uses those files first and falls back to `assets/base/` for files the backup already contains. The [capture index](./captures-2015-08-20.json) records the URLs, timestamps, and SHA-1 checksums of the 15 files. The SHA-256 checksum of `assets/archive/2015-08-20/GameData.json` is `d48f0b8184a93d37f75b5aa23be1161ef69d58686055d8cb682f2a9f7000539f`.

## Client versions

The desktop launch combines a lite SWF whose embedded build date is October 14, 2014 with a core SWF built on July 31, 2015. The lite SWF in the backup matches the [October 15, 2014 capture](https://web.archive.org/web/20141015153350id_/http://cdn02flash01.happystudio.com/swf/happy_studio_login_framework_lite.swf?cb=130481694952671591) by SHA-1. The archived core came from the August 20, 2015 session. The original backup also has a different core built on October 5, 2015. The decompiled `EmailInputView`, `AvatarLoginView`, `UserChildrenService`, and `LoginService` are identical between those two 2015 cores.

The [June 2012 home page](https://web.archive.org/web/20120611052916/http://www.happystudio.com/) points to `happy_studio_framework_lite.swf` on `az63316.vo.msecnd.net/happystudio/`. By [June 2013](https://web.archive.org/web/20130601173840/http://www.happystudio.com/), the public page lists separate login and registration launchers. The 2012 page is evidence of a different entry point. A [captured copy of the shared launcher](https://web.archive.org/web/20130825160528id_/http://az63316.vo.msecnd.net/happystudio/swf/happy_studio_framework_lite.swf?cb=129876096826988345) was compiled in March 2013. It still delegates to a separate core. The 2012 login flow remains unverified.

The cores from the [June 2013 capture](https://web.archive.org/web/20130630194943id_/http://cdn.happystudio.com/happystudio/swf/happy_studio_login_framework_core.swf?cb=129996302876856598) and [February 2014 capture](https://web.archive.org/web/20140225045603id_/http://cdn.happystudio.com/happystudio/swf/happy_studio_login_framework_core.swf?cb=130027041611253082) both call `user/children`, open `AvatarLoginView` for a nonempty profile list, and authenticate through Photon. Both expect the same `view_login_AvatarLoginView_mc` symbol as the 2015 core.

## What happened after entering an email address

The archived core bytecode shows the original login sequence.

| Step | Component | Current project status |
| --- | --- | --- |
| Enter an email address | `EmailInputView` uses `UserChildrenService`, which calls `user/children` | The form loads. A local fixture returns an empty result for `test@example.com`. Account lookup requires the original HTTP service. |
| Choose a profile and enter a password | `AvatarLoginView` passes the login request to `LoginService` | This step requires the account lookup response and a successful login response from Photon. |
| Enter the world | `PostLoginFlowControl` calls `FlashInit/PostLoginData` and `FlashInit/PostLoginUserData` | The session and player data still have to be recovered from the original project owners. |

The [archived email SWF](https://web.archive.org/web/20150820183728id_/http://cdn02flash01.happystudio.com/swf/views/user/login/view_emailinput.swf?cb=1440095846184) matches the local file byte for byte. The next view needs a separate SWF exporting `view_login_AvatarLoginView_mc`. The 2015 asset catalog lists `swf/views/user/login/view_avatarlogin.swf` at 53,524 bytes. No copy of that SWF has been verified.

The local server replays the public `GameData` response and serves static assets. It has no account database, session service, or Photon server. Ruffle Windows runs with TCP socket connections disabled for local playback. To test the form, enter `test@example.com`. The server should log `200 /services/user/children`, and the client should show its no-profiles message. The fixture returns an empty `users` array with a success status. Other addresses receive HTTP 404.

Continuing the original client beyond the form would require an authorized export of the HTTP services and Photon application, or a test capture with no personal data that documents the next steps.

## Compatibility changes

- **Windows player.** Processing the full `GameData` response exceeded the browser player's 15-second limit during testing. The Windows launcher runs Ruffle 0.8.0 with a 45-second limit and reaches the form in local tests.
- **Lite SWF.** During font discovery, `ReflectionUtils.getAllObjectsOfType` skips the `textSnapshot` getter, which threw an exception in Ruffle.
- **Core SWF.** `Away3DManager.onRender` and `destroy` use the worker manager only when `Mutex.isSupported` is true. This prevents repeated rendering exceptions when Flash workers are unavailable and lets the regular rendering code continue.
- **Captures.** The original archived core is available for comparison. The CDN URL is rewritten at runtime to use the port assigned to the local session.

## Verify a launch

The console should show `200` for `/services/FlashInit/GameData`, `/3d/zones/LoginArea/LoginArea.sea`, and `/swf/views/user/login/view_emailinput.swf`. A `404` identifies the requested path of a missing resource. The request log records paths and status codes and omits query parameters.
