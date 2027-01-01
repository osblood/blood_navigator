#!/usr/bin/env python3
"""A window of hnav that is only for books, off the screen: books from their source, and an ebook that hdocs makes of one.

    reader_test.py [HNAV [FOLDER]]     FOLDER: where pictures go

It reads the manuals of blood_doc_generator and hero_doc_generator, when those are there. The ebook that it makes goes to
target/ and is removed again. The windows work side by side; their names start with test_.
"""
import json, os, re, subprocess, sys, threading, time, traceback

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIB = os.environ.get("BLOOD_LIB") or os.path.expanduser("~/hero/code/blood_lib")
sys.path.insert(0, f"{LIB}/testing")
from blood_ui import Ui, pixels

PROGRAM, PICTURES = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else f"{REPO}/target/hnav", (sys.argv[2] if len(sys.argv) > 2 else "")
HDOCS = os.path.dirname(REPO) + "/blood_doc_generator"
OWN = f"{HDOCS}/docs/blood_doc_generator_manual"
RUST = os.path.expanduser("~/hero/code/hero_doc_generator_archive_2/docs/hero_doc_generator_manual")
FLOWS = os.path.expanduser("~/hero/code/hero_doc_generator_archive_2/docs/hero_doc_generator_flows_example")


class Window:
    def __init__(self, ui, name): self.ui, self.name, self.n = ui, name, 0
    def all(self): return self.ui("ui_elements")
    def until(self, what, ok):
        for _ in range(150):
            if ok(): return
            time.sleep(0.1)
        raise AssertionError(f"{what}\n{self.all()[:3000]}")
    def sees(self, text): self.until(f"{text!r} is not there", lambda: text in self.all())
    def ids(self, start, role="button"): return re.findall(rf'^(\w+)\s+{role} "{re.escape(start)}', self.all(), re.M)
    def click(self, start, nth=0):
        self.until(f"no button {start!r}", lambda: len(self.ids(start)) > nth)
        self.ui("ui_click", on=self.ids(start)[nth])
    def picture(self, name):
        data = self.ui.picture("ui_screenshot")
        self.n += 1
        if PICTURES: open(f"{PICTURES}/{self.name}_{self.n:02}_{name}.png", "wb").write(data)
        return pixels(data)
    def colours(self, name):
        """How many colours the sheet has: a drawing that is there brings many."""
        wide, high, rows = self.picture(name)
        return {tuple(r[x][:3]) for r in rows[high // 8::7] for x in range(wide // 4, wide * 3 // 4, 5)}


def command(name, *args):
    """The last of `args` is a book when it is no option; without one it is the list of books."""
    book = ["--books", args[-1]] if args and not args[-1].startswith("-") else ["--page", "books"]
    return [PROGRAM, *book, "--alone", "--no-welcome", "--reading", kept(name), *[a for a in args if a.startswith("-")]]


def kept(name): return f"{REPO}/target/test_reading_{name}.json"


def window(name, *args):
    def with_ui(work):
        def run():
            with Ui() as ui:
                if os.path.exists(kept(name)): os.remove(kept(name))
                ui("ui_start", window=f"test_hnav_reader_{name}", command=command(name, *args))
                try: work(Window(ui, name))
                finally:
                    ui("ui_stop", window=f"test_hnav_reader_{name}")
                    if os.path.exists(kept(name)): os.remove(kept(name))
        run.name = name
        return run
    return with_ui


def reads(w):
    """What both kinds of the same book must do."""
    w.sees("Search this book")
    w.picture("first")
    w.ui("ui_key", keys=["End"])
    w.until("no next page", lambda: w.ids("Next page"))
    w.ui("ui_key", keys=["Right"])
    w.ui("ui_key", keys=["End"])
    w.until("the next page did not come", lambda: w.ids("Previous page"))
    w.ui("ui_key", keys=["Left"])
    w.ui("ui_key", keys=["End"])
    w.until("not back at the first page", lambda: not w.ids("Previous page"))
    w.ui("ui_click", on=w.ids("Search this book", "text field")[0])
    w.ui("ui_type", text="hdocs")
    w.until("nothing is found", lambda: re.search(r'text "\d+ places?"', w.all()))
    w.ui("ui_key", keys=["Escape"])


def source(w): reads(w)
def packed(w): reads(w)


def shelf(w):
    w.sees("blood_doc_generator_manual")
    w.ui("ui_click", on=w.ids("Find a book", "text field")[0])
    w.ui("ui_type", text="blood_doc_generator_manual")
    w.until("the list is not shorter", lambda: len(re.findall("_manual", w.all())) < 5)
    w.click("blood_doc_generator_manual")
    w.sees("Search this book")
    w.click("All books")
    w.sees("Find a book")


def drawings(w):
    w.click("Data Charts")
    w.sees("Bar chart")
    w.ui("ui_scroll", x=640, y=500, dy=700)
    time.sleep(1)
    light = w.colours("chart")
    assert len(light) > 12, f"no chart: {len(light)} colours"
    w.click("Dark colours")
    w.sees("Light colours")
    time.sleep(1)
    dark = w.colours("chart_dark")
    assert min(map(sum, dark)) < 120 and sum(map(sum, dark)) / len(dark) < sum(map(sum, light)) / len(light), "the page is not dark"
    assert len(dark - light) > 8, "the chart kept its light colours"
    w.click("Light colours")
    w.click("Picture")
    w.until("the picture did not open", lambda: w.ids("Close the picture") or "Close the picture" in w.all())
    w.picture("large")
    w.ui("ui_key", keys=["Escape"])
    w.until("the picture did not close", lambda: "Close the picture" not in w.all())
    w.click("Larger text")
    w.sees("Normal text size")
    w.ui("ui_resize", width=700, height=500)
    w.until("the sidebar did not go", lambda: "Search this book" not in w.all())
    w.picture("small")


def flows(w):
    w.click("Restart Failed Jobs")
    w.until("the flow is not drawn", lambda: "Picture" in w.all())
    time.sleep(1)
    assert len(w.colours("flow")) > 8, "no flow"


def memory(w):
    """A bookmark and the place are there again when the program starts again, and can be taken away."""
    w.click("Configuration")
    w.until("not 0 read", lambda: re.search(r"\b0 of \d+ pages read", w.all()))
    w.ui("ui_scroll", x=640, y=500, dy=900)
    w.click("Add a bookmark")
    w.sees("Bookmarks")
    w.picture("marked")
    name = f"test_hnav_reader_{w.name}"
    w.ui("ui_stop", window=name)
    book = json.load(open(kept(w.name)))["books"][0]
    assert book["page"].endswith("Configuration") and book["share"] > 0.1, book
    w.ui("ui_start", window=name, command=command(w.name, "--light"))
    w.sees("Continue reading")
    w.picture("shelf")
    w.click("★ Blood Document Generator Manual")
    w.sees("Search this book")
    w.until("not at the bookmark", lambda: w.ids("Remove the bookmark"))
    w.picture("again")
    w.ui("ui_key", keys=["End"])
    w.until("not 1 read", lambda: re.search(r"\b1 of \d+ pages read", w.all()))
    w.click("All books")
    w.click("Remove the bookmark Blood Document")
    w.until("the bookmark is still there", lambda: not w.ids("★"))
    w.click("Forget how far")
    w.until("the book is still in the list", lambda: "Continue reading" not in w.all())
    w.ui("ui_stop", window=name)
    left = json.load(open(kept(w.name)))
    assert left == {"bookmarks": [], "books": []}, left
    w.ui("ui_start", window=name, command=command(w.name))


def main():
    ebook = f"{REPO}/target/test_ebook"
    subprocess.run([f"{HDOCS}/target/hdocs", "build", OWN, "-f", "ebook", "-o", ebook, "--output-name", "test_book"], check=True, stdout=subprocess.DEVNULL)
    made = f"{ebook}/test_book-ebook.html"
    work = [window("source", "--light", OWN)(source), window("packed", "--light", made)(packed), window("shelf", "--light")(shelf), window("memory", "--light", OWN)(memory)]
    if os.path.isdir(RUST): work += [window("drawings", "--light", RUST)(drawings), window("flows", "--dark", FLOWS)(flows)]
    bad = []
    def one(f):
        try: f(); print(f"ok   {f.name}")
        except BaseException: bad.append(f.name); print(f"FAIL {f.name}\n{traceback.format_exc()}")
    tasks = [threading.Thread(target=one, args=(f,)) for f in work]
    for t in tasks: t.start()
    for t in tasks: t.join()
    if os.path.exists(made): os.remove(made)
    if os.path.isdir(ebook) and not os.listdir(ebook): os.rmdir(ebook)
    sys.exit(1 if bad else 0)


main()
