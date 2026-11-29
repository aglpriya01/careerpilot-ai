"""AI features. Every function returns data plus a `source` of "ai" or "rules".

Design principle: AI proposes, the engine verifies. Model output is parsed into a strict
schema and checked against catalog data (task ids, prerequisites, time budget). If the model
is unavailable or returns something invalid, the rule-based result is used instead, so the
product never breaks mid-demo.
"""
import json
import logging

from . import engine, llm
from .roles import INTEREST_TAGS, ROLES
from .skills import LEVELS, SKILLS

log = logging.getLogger("careerpilot.ai")

SYSTEM = ("You are CareerPilot, a practical, encouraging career mentor for students entering technology careers. "
          "Be specific to the student's profile, concise, honest about gaps, and never invent facts or links.")


def profile_brief(profile):
    levels = engine.compute_levels(profile)
    known = [f"{SKILLS[s]['name']} ({LEVELS[v['level']]}{'' if v['verified'] else ', self-rated'})"
             for s, v in levels.items() if v["level"] > 0]
    edu = profile.get("education", {})
    lines = [
        f"Name: {profile.get('name') or 'Student'}",
        f"Education: {edu.get('degree', 'n/a')}, {edu.get('year', 'n/a')}",
        "Interests: " + (", ".join(INTEREST_TAGS.get(i, i) for i in profile.get("interests", [])) or "not specified"),
        "Current skills: " + (", ".join(known) or "none yet"),
        f"Stated goal: {profile.get('goal_text') or 'not sure'}",
        f"Time available: {profile.get('hours_per_week', 10)} h/week for {profile.get('weeks', 12)} weeks",
    ]
    if profile.get("target_role"):
        lines.append("Target role: " + ROLES[profile["target_role"]]["title"])
    return "\n".join(lines)


def _try(fn, *args):
    try:
        return fn(*args)
    except Exception as exc:  # network, JSON or validation problems -> rules fallback
        log.warning("AI fallback (%s): %s", fn.__name__, exc)
        return None


# --------------------------------------------------------------- careers
def career_insights(profile, matches):
    top = matches[:4]
    if llm.available():
        res = _try(_ai_career_insights, profile, top)
        if res:
            return {**res, "source": "ai"}
    return {**_rules_career_insights(profile, top), "source": "rules"}


def _ai_career_insights(profile, top):
    cand = [{"id": m["id"], "title": m["title"], "match": m["score"], "matched_interests": m["matched_interests"],
             "strengths": m["strengths"], "still_to_learn": m["to_learn"] + m["building"]} for m in top]
    user = (f"STUDENT PROFILE\n{profile_brief(profile)}\n\nCANDIDATE CAREER PATHS (scores computed by our engine):\n"
            f"{json.dumps(cand)}\n\nReturn JSON: {{\"headline\": one sentence summarising where this student stands, "
            f"\"roles\": [{{\"id\": <candidate id>, \"why\": two sentences personalised to this student, "
            f"\"first_step\": one concrete action for this week}}], \"next_step\": one sentence on how to choose between the top paths}}")
    data = llm.complete_json(SYSTEM, user)
    ids = {m["id"] for m in top}
    roles = [r for r in data.get("roles", []) if r.get("id") in ids and r.get("why")]
    if not roles or not data.get("headline"):
        raise ValueError("invalid career insight schema")
    return {"headline": str(data["headline"])[:300], "next_step": str(data.get("next_step", ""))[:300],
            "roles": [{"id": r["id"], "why": str(r["why"])[:500], "first_step": str(r.get("first_step", ""))[:300]} for r in roles]}


