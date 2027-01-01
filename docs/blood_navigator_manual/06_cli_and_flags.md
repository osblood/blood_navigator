# CLI and Command Reference

Every major Blood Navigator feature can be launched directly from the terminal with `hnav` — including jumping to a specific workspace, opening a local or remote happ, running a folder of flows, pairing with another Hero, validating files in CI, or capturing headless GPU screenshots.

## Launching Windows and Workspaces

```bash
hnav                                    # open Desktop (uses saved theme & Hero)
hnav --light                            # force Light appearance for this launch
hnav --dark --accent emerald            # force Dark mode with Emerald accent
hnav --page ask-ai                      # open directly on the Ask AI screen
hnav --page settings --no-welcome       # jump to Settings without the Welcome modal
hnav --fullscreen                       # start in OS fullscreen mode
hnav --hero berlin                      # open Navigator targeting remote Hero "berlin"
hnav --hflow-sample metrics             # open a built-in .hflow sample full-screen
```

### Startup Flags

| Flag | Values / Syntax | Description |
|---|---|---|
| `--page <NAME>` | `desktop`, `ask-ai` (`ai`, `ask`), `market`, `heroes`, `studio`, `files`, `markdown`, `books`, `system`, `settings` | Open directly on the specified Navigator screen. |
| `--light` / `--dark` | Boolean flag | Light or dark for this window only, and for what you open from it. The shared setting stays as it is until you use the switch in the window. |
| `--accent <COLOR>` | Hex (`#DC2626`) or preset (`blood-red`, `default-blue`, `emerald`, `rose`, `amber`, `violet`, `cyan`) | Override the saved accent color. |
| `--hero <NAME>` | Hero name (e.g. `local`, `berlin`) | Set the target Hero for Marketplace and happs. |
| `--fullscreen` | Boolean flag | Start the window in OS fullscreen mode. |
| `--no-welcome` | Boolean flag | Suppress the first-run Welcome popup for this session. |
| `--book <PATH>` / `--books <PATH>` | Directory or ebook path | Open a specific book directly in **Books**. |
| `--alone` | | With `--books PATH` or `--page books`: a window with only the books, without the Navigator around it. |
| `--open-office [FILE]` | Optional document path | Launch standalone `blood_office` (optionally with a file). |
| `--open-business` / `--open-planner` | Boolean flag | Launch standalone `blood_business` or `blood_planner`. |
| `--debug <NAME>` | Socket/instance name | Run with the `ui_debug` inspection hook enabled for automated testing. |

<!-- mdbooklet:page-break -->

## Opening Happs, Folders, and Books

When you pass a bare path or `--app` argument, `hnav` automatically opens the right window:

```bash
hnav --app hero_proc/proc                       # happ from running hproc service
hnav --app hero_proc/proc --page jobs --light   # specific page in Light mode
hnav berlin:hero_proc/proc                      # happ from remote Hero "berlin"
# Open a happ folder directly from disk while developing:
hnav --app ~/hero/code/hero_proc/services/hero_proc/happs2/proc
hnav .                                          # Folder Mode: happs, flows & screens here
hnav ~/hero/code/hero_demos/flows               # run flows on hero_reflex
hnav flows/setup/02_make.hflow                  # open a single flow with its inputs.toml
hnav docs/blood_navigator_manual                # open a book directory in Books
```

### Validating Without a Window (`--check`)

Use `--check` in scripts or CI to lint happs, `.hflow` screens, and `hero_reflex` flows headlessly:

```bash
hnav --check .                        # validate every happ, flow, and screen under .
hnav --check path/to/happs2/app flows # validate multiple targets
```

Each fault prints as `file:line description`, valid targets print `ok: <path>`, and the process exits with code `1` if any problem is found.

## Pairing and Managing Remote Heroes (`hnav connect`)

| Command | Purpose |
|---|---|
| `hnav connect init [WORDS] [--hero local,root] [--for 1h] [--uses 1] [--name NAME]` | Create an admin invitation link (`hero://pair/v1/…`), key, and secret valid for `1m` to `30d`. The secret begins with the words, and `--hero` gives a link for each Hero named. |
| `hnav connect 'hero://pair/v1/…' [--name NAME] [--as "TEXT"]` | Accept an invitation link and register that Hero on your local `hero_router`. |
| `hnav connect KEY [SECRET]` | Pair using a 64-hex key and secret (prompts for the secret if omitted). |
| `hnav connect list` | List `local` and every paired Hero with reachability, role, and profile info. |
| `hnav connect forget NAME` | Remove a Hero from your local router's list. |
| `hnav connect me ["NAME"] [--about …] [--place …] [--person …] [--contact …]` | View or update how this Hero introduces itself to peers. |
| `hnav connect links` | Let a click on a `hero://` link open `hnav`, on Linux and macOS. The window does this by itself at its first start. |

<!-- mdbooklet:page-break -->

## Headless Capture and Visual QA Flags

Blood Navigator embeds `hero_capture` so you can render any UI scene to PNG, contact strip, MP4 video, or frame trace without an interactive display:

```bash
hnav --list-scenes
hnav --scene desktop --theme dark --size 1280x820 --snap target/snaps/desktop_dark.png
hnav --scene ask_ai_markdown --theme light --size 1280x820 --snap ask_ai.png
hnav --scene settings_loading --theme dark --frames 24 --strip loading_strip.png
```

| Flag | Purpose |
|---|---|
| `--list-scenes` | Print all built-in capture scenes (`desktop`, `welcome`, `desktop_drawer`, `studio`, `dev_reflex`, `books`, `markdown`, `system`, `settings_*`, `ask_ai_*`, `office_tab`, `palette`, `notifications`, etc.). |
| `--scene <NAME>` | Select the pre-populated UI scene to render. |
| `--theme light\|dark` | Select Light or Dark appearance for the capture. |
| `--size WxH` / `--scale 1\|2` | Set viewport dimensions (default `1280x820`) and pixel density. |
| `--snap FILE.png` | Write a single PNG screenshot. |
| `--frames N` + `--strip FILE.png` / `--video FILE.mp4` | Capture multi-frame contact strips or videos. |
| `--script FILE.json` / `--trace FILE.json` | Replay scripted inputs or dump layout/frame traces. |

## Browser Edition URL Parameters

When served by `hero_router` after `make install-web`, the WebAssembly Navigator accepts URL query parameters for deep-linking and single-app pop-outs:

```text
http://127.0.0.1:<router-port>/local/blood_navigator/ui/
http://127.0.0.1:<router-port>/local/blood_navigator/ui/?app=hero_proc/proc&page=jobs&theme=dark
http://127.0.0.1:<router-port>/local/blood_navigator/ui/?app=hero_proc/proc&hero=berlin
```

- `app=<service>/<happ>`: Opens that single happ alone without the desktop shell (the URL opened by **Pop out**).
- `page=<route>`: Opens directly on a specific happ page.
- `hero=<name>`: Targets a paired remote Hero.
- `theme=dark|light`: Overrides the browser's saved theme preference.
