# Architecture and System Explorer

Blood Navigator is a clean-slate Blood desktop client built directly on BloodHeroUI (`hero.*`). It never embeds `hero_router`, `hero_proc`, or a web browser engine; instead, it renders every screen natively on the GPU and talks to system Hero daemons over local Unix sockets or `hero_router` RPC routes.

## Subsystem Map

The diagram below maps the packages and responsibilities inside `blood_navigator`.

```mindmap
# Blood Navigator
- Shell & Entry Points
  - hnav (Native GPU Desktop)
  - web (WASM Browser Edition)
  - Desktop, Tabs, Marketplace & Heroes
  - Ask AI, Voice, Files, Markdown & Studio
- Native Libraries (lib/)
  - happ (happs2 / .hview Engine)
  - hflow_ui (Declarative UI Runtime)
  - router_client & hero_capture
- External Hero Services
  - hero_router (Routing, Peers, AI)
  - hero_proc (Processes & Jobs)
  - hero_reflex (Flow Checks & Runs)
  - blood_office (Binary RPC Office)
```

## External Daemon Discovery and System Explorer

At startup, `router_client` probes `$PATH_SOCKETS` (typically `~/hero/var/sockets`) for `local/hero_router` and `local/hero_proc`, enumerates every running local service (`rpc.sock` and `rpc_bin.sock`), and builds a live snapshot for the shell.

Open **System** in the navigation rail to inspect the live environment without leaving Navigator:

- **Connection Status**: Shows **Connected** or **Standalone**, individual health chips for `hero_router` and `hero_proc`, and the active sockets root path.
- **OpenRPC Endpoint & JSON-RPC Request Builder**: Enter a **Service**, **Domain**, and **Method** to preview the canonical route (`/local/<service>/api/<domain>/rpc`) and construct a ready-to-copy JSON-RPC 2.0 envelope.
- **Discovered Services & Background Jobs**: Lists every local service with its socket capabilities (`rpc.sock` / `rpc_bin.sock`) alongside active `hero_proc` background jobs.

<!-- mdbooklet:image width="100%" align="center" caption="System Explorer in Dark mode showing connected hero_router and hero_proc status, the OpenRPC Endpoint & JSON-RPC Request Builder, and discovered local services." -->
![System Explorer showing router status, RPC builder, and discovered services](img/system_dark.png)

<!-- mdbooklet:page-break -->

## Desktop App vs. Browser Edition

Blood Navigator ships from the same Blood codebase in two forms:

| Feature | Native App (`hnav`) | Browser Edition (`/local/blood_navigator/ui/`) |
|---|---|---|
| **Runtime** | Native GPU binary installed in `~/hero/bin/hnav` | WebAssembly bundle (`make install-web`) served by `hero_router` |
| **Desktop, Marketplace, Heroes, UI Studio, System, Settings** | Full support | Full support |
| **In-Window App Tabs & Pop-Out** | Tabs inside `hnav` or standalone native windows | Tabs in the page or single-app URL (`?app=hero_proc/proc`) |
| **Ask AI** | OpenRouter or local OpenAI-compatible server + Voice (STT/TTS) | Uses `hero_router` `aimodels` roles (keys stay on the router; no voice) |
| **Files, Markdown Studio** | Full local filesystem access | Desktop-only (not available inside browser sandbox) |
| **Books** | Native `docs_view` reader built into `hnav` | Opens the `blood_doc_generator` Books happ |
| **Folder Mode (`hnav .`) & Local App Launch** | Full support | Desktop-only |

## Happs, `.hflow` Views, and Folder Mode

Blood Navigator supports three declarative UI and automation formats natively:

| Format | Where It Lives | How Navigator Runs It |
|---|---|---|
| **Happs (`happs2`)** | Bundled inside running service binaries (`services/<svc>/happs2/<happ>/`) or opened from disk (`happ.otoml` + `.hview`) | Rendered natively by `lib/happ` with concurrent RPC calls, live SSE streams, tables, boards, log viewers, DAG graphs, and terminal panes. |
| **Declarative `.hflow` Views** | Standalone `view "..." { ... }` files or built-in Desktop samples | Parsed and executed by `lib/hflow_ui` with reactive state bindings, charts, forms, and action dispatch. |
| **Folder Mode (`hnav FOLDER`)** | Any local repo or task folder containing `happs2/`, `flows/`, `hflow_tests/`, or `.hflow` screens | Scans up to 7 folders deep, orders numbered flows (`01_`, `02_`, `90_` cleanup) numerically, validates flows via `hero_reflex`, reads `inputs.toml`, and runs single flows or full ordered series. |

> **Note:** `blood_navigator` is a pure UI client (`services = []` in `hero_repo.toml`) and exposes no server-side OSchema domains of its own. All service data and schemas come dynamically from the running Hero services it connects to.

<!-- mdbooklet:page-break -->
