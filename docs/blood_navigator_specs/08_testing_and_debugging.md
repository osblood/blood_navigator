# Verification, Headless Capture, and Debugging Plan

Blood Navigator uses a three-tier verification strategy so every package, workflow, and rendered pixel is verified deterministically before release.

## Tier 1: Unit and Hostless UI Workflow Tests (`hero.scene.Harness`)

Every workspace package (`hflow_ui`, `books`, `browser`, `router_client`, `app`) ships `*_tests.blood` tests run via `blood test --guard`:

- **`hflow_ui`**: Lexer/parser round-trips, error diagnostics, state interpolation, action execution, and rendering all 7 BloodHeroUI widget categories inside `hero.scene.Harness`.
- **`books`**: Markdown-to-block parsing, catalog filtering, full-text search, chapter navigation, bookmark toggling, and interactive reader clicks in `hero.scene.Harness`.
- **`browser`**: Multi-tab lifecycle (new/switch/close), back/forward history stack, bookmark toggling, HTML/Markdown cleaning, and interactive address bar workflows in `hero.scene.Harness`.
- **`router_client`**: Socket path resolution, offline fallback behavior, and RPC envelope serialization.
- **`app`**: Full end-to-end Navigator workflows in `hero.scene.Harness` — switching across Desktop, UI Studio, Books, Browser, System Explorer, and Settings; toggling Light/Dark themes; opening and selecting from the Command Palette; opening and closing the Notifications Drawer; editing and running a live `.hflow` view.

## Tier 2: Headless GPU PNG Snapshots (`hero.capture`)

The `blood_navigator` binary supports `--scene <name> --theme <light|dark> --snap <file.png>` via `hero.capture`:

- Captures real GPU-rendered PNG screenshots of:
  - `desktop` (Dark & Light)
  - `studio` (BloodHeroUI Component Showcase & hflow Playground)
  - `books` (Split Books Reader)
  - `browser` (Multi-tab Browser)
  - `system` (External Router/Proc Explorer)
  - `settings` (Appearance & Configuration)
- Every generated PNG is visually inspected to verify alignment, contrast, typography, chart rendering, and absence of clipping or overlap.

## Tier 3: Live Window Debugging (`lib/ui_debug`)

`app/main.blood` wires `lib/ui_debug` and `lib/command_line` so launching `blood_navigator --debug <name>` exposes live accessibility inspection, element clicks, keyboard input, resize checks, and screenshots over the standard `blood_ui` debug protocol (`/skill:blood_ui_debug`).
