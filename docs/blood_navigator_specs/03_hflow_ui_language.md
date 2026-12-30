# The New hflow UI Language

The `hflow_ui` package defines a **brand-new declarative UI and flow language** built from the ground up for BloodHeroUI (`hero.*`). There is **no backwards compatibility** with the legacy Rust `hview`/El HTML/CSS syntax.

**Two languages have the ending `.hflow`.** This one starts with `view "..." {` and is a screen. A file that starts with `flow name "..."` is a flow of hero_reflex, which does work and has no screen of its own. `hnav` tells them apart by that first word ([chapter 9](09_start_from_a_folder.md)).

This is the language of the UI Studio. Screens that are happs are written in hview, and are run by the package `happ` (see the README).

## Design Philosophy

1. **Native BloodHeroUI First**: Every UI node in `hflow_ui` maps directly to a BloodHeroUI component or layout primitive — no HTML tags, no CSS cascade, no `VNode` DOM translation.
2. **Pure Blood Runtime**: The lexer, parser, AST, reactive state store, expression evaluator, and renderer are written in pure Blood with `caps: []` so any `.hflow` view can be parsed, validated, rendered, and tested deterministically without OS I/O.
3. **Unified State, Actions, and Flows**: State variables, computed bindings, local state mutations, and external `hero_router` RPC / flow actions live in one concise document.
4. **Complete Widget Coverage**: All 7 BloodHeroUI widget families — including charts, tables, pickers, overlays, dates, and colors — are native nodes in the language.

## Document Structure

An `hflow_ui` document defines a screen (`view`) with metadata, state, actions, and a component tree:

```text
view "System Metrics" {
    state count = 0
    state query = ""
    state dark_mode = true
    state active_tab = 0
    state progress = 68

    action increment {
        set count = count + 1
        toast "Counter incremented"
    }

    action reset {
        set count = 0
        toast "Reset complete"
    }

    page {
        col(gap: 16) {
            row(gap: 12) {
                typography(text: "System Metrics", role: "title")
                chip(label: "Live", color: "success")
            }
            search_field(key: "q", hint: "Filter metrics...", bind: "query")
            row(gap: 8) {
                button(key: "inc", label: "Increment ({{count}})", icon: "plus", color: "accent", on_press: "increment")
                button(key: "rst", label: "Reset", color: "default", on_press: "reset")
            }
            progress_bar(key: "p", label: "Cluster Health", value: "{{progress}}")
            switch(key: "dm", label: "Dark Mode", bind: "dark_mode")
            tabs(key: "t", items: ["Overview", "Charts", "Logs"], bind: "active_tab")
        }
    }
}
```

## Core Language Elements

### Declarations

| Construct | Syntax | Semantics |
|---|---|---|
| View Header | `view "<Title>" { ... }` | Root screen declaration |
| State | `state <name> = <literal>` | Typed reactive state (`Str`, `Int`, `Float`, `Bool`, `List`) |
| Action | `action <name> { <stmt>... }` | Named handler triggered by widget events |
| RPC Call | `rpc "<service>.<domain>.<method>"` | Emits an external `hero_router` RPC effect to the host |
| Toast | `toast "<message>"` | Emits a BloodHeroUI toast notification |
| Navigate | `navigate "<target>"` | Switches screen or route in the Navigator host |
| Set State | `set <name> = <expr>` | Updates reactive state (`+`, `-`, `!`, literals, interpolation) |
| Toggle | `toggle <name>` | Flips a boolean state variable |

### Template Interpolation

String attributes support `{{state_key}}` interpolation resolved live from the `Store` during `draw`.

### Supported Native Node Kinds

- **Layout**: `page`, `col`, `row`, `columns`, `card`, `surface`, `separator`, `scroll_shadow`, `toolbar`, `button_group`
- **Display**: `typography`, `alert`, `avatar`, `badge`, `chip`, `empty_state`, `icon`, `kbd`, `progress_circle`, `skeleton`, `spinner`, `table`
- **Buttons & Navigation**: `button`, `toggle_button`, `close_button`, `link`, `tabs`, `breadcrumbs`, `pagination`, `disclosure`, `accordion`, `tag_group`
- **Forms & Inputs**: `input`, `search_field`, `text_area`, `checkbox`, `switch`, `slider`, `number_field`, `progress_bar`, `meter`, `radio_group`, `field`, `fieldset`, `label`
- **Overlays & Pickers**: `modal`, `drawer`, `alert_dialog`, `select`, `dropdown`, `combo_box`, `autocomplete`, `popover`, `tooltip`, `command_palette`, `toast`
- **Colors & Dates**: `color_swatch`, `color_picker`, `calendar`, `date_field`, `time_field`
- **Charts**: `line_chart`, `area_chart`, `bar_chart`, `pie_chart`, `donut_chart`, `radar_chart`, `radial_chart`, `sparkline`

## Reactive Runtime (`hflow_ui.Runtime`)

- **`parse(source: str) -> Result<Document, ParseError>`**: Lexes and parses `.hflow` text with line/column diagnostics.
- **`Runtime.from_doc(doc: Document)`**: Initializes the reactive `Store`, collection states, chart states, and overlay states.
- **`Runtime.dispatch(event: Event) -> Vec<HostEffect>`**: Applies input edits, toggles, tab switches, button actions, and returns any `HostEffect` (`Toast`, `Navigate`, `RpcCall`) for the Navigator shell to execute.
- **`hflow_ui.render(rt: Runtime, t: hero.theme.Theme, mut v: ui.View<Msg>, send: (move Event) -> Msg)`**: Renders the entire `Document` directly into BloodHeroUI calls with deterministic keys.
