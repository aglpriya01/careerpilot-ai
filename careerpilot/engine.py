"""Deterministic core of CareerPilot AI.

The engine is the source of truth for numbers (levels, gaps, hours, weeks) so
the product always works offline and so AI output can be validated against it.
The AI layer (advisor.py) personalises, explains and re-orders on top of it.
"""
import hashlib
import math
import re
import time
from datetime import datetime, timezone

from .assessment_bank import BANK
from .roles import INTEREST_TAGS, PROJECTS, ROLES
from .skills import ALIAS_INDEX, LEVELS, SKILLS


# ----------------------------------------------------------------- helpers
def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def task_key(skill, title):
    return f"{skill}|{title}"


def task_id(key):
    return hashlib.sha1(key.encode()).hexdigest()[:10]


def parse_free_skills(text):
    """Map free text like 'Python, flask, tableau' onto catalog skill ids."""
    found = set()
    for tok in re.split(r"[,;/\n]+|\band\b", (text or "").lower()):
        tok = tok.strip()
        if tok in ALIAS_INDEX:
            found.add(ALIAS_INDEX[tok])
    return found


# ------------------------------------------------------------ skill levels
def compute_levels(profile):
    """Effective level per skill from self rating, verified quiz result and completed tasks."""
    self_ratings = profile.get("skills", {})
    assessments = profile.get("assessments", {})
    done = profile.get("progress", {}).get("done", {})
    out = {}
    for sid, spec in SKILLS.items():
        rating = int(self_ratings.get(sid, 0) or 0)
        assessed = assessments.get(sid)
        if assessed:
            base, verified = assessed["level"], True
        else:
            # Unverified claims are discounted: 1->1, 2->2, 3->2, 4->3
            base, verified = (int(rating * 0.75 + 0.5) if rating else 0), False
        level = base
        for lvl in range(base + 1, 5):
            tasks = [t for t in spec["tasks"] if t[0] == lvl]
            if tasks and all(task_key(sid, t[1]) in done for t in tasks):
                level = lvl
            else:
                break
        out[sid] = {"self": rating, "base": base, "level": level,
                    "credit": level - base, "verified": verified}
    return out


def level_from_assessment(correct, total, self_rating=0):
    f = correct / total if total else 0
    if f >= 0.99:
        return 4 if self_rating >= 4 else 3
    if f >= 0.66:
        return 2
    if f >= 0.33:
        return 1
    return 0


def role_readiness(levels, role_id):
    req = ROLES[role_id]["requirements"]
    total = sum(imp for _, imp in req.values())
    got = sum(imp * min(levels[s]["level"] / rl, 1.0) for s, (rl, imp) in req.items())
    return got / total if total else 0.0


# ---------------------------------------------------------- career matching
def recommend_careers(profile):
    levels = compute_levels(profile)
    interests = set(profile.get("interests", []))
    goal = (profile.get("goal_text") or "").lower()
    results = []
    for rid, role in ROLES.items():
        weights = sorted(role["interests"].values(), reverse=True)
        denom = sum(weights[:2]) or 1
        matched = [t for t in interests if t in role["interests"]]
        interest_score = min(1.0, sum(role["interests"][t] for t in matched) / denom) if interests else 0.3
        fit = role_readiness(levels, rid)
        goal_hit = 1.0 if goal and (rid.replace("_", " ") in goal or role["title"].lower() in goal
                                    or any(w in goal for w in role["title"].lower().split("/")[0].split()[:1])) else 0.0
        if goal and goal not in ("not sure", "unsure", "don't know"):
            score = 0.5 * interest_score + 0.35 * fit + 0.15 * goal_hit
        else:
            score = 0.58 * interest_score + 0.42 * fit
        req = role["requirements"]
        strengths = [SKILLS[s]["name"] for s, (rl, _) in req.items() if levels[s]["level"] >= rl]
        partial = [SKILLS[s]["name"] for s, (rl, _) in req.items() if 0 < levels[s]["level"] < rl]
        missing = [SKILLS[s]["name"] for s, (rl, _) in req.items() if levels[s]["level"] == 0]
        hours = sum(h for _, _, h in _gap_tasks(levels, rid))
        results.append({
            "id": rid, "title": role["title"], "summary": role["summary"], "day_to_day": role["day_to_day"],
            "score": round(score * 100), "interest_match": round(interest_score * 100),
            "skill_fit": round(fit * 100),
            "matched_interests": [INTEREST_TAGS[t] for t in matched],
            "strengths": strengths[:4], "building": partial[:4], "to_learn": missing[:4],
            "hours_to_ready": hours,
        })
    results.sort(key=lambda r: -r["score"])
    return results


