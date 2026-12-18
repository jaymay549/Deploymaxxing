import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "skills/deploymaxxing/scripts/deploymaxx.py"


class DeploymaxxTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name) / "repo"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.link = self.root / ".vercel/project.json"
        self.link.parent.mkdir()
        self.link.write_text(json.dumps({"orgId":"team_test","projectId":"prj_test","projectName":"demo"}))
        (self.root / ".gitignore").write_text(".vercel/\n.env*\n")
        self.file = self.root / "index.html"
        self.file.write_text("Submt")
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        self.bin = pathlib.Path(self.tmp.name) / "bin"
        self.bin.mkdir()
        self.received = pathlib.Path(self.tmp.name) / "received.txt"
        shim = self.bin / "vercel"
        shim.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$TEST_RECEIVED"\ncase "$TEST_MODE" in\n fail) exit 2 ;;\n unknown) exit 0 ;;\n *) echo "https://demo-123.vercel.app" ;;\nesac\n')
        shim.chmod(0o755)
        self.env = os.environ.copy()
        for k in ("VERCEL_PROJECT_ID", "VERCEL_ORG_ID"):
            self.env.pop(k, None)
        self.env.update(PATH=str(self.bin) + os.pathsep + os.environ["PATH"], TEST_RECEIVED=str(self.received))

    def cmd(self,*args,ok=True):
        r = subprocess.run([sys.executable,str(SCRIPT),*args],cwd=self.root,env=self.env,capture_output=True,text=True)
        self.assertEqual(r.returncode == 0,ok,r.stdout+r.stderr)
        return r.stdout+r.stderr

    def start(self, limit=12):
        self.cmd("start","--confirm-project","demo","--max-per-day",str(limit))

    def ship(self,ok=True):
        return self.cmd("ship","--apply","--message","fix typo",ok=ok)

    def state(self):
        state_path=next((self.root/".git/deploymaxxing").glob("*/state.json"))
        return state_path, json.loads(state_path.read_text())

    def advance_clock(self):
        path,s=self.state()
        s["attempts"][-1]["epoch"]-=60
        path.write_text(json.dumps(s))

    def test_requires_opt_in(self):
        self.assertIn("not opted in",self.ship(ok=False))
        self.assertFalse(self.received.exists())

    def test_requires_exact_project(self):
        self.assertIn("Confirmation must match",self.cmd("start","--confirm-project","other",ok=False))

    def test_preview_only_and_real_change(self):
        self.start()
        self.assertIn("unchanged",self.ship(ok=False))
        self.file.write_text("Submit")
        self.assertIn("READY",self.cmd("plan"))
        self.assertIn("No deployment made",self.cmd("ship","--message","fix typo",ok=False))
        self.assertIn("Local receipt #0001",self.ship())
        self.assertEqual(self.received.read_text(),"deploy --yes\n")
        self.assertIn("already attempted",self.ship(ok=False))
        self.assertIn("1/12",self.cmd("status"))

    def test_pause_and_resume(self):
        self.start()
        self.file.write_text("Submit")
        self.cmd("pause")
        self.assertIn("paused",self.ship(ok=False))
        self.cmd("resume","--confirm-project","prj_test")
        self.ship()

    def test_cooldown(self):
        self.start()
        self.file.write_text("Submit")
        self.ship()
        self.file.write_text("Send")
        self.assertIn("cooldown",self.ship(ok=False))
        self.advance_clock()
        self.assertIn("#0002",self.ship())

    def test_daily_budget_includes_failure(self):
        self.start(1)
        self.file.write_text("Submit")
        self.env["TEST_MODE"]="fail"
        self.assertIn("code 2",self.ship(ok=False))
        self.file.write_text("Send")
        self.assertIn("budget exhausted",self.ship(ok=False))
        self.assertIn("receipts: 0",self.cmd("status"))

    def test_unknown_result_blocks_next_attempt(self):
        self.start()
        self.file.write_text("Submit")
        self.env["TEST_MODE"]="unknown"
        self.assertIn("Outcome unknown",self.ship(ok=False))
        self.file.write_text("Send")
        self.assertIn("unknown status",self.ship(ok=False))
        self.assertEqual(self.received.read_text(),"deploy --yes\n")

    def test_conflicting_scope(self):
        self.start()
        self.env["VERCEL_PROJECT_ID"]="prj_wrong"
        self.assertIn("conflicts",self.cmd("plan",ok=False))

    def test_link_change(self):
        self.start()
        self.link.write_text(json.dumps({"orgId":"team_other","projectId":"prj_other","projectName":"other"}))
        self.assertIn("project changed",self.cmd("plan",ok=False))

    def test_ignored_file_not_a_change(self):
        self.start()
        (self.root/".env.local").write_text("NOT_A_REAL_SECRET=test")
        self.assertIn("unchanged",self.ship(ok=False))
        self.assertFalse(self.received.exists())

    def test_new_and_deleted_source(self):
        self.start()
        (self.root/"about.html").write_text("About")
        self.assertIn("READY",self.cmd("plan"))
        self.ship()
        self.advance_clock()
        self.file.unlink()
        self.assertIn("READY",self.cmd("plan"))
        self.ship()


if __name__ == "__main__":
    unittest.main()
