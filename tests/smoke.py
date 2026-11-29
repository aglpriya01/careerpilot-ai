"""Manual end-to-end smoke run of the API handlers (no HTTP). Usage: python tests/smoke.py"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["CAREERPILOT_DB"] = tempfile.mktemp(suffix=".db")
from careerpilot import server  # noqa: E402


def call(fn, q=None, b=None):
    return fn(q or {}, b or {})


d = call(server.api_demo)["profile"]
pid = d["id"]
m = call(server.api_careers, {"id": [pid]})["matches"]
print([(x["title"], x["score"]) for x in m[:4]])
print(call(server.api_careers_insights, b={"id": pid})["headline"])
call(server.api_target, b={"id": pid, "role": "ai_ml"})
g = call(server.api_gap, {"id": [pid]})
print(g["readiness"], g["total_hours"], [r["name"] for r in g["rows"][:4]])
rm = call(server.api_roadmap_generate, b={"id": pid, "hours_per_week": 10, "weeks": 12})["roadmap"]
for ph in rm["phases"]:
    print(ph["index"], ph["title"], ph["start_week"], ph["end_week"], len(ph["tasks"]), sum(t["hours"] for t in ph["tasks"]))
print(rm["coach_note"])
print("deferred", len(rm["deferred"]), rm["stats"])
for t in rm["phases"][0]["tasks"]:
    r = call(server.api_roadmap_toggle, b={"id": pid, "task_id": t["id"], "done": True})
    if r["level_ups"]:
        print("level ups:", r["level_ups"])
print(r["progress"]["percent"], r["progress"]["readiness"])
rp = call(server.api_roadmap_replan, b={"id": pid, "current_week": 4})["roadmap"]
print(rp["replan_summary"], [(p["title"], p["start_week"], p["end_week"]) for p in rp["phases"]])
q = call(server.api_assessment_get, {"id": [pid]})
print(len(q["questions"]), [s["name"] for s in q["skills"]])
ans = {x["id"]: 0 for x in q["questions"]}
print([(r["name"], r["correct"], r["total"], r["level_name"]) for r in call(server.api_assessment_submit, b={"id": pid, "answers": ans})["results"]][:4])
for role in server.ROLES:
    call(server.api_target, b={"id": pid, "role": role})
    for hpw, w in ((5, 8), (10, 12), (20, 24)):
        rm = call(server.api_roadmap_generate, b={"id": pid, "hours_per_week": hpw, "weeks": w})["roadmap"]
        tot = sum(t["hours"] for ph in rm["phases"] for t in ph["tasks"])
        assert rm["phases"][-1]["end_week"] <= w, (role, hpw, w, rm["phases"][-1]["end_week"])
        print(role, hpw, w, "hours", tot, "budget", hpw * w, "phases", len(rm["phases"]), "deferred", len(rm["deferred"]))
print("OK")
