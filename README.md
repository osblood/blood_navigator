# Blood Navigator (`blood_navigator`)

A clean-slate native GPU Hero Navigator written in **Blood (`0.0.25`)** and built directly on **BloodHeroUI (`hero.*` / PoraUI `v0.2.0`)**.

- **No backwards compatibility** with the legacy Rust/Blitz HTML/CSS DOM or legacy El/hview HTML lowering: hview itself runs, drawn natively by `happ`.
- **Full BloodHeroUI coverage**: Display, Buttons & Navigation, Forms & Inputs, Overlays & Pickers, Colors, Dates & Time, and Charts & DataViz.
- **New `hflow_ui` language**: Declarative UI & flow language mapping directly to BloodHeroUI components.
- **Redone `books` library**: Native Blood Books catalog, Markdown parser, full-text search, bookmarks, and split GPU reader.
- **Redone `browser` library**: Native multi-tab Blood Browser with zero untrusted client JS, clean HTML/Markdown reader, history, and bookmarks.
- **External `hero_router` & `hero_proc`**: Relies on the system Rust daemons via `router_client` with graceful standalone fallback.
- **No Office components**: Office editing lives in [`blood_office`](https://forge.ourworld.tf/blood_code/blood_office).

## Workspace Layout

| Package | Purpose |
|---|---|
| `hflow_ui` | Clean-slate hflow UI language parser, reactive runtime, and BloodHeroUI renderer |
| `happ` | Runs a happ (a folder with `happ.otoml` and `.hview` screens) natively: language, queries, streams, tables, boards, terminal |
| `books` | Native Blood Books library, Markdown parser, and split reader |
| `browser` | Native Blood multi-tab Browser, HTML/Markdown cleaner, history, and bookmarks |
| `router_client` | Socket discovery and JSON-RPC client for external Rust `hero_router` & `hero_proc` |
| `examples` | The happs `planner`, `proc`, `router`, `terminal` and `vaults`, and `test/`, which uses them on the live services |
| `app` | Main `blood_navigator` desktop shell, UI Studio, System Explorer, Settings, capture & harness tests |
| `docs/blood_navigator_specs/` | 8-chapter ebook specification (`hdocs check docs/blood_navigator_specs`) |

## Quick Start

```bash
make check       # Type-check, lint, and run all unit & hostless UI workflow tests
make build       # Build native desktop binary at target/blood_navigator
make snap        # Capture headless GPU PNG screenshots in target/snaps/
make run         # Launch Blood Navigator
make test-live   # Use the happs of examples/ on the running services of this Hero
make docs-check  # Validate ebook specifications
```

## Happs

A happ is a folder of `.hview` screens. `hnav` opens one in a window of its own, without a browser:

```bash
hnav --app ~/hero/code/blood_navigator/examples/planner
hnav --app ~/hero/code/blood_navigator/examples/proc --page jobs --light
```

They are also on the desktop of `hnav`, after *Happs*. Their data comes from the services of this Hero, over hero_router:
the planner needs `blood_planner` to run.

- `examples/planner` looks and works like the native `blood_planner`. Not in it: speaking to-dos in, and choosing a file in a dialog.
- `examples/proc`, `router`, `terminal` and `vaults` are the screens of these services, unchanged.

Drawn natively here, and more than in the browser version:

- `LogView`: find in the lines, wrap, follow, copy, keys and wheel.
- `DagGraph`: zoom, drag, fit, arrows and states.
- `CodeEditor`: line numbers.
- `SearchSelect`: type to find, one or many.
- `Table` with `multi=true`: a `bulk` section says what can be done with the ticked rows.
- `lines="open"` on a box: the lines of all texts in it stand further apart.

What is a word of the language, and what an element does, is in the Hero Navigator manual (`docs/hero_navigator_manual`, chapters 5 to 7 and 13).
