#!/usr/bin/env python3
"""Opens every page of the happs of this Navigator (happs2) on the real services of this Hero, in windows that are not on the screen.
It only looks: nothing is pressed. A page fails when the happ has a problem, a call is refused or the layout has a fault.

    tour_test.py [--hnav PROGRAM] [--pictures FOLDER] [HAPP[/PAGE] | FOLDER]...     by default proc, router and vaults

FOLDER is the source of a happ, such as ../hero_db/services/hero_db/happs2/db.
"""
import argparse, http.client, json, os, re, socket, sys, time, zlib
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, (os.environ.get("BLOOD_LIB") or os.path.expanduser("~/hero/code/blood_lib")) + "/testing")
from blood_ui import Ui

WINDOWS = 4  # at the same time
ROUTER = os.environ.get("HERO_ROUTER") or "hero_router"  # one beside the usual one, such as test_hero_router_blood
REFUSED = re.compile(r"(?:invalid params|unknown method|method not found|there is no (?:element|function|service)|not understood|missing field|not in this version)", re.I)
# The page is there, but what it asks is not: that says nothing about the page.
ABSENT = re.compile(r"socket_absent|surface_not_declared|does not run|is not running|no such service", re.I)
# What the agents happ says of an agent in its list, not of its own service.
OTHER = "It is not running on your Hero right now"


class Router(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(8)
        self.sock.connect(os.path.expanduser(f"~/hero/var/sockets/local/{ROUTER}/rpc.sock"))


def ask(service, domain, method, params={}):
    c = Router("local")
    c.request("POST", f"/local/{service}/api/{domain}/rpc", json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}), {"Content-Type": "application/json"})
    return json.loads(c.getresponse().read()).get("result")


# The program that carries each happ, and where its source is: beside this repo.
HAPPS = {
    "planner": ("hero_planner", "blood_planner/services/hero_planner"),
    "proc": ("hero_proc", "hero_proc/services/hero_proc"),
    "terminal": ("hero_proc", "hero_proc/services/hero_proc"),
    "router": ("hero_router", "hero_router/services/hero_router"),
    "vaults": ("hero_router", "hero_router/services/hero_router"),
    # Of the services in Blood.
    "business": ("blood_business", "blood_business/services/hero_business"),
    "code": ("blood_code", "blood_code/services/hero_code"),
    "files": ("blood_foundry", "blood_foundry/services/blood_foundry"),
    "foundry": ("blood_foundry", "blood_foundry/services/blood_foundry"),
    "books": ("blood_doc_generator", "blood_doc_generator/services/blood_doc_generator"),
    "office": ("blood_office", "blood_office/services/blood_office"),
    "publisher": ("blood_publisher", "blood_publisher/services/blood_publisher"),
    "lab": ("blood_lab", "blood_lab/services/blood_lab"),
    # Of the services in Rust.
    "db": ("hero_db", "hero_db/services/hero_db"),
    "memory": ("hero_db", "hero_db/services/hero_db"),
    "embedder": ("hero_provider_embedder", "hero_provider_embedder/services/hero_provider_embedder"),
    "reflex": ("hero_reflex", "blood_reflex/services/hero_reflex"),
    "calendar": ("hero_communicator", "hero_communicator/services/hero_communicator"),
    "contacts": ("hero_communicator", "hero_communicator/services/hero_communicator"),
    "mail": ("hero_communicator", "hero_communicator/services/hero_communicator"),
    "messages": ("hero_communicator", "hero_communicator/services/hero_communicator"),
    "notes": ("hero_communicator", "hero_communicator/services/hero_communicator"),
    "tasks": ("hero_communicator", "hero_communicator/services/hero_communicator"),
    "base_builder": ("hero_builder", "hero_rust_builder/services/hero_builder"),
    "acp_agents": ("hero_acp", "hero_acp/services/hero_acp"),
    "indexer": ("hero_indexer", "hero_indexer/services/hero_indexer"),
    "researcher": ("hero_researcher", "hero_researcher/services/hero_researcher"),
    "system_sal": ("hero_system_sal", "hero_system_sal/services/hero_system_sal"),
    "translate": ("hero_translate", "hero_translate/services/hero_translate"),
    "voice": ("hero_voice", "hero_voice/services/hero_voice"),
}


def app(happ):
    """What `hnav --app` opens: the happ in the running program, or with HAPPS2=disk its source, before it is built."""
    if os.path.isdir(happ): return os.path.abspath(happ)
    service, source = HAPPS[happ]
    return f"{os.path.dirname(ROOT)}/{source}/happs2/{happ}" if os.environ.get("HAPPS2") == "disk" else f"{service}/{happ}"


def views(happ):
    """The pages of a happ, from the same place."""
    if os.path.isdir(happ) or os.environ.get("HAPPS2") == "disk": files = os.listdir(app(happ) + "/views")
    else:
        inside = [f["path"].split(f"/happs2/{happ}/views/") for f in ask("hero_router", "services", "metadata_file_list", {"req": {"hero": "", "service": HAPPS[happ][0]}}) or []]
        files = [p[1] for p in inside if len(p) == 2 and "/" not in p[1]]
        assert files, f"{HAPPS[happ][0]} runs without the happ {happ}: build and restart it, or set HAPPS2=disk"
    return sorted(f.removesuffix(".hview") for f in files if f.endswith(".hview"))


