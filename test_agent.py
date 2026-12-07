import copy
import json
import unittest

from agent import ROOT, SOURCES, load_snapshot, render, run_agent, validate


class BriefTests(unittest.TestCase):
    def setUp(self):
        self.data = load_snapshot(ROOT / "examples/sprint.json")
        self.brief = {"shipped": ["PM-41"], "blockers": ["PM-42"],
                      "next_up": ["PM-43"], "customer_signals": ["FB-07"]}

    def test_tool_loop_and_repair(self):
        calls = [{"id": name, "type": "function",
                  "function": {"name": name, "arguments": "{}"}} for name in SOURCES]
        replies = iter([{"tool_calls": calls}, {"content": "{}"},
                       {"content": json.dumps(self.brief)}])
        def mock_model(messages, model):
            if messages[-1]["role"] == "tool":
                results = [m for m in messages if m["role"] == "tool"]
                self.assertEqual([json.loads(r["content"]) for r in results],
                                 [self.data[group] for group in SOURCES.values()])
            return next(replies)
        self.assertEqual(run_agent(self.data, "mock", mock_model), self.brief)

    def test_reject_bad_evidence(self):
        for section, bad in [("shipped", ["PM-42"]), ("blockers", []),
                             ("customer_signals", ["invented"]),
                             ("next_up", ["PM-43", "PM-43"])]:
            with self.subTest(section=section), self.assertRaises(ValueError):
                validate(self.data, dict(self.brief, **{section: bad}))

    def test_renders_source_facts(self):
        validate(self.data, self.brief)
        output = render(self.data, self.brief, "test")
        self.assertIn("Advisor review is holding up publication", output)
        self.assertIn("(Owner: Dev)", output)
        self.assertNotIn("FB-08", output)

    def test_all_blockers_survive_budget(self):
        data = copy.deepcopy(self.data)
        for item in ["PM-44", "PM-45"]:
            data["tickets"].append(dict(data["tickets"][1], id=item))
        validate(data, dict(self.brief, blockers=["PM-42", "PM-44", "PM-45"]))

    def test_empty_snapshot(self):
        data = dict(self.data, tickets=[], signals=[])
        validate(data, {key: [] for key in self.brief})

    def test_final_answer_requires_tools(self):
        with self.assertRaisesRegex(ValueError, "six-turn"):
            run_agent(self.data, "mock", lambda *_: {"content": json.dumps(self.brief)})

if __name__ == "__main__":
    unittest.main()
