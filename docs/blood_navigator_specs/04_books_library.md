# Books

**The Books screen reads all books of this Hero, drawn by the Navigator itself: no browser, no running service.** Bookmarks and how far each book was read are kept.

The reader is not in this repo. It is `docs_view` of `blood_lib`, and `hdocs_ui` uses the same one.

| Library of `blood_lib` | What it does |
|---|---|
| `docgen`, `docgen_assets` | Markdown to pages, with all macros and drawings |
| `docgen_live` | what macros ask of hero_reflex and hero_forge_api |
| `docbook` | a book as pages, from its source or from an ebook |
| `docs_view` | the reader: shelf, contents, search, pages, bookmarks, progress |

`app/docs.blood` holds what is special here: the colours of the theme, and the room beside the rail.

## What a person can do

| You want | Do this |
|---|---|
| a book | choose it on the shelf. It lists every `.collection_docs` folder below `~/hero/code`, those of the Blood repos (`blood*`) first. Ebooks are HTML and are not listed |
| a book from another place | `hnav --books PATH`: a folder, a `.md` file or an ebook |
| go on where you stopped | **Continue reading** on the shelf. Any book opens at the last place |
| a bookmark | the star in the bar, or Cmd+D. It marks the heading you are at |
| find words in the book | the field at the top left |
| only the book, over the whole window | **Full width** in the bar. Again, or Escape: back |
| the book in a window of its own | **Open in window**. It opens in `hdocs_ui` at the same place, and the list of books is here again |
| books of `lhumina_code` and `geomind_code` | **Show them**, at the end of the list. They are not shown by default |
| the next page, or the one before | the arrow keys right and left |

A page counts as read when its end was in sight.

## Where it is kept

In `$PATH_VAR/docs_view/reading.json`, one file for the Navigator and `hdocs_ui`. Each program only adds its own changes, so two of them can be open. A bookmark goes by the words of its page and heading, so it is still right when pages are added before it.

`--reading FILE` takes another file. Tests use that.
