# BloodHeroUI Framework and Full Component Surface

Blood Navigator is built natively on **BloodHeroUI** (`v0.2.0`, packages `hero.core`, `hero.theme`, `hero`, `hero.scene`, `hero.capture` from `https://github.com/Porabuild/PoraUI.git`).

## Execution Model

Blood Navigator follows BloodHeroUI's deterministic Elm-style architecture:

- **`Model`**: Owns the resolved `hero.theme.Theme`, active screen, shell navigation state, `hflow_ui` runtime state, `docs` (the reader), `browser` state, `router_client` state, overlay states, and collection/chart states.
- **`draw(s: Model, mut v: ui.View<Msg>)`**: Pure rendering pass that reads `Model` and emits BloodHeroUI components with **stable keys**.
- **`on(mut s: Model, move msg: Msg, mut cmds: ui.Cmds<Msg>)`**: Single state transition point handling every user interaction, picker event, list event, chart event, and async command.
- **Desktop Entry**: `pub fn main() -> u8` provides `ui.WindowHost` and launches `ui.app.run(...)` (or `ui_debug` when `--debug` is passed, or `hero.capture` when `--scene` / `--snap` is passed).

## Theme, Skin, and Token System

- Themes are resolved outside `draw` and cached in `Model`:
  - `hero.theme.Theme.light()` / `hero.theme.Theme.dark()`
  - `hero.theme.Theme.skin(.Dark, .BloodRed)` (BloodHeroUI signature dark crimson palette)
  - `hero.theme.Theme.skin(.Light, .BloodRed)` / `.Default`
- Runtime theme customization edits `hero.theme.ThemeDocument` and re-resolves into `Model.theme`.
- Semantic colors use `hero.core.Color` (`Default`, `Accent`, `Success`, `Warning`, `Danger`) and linear sRGB `hero.core.RgbaColor` bridged via `hero.ink`.
- Icons use `hero.hero_icon` with `hero.theme.IconName` variants and accessible labels.

## Complete BloodHeroUI Component Coverage

Blood Navigator exposes and exercises **all 7 component categories** of BloodHeroUI, both in the Navigator's own UI and via the `hflow_ui` declarative runtime:

| Category | Components |
|---|---|
| **Display (13)** | `alert`, `avatar`, `card`, `empty_state`, `hero_icon`, `progress_circle`, `scroll_shadow`, `separator`, `skeleton`, `spinner`, `surface`, `table`, `typography` |
| **Buttons & Navigation (17)** | `accordion`, `badge`, `breadcrumbs`, `button`, `button_group`, `chip`, `close_button`, `disclosure`, `disclosure_group`, `kbd`, `link`, `pagination`, `tabs`, `tag_group`, `toggle_button`, `toggle_button_group`, `toolbar` |
| **Forms & Inputs (19)** | `checkbox`, `checkbox_group`, `field`, `fieldset`, `form`, `input`, `input_group`, `input_otp`, `label`, `list_box`, `meter`, `number_field`, `progress_bar`, `radio_group`, `search_field`, `slider`, `switch`, `switch_group`, `text_area` |
| **Overlays & Pickers (12)** | `alert_dialog`, `autocomplete`, `combo_box`, `command_palette`, `drawer`, `dropdown`, `hover_card`, `modal`, `popover`, `select`, `toast`, `tooltip` |
| **Colors (6)** | `color_area`, `color_field`, `color_picker`, `color_slider`, `color_swatch`, `color_swatch_picker` |
| **Dates & Time (7)** | `calendar`, `calendar_year_picker`, `date_field`, `date_picker`, `date_range_picker`, `range_calendar`, `time_field` |
| **Charts & DataViz (8)** | `line_chart`, `area_chart`, `bar_chart`, `pie_chart`, `donut_chart`, `radar_chart`, `radial_chart`, `sparkline` |

## Layout and Composition Laws

1. **Stable Keys**: Every widget and container receives a deterministic, unique `key: str` so focus, springs, scroll positions, and hit-testing survive frame redraws.
2. **Ephemeral Styles**: Local `ui.Style` IDs expire after each frame and are never stored in `Model`.
3. **Collections**: `hero.Collection` lives in `Model`; search/filter/sort preserve original row indices and apply `hero.ListEvent` in `on`.
4. **Overlays Last**: Modals, drawers, alert dialogs, command palettes, and toasts are always emitted last in the root stack; `hero.OverlayState` restores focus on dismiss.
5. **Charts in Columns**: Side-by-side charts are placed inside `hero.columns`, never raw `v.row`. Chart series order stays stable so series colors remain consistent across updates.