def _gap_tasks(levels, rid):
    out = []
    for sid, (rl, _) in ROLES[rid]["requirements"].items():
        for lvl, title, hrs in SKILLS[sid]["tasks"]:
            if levels[sid]["base"] < lvl <= rl:
                out.append((sid, title, hrs))
    return out


# -------------------------------------------------------------- gap analysis
def skill_gap(profile, rid):
    levels = compute_levels(profile)
    done = profile.get("progress", {}).get("done", {})
    rows = []
    for sid, (rl, imp) in ROLES[rid]["requirements"].items():
        cur = levels[sid]
        gap = max(0, rl - cur["level"])
        hrs = sum(h for lvl, t, h in SKILLS[sid]["tasks"]
                  if cur["level"] < lvl <= rl and task_key(sid, t) not in done)
        rows.append({
            "skill": sid, "name": SKILLS[sid]["name"], "category": SKILLS[sid]["category"],
            "required": rl, "current": cur["level"], "base": cur["base"], "verified": cur["verified"],
            "importance": imp, "gap": gap, "hours": hrs,
            "status": "met" if gap == 0 else ("partial" if cur["level"] > 0 else "missing"),
            "priority": round(gap * imp, 1),
        })
    rows.sort(key=lambda r: (-r["priority"], r["name"]))
    readiness = role_readiness(levels, rid)
    return {
        "role": rid, "title": ROLES[rid]["title"], "readiness": round(readiness * 100),
        "rows": rows, "total_hours": sum(r["hours"] for r in rows),
        "strengths": [r["name"] for r in rows if r["status"] == "met"],
        "biggest_gaps": [r["name"] for r in rows if r["gap"] > 0][:3],
    }


# ------------------------------------------------------------------ projects
def recommend_projects(profile, rid, limit=4):
    levels = compute_levels(profile)
    readiness = role_readiness(levels, rid)
    target_level = 1 if readiness < 0.35 else (2 if readiness < 0.7 else 3)
    statuses = profile.get("progress", {}).get("projects", {})
    scored = []
    for p in PROJECTS:
        if rid not in p["roles"]:
            continue
        known = sum(1 for s in p["skills"] if levels[s]["level"] >= 1)
        ready = known / len(p["skills"])
        learn = len(p["skills"]) - known
        score = 3 - abs(p["level"] - target_level) * 1.2 + ready
        reason = []
        if p["level"] == target_level:
            reason.append("matches your current level")
        elif p["level"] > target_level:
            reason.append("a stretch goal once your foundations are solid")
        else:
            reason.append("a quick win to build momentum")
        if known:
            reason.append("uses skills you already have: " + ", ".join(SKILLS[s]["name"] for s in p["skills"] if levels[s]["level"] >= 1))
        if learn:
            reason.append("teaches: " + ", ".join(SKILLS[s]["name"] for s in p["skills"] if levels[s]["level"] < 1))
        scored.append((score, {**p, "level_name": ["", "Beginner", "Intermediate", "Advanced"][p["level"]],
                               "skill_names": [SKILLS[s]["name"] for s in p["skills"]],
                               "why": "; ".join(reason), "status": statuses.get(p["id"], "not_started")}))
    scored.sort(key=lambda x: -x[0])
    return [p for _, p in scored[:limit]]


