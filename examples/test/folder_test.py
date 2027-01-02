#!/usr/bin/env python3
"""A folder in hnav, live: examples/folder is opened as it is, its flows run on hero_reflex, alone and in their order,
a happ and a screen in it open in windows of their own. The runs are removed after it.

    folder_test.py [HNAV] [--pictures FOLDER]
"""
import os, subprocess, sys, time
from screen import ROOT, Screen, Ui
from tour_test import ask, hidden

NAME, FOLDER = "test_hnav_folder", f"{ROOT}/examples/folder"


def runs():
    all = ask("hero_reflex", "run", "run_query", {"req": {"flow_name": "", "status": [], "since": 0, "offset": 0, "limit": 100}})
    assert all is not None, "hero_reflex does not tell its runs"
    return {r["sid"]: r for r in all if r["flow_name"].startswith("example_") and r["label"].startswith("hnav flows/")}


def opened(ui, name, what):
    """A window that hnav opened by itself."""
    end, seen = time.time() + 12, ""
    while what not in seen:
        assert time.time() < end, f"{name} did not open:\n{seen[:800]}"
        time.sleep(0.3)
        try: seen = ui("ui_elements", window=name)
        except Exception as e: seen = f"({type(e).__name__})"
    ui("ui_elements", window=NAME)


def faultless(ui):
    """No fault in the layout, but for the name of an icon button, which the tool takes for a text that shows."""
    found = ui("ui_check")
    if "no faults" in found: return
    was = ui("ui_elements")
    left = [l for l in found.splitlines() if l.strip() and not hidden(l, was)]
    assert not left, left


def main(hnav, pictures):
    before = set(runs())
    stored = ask("hero_reflex", "define", "flow_find", {"params": {"name": {"op": "prefix", "value": "example_"}}})
    with Ui() as ui:
        s = Screen(ui, NAME, pictures)
        ui("ui_start", window=NAME, command=[hnav, FOLDER, "--debug", NAME])
        try:
            s.wait(r'text "2 happs, 7 flows, 1 screen"')
            s.picture("list")
            faultless(ui)

            # One flow, with a helper of the folder, a value of inputs.toml and one that is typed.
            s.click(r'^(\w+)\s+\S.*"Double it"')
            s.wait(r'text "ready"')
            s.wait(r'with twice\.hflow')
            s.click(r'^(\w+)\s+text field "default: 1"')
            ui("ui_key", keys=["cmd+a"])
            ui("ui_type", text="21")
            s.click(r'^(\w+)\s+button "Run"')
            s.wait(r'text "Result"', 15)
            s.wait(r'"text": ?"folder 42"|folder 42')
            s.picture("ran")
            faultless(ui)

            # In order: the second fails, the third is passed over, the last tidies up.
            s.click(r'^(\w+)\s+\S.*"Is not reached"')
            s.click(r'^(\w+)\s+button "Run all 4 in order"')
            s.click(r'^(\w+)\s+button "Run in order"')
            s.wait(r'a flow before it failed', 25)
            new = {r["flow_name"]: r["status"] for k, r in runs().items() if k not in before}
            end = time.time() + 15
            while new.get("example_stops_tidy") != "succeeded" and time.time() < end:
                time.sleep(0.3)
                new = {r["flow_name"]: r["status"] for k, r in runs().items() if k not in before}
            s.picture("series")
            assert new == {"example_count_double": "succeeded", "example_stops_good": "succeeded", "example_stops_fails": "failed", "example_stops_tidy": "succeeded"}, new

            # The happ and the screen.
            s.click(r'^(\w+)\s+\S.*"Hello"')
            s.click(r'^(\w+)\s+button "Open Hello"')
            opened(ui, f"{NAME}_hello", "Hello world")
            s.click(r'^(\w+)\s+\S.*"Counter"')
            s.click(r'^(\w+)\s+button "Open Counter"')
            opened(ui, f"{NAME}_counter", "Counted: 0")
        except BaseException:
            s.picture("failed")
            raise
        finally:
            ui("ui_stop", window=NAME)
            # hnav started these, so the tool cannot stop them.
            for name in ("hello", "counter"): subprocess.run(["pkill", "-f", "--", f"--debug {NAME}_{name}$"])
            for sid in set(runs()) - before: ask("hero_reflex", "run", "run_remove", {"run_sid": sid})
    assert ask("hero_reflex", "define", "flow_find", {"params": {"name": {"op": "prefix", "value": "example_"}}}) == stored, "a flow was stored"
    print("ok: a folder opens, its flows run alone and in order, and its happ and screen open")


if __name__ == "__main__":
    args = sys.argv[1:]
    pictures = args.pop(args.index("--pictures") + 1) if "--pictures" in args else ""
    args = [a for a in args if a != "--pictures"]
    main(os.path.abspath(args[0] if args else f"{ROOT}/target/hnav"), pictures)
