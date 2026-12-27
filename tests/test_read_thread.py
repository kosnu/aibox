import json
import runpy
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

script = Path(__file__).resolve().parents[1] / "skills/reply-review-comments/scripts/read-thread.py"
read_thread = runpy.run_path(str(script))["read_thread"]


def page(comment, cursor=None, head="abc", state="SUBMITTED"):
    return json.dumps({"data": {"node": {
        "id": "thread", "pullRequest": {"headRefOid": head},
        "comments": {
            "nodes": [{"id": comment, "state": state}],
            "pageInfo": {"hasNextPage": cursor is not None, "endCursor": cursor},
        },
    }}})


@patch("subprocess.check_output")
class ReadThreadTests(unittest.TestCase):
    def test_pending_reply_on_second_page(self, gh):
        gh.side_effect = [page("a", "next"), page("b", state="PENDING")]
        result = read_thread("thread")
        self.assertEqual([c["id"] for c in result["comments"]], ["a", "b"])
        self.assertEqual(result["comments"][1]["state"], "PENDING")
        self.assertEqual(gh.call_args[0][0][-1], "after=next")

    def test_inconsistent_pages(self, gh):
        partial = json.loads(page("b"))
        partial["errors"] = [{"message": "partial"}]
        for second in (page("a"), page("b", "next"), page("b", head="def"),
                       json.dumps(partial), '{"data":{"node":null}}'):
            with self.subTest(second=second):
                gh.side_effect = [page("a", "next"), second]
                with self.assertRaises(ValueError):
                    read_thread("thread")

    def test_failed_request_does_not_return_partial_thread(self, gh):
        gh.side_effect = [page("a", "next"), subprocess.CalledProcessError(1, "gh")]
        with self.assertRaises(subprocess.CalledProcessError):
            read_thread("thread")
