"""HTTP server + JSON API. Standard library only: `python run.py` is all you need."""
import json
import logging
import mimetypes
import os
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import advisor, engine, llm, store
from .roles import INTEREST_TAGS, ROLES
from .skills import LEVELS, SKILLS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")
log = logging.getLogger("careerpilot")


class ApiError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


# ------------------------------------------------------------------ helpers
def need_profile(body_or_query):
    pid = body_or_query.get("id")
    if isinstance(pid, list):
        pid = pid[0]
    profile = store.load(pid) if pid else None
    if not profile:
        raise ApiError("Profile not found. Create your profile first.", 404)
    return profile


def normalise_profile(data, existing=None):
    p = existing or {"id": store.new_id(), "created_at": engine.now_iso(), "progress": {"done": {}, "activity": [], "projects": {}, "history": []},
                     "assessments": {}}
    p["name"] = str(data.get("name", p.get("name", "")))[:60].strip()
    edu = data.get("education") or p.get("education") or {}
    p["education"] = {"degree": str(edu.get("degree", ""))[:80], "year": str(edu.get("year", ""))[:40]}
    p["interests"] = [i for i in data.get("interests", p.get("interests", [])) if i in INTEREST_TAGS]
    skills = {}
    for sid, val in (data.get("skills") or p.get("skills") or {}).items():
        if sid in SKILLS:
            try:
                v = max(0, min(4, int(val)))
            except (TypeError, ValueError):
                v = 0
            if v:
                skills[sid] = v
    other = str(data.get("other_skills", p.get("other_skills", "")))[:300]
    p["other_skills"] = other
    for sid in engine.parse_free_skills(other):
        skills.setdefault(sid, 1)
    p["skills"] = skills
    p["goal_text"] = str(data.get("goal_text", p.get("goal_text", "Not sure")))[:100]
    role = data.get("target_role", p.get("target_role"))
    p["target_role"] = role if role in ROLES else None
    for key, lo, hi, default in (("hours_per_week", 1, 60, 10), ("weeks", 2, 52, 12)):
        try:
            p[key] = max(lo, min(hi, int(data.get(key, p.get(key, default)))))
        except (TypeError, ValueError):
            p[key] = default
    return p


def with_levels(profile):
    lv = engine.compute_levels(profile)
    return {sid: {**v, "name": SKILLS[sid]["name"], "level_name": LEVELS[v["level"]]} for sid, v in lv.items()}


def public_profile(profile):
    return {k: profile.get(k) for k in ("id", "name", "education", "interests", "skills", "other_skills", "goal_text",
                                        "target_role", "hours_per_week", "weeks", "plan_started")}


