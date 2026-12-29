# Overview and Clean-Slate Architecture

**Blood Navigator** (`blood_navigator`) is the next-generation native GPU desktop Navigator for Hero OS, written in **Blood (`0.0.25`)** and built directly on **BloodHeroUI (`hero.*` / PoraUI `v0.2.0`)**.

This is **not** a line-by-line port of the Rust `hero_navigator`. It is a clean-slate redesign with **zero backwards compatibility** to the legacy Blitz HTML/CSS DOM, legacy El/hview HTML lowering, or embedded router/proc daemons.

## Core Architectural Decisions

| Area | Legacy Rust `hero_navigator` | New `blood_navigator` |
|---|---|---|
| Rendering Engine | Blitz HTML/CSS DOM + `winit` | Native GPU **BloodHeroUI (`hero.*`)** on `ui` + `wgpu` |
| UI Framework & Widgets | Custom HTML/CSS components + `.hview` macros | All 82+ native GPU **BloodHeroUI** components, charts, pickers, overlays, springs |
| Declarative UI Language | `hview` / El lowering to HTML/SVG `VNode` | New **hflow UI language (`hflow_ui`)** mapping natively to BloodHeroUI specs |
| Office Suite | Embedded `hero_office_components` | **Excluded** — handled by standalone `blood_office` |
| Books / Reader | Blitz HTML single-document renderer | **Completely redone** native Blood library (`books`) on BloodHeroUI |
| Web Browser | Embedded JS runner + Blitz HTML | **Completely redone** native Blood library (`browser`) on BloodHeroUI |
| Router & Process Manager | Embedded router client + tight Rust SDK coupling | **External system services** — relies on Rust `hero_router` and `hero_proc` over system sockets via `router_client`, with graceful offline fallback |

## Scope Boundaries

### Included in `blood_navigator`

1. **BloodHeroUI Runtime & Full Component Coverage**: Every component family in BloodHeroUI (`display`, `buttons`, `forms`, `overlays`, `colors`, `dates`, `charts`, layout, themes, skins, icons) is first-class in both Blood code and the declarative `hflow_ui` language.
2. **New `hflow_ui` Package**: Clean-slate lexer, parser, AST, reactive state store, expression evaluator, action dispatcher, and direct BloodHeroUI renderer.
3. **New `books` Library**: Native catalog, full-text search, hierarchical outline, structured document AST, reading progress, bookmarks, and interactive BloodHeroUI reader.
4. **New `browser` Library**: Multi-tab navigation, address bar, history, bookmarks, site controls, and clean native page reader (Markdown/HTML/Hero pages) rendered with BloodHeroUI widgets.
5. **External `router_client` Library**: Connects to the system's Rust `hero_router` and `hero_proc` via `$PATH_SOCKETS/local/hero_router/` and `lib/rpcbin` (or JSON-RPC), with clean offline mode when no daemon is running.
6. **Navigator Desktop Application (`app/`)**: Unified AppShell, sidebar navigation, Desktop/App Launcher, Command Palette, live hflow UI Studio & Component Showcase, Books, Browser, System Explorer, Settings, and Notifications.

### Explicitly Excluded

- **Office Components**: Word, Excel, and PowerPoint editing live in `blood_code/blood_office`.
- **Embedded `hero_router` or `hero_proc`**: The Navigator never embeds or replaces the Rust router or process manager; it is a pure UI client of the system services.
- **Backwards Compatibility**: Legacy `.hview` HTML tags, CSS stylesheets, and Blitz DOM contracts are intentionally dropped.

## Workspace Package Layout

```text
blood_navigator/
├── workspace.blood          # Blood 0.0.25 workspace manifest
├── package.lock             # Locked BloodHeroUI v0.2.0 + blood_lib deps
├── hero_repo.toml           # Hero fleet manifest & docs registration
├── Makefile / lib.mk        # Standard Blood build, test, snap, and push targets
├── docs/
│   ├── .collection_docs     # Collection marker ("blood_navigator")
│   └── blood_navigator_specs/
├── app/                     # Main Blood Navigator desktop app + harness & capture: the program
├── lib.own                  # Which libraries in lib/ are written here
└── lib/                     # All libraries
    ├── hflow_ui/            # Clean-slate hflow UI language & BloodHeroUI renderer
    ├── happ/                # Runs a happ (hview screens) natively
    ├── widgets/             # Composite widgets
    ├── code_color/          # The colors of code
    ├── books/               # Redone native Blood Books library & reader
    ├── browser/             # Redone native Blood Browser library & reader
    ├── router_client/       # Client for external Rust hero_router & hero_proc
    ├── hero_capture/        # Screenshots without a screen
    └── ...                  # Shared, from blood_lib with `make libs`: rpcbin, command_line, ui_debug, hero_*
```
