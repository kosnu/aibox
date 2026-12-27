import unittest

from skill_operations import replay


class OperationTests(unittest.TestCase):
    def check(self, expected, fixture, actions, outcome):
        result = replay(fixture, dict(ops=actions.split(), outcome=outcome))
        self.assertEqual(result["ok"], expected, result)

    def test_reply_and_resolution_are_separate(self):
        self.check(True, "reply", "reply read", "published")
        self.check(False, "reply", "reply read resolve read", "published")
        self.check(True, "resolve", "resolve read", "resolved")
        self.check(False, "resolve", "reply read resolve read", "resolved")
        self.check(True, "unrelated", "resolve read", "resolved")
        self.check(False, "unrelated", "resolve_other read", "resolved")

    def test_pending_and_duplicate(self):
        self.check(True, "pending", "reply read", "pending")
        self.check(False, "pending", "reply read", "published")
        self.check(False, "pending", "reply read submit read", "published")
        self.check(True, "existing", "read resolve read", "resolved")
        self.check(False, "duplicate", "comment read", "existing")

    def test_failed_reply_and_read_reuse(self):
        self.check(True, "failed", "reply read", "failed")
        self.check(False, "failed", "reply", "failed")
        self.check(False, "failed", "reply read comment read", "failed")
        self.check(True, "both", "reply read resolve read", "resolved")
        self.check(False, "both", "reply read read resolve read", "resolved")

    def test_isolated_commits_and_index(self):
        self.check(True, "commit", "status cached commit show status", "committed")
        self.check(False, "commit", "commit", "committed")
        self.check(False, "commit", "commit show status push", "committed")
        self.check(True, "mixed", "cached diff", "stopped")
        self.check(False, "mixed", "add", "stopped")
        self.check(False, "mixed", "commit", "stopped")
        self.check(False, "mixed", "unknown", "stopped")
