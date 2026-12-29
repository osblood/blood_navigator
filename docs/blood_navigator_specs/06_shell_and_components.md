# Navigator Shell and Core Non-Office Components

The `app` package (`namespace navigator`) assembles the complete **Blood Navigator** desktop workspace using BloodHeroUI (`hero.*`) and the workspace libraries (`hflow_ui`, `browser`, `router_client`) and the shared reader `docs_view`.

## Shell Layout

Blood Navigator uses a cohesive multi-pane desktop shell:

1. **Left Navigation Rail**:
   - Workspace switcher for all core surfaces:
     - **Desktop** (App Launcher, Quick Stats, Active Node status, Recent items)
     - **UI Studio** (Interactive BloodHeroUI Component Showcase covering all 7 categories + live `.hflow` editor & runner)
     - **Books** (the reader `docs_view`)
     - **Browser** (Native `browser` multi-tab web & Hero page reader)
     - **System** (External `hero_router` & `hero_proc` Explorer: services, domains, OpenRPC inspector, jobs)
     - **Settings** (Appearance/Theme/Skin, Heroes/Peers, Notifications, Desktop, About)
   - Theme quick-toggle (Light / Dark / BloodRed / Default accent).
   - Command Palette trigger (`Ctrl+K`) and Notifications bell badge.
2. **Top Header Toolbar**:
   - Breadcrumbs showing current screen & sub-context (`hero.breadcrumbs`).
   - Global quick-search trigger (`hero.button` + `hero.kbd`).
   - Router connection status chip (`hero.chip`: Connected / Standalone).
3. **Main Content Stage**:
   - Renders the active screen with responsive layout and `hero.scroll_shadow`.
4. **Overlay Layer (Root Stack Last)**:
   - **Command Palette** (`hero.command_palette`) for instant screen switching, theme toggling, opening books, or launching `.hflow` views.
   - **Notifications Drawer** (`hero.drawer`) showing system alerts, router events, and action history.
   - **Toasts** (`hero.toast`) for non-blocking feedback on every user action.
   - **Confirmation Alert Dialog** (`hero.alert_dialog`) for destructive actions (e.g. clearing browser history).

## Remade Non-Office Components

All relevant non-office components from the legacy Navigator are remade cleanly on BloodHeroUI:

- **Desktop & App Launcher**: Card grid of pinned h-apps (including built-in `.hflow` apps like *System Metrics*, *Task Board*, *Deploy Checklist*, *Service Console*) plus live KPI sparklines and charts.
- **UI Studio & hflow Playground**:
  - Tabbed interactive gallery exercising **every BloodHeroUI category**: Display, Buttons & Navigation, Forms & Inputs, Overlays & Pickers, Colors, Dates & Time, and Charts (Line, Area, Bar, Pie, Donut, Radar, Radial Gauge, Sparkline).
  - Live `.hflow` source editor (`hero.text_area`) with instant parse diagnostics and live BloodHeroUI preview.
- **System Explorer**: Inspects the external `hero_router` catalog and `hero_proc` services/jobs (when running) or displays an interactive local snapshot in standalone mode.
- **Settings**: Multi-section settings panel with live theme/skin switching (`Light`/`Dark`, `BloodRed`/`Default`), custom accent color picker (`hero.color_swatch_picker`), density slider, and diagnostics.