# ------------------------------------------------------------------- roadmap
def _order_skills(skill_ids, importance):
    """Topological order by prerequisites (only inside the gap set); ties by importance."""
    remaining = set(skill_ids)
    ordered = []
    while remaining:
        ready = [s for s in remaining if not (set(SKILLS[s]["prereqs"]) & remaining - {s})]
        if not ready:
            ready = list(remaining)
        ready.sort(key=lambda s: (-importance[s], SKILLS[s]["name"]))
        ordered.append(ready[0])
        remaining.discard(ready[0])
    return ordered


def _largest_remainder(total, weights, minimum=1):
    n = len(weights)
    if n == 0:
        return []
    total = max(total, n * minimum)
    s = sum(weights) or 1
    raw = [total * w / s for w in weights]
    out = [max(minimum, int(r)) for r in raw]
    while sum(out) < total:
        i = max(range(n), key=lambda k: raw[k] - out[k])
        out[i] += 1
    while sum(out) > total:
        cand = [k for k in range(n) if out[k] > minimum]
        if not cand:
            break
        i = min(cand, key=lambda k: raw[k] - out[k])
        out[i] -= 1
    return out


def plan_task_pool(profile, rid, hours_per_week, weeks):
    """Choose which tasks fit in the time budget. Returns (pool, deferred, stats)."""
    levels = compute_levels(profile)
    done = profile.get("progress", {}).get("done", {})
    req = ROLES[rid]["requirements"]
    importance = {s: imp for s, (_, imp) in req.items()}

    tasks = []
    for sid, (rl, imp) in req.items():
        for lvl, title, hrs in SKILLS[sid]["tasks"]:
            key = task_key(sid, title)
            if levels[sid]["base"] < lvl <= rl and key not in done:
                tasks.append({"key": key, "skill": sid, "level": lvl, "title": title, "hours": hrs,
                              "importance": imp, "stretch": False})

    budget = hours_per_week * weeks
    capstone = max(8, min(40, round(budget * 0.2)))
    interview = max(3, round(budget * 0.05))
    learn_budget = max(budget - capstone - interview, hours_per_week)
    needed = sum(t["hours"] for t in tasks)

    deferred = []
    pool = list(tasks)
    if needed > learn_budget:
        # breadth first: defer the most advanced tasks (of the least important skills) first,
        # so foundations of every required skill survive a tight timeline
        order = sorted(pool, key=lambda t: (-t["level"], t["importance"], -t["hours"]))
        total = needed
        for t in order:
            if total <= learn_budget:
                break
            pool.remove(t)
            deferred.append(t)
            total -= t["hours"]
    elif needed < 0.75 * learn_budget:
        # adaptive stretch: learner is ahead of the plan, so go deeper on the most important skills
        total = needed
        for sid, (rl, imp) in sorted(req.items(), key=lambda kv: -kv[1][1]):
            for lvl, title, hrs in SKILLS[sid]["tasks"]:
                key = task_key(sid, title)
                if lvl > rl and lvl > levels[sid]["base"] and key not in done and total + hrs <= 0.9 * learn_budget:
                    pool.append({"key": key, "skill": sid, "level": lvl, "title": title, "hours": hrs,
                                 "importance": imp, "stretch": True})
                    total += hrs

    order = _order_skills({t["skill"] for t in pool}, importance)
    pool.sort(key=lambda t: (order.index(t["skill"]), t["level"]))
    for t in pool:
        t["id"] = task_id(t["key"])
    for t in deferred:
        t["id"] = task_id(t["key"])
    stats = {"budget_hours": budget, "capstone_hours": capstone, "interview_hours": interview,
             "learn_hours": sum(t["hours"] for t in pool), "needed_hours": needed,
             "weeks_needed": math.ceil((needed + capstone + interview) / max(hours_per_week, 1)),
             "learn_budget": learn_budget}
    return pool, deferred, stats


