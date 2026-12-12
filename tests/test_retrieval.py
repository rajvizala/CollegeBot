"""Deterministic ranking tests for the offline retrieval baselines."""

from math import log1p
import unittest

from check_fixtures import FIXTURES
from collegebot.corpus import Passage, load_passages
from collegebot.retrieval import SearchIndex


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.passages = load_passages(FIXTURES / "pages.json")
        self.index = SearchIndex(self.passages)

    def test_both_methods_rank_the_expected_corpus_passage_first(self):
        for rank in (self.index.bm25, self.index.vector):
            for query, expected in (
                ("MAP 214 prerequisite MAP 110", "catalog#map-214"),
                ("Credit to audit", "registrar#audit"),
                ("WEATHER cancellation emails", "observatory#weather-closures"),
            ):
                with self.subTest(method=rank.__name__, query=query):
                    hits = rank(query, limit=1)
                    self.assertEqual([hit.passage.id for hit in hits], [expected])
                    self.assertGreater(hits[0].score, 0)

    def test_exact_ties_use_citation_ids_in_both_input_orders(self):
        passages = [Passage(key, "Same", "Words", "revision") for key in ("b#s", "a#s")]
        for order in (passages, passages[::-1]):
            index = SearchIndex(order)
            for rank in (index.bm25, index.vector):
                hits = rank("words")
                self.assertEqual([hit.passage.id for hit in hits], ["a#s", "b#s"])
                self.assertEqual(hits[0].score, hits[1].score)

    def test_corpus_scores_are_independent_of_input_order(self):
        reverse = SearchIndex(reversed(self.passages))
        for name in ("bm25", "vector"):
            self.assertEqual(
                getattr(self.index, name)("observatory class desk", limit=6),
                getattr(reverse, name)("observatory class desk", limit=6),
            )

    def test_empty_queries_unknown_tokens_and_zero_limit(self):
        for rank in (self.index.bm25, self.index.vector):
            with self.subTest(method=rank.__name__):
                for query in ("", "!?_", "zxqv987"):
                    self.assertEqual(rank(query), ())
                self.assertEqual(rank("course", limit=0), ())
                with self.assertRaisesRegex(ValueError, "nonnegative"):
                    rank("course", limit=-1)

    def test_empty_index_has_no_matches(self):
        index = SearchIndex([])
        self.assertEqual(index.bm25("map"), ())
        self.assertEqual(index.vector("map"), ())

    def test_single_document_scores(self):
        index = SearchIndex([Passage("a#s", "map", "map", "revision")])
        self.assertAlmostEqual(index.bm25("map")[0].score, log1p(1 / 3) * 4.4 / 3.2)
        self.assertAlmostEqual(index.vector("map")[0].score, 1.0)

    def test_duplicate_passage_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            SearchIndex([self.passages[0], self.passages[0]])
