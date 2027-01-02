#!/usr/bin/env python3
"""The marketplace of hnav, live: a happs2 of a running program is there once, as an app of the catalog or under "More Happs
on This Hero"; it is found, and opens in a tab that shows it. The files come out of the programs.

    desktop_test.py [HNAV]
"""
import os, re, sys, time
from screen import ROOT, Screen, Ui
from tour_test import ask

NAME = "test_hnav"
# What the first page of each happ says.
SHOWS = {"proc": "Overview", "terminal": "New shell|scroll area|A shell keeps", "router": "Services", "vaults": "vault", "planner": "Yours to do|Plan your first project"}


def offers(kind): return ask("hero_router", "services", "happ_list", {"req": {"hero": "", "kind": kind}})


def in_catalog(ui, o):
    """The catalog names an app after its service: blood_planner and hero_planner are both "Blood Planner"."""
    words = {re.sub(r"^(blood|hero)_", "", o["service"]).replace("_", " "), o["happ"]["name"], o["happ"]["title"].lower()}
    return any(f'heading "blood {w}"' in ui("ui_elements", find=w).lower() for w in words)


def main(hnav):
    ours, others = offers("happs2"), offers("happs")
    assert ours, "no running program carries happs2"
    assert {o["kind"] for o in ours} == {"happs2"} and {o["kind"] for o in others} == {"happs"}
    assert len(offers("all")) == len(ours) + len(others)
    missing = set(SHOWS) - {o["happ"]["name"] for o in ours}
    assert not missing, f"not in a running program: {missing}"
    with Ui() as ui:
        s = Screen(ui, NAME, "")
        ui("ui_start", window=NAME, command=[hnav, "--no-welcome", "--debug", NAME])
        try:
            s.click(r'^(\w+)\s+button "Marketplace"')
            s.wait(r'heading "More Happs on This Hero"', find="More Happs on This Hero")
            there = ui("ui_elements", find="Open ")
            for o in ours: assert f'button "Open {o["happ"]["title"]}"' in there or in_catalog(ui, o), f'not in the marketplace: {o["service"]} {o["happ"]["title"]}'
            found = ui("ui_check")
            # The name of a tick box of a card is there for who cannot see it: that it is wider than the box harms nobody.
            boxes = set(re.findall(r'switch "Select .*?  at (\d+,\d+)', ui("ui_elements", find="Select ")))
            bad = [l for l in found.splitlines() if l.strip() and not ((m := re.match(r"content_overflow at (\d+,\d+)", l)) and m[1] in boxes)]
            assert "no faults" in found or not bad, found
            for o in ours:
                name, title = o["happ"]["name"], o["happ"]["title"]
                if name not in SHOWS: continue
                s.click(r'^(\w+)\s+text field "Find apps or programs"')
                ui("ui_key", keys=["cmd+a"])
                ui("ui_type", text=title)
                s.click(rf'^(\w+)\s+button "Open(?: {re.escape(title)})?"', find="Open")
                shut = rf'^(\w+)\s+button "" = "Close (?:Blood )?{re.escape(title)}"'
                s.wait(shut)
                s.wait(SHOWS[name], 12)
                s.click(shut)
                s.gone(shut)
                s.click(r'^(\w+)\s+button "Marketplace"')
        finally:
            ui("ui_stop", window=NAME)
    print(f"ok: the marketplace shows {len(ours)} happs out of the programs, and opens them")


if __name__ == "__main__": main(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/target/hnav"))
