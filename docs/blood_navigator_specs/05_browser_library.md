# Browser Library Specification

> **Not in the Navigator for now.** Since January 2027 `hnav` has no Browser screen. The library and its tests stay in `lib/browser`.

The `browser` package is a **complete ground-up rewrite** of the Navigator web browser in pure Blood (`caps: []`) rendered natively on BloodHeroUI (`hero.*`).

## Design Principles

- **Zero Untrusted Client JavaScript**: Following Hero OS's security model, the native browser never executes untrusted JavaScript on the user's device.
- **Native BloodHeroUI Page Rendering**: Web documents (cleaned HTML, Markdown, and internal `hero://` pages) are parsed into structured native blocks and rendered using GPU BloodHeroUI components (`typography`, `card`, `link`, `alert`, `table`, `chip`, `separator`, `surface`).
- **Multi-Tab First**: Users can open, switch, duplicate, and close multiple independent browser tabs, each with its own back/forward history stack, URL, title, and reader mode settings.

## Data Model

- **`BrowserState`**:
  - `tabs: Vec<Tab>`
  - `active_tab: u64`
  - `address_input: str`
  - `bookmarks: Vec<Bookmark>`
  - `history: Vec<HistoryEntry>`
  - `reader_mode: bool`
  - `block_trackers: bool`
  - `show_bookmarks_bar: bool`
  - `active_panel: BrowserPanel` (`Page`, `History`, `Bookmarks`, `SiteInfo`)
- **`Tab`**:
  - `id: u64`, `url: str`, `title: str`, `loading: bool`, `status_code: u32`, `secure: bool`
  - `back_stack: Vec<str>`, `forward_stack: Vec<str>`
  - `page: ParsedPage`
- **`ParsedPage`**:
  - `title: str`, `description: str`, `blocks: Vec<PageBlock>`, `links: Vec<PageLink>`
  - `PageBlock` variants: `Heading`, `Paragraph`, `LinkRow`, `Notice`, `Code`, `List`, `Rule`, `StatRow`

## Built-in URL Schemes and Clean Parser

1. **`hero://start`**: Built-in start page with quick-launch bookmarks, recent history, and search box.
2. **`hero://docs` / `hero://router` / `hero://about`**: Built-in Hero OS pages rendered natively.
3. **HTML / Markdown Cleaner (`browser.parse_html`, `browser.parse_document`)**: Strips `<script>`, `<style>`, and tracking markup, extracts `<title>`, headings (`h1`–`h3`), paragraphs (`p`), links (`a`), lists (`li`), and code blocks (`pre`/`code`) into `ParsedPage`.
4. **External Fetch Hook**: When navigating to an external `https://` URL, `browser` emits a `BrowserEffect.FetchUrl { tab_id, url }` effect so the host shell (or external `hero_router` gateway) can supply cleaned HTML bytes while keeping the `browser` package 100% pure and testable.

## User Workflows

- **Address Bar & Navigation**: Type URL or search query, press Go, navigate Back/Forward, Reload, toggle Bookmark star.
- **Tab Strip**: Create new tab (`+`), switch tabs, close tab.
- **Bookmarks & History Panels**: Inspect saved bookmarks and visited history, filter with `hero.search_field`, click to open in active tab, or remove entries.
- **Site Info & Security Controls**: View TLS/security badge, tracker-blocking switch, and reader-mode density toggle.