def _rules_career_insights(profile, top):
    roles = []
    for m in top:
        bits = []
        if m["matched_interests"]:
            bits.append("it lines up with your interest in " + " and ".join(m["matched_interests"]))
        if m["strengths"]:
            bits.append("you already show strength in " + ", ".join(m["strengths"][:2]))
        if not bits:
            bits.append("it is a solid entry point with clear learning paths")
        first = (f"Start with {m['to_learn'][0]}." if m["to_learn"] else
                 (f"Deepen {m['building'][0]}." if m["building"] else "Build a small portfolio project."))
        roles.append({"id": m["id"], "why": f"{m['title']} is a {m['score']}% match: " + "; ".join(bits) + ".",
                      "first_step": first})
    lead = top[0]["title"] if top else "a technology career"
    second = top[1]["title"] if len(top) > 1 else None
    return {"headline": f"Your interests and current skills point most strongly towards {lead}.",
            "next_step": (f"Try a short intro module in both {lead} and {second} this week, then pick the one you enjoy more."
                          if second else "Pick this path and start the roadmap."),
            "roles": roles}


# ------------------------------------------------------------------- gap
def gap_insights(profile, gap):
    if llm.available():
        res = _try(_ai_gap_insights, profile, gap)
        if res:
            return {**res, "source": "ai"}
    return {**_rules_gap_insights(gap), "source": "rules"}


def _ai_gap_insights(profile, gap):
    rows = [{"skill": r["name"], "required": LEVELS[r["required"]], "current": LEVELS[r["current"]],
             "verified": r["verified"], "importance": r["importance"], "hours_to_close": r["hours"]} for r in gap["rows"]]
    user = (f"STUDENT PROFILE\n{profile_brief(profile)}\n\nTARGET ROLE: {gap['title']} (readiness {gap['readiness']}%)\n"
            f"SKILL GAP TABLE: {json.dumps(rows)}\n\nReturn JSON: {{\"summary\": 2-3 sentences interpreting this gap for this "
            f"student, \"quick_wins\": [3 short actions achievable in under a week], \"watch_out\": one risk or common mistake}}")
    data = llm.complete_json(SYSTEM, user, max_tokens=1200)
    wins = [str(w)[:200] for w in data.get("quick_wins", []) if w][:4]
    if not data.get("summary") or not wins:
        raise ValueError("invalid gap insight schema")
    return {"summary": str(data["summary"])[:700], "quick_wins": wins, "watch_out": str(data.get("watch_out", ""))[:300]}


def _rules_gap_insights(gap):
    gaps = [r for r in gap["rows"] if r["gap"] > 0]
    met = [r["name"] for r in gap["rows"] if r["status"] == "met"]
    if not gaps:
        return {"summary": f"You meet every requirement for {gap['title']}. Focus on projects and interviews.",
                "quick_wins": ["Build a capstone project", "Practise interview questions", "Contribute to open source"],
                "watch_out": "Do not stop at tutorials: show your skills through shipped work."}
    top = gaps[:3]
    summary = (f"You are {gap['readiness']}% ready for {gap['title']}. "
               + (f"Strengths: {', '.join(met[:3])}. " if met else "")
               + f"The biggest gaps are {', '.join(r['name'] for r in top)}, roughly {gap['total_hours']} hours of focused work in total.")
    wins = [f"Spend 2 hours on the first {SKILLS[r['skill']]['name']} task from the roadmap" for r in top]
    return {"summary": summary, "quick_wins": wins,
            "watch_out": "Unverified self-ratings are discounted: take the quizzes to confirm your real level."}


# --------------------------------------------------------------- roadmap
def build_roadmap(profile, rid, hours_per_week, weeks, week_offset=0):
    pool, deferred, stats = engine.plan_task_pool(profile, rid, hours_per_week, weeks)
    groups, cap_weeks = engine.baseline_phases(pool, stats, hours_per_week, weeks)
    base = engine.assemble_roadmap(profile, rid, hours_per_week, weeks, pool, deferred, stats, groups, cap_weeks, week_offset)
    note = _rules_coach_note(profile, rid, stats, deferred, weeks, hours_per_week)
    base["coach_note"] = note
    if not llm.available() or not pool:
        return base
    ai = _try(_ai_roadmap, profile, rid, hours_per_week, weeks, week_offset, pool, deferred, stats, cap_weeks)
    return ai or base


