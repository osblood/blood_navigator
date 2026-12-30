# Verification, Headless Capture, and Debugging Plan

Blood Navigator uses a three-tier verification strategy so every package, workflow, and rendered pixel is verified deterministically before release.

## Tier 1: Unit and Hostless UI Workflow Tests (`hero.scene.Harness`)

Every workspace package (`hflow_ui`, `browser`, `router_client`, `app`) ships `*_tests.blood` tests run via `blood test --guard`:

- **`hflow_ui`**: Lexer/parser round-trips, error diagnostics, state interpolation, action execution, and rendering all 7 BloodHeroUI widget categories inside `hero.scene.Harness`.
- **Books**: the reader is tested in `blood_lib` (`docs_view`), and in the window by `examples/test/books_test.py`.
- **`browser`**: Multi-tab lifecycle (new/switch/close), back/forward history stack, bookmark toggling, HTML/Markdown cleaning, and interactive address bar workflows in `hero.scene.Harness`.
- **`router_client`**: Socket path resolution, offline fallback behavior, and RPC envelope serialization.
- **`app`**: Full end-to-end Navigator workflows in `hero.scene.Harness` — switching across Desktop, UI Studio, Books, Browser, System Explorer, and Settings; toggling Light/Dark themes; opening and selecting from the Command Palette; opening and closing the Notifications Drawer; editing and running a live `.hflow` view.

## Tier 2: Headless GPU PNG Snapshots (`hero.capture`)

The `blood_navigator` binary supports `--scene <name> --theme <light|dark> --snap <file.png>` via `hero.capture`:

- Captures real GPU-rendered PNG screenshots of:
  - `desktop` (Dark & Light)
  - `studio` (BloodHeroUI Component Showcase & hflow Playground)
  - `books` (the shelf of the Books reader)
  - `browser` (Multi-tab Browser)
  - `system` (External Router/Proc Explorer)
  - `settings` (Appearance & Configuration)
- Every generated PNG is visually inspected to verify alignment, contrast, typography, chart rendering, and absence of clipping or overlap.

## Tier 3: Live Window Debugging (`lib/ui_debug`)

`app/main.blood` wires `lib/ui_debug` and `lib/command_line` so launching `blood_navigator --debug <name>` exposes live accessibility inspection, element clicks, keyboard input, resize checks, and screenshots over the standard `blood_ui` debug protocol (`/skill:blood_ui_debug`).

## Tier 4: Happs on the Live Services (`make test-live`)

The tests in `examples/test/` open the happs out of sight and use them on the running services of this Hero. They take each happ out of the program that carries it; with `HAPPS2=disk` from its source, before it is built:

- `tour_test.py` opens every page and presses nothing. A page fails on a refused call, a problem in the happ or a fault in the layout.
- `walk_test.py` looks for things, sorts, and opens forms and shuts them again. It saves nothing.
- `control_test.py` operates the controls: a job, a run with an order and a schedule from their forms, the log view, the graph, the playground, the benchmark.
- `use_test.py` filters, sorts and opens rows and menus, and does the whole life of a job and a session of its own.
- `apps_test.py` uses the happs that came over from Hero Navigator: it reads a book, makes and removes a contact, and opens a deal, a repository and a flow.
- `terminal_test.py` works in a real shell: typing, colours, a full-screen program, Ctrl+C.
- `planner_test.py` does with the planner happ what the test of the native planner does.
- `desktop_test.py` opens a happ from the desktop of `hnav`.
- `folder_test.py` opens `examples/folder`, runs its flows alone and in order, and opens its happ and its screen. It needs only hero_router and hero_reflex.

What a test makes is called `test_...`, and is gone after it.

`hnav --check FOLDER...` reads happs without a window or a service, and says what is wrong in them as `file:line what`: an unknown component, property, event or slot, or an `empty` in the wrong place. Run it first; it takes a second for every happ there is. A folder with flows in it can be given too: those are checked by hero_reflex, which then has to run ([chapter 9](09_start_from_a_folder.md)).

A test needs the services of its happs to run.
