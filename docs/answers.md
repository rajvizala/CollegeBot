# Extractive answers

`collegebot.answers.answer_question(index, question)` returns a status and zero or more citations for the indexed offline corpus. A supported response contains the full original passage body, title, stable passage ID and source revision. An insufficient-evidence response contains no citations.

The heuristic removes common question words, normalizes a few audit and class variants, and passes the remaining terms to hybrid retrieval. It requires at least two distinct terms and all of them in a single candidate's title or body among the top five. This is a lexical test. It can miss paraphrases and multi-passage answers, and shared vocabulary can still produce an irrelevant result. Full-passage excerpts preserve context and can include sentences beyond the requested fact.

The tests verify the original credit-to-audit example against its exact source and exercise abstention for the summer refund example and questions with partial overlap. Run them from the repository root.

```sh
python -m unittest discover -s tests -p test_answers.py -v
```
