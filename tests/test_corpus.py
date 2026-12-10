"""Tests for importing offline page snapshots."""

from copy import deepcopy
import unittest

from check_fixtures import FIXTURES, read_records
from collegebot.corpus import import_pages, load_passages


class CorpusTests(unittest.TestCase):
    def setUp(self):
        self.pages = read_records(FIXTURES / "pages.json")

    def test_sample_corpus_preserves_published_citations(self):
        passages = load_passages(FIXTURES / "pages.json")
        by_id = {passage.id: (passage.title, passage.text) for passage in passages}
        for record in read_records(FIXTURES / "passages.json"):
            self.assertEqual(by_id[record["id"]], (record["title"], record["text"]))
        self.assertEqual(len(passages), 6)

    def test_duplicate_and_reordered_snapshots_produce_the_same_corpus(self):
        duplicate = deepcopy(self.pages)
        for page in duplicate:
            page["sections"].reverse()
        self.assertEqual(import_pages(duplicate[::-1] + self.pages), import_pages(self.pages))

    def test_edit_preserves_ids_and_changes_only_the_edited_page_revision(self):
        before = import_pages(self.pages)
        page = next(page for page in self.pages if page["id"] == "registrar")
        page["sections"][0]["text"] += " Additional policy text."
        after = import_pages(self.pages)
        self.assertEqual([p.id for p in before], [p.id for p in after])
        edited_page = page["id"]
        for old, new in zip(before, after):
            if old.id.startswith(f"{edited_page}#"):
                self.assertNotEqual(old.source_revision, new.source_revision)
            else:
                self.assertEqual(old, new)

    def test_conflicting_revisions_are_rejected_in_either_order(self):
        updated = deepcopy(self.pages[0])
        updated["sections"][0]["text"] += " Revised text."
        for snapshots in ([self.pages[0], updated], [updated, self.pages[0]]):
            with self.assertRaisesRegex(ValueError, "conflicting source revisions"):
                import_pages(snapshots)

    def test_duplicate_section_ids_are_rejected(self):
        sections = self.pages[0]["sections"]
        sections.append(deepcopy(sections[0]))
        with self.assertRaisesRegex(ValueError, "duplicate section ID"):
            import_pages(self.pages)

    def test_identical_text_from_distinct_sources_keeps_both_citations(self):
        page = self.pages[0]
        other = {**page, "id": "alternate-catalog"}
        passages = import_pages([page, other])
        self.assertEqual(len(passages), 2)
        self.assertNotEqual(passages[0].id, passages[1].id)
        self.assertEqual(passages[0].text, passages[1].text)
