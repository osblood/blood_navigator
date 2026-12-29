#!/usr/bin/env python3
"""The desktop of hnav starts a happ: the button is pressed, and the window that comes is the happ, live.

    desktop_test.py [HNAV]
"""
import os, subprocess, sys, time
from screen import ROOT, Screen, Ui

NAME = "test_hnav"


def main(hnav):
    with Ui() as ui:
        s = Screen(ui, NAME, "")
        ui("ui_start", window=NAME, command=[hnav, "--debug", NAME], env=[f"HNAV_EXAMPLES={ROOT}/examples"])
        try:
            s.click(r'^(\w+)\s+button "Processes"')
            s.wait(r'text "Launched proc')
            end = time.time() + 10
            while True:
                try: seen = ui("ui_elements", window=f"{NAME}_proc")
                except Exception as e: seen = str(e)
                if 'text "Services"' in seen and 'text "Overview"' in seen: break
                assert time.time() < end, f"the happ did not open:\n{seen[:600]}"
                time.sleep(0.3)
        finally:
            ui("ui_stop", window=NAME)
            # hnav started this one, so the tool cannot stop it.
            subprocess.run(["pkill", "-f", "--", f"--debug {NAME}_proc$"])
    print("ok: the desktop opens a happ")


if __name__ == "__main__": main(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/target/hnav"))
