#!/usr/bin/env python3
"""Builds the Navigator for a browser: target/web/ui, a folder that any web server can give out.

    build_web.py            in the folder of the repo

  index.html
  app-<hash>/   surface.wasm, the browser side of `ui.web` of Blood, boot.js, page.css, the font; text also as .br

The name of the folder has the hash of all that is in it, so a browser may keep it for ever.
"""
import hashlib, os, re, shutil, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HOST = ["abi.js", "trap.js", "host.js", "window.js", "render.js", "editor.js"]


def tools():
    """Blood, and an environment with a Clang and a wasm-ld: those of the UI libraries when the system has none."""
    home, env = Path.home(), dict(os.environ)
    blood = shutil.which("blood") or home / ".local/blood/blood"
    ui = Path(env.get("BLOOD_UI_HOME") or home / ".local/blood-ui")
    if "BLOOD_WASM_LD" not in env and not shutil.which("wasm-ld"):
        found = sorted(ui.glob("root/usr/lib/llvm-*/bin/wasm-ld"))
        # On a Mac: the one that comes with Rust.
        rust = sorted(Path(env.get("RUSTUP_HOME") or home / ".rustup").glob("toolchains/*/lib/rustlib/*/bin/gcc-ld/wasm-ld"))
        if not found and rust: env["BLOOD_WASM_LD"] = str(rust[-1])
        elif not found: sys.exit("no wasm-ld: run `make setup`, or say with BLOOD_WASM_LD where it is")
        else: env["BLOOD_WASM_LD"] = str(found[-1])
        if found:
            libs = [str(found[-1].parents[1] / "lib"), *map(str, ui.glob("root/usr/lib/*-linux-gnu"))]
            env["LD_LIBRARY_PATH"] = ":".join(libs + [x for x in [env.get("LD_LIBRARY_PATH")] if x])
    if (ui / "bin/ui-clang").exists(): env.setdefault("BLOOD_CC", str(ui / "bin/ui-clang"))
    return str(blood), env


def host_folder():
    """The JavaScript of `ui.web`, in the version that package.lock names: it has to fit the wasm."""
    lock = (REPO / "package.lock").read_text()
    m = re.search(r'name: "ui\.web"\n(?:(?!LockedDep).*\n)*?\s*hash: "blake3:([0-9a-f]{64})"', lock)
    ui = re.search(r'name: "ui"\n(?:(?!LockedDep).*\n)*?\s*hash: "blake3:([0-9a-f]{64})"', lock)
    if not m or not ui: sys.exit("package.lock has no ui.web: run `blood pkg lock`")
    cache = Path(os.environ.get("BLOOD_PKG_CACHE") or Path.home() / ".cache/blood/v1/pkgs")
    return cache / m[1] / "js", cache / ui[1] / "linux/shaders.wgsl.inc"


# Without a system behind it Blood takes each letter for as wide as another, so a text can be wider than its box.
FIT = """
// How far a text may come out of its box, and how much closer its letters go. A little too wide: closer. A short text that is
// wider: out of the box, which harms nobody. Much wider: it is meant to be cut off.
const widths = new Map()
function fit(ink, text, font, w) {
  const key = `${font}|${text}`
  let real = widths.get(key)
  if (real === undefined) {
    if (widths.size > 20000) widths.clear()
    ink.font = font
    real = ink.measureText(text).width
    widths.set(key, real)
  }
  const over = real - w
  if (over <= 0) return [0, 0]
  if (over <= w * 0.08 && 'letterSpacing' in ink) return [1, -over / Math.max(text.length, 1)]
  return over <= 24 && over <= w * 0.6 ? [over, 0] : [0, 0]
}

// The lines of a text that is higher than 2.2 lines, broken at its spaces: as text_linux.c does it.
const broken = new Map()
function linesOf(ink, text, font, w) {
  const key = `${font}|${Math.round(w)}|${text}`
  let lines = broken.get(key)
  if (lines) return lines
  if (broken.size > 4000) broken.clear()
  ink.font = font
  lines = []
  for (const part of text.split(/\\r\\n|\\r|\\n/)) {
    let line = ''
    for (const word of part.split(' ')) {
      const more = line === '' ? word : `${line} ${word}`
      if (line !== '' && ink.measureText(more).width > w) { lines.push(line); line = word } else line = more
    }
    lines.push(line)
  }
  broken.set(key, lines)
  return lines
}

function paintLines(ink, r, lines) {
  // The room was measured with other widths: with a line too many they go closer together, so that none is lost. A text that
  // is much higher than its room, as in a field that scrolls, keeps its lines and is cut off.
  const pitch = r.pitch || r.size * 1.21, over = pitch * lines.length - r.h
  const step = over > 0 && over <= Math.max(pitch * 1.5, r.h * 0.12) ? r.h / lines.length : pitch
  const tx = r.x + (r.align & 3) * r.w / 2
  lines.forEach((line, i) => ink.fillText(line, tx, r.y + step * (i + 0.5)))
}
"""


def swap(text, old, new, name):
    if text.count(old) != 1: sys.exit(f"{name} of ui.web changed: look again at what build_web.py puts in it ({old[:50]!r})")
    return text.replace(old, new)


