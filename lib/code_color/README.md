# code_color

Colors for code, one line at a time.

```blood
let pen = code_color.start(code_color.of_path("notes/plan.md"))
let spans: Vec<syntax.Span> = []
for line in text.split("\n") { pen.line(line, mut spans); .. }     // each span: start, end, tone
```

A `Pen` is what one line leaves for the next: an open note, a fence, a `<style>`. It is small and can be compared, so an
editor keeps one for each line and stops as soon as a line begins as it did before.

| Language | What is special |
|---|---|
| Markdown | front matter, and each fence in its own language |
| HTML, XML, SVG | `<script>` and `<style>` in theirs |
| CSS, SCSS | |
| oschema, otoml, hflow, hview | the languages of Hero |
| TOML, YAML, ini | block text of YAML |
| Make, Docker, Go, Java, C#, PHP, Lua, Ruby | |
| Blood, Rust, Python, TypeScript, Shell, JSON, C, SQL, Swift, Kotlin, diff | by `syntax` of Blood |

`start` takes a name as it stands behind a fence, or an extension. What it does not know has no colors.
`note_sign` says how a line becomes a comment.