def addresses():
    """What the pages about one thing are opened with: something that is there."""
    jobs = ask("hero_proc", "jobs", "job_query", {"filter": {"include_archived": False, "archived_only": False, "tags": [], "offset": 0, "limit": 1}}) or []
    runs = ask("hero_proc", "jobs", "run_list") or []
    first = lambda xs: (xs[0].get("sid") if isinstance(xs[0], dict) else xs[0]) if xs else ""
    return {
        "proc/service": "name=hero_router", "proc/service_edit": "name=hero_router", "proc/job": f"sid={first(jobs)}", "proc/run": f"sid={first(runs)}",
        **{f"router/{p}": "name=hero_planner" for p in ("service", "service_connect", "service_diagnostics", "service_docs", "service_logs", "service_performance", "service_playground")},
    }


def hidden(fault, elements):
    """The checker also measures what nobody sees: the name of a button that shows only an icon."""
    what, x, y, w, h = re.match(r"(\w+) at (-?\d+),(-?\d+) size (\d+)x(\d+)", fault).groups()
    x, y = int(x), int(y)
    if what not in ("content_overflow", "pill_pad_asymmetry"): return False
    # "Previous page" and "Next page", below the part of the page that is listed. How wide they are depends on the version of the toolkit.
    if (w, h) in (("81", "32"), ("58", "32"), ("84", "32"), ("61", "32")): return True
    # The toolkit measures the word "following" 3 points too narrow, in its own chip too.
    if (w, h) == ("52", "14") and '"following"' in elements: return True
    # A switch has its words beside it; its own name is for who cannot see it.
    if what == "content_overflow" and re.search(rf'^\w+\s+switch .*?  at {x},{y} size ', elements, re.M): return True
    for bx, by, bw, bh in re.findall(r"^\w+\s+button .*?  at (-?\d+),(-?\d+) size (\d+)x(\d+)$", elements, re.M):
        if int(bw) <= 36 and int(bh) <= 36 and int(bx) <= x < int(bx) + int(bw) and int(by) <= y < int(by) + int(bh): return True
    return False


def pages(wanted):
    for w in wanted:
        happ, _, page = (w.rstrip("/"), "", "") if os.path.isdir(w) else w.partition("/")
        for name in views(happ):
            if page in ("", name): yield happ, name


def visit(happ, page, query, a):
    name = "_".join(re.sub(r".*/(?=[^/]+/services/)", "", os.path.abspath(happ)).split("/")[::4]) if os.path.isdir(happ) else happ  # repo and happ
    window = f"test_tour_{zlib.crc32(f'{name}_{page}'.encode()):08x}"  # a window has a short name
    out = []
    with Ui() as ui:
        try: ui("ui_start", window=window, command=[a.hnav, "--app", app(happ), "--page", page + (f"?{query}" if query else ""), "--debug", window], env=[f"HERO_ROUTER={ROUTER}"])
        except Exception as e: return happ, page, [str(e)[:400]]
        try:
            # Until the answers are in: the texts stay the same.
            was, end = "", time.time() + 6
            while time.time() < end:
                time.sleep(0.7)
                now = ui("ui_elements")
                if now == was: break
                was = now
            if a.pictures: open(f"{a.pictures}/{name}_{page}.png", "wb").write(ui.picture("ui_screenshot"))
            if len(was.splitlines()) < 5: out.append("the page is empty")
            out += sorted({l.strip()[:220] for l in was.splitlines() if REFUSED.search(l)})
            out += sorted({"SERVICE " + l.strip()[:220] for l in was.splitlines() if ABSENT.search(l) and OTHER not in l})
            found = ui("ui_check")
            if "no faults" not in found: out += [l[:150] for l in found.splitlines() if not hidden(l, was)]
        finally: ui("ui_stop", window=window)
    return happ, page, out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--hnav", default=f"{ROOT}/target/hnav")
    p.add_argument("--pictures", default="")
    p.add_argument("what", nargs="*", default=["proc", "router", "vaults"])
    a = p.parse_args()
    a.hnav = os.path.abspath(a.hnav)
    if a.pictures: os.makedirs(a.pictures, exist_ok=True)
    known = addresses()
    todo = list(pages(a.what))
    with ThreadPoolExecutor(WINDOWS) as pool: seen = list(pool.map(lambda x: visit(*x, known.get("/".join(x), ""), a), todo))
    bad = [s for s in seen if s[2]]
    for happ, page, faults in bad:
        print(f"{happ}/{page}")
        for f in faults[:6]: print("   ", f)
        if len(faults) > 6: print(f"    and {len(faults) - 6} more")
    print(f"{'FAILED' if bad else 'ok'}: {len(seen) - len(bad)} of {len(seen)} pages are right")
    sys.exit(1 if bad else 0)
