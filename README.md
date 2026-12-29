# Blood Navigator (`blood_navigator`)

A clean-slate native GPU Hero Navigator written in **Blood (`0.0.25`)** and built directly on **BloodHeroUI (`hero.*` / PoraUI `v0.2.0`)**.

- **No backwards compatibility** with the legacy Rust/Blitz HTML/CSS DOM or legacy El/hview HTML lowering.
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
| `books` | Native Blood Books library, Markdown parser, and split reader |
| `browser` | Native Blood multi-tab Browser, HTML/Markdown cleaner, history, and bookmarks |
| `router_client` | Socket discovery and JSON-RPC client for external Rust `hero_router` & `hero_proc` |
| `app` | Main `blood_navigator` desktop shell, UI Studio, System Explorer, Settings, capture & harness tests |
| `docs/blood_navigator_specs/` | 8-chapter ebook specification (`hdocs check docs/blood_navigator_specs`) |

## Quick Start

```bash
make check       # Type-check, lint, and run all unit & hostless UI workflow tests
make build       # Build native desktop binary at target/blood_navigator
make snap        # Capture headless GPU PNG screenshots in target/snaps/
make run         # Launch Blood Navigator
make docs-check  # Validate ebook specifications
```
