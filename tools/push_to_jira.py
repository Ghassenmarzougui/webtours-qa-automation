"""Creates project, stories, tests, test plan, execution and bugs in Jira Cloud + Xray Cloud."""
import json, os, pathlib, sys, time, requests
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT/"tools")]
from cases import STORIES, CASES
from build_docs import results

env = dict(l.split("=",1) for l in (ROOT/".env").read_text(encoding="utf-8-sig").splitlines() if "=" in l and not l.startswith("#"))
env = {k.strip(): v.strip() for k,v in env.items()}
JIRA, KEY = env["JIRA_URL"].rstrip("/"), env.get("PROJECT_KEY","WT")
XRAY = "https://xray.cloud.getxray.app/api/v2"
AUTH = (env["JIRA_EMAIL"], env["JIRA_TOKEN"])
STATE = ROOT/"jira_state.json"
state = json.loads(STATE.read_text()) if STATE.exists() else {}
save = lambda: STATE.write_text(json.dumps(state, indent=1))

def call(method, url, **kw):
    r = requests.request(method, url, timeout=60, **kw)
    if not r.ok: sys.exit(f"{method} {url}\n{r.status_code} {r.text[:800]}")
    return r.json() if r.text else {}
jira = lambda m,p,**kw: call(m, f"{JIRA}/rest/api/{p}", auth=AUTH, **kw)

def issue(cache, kind, summary, text=""):
    if cache not in state:
        doc = {"type":"doc","version":1,"content":[{"type":"paragraph","content":[{"type":"text","text":text or summary}]}]}
        x = jira("POST","3/issue",json={"fields":{"project":{"key":KEY},"issuetype":{"name":kind},"summary":summary,"description":doc}})
        state[cache] = {"key":x["key"],"id":x["id"]}; save()
    return state[cache]

if requests.get(f"{JIRA}/rest/api/3/project/{KEY}", auth=AUTH, timeout=60).status_code == 404:
    me = jira("GET","3/myself")["accountId"]
    jira("POST","3/project",json={"key":KEY,"name":"WebTours","projectTypeKey":"software",
         "projectTemplateKey":"com.pyxis.greenhopper.jira:gh-simplified-scrum-classic","leadAccountId":me})

have = {t["name"] for t in jira("GET", f"3/project/{KEY}")["issueTypes"]}
missing = {"Story","Bug","Test","Test Plan","Test Execution"} - have
if missing: sys.exit(f"Add these issue types to project {KEY} (Xray project settings), then rerun: {sorted(missing)}")

stories = {k: issue("story_"+k,"Story",n,d) for k,(n,d) in STORIES.items()}
token = call("POST", XRAY+"/authenticate", json={"client_id":env["XRAY_CLIENT_ID"],"client_secret":env["XRAY_CLIENT_SECRET"]})
head = {"Authorization": f"Bearer {token}"}

new = [k for k in CASES if "test_"+k not in state]
if new:
    body = [{"testtype":"Manual","fields":{"project":{"key":KEY},"summary":f"{k} {CASES[k][2]}"},
             "update":{"issuelinks":[{"add":{"type":{"name":"Test"},"outwardIssue":{"key":stories[CASES[k][0]]["key"]}}}]},
             "steps":[{"action":CASES[k][2],"data":CASES[k][3],"result":CASES[k][4]}],
             "xray_test_repository_folder":f"{STORIES[CASES[k][0]][0]}/{CASES[k][1]}"} for k in new]
    job = call("POST", XRAY+"/import/test/bulk", json=body, headers=head)["jobId"]
    while True:
        s = call("GET", f"{XRAY}/import/test/bulk/{job}/status", headers=head)
        if s["status"] not in ("pending","working"): break
        time.sleep(3)
    for i in (s.get("result") or {}).get("issues", []):
        state["test_"+new[i["elementNumber"]]] = {"key":i["key"],"id":i["id"]}
    save()
    if s["status"] != "successful": sys.exit("Test import: " + json.dumps(s)[:800])

plan = issue("plan","Test Plan","WebTours test plan")
q = "mutation($p:String!,$t:[String]!){addTestsToTestPlan(issueId:$p,testIssueIds:$t){warning}}"
g = call("POST", XRAY+"/graphql", headers=head, json={"query":q,"variables":{"p":plan["id"],"t":[state["test_"+k]["id"] for k in CASES]}})
if g.get("errors"): sys.exit(str(g["errors"]))

res = results()
tests = [{"testKey":state["test_"+k]["key"],"status":s,"comment":m or "Automated run"} for k,(s,m) in res.items()]
ex = call("POST", XRAY+"/import/execution", headers=head,
          json={"info":{"project":KEY,"summary":"WebTours automated execution","testPlanKey":plan["key"]},"tests":tests})
for k,(s,m) in res.items():
    if s == "FAILED":
        bug = issue("bug_"+k,"Bug",f"{CASES[k][2]} - expected: {CASES[k][4]}", f"Data: {CASES[k][3]}. {m}")
        if not state.get("linked_"+k):
            jira("POST","3/issueLink",json={"type":{"name":"Relates"},"inwardIssue":{"key":bug["key"]},"outwardIssue":{"key":state["test_"+k]["key"]}})
            state["linked_"+k] = True; save()
            shot = ROOT/"evidence"/f"test_{k}_0.png"
            if shot.exists():
                with shot.open("rb") as f:
                    jira("POST", f"3/issue/{bug['key']}/attachments", headers={"X-Atlassian-Token":"no-check"}, files={"file":(shot.name,f,"image/png")})
print("Done. Plan", plan["key"], "execution", ex.get("key"))
