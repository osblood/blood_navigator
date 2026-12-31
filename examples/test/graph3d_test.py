#!/usr/bin/env python3
"""Uses the graph in space (Graph3D) on the map of hero_reflex as a person does: picks a service, opens it, turns, zooms and finds.

    graph3d_test.py [--hnav PROGRAM] [--app FOLDER] [--pictures FOLDER] [--light]
"""
import argparse, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tour_test import ROOT, Ui

LINE = re.compile(r'^\S+\s+(\w[\w ]*?) "(.*)"\s.*?at (-?\d+),(-?\d+) size (\d+)x(\d+)')
a = argparse.ArgumentParser()
a.add_argument("--hnav", default=ROOT + "/target/hnav")
a.add_argument("--app", default=os.path.dirname(ROOT) + "/hero_reflex/services/hero_reflex/happs2/reflex")
a.add_argument("--pictures")
a.add_argument("--light", action="store_true")
a = a.parse_args()
ui, name = Ui(), "test_graph3d_" + ("light" if a.light else "dark")


def parts():
    return [(m[1], m[2], *map(int, m.groups()[2:])) for m in map(LINE.match, ui("ui_elements").splitlines()) if m]


def graph():
    for role, label, x, y, w, h in parts():
        m = re.match(r"3D graph of (\d+) nodes and (\d+) links", label)
        if m: return int(m[1]), int(m[2]), (x, y, w, h)
    raise AssertionError("there is no graph on the page")


def until(what, ask, secs=8):
    end = time.time() + secs
    while time.time() < end:
        got = ask()
        if got: return got
        time.sleep(0.15)
    raise AssertionError("not seen: " + what)


def picture(what):
    if a.pictures:
        os.makedirs(a.pictures, exist_ok=True)
        open(f"{a.pictures}/graph3d_{what}_{'light' if a.light else 'dark'}.png", "wb").write(ui.picture("ui_screenshot"))


def shows(text): return any(p[1] == text for p in parts())


ui("ui_start", window=name, command=[os.path.abspath(a.hnav), "--app", os.path.abspath(a.app), "--page", "map", "--light" if a.light else "--dark", "--debug", name])
try:
    nodes, links, box = until("the links", lambda: (lambda g: g if g[1] > 0 else None)(graph()))
    picture("all")
    # The page finds one: it is picked, and in the middle of the picture.
    ui("ui_click", on="find a card… (Enter jumps)")
    ui("ui_type", text="hero_proc")
    ui("ui_key", keys=["Enter"])
    until("the panel", lambda: shows("Open in Catalog"))
    time.sleep(1.2)
    x, y, w, h = graph()[2]
    cx, cy = x + w // 2, y + h // 2
    picture("picked")
    # The right button opens it: its domains come out.
    ui("ui_click", x=cx, y=cy, button="right")
    until("its domains", lambda: graph()[0] > nodes)
    time.sleep(2.0)
    more = graph()[0]
    picture("opened")
    ui("ui_hover", x=cx, y=cy)
    until("what it is", lambda: any("to close" in p[1] for p in parts()))
    picture("pointed")
    # Twice on it closes it again.
    ui("ui_click", x=cx, y=cy, clicks=2)
    until("closed", lambda: graph()[0] == nodes)
    ui("ui_click", x=cx, y=cy, button="right")
    until("its domains again", lambda: graph()[0] == more)
    # One of its domains opens too, and shows its actions.
    ui("ui_click", on="find a card… (Enter jumps)")
    ui("ui_key", keys=["End"] + ["Backspace"] * 12)
    ui("ui_type", text="jobs")
    ui("ui_key", keys=["Enter"])
    time.sleep(1.5)
    picture("domain")
    ui("ui_click", x=cx, y=cy, button="right")
    until("its actions", lambda: graph()[0] > more + 10)
    time.sleep(2.0)
    all_open = graph()[0]
    picture("actions")
    ui("ui_click", on="Fit")
    time.sleep(1.0)
    picture("actions_fit")
    before = [p for p in parts() if p[1] == "hero_reflex"]
    ui("ui_drag", x=x + 60, y=y + h - 60, to_x=x + 260, to_y=y + h - 90)
    assert [p for p in parts() if p[1] == "hero_reflex"] != before, "a drag did not turn it"
    ui("ui_click", on="Fit")
    time.sleep(1.0)
    picture("fit")
    print(f"ok: {nodes} nodes, {more} with a service open, {all_open} with a domain open, {links} links")
finally:
    ui("ui_stop", window=name)
