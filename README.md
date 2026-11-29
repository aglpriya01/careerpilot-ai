# CareerPilot AI: AI-Powered Career Development Platform

Built for the **UnsaidTalks Hackathon (29 Nov 2026)**. CareerPilot moves a student from *"I don't know what to do"* to a **personalised, adaptive, trackable plan** for a technology career.

## Demo video

> **Screen recording of the working project:** https://drive.google.com/file/d/1CtuzOoAKZdMKmTxZaew2OweUjv86-k5o/view?usp=drive_link
> (Set sharing to "Anyone with the link can view".)


## Focus: three features, done properly

The hackathon FAQ asks for *"a functional MVP with a few well-implemented core features"*, so CareerPilot goes deep on the three that matter most for the journey **where I stand -> what I lack -> what to do next**, rather than wide on all seven.

| # | Core feature | What makes it strong |
|---|---|---|
| 1 | **Skill check + AI skill-gap analysis** | 51 quiz questions across 17 skills verify what the student *really* knows (unverified self-ratings are discounted). The gap table shows required vs current level per skill, ranked by gap x importance, with hours to close; the AI interprets it and proposes quick wins |
| 2 | **AI personalised, adaptive roadmap** | Week-by-week phases fitted to hours/week and deadline, with tasks, milestones, free resources and a capstone phase. The LLM groups, orders and coaches; the engine guarantees feasibility. Finishing tasks raises skill levels, and **Adapt my plan** re-balances the remaining weeks |
| 3 | **Progress tracking** | Role readiness %, tasks and hours, streak, readiness trend, per-skill growth vs requirement, phase progress, badges and activity log |

Setup around them (kept deliberately light): a two-minute profile (education, interests, skills, time) and **career discovery**, which ranks 8 tech roles by interest fit, skill head-start and stated goal so the student can pick a target.

### Innovation: a plan that adapts
- **Completed tasks raise skill levels.** Finishing every task for a level credits it, changing readiness and the gap table.
- **Honest time-fitting.** If the deadline is too tight the engine defers advanced tasks (foundations of every skill are kept first), lists what was deferred, and states how many weeks full readiness would take. If the student is ahead, it adds stretch tasks.
- **Verified vs self-rated** skills are labelled everywhere.

## AI integration

The design principle is **"AI proposes, the engine verifies"**:

| Feature | What the LLM does | What the engine guarantees |
|---|---|---|
| Career insights | Personalised reasoning and a first step per role | Scores are deterministic; only known role ids accepted |
| Gap analysis | Interprets the gap table, proposes quick wins | Levels, gaps and hours come from the engine |
| **Roadmap** | Groups/orders the task pool into phases, names them, writes per-task tips and a coach note | Must use **every task exactly once**, keep per-skill level order and prerequisites; **week allocation is computed by the engine**. Invalid output falls back to the rule-based plan |

Every AI card shows an **AI-generated** or **Rule-based** badge. **Without an API key the whole app still works** (rule-based mode), so reviewers can run it instantly.  Note: AI features call the Google Gemini API (gemini-2.5-flash). If the API is overloaded (HTTP 503) or no key is set, the app automatically falls back to its rule-based engine so it never breaks. Every card shows an "AI-generated" or "Rule-based" badge.

### Providers (standard library HTTP, no SDKs)
Set one in your environment or a `.env` file:

- `GEMINI_API_KEY`: Google Gemini (free tier; default `gemini-2.5-flash`, override with `GEMINI_MODEL`)
- `ANTHROPIC_API_KEY`: Anthropic Claude (`ANTHROPIC_MODEL`)
- `OPENAI_API_KEY`: OpenAI or any OpenAI-compatible API such as Groq (`OPENAI_BASE_URL`, `OPENAI_MODEL`)

## Run it

Requires **Python 3.9+**. There are **no dependencies to install**.

```bash
git clone <your-repo-url> careerpilot-ai
cd careerpilot-ai
cp .env.example .env        # optional: add an API key to enable the LLM
python run.py               # open http://localhost:8000
```

Click **Use sample profile** on the first screen to walk the full journey in under a minute: Career paths -> Skill check -> Skill gaps -> Roadmap -> tick tasks -> Adapt my plan -> Progress.

Docker: `docker build -t careerpilot . && docker run -p 8000:8000 --env-file .env careerpilot`

Hosting (optional): any platform that runs a Dockerfile or `python run.py` works (Render, Railway, Fly.io). Set `HOST=0.0.0.0` and the platform's `PORT`.

### Tests
```bash
python -m unittest tests.test_engine   # unit tests
python tests/smoke.py                  # end-to-end run of every API handler
```

## Architecture

```
static/            Vanilla JS single-page app (no build step)
careerpilot/
  skills.py        25 skills: prerequisites, tasks tagged by the level they unlock, curated free resources
  roles.py         8 career paths and the capstone project catalog
  assessment_bank.py  51 quiz questions with explanations
  engine.py        Deterministic core: levels, matching, gaps, roadmap, projects, progress, grading
  advisor.py       AI features with schema validation and rule-based fallbacks
  llm.py           Provider-agnostic LLM client (Gemini / Anthropic / OpenAI-compatible)
  store.py         SQLite persistence (one JSON document per student)
  server.py        REST API + static file server (http.server)
```

Skill levels: 0 None, 1 Beginner, 2 Basic, 3 Intermediate, 4 Advanced.

## Tech and third-party services

- Python 3 standard library (`http.server`, `sqlite3`, `urllib`), vanilla HTML/CSS/JS
- Fonts from Google Fonts (optional; falls back to system fonts)
- **Optional LLM APIs** listed above. No student data is sent anywhere unless you configure a key; only the profile summary needed for the request is sent.
- Learning links point to free public resources (MDN, freeCodeCamp, Kaggle Learn, CS50, fast.ai, Coursera audit, roadmap.sh and similar).

## Limitations (honest MVP notes)
- Assessments are short (3 questions per skill) and are a signal, not a certification.
- Skill requirements per role are a curated baseline, not live job-market data.
- Profiles are stored locally in SQLite and identified by a browser-held id (no login in this MVP).

## License

