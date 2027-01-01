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
- When the call for other arguments fails, `value` is empty and `error` says why. When the same call is asked again and fails, the value stays beside the error.

## Going back and forward

`go back` and `go forward` go over the views that were open. Each comes back with its states as they were left. `go` to a view forgets what was ahead.
