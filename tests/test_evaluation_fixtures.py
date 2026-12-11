"""Integrity checks for the synthetic evaluation splits."""

import unittest

from check_fixtures import FIXTURES, read_records, validate
from collegebot.corpus import load_passages


class EvaluationFixtureTests(unittest.TestCase):
    def test_splits_have_valid_citations_and_distinct_questions(self):
        passages = [
            {"id": passage.id, "title": passage.title, "text": passage.text}
            for passage in load_passages(FIXTURES / "pages.json")
        ]
        examples = read_records(FIXTURES / "cases.json")
        development = read_records(FIXTURES / "evaluation_development.json")
        holdout = read_records(FIXTURES / "evaluation_holdout.json")

        for name, cases in (("development", development), ("holdout", holdout)):
            with self.subTest(split=name):
                validate(passages, cases)
                self.assertEqual(
                    {case["expected"] for case in cases},
                    {"supported", "insufficient_evidence"},
                )

        # Validate IDs and normalized question text across all three files.
        validate(passages, examples + development + holdout)
