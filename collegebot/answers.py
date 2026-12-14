"""Conservative extractive answers over imported policy passages."""

from dataclasses import dataclass

from .retrieval import SearchIndex, tokenize


_QUERY_FILLER = frozenset("""
a an and are at be by can could do does for from get how i it late me much
my m of on or s should the their to was what when where which who will with
would you your am taking take tell about through
""".split())
_ALIASES = {"auditing": "audit", "audited": "audit", "classes": "class"}


def _terms(text: str) -> set[str]:
    return {_ALIASES.get(word, word) for word in tokenize(text) if word not in _QUERY_FILLER}


@dataclass(frozen=True)
class Citation:
    passage_id: str
    source_revision: str
    title: str
    excerpt: str


@dataclass(frozen=True)
class Answer:
    status: str
    citations: tuple[Citation, ...] = ()


def answer_question(index: SearchIndex, question: str) -> Answer:
    """Return full, verbatim passage excerpts when a single candidate covers the query."""
    terms = _terms(question)
    if len(terms) >= 2:
        for hit in index.hybrid(" ".join(sorted(terms)), limit=5):
            passage = hit.passage
            if terms <= _terms(f"{passage.title} {passage.text}"):
                return Answer("supported", (Citation(
                    passage.id, passage.source_revision, passage.title, passage.text,
                ),))

    return Answer("insufficient_evidence")
