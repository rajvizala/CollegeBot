# Evaluation protocol

The synthetic evaluation uses the six passages imported from [the offline page snapshots](../fixtures/pages.json). All questions and source text are original examples about fictional policies. The corpus is small and shared across splits. Results will measure behavior on these examples only.

## Question splits

| File | Role | Supported | Insufficient evidence |
| --- | --- | ---: | ---: |
| [Original cases](../fixtures/cases.json) | Smoke tests and development examples | 4 | 1 |
| [Development](../fixtures/evaluation_development.json) | Debugging and selecting settings | 4 | 2 |
| [Holdout](../fixtures/evaluation_holdout.json) | Final comparison after settings are frozen | 5 | 2 |

The splits are by question. They share some source passages and policy topics, including questions that ask for different facts or combinations of facts. Keep paraphrases of the same question together. The holdout file is public, so preserve its role by avoiding it when tuning thresholds, tokenization or ranker settings. If holdout results inform a change, report that and use a fresh holdout for the next comparison.

## Relevance labels

- **Required evidence (1)** applies to every passage ID listed in a supported question's `citations`. Each citation includes an exact excerpt. With multiple listed IDs, the question needs evidence from all of them.
- **No required evidence (0)** is the default for every unlisted passage for that question. A passage can share terms or supply background without answering a requested part. For example, the public-evening booking passage gives the reservation deadline and provides no evidence about step-free access.
- **Insufficient evidence** is a question-level label. The corpus cannot support a complete answer, the citation list is empty, and the expected action is abstention. Exclude these questions from evidence recall and count them in the abstention metric.

The unit suite checks known passage IDs, exact excerpts, expected outcomes, and duplicate IDs or normalized question text across the files. Relevance and near-duplicate judgments require human review. Record the evaluated commit, imported source revisions, question IDs and settings for each comparison. Have a second reader review ambiguous judgments and document disagreements.

## Compare the same inputs

Run BM25 keyword search, vector search and a hybrid ranker with reranking. Use the same passage boundaries, corpus revision and questions for all three. Record tokenizer, embedding and reranker versions, retrieval depths, fusion settings and random seeds where applicable. Save ranked passage IDs, scores, answer or abstention, citations and timings for each question.

## Report the denominator

| Measure | Calculation |
| --- | --- |
| Evidence recall at 3 | For each supported question, divide the number of required passage IDs in the first three results by the number required. Average across supported questions. |
| Answer precision | Divide fully correct, fully supported answers by all attempted answers, including attempts on unsupported questions. A human reviewer checks meaning and completeness. |
| Coverage | Divide attempted answers by all questions. Read this alongside precision to detect excessive abstention. |
| Unsupported-question abstention | Divide correct abstentions on unsupported questions by all unsupported questions. |
| Citation integrity | Divide citations that resolve to the exact quoted text in the recorded revision by all emitted citations. Assess relevance separately. |

Report counts as well as percentages. Mark a metric undefined if its denominator is zero. Publish per-category results and inspect missed evidence, wrong deadlines, false citations and avoidable abstentions.

## Measure serving cost and latency separately

Once a service exists, replay a fixed query mix at declared concurrency levels. Keep hardware, request count, model settings and timeout policy fixed across comparisons. Separate cold-cache, warm-cache and startup measurements. Repeat each configuration and report median and 95th-percentile response time, error rate, cache-hit rate and sample counts. Include failures in the error denominator.

If a paid model or hosted service is used, record region, pricing date, usage and cost per successful answer. Keep estimates distinct from billed costs. Publish commands, sanitized raw outputs, limitations and revision IDs so another reviewer can reproduce the comparison.
