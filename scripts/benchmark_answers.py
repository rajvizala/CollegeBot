"""Measure offline answer latency with caching disabled and after warmup."""

import argparse
import json
from math import ceil
from platform import python_version
from statistics import median
from time import perf_counter_ns

from check_fixtures import FIXTURES, read_records
from collegebot.answer_cache import AnswerCache
from collegebot.corpus import load_passages


def measure(cache, questions, rounds):
    before = cache.cache_info()
    durations = []
    for _ in range(rounds):
        for question in questions:
            start = perf_counter_ns()
            cache.answer(question)
            durations.append(perf_counter_ns() - start)
    after = cache.cache_info()
    return {
        "samples": len(durations),
        "median_us": round(median(durations) / 1000, 2),
        "p95_us": round(sorted(durations)[ceil(len(durations) * 0.95) - 1] / 1000, 2),
        "cache_hits": after.hits - before.hits,
        "cache_misses": after.misses - before.misses,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=200)
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error("--rounds must be positive")

    passages = load_passages(FIXTURES / "pages.json")
    questions = [row["question"] for row in read_records(FIXTURES / "cases.json")]
    uncached = AnswerCache(passages, max_entries=0)
    warm = AnswerCache(passages)
    for question in questions:
        warm.answer(question)
    report = {
        "python": python_version(),
        "passages": len(passages),
        "rounds": args.rounds,
        "uncached": measure(uncached, questions, args.rounds),
        "warm": measure(warm, questions, args.rounds),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
