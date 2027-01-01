#!/usr/bin/env python3
"""The editor of the Code happ on the real service: folders of the tree open and shut with a press, files of several languages
are shown in the editor, and what is typed is in the text. It looks at this repository and saves nothing.

    code_test.py [HNAV] [FOLDER]     FOLDER: where pictures go
"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
from screen import ROOT, Ui, happ

REPO = "blood_navigator"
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


def shown(s): s.wait(r'Save', find="Save"); s.picture("shown")


def main():
    hnav = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else f"{ROOT}/target/hnav"
    pictures = sys.argv[2] if len(sys.argv) > 2 else ""
    files = [f for f in FILES if os.path.exists(f"{ROOT}/{f}")]
    todo = [("folders", f"editor?repo={REPO}", folders), ("typed", f"editor?repo={REPO}", typed)]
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
