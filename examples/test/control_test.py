#!/usr/bin/env python3
"""Operates the controls of the pages of hero_proc and hero_router, each in a window of its own, and looks at what they do.
It makes a job, a run and a schedule through their forms (`test_happ_...`) and deletes them; all else is only looked at.

    control_test.py [HNAV] [FOLDER] [NAME...]     FOLDER: where pictures go, "" for none; NAME: only these
"""
import os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from screen import ROOT, Ui, ask, happ

FORM, RUN, PLAN = "test_happ_form", "test_happ_run", "test_happ_plan"


def button(name): return rf'^(\w+)\s+button "(?:{name})"'
def part(name): return rf'^(\w+)\s+button "" = "{name}"'
def field(name): return rf'^(\w+)\s+text field "{name}'
def code(name): return rf'^(\w+)\s+group "(?:{name}), code editor"'  # the editor draws its text itself
def switch(name): return rf'^(\w+)\s+switch "{name}"'


def on(name): return rf'button "" = "{name}" \[[^\]]*\bselected'


def fill(s, name, text):
    s.click(field(name))
    s.ui("ui_key", keys=["ctrl+a"])
    s.ui("ui_type", text=text)


def pick(s, name, option):
    s.click(button(name))
    s.click(rf'^(\w+)\s+list item "" = "{option}"')


def logs(s):
    m = s.wait(r'text "(\d+) lines"')
    whole = int(m[1])
    assert whole > 30, "too few lines to try this"
    s.wait(r'button "Following"')
    fill(s, "Find in the lines", "warn")
    s.wait(r'text "(\d+) of \d+ lines"|text "\d+ lines"')
    s.ui("ui_key", keys=["ctrl+a"]); s.ui("ui_key", keys=["Backspace"])
    s.wait(r'text "\d+ lines"')
    box = s.wait(r'^(\w+)\s+\S.*"Log lines"')[1]
    s.ui("ui_click", on=box)
    s.ui("ui_key", keys=["Home"])
    s.wait(r'text "Paused at line 1 of ')
    s.ui("ui_key", keys=["PageDown"])
    s.wait(r'text "Paused at line (?!1 )\d+ of ')
    s.picture("paused")
    s.ui("ui_key", keys=["End"])
    s.gone(r'text "Paused at line')
    s.click(switch("Wrap")); s.wait(r'switch "Wrap" = "On"')
    s.picture("wrap")
    s.click(part("15 min")); s.wait(on('15 min'))
    s.click(part("Error")); s.wait(on('Error'))
    s.wait(r'text "\d+ lines?"|text "No ')


def scope(s):
    """The logs of one service, picked by typing, and all of them again."""
    fill(s, "Type a service, run or job", "hrou")
    s.click(r'^(\w+)\s+list item "" = "hrouter"')
    s.wait(button("Clear")); time.sleep(1.2)
    other = re.search(r'text "(?:hdb|hfoundry|hindex|hplanner|hreflex)"', s.ui("ui_elements"))
    assert not other, f"lines of another service: {other[0]}"
    s.picture("one")
    s.click(button("Clear")); s.gone(button("Clear"))


def deps(s):
    s.wait(r'text "\d+ dependenc[^"]* between [1-9]\d* service|No service needs another')  # the map is there: before that the switch still moves
    s.click(switch("Every service"))
    s.wait(r'switch "Every service" = "On"')
    s.wait(r'button "hrouter running"', find="hrouter running")
    size = lambda: int(s.wait(r'text "(\d+) %"', find="%")[1])
    # With many services it opens at the smallest size that can be read, and that is not all of it.
    s.click(button("Fit"), find="Fit"); time.sleep(0.4)
    a = size()
    s.click(button("Larger"), find="Larger"); time.sleep(0.4)
    assert size() > a, "it is not larger"
    s.click(button("Fit"), find="Fit"); time.sleep(0.4)
    assert size() == a, "Fit does not go back"
    s.click(switch("As text"), find="As text")
    s.gone(button("Graph"))
    s.click(switch("As text"), find="As text")
    # So small that nobody can read it, a service has no name: larger again, then it is there.
    for _ in range(2): s.click(button("Larger"), find="Larger"); time.sleep(0.4)
    s.click(button("hrouter running"), find="hrouter running")
    s.wait(r'text "(?:The door of a Hero|[^"]*hrouter)', find="hrouter")
    s.picture("graph")


def services(s):
    s.click(button(r"Running \d+"))
    s.gone(r'text "inactive"')
    s.click(button(r"All \d+"))
    s.wait(r'text "inactive"')
    fill(s, "Find a service by name", "hrouter")
    s.wait(r'text "[1-9] of \d+ shown"')
    s.click(button("Open hrouter"))
    s.picture("open")
    s.click(button("(?:Actions|More actions)[^\"]*hrouter"))
    s.wait(r'button "Restart')
    s.picture("menu")
    s.ui("ui_key", keys=["Escape"])


