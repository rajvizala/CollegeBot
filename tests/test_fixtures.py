"""Regression tests for evidence references, independent of any search engine."""

from contextlib import redirect_stderr
import io
from pathlib import Path
import tempfile
import unittest

from check_fixtures import FIXTURES, main, read_records, validate


class FixtureTests(unittest.TestCase):
    def setUp(self):
        self.passages = read_records(FIXTURES / "passages.json")
        self.cases = read_records(FIXTURES / "cases.json")
        self.supported = next(c for c in self.cases if c["expected"] == "supported")
        self.unknown = next(c for c in self.cases if c["expected"] == "insufficient_evidence")

    def rejects(self, message):
        with self.assertRaisesRegex(ValueError, message):
            validate(self.passages, self.cases)

    def test_published_fixtures_and_multiple_sources(self):
        self.assertTrue(any(len(c["citations"]) > 1 for c in self.cases))
        expected_count = sum(len(c["citations"]) for c in self.cases)
        self.assertEqual(validate(self.passages, self.cases), expected_count)

    def test_duplicate_passage_id(self):
        self.passages.append(self.passages[0])
        self.rejects("duplicate id")

    def test_duplicate_case_id(self):
        self.cases.append(self.cases[0])
        self.rejects("duplicate id")

    def test_missing_source(self):
        self.supported["citations"][0]["passage"] = "registrar#missing"
        self.rejects("unknown passage")

    def test_right_words_wrong_source(self):
        self.supported["citations"][0]["passage"] = "library#field-kits"
        self.rejects("quote missing")

    def test_changed_quote(self):
        self.supported["citations"][0]["quote"] += " Extra unsupported words."
        self.rejects("quote missing")

    def test_blank_quote(self):
        self.supported["citations"][0]["quote"] = " "
        self.rejects("nonblank text")

    def test_duplicate_citation(self):
        refs = self.supported["citations"]
        refs.append(refs[0])
        self.rejects("duplicate passage")

    def test_supported_requires_evidence(self):
        self.supported["citations"] = []
        self.rejects("do not match outcome")

    def test_abstention_has_no_evidence(self):
        self.unknown["citations"] = self.supported["citations"]
        self.rejects("do not match outcome")

    def test_unknown_outcome(self):
        self.supported["expected"] = "maybe"
        self.rejects("unknown outcome")

    def test_unexpected_field(self):
        self.passages[0]["extra"] = True
        self.rejects("expected fields")

    def test_invalid_id(self):
        self.passages[0]["id"] = "no-section"
        self.rejects("invalid id")

    def test_empty_input(self):
        self.cases.clear()
        self.rejects("nonempty array")

    def test_bad_file_fails_with_actionable_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "passages.json").write_text('[{"id":"a","id":"b"}]', encoding="utf-8")
            errors = io.StringIO()
            with redirect_stderr(errors):
                self.assertEqual(main(root), 1)
            self.assertIn("passages.json: duplicate JSON key", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
