#!/usr/bin/env python3
"""The editor of the Code happ on the real service: folders of the tree open and shut with a press, files of several languages
are shown in the editor, and what is typed is in the text. The menu of the right button makes a folder in `examples` and deletes it,
and files are ticked for a context that is not saved.

    code_test.py [HNAV] [FOLDER]     FOLDER: where pictures go
"""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
from screen import ROOT, Ui, happ

REPO = "blood_navigator"
MADE = "test_made_by_menu"
FILES = ["Makefile", "happs/business_dashboard.hflow", "README.md", "hero_repo.toml", "examples/folder/happs2/hello/views/main.hview", "lib/happ/editor.blood"]


def folders(s):
    """A folder that was not read yet opens with one press on its name, one in it too, and shuts with the next."""
    s.click(r'^(\w+)\s+button "examples"')
    s.click(r'^(\w+)\s+button "test"', find='test')
    s.wait(r'button "code_test\.py"', find="code_test")
    s.picture("open")
    s.click(r'^(\w+)\s+button "examples"')
    s.gone(r'button "code_test\.py"')


def typed(s):
    """A letter that is typed makes the text another one than what was read."""
    s.click(r'^(\w+)\s+button "workspace\.blood"', find="workspace.blood")
    text = s.wait(r'^(\w+)\s+.*members', find="members")
    s.ui("ui_click", on=text[1])
    s.ui("ui_type", text="zzz_typed")
    s.wait("zzz_typed", find="zzz_typed")
    s.wait("workspace.blood ●", find="●")
    s.picture("typed")


def menu(s):
    """The right button on a folder: a new one in it, and that one deleted, with a yes."""
    made = f"{ROOT}/examples/{MADE}"
    try:
        s.click(r'^(\w+)\s+button "examples"', button="right")
        s.wait(r'button "Copy path"')
        s.picture("menu")
        s.click(r'^(\w+)\s+button "New folder…"')
        s.click(r'^(\w+)\s+text field "new_folder')
        s.ui("ui_type", text=MADE)
        s.click(r'^(\w+)\s+button "Create folder"')
        s.click(rf'^(\w+)\s+button "{MADE}"', find=MADE, button="right")
        assert os.path.isdir(made), "the folder was not made"
        s.click(r'^(\w+)\s+button "Delete…"')
        s.picture("sure")
        s.click(r'^(\w+)\s+button "Delete[^"…]*"')
        end = time.time() + 6
        while os.path.isdir(made) and time.time() < end: time.sleep(0.1)
        assert not os.path.isdir(made), "the folder is still there"
    finally:
        if os.path.isdir(made): os.rmdir(made)


def boxes(s):
    """A repository is ticked for a context, and everything in it with it; one folder is taken out again."""
    s.click(r'^(\w+)\s+text field "Filter the repositories', find="Filter the repositories")
    s.ui("ui_type", text=REPO)
    s.click(r'^(\w+)\s+button "' + REPO + '"', find=REPO)
    s.click(rf'^(\w+)\s+button "Tick {REPO}"', find=f"Tick {REPO}")
    s.wait(rf'Stored: {REPO}"', find="Stored")
    s.click(r'^(\w+)\s+button "Tick examples"', find="Tick examples")
    got = s.wait(r'Stored: ([^"]*)"', find="Stored: " + REPO + "/")[1].split(", ")
    assert f"{REPO}/app" in got and f"{REPO}/examples" not in got, got
    s.picture("boxes")


def shown(s): s.wait(r'Save', find="Save"); s.picture("shown")


def main():
    hnav = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else f"{ROOT}/target/hnav"
    pictures = sys.argv[2] if len(sys.argv) > 2 else ""
    files = [f for f in FILES if os.path.exists(f"{ROOT}/{f}")]
    todo = [("folders", f"editor?repo={REPO}", folders), ("typed", f"editor?repo={REPO}", typed), ("menu", f"editor?repo={REPO}", menu), ("boxes", "contexts?sel=new", boxes)]
    todo += [(os.path.basename(f).replace(".", "_").lower(), f"editor?repo={REPO}&file={f}", shown) for f in files]

    def one(x):
        with Ui() as ui: happ(ui, hnav, "code", f"test_code_{x[0]}", x[1], x[2], pictures)
        return f"ok: {x[0]}"

    bad = 0
    with ThreadPoolExecutor(4) as pool:
        for x, r in [(x, pool.submit(one, x)) for x in todo]:
            try: print(r.result())
            except BaseException as e: bad += 1; print(f"FAILED: {x[0]}: {str(e)[:1500]}")
    sys.exit(1 if bad else print("all good"))


if __name__ == "__main__": main()
