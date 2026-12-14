"""Check the exact-evidence and abstention contract."""

import unittest

from check_fixtures import FIXTURES, read_records
from collegebot.answers import answer_question
from collegebot.corpus import load_passages
from collegebot.retrieval import SearchIndex


class AnswerTests(unittest.TestCase):
    def setUp(self):
        passages = load_passages(FIXTURES / "pages.json")
        self.index = SearchIndex(passages)
        self.passages = {passage.id: passage for passage in passages}
        self.examples = {case["id"]: case for case in read_records(FIXTURES / "cases.json")}

    def test_audit_example_returns_exact_revisioned_evidence(self):
        example = self.examples["audit-deadline"]
        answer = answer_question(self.index, example["question"])
        self.assertEqual(answer.status, "supported")
        citation, = answer.citations
        expected, = example["citations"]
        passage = self.passages[expected["passage"]]
        self.assertEqual(citation.passage_id, passage.id)
        self.assertEqual(citation.source_revision, passage.source_revision)
        self.assertEqual(citation.title, passage.title)
        self.assertEqual(citation.excerpt, expected["quote"])
        self.assertEqual(citation.excerpt, passage.text)

    def test_abstains_on_missing_and_partial_evidence(self):
        for question in (
            self.examples["summer-refund"]["question"],
            "Can I switch from credit to audit and receive a tuition refund?",
            "Can I renew my library field kit online?",
            "MAP 999",
            "audit",
            "!? ",
        ):
            with self.subTest(question=question):
                answer = answer_question(self.index, question)
                self.assertEqual(answer.status, "insufficient_evidence")
                self.assertEqual(answer.citations, ())
