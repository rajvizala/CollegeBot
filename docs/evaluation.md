# Evaluation protocol

This is a proposed experiment. The repository currently contains development examples and consistency checks. No retrieval measurements are available.

## Freeze the comparison

Use the fictional fixtures for debugging. Build a separate, permission-cleared corpus and question set before reporting results. Include exact course codes, paraphrases, competing deadlines, questions requiring multiple passages and questions with no support. Keep near-duplicates in the same split.

Record the corpus revision, question IDs, source judgments and split manifest. Have a second reader review ambiguous judgments and document disagreements. Use development questions to select thresholds and settings. Freeze those choices before running the held-out split. If a result motivates tuning, report that change and use a fresh holdout for the next claim.

## Compare the same inputs

Run BM25 keyword search, a FAISS vector index and a hybrid ranker with reranking. Use the same passage boundaries, corpus revision and questions for all three. Record tokenizer, embedding and reranker versions, retrieval depths, fusion settings and random seeds where applicable. Save ranked passage IDs, scores, answer or abstention, citations and timings for each question.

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
