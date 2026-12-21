import csv, pathlib, sys, xml.etree.ElementTree as ET
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from cases import STORIES, CASES
(ROOT/"docs").mkdir(exist_ok=True)

def results():
    path = ROOT/"results.xml"
    if not path.exists(): return {}
    out = {}
    for t in ET.parse(path).iter("testcase"):
        bad = t.find("failure") if t.find("failure") is not None else t.find("error")
        out[t.get("name")[5:]] = ("PASSED", "") if bad is None else ("FAILED", bad.get("message", "")[:300])
    return out

def write(name, rows):
    with open(ROOT/"docs"/name, "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows(rows)

if __name__ == "__main__":
    r = results()
    write("user_stories.csv", [["Issue Type","Summary","Description"]] + [["Story",n,d] for n,d in STORIES.values()])
    write("test_cases.csv", [["TCID","Summary","Story","Folder","Data","Expected Result","Actual Status"]] +
          [[k,c[2],STORIES[c[0]][0],f"/{STORIES[c[0]][0]}/{c[1]}",c[3],c[4],r.get(k,("NOT RUN",))[0]] for k,c in CASES.items()])
    fails = [(k,m) for k,(s,m) in r.items() if s == "FAILED"]
    lines = ["# Test report", "", f"Executed: {len(r)} | Passed: {len(r)-len(fails)} | Failed: {len(fails)}", "", "## Failures"]
    for k,m in fails:
        c = CASES[k]
        lines += ["", f"### {k}: {c[2]}", f"- Data: {c[3]}", f"- Expected: {c[4]}", f"- Observed: {m.splitlines()[0]}", f"- Screenshot: evidence/test_{k}_0.png"]
    (ROOT/"docs"/"BUG_REPORT.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
