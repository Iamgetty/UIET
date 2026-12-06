import json
import sys
import unittest

from uiet.process_protocol import build_query_artifact, run_separate_process


class SeparateProcessProtocolTests(unittest.TestCase):
    def _child(self, source):
        return [sys.executable, "-c", source]

    def test_child_receives_only_identity_token(self):
        source = (
            "import json,sys\n"
            "for line in sys.stdin:\n"
            " item=json.loads(line)\n"
            " assert set(item)=={'identity_token'}\n"
            " print(json.dumps({'response':'BLUE'}))\n"
        )
        self.assertEqual(
            run_separate_process(self._child(source), ["opaque-a", "opaque-b"]),
            ["BLUE", "BLUE"],
        )

    def test_valid_red_and_abstain_responses(self):
        source = (
            "import json,sys\n"
            "for i,line in enumerate(sys.stdin):\n"
            " print(json.dumps({'response':['RED','ABSTAIN'][i]}))\n"
        )
        self.assertEqual(
            run_separate_process(self._child(source), ["a", "b"]),
            ["RED", "ABSTAIN"],
        )

    def test_malformed_response_becomes_abstain(self):
        source = "import sys\n[print('not-json') for _ in sys.stdin]\n"
        self.assertEqual(run_separate_process(self._child(source), ["a"]), ["ABSTAIN"])

    def test_extra_response_field_becomes_abstain(self):
        source = (
            "import json,sys\n"
            "for line in sys.stdin: print(json.dumps({'response':'BLUE','key':'leak'}))\n"
        )
        self.assertEqual(run_separate_process(self._child(source), ["a"]), ["ABSTAIN"])

    def test_wrong_response_count_fails_closed(self):
        source = "print('{\\"response\\":\\"BLUE\\"}')\n"
        self.assertEqual(
            run_separate_process(self._child(source), ["a", "b"]),
            ["ABSTAIN", "ABSTAIN"],
        )

    def test_nonzero_exit_fails_closed(self):
        source = "import sys; sys.exit(7)\n"
        self.assertEqual(run_separate_process(self._child(source), ["a"]), ["ABSTAIN"])

    def test_timeout_fails_closed(self):
        source = "import time; time.sleep(2)\n"
        self.assertEqual(
            run_separate_process(self._child(source), ["a"], timeout_seconds=0.05),
            ["ABSTAIN"],
        )

    def test_duplicate_tokens_rejected(self):
        with self.assertRaises(ValueError):
            run_separate_process(self._child("pass"), ["same", "same"])

    def test_artifact_is_canonical_and_digest_is_stable(self):
        first = build_query_artifact([1, 2], ["BLUE", "invalid"])
        second = build_query_artifact([1, 2], ["BLUE", "ABSTAIN"])
        self.assertEqual(first.canonical_json, second.canonical_json)
        self.assertEqual(first.sha256, second.sha256)
        parsed = json.loads(first.canonical_json)
        self.assertEqual(parsed["records"], [
            {"trial_id": 1, "response": "BLUE"},
            {"trial_id": 2, "response": "ABSTAIN"},
        ])
        self.assertNotIn("identity_token", first.canonical_json)
        self.assertNotIn("assignment", first.canonical_json)

    def test_artifact_rejects_mismatched_lengths_and_duplicate_ids(self):
        with self.assertRaises(ValueError):
            build_query_artifact([1], ["BLUE", "RED"])
        with self.assertRaises(ValueError):
            build_query_artifact([1, 1], ["BLUE", "RED"])


if __name__ == "__main__":
    unittest.main()
