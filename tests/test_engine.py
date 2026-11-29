import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["CAREERPILOT_DB"] = tempfile.mktemp(suffix=".db")
from careerpilot import engine, advisor, server
from careerpilot.roles import ROLES, PROJECTS
from careerpilot.skills import SKILLS


def profile(**kw):
    base = {"id": "t", "interests": ["ai", "problem_solving"], "skills": {"python": 3, "math": 2}, "goal_text": "Not sure",
            "assessments": {}, "progress": {"done": {}, "activity": [], "projects": {}, "history": []}}
    base.update(kw)
    return base


class EngineTests(unittest.TestCase):
    def test_catalog_integrity(self):
        for r in ROLES.values():
            for s in r["requirements"]:
                self.assertIn(s, SKILLS)
        for p in PROJECTS:
            for s in p["skills"]:
                self.assertIn(s, SKILLS)

    def test_ai_interest_ranks_ai_first(self):
        self.assertEqual(engine.recommend_careers(profile())[0]["id"], "ai_ml")

    def test_unverified_claims_are_discounted(self):
        self.assertEqual(engine.compute_levels(profile())["python"]["level"], 2)

    def test_assessment_overrides_claim(self):
        p = profile()
        engine.grade_assessment(p, {"python:0": 1, "python:1": 2, "python:2": 1})
        self.assertEqual(engine.compute_levels(p)["python"]["level"], 3)

    def test_roadmap_fits_time_budget(self):
        for hpw, weeks in ((5, 8), (10, 12), (20, 24)):
            rm = advisor.build_roadmap(profile(), "ai_ml", hpw, weeks)
            self.assertLessEqual(rm["phases"][-1]["end_week"], weeks)
            self.assertLessEqual(sum(t["hours"] for ph in rm["phases"] for t in ph["tasks"]), hpw * weeks + 8)

    def test_completing_tasks_raises_level_and_shrinks_plan(self):
        p = profile()
        rm = advisor.build_roadmap(p, "ai_ml", 10, 12)
        before = rm["stats"]["needed_hours"]
        for t in rm["phases"][0]["tasks"]:
            p["progress"]["done"][t["key"]] = {"hours": t["hours"]}
        rm2 = advisor.build_roadmap(p, "ai_ml", 10, 12)
        self.assertLess(rm2["stats"]["needed_hours"], before)


if __name__ == "__main__":
    unittest.main()
