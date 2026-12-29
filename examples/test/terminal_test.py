#!/usr/bin/env python3
"""The terminal of a happ, on the real hero_proc: opens a shell, types in it, runs a full-screen program and ends it.

    terminal_test.py [HNAV] [FOLDER]     FOLDER: where pictures go

What the test opened is closed again, also when it fails. Shells that were there are not touched.
"""
import os, sys, time
from screen import ROOT, Screen, Ui, ask, forget_jobs, happ


def shells(): return {s["sid"]: s["name"] for s in ask("hero_proc", "pty", "pty_list", {"filter": {"tag": "navigator_terminal"}}) or [] if s["state"] in ("starting", "running")}


def old_shells(): return {n["path"] for n in ask("hero_proc", "terminal", "terminal_tree", {"prefix": "test_happ"}) or [] if n["is_session"]}


class Shell(Screen):
    def use(self, cols, rows):
        """What is seen is what the shell worked out, not what was typed."""
        self.click(r'^(\w+)\s+group "Terminal"')
        time.sleep(0.8)
        self.line("echo test_$((40+2)) $(tput cols)x$(tput lines)")
        got = self.wait(r'text "test_42 (\d+)x(\d+)')
        assert int(got[1]) > cols and int(got[2]) > rows, f"the shell thinks it is {got[1]} by {got[2]}"
        self.line("printf '\\033[1;31mred \\033[42mground\\033[0m\\n'")
        self.wait(r'text "red "'); self.wait(r'text "ground"')
        self.picture("shell")
        # A full-screen program, and the screen as it was after it.
        self.line("printf 'one\\ntwo\\n' | less -K")
        self.wait(r'text "one"')
        self.picture("less")
        self.ui("ui_type", text="q")
        self.wait(r'text "test_42')
        self.line("sleep 100")
        time.sleep(0.4)
        # The tool has another name for the Ctrl key of a Mac.
        self.ui("ui_key", keys=["super+c" if sys.platform == "darwin" else "ctrl+c"])
        self.line("echo after_$((1+1))")
        self.wait(r'text "after_2')
        self.picture("end")


def main(hnav, pictures):
    before = shells()
    def terminal(s):
        s.click(r'^(\w+)\s+button "(?:New shell|\+)')
        end = time.time() + 8
        while not shells().keys() - before.keys() and time.time() < end: time.sleep(0.1)
        assert shells().keys() - before.keys(), "no shell was opened"
        s.use(100, 30)

    def proc(s):
        s.click(r'^(\w+)\s+text "(?:test_)?happ_shell"')
        s.use(40, 10)

    with Ui() as ui:
        try: happ(ui, hnav, "terminal", "test_terminal_happ", "", terminal, pictures, Shell)
        finally:
            opened = {sid: name for sid, name in shells().items() if sid not in before}
            for sid in opened: ask("hero_proc", "pty", "pty_close", {"req": {"sid": sid, "op_id": f"test_close_{sid}", "signal": "HUP", "timeout_ms": 3000}})
            forget_jobs(*(f"pty_{name}" for name in opened.values()))
        assert shells() == before, "a shell of the test is still there"
        ask("hero_proc", "terminal", "terminal_create", {"req": {"name": "test_happ_shell"}})
        try: happ(ui, hnav, "proc", "test_proc_terminal", "terminal", proc, pictures, Shell)
        finally:
            ask("hero_proc", "terminal", "terminal_kill", {"req": {"name": "test_happ_shell", "recursive": False}})
            forget_jobs("term_test_happ_shell")
        assert not old_shells(), "a session of the test is still there"
    print("ok: the terminals of hero_proc, on both wires")


if __name__ == "__main__": main(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/target/hnav"), sys.argv[2] if len(sys.argv) > 2 else "")
