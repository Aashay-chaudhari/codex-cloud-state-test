"""Advance the test in a clean clone of its dedicated main branch."""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import secrets
import subprocess

def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()

def require(condition, explanation):
    if not condition:
        raise SystemExit(explanation)

p = argparse.ArgumentParser()
p.add_argument("step", type=int, choices=(1, 2))
p.add_argument("base", help="exact initial commit SHA from setup")
args = p.parse_args()
require(re.fullmatch(r"[0-9a-f]{40}", args.base), "Missing or invalid seed commit")
require(git("branch", "--show-current") == "main", "Wrong branch")
require(not git("status", "--porcelain"), "Dirty working tree")
head = git("rev-parse", "HEAD")
require(git("ls-remote", "--exit-code", "origin", "refs/heads/main").split()[0] == head, "Stale clone")
source = Path("state.json")
state = json.loads(git("show", "HEAD:state.json"))
require(state.get("step") == args.step - 1, "Step is out of sequence or already done")
new = dict(step=args.step, parent=head, utc=dt.datetime.now(dt.timezone.utc).isoformat())
if args.step == 1:
    require(head == args.base and state == {"step": 0}, "Unexpected seed")
    new["marker"] = secrets.token_hex(16)
else:
    require(git("rev-list", "--parents", "-n", "1", head).split() == [head, args.base], "Wrong parent")
    require(state.get("parent") == args.base, "Run 1 has a different seed")
    require(git("diff", "--name-only", args.base, head) == "state.json", "Unexpected files changed")
    require(re.fullmatch(r"[a-f0-9]{32}", state.get("marker", "")), "Invalid marker")
    new["observed_marker"] = state["marker"]
source.write_text(json.dumps(new, indent=2) + "\n")
git("add", "--", "state.json")
git("-c", "user.name=Cloud state test", "-c", "user.email=cloud-test@example.invalid",
    "commit", "-m", f"Test step {args.step} of 2", "--", "state.json")
sha = git("rev-parse", "HEAD")
git("push", "origin", "HEAD:refs/heads/main")
require(git("ls-remote", "--exit-code", "origin", "refs/heads/main").split()[0] == sha, "Push unverified")
print(json.dumps(dict(new, verified_remote_commit=sha)))
