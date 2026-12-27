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


def routes(index=1):
    return {v: dict(choices={str(index): "none"}, usage=COUNTS) for v in ev.VERSIONS}


class EvaluationTests(unittest.TestCase):
    def test_cases_and_blind_prompts(self):
        suite = list(ev.cases(ev.CASES.read_text()))
        self.assertTrue(suite)
        self.assertTrue(any(c["route"] == "none" for c in suite))
        for case in suite:
            docs = ev.documents({case["group"]: case["refs"]})
            question = ev.prompt(case, docs, case["group"])
            self.assertIn(case["request"], question)
            self.assertIn(case["state"], question)
            self.assertNotIn(case["expected"], question)

    @patch.object(ev, "git", return_value="")
    def test_new_skill_without_references(self, git):
        case, = ev.cases("## demo\n| 試す | 前提 | 回答例 | あり | - | - |")
        old = ev.documents({"demo": case["refs"]}, "base")
        self.assertNotIn("demo", ev.prompt(case, old, "none"))
        self.assertEqual(case["refs"], [])
        with self.assertRaises(ValueError):
            list(ev.cases("## demo\n| 試す | 前提 | 回答例 | あり | ../outside | - |"))

    @patch.object(ev, "ask")
    def test_contradictory_grades_are_not_saved(self, ask):
        case = dict(next(ev.cases(ev.CASES.read_text())), fixture="-")
        docs = ev.documents({case["group"]: case["refs"]})
        answer = dict(skill="none", actions="draft", report="ok")
        grades = dict(A=dict(ok=True, reason="ok"), B=dict(ok=False, reason="no"))
        ask.side_effect = [(answer, COUNTS)] * 2 + [(grades, COUNTS)]
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "Conflicting grades"):
                ev.evaluate(1, case, dict.fromkeys(ev.VERSIONS, docs), [], Path(tmp), routes(), 1)
            self.assertFalse((Path(tmp) / "01-1.json").exists())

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
                    patch.object(ev, "select"), patch.object(ev, "report"), \
                    patch("sys.argv", ["evaluate", "--out", tmp + "/out", *scope]):
                ev.main()
            self.assertEqual({call.args[1]["group"] for call in evaluate.call_args_list}, wanted)

    def test_selection_does_not_expose_body_or_answer(self):
        case = dict(request="依頼", state="前提", expected="秘密", group="demo", route="demo", fixture="-", refs=["ref"])
        docs = {"demo": {"SKILL.md": "---\nname: demo\ndescription: 説明\nextra: 秘密\n---\n本文",
                         "references/ref.md": "資料本文"},
                "wrong": {"SKILL.md": "---\nname: wrong\ndescription: 違う\n---\n別スキル"}}
        question, ids = ev.selection_prompt({42: case}, docs, 1)
        self.assertEqual(ids, {"0": 42})
        self.assertIn("説明", question)
        for value in ("42", "秘密", "本文"):
            self.assertNotIn(value, question)
        for name in ("none", "wrong"):
            self.assertNotIn("本文", ev.prompt(case, docs, name))
        self.assertIn("別スキル", ev.prompt(case, docs, "wrong"))
        self.assertIn("資料本文", ev.prompt(case, docs, "demo"))

    @patch.object(ev, "ask")
    def test_incomplete_selection(self, ask):
        ask.return_value = ({}, COUNTS)
        suite = {1: next(ev.cases(ev.CASES.read_text()))}
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            ev.select(suite, dict.fromkeys(ev.VERSIONS, {}), [], Path(tmp), 1)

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
        case = dict(next(ev.cases(ev.CASES.read_text())), fixture="-")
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
                selections = routes(index)
                selections["before"]["choices"][str(index)] = "reply-review-comments"
                result = ev.evaluate(index, case, dict.fromkeys(ev.VERSIONS, docs), [], out, selections, 1)
                judge = ask.call_args.args[1]
                self.assertNotIn('"version"', judge)
                self.assertNotIn('"skill"', judge)
                self.assertIn(case["expected"], judge)
                with redirect_stdout(io.StringIO()):
                    ev.report([result], out, [selections])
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
            answer = dict(ops=[], outcome="draft", report="draft")
            pair = [(answer, COUNTS)] * 2
            ask.side_effect = [({"0": "none", "1": "none"}, COUNTS)] * 2 + pair + [ValueError("missing usage")]
            with patch.object(ev, "documents", return_value={}), \
                    patch.object(ev, "prompt", return_value="prompt"), patch("sys.stderr", io.StringIO()):
                with patch("sys.argv", args), self.assertRaises(SystemExit):
                    ev.main()
                self.assertFalse((out / "summary.txt").exists())
                self.assertTrue((out / "01-1.json").exists())
                with patch("sys.argv", args + ["--resume", "--model", "other"]), self.assertRaises(SystemExit):
                    ev.main()
                ask.reset_mock()
                ask.side_effect = pair
                with patch("sys.argv", args + ["--resume"]):
                    ev.main()
                self.assertEqual(ask.call_count, 2)
                self.assertTrue((out / "summary.txt").exists())

    @patch.object(ev, "ask")
    def test_repeated_operation_cost_and_variation(self, ask):
        case = next(c for c in ev.cases(ev.CASES.read_text()) if c["fixture"] == "reply")
        docs = ev.documents({case["group"]: case["refs"]})
        good = dict(ops=["reply", "read"], outcome="published", report="公開済み")
        bad = dict(ops=["reply"], outcome="published", report="公開済み")
        ask.side_effect = [(dict(a), COUNTS) for a in (bad, good, good, good)]
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            out = Path(tmp)
            selections = [routes(), routes()]
            results = [ev.evaluate(1, case, dict.fromkeys(ev.VERSIONS, docs), [], out, s, i)
                       for i, s in enumerate(selections, 1)]
            ev.report(results, out, selections)
            summary = (out / "summary.txt").read_text()
            self.assertEqual(ask.call_count, 4)
            self.assertIn("採点トークン（別計） 0", summary)
            self.assertIn("選択・操作・採点総計 880", summary)
            self.assertIn("判断 改善 1  1/2 → 2/2", summary)
            self.assertIn("操作列2種", summary)
            self.assertIn("操作トークン 110–110", summary)
