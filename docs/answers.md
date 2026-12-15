# Extractive answers

`collegebot.answers.answer_question(index, question)` returns a status and zero or more citations for the indexed offline corpus. A supported response contains the full original passage body, title, stable passage ID and source revision. An insufficient-evidence response contains no citations.

The heuristic removes common question words, normalizes a few audit and class variants, and passes the remaining terms to hybrid retrieval. It requires at least two distinct terms and all of them in a single candidate's title or body among the top five. This is a lexical test. It can miss paraphrases and multi-passage answers, and shared vocabulary can still produce an irrelevant result. Full-passage excerpts preserve context and can include sentences beyond the requested fact.

The tests verify the original credit-to-audit example against its exact source and exercise abstention for the summer refund example and questions with partial overlap. Run them from the repository root.

```sh
python -m unittest discover -s tests -p test_answers.py -v
```

## Optional in-process cache

Construct `AnswerCache(passages)` and call `cache.answer(question)`. The default LRU keeps at most 128 exact query strings of up to 512 characters and their results, including abstentions, in process memory. Set `max_entries=0` to disable retention. Use synthetic queries for local testing.

After reimporting source pages, call `cache.replace_passages(passages)`. A changed snapshot, including a revision-only change, swaps the index and empties the cache for subsequent calls. Calls already in progress may finish against their starting snapshot. Reordering identical passages retains cached results.

## Local latency benchmark

```sh
python -m scripts.benchmark_answers --rounds 200
```

One Python 3.12.16 cloud-runner sample used six fictional passages and five original example questions, replayed serially. Times measure in-process calls after the index was built.

| Condition | Calls | Cache hits | Median | p95 |
| --- | ---: | ---: | ---: | ---: |
| Cache disabled | 1,000 | 0 | 37.34 µs | 60.79 µs |
| Primed cache | 1,000 | 1,000 | 0.23 µs | 0.28 µs |

Network, HTTP serving, index startup and concurrent load are outside these measurements.
