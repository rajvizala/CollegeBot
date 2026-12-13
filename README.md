# CollegeBot

A university search project built around one question. Can a student check the source behind every answer?

This is an independent reconstruction of an earlier CollegeBot project. The first milestone defines what a supported answer looks like and tests the sample data. The Flask app exposes a health endpoint. Search and a user interface are planned. There is no live answering service yet.

## Try the evidence check

From the repository root, use Python 3.10 or newer to create a virtual environment and install the pinned dependencies. After installation, both checks run offline.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python check_fixtures.py
python -m unittest discover -s tests -v
```

The fixture checker validates four fictional policy passages and five labeled questions. It exits with a nonzero status if a citation is missing, duplicated or inconsistent with the source text. The unit suite also checks the health endpoint, page importer and evaluation splits.

## Try the health endpoint

Start the Flask development server from the repository root with the virtual environment active.

```sh
python -m flask --app collegebot run
```

From another terminal, run `curl -i http://127.0.0.1:5000/health`. Expect HTTP 200 and the JSON response `{"status":"ok"}`. The endpoint checks that the web process can respond. Stop the server with Ctrl+C.

## What a useful answer looks like

> I’m taking a class for credit. How late can I switch to auditing it?

The fictional registrar policy supports this excerpt.

> Students may switch from credit to audit through the fifth teaching day. The registrar must receive the change form by 4 p.m. campus time.

The citation is `registrar#audit` in [the sample passages](fixtures/passages.json). Another passage mentions the tenth teaching day for a different action. Returning that deadline would be a plausible mistake.

A question about a summer tuition refund has no supporting passage. The expected behavior is to say that the available material does not answer it. These are authored examples from [the case file](fixtures/cases.json). The checker validates their structure and quotations. It does not perform retrieval or judge meaning.

## What comes next

The [offline sample corpus](docs/corpus.md) can be imported with stable citation IDs and source revisions.

The [evaluation protocol](docs/evaluation.md) describes the development and holdout questions and their evidence labels.
The [offline retrieval baselines](docs/retrieval.md) provide BM25 and sparse TF-IDF search over those passages.

The [retrieval comparison](docs/evaluation.md#compare-the-same-inputs) reports results for both baselines, rank fusion and optional reranking.

Next steps are to return cited excerpts, measure latency and document failure cases before release.

Read the [scope, provenance and design decisions](docs/decisions.md). Historical results from the earlier project are outside this reconstruction. The reported retrieval results apply to the synthetic corpus.
