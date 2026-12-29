"""What the tests of the happs share: a window that is used by the words in it."""
import re, time
from tour_test import ROOT, Ui, ask


class Screen:
    """A window with a happ: finds things by what they say."""

    def __init__(self, ui, name, pictures): self.ui, self.name, self.pictures = ui, name, pictures

    def wait(self, what, seconds=8, find=""):
        """Until `what` is there. `find`: only elements with this in them, for a page that is longer than what is told of it."""
        end = time.time() + seconds
        while time.time() < end:
            t = self.ui("ui_elements", **({"find": find} if find else {}))
            m = re.search(what, t, re.M)
            if m: return m
            time.sleep(0.1)
        raise AssertionError(f"{what} is not in\n" + "\n".join(x for x in t.splitlines() if 'group ""  at' not in x))

    def click(self, what, seconds=8, find="", **how): self.ui("ui_click", on=self.wait(what, seconds, find)[1], **how)

    def gone(self, what, seconds=8):
        end = time.time() + seconds
        while re.search(what, self.ui("ui_elements"), re.M):
            assert time.time() < end, f"{what} is still there"
            time.sleep(0.1)

    def picture(self, name):
        if self.pictures: open(f"{self.pictures}/{self.name}_{name}.png", "wb").write(self.ui.picture("ui_screenshot"))

    def line(self, text): self.ui("ui_type", text=text); self.ui("ui_key", keys=["Enter"])


def forget_jobs(*names):
    """hero_proc keeps a job of every shell: those of a test go with it."""
    for name in names:
        for j in ask("hero_proc", "jobs", "job_query", {"filter": {"name_contains": name, "include_archived": True}}) or []:
            if j["name"] == name: ask("hero_proc", "jobs", "job_delete", {"sid": j["sid"]})


def happ(ui, hnav, folder, name, page, use, pictures, kind=Screen):
    """Opens a happ in a window, uses it, and shuts it, also when something fails."""
    s = kind(ui, name, pictures)
    ui("ui_start", window=name, command=[hnav, "--app", f"{ROOT}/examples/{folder}", *(["--page", page] if page else []), "--debug", name])
    try: use(s)
    except BaseException:
        s.picture("failed")
        raise
    finally: ui("ui_stop", window=name)
