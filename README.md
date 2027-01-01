# Blood Navigator (`blood_navigator`)

A clean-slate native GPU Hero Navigator written in **Blood (`0.0.29`)** and built directly on **BloodHeroUI (`hero.*` / PoraUI `v0.2.0`)**.

- **No backwards compatibility** with the legacy Rust/Blitz HTML/CSS DOM or legacy El/hview HTML lowering: hview itself runs, drawn natively by `happ`.
- **Full BloodHeroUI coverage**: Display, Buttons & Navigation, Forms & Inputs, Overlays & Pickers, Colors, Dates & Time, and Charts & DataViz.
- **New `hflow_ui` language**: Declarative UI & flow language mapping directly to BloodHeroUI components.
- **Books**: reads all books of this Hero, from source, those of Blood repos first, with all macros, search, bookmarks and reading progress. The reader is `docs_view` of `blood_lib`.
- **External `hero_router` & `hero_proc`**: Relies on the system Rust daemons via `router_client` with graceful standalone fallback.
- **No Office components**: Office editing lives in [`blood_office`](https://forge.ourworld.tf/blood_code/blood_office).

## Workspace Layout

`app` is the Navigator, `hnav` the program around it and `web` the page around it. All libraries are in `lib/`; `lib.own` names those that are written here.

| Package | Purpose |
|---|---|
| `lib/hflow_ui` | Clean-slate hflow UI language parser, reactive runtime, and BloodHeroUI renderer |
| `lib/graph3d` | A graph in space without a window: where all of it lies, the camera, what is seen and what the pointer hits |
| `lib/happ` | Runs a happ (a folder with `happ.otoml` and `.hview` screens) natively: language, queries, streams, tables, boards, terminal |
| `lib/browser` | Native Blood multi-tab Browser, HTML/Markdown cleaner, history, and bookmarks. The Navigator does not use it for now |
| `lib/router_client` | Socket discovery and JSON-RPC client for external Rust `hero_router` & `hero_proc` |
| `lib/widgets`, `lib/code_color` | Composite widgets; the colors of code |
| `lib/hero_capture` | Screenshots without a screen: BloodHeroUI's own, with our options |
| `lib/` (the rest) | Shared libraries that `make libs` brings from `blood_lib`; not in Git |
| `examples` | `folder/`: a folder to start from. `planner/`: samples of `.hflow`. `test/`: uses the happs on the live services |
| `app` | Main `blood_navigator` desktop shell, UI Studio, System Explorer, Settings, capture & harness tests |
| `docs/blood_navigator_specs/` | 9-chapter ebook specification (`hdocs check docs/blood_navigator_specs`) |

## Quick Start

```bash
make check       # Type-check, lint, and run all unit & hostless UI workflow tests
make build       # Build native desktop binary at target/blood_navigator
make snap        # Capture headless GPU PNG screenshots in target/snaps/
make run         # Launch Blood Navigator
make test-live   # Use the happs in the running programs of this Hero
make docs-check  # Validate ebook specifications
make install-web # The Navigator as WebAssembly, served by hero_router
```

## In a browser

`make install-web` compiles the Navigator itself, the same `app/` as in `hnav`, to WebAssembly (`web/`, target `wasm32-unknown-unknown`), puts the page around it and copies it to `~/hero/var/www/blood_navigator/ui/`. Where it is installed, `make install` brings it up to date together with `hnav`. hero_router serves it from there, nothing has to be restarted:

- `http://127.0.0.1:<port of hero_router>/local/blood_navigator/ui/` is the Navigator: desktop, Marketplace, Heroes, apps in tabs, settings
- `…/ui/?app=hero_proc/proc` is one app alone, what *Pop out* opens; `&page=`, `&hero=` and `&theme=dark` are optional

The theme is light until you choose another. Theme, accent, tabs and the chosen Hero are kept in the browser. The module is 6.5 MB, 1.9 MB packed.

Ask AI goes through the domain `aimodels` of hero_router, which has the keys: none is in the page. It asks the role `pro`, and goes on to `haiku` and `expert` when that does not answer; choose another role in Settings. What takes something away waits for your confirmation, as in `hnav`.

A happ and its data come from the running service, by the calls `/local/<service>/api/<domain>/rpc` of the router that served the page. Through an open door of `hproxy` everybody is a stranger, and the router gives happs only to its own Hero and its admins. From elsewhere it needs a door with a password: `hproxy guard admin.example.com blood_navigator USER`, with the password on standard input. Who has it may do all that this Hero may, in the terminal too.

Not in the browser: voice, files and Markdown, and starting other programs. *Books* opens the happ of `blood_doc_generator`.

## Start from a folder

```bash
hnav .                                   # all that is in this folder: happs, flows and screens
hnav ~/hero/code/hero_demos/flows        # flows, run on hero_reflex, alone or in order
hnav flows/setup/2_make.hflow            # one flow, with its helpers and inputs
hnav --check .                           # only say what is wrong in it, without a window
```

`hnav` looks at what is in the folder and opens what fits. Nothing has to be registered, imported or built. Try it with
`hnav examples/folder`. **How to lay out your folders, and in what order things run, is in
[chapter 9 of the specs](docs/blood_navigator_specs/09_start_from_a_folder.md).**

## Other Heroes

```bash
hnav connect init                        # here: a link that lets somebody in, once, for an hour
hnav connect init planet green --hero local,root   # a link for each of two Heroes; the secrets begin with planet-green
hnav connect 'hero://pair/v1/…'          # there: use it; you are a full admin of this Hero
hnav connect list                        # the Heroes you can reach
hnav --hero berlin                       # the Navigator with the happs of berlin
hnav berlin:hero_proc/proc               # one happ of it
```

The bar on top of each window says which Hero it is. The page *Heroes* does the same with buttons. All of it is in
[chapter 12 of the manual Hero in Blood](https://forge.ourworld.tf/blood_code/blood_home).

## Happs

A happ is a folder of `.hview` screens. `hnav` opens one in a window of its own, without a browser:

```bash
hnav --app hero_planner/planner                   # out of the program that runs
hnav --app hero_proc/proc --page jobs --light
hnav --app ~/hero/code/hero_proc/services/hero_proc/happs2/proc    # a folder, while you write it
```

**The happs for this Navigator are in the programs of their services**, from `services/<service>/happs2/<happ>/` of
their repos. (`happs/` beside it holds those for the Rust Navigator.) *Marketplace* lists all that the running programs
carry, and opens them. It asks hero_router: `services.happ_list(req={hero="", kind="happs2"})` for the list,
`services.metadata_pack` for the files, which must fit their hash. No checkout is needed. A service that starts or stops
shows in the list by itself.

- `planner`, in `blood_planner`, looks and works like the native `blood_planner`. Not in it: speaking to-dos in, and choosing a file in a dialog.
- `proc` and `terminal`, in `hero_proc`, and `router` and `vaults`, in `hero_router`, are the screens of these services, unchanged.

Drawn natively here, and more than in the browser version:

- `LogView`: find in the lines, wrap, follow, copy, keys and wheel.
- `DagGraph`: zoom, drag, fit, arrows and states.
- `Graph3D`: a graph in space that finds its own shape: lit spheres in three ranks, links with sparks along them, a card beside the pointer. Drag turns it, Shift or the right button moves it, the wheel zooms, a click picks and a double one opens. A node also takes `ring`, `tip`, `marker` and `muted`. The engine is `lib/graph3d`; `examples/test/graph3d_test.py` uses it on the map of hero_reflex.
- `CodeEditor`: the colors of the language (Markdown, hflow, hview, TOML, Makefile, Blood and others), line numbers, undo, copy and paste. `Tree`: folders open with a press, also those that are read only then (`lazy`, `expanded`). `checks=true` gives boxes, where a folder stands for all in it, and `menu n` a menu for the right button.
- `SearchSelect`: type to find, one or many.
- `Table` with `multi=true`: a `bulk` section says what can be done with the ticked rows.
- `lines="open"` on a box: the lines of all texts in it stand further apart.

What is a word of the language, and what an element does, is in the Hero Navigator manual (`docs/hero_navigator_manual`, chapters 5 to 7 and 13).
