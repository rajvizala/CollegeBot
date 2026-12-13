# Offline retrieval baselines

Both rankers use the titles and bodies from the same [offline corpus](corpus.md). They case-fold text and split it into runs of Unicode letters and numbers. The index retains each passage's citation ID, text and source revision.

| Method | Scoring |
| --- | --- |
| BM25 | Positive IDF, term frequency saturation and document length normalization. Uses `k1=1.2`, `b=0.75` and counts each query token once. |
| Sparse vector | Cosine similarity over raw term counts weighted by smoothed IDF. Unknown query terms are ignored. |

The vector baseline uses lexical features and requires no model download. Both methods return positive matches in descending score order, break exact ties by citation ID, and return no hits for queries without matching terms. Their scores use different scales and a positive score alone establishes only token overlap.

Try both methods from the repository root after installing the pinned requirements.

```sh
python - <<'PY'
from pathlib import Path

from collegebot.corpus import load_passages
from collegebot.retrieval import SearchIndex

index = SearchIndex(load_passages(Path("fixtures/pages.json")))
for rank in (index.bm25, index.vector):
    print(rank.__name__)
    for hit in rank("MAP 214 prerequisite MAP 110", limit=3):
        print(hit.passage.id, round(hit.score, 4))
PY
```

These rankers scan the in-memory corpus. The unit tests cover ranking behavior and determinism. See the [reproducible comparison](evaluation.md#compare-the-same-inputs) for fusion, optional reranking and split results.
