# Happs: what a screen can say

A happ is written in `.hview`. This page is about the parts of the language that are easy to get wrong. `hnav --check FOLDER` reads a happ and says what is not understood.

## Work that is not saved: `guard`

```
state text: string = ""
state saved: string = ""
guard text != saved "The letter is not saved"
```

`guard CONDITION "what is not saved"` stands among the states of a view or of a component. The text may be an expression in parentheses, or be left out.

As long as the condition is true, every way out asks first, with the text as its title and the buttons *Cancel* and *Leave*:

- `go`, `go back`, `go forward`, `browse` to another view, and the keys Cmd+[ and Cmd+] (Ctrl elsewhere than on a Mac);
- a press that takes away the component with the guard: another tab of a `Tabs`, a `Segmented`, a side bar, the `if` around it. All states go back to how they were before the press, and *Leave* does the press again;
- the button that shuts the window or the tab, *Back to Blood OS*, and a tab that goes to a window of its own.

What to keep in mind:

- After saving, make the condition false **before** you go: `set saved = text` and then `go back`. The same goes for a button that throws the changes away.
- Put the guard where the text lives: in the component when the state is there.
- What goes by itself, by an answer of a service or by a clock, is not asked about. A signal that stops the program does not ask either.

## The value of a query belongs to its arguments

```
query note = hero_notes.notes.note_get(sid=sid)
```

- `note.?value`: the last answer. When `sid` changes, the note of before stays on the screen until the new one is here; then `note.stale` and `note.loading` are true.
- `note.?fresh`: the same, but nothing while it is stale. **A form that can save uses this one**, so that it never shows or saves one record as another.
- This holds from the moment that the arguments differ: in every `let` and `when`, on the next line of the handler that did the `set`, and in an `every` that runs before the page is drawn anew. The call goes out when the handler is done.
- A `reload` asks the same question, so `fresh` stays, and `loading` is true. `note.seq` tells the new answer from the old: it counts the answers, those that went wrong too. Keep it (`set at = note.seq`, then `reload note`) and wait for `note.seq > at`. An answer to a call that was under way before the `reload` is shown and not counted; the question then goes out once more. Only a `reload` in an `every` takes the answer that is under way.
- Arguments that were asked before show what was known of them at once, as `value` and as `fresh`, with `loading` true. **What decides something on a second look waits for `!note.loading` too**, or for `seq`.
- While `when` is not true, `fresh` is nothing; `value` and `error` stay what they were.
- When the call for other arguments fails, `value` is empty and `error` says why. When the same call is asked again and fails, the value stays beside the error.

## An action that runs while it runs

- **Other arguments wait.** `move(sid="b")` while `move(sid="a")` runs starts after it, in the order of the presses. Nothing is dropped.
- **The same run twice is one.** A double press on *Create* makes one. The same is: the same arguments, and the same contents for the service. `save()` after the text was changed is another run. It is compared with the last one in the line, so *to the left, to the right, to the left* are three.
- **What a waiting run reads is of the moment that it starts**: states, and the queries that the one before did `reload` in its `on ok` or `on err`. So it has the new revision of a record. If its part of the page is gone by then, it sends what was asked for.
- **One that fails does not take the others with it.** Its `on err` runs, and then the next one starts.
- `move.running` is true until the last one is done. Two components that each have an action do not wait for each other.
- Runs that wait are lost when the window is shut.

## States that are kept: `keep`

```
state order: string = "name" keep
state page: string = "today" route keep
```

- The value comes back when the view is opened anew, in the same window or tab, and also the next time that the happ is opened on this Hero.
- It is known by its view or component and its name. A component that is on several pages has the same value on all.
- What is given when the view is opened (`go board page="week"`, or an address) wins over what was kept, and so does `go back`, which shows the page as it was left.
- For the next time only values up to 4000 bytes are written down.
- Never kept: a state that is bound to a field for a password, and one whose name has `password`, `passphrase`, `secret`, `token` or `api_key` in it.
- A window for a test (`--debug`) does not read or write what was kept.

