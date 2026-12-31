#!/usr/bin/env python3
"""The Books screen of the Navigator, off the screen: a real book, a bookmark, and the place when it starts again.

    books_test.py [HNAV [FOLDER]]     FOLDER: where pictures go

What was read goes to a file of its own in target/, which is removed again.
"""
import json, os, re, sys, time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, (os.environ.get("BLOOD_LIB") or os.path.expanduser("~/hero/code/blood_lib")) + "/testing")
from blood_ui import Ui

HNAV = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else f"{REPO}/target/hnav"
PICTURES = sys.argv[2] if len(sys.argv) > 2 else ""
KEPT, NAME = f"{REPO}/target/test_reading_hnav.json", "test_hnav_books"
BOOK = f"{REPO}/docs/blood_navigator_specs"


def main():
    if os.path.exists(KEPT): os.remove(KEPT)
    with Ui() as ui:
        def all(): return ui("ui_elements")
        def ids(start): return re.findall(rf'^(\w+)\s+button "{re.escape(start)}', all(), re.M)
        def until(what, ok):
            for _ in range(200):
                if ok(): return
                time.sleep(0.1)
            raise AssertionError(f"{what}\n{all()[:3000]}")
        def click(start):
            until(f"no button {start!r}", lambda: ids(start))
            ui("ui_click", on=ids(start)[0])
        def picture(name):
            data = ui.picture("ui_screenshot")
            if PICTURES: open(f"{PICTURES}/hnav_{name}.png", "wb").write(data)
        def start(*args): ui("ui_start", window=NAME, command=[HNAV, "--no-welcome", "--reading", KEPT, *args])
        start("--books", BOOK)
        try:
            until("the book did not open", lambda: "Search this book" in all())
            click("Books Library")
            ui("ui_scroll", x=700, y=500, dy=300)
            click("Add a bookmark")
            until("no bookmark", lambda: ids("Remove the bookmark"))
            time.sleep(0.5)
            picture("book")
            ui("ui_stop", window=NAME)
            kept = json.load(open(KEPT))
            assert len(kept["bookmarks"]) == 1 and kept["books"][0]["share"] > 0, kept
            start("--light")
            until("no Books in the rail", lambda: ids("Books"))
            click("Books")
            until("what was read is not there", lambda: "Continue reading" in all())
            time.sleep(0.5)
            picture("shelf")
            click("★")
            until("not at the bookmark", lambda: "Search this book" in all() and ids("Remove the bookmark"))
            time.sleep(0.5)
            picture("again")
        finally:
            ui("ui_stop", window=NAME)
            if os.path.exists(KEPT): os.remove(KEPT)
    print("books: all good")


main()
