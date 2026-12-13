"""Compare retrieval methods on checked-in synthetic evidence judgments."""

import argparse
from functools import partial
from hashlib import sha256
import json
from statistics import mean

from check_fixtures import FIXTURES, read_records, validate
from collegebot.corpus import load_passages
from collegebot.retrieval import DEFAULT_CANDIDATE_DEPTH, RRF_K, SearchIndex


RESULT_DEPTH = 3


def compare(split: str) -> dict:
    fixture = FIXTURES / f"evaluation_{split}.json"
    cases = read_records(fixture)
    passages = load_passages(FIXTURES / "pages.json")
    validate([{"id": p.id, "title": p.title, "text": p.text} for p in passages], cases)
    index = SearchIndex(passages)
    methods = {
        "bm25": index.bm25,
        "vector": index.vector,
        "hybrid": index.hybrid,
        "hybrid_reranked": partial(index.hybrid, rerank=True),
    }
    report = {
        "split": split,
        "questions_sha256": sha256(fixture.read_bytes()).hexdigest(),
        "source_revisions": {p.id.split("#")[0]: p.source_revision for p in passages},
        "settings": {
            "result_depth": RESULT_DEPTH,
            "candidate_depth_per_ranker": DEFAULT_CANDIDATE_DEPTH,
            "rrf_k": RRF_K,
            "reranker": "distinct adjacent query token matches in title or body",
        },
        "methods": {},
    }
    for name, rank in methods.items():
        rows = []
        recalls = []
        for case in cases:
            required = {citation["passage"] for citation in case["citations"]}
            hits = rank(case["question"], limit=RESULT_DEPTH)
            found = required.intersection(hit.passage.id for hit in hits)
            recall = len(found) / len(required) if required else None
            if recall is not None:
                recalls.append(recall)
            rows.append({
                "id": case["id"],
                "expected": case["expected"],
                "required": sorted(required),
                "hits": [{"id": hit.passage.id, "score": hit.score} for hit in hits],
                "evidence_recall": recall,
            })
        report["methods"][name] = {
            "supported_questions": len(recalls),
            "insufficient_evidence_questions": len(rows) - len(recalls),
            "complete_evidence_questions": recalls.count(1.0),
            "mean_evidence_recall_at_3": mean(recalls) if recalls else None,
            "questions": rows,
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("development", "holdout"), default="development")
    args = parser.parse_args()
    print(json.dumps(compare(args.split), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
