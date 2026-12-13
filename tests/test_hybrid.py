"""Checks rank fusion, optional reranking, and report accounting."""

import unittest

from collegebot.corpus import Passage
from collegebot.retrieval import RRF_K, SearchIndex, SearchHit
from scripts.compare_retrieval import compare


class HybridTests(unittest.TestCase):
    def test_fusion_uses_ranks_and_deduplicates_passages(self):
        a, b, c = (Passage(key, "Title", "Body", "revision") for key in ("a#s", "b#s", "c#s"))
        index = SearchIndex([a, b, c])
        index.bm25 = lambda query, limit: (SearchHit(a, 100), SearchHit(b, 1))[:limit]
        index.vector = lambda query, limit: (SearchHit(c, 1), SearchHit(b, 0.1))[:limit]
        hits = index.hybrid("query")
        self.assertEqual([hit.passage for hit in hits], [b, a, c])
        self.assertAlmostEqual(hits[0].score, 2 / (RRF_K + 2))
        self.assertEqual(
            [hit.passage for hit in index.hybrid("query", limit=1, candidate_depth=1)],
            [a],
        )

    def test_optional_rerank_promotes_adjacent_query_terms(self):
        a = Passage("a#s", "Guide", "roof visit", "revision")
        b = Passage("b#s", "Guide", "visit roof", "revision")
        for passages in ([a, b], [b, a]):
            index = SearchIndex(passages)
            self.assertEqual(index.hybrid("visit roof", limit=1)[0].passage, a)
            self.assertEqual(index.hybrid("visit roof", limit=1, rerank=True)[0].passage, b)
            self.assertEqual(index.hybrid("unmatched", rerank=True), ())

    def test_comparison_reports_relevance_denominators(self):
        report = compare("development")
        self.assertEqual(report, compare("development"))
        self.assertEqual(set(report["methods"]), {"bm25", "vector", "hybrid", "hybrid_reranked"})
        for method in report["methods"].values():
            self.assertEqual(method["supported_questions"], 4)
            self.assertEqual(method["insufficient_evidence_questions"], 2)
            for row in method["questions"]:
                self.assertLessEqual(len(row["hits"]), 3)
                if row["expected"] == "insufficient_evidence":
                    self.assertIsNone(row["evidence_recall"])
