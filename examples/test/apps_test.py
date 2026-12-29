#!/usr/bin/env python3
"""Uses the happs that came over from Hero Navigator, on the real services: reads a book, makes and removes a contact with a
form that is made from the schema of the service, opens a deal, a repository and a flow. It removes what it made (`test_happ_...`).

    apps_test.py [HNAV] [FOLDER]     FOLDER: where pictures go
"""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
from screen import ROOT, Ui, ask, happ

CONTACT = "test_happ_contact"


def contacts(): return [c for c in ask("blood_business", "contacts", "contact_list_full") or [] if c.get("display_name") == CONTACT]


def forget():
    for c in contacts(): ask("blood_business", "contacts", "contact_delete", {"sid": c["sid"]})


def books(s):
    """Found by its title, opened, turned to the next page, and back to all."""
    s.click(r'^(\w+)\s+text field "Find a book', find="Find a book")
    s.ui("ui_type", text="hero_broker")
    s.click(r'^(\w+)\s+button "AI Broker Specification', find="AI Broker")
    s.wait(r'text "1 of \d+"', find=" of ")
    s.picture("page")
    s.click(r'^(\w+)\s+button "Page after"', find="Page after")
    s.wait(r'text "2 of \d+"', find=" of ")
    s.click(r'^(\w+)\s+button "All books"')
    s.wait(r'text field "Find a book', find="Find a book")


def contact(s):
    """The form comes from the schema: its fields, and one that is needed."""
    s.click(r'^(\w+)\s+button "New contact"')
    s.wait(r'text "Display name')
    s.picture("form")
    field = s.wait(r'^\w+\s+text "Display name.*  at (\d+),(\d+)')
    s.ui("ui_click", x=int(field[1]) + 40, y=int(field[2]) + 34)
    s.ui("ui_type", text=CONTACT)
    s.click(r'^(\w+)\s+button "(?:Save|Create|Add)[^"]*"')
    end = time.time() + 6
    while not contacts() and time.time() < end: time.sleep(0.1)
    assert contacts(), "the form saved nothing"
    s.wait(CONTACT, find=CONTACT)
    s.picture("saved")


def deal(s):
    """A card without a press of its own is picked by the board."""
    s.click(r'^(\w+)\s+text "Delta Cold Chain — cold variant"', find="Delta")
    s.wait(r'Probability', find="Probability")
    s.click(r'^(\w+)\s+button "Open"  ', find="Open")
    s.wait(r'Delta Cold Chain', find="Delta")
    s.picture("deal")


def repository(s):
    s.click(r'^(\w+)\s+(?:text|button) "test"')
    s.wait(r'(?:Files|History|Commits)')
    s.picture("repo")


def flow(s):
    """What is typed is checked and drawn."""
    s.wait(r'text "valid"')
    s.wait(r'greeting')
    s.picture("flow")


USES = [("books", "main", books), ("business", "contacts", contact), ("business", "pipeline", deal), ("foundry", "main", repository), ("reflex", "edit", flow)]


def run(use, hnav, pictures):
    with Ui() as ui: happ(ui, hnav, use[0], f"test_apps_{use[2].__name__}", use[1], use[2], pictures)
    return use[2].__name__


if __name__ == "__main__":
    a = [os.path.abspath(x) for x in sys.argv[1:]]
    hnav, pictures = a[0] if a else f"{ROOT}/target/hnav", a[1] if len(a) > 1 else ""
    if pictures: os.makedirs(pictures, exist_ok=True)
    forget()
    bad = []
    try:
        with ThreadPoolExecutor(3) as pool:
            jobs = [(u[2].__name__, pool.submit(run, u, hnav, pictures)) for u in USES]
            for name, j in jobs:
                try: j.result(); print("ok:", name)
                except Exception as e: bad.append(name); print(f"FAILED: {name}: {str(e)[:1800]}")
    finally: forget()
    sys.exit(1 if bad else 0)
