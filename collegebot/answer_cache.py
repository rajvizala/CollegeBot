"""Process-local caching for an explicitly refreshed corpus snapshot."""

from collections.abc import Iterable
from functools import lru_cache, partial
from threading import Lock

from .answers import Answer, answer_question
from .corpus import Passage
from .retrieval import SearchIndex


class AnswerCache:
    """Reuse answers until the indexed passages or their revisions change."""

    def __init__(self, passages: Iterable[Passage], *, max_entries: int = 128):
        if max_entries < 0:
            raise ValueError("max_entries must be nonnegative")
        self._max_entries = max_entries
        self._lock = Lock()
        self._passages = None
        self.replace_passages(passages)

    def replace_passages(self, passages: Iterable[Passage]) -> None:
        """Swap the index and cache together. In-flight calls use their original snapshot."""
        snapshot = tuple(sorted(passages, key=lambda passage: passage.id))
        with self._lock:
            if snapshot == self._passages:
                return
            resolve = partial(answer_question, SearchIndex(snapshot))
            self._resolve = resolve
            self._cached = lru_cache(maxsize=self._max_entries)(resolve)
            self._passages = snapshot

    def answer(self, question: str) -> Answer:
        """Cache exact query strings up to 512 characters."""
        with self._lock:
            resolve = self._cached if len(question) <= 512 else self._resolve
        return resolve(question)

    def cache_info(self):
        """Return hit, miss and size counters for the current snapshot."""
        with self._lock:
            return self._cached.cache_info()
