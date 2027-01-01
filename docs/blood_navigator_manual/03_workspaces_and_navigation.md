# Workspaces, Views, and Shortcuts

Blood Navigator organizes every daily task into eleven focused screens along the left navigation rail, backed by browser-style app tabs, a global Command Palette, and a session Notifications drawer.

## Navigation Rail and Top Bar

The shell has three permanent landmarks:

- **Left Navigation Rail**: Switches between **Desktop**, **Ask AI**, **Marketplace**, **Heroes**, **UI Studio**, **Files**, **Markdown**, **Books**, **Browser**, **System**, and **Settings**. The bottom section provides quick access to **Commands**, **Notifications** (with an unread count badge), and the **Dark / Light mode** toggle. Enable **Compact navigation rail** in Settings to collapse the rail to icons.
- **Top Breadcrumb & Hero Bar**: Displays your current location (`Blood Navigator > Screen`), the active Hero pill (**This Hero (local)** or **Hero `<name>`** — click to switch Heroes), and the **Commands** button.
- **Floating Ask AI Bubble**: Appears in the bottom-right corner on every screen except full-screen Ask AI, opening the docked Ask AI drawer in place.

## Command Palette (`Ctrl+K` / `Cmd+K`)

The Command Palette filters every workspace, sample `.hflow` app, and appearance toggle by keyword and supports full keyboard navigation (`Up`/`Down`, `Enter`, `Esc`).

<!-- mdbooklet:image width="100%" align="center" caption="The Command Palette overlay triggered with Ctrl+K / Cmd+K, providing keyboard-first navigation to every screen and sample app." -->
![Command Palette overlay](img/palette_dark.png)

## Browser-Style App Tabs and Blood Office

When **Open apps in tabs** is enabled in Settings, launching a happ, `.hflow` workspace, or **Blood Office** adds a tab bar across the top of the window (`Desktop`, plus one tab per open app):

- **Switch Tabs**: Click any tab or press `Ctrl+Tab` / `Ctrl+Shift+Tab`.
- **Close a Tab**: Click its `×` button or press `Ctrl+W` (`Cmd+W` on macOS).
- **Pop Out**: Click the pop-out icon on a tab to launch that app in its own dedicated window (`hoffice` for Blood Office, or a standalone `hnav --app` window for happs).
- **Live Blood Office Bridge**: The native **Office** tab connects directly over `local/blood_office/rpc_bin.sock` to browse, create, and edit `.docx` documents, `.xlsx` spreadsheets, and `.pptx` presentations — refreshing automatically when Ask AI edits the active document.

<!-- mdbooklet:image width="100%" align="center" caption="The in-window Blood Office tab displaying a live Word document over binary RPC, complete with outline headings, Markdown block appending, and one-click pop-out to hoffice." -->
![Blood Office tab inside Blood Navigator](img/office_tab_light.png)

## Marketplace and Multi-Hero Switching

### Marketplace

The **Marketplace** screen queries `hero_router` (`services.happ_list` with `kind="happs2"`) and lists every native happ bundled inside the running services of the currently selected Hero.

- No Git checkout is needed — `hnav` fetches the happ bundle directly from the service's verified metadata pack (`services.metadata_pack`) or directly from `rpc_bin.sock` on local services.
- Use the search box to filter by service name, happ title, description, or group, or click **Refresh** to reload. Running services appear and disappear automatically as they start or stop.

### Heroes

The **Heroes** screen manages remote Hero connections through `hero_router`'s remoting domain:

- **Choose a Hero from any screen**: Click the Hero button on the top bar. All Heroes that answer are in the list, and one click takes you to the Desktop of that one.
- **Switch Active Hero**: Click **Use `<name>`** on any reachable Hero card. Your Marketplace, Desktop happs, and top bar immediately switch to that Hero (saved in `~/.config/hero-blood/hero`).
- **Join Another Hero**: Paste a `hero://pair/v1/KEY/SECRET` invitation link, give the Hero a short local name (such as `berlin`), set your display identity, and click **Join**. A click on such a link in a mail or a browser opens this page with the link filled in.
- **Let Somebody In**: Type a few words to know it by, such as `planet green`, and click **Make a link** to generate a single-use, 1-hour full-admin invitation link and copy it to your clipboard. The secret begins with your words, and a random part follows, because the words alone could be guessed.

## Built-In Workspaces

### Books

