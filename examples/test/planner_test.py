#!/usr/bin/env python3
"""The planner happ does all that the native planner does: this runs the test of blood_planner itself,
ui/test/window_test.py, on the happ, on the real planner of this Hero, in a window that is not on the screen.

    planner_test.py [HNAV] [FOLDER]     FOLDER: where pictures go

It makes a project and a to-do whose names start with test_, and takes them away again.
"""
import importlib.util, os, sys, time
from tour_test import app

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
NATIVE = os.environ.get("BLOOD_PLANNER") or os.path.expanduser("~/hero/code/blood_planner")
spec = importlib.util.spec_from_file_location("native", f"{NATIVE}/ui/test/window_test.py")
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
NAME = "test_planner_happ"


class Window(native.Window):
    """The happ asks the service beside the window, so an answer may take a moment."""

    def wait(self, what, seconds=4):
        end = time.time() + seconds
        while True:
            try: return what()
            except AssertionError:
                if time.time() > end: raise
                time.sleep(0.05)

    def find(self, role, label, last=False): return self.wait(lambda: native.Window.find(self, role, label, last))
    def sees(self, *texts): self.wait(lambda: native.Window.sees(self, *texts))
    def lacks(self, text): self.wait(lambda: native.Window.lacks(self, text))


if __name__ == "__main__":
    hnav = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/target/hnav")
    command = [hnav, "--app", app("planner"), "--debug", NAME]
    with native.Ui() as ui:
        ui("ui_start", window=NAME, command=command)
        w = Window(ui, sys.argv[2] if len(sys.argv) > 2 else "")
        try:
            # Also when there is no project yet.
            w.sees("New project")
            native.use(w)
        except BaseException:
            w.picture("failed")
            ui("ui_stop", window=NAME)
            ui("ui_start", window=NAME, command=command)
            w.sees("New project")
            native.clean(w)
            raise
        finally: ui("ui_stop", window=NAME)
    print("ok: the planner happ does what the native planner does")