def rows(s):
    """The ticks of a table: what can be done with them comes and goes."""
    s.click(button("Select all"))
    s.wait(r'\d+ selected')
    s.picture("ticked")
    s.click(button("Select all|Clear[^\"]*"))
    s.gone(r'\d+ selected')
    s.click(switch("Archived")); s.wait(r'switch "Archived" = "On"')
    s.click(button(r"Failed \d+"))
    time.sleep(0.6)
    assert 'text "succeeded"' not in s.ui("ui_elements"), "a succeeded job among the failed ones"


def find(s):
    s.click(button("Search services, jobs[^\"]*"))
    s.wait(r'text field "')
    s.ui("ui_type", text="hrouter")
    s.wait(r'(?:button|option|text) "[^"]*hrouter')
    time.sleep(0.6)
    s.picture("found")
    s.ui("ui_key", keys=["Enter"])
    s.wait(r'text "The door of a Hero')


def form(s):
    """A job from its form: a script of two lines, its output and its graph."""
    fill(s, "a name", FORM)
    s.click(code("[^\"]*[Ss]cript|echo[^\"]*"))
    s.ui("ui_type", text="echo form_said_$((40+2))")
    s.ui("ui_key", keys=["Enter"])
    s.ui("ui_type", text="echo and_more")
    s.picture("filled")
    s.click(button("Run job"))
    s.wait(r"form_said_42"); s.wait(r'"and_more"')
    s.click(part("Graph"))
    s.wait(r'text "\d+ %"|Nothing to show|text "[^"]*(?:depend|graph|run)[^"]*"')
    s.picture("graph")


def run(s):
    fill(s, "a run name", RUN)
    s.click(code("Script"))
    s.ui("ui_type", text="echo run_said_$((40+2))")
    s.click(button("\\+ Add job"))
    s.wait(button("job2[^\"]*"))
    s.click(code("Script"))
    s.ui("ui_type", text="echo second")
    s.ui("ui_scroll", x=700, y=780, dy=250)
    s.click(field("Pick others"))
    s.click(r'^(\w+)\s+list item "" = "job1"')
    s.ui("ui_key", keys=["Escape"])
    s.picture("filled")
    s.ui("ui_scroll", x=700, y=780, dy=-900)
    s.click(button("Create & run"), find="Create & run")
    s.wait(r'button "job1 [^"]*"', 15)
    waits = [j["spec"]["depends_on"] for r in ours()[1] for j in ask("hero_proc", "jobs", "run_jobs", {"sid": r}) if j["job"]["name"] == "job2"]
    assert waits and waits[0] and waits[0][0]["job"] == "job1", f"the order of the jobs was not sent: {waits}"
    s.wait(r'button "job1 succeeded[^"]*"', 15); s.wait(r'button "job2 succeeded[^"]*"', 15)
    s.picture("done")


def stats(s):
    s.wait(r'text "\d+ samples|(?:[2-9]|\d\d) samples', 20)
    s.ui("ui_scroll", x=700, y=600, dy=900)
    s.click(part("Memory")); s.wait(on('Memory'))
    s.click(part("CPU")); s.wait(on('CPU'))
    s.picture("charts")


def playground(s):
    # The list of all methods is longer than what is told of a page.
    fill(s, "Filter methods", "board_list")
    s.click(button("board_list"))
    s.click(button("Send[^\"]*|Call[^\"]*|Run"))
    s.wait(r'text "ok"')
    s.picture("answered")
    s.click(part("Input schema")); s.click(part("Description"))
    fill(s, "Filter methods", "card_page")
    s.gone(button("board_exists"))
    s.wait(button("card_page"))


def connect(s):
    s.click(button("View"))
    time.sleep(0.8)
    s.picture("view")
    s.ui("ui_key", keys=["Escape"])
    s.click(part("pyflow")); s.wait(on('pyflow'))
    pick(s, "All domains", "board")
    s.wait(r'button "board')


def docs(s):
    fill(s, "Search the API", "card")
    time.sleep(0.8)
    s.picture("search")
    s.ui("ui_key", keys=["ctrl+a"]); s.ui("ui_key", keys=["Backspace"])
    s.click(button("money · \\d+"))
    s.wait(r'text "money"')
    s.click(button("Try it"))
    s.wait(r'text "money\.\w+"', find="money.")
    fill(s, "Filter methods", "cost_center_get")
    s.wait(button("Send[^\"]*|Call[^\"]*|Run"))


def speed(s):
    s.wait(r"Only reads are offered: 2\d\d"); time.sleep(0.5)
    pick(s, "board.board_get", "board.board_list")
    s.click(r'^(\w+)\s+text field "[^"]*" = "100"')
    s.ui("ui_key", keys=["ctrl+a"]); s.ui("ui_type", text="10")
    s.click(button("Run"))
    s.wait(r'text "1 runs? this session"', 15)
    s.wait(r'text "of 10"')
    assert "money." not in s.ui("ui_elements"), "another method was measured"
    s.picture("measured")


def secrets(s):
    """Only names: no value is asked for."""
    s.click(button(r"Not set \d+"))
    s.gone(button("[^\"]* set\"(?<! not set\")"))
    s.click(button(r"All \d+"))
    fill(s, "Search key", "CANVA")
    s.gone(button("ADMIN_TOKEN[^\"]*"))
    s.click(button("CANVA_KEY[^\"]*"))
    s.gone(r'text "Pick a secret from the list')
    s.picture("one")
    s.click(button("New secret")); time.sleep(0.6)
    s.picture("new")
    s.ui("ui_key", keys=["Escape"])