def adapted(name, text):
    """The few places where the page has to get in."""
    if name == "window.js":
        # The room around the text of a field: see `room_of_fields`.
        text = swap(text, "        overlay: !!(flags & CTRL_OVERLAY),\n        posInSet", "        overlay: !!(flags & CTRL_OVERLAY),\n        room: d.getUint16(A11Y.reserved, true) & 1 ? d.getUint32(A11Y.pad, true) : null,\n        posInSet", name)
        # The page calls the exports `page_*` itself.
        return swap(text, "    get dead() { return dead },", "    exports: e, handle,\n    get dead() { return dead },", name)
    if name == "host.js":
        text = swap(text, "load('surface.wasm')", "load(new URL('surface.wasm', import.meta.url))", name)
        text = swap(text, "          if (b.placeholder !== placeholder) b.placeholder = placeholder\n", """          if (b.placeholder !== placeholder) b.placeholder = placeholder
          const room = c.room === null ? '' : [0, 8, 16, 24].map(at => `${(c.room >>> at) & 255}px`).join(' ')
          if (b.dataset.room !== room) { b.dataset.room = room; b.style.padding = room }
""", name)
        # A button with only an icon has its name in what `View.describe` says.
        text = swap(text, "        if (b.ariaLabel !== c.name) b.ariaLabel = c.name\n", "        const spoken = c.name || (input ? '' : c.value ?? '')\n        if (b.ariaLabel !== spoken) b.ariaLabel = spoken\n", name)
        # boot.js starts it.
        text = swap(text, "if (typeof document !== 'undefined' && document.getElementById('surface')) {\n  start().catch(fail)\n}", "", name)
        return swap(text, "  runtimeReady = true\n", "  runtimeReady = true\n  opts?.onOpen?.(ui, send)\n", name)
    if name == "render.js":
        if "px system-ui" not in text: sys.exit("render.js of ui.web names its fonts in another way now")
        text = text.replace("px system-ui", "px BloodInter,system-ui")
        text = swap(text, "function paintRun(ink, r, scale) {", FIT + "\nfunction paintRun(ink, r, scale) {", name)
        text = swap(text, "    const tx = x + (align & 3) * w / 2\n", "    if (lines) return paintLines(ink, r, lines)\n    const tx = x + (align & 3) * w / 2\n", name)
        text = swap(text, "      align: rawAlign & 3,\n", "      align: rawAlign & 3,\n      trim: (rawAlign & 4) !== 0,\n      pitch: banded ? ((data.getUint32(p + RUN.clip + 4, true) >>> 19) & 0xfff) / 16 : 0,\n", name)
        text = swap(text, "      ink.beginPath()\n      ink.rect(x, y, w, h)\n      ink.clip()\n    }\n    ink.font", "      ink.beginPath()\n      ink.rect(x - more, y, w + 2 * more, h)\n      ink.clip()\n    }\n    ink.font", name)
        text = swap(text, "    const clipState = clip(ink, bounds, radii)\n    if (clipState === 'empty') return\n    // Intersect", "    const clipState = clip(ink, bounds, radii)\n    if (clipState === 'empty') return\n    const font = (FACES[face] ?? FACES[0]).replace('{s}', String(size))\n    const lines = !r.trim && scaleY === 1 && h > size * 2.2 ? linesOf(ink, text, font, w) : null\n    const [more, closer] = lines ? [0, 0] : fit(ink, text, font, w)\n    if (closer) ink.letterSpacing = `${closer}px`\n    // Intersect", name)
    return text


def main():
    blood, env = tools()
    out = REPO / "target/web"
    out.mkdir(parents=True, exist_ok=True)
    wasm = out / "surface.wasm"
    built = subprocess.run([blood, "build", "navigator_web", "--target", "wasm32-unknown-unknown", "--emit", "cdylib", "-o", str(wasm)], cwd=REPO, env=env)
    if built.returncode: sys.exit(built.returncode)

    js, shader = host_folder()
    files = {"surface.wasm": wasm.read_bytes(), "ui.wgsl": shader.read_bytes()}
    for n in HOST: files[n] = adapted(n, (js / n).read_text()).encode()
    page = REPO / "web/page"
    for f in sorted(page.iterdir()):
        if f.name != "index.html": files[f.name] = f.read_bytes()
    h = hashlib.sha256()
    for n in sorted(files): h.update(f"{n}\0{len(files[n])}\0".encode() + files[n])
    folder = f"app-{h.hexdigest()[:16]}"

    new = out / "ui.new"
    if new.exists(): shutil.rmtree(new)
    (new / folder).mkdir(parents=True)
    for n, b in files.items(): (new / folder / n).write_bytes(b)
    (new / "index.html").write_text((page / "index.html").read_text().replace("%ASSETS%", folder))
    if shutil.which("brotli"):
        texts = [str(new / folder / n) for n in files if n.endswith((".wasm", ".js", ".css", ".wgsl"))]
        subprocess.run(["brotli", "-9", "-k", *texts], check=True)
    ui = out / "ui"
    if ui.exists(): shutil.rmtree(ui)
    new.rename(ui)
    packed = new_size(ui / folder / "surface.wasm.br")
    print(f"ok: {ui}/{folder}, surface.wasm {new_size(ui / folder / 'surface.wasm')}{f', packed {packed}' if packed else ''}")


def new_size(p): return f"{p.stat().st_size / 1e6:.1f} MB" if p.exists() else ""


if __name__ == "__main__":
    if len(sys.argv) != 1: sys.exit(__doc__)
    main()