def _rules_coach_note(profile, rid, stats, deferred, weeks, hpw):
    title = ROLES[rid]["title"]
    msg = (f"Plan for {title}: about {stats['learn_hours']} hours of learning plus {stats['capstone_hours']} hours on a capstone "
           f"project and {stats['interview_hours']} hours of interview prep across {weeks} weeks at {hpw} h/week.")
    if deferred:
        msg += (f" Your time budget is tight, so I deferred {len(deferred)} advanced task(s) "
                f"(about {sum(t['hours'] for t in deferred)} h). Full readiness would take around {stats['weeks_needed']} weeks at this pace.")
    elif stats["needed_hours"] < 0.75 * stats["learn_budget"]:
        msg += " You are ahead of the requirements, so stretch tasks were added to go deeper."
    return msg


def _ai_roadmap(profile, rid, hpw, weeks, week_offset, pool, deferred, stats, cap_weeks):
    learn_weeks = max(weeks - cap_weeks, 1)
    tasks = [{"id": t["id"], "skill": SKILLS[t["skill"]]["name"], "title": t["title"], "hours": t["hours"],
              "stretch": t["stretch"]} for t in pool]
    user = (f"STUDENT PROFILE\n{profile_brief(profile)}\n\nTARGET ROLE: {ROLES[rid]['title']}\n"
            f"LEARNING WEEKS AVAILABLE (before the capstone phase): {learn_weeks}; {hpw} hours/week.\n"
            f"TASK POOL (every task must be used exactly once, keep tasks of the same skill in the given order): {json.dumps(tasks)}\n\n"
            f"Group the tasks into 2-5 ordered phases that fit this student (e.g. begin with what builds confidence from their "
            f"existing skills and interests; respect prerequisites). Return JSON: {{\"coach_note\": 2 motivating, specific sentences, "
            f"\"phases\": [{{\"title\": short phase name, \"task_ids\": [ids]}}], "
            f"\"tips\": {{<task id>: one short personalised tip (max 25 words)}} for at most 8 of the most important tasks}}")
    data = llm.complete_json(SYSTEM, user, max_tokens=3500)
    by_id = {t["id"]: t for t in pool}
    phases = data.get("phases", [])
    seen = []
    if not (1 <= len(phases) <= 6):
        raise ValueError("bad phase count")
    for ph in phases:
        for tid in ph.get("task_ids", []):
            if tid not in by_id:
                raise ValueError("unknown task id")
            seen.append(tid)
    if sorted(seen) != sorted(by_id):
        raise ValueError("task ids missing or duplicated")
    order = {}
    for i, tid in enumerate(seen):
        sk = by_id[tid]["skill"]
        if sk in order and by_id[order[sk][1]]["level"] > by_id[tid]["level"]:
            raise ValueError("skill order violated")
        order[sk] = (i, tid)
    first_idx = {}
    for i, tid in enumerate(seen):
        first_idx.setdefault(by_id[tid]["skill"], i)
    for sk, i in first_idx.items():
        for pre in SKILLS[sk]["prereqs"]:
            if pre in first_idx and first_idx[pre] > i:
                raise ValueError("prerequisite order violated")
    groups_tasks = [[by_id[t] for t in ph["task_ids"]] for ph in phases if ph.get("task_ids")]
    weeks_alloc = engine._largest_remainder(learn_weeks, [sum(t["hours"] for t in g) for g in groups_tasks])
    groups = [{"tasks": g, "weeks": w} for g, w in zip(groups_tasks, weeks_alloc)]
    titles = {i: str(ph.get("title", ""))[:60] for i, ph in enumerate([p for p in phases if p.get("task_ids")]) if ph.get("title")}
    tips = {k: str(v)[:220] for k, v in (data.get("tips") or {}).items() if k in by_id and v}
    note = str(data.get("coach_note") or "")[:500]
    rm = engine.assemble_roadmap(profile, rid, hpw, weeks, pool, deferred, stats, groups, cap_weeks, week_offset,
                                 coach_note=note + " " + _rules_coach_note(profile, rid, stats, deferred, weeks, hpw),
                                 tips=tips, titles=titles, ai=True)
    return rm
