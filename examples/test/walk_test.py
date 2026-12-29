"""Walks over the pages of the happs: looks for things, sorts, opens forms and shuts them again.

Nothing is saved, sent or deleted: a form is only opened, and a question is answered with Escape.
Needs hero_proc and hero_router. Run it with `make test-live`, or for some pages:

    python3 examples/test/walk_test.py target/hnav "" router/directory proc/ssh
"""
import os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from screen import happ
from tour_test import Ui


def has(words): return rf'^(\w+)\s+button "[^"]*{words}'
def part(words): return rf'^(\w+)\s+button "" = "{words}'
def shut(title): return [("see", title), ("key", "Escape"), ("no", title)]


# click WHAT | pick LIST OPTION | type FIELD TEXT | see WORDS | no WORDS | key KEY
WALK = {
    "router/ai_models": [("type", "Filter models", "opus"), ("see", "claude-opus"), ("no", "claude-haiku"), ("type", "Filter models", ""), ("pick", "All kinds", "embedding"), ("no", "claude-opus"), ("see", "bge-base"),
                         ("click", has("Add by hand")), *shut("Add a model by hand")],
    "router/ai_providers": [("type", "Filter providers", "anthropic"), ("see", "Actions for provider anthropic"), ("no", "Actions for provider cerebras"),
                            ("click", has("Actions for provider anthropic")), ("see", "Switch off"), ("key", "Escape"), ("no", "Switch off"), ("click", has("Add provider")), *shut("short, lowercase")],
    "router/ai_roles": [("click", has("With limits")), ("no", "embed_q1"), ("click", has("All \\d+")), ("type", "Filter roles", "embed_q1"), ("see", "embed_q1"), ("no", "embed_q2"),
                        ("click", has("embed_q1 embedding")), *shut("Edit role embed_q1"), ("click", has("Add role")), ("key", "Escape")],
    "router/mycelium": [("click", has("Dead")), ("click", has("Configure")), *shut("Mycelium configuration"), ("click", has("Host"))],
    "router/directory": [("type", "Name, repo or tag", "blood_plan"), ("no", "Select blood_code"), ("click", has("Select blood_planner")), ("see", "1 selected"), ("see", "Restart"),
                         ("click", has("Select blood_planner")), ("no", "1 selected"), ("click", has("Actions for blood_planner")), ("see", "Copy name"), ("key", "Escape"), ("no", "Copy name")],
    "router/mcp": [("click", has("Next page")), ("see", "Page 2"), ("type", "Find a service or domain", "planner"), ("see", "blood_planner"), ("no", "hero_reflex"), ("click", has("blood_planner")), ("see", "One domain only")],
    "router/sleep": [("click", part("Never sleep")), ("see", "Kept awake by the router"), ("click", part("History")), ("see", "newest first"), ("click", part("Services that")), ("type", "Filter by service", "browser"), ("see", "hero_browser")],
    "router/access": [("click", has("Add admin")), *shut("Add an admin"), ("click", has("New invite")), *shut("New admin invite"), ("click", has("Edit profile")), *shut("Edit this router")],
    "router/signing": [("click", has("New master")), ("key", "Escape"), ("click", has("Sign & verify")), ("see", "Sign payload"), ("click", has("Encrypt & decrypt")), ("see", "Ciphertext"), ("click", has("Audit log")), ("see", "Hash-chained")],
    "router/ask": [("click", has("Coverage")), ("see", "Find a service"), ("click", has("Results")), ("click", has("full-text search")), ("see", "Open ›")],
    "router/keys": [], "router/acl_users": [], "router/remotes": [], "router/sockets": [], "router/droppools": [], "router/contracts": [],
    "vaults/main": [("click", has("New vault")), *shut("Add a folder to this vault")],
    "proc/ssh": [("click", has("Generate key")), ("key", "Escape"), ("click", has("Import key")), ("key", "Escape"), ("click", has("Known hosts")), ("see", "First seen"), ("click", has("Tunnels")), ("see", "Forwards to")],
    "proc/admin": [("click", has("Count \\(dry run\\)")), ("see", "Would delete|Nothing"), ("click", has("Clean jobs")), *shut("finished jobs\\?")],
}


def lines(s, words): return [x for x in s.ui("ui_elements", find=re.sub(r"[\\|].*", "", words)).splitlines() if re.match(r"^w[0-9a-f]+\s", x) and re.search(words, x)]


def do(s, step):
    what, *of = step
    if what == "click": s.click(of[0], 25)
    elif what == "pick": s.click(rf'^(\w+)\s+button "{of[0]}'); s.click(rf'^(\w+)\s+list item "" = "{of[1]}"')
    elif what == "type":
        s.click(rf'^(\w+)\s+text field "{re.escape(of[0])}')
        s.ui("ui_key", keys=["ctrl+a"])
        if of[1]: s.ui("ui_type", text=of[1])
        else: s.ui("ui_key", keys=["Backspace"])
    elif what == "key": time.sleep(0.4); s.ui("ui_key", keys=[of[0]])
    else:
        end = time.time() + 15
        while bool(lines(s, of[0])) != (what == "see"):
            assert time.time() < end, "is not there" if what == "see" else "is still there"
            time.sleep(0.15)


def walk(hnav, page, pictures):
    folder, view = page.split("/")
    wrong = []

    def use(s):
        s.wait(r'(button|text) "')
        for step in WALK[page]:
            try: do(s, step)
            except Exception as e: s.picture("failed"); wrong.append(f"{page}: {step} {str(e)[:120]}"); return
        time.sleep(0.6)
        s.picture("end")

    with Ui() as ui: happ(ui, hnav, folder, f"test_walk_{folder}_{view}", view, use, pictures)
    return wrong


def main(hnav, pictures, pages):
    hnav = os.path.abspath(hnav)
    with ThreadPoolExecutor(6) as e: wrong = sum(e.map(lambda p: walk(hnav, p, pictures), pages or list(WALK)), [])
    if wrong: sys.exit(f"FAILED {len(wrong)}\n" + "\n".join(wrong))
    print(f"ok: {len(pages or WALK)} pages were walked over")


if __name__ == "__main__": main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "", sys.argv[3:])
