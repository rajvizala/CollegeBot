"""Offline BM25 and sparse TF-IDF retrieval over the same passages."""

from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from itertools import pairwise
from math import fsum, log, log1p, sqrt
import re

from .corpus import Passage


RRF_K = 60
DEFAULT_CANDIDATE_DEPTH = 20

_TOKEN = re.compile(r"[^\W_]+")


def tokenize(text: str) -> list[str]:
    """Return case-folded letter and number tokens."""
    return _TOKEN.findall(text.casefold())


@dataclass(frozen=True)
class SearchHit:
    passage: Passage
    score: float


class SearchIndex:
    """Index titles and passage text for deterministic offline retrieval."""

    def __init__(self, passages: Iterable[Passage]):
        self._passages = tuple(passages)
        if len({passage.id for passage in self._passages}) != len(self._passages):
            raise ValueError("passage IDs must be unique")

        self._counts = [
            Counter(tokenize(f"{passage.title} {passage.text}"))
            for passage in self._passages
        ]
        lengths = [sum(counts.values()) for counts in self._counts]
        size = len(lengths)
        average_length = (sum(lengths) / size if size else 0) or 1
        # BM25 with k1=1.2 and b=0.75.
        self._bm25_norms = [1.2 * (0.25 + 0.75 * length / average_length) for length in lengths]

        frequencies = Counter(term for counts in self._counts for term in counts)
        self._bm25_idf = {
            term: log1p((size - frequency + 0.5) / (frequency + 0.5))
            for term, frequency in frequencies.items()
        }
        self._vector_idf = {
            term: 1 + log((size + 1) / (frequency + 1))
            for term, frequency in frequencies.items()
        }
        self._vectors = [self._unit_vector(counts) for counts in self._counts]

    def bm25(self, query: str, limit: int = 5) -> tuple[SearchHit, ...]:
        """Rank passages by BM25 using distinct query terms."""
        terms = sorted(set(tokenize(query)))

        def score(index: int) -> float:
            counts = self._counts[index]
            norm = self._bm25_norms[index]
            return fsum(
                self._bm25_idf[term] * 2.2 * counts[term] / (counts[term] + norm)
                for term in terms
                if term in counts
            )

        return self._rank(score, limit)

    def vector(self, query: str, limit: int = 5) -> tuple[SearchHit, ...]:
        """Rank passages by cosine similarity between sparse TF-IDF vectors."""
        query_vector = self._unit_vector(Counter(tokenize(query)))

        def score(index: int) -> float:
            document = self._vectors[index]
            return fsum(weight * document.get(term, 0.0) for term, weight in query_vector.items())

        return self._rank(score, limit)

    def hybrid(
        self,
        query: str,
        limit: int = 5,
        *,
        candidate_depth: int = DEFAULT_CANDIDATE_DEPTH,
        rerank: bool = False,
    ) -> tuple[SearchHit, ...]:
        """Fuse both rankings, optionally preferring adjacent query token matches."""
        if limit < 0:
            raise ValueError("limit must be nonnegative")
        if candidate_depth < 1:
            raise ValueError("candidate_depth must be positive")
        if limit == 0:
            return ()

        scores: dict[Passage, float] = {}
        for ranker in (self.bm25, self.vector):
            for rank, hit in enumerate(ranker(query, limit=candidate_depth), start=1):
                passage = hit.passage
                scores[passage] = scores.get(passage, 0.0) + 1 / (RRF_K + rank)

        if rerank:
            query_pairs = set(pairwise(tokenize(query)))
            for passage in scores:
                title_pairs = set(pairwise(tokenize(passage.title)))
                body_pairs = set(pairwise(tokenize(passage.text)))
                scores[passage] += len(query_pairs & (title_pairs | body_pairs))

        ranked = sorted(scores, key=lambda passage: (-scores[passage], passage.id))
        return tuple(SearchHit(passage, scores[passage]) for passage in ranked[:limit])

    def _unit_vector(self, counts: Counter[str]) -> dict[str, float]:
        weights = {
            term: counts[term] * self._vector_idf[term]
            for term in sorted(counts)
            if term in self._vector_idf
        }
        norm = sqrt(fsum(weight * weight for weight in weights.values()))
        return {term: weight / norm for term, weight in weights.items()}

    def _rank(self, score: Callable[[int], float], limit: int) -> tuple[SearchHit, ...]:
        if limit < 0:
            raise ValueError("limit must be nonnegative")
        if limit == 0:
            return ()

        hits = (SearchHit(passage, score(index)) for index, passage in enumerate(self._passages))
        ranked = sorted(
            (hit for hit in hits if hit.score > 0),
            key=lambda hit: (-hit.score, hit.passage.id),
        )
        return tuple(ranked[:limit])