The **Books** workspace embeds the native `docs_view` reader (shared with `hdocs_ui`) to read every manual, spec, and ebook on your Hero directly from Markdown source or compiled ebooks.

- Browse all collections by repo or filter by title.
- Read with a collapsible chapter sidebar, **Search this book** full-text filter, per-page reading progress tracker, bookmark star, and zoom controls (`-`, `100%`, `+`).
- Your last reading position is automatically preserved when you close `hnav`.

<!-- mdbooklet:image width="100%" align="center" caption="The built-in Books reader displaying the Blood Navigator Specifications with chapter sidebar, search filter, reading progress, bookmark toggle, and zoom controls." -->
![Built-in Books reader](img/books_reader_light.png)

### Hero Browser

**Hero Browser** is a native multi-tab reader for `hero://` internal pages and cleaned HTML/Markdown documents.

- **Zero Untrusted Client JavaScript**: External HTML has `<script>` and `<style>` stripped and is rendered strictly with native BloodHeroUI typography, cards, lists, and links.
- Includes back/forward/reload navigation, bookmarks bar (`Hero Start`, `Hero Docs`, `Hero Router`, `About Navigator`), browsing history, and a **Site Info** shield indicator.

<!-- mdbooklet:image width="100%" align="center" caption="Native multi-tab Hero Browser displaying hero://start with zero client JavaScript, active tracker shield, and Quick Launch bookmarks." -->
![Native Hero Browser](img/browser_light.png)

### Markdown Studio

**Markdown Studio** provides a distraction-free native Markdown authoring environment with three layout modes: **Split**, **Edit**, and **Preview**.

- Formatting toolbar inserts headings (`H1`, `H2`), **Bold**, `Code`, Callouts (`[!NOTE]`, `[!TIP]`), lists, task checkboxes, GFM tables, and horizontal rules.
- Live word/line counter, toggleable **TOC** outline, and instant native preview on the right pane.

<!-- mdbooklet:image width="100%" align="center" caption="Markdown Studio in Split mode showing live syntax-highlighted source on the left and native BloodHeroUI rendering on the right." -->
![Markdown Studio split view](img/markdown_light.png)

### UI Studio

**UI Studio** is both a live `.hflow` Playground and an interactive 12-tab gallery exercising every BloodHeroUI and composite widget family: **Playground**, **Display**, **Buttons**, **Forms**, **Overlays**, **Colors**, **Charts**, **Dev/Reflex**, **Blocks/Viz**, **Rich**, **HTML/CSS**, and **Identity**.

<!-- mdbooklet:image width="100%" align="center" caption="UI Studio Charts showcase in Dark mode demonstrating native GPU Line, Area, Bar, and Radar charts." -->
![UI Studio Charts showcase](img/studio_dark.png)

### Files

The **Files** workspace browses your local filesystem in **List** or **Grid** view with breadcrumb navigation, quick filtering, folder/Markdown creation, rename, duplicate, delete, and path copy. Selecting a file hands it directly to the matching tool:

- `.docx`, `.xlsx`, `.pptx` → opens in **Blood Office**
- `.md` → opens in **Markdown Studio**
- Book folder (`booklet.toml`) → opens in **Books**
- `.hflow` → opens in **UI Studio Playground**
- `.html` → opens in **UI Studio HTML/CSS**

<!-- mdbooklet:page-break -->

## Keyboard Shortcuts Reference

| Shortcut | Scope | Action |
|---|---|---|
| `Ctrl+K` / `Cmd+K` | Global (when not in App Tab) | Open or focus the **Command Palette** |
| `Ctrl+/` / `Cmd+/` | Global (except full Ask AI) | Toggle the docked **Ask AI** right-side drawer |
| `Alt+V` (`Option+V`) | Ask AI screen or drawer (desktop) | Start/stop voice recording or Talk Mode hotkey |
| `Ctrl+Tab` / `Ctrl+Shift+Tab` | When app tabs are open | Cycle forward or backward through open app tabs |
| `Ctrl+W` / `Cmd+W` | Active App Tab | Close the current app tab |
| `F11` | Global | Toggle OS fullscreen window mode |
| `Enter` | Files workspace | Open the selected file or folder |
| `Backspace` | Files workspace | Navigate up to the parent directory |
| `Esc` | Overlays / Fullscreen `.hflow` / Toasts | Close active overlay, exit fullscreen app to Desktop, or dismiss newest toast |

<!-- mdbooklet:page-break -->
