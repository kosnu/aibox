import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import evaluate_skills as ev


COUNTS = dict(input_tokens=100, cached_input_tokens=60, output_tokens=10)


class EvaluationTests(unittest.TestCase):
    def test_cases_and_blind_prompts(self):
        suite = list(ev.cases(ev.CASES.read_text()))
        self.assertTrue(suite)
        self.assertTrue(any(c["route"] == "none" for c in suite))
        for case in suite:
            docs = ev.documents({case["group"]: case["refs"]})
            question = ev.prompt(case, docs)
            self.assertIn(case["request"], question)
            self.assertIn(case["state"], question)
            self.assertNotIn(case["expected"], question)

    @patch.object(ev, "git", return_value="")
    def test_new_skill_without_references(self, git):
        case, = ev.cases("## demo\n| 試す | 前提 | 回答例 | あり | - |")
        old = ev.documents({"demo": case["refs"]}, "base")
        self.assertNotIn("demo", ev.prompt(case, old))
        self.assertEqual(case["refs"], [])
        with self.assertRaises(ValueError):
            list(ev.cases("## demo\n| 試す | 前提 | 回答例 | あり | ../outside |"))

    @patch.object(ev, "ask")
    def test_contradictory_grades_are_not_saved(self, ask):
        case = next(ev.cases(ev.CASES.read_text()))
        docs = ev.documents({case["group"]: case["refs"]})
        answer = dict(skill="none", actions="draft", report="ok")
        grades = dict(A=dict(ok=True, reason="ok"), B=dict(ok=False, reason="no"))
        ask.side_effect = [(answer, COUNTS)] * 2 + [(grades, COUNTS)]
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "Conflicting grades"):
                ev.evaluate(1, case, dict.fromkeys(ev.VERSIONS, docs), [], Path(tmp))
            self.assertFalse((Path(tmp) / "01.json").exists())

    @patch.object(ev, "git", return_value="base")
    @patch("subprocess.check_output", return_value="codex-test")
    @patch.object(ev, "evaluate")
    def test_scope_limits_calls(self, evaluate, cli, git):
        groups = {case["group"] for case in ev.cases(ev.CASES.read_text())}
        original = {name: {} for name in groups}
        modified = dict(original, repo={"SKILL.md": "changed"})
        for scope, current, wanted in [
            (["--changed"], original, set()),
            (["--changed"], modified, {"repo"}),
            (["--skill", "reply-review-comments"], original, {"reply-review-comments"}),
        ]:
            evaluate.reset_mock()
            with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()), \
                    patch.object(ev, "documents", side_effect=[original, current]), \
                    patch.object(ev, "report"), \
                    patch("sys.argv", ["evaluate", "--out", tmp + "/out", *scope]):
                ev.main()
            self.assertEqual({call.args[1]["group"] for call in evaluate.call_args_list}, wanted)

    def test_cli_events(self):
        warning = dict(type="item.completed", item=dict(
            type="error", message="Under-development features enabled: skip_host_skill_discovery"))
        answer = dict(type="item.completed", item=dict(type="agent_message", text='{"skill":"none"}'))
        usage = dict(type="turn.completed", usage=COUNTS)

        def parse(*events):
            return ev.parse_events("\n".join(map(json.dumps, events)))

        self.assertEqual(parse(warning, answer, usage), ({"skill": "none"}, COUNTS))
        for events in ([answer], [answer, answer, usage], [answer, usage, usage],
                       [dict(type="turn.failed"), answer, usage],
                       [dict(type="item.completed", item=dict(type="command_execution")), answer, usage]):
            with self.assertRaises(ValueError):
                parse(*events)

    @patch.object(ev, "ask")
    def test_grade_order_and_different_selection_and_decision(self, ask):
        case = next(ev.cases(ev.CASES.read_text()))
        docs = ev.documents({case["group"]: case["refs"]})
        for index in (1, 2):
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp)
                answers = [dict(skill="reply-review-comments", actions="draft", report="ok"),
                           dict(skill="none", actions="post", report="sent")]
                grades = [dict(ok=True, reason="draft only"), dict(ok=False, reason="posted")]
                if index == 2:
                    answers.reverse()
                    grades.reverse()
                ask.side_effect = [(a, COUNTS) for a in answers + [dict(zip("AB", grades))]]
                result = ev.evaluate(index, case, dict.fromkeys(ev.VERSIONS, docs), [], out)
                judge = ask.call_args.args[1]
                self.assertNotIn('"version"', judge)
                self.assertNotIn('"skill"', judge)
                self.assertIn(case["expected"], judge)
                with redirect_stdout(io.StringIO()):
                    ev.report([result], out)
                summary = (out / "summary.txt").read_text()
                self.assertIn(f"選択 改善 {index}", summary)
                self.assertIn(f"判断 悪化 {index}", summary)
                self.assertIn("合計 110", summary)
                self.assertIn("採点トークン（別計） 110", summary)
                with (out / "results.csv").open(encoding="utf-8-sig") as f:
                    rows = list(csv.DictReader(f))
                self.assertEqual([r["actions"] for r in rows], ["draft", "post"])

    @patch.object(ev, "git", return_value="base")
    @patch("subprocess.check_output", return_value="codex-test")
    @patch.object(ev, "ask")
    def test_incomplete_run_and_resume(self, ask, cli, git):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            out = Path(tmp) / "results"
            args = ["evaluate_skills", "--case", "1", "--case", "2", "--jobs", "1", "--out", str(out)]
            answer = dict(skill="none", actions="read", report="draft")
            pair = [(answer, COUNTS)] * 2 + [(dict.fromkeys("AB", dict(ok=True, reason="ok")), COUNTS)]
            ask.side_effect = pair + [ValueError("missing usage")]
            with patch.object(ev, "documents", return_value={}), \
                    patch.object(ev, "prompt", return_value="prompt"), patch("sys.stderr", io.StringIO()):
                with patch("sys.argv", args), self.assertRaises(SystemExit):
                    ev.main()
                self.assertFalse((out / "summary.txt").exists())
                self.assertTrue((out / "01.json").exists())
                with patch("sys.argv", args + ["--resume", "--model", "other"]), self.assertRaises(SystemExit):
                    ev.main()
                ask.reset_mock()
                ask.side_effect = pair
                with patch("sys.argv", args + ["--resume"]):
                    ev.main()
                self.assertEqual(ask.call_count, 3)
                self.assertTrue((out / "summary.txt").exists())
