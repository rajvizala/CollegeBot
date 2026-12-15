"""Cache eviction and source-revision invalidation checks."""

from dataclasses import replace
import unittest

from check_fixtures import FIXTURES
from collegebot.answer_cache import AnswerCache
from collegebot.corpus import load_passages


class AnswerCacheTests(unittest.TestCase):
    def setUp(self):
        self.passages = load_passages(FIXTURES / "pages.json")
        self.query = "switch credit to audit"

    def test_unchanged_snapshot_retains_cached_answers(self):
        cache = AnswerCache(self.passages)
        initial = cache.answer(self.query)
        self.assertEqual(initial.status, "supported")
        cache.replace_passages(reversed(self.passages))
        self.assertIs(cache.answer(self.query), initial)
        self.assertEqual(cache.cache_info().hits, 1)

    def test_revision_change_invalidates_even_when_text_is_unchanged(self):
        cache = AnswerCache(self.passages)
        old = cache.answer(self.query).citations[0]
        cache.replace_passages(
            replace(passage, source_revision="sha256:updated")
            if passage.id == old.passage_id else passage
            for passage in self.passages
        )
        self.assertEqual(cache.cache_info().currsize, 0)
        new = cache.answer(self.query).citations[0]
        self.assertEqual(new.source_revision, "sha256:updated")
        self.assertEqual(new.excerpt, old.excerpt)

    def test_removed_source_invalidates_a_previously_supported_answer(self):
        cache = AnswerCache(self.passages)
        self.assertEqual(cache.answer(self.query).status, "supported")
        cache.replace_passages(p for p in self.passages if p.id != "registrar#audit")
        self.assertEqual(cache.answer(self.query).status, "insufficient_evidence")

    def test_lru_bound_and_overlong_question_bypass(self):
        cache = AnswerCache(self.passages, max_entries=2)
        for query in (self.query, "summer refund", self.query, "another question"):
            cache.answer(query)
        cache.answer("x" * 513)
        self.assertEqual(cache.cache_info().currsize, 2)
        self.assertEqual(cache.cache_info().misses, 3)
        cache.answer("summer refund")
        self.assertEqual(cache.cache_info().misses, 4)
