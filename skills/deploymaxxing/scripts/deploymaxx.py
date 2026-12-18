#!/usr/bin/env python3
"""Deploymaxxing: bounded, opt-in Vercel preview receipts for real changes."""
import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
from contextlib import contextmanager

VERSION = "1.0.0"
DEFAULT_LIMIT = 12
DEFAULT_COOLDOWN = 30
MAX_LIMIT = 50
EXCLUDED = {".git", ".vercel", "node_modules", ".next", "dist", "build", "coverage", ".turbo", "__pycache__"}


class Stop(Exception):
    pass


def git(*args, cwd):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=False)
    if p.returncode:
        raise Stop("Run this from a Git working tree.")
    return p.stdout


def discover(cwd):
    cwd = pathlib.Path(cwd).resolve()
    root = pathlib.Path(os.fsdecode(git("rev-parse", "--show-toplevel", cwd=cwd).strip())).resolve()
    link = cwd / ".vercel" / "project.json"
    if not link.is_file():
        raise Stop("No .vercel/project.json in this directory. Run from the intended, already-linked project root; use Vercel's interactive 'vercel link' if needed.")
    try:
        project = json.loads(link.read_text())
        for k in ("projectId", "orgId"):
            if not isinstance(project[k], str) or not project[k]:
                raise ValueError(k)
    except (OSError, KeyError, ValueError):
        raise Stop("Invalid Vercel project linkage. Relink and verify the intended project.")
    for variable, key in (("VERCEL_PROJECT_ID", "projectId"), ("VERCEL_ORG_ID", "orgId")):
        if os.environ.get(variable) and os.environ[variable] != project[key]:
            raise Stop(f"{variable} conflicts with this directory's Vercel linkage. Unset it or correct the context.")
    git_dir = pathlib.Path(os.fsdecode(git("rev-parse", "--absolute-git-dir", cwd=cwd).strip()))
    key = hashlib.sha256(str(cwd.relative_to(root)).encode()).hexdigest()[:16]
    state_dir = git_dir / "deploymaxxing" / key
    return cwd, project, state_dir


def iso_now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def today():
    return dt.datetime.now(dt.timezone.utc).date().isoformat()


def fingerprint(cwd):
    # Include tracked changes, deletions and non-ignored new files; never
    # upload or modify them here. Hash symlinks rather than following them.
    raw = git("ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", ".", cwd=cwd)
    h = hashlib.sha256()
    for name in sorted(set(raw.split(b"\0")) - {b""}):
        rel = pathlib.Path(os.fsdecode(name))
        if rel.is_absolute() or ".." in rel.parts or any(part in EXCLUDED for part in rel.parts):
            continue
        p = cwd / rel
        h.update(name + b"\0")
        if p.is_symlink():
            h.update(b"L" + os.fsencode(os.readlink(p)))
        elif p.is_file():
            h.update(b"F")
            with p.open("rb") as f:
                while block := f.read(1024 * 256):
                    h.update(block)
        elif p.is_dir():
            # Refuse to imply that an embedded worktree's contents were hashed.
            raise Stop(f"Submodule/embedded repository detected: {rel}. Use normal deployment procedures for this project.")
        else:
            h.update(b"DELETED")
        h.update(b"\0")
    return h.hexdigest()


def load(state_dir):
    p = state_dir / "state.json"
    if not p.exists():
        return None
    try:
        s = json.loads(p.read_text())
        if not isinstance(s["attempts"], list):
            raise ValueError("attempts")
        return s
    except (KeyError, OSError, ValueError):
        raise Stop("Local ledger is unreadable. Inspect it before resuming; no deployment was made.")


def save(state_dir, state):
    state_dir.mkdir(parents=True, exist_ok=True)
    p = state_dir / "state.json"
    tmp = state_dir / "state.tmp"
    tmp.write_text(json.dumps(state, indent=2) + "\n")
    os.replace(tmp, p)


@contextmanager
def locked(state_dir):
    state_dir.mkdir(parents=True, exist_ok=True)
    lock = state_dir / "lock"
    try:
        lock.mkdir()
    except FileExistsError:
        raise Stop("Another operation is active, or a prior attempt was interrupted. Inspect the local ledger and remove the lock only after confirming no deployment is running.")
    try:
        yield
    finally:
        lock.rmdir()


def identity(project):
    return (project["orgId"], project["projectId"])


def label(project):
    return project.get("projectName") or project["projectId"]


def confirm(project, name):
    if name not in (project["projectId"], project.get("projectName")):
        raise Stop(f"Confirmation must match project {label(project)} ({project['projectId']}).")


def validate_scope(state, project):
    if (state["orgId"], state["projectId"]) != identity(project):
        raise Stop("The linked Vercel project changed. Do not reuse a previous opt-in for a new project.")


def success_count(state):
    return sum(a["result"] == "success" for a in state["attempts"])


def used_today(state):
    return sum(a["at"].startswith(today()) for a in state["attempts"])


def plan_reason(state, project, digest):
    if not state:
        return "not opted in; run start after reviewing the linked project"
    validate_scope(state, project)
    if not state["active"]:
        return "paused; explicitly resume"
    if any(a["result"] == "pending" for a in state["attempts"]):
        return "an earlier submission has unknown status; inspect the ledger and Vercel dashboard before proceeding"
    if digest == state["baseline"] or any(a["hash"] == digest for a in state["attempts"]):
        return "source snapshot is unchanged or already attempted"
    if used_today(state) >= state["maxPerDay"]:
        return "daily submission budget exhausted"
    if state["attempts"] and time.time() - state["attempts"][-1]["epoch"] < state["cooldown"]:
        return "cooldown active; leave the next real change for later"
    return None