def baseline_phases(pool, stats, hours_per_week, weeks):
    """Group tasks into phases with week ranges (used directly or as AI fall-back)."""
    capstone_weeks = max(1, round((stats["capstone_hours"] + stats["interview_hours"]) / max(hours_per_week, 1)))
    learn_weeks = max(weeks - capstone_weeks, 1)
    if not pool:
        return [], capstone_weeks
    n_target = max(1, min(5, round(learn_weeks / 3)))
    total_hours = sum(t["hours"] for t in pool)
    target = total_hours / n_target
    groups, current, hours = [], [], 0
    by_skill = []
    for t in pool:
        if by_skill and by_skill[-1][0] == t["skill"]:
            by_skill[-1][1].append(t)
        else:
            by_skill.append((t["skill"], [t]))
    for _, tasks in by_skill:
        current.extend(tasks)
        hours += sum(t["hours"] for t in tasks)
        if hours >= target * 0.9 and len(groups) < n_target - 1:
            groups.append(current)
            current, hours = [], 0
    if current:
        groups.append(current)
    wk = _largest_remainder(learn_weeks, [sum(t["hours"] for t in g) for g in groups])
    return [{"tasks": g, "weeks": w} for g, w in zip(groups, wk)], capstone_weeks


def assemble_roadmap(profile, rid, hours_per_week, weeks, pool, deferred, stats, groups, capstone_weeks,
                     week_offset=0, coach_note="", tips=None, titles=None, ai=False):
    """Turn grouped tasks into the final roadmap structure with week numbers."""
    tips = tips or {}
    titles = titles or {}
    levels = compute_levels(profile)
    req = ROLES[rid]["requirements"]
    phases, cursor = [], 1
    for gi, g in enumerate(groups):
        tasks, w = g["tasks"], max(1, g["weeks"])
        hours = sum(t["hours"] for t in tasks) or 1
        per_week = hours / w
        cum = 0.0
        out_tasks = []
        for t in tasks:
            wk = min(w, int(cum / per_week) + 1) if per_week else 1
            cum += t["hours"]
            out_tasks.append({"id": t["id"], "key": t["key"], "skill": t["skill"], "skill_name": SKILLS[t["skill"]]["name"],
                              "title": t["title"], "hours": t["hours"], "week": week_offset + cursor + wk - 1,
                              "level": t["level"], "stretch": t.get("stretch", False), "done": False,
                              "tip": tips.get(t["id"], ""), "type": "learn"})
        skills_in = []
        for t in tasks:
            if t["skill"] not in skills_in:
                skills_in.append(t["skill"])
        name = titles.get(gi) or phase_title(skills_in)
        goal = ", ".join(f"{LEVELS[min(req[s][0], max(t['level'] for t in tasks if t['skill'] == s))]} {SKILLS[s]['name']}"
                         for s in skills_in[:3])
        phases.append({"index": gi + 1, "title": name, "weeks": w, "start_week": week_offset + cursor,
                       "end_week": week_offset + cursor + w - 1, "milestone": f"Reach: {goal}",
                       "skills": skills_in, "resources": _resources(skills_in), "tasks": out_tasks})
        cursor += w

    # capstone + interview phase
    projects = recommend_projects(profile, rid, 1)
    cap_hours, int_hours = stats["capstone_hours"], stats["interview_hours"]
    cap_tasks = []
    if projects:
        p = projects[0]
        share = max(1, round(cap_hours / (len(p["deliverables"]) + 1)))
        cap_tasks.append(("Scope your capstone: " + p["title"] + " and write a one-page plan", share))
        for d in p["deliverables"]:
            cap_tasks.append(("Deliver: " + d, share))
    else:
        cap_tasks.append(("Build and document an end-to-end portfolio project", cap_hours))
    cap_tasks.append(("Record a 3-minute demo and polish the README", max(1, int_hours // 3)))
    cap_tasks.append(("Practise 10 common interview questions for the role out loud", max(1, int_hours // 2)))
    cap_tasks.append(("Update your resume and LinkedIn with the project and skills", max(1, int_hours // 4)))
    cap_out = []
    for i, (title, hrs) in enumerate(cap_tasks):
        key = f"capstone|{rid}|{title}"
        cap_out.append({"id": task_id(key), "key": key, "skill": "capstone", "skill_name": "Capstone & career prep",
                        "title": title, "hours": hrs, "week": week_offset + cursor + (i * capstone_weeks) // len(cap_tasks),
                        "level": 0, "stretch": False, "done": False, "tip": "", "type": "project"})
    phases.append({"index": len(phases) + 1, "title": "Capstone project & interview prep", "weeks": capstone_weeks,
                   "start_week": week_offset + cursor, "end_week": week_offset + cursor + capstone_weeks - 1,
                   "milestone": "Reach: a deployed portfolio project and interview-ready answers", "skills": [],
                   "resources": [], "tasks": cap_out})
    return {
        "role": rid, "role_title": ROLES[rid]["title"], "hours_per_week": hours_per_week, "weeks": weeks,
        "created_at": now_iso(), "week_offset": week_offset, "phases": phases, "deferred": [
            {"skill": SKILLS[t["skill"]]["name"], "title": t["title"], "hours": t["hours"]} for t in deferred],
        "stats": stats, "coach_note": coach_note, "generated_by": "ai" if ai else "rules",
        "version": 1,
    }


def phase_title(skill_ids):
    names = [SKILLS[s]["name"].split(" (")[0] for s in skill_ids]
    if len(names) <= 2:
        return " & ".join(names)
    return f"{names[0]}, {names[1]} +{len(names) - 2} more"


def _resources(skill_ids):
    seen, out = set(), []
    for s in skill_ids:
        for title, url in SKILLS[s]["resources"][:2]:
            if url not in seen:
                seen.add(url)
                out.append({"skill": SKILLS[s]["name"], "title": title, "url": url})
    return out


def generate_roadmap(profile, rid, hours_per_week, weeks, week_offset=0):
    """Rules-only roadmap (also the validated fall-back for the AI roadmap)."""
    pool, deferred, stats = plan_task_pool(profile, rid, hours_per_week, weeks)
    groups, cap_weeks = baseline_phases(pool, stats, hours_per_week, weeks)
    return assemble_roadmap(profile, rid, hours_per_week, weeks, pool, deferred, stats, groups, cap_weeks, week_offset)


def mark_done(roadmap, done):
    """Set the done flag on tasks from the progress log and return counts."""
    total = finished = 0
    for ph in roadmap["phases"]:
        for t in ph["tasks"]:
            t["done"] = t["key"] in done
            total += 1
            finished += t["done"]
        ph["done"] = all(t["done"] for t in ph["tasks"]) if ph["tasks"] else False
    return total, finished


# ------------------------------------------------------------------ progress
def record_activity(profile, text):
    prog = profile.setdefault("progress", {})
    prog.setdefault("activity", []).insert(0, {"ts": now_iso(), "text": text})
    del prog["activity"][60:]


def snapshot_readiness(profile):
    rid = profile.get("target_role")
    if not rid:
        return
    levels = compute_levels(profile)
    prog = profile.setdefault("progress", {})
    hist = prog.setdefault("history", [])
    val = round(role_readiness(levels, rid) * 100)
    if not hist or hist[-1]["value"] != val:
        hist.append({"ts": now_iso(), "value": val})
        del hist[:-40]


def progress_summary(profile):
    prog = profile.get("progress", {})
    done = prog.get("done", {})
    rid = profile.get("target_role")
    roadmap = profile.get("roadmap")
    total = finished = 0
    phases = []
    if roadmap:
        total, finished = mark_done(roadmap, done)
        for ph in roadmap["phases"]:
            n = len(ph["tasks"])
            d = sum(1 for t in ph["tasks"] if t["done"])
            phases.append({"index": ph["index"], "title": ph["title"], "done": d, "total": n,
                           "start_week": ph["start_week"], "end_week": ph["end_week"], "milestone": ph["milestone"]})
    archived = len([k for k in done if not roadmap or k not in {t["key"] for p in roadmap["phases"] for t in p["tasks"]}])
    overall_total = total + archived
    overall_done = finished + archived
    levels = compute_levels(profile)
    skills = []
    if rid:
        for sid, (rl, _) in ROLES[rid]["requirements"].items():
            skills.append({"skill": sid, "name": SKILLS[sid]["name"], "level": levels[sid]["level"], "required": rl,
                           "start": levels[sid]["base"]})
    days = sorted({a["ts"][:10] for a in prog.get("activity", []) if a["text"].startswith("Completed")}, reverse=True)
    streak = 0
    if days:
        cursor = datetime.now(timezone.utc).date()
        for d in days:
            dd = datetime.fromisoformat(d).date()
            if (cursor - dd).days <= 1:
                streak += 1
                cursor = dd
            else:
                break
    projects = prog.get("projects", {})
    badges = []
    if overall_done >= 1: badges.append({"name": "First step", "desc": "Completed your first task"})
    if overall_done >= 5: badges.append({"name": "Momentum", "desc": "5 tasks completed"})
    if overall_done >= 15: badges.append({"name": "On a roll", "desc": "15 tasks completed"})
    if any(a.get("level") for a in profile.get("assessments", {}).values()): badges.append({"name": "Verified", "desc": "Took a skill assessment"})
    if any(p["done"] == p["total"] and p["total"] for p in phases): badges.append({"name": "Phase cleared", "desc": "Finished a roadmap phase"})
    if any(v == "done" for v in projects.values()): badges.append({"name": "Builder", "desc": "Completed a portfolio project"})
    readiness = round(role_readiness(levels, rid) * 100) if rid else None
    return {
        "role": rid, "role_title": ROLES[rid]["title"] if rid else None, "readiness": readiness,
        "tasks_done": overall_done, "tasks_total": overall_total,
        "percent": round(100 * overall_done / overall_total) if overall_total else 0,
        "hours_done": round(sum(v.get("hours", 0) for v in done.values())),
        "phases": phases, "skills": skills, "streak": streak, "badges": badges,
        "history": prog.get("history", []), "activity": prog.get("activity", [])[:8],
        "projects_done": sum(1 for v in projects.values() if v == "done"),
        "projects_active": sum(1 for v in projects.values() if v == "in_progress"),
        "next_task": next((t for ph in (roadmap or {}).get("phases", []) for t in ph["tasks"] if not t["done"]), None),
    }


# ----------------------------------------------------------------- assessment
def assessment_skills_for(profile, rid=None):
    """Skills worth testing: required for the target role (or claimed by the student)."""
    skills = []
    if rid:
        skills = [s for s in ROLES[rid]["requirements"] if s in BANK]
    claimed = [s for s, v in profile.get("skills", {}).items() if v and s in BANK and s not in skills]
    return skills + claimed


def assessment_questions(skill_ids):
    out = []
    for sid in skill_ids:
        for i, (q, opts, _, _) in enumerate(BANK.get(sid, [])):
            out.append({"id": f"{sid}:{i}", "skill": sid, "skill_name": SKILLS[sid]["name"], "q": q, "options": opts})
    return out


def grade_assessment(profile, answers):
    """answers: {"skill:idx": chosen_option_index}. Updates profile['assessments']."""
    per_skill, review = {}, []
    for qid, chosen in answers.items():
        sid, idx = qid.split(":")
        if sid not in BANK or int(idx) >= len(BANK[sid]):
            continue
        q, opts, correct, why = BANK[sid][int(idx)]
        ok = int(chosen) == correct
        d = per_skill.setdefault(sid, {"correct": 0, "total": 0})
        d["total"] += 1
        d["correct"] += ok
        review.append({"id": qid, "skill": SKILLS[sid]["name"], "q": q, "correct": ok,
                       "your_answer": opts[int(chosen)] if 0 <= int(chosen) < len(opts) else "(skipped)",
                       "right_answer": opts[correct], "explain": why})
    results = []
    for sid, d in per_skill.items():
        rating = int(profile.get("skills", {}).get(sid, 0) or 0)
        lvl = level_from_assessment(d["correct"], d["total"], rating)
        prev = compute_levels(profile)[sid]["level"]
        profile.setdefault("assessments", {})[sid] = {"correct": d["correct"], "total": d["total"], "level": lvl, "ts": now_iso()}
        results.append({"skill": sid, "name": SKILLS[sid]["name"], **d, "level": lvl, "level_name": LEVELS[lvl],
                        "claimed": rating, "previous": prev})
        record_activity(profile, f"Assessed {SKILLS[sid]['name']}: {d['correct']}/{d['total']} ({LEVELS[lvl]})")
    return results, review
