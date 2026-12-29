# Books Library Specification

The `books` package is a **complete ground-up rewrite** of Hero Books in pure Blood (`caps: []`) rendered natively with BloodHeroUI (`hero.*`). It replaces the legacy Blitz HTML book viewer entirely.

## Architecture

Instead of converting Markdown into a monolithic HTML string, `books` parses and stores structured books as typed Blood data structures and renders every block with native GPU BloodHeroUI widgets.

## Data Model

- **`Library`**: Holds a collection of `Book` entries, active search query, active category/tag filter, selected book index, selected chapter index, bookmarks (`Vec<Bookmark>`), and reading progress per book.
- **`Book`**:
  - `id: str`, `title: str`, `subtitle: str`, `author: str`, `version: str`, `tags: Vec<str>`, `summary: str`
  - `chapters: Vec<Chapter>`
- **`Chapter`**:
  - `id: str`, `number: u64`, `title: str`, `blocks: Vec<Block>`
- **`Block`** (structured native document blocks):
  - `Heading { level: u8, text: str }`
  - `Paragraph { text: str }`
  - `Callout { kind: CalloutKind, title: str, body: str }` (maps to `hero.alert`)
  - `CodeBlock { lang: str, code: str }` (rendered inside a styled monospace `hero.surface`)
  - `BulletList { items: Vec<str> }`
  - `TaskList { items: Vec<TaskItem> }` (rendered with `hero.checkbox`)
  - `Table { headers: Vec<str>, rows: Vec<Vec<str>> }` (rendered natively)
  - `KeyValue { pairs: Vec<KvPair> }`
  - `MetricChart { title: str, labels: Vec<str>, values: Vec<f64> }` (rendered with native `hero.bar_chart` / `hero.line_chart`)
  - `Divider` (maps to `hero.separator`)

## Markdown Ingestion

`books.parse_markdown(title: str, md: str) -> Chapter` converts standard `.collection_docs` Markdown chapters directly into `Vec<Block>`, supporting:

- `#` / `##` / `###` headings
- Fenced code blocks (` ```lang `)
- Blockquotes and GitHub-style callouts (`> [!NOTE]`, `> [!TIP]`, `> [!WARNING]`)
- Bullet lists and task lists (`- [x]` / `- [ ]`)
- GFM pipe tables
- Horizontal rules (`---`)

## User Workflows in the Books Reader

1. **Library Catalog View**: Searchable, tag-filterable grid of book cards (`hero.card`, `hero.search_field`, `hero.tag_group`, `hero.chip`, `hero.progress_bar`).
2. **Split Reader View**:
   - **Left Outline Rail**: Chapter list with reading status, search-in-book filter, and bookmarks tab.
   - **Main Reading Pane**: Breadcrumbs (`Library > Book > Chapter`), native typography & structured blocks, previous/next chapter navigation, bookmark toggle, and font/reading density controls.
3. **Cross-Book Full-Text Search**: Instant substring matching across titles, headings, and paragraph blocks with direct jump to the matching chapter.
4. **Built-in Showcase & Specs Books**: Ships with built-in books (including the Blood Navigator architecture overview and BloodHeroUI guide) so the reader is immediately useful offline, while supporting dynamic loading from `router_client` or local Markdown.
