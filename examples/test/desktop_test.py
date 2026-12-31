#!/usr/bin/env python3
"""The marketplace of hnav, live: it lists exactly the happs2 that the running programs carry, finds one, and opens each
in a window that shows it. The files come out of the programs.

    desktop_test.py [HNAV]
"""
import os, subprocess, sys, time
from screen import ROOT, Screen, Ui
from tour_test import ask

NAME = "test_hnav"
# What the first page of each happ says.
SHOWS = {"proc": "Overview", "terminal": "Terminal|shell", "router": "Services", "vaults": "vault", "planner": "Yours to do|Plan your first project"}


def offers(kind): return ask("hero_router", "services", "happ_list", {"req": {"hero": "", "kind": kind}})


def main(hnav):
    ours, others = offers("happs2"), offers("happs")
    assert ours, "no running program carries happs2"
    assert {o["kind"] for o in ours} == {"happs2"} and {o["kind"] for o in others} == {"happs"}
    assert len(offers("all")) == len(ours) + len(others)
    missing = set(SHOWS) - {o["happ"]["name"] for o in ours}
    assert not missing, f"not in a running program: {missing}"
    import re
    with Ui() as ui:
        s = Screen(ui, NAME, "")
        ui("ui_start", window=NAME, command=[hnav, "--no-welcome", "--debug", NAME])
        try:
            s.click(r'^(\w+)\s+button "Marketplace"')
            s.wait(rf'text "{len(ours)} happs in {len({o["service"] for o in ours})} programs')
            for o in ours: s.wait(rf'button "Open {re.escape(o["happ"]["title"])}"', find=f'Open {o["happ"]["title"]}')
            found = ui("ui_check")
            assert "no faults" in found, found
            for o in ours:
                name, title = o["happ"]["name"], o["happ"]["title"]
                if name not in SHOWS: continue
                s.click(r'^(\w+)\s+text field "Find a happ or program"')
                ui("ui_key", keys=["cmd+a"])
                ui("ui_type", text=title)
                s.click(rf'^(\w+)\s+button "Open {title}"')
                s.wait(rf'text "Launched {name}')
                end, seen = time.time() + 12, ""
                while not re.search(SHOWS[name], seen):
                    assert time.time() < end, f"{name} did not open:\n{seen[:800]}"
                    time.sleep(0.3)
                    try: seen = ui("ui_elements", window=f"{NAME}_{name}")
                    except Exception as e: seen = f"({type(e).__name__})"
                # The tool stays with the window it was asked about last.
                ui("ui_elements", window=NAME)
        finally:
            ui("ui_stop", window=NAME)
            # hnav started these, so the tool cannot stop them.
            for name in SHOWS: subprocess.run(["pkill", "-f", "--", f"--debug {NAME}_{name}$"])
    print(f"ok: the marketplace shows {len(ours)} happs out of the programs, and opens them")


if __name__ == "__main__": main(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/target/hnav"))
