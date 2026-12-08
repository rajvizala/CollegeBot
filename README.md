# CollegeBot

A university search project built around one question. Can a student check the source behind every answer?

This is an independent reconstruction of an earlier CollegeBot project. The first milestone defines what a supported answer looks like and tests the sample data. Search, a web API and a user interface are planned. There is no live answering service yet.

## Try the evidence check

From the repository root, use Python 3.10 or newer. The checks run offline with the standard library.

```sh
python check_fixtures.py
python -m unittest discover -s tests -v
```

The first command checks four fictional policy passages and five labeled questions. It exits with a nonzero status if a citation is missing, duplicated or inconsistent with the source text. The second command tests the checker, including deliberately broken examples.

## What a useful answer looks like

> I’m taking a class for credit. How late can I switch to auditing it?

The fictional registrar policy supports this excerpt.

> Students may switch from credit to audit through the fifth teaching day. The registrar must receive the change form by 4 p.m. campus time.

The citation is `registrar#audit` in [the sample passages](fixtures/passages.json). Another passage mentions the tenth teaching day for a different action. Returning that deadline would be a plausible mistake.

A question about a summer tuition refund has no supporting passage. The expected behavior is to say that the available material does not answer it. These are authored examples from [the case file](fixtures/cases.json). The checker validates their structure and quotations. It does not perform retrieval or judge meaning.

## What comes next

1. Add a reproducible Python environment, a small Flask health endpoint and continuous integration.
2. Build an importer for permitted pages, preserving stable source identifiers and revisions.
3. Compare keyword search, vector search and reranking against the same held-out questions.
4. Return cited excerpts, measure latency under load and document failure cases before release.

Read the [scope, provenance and design decisions](docs/decisions.md) and the [evaluation protocol](docs/evaluation.md). Historical results from the earlier project are outside this reconstruction. No performance result has been measured here.
