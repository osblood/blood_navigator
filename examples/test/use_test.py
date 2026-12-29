#!/usr/bin/env python3
"""Uses the happs of hero_proc and hero_router on the real services: filters, sorts, turns pages, opens rows and menus,
and does the whole life of a job and of a session. What it changes is only what it made itself (`test_happ_...`).

    use_test.py [HNAV] [FOLDER]     FOLDER: where pictures go
"""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
from screen import ROOT, Ui, ask, forget_jobs, happ

JOB, SESSION = "test_happ_job", "test_happ_menu"


def jobs(): return ask("hero_proc", "jobs", "job_query", {"filter": {"name_contains": JOB, "include_archived": True}}) or []


def job(s):
    """A job: found by its name in the list, opened, its output read, and deleted with a yes."""
    s.click(r'^(\w+)\s+text field "Find a job by name')
    s.ui("ui_type", text=JOB)
    s.wait(r'button "All 1"')
    s.click(rf'^(\w+)\s+text "{JOB}"  at \d+,3')
    s.wait(r'text "Job \w+ · one-shot')
    s.wait(r'happ_said_42')
    s.picture("job")
    s.click(r'^(\w+)\s+button "More actions for this job"')
    s.click(r'^(\w+)\s+button "Delete…"')
    s.wait(rf'Delete the job {JOB}\?')
    s.picture("sure")
    assert jobs(), "it was deleted before the yes"
    s.click(r'^(\w+)\s+button "Delete"')
    s.wait(r'text "(?:0 jobs|\d+ jobs)')
    end = time.time() + 5
    while jobs() and time.time() < end: time.sleep(0.1)
    assert not jobs(), "the job is still there"


def session(s):
    """The menu of the right button, and a dialog that does something."""
    s.click(rf'^(\w+)\s+text "{SESSION}"', button="right")
    s.wait(r'button "Duplicate"')
    s.picture("menu")
    s.click(r'^(\w+)\s+button "Rename…"')
    s.click(r'^(\w+)\s+text field "[^"]*" = "' + SESSION + '"')
    s.ui("ui_key", keys=["ctrl+a"])
    s.ui("ui_type", text=SESSION + "_two")
    s.click(r'^(\w+)\s+button "Rename"  ')
    s.gone(rf'Rename {SESSION}')
    s.wait(rf'text "{SESSION}_two"')


def services(s):
    """Tables: pages, sorting, a filter and a row that opens."""
    first = lambda: [l.split('"')[1] for l in s.ui("ui_elements").splitlines() if " text " in l and " at 244," in l and l.endswith("x16")]
    s.click(r'^(\w+)\s+button "" = "All \d+"')
    s.wait(r'text "\d+ services · 25 per page"')
    a = first()
    s.click(r'^(\w+)\s+button "Service"')
    time.sleep(0.5)
    b = first()
    s.click(r'^(\w+)\s+button "Service"')
    time.sleep(0.5)
    c = first()
    assert len({str(x) for x in (a, b, c)}) > 1 and b != c, f"sorting changes nothing: {b[:3]} and {c[:3]}"
    s.click(r'^(\w+)\s+text field "Filter by name')
    s.ui("ui_type", text="hero_proc")
    s.wait(r'text "[1-9] services?')
    s.picture("filtered")
    s.click(r'^(\w+)\s+text "hero_proc"')
    s.wait(r'text "hero_proc\b')
    s.gone(r'text field "Filter by name')
    s.picture("service")


def main(hnav, pictures):
    # Alone, these are what the test may touch.
    assert not jobs(), f"there is a job {JOB} already"
    ask("hero_proc", "jobs", "job_create", {"req": {"spec": {"name": JOB, "interpreter": "sh", "script": "echo happ_said_$((40+2))", "tags": ["test_happ"]}}})
    ask("hero_proc", "terminal", "terminal_create", {"req": {"name": SESSION}})
    def run(x):
        with Ui() as ui: happ(ui, hnav, *x, pictures)
    faults = []
    try:
        with ThreadPoolExecutor(3) as pool:
            tasks = {x[1]: pool.submit(run, x) for x in (("proc", "test_use_job", "jobs", job), ("proc", "test_use_session", "terminal", session), ("router", "test_use_services", "services", services))}
        faults = [f"{n}: {t.exception()}" for n, t in tasks.items() if t.exception()]
    finally:
        for j in jobs(): ask("hero_proc", "jobs", "job_delete", {"sid": j["sid"]})
        for n in ask("hero_proc", "terminal", "terminal_tree", {"prefix": ""}) or []:
            if n["path"].startswith(SESSION): ask("hero_proc", "terminal", "terminal_kill", {"req": {"name": n["path"], "recursive": False}})
        forget_jobs(f"term_{SESSION}", f"term_{SESSION}_two")
    if faults: sys.exit("FAILED\n" + "\n\n".join(faults))
    print("ok: a job, a session and the services, used as a person does")


if __name__ == "__main__": main(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/target/hnav"), sys.argv[2] if len(sys.argv) > 2 else "")