def current_week(profile):
    started = profile.get("plan_started")
    if not started:
        return 1
    delta = datetime.now(timezone.utc) - datetime.fromisoformat(started)
    return max(1, delta.days // 7 + 1)


# ------------------------------------------------------------------ handlers
def api_meta(_q, _b):
    provider, model = llm.provider()
    return {
        "ai": {"enabled": provider is not None, "provider": provider, "model": model},
        "roles": [{"id": rid, "title": r["title"], "summary": r["summary"]} for rid, r in ROLES.items()],
        "interests": [{"id": k, "label": v} for k, v in INTEREST_TAGS.items()],
        "skills": [{"id": k, "name": v["name"], "category": v["category"]} for k, v in SKILLS.items()],
        "levels": LEVELS,
    }


def api_profile_save(_q, body):
    existing = store.load(body["id"]) if body.get("id") else None
    old_role = existing.get("target_role") if existing else None
    p = normalise_profile(body, existing)
    if p["target_role"] != old_role:
        p["roadmap"] = None
        p.pop("plan_started", None)
    engine.record_activity(p, "Profile updated" if existing else "Profile created")
    engine.snapshot_readiness(p)
    store.save(p)
    return {"profile": public_profile(p)}


def api_profile_get(q, _b):
    p = need_profile(q)
    status = {"assessed": bool(p.get("assessments")), "has_roadmap": bool(p.get("roadmap")),
              "tasks_done": len(p["progress"]["done"])}
    return {"profile": public_profile(p), "levels": with_levels(p), "status": status}


def api_demo(_q, _b):
    p = normalise_profile({
        "name": "Aarav", "education": {"degree": "B.Tech Computer Science", "year": "2nd Year"},
        "interests": ["ai", "problem_solving"], "skills": {"python": 3, "math": 2}, "goal_text": "Not sure",
        "hours_per_week": 10, "weeks": 12})
    engine.record_activity(p, "Demo profile created")
    store.save(p)
    return {"profile": public_profile(p)}


def api_careers(q, _b):
    p = need_profile(q)
    return {"matches": engine.recommend_careers(p)}


def api_careers_insights(_q, body):
    p = need_profile(body)
    return advisor.career_insights(p, engine.recommend_careers(p))


def api_target(_q, body):
    p = need_profile(body)
    role = body.get("role")
    if role not in ROLES:
        raise ApiError("Unknown career path.")
    if p.get("target_role") != role:
        p["roadmap"] = None
        p.pop("plan_started", None)
    p["target_role"] = role
    p["goal_text"] = ROLES[role]["title"]
    for key in ("hours_per_week", "weeks"):
        if body.get(key):
            p[key] = int(body[key])
    engine.record_activity(p, f"Chose career path: {ROLES[role]['title']}")
    engine.snapshot_readiness(p)
    store.save(p)
    return {"profile": public_profile(p)}


def api_assessment_get(q, _b):
    p = need_profile(q)
    chosen = (q.get("skills", [""])[0] or "").split(",")
    skills = [s for s in chosen if s in SKILLS] or engine.assessment_skills_for(p, p.get("target_role"))
    lv = engine.compute_levels(p)
    return {"skills": [{"id": s, "name": SKILLS[s]["name"], "level": lv[s]["level"], "verified": lv[s]["verified"]} for s in skills],
            "questions": engine.assessment_questions(skills)}


def api_assessment_submit(_q, body):
    p = need_profile(body)
    results, review = engine.grade_assessment(p, body.get("answers") or {})
    if not results:
        raise ApiError("No answers submitted.")
    engine.snapshot_readiness(p)
    store.save(p)
    return {"results": results, "review": review, "levels": with_levels(p)}


def api_gap(q, _b):
    p = need_profile(q)
    if not p.get("target_role"):
        raise ApiError("Choose a target career path first.")
    return engine.skill_gap(p, p["target_role"])


def api_gap_insights(_q, body):
    p = need_profile(body)
    if not p.get("target_role"):
        raise ApiError("Choose a target career path first.")
    return advisor.gap_insights(p, engine.skill_gap(p, p["target_role"]))


def _generate(p, hours, weeks, week_offset=0, replan=False):
    rid = p["target_role"]
    old_version = (p.get("roadmap") or {}).get("version", 0)
    rm = advisor.build_roadmap(p, rid, hours, weeks, week_offset)
    rm["version"] = old_version + 1
    if replan:
        rm["replanned_at"] = engine.now_iso()
    p["roadmap"] = rm
    p["hours_per_week"], p["weeks"] = hours, weeks if not replan else p["weeks"]
    p.setdefault("plan_started", engine.now_iso())
    engine.mark_done(rm, p["progress"]["done"])
    return rm


def api_roadmap_generate(_q, body):
    p = need_profile(body)
    if not p.get("target_role"):
        raise ApiError("Choose a target career path first.")
    hours = max(1, min(60, int(body.get("hours_per_week") or p["hours_per_week"])))
    weeks = max(2, min(52, int(body.get("weeks") or p["weeks"])))
    p["plan_started"] = engine.now_iso()
    rm = _generate(p, hours, weeks)
    engine.record_activity(p, f"Generated a {weeks}-week roadmap for {ROLES[p['target_role']]['title']}")
    store.save(p)
    return {"roadmap": rm, "current_week": 1}


def api_roadmap_get(q, _b):
    p = need_profile(q)
    rm = p.get("roadmap")
    if rm:
        engine.mark_done(rm, p["progress"]["done"])
    return {"roadmap": rm, "current_week": current_week(p)}


def api_roadmap_toggle(_q, body):
    p = need_profile(body)
    rm = p.get("roadmap")
    if not rm:
        raise ApiError("No roadmap yet.")
    task = next((t for ph in rm["phases"] for t in ph["tasks"] if t["id"] == body.get("task_id")), None)
    if not task:
        raise ApiError("Task not found.", 404)
    before = engine.compute_levels(p)
    done = p["progress"]["done"]
    if body.get("done", True):
        done[task["key"]] = {"ts": engine.now_iso(), "title": task["title"], "skill": task["skill"], "hours": task["hours"]}
        engine.record_activity(p, f"Completed: {task['title']}")
    else:
        done.pop(task["key"], None)
    after = engine.compute_levels(p)
    level_ups = [{"skill": SKILLS[s]["name"], "level": LEVELS[after[s]["level"]]}
                 for s in SKILLS if after[s]["level"] > before[s]["level"]]
    for lu in level_ups:
        engine.record_activity(p, f"Level up: {lu['skill']} is now {lu['level']}")
    engine.mark_done(rm, done)
    engine.snapshot_readiness(p)
    store.save(p)
    return {"progress": engine.progress_summary(p), "level_ups": level_ups}


def api_roadmap_replan(_q, body):
    p = need_profile(body)
    if not p.get("roadmap"):
        raise ApiError("Generate a roadmap first.")
    total_weeks = p["weeks"]
    week = int(body.get("current_week") or current_week(p))
    week = max(1, min(week, total_weeks))
    hours = max(1, min(60, int(body.get("hours_per_week") or p["hours_per_week"])))
    remaining = max(2, total_weeks - week + 1)
    before = p["roadmap"]["stats"]
    rm = _generate(p, hours, remaining, week_offset=week - 1, replan=True)
    done_n = len(p["progress"]["done"])
    rm["replan_summary"] = (f"Re-planned from week {week}. {done_n} completed task(s) are credited to your skill levels, "
                            f"so {rm['stats']['learn_hours']} h of learning remain (was {before['learn_hours']} h).")
    engine.record_activity(p, f"Adapted roadmap from week {week}")
    store.save(p)
    return {"roadmap": rm, "current_week": week}


def api_progress(q, _b):
    p = need_profile(q)
    return engine.progress_summary(p)


GET_ROUTES = {"/api/meta": api_meta, "/api/profile": api_profile_get, "/api/careers": api_careers,
              "/api/assessment": api_assessment_get, "/api/gap": api_gap, "/api/roadmap": api_roadmap_get,
              "/api/progress": api_progress}
POST_ROUTES = {"/api/profile": api_profile_save, "/api/demo": api_demo, "/api/careers/insights": api_careers_insights,
               "/api/target": api_target, "/api/assessment": api_assessment_submit, "/api/gap/insights": api_gap_insights,
               "/api/roadmap": api_roadmap_generate, "/api/roadmap/toggle": api_roadmap_toggle,
               "/api/roadmap/replan": api_roadmap_replan}


class Handler(BaseHTTPRequestHandler):
    server_version = "CareerPilot/1.0"

    def log_message(self, fmt, *args):
        log.info("%s %s", self.address_string(), fmt % args)

    def _send(self, status, payload, ctype="application/json"):
        data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store" if ctype == "application/json" else "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def _dispatch(self, routes, query, body):
        path = urlparse(self.path).path.rstrip("/") or "/"
        fn = routes.get(path)
        if not fn:
            return self._send(404, {"error": "Unknown endpoint"})
        try:
            self._send(200, fn(query, body))
        except ApiError as e:
            self._send(e.status, {"error": str(e)})
        except (KeyError, ValueError, TypeError) as e:
            self._send(400, {"error": f"Invalid request: {e}"})
        except Exception as e:  # pragma: no cover
            log.exception("server error")
            self._send(500, {"error": "Something went wrong on the server."})

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            return self._dispatch(GET_ROUTES, parse_qs(parsed.query), {})
        rel = "index.html" if parsed.path in ("/", "") else parsed.path.lstrip("/")
        full = os.path.realpath(os.path.join(STATIC, rel))
        if not full.startswith(STATIC) or not os.path.isfile(full):
            return self._send(404, b"Not found", "text/plain")
        with open(full, "rb") as fh:
            self._send(200, fh.read(), mimetypes.guess_type(full)[0] or "application/octet-stream")

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._send(400, {"error": "Body must be valid JSON"})
        self._dispatch(POST_ROUTES, {}, body)


def load_env(path=None):
    path = path or os.path.join(ROOT, ".env")
    if not os.path.isfile(path):
        return
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def main():
    load_env()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    host, port = os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", "8000"))
    provider, model = llm.provider()
    print(f"CareerPilot AI running at http://{host}:{port}")
    print(f"AI mode: {provider + ' / ' + model if provider else 'rule-based fallback (set GEMINI_API_KEY, ANTHROPIC_API_KEY or OPENAI_API_KEY to enable the LLM)'}")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