## Another Hero: `node`

```
Button "Open its services"
    on click
        node v.remote.name
        go services
```

`node NAME` chooses the Hero that the happ talks to; `node "local"` is this one. `ui.node` and `ui.heroes[].selected` follow, the bar of the window (or the title of the tab) shows the name. The page is made anew and every query and stream is asked there, so nothing of the one before is shown or saved on the other. A `guard` asks first. An action that runs or waits is done on the Hero where it was pressed. What is kept with `keep` is not written down while another Hero is chosen.

## A page that scrolls: `Pane`

`Pane` scrolls when its content is higher than the window. When something in it fills the height and scrolls by itself (`scroll=true height="fill"`, a terminal, a graph, a code editor with `grow`), the page stays and that part scrolls. `scroll="auto"` does the same for a `Column`.

## Links and tasks in a `Markdown`

```
Markdown text
    on link: follow(folder=dir, href=href)
    on check: tick(line=index, done=value)
```

A link to `http`, `https` opens in the web browser, and the address of a `mailto` is copied. Every other one (`../notes.md`, `#part`) goes to `on link` as `href`. Without a handler a toast says that it cannot be opened here. With `on check` the boxes of `- [ ]` and `- [x]` can be pressed: `index` counts the boxes from 0, `value` is what the box becomes. The happ changes the text itself.

## Files: `FilePicker`, `Upload`, `DropZone`

The button opens the chooser of the system. `accept=".csv,.txt"` says which files, `multiple=true` lets somebody choose more than one. `FilePicker` and `DropZone` give all of them at once (`on files`), `Upload` one after the other (`on file`). A file is at most 64 MB; a larger one is said, and the others come. In a window for a test, and where there is no chooser, the path is typed. Nothing can be dropped on a window yet, so `DropZone` has the button too.

## Colors of your own, and pictures

Where a tone, `bg`, `border` or `color` is asked, `"#aa33ff"` or `"#a3f"` is good too: `Badge`, `Button`, `Progress`, `Text`, `Box`. `color` is that color exactly; a `tone` is made lighter or darker until it can be read. `solid_#aa33ff` and `tint_#aa33ff` are grounds. `ColorInput` shows its colors, and another one can be typed.

`Image x alt="…"` shows bytes (the list of a service, or base64, or a `data:` address): PNG, JPEG, GIF, WebP and BMP. It is as large as the picture, or as `width` or `height` say, and never out of shape. A picture at an address of the web is not fetched, an SVG is not drawn, and the page in a browser shows only the `alt`.

## Saving a file

`save {name=, text=}` writes a text, `save {name=, data=}` bytes: base64, a `data:…;base64,` address, or a list of numbers as a service gives `obin`. What is neither writes nothing, and a toast says so. A file with that name stays: the new one gets a number. `text.bytes(s)` and `base64.bytes(s)` give such a list; `base64.of(x)` and `base64.text(x)` take one too. Never make a text of a file that is not text and save that: what it cannot show is lost.

## Going back and forward

`go back` and `go forward` go over the views that were open. Each comes back with its states as they were left. `go` to a view forgets what was ahead.

## Sizes, columns and rest

- **Heights and widths**: `12px`, `50%`, `65vh`, `40vw`, and `calc()` of these with `+` and `-`, as in `max-height:calc(100vh - 330px)`. Of a height, `%` knows only `100%`: all there is. Other sums in `calc()` are left out.
- **`El style="display:grid;grid-template-columns:..."`**: `px`, `%`, `fr`, `auto`, `minmax(a, b)`, `repeat(n, ...)`, `repeat(auto-fit, ...)` and `repeat(auto-fill, ...)`; `gap`, `row-gap`, `column-gap`; `place-items:center`. A child takes more columns with `grid-column: span 2` or `1 / -1`. There are no rows with a height of their own and no named places. When a column with `fr` would be too narrow to read, all comes under each other. For equal columns `Grid columns=3 min=260` is shorter.
- **A row with buttons** goes on in another line before a button is cut, also without `wrap=true`.
- **`Debounce value`** tells `settle` once, a moment after it is there, and once after each change of `value` that came to rest. What has to go on while it is there is an `every`, or `Beat` with `on beat`, four times a second.