def usage(s):
    for p in ("By target", "Denied", "Connections", "By key"):
        s.click(part(p)); s.wait(on(p))
        time.sleep(0.4)
    s.click(part("In")); time.sleep(0.5)
    assert 'text "out"' not in s.ui("ui_elements"), "calls out among those in"
    s.click(part("Both"))
    fill(s, "Key, name or target", "ledger")
    s.gone(r'text "market"')
    s.picture("found")


def deploy(s):
    """A stack is chosen; nothing is deployed."""
    s.click(button("Choose a stack…")); time.sleep(0.6)
    s.picture("stacks")
    s.ui("ui_key", keys=["Escape"])
    nodes = [n["name"] for n in ask("hero_router", "deployer", "deploy_node_list_full") or [] if n.get("name")]
    if nodes: s.click(button(re.escape(nodes[0]))); time.sleep(0.5)
    else: s.wait(r'text "Add a node first."')
    s.picture("node")


def activity(s):
    # A press beside an open list shuts it.
    s.click(button("Role: all")); s.wait(r'"Role: expert"')
    s.ui("ui_click", x=1000, y=240); s.gone(r'"Role: expert"')
    pick(s, "Role: all", "Role: fast"); time.sleep(0.6)
    s.click(part("failed")); time.sleep(0.6)
    assert len(re.findall(r'text "running"', s.ui("ui_elements"))) == 1, "a running one among the failed"
    s.picture("failed_ones")


def plan(s):
    """A schedule that is off, from its form."""
    s.click(button("New schedule"))
    s.wait(r'text "start date"')
    fill(s, "a schedule name", PLAN)
    s.click(code("Script")); s.ui("ui_type", text="echo never")
    s.click(switch("Enabled"))
    s.click(r'^(\w+)\s+\S.*"Active from"[^\n]*size \d+x36'); s.gone(r'text "start date"')
    s.click(button("No date")); s.wait(r'text "start date"')
    s.picture("form")
    s.click(button("Create schedule"), find="Create schedule")
    s.wait(r'"disabled"')
    assert [p for p in ask("hero_proc", "jobs", "schedule_list_full") if p["name"] == PLAN and not p["enabled"]], "it was not kept as it was filled in"
    s.picture("kept")


ALL = {
    "logs": ("proc", "logs", logs), "scope": ("proc", "logs", scope), "deps": ("proc", "deps", deps), "services": ("proc", "services", services), "rows": ("proc", "jobs", rows), "find": ("proc", "main", find),
    "form": ("proc", "job_new", form), "run": ("proc", "run_new", run), "stats": ("proc", "stats", stats), "plan": ("proc", "schedules", plan),
    "playground": ("router", "service_playground?name=hero_planner", playground), "connect": ("router", "service_connect?name=hero_planner", connect), "docs": ("router", "service_docs?name=hero_planner", docs),
    "speed": ("router", "service_performance?name=hero_planner", speed), "secrets": ("router", "secrets", secrets), "usage": ("router", "usage", usage), "deploy": ("router", "deploy", deploy), "activity": ("router", "ai_activity", activity),
}


def ours():
    """What this test made and is still there."""
    jobs = [j["sid"] for n in (FORM, RUN) for j in ask("hero_proc", "jobs", "job_query", {"filter": {"name_contains": n, "include_archived": True}}) or [] if j["name"].startswith(n)]
    plans = [p["sid"] for p in ask("hero_proc", "jobs", "schedule_list_full") or [] if p.get("name") == PLAN]
    runs = [r["sid"] for r in ask("hero_proc", "jobs", "run_list_full") or [] if r.get("name") == RUN]
    return jobs, runs, plans


def main(hnav, pictures, names):
    if pictures: os.makedirs(pictures, exist_ok=True)
    assert ours() == ([], [], []), f"there is something of this test already: {ours()}"
    def go(name):
        folder, page, use = ALL[name]
        with Ui() as ui: happ(ui, hnav, folder, f"test_control_{name}", page, use, pictures)
    try:
        with ThreadPoolExecutor(8) as pool:
            tasks = {n: pool.submit(go, n) for n in names or ALL}
        faults = [f"{n}: {type(t.exception()).__name__} {t.exception()}" for n, t in tasks.items() if t.exception()]
    finally:
        _, runs, plans = ours()
        for p in plans: ask("hero_proc", "jobs", "schedule_delete", {"sid": p})
        for r in runs: ask("hero_proc", "jobs", "run_delete", {"sid": r})
        for j in ours()[0]: ask("hero_proc", "jobs", "job_delete", {"sid": j})
    if faults: sys.exit(f"FAILED {len(faults)} of {len(tasks)}\n" + "\n\n".join(faults))
    print(f"ok: the controls of {len(tasks)} pages do what they say")


if __name__ == "__main__": main(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/target/hnav"), sys.argv[2] if len(sys.argv) > 2 else "", sys.argv[3:])
