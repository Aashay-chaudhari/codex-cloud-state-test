"""Read-only audit of the two pushes from a new clone, independent of the run logs."""
import json, subprocess, sys, re
def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()
def check(ok, detail):
    if not ok:
        raise SystemExit(detail)
base = sys.argv[1]
check(re.fullmatch(r"[0-9a-f]{40}",base), "Invalid seed")
second = git("rev-parse","HEAD")
check(git("ls-remote","--exit-code","origin","refs/heads/main").split()[0]==second, "Stale checkout")
first = git("rev-parse", "HEAD^")
for i, (prev, cur) in enumerate(((base, first),(first,second)),1):
    check(git("rev-list","--parents","-n","1",cur).split()==[cur,prev],"Unexpected history")
    check(git("diff","--name-only", prev,cur)=="state.json","Unexpected changed files")
    state = json.loads(git("show",cur+":state.json"))
    check(state.get("step")==i and state.get("parent")==prev,"Invalid state")
    if i==1:
        marker=state.get("marker","")
        check(re.fullmatch("[a-f0-9]{32}",marker),"Missing first marker")
    else:
        check(state.get("observed_marker")==marker, "Marker did not carry over")
print(json.dumps({"git_chain":"PASS", "seed":base,"first":first,"second":second,"marker":marker}))