## The clock of the person

- `time.offset(t)`: how many seconds the clock on the wall is ahead of UTC at the moment `t` (seconds, or a timestamp), with summer and winter time. So the local time of an event is `timestamp(t + time.offset(t))`.
- `time.utc(local)`: the way back. `local` is what the clock says, written as if it were UTC: `time.utc(day + "T" + hour + ":00Z")` gives seconds. An hour that is there twice is the first one; one that is skipped is the hour after it.
- `ui.time_zone` is the name of the zone of the person, as in `Europe/Brussels`. It is empty where the computer does not say it, so show it in a field that can be changed.
- `ui.utc_offset` is the offset of now: right for now, and an hour wrong for an event on the other side of a clock change. `ui.today` is the day of the person, so the moment that it began is `time.utc(ui.today + "T00:00:00Z")`.

## What listens, and what does not

- `hnav --check FOLDER` also gives lines with `ADVICE`. They never fail the check: a property, an event or a bit of CSS that nobody reads; a name that is not known where it is used; an action, a query, a view or an event that is not there; a `let` outside a component. A `let` and the start value of a `state` know only what stands above them.
- `command` keys belong to the panel that is on top: those of a component that is a dialog or a side sheet, or of a part inside it. The page and the panels below do not hear them.
- `guard` of a component reads its properties anew when somebody leaves, so what the same handler has just saved counts.
- `CommandPalette` with a bound `query` shows all that `groups` and `commands` give: the happ has looked already. Without one it filters by itself. `placeholder` is the hint in its field. Up, down and enter choose while somebody types on; `on close` runs when it is shut without a choice.
- `NumberInput` says under the field why a number is not taken, and which one stays.

## Files, folders and forms

- `CodeEditor` and `TextEditor` take `file=path`. Then each file keeps its undo and its place while another one is shown, also when its page was left in between, and a file that is read again stays where it was. `TextEditor` takes a `height` too.
- Undo goes back through what was typed since the text last came from outside. Text from outside, as of a file that was read again, begins anew: undo brings back neither what was there before nor the text of another file.
- Cmd+R and Ctrl+R ask all queries of the page once more. A happ with a `command` on that key has it for itself.
- `show_folder PATH` opens a folder of this computer in the file manager of the system: a whole path, or one that begins with `~/`. It opens no file and starts no program. In a browser, or when the happ talks to another Hero, a notice says that it cannot.
- `on submit` of a `Form` comes with Enter in one of its fields. A field with `on enter` has that key for itself. Both only for the field that has the keys.

## Presses, marks and names

- `on dblclick` comes with two quick presses on a `Row`, `Column`, `Box`, `Form` or `El`. The first of them is a `click` too. `DagGraph` and `FlowGraph` have `on open` for two presses on a node.
- A row of a `Tree` may have `mark`, a short word at its end, and `tone`, which colors its name and its mark: `{id="a", label="main.rs", mark="M", tone="warning"}`.
- `Checkbox "" label="Select the mill"` shows no words, and a screen reader says the label. A control without a label has the name of the `Field` around it; a `TextArea` or `TextInput` with a placeholder has that one.
- `Inside` shows a component of a Freeflow session, and only Freeflow can do that. Here a line says so, and `hnav --check` gives it as advice.
- Nothing can scroll a list to one of its rows: `reveal` does nothing, and `--check` says so. Of an editor, `goto` shows a line.