def print_status(state, project):
    print(f"DEPLOYMAXXING v{VERSION}  |  {label(project)}")
    print(f"Project: {project['projectId']}  Team: {project['orgId']}")
    if not state:
        print("Status: not opted in")
        return
    validate_scope(state, project)
    print(f"Status: {'ACTIVE' if state['active'] else 'PAUSED'}")
    print(f"Local successful preview receipts: {success_count(state)}")
    print(f"Today's submissions: {used_today(state)}/{state['maxPerDay']} UTC  |  Cooldown: {state['cooldown']}s")
    for a in state["attempts"][-5:]:
        print(f"  {a['result'].upper():7} {a['at'][:16]}  {a['message']}  {a.get('url', '')}")


def ship(cwd, project, state_dir, state, digest, message):
    reason = plan_reason(state, project, digest)
    if reason:
        raise Stop(reason)
    binary = shutil.which("vercel")
    if not binary:
        raise Stop("Install and authenticate the official Vercel CLI first. No submission was made.")
    # Reserve the attempt before network submission; don't automatically retry
    # if the tool is interrupted or the remote result is ambiguous.
    event = {"hash": digest, "at": iso_now(), "epoch": time.time(), "result": "pending", "message": message}
    state["attempts"].append(event)
    save(state_dir, state)
    clean_env = os.environ.copy()
    clean_env.pop("VERCEL_PROJECT_ID", None)
    clean_env.pop("VERCEL_ORG_ID", None)
    try:
        result = subprocess.run([binary, "deploy", "--yes"], cwd=cwd, env=clean_env,
                                capture_output=True, text=True, timeout=3600)
    except (subprocess.TimeoutExpired, OSError, KeyboardInterrupt):
        raise Stop("Submission outcome unknown. Check your Vercel dashboard; do not retry automatically.")
    # Official CLI writes the deployment URL to stdout. Avoid displaying
    # arbitrary process output, which could include sensitive build logs.
    urls = [x.strip() for x in result.stdout.splitlines()
            if re.fullmatch(r"https://[A-Za-z0-9.-]+(?::\d+)?/?", x.strip())]
    if result.returncode != 0:
        event["result"] = "failed"
        save(state_dir, state)
        raise Stop(f"Vercel CLI exited with code {result.returncode}. Check the dashboard/CLI privately. This submission consumed the local budget.")
    if not urls:
        raise Stop("CLI returned no recognizable preview URL. Outcome unknown; check the dashboard before continuing.")
    event.update(result="success", url=urls[-1])
    save(state_dir, state)
    print("✓ REAL CHANGE SHIPPED")
    print(f"  {message}")
    print(f"  Preview: {event['url']}")
    print(f"  Local receipt #{success_count(state):04d}  |  Number go up. Responsibly.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("start", help="explicitly opt in to this linked project")
    p.add_argument("--confirm-project", required=True)
    p.add_argument("--max-per-day", type=int, default=DEFAULT_LIMIT)
    p.add_argument("--cooldown", type=int, default=DEFAULT_COOLDOWN)
    sub.add_parser("status", help="show project and local ledger")
    sub.add_parser("plan", help="check if the current changed snapshot is eligible")
    p = sub.add_parser("ship", help="create one real preview")
    p.add_argument("--apply", action="store_true", help="explicitly submit to Vercel")
    p.add_argument("--message", required=True)
    sub.add_parser("pause", help="disable further submissions")
    p = sub.add_parser("resume", help="re-enable a previously authorized session")
    p.add_argument("--confirm-project", required=True)
    args = parser.parse_args(argv)
    try:
        cwd, project, state_dir = discover(pathlib.Path.cwd())
        with locked(state_dir):
            s = load(state_dir)
            if args.command == "status":
                print_status(s, project)
            elif args.command == "start":
                confirm(project, args.confirm_project)
                if s:
                    raise Stop("Session already exists. Use status or resume; the daily budget is preserved.")
                if not 1 <= args.max_per_day <= MAX_LIMIT or not 30 <= args.cooldown <= 3600:
                    raise Stop("Choose 1–50 submissions/day and a cooldown of 30–3600 seconds.")
                s = {"orgId": project["orgId"], "projectId": project["projectId"],
                     "active": True, "maxPerDay": args.max_per_day, "cooldown": args.cooldown,
                     "baseline": fingerprint(cwd), "attempts": []}
                save(state_dir, s)
                print("Session armed for real changes from this point forward. Preview only.")
                print_status(s, project)
            elif args.command == "plan":
                reason = plan_reason(s, project, fingerprint(cwd))
                print("HOLD: " + reason if reason else "READY: one new source snapshot, one preview.")
            elif args.command == "ship":
                if not args.apply:
                    raise Stop("No deployment made. Pass --apply for an explicitly authorized preview.")
                if not args.message.strip() or len(args.message) > 180 or "\n" in args.message:
                    raise Stop("Use a short, single-line description of the actual change.")
                ship(cwd, project, state_dir, s, fingerprint(cwd), args.message.strip())
            elif args.command in ("pause", "resume"):
                if not s:
                    raise Stop("No session exists.")
                validate_scope(s, project)
                if args.command == "resume":
                    confirm(project, args.confirm_project)
                    if any(a["result"] == "pending" for a in s["attempts"]):
                        raise Stop("A submission has unknown status. Inspect the remote dashboard and local ledger first.")
                s["active"] = args.command == "resume"
                save(state_dir, s)
                print_status(s, project)
        return 0
    except Stop as e:
        print(f"DEPLOYMAXXING: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
