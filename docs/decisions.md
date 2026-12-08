# Scope and design decisions

## Who this serves

A student needs a policy answer they can verify, such as an enrollment deadline. The first release will search a small collection of permitted university pages, show a supporting passage and identify its source. When sources disagree or provide insufficient evidence, it should explain the limitation.

Student records, account access, personalized eligibility decisions and automated enrollment are outside scope. Real students should confirm consequential decisions with their university.

## Provenance

This repository starts from a new implementation. The earlier CollegeBot informed the problem choice. No original notebook, manuscript, institutional content, private dataset or model artifact is included. Do not infer authorship of earlier team work from this repository.

The four passages and five questions were written for this reconstruction. They describe an invented institution, Northmere Example University. The identifiers are internal references. No policy, deadline or course listed here is real guidance. The fixtures contain no student records and do not require a network connection.

Before including external material, record its creator, reuse terms, original URL, retrieval date, content hash and any required attribution. Confirm rights for code, text and evaluation data independently. Where redistribution is restricted, omit the material and document a permitted way to obtain it. Credit collaborators for their contributions.

## Decisions for the first release

| Decision | Reason | Tradeoff |
| --- | --- | --- |
| Start with small, inspectable JSON files | A reviewer can check each example by hand and run tests offline. | These examples cannot establish accuracy on real questions. |
| Cite a stable document and section, such as `registrar#audit` | The citation stays meaningful when the search index is rebuilt. | A future importer must version changed content and keep prior revisions identifiable. |
| Require an exact supporting excerpt | Reviewers can verify the words against the cited passage. | An exact quote can still be irrelevant. Human relevance judgments remain necessary. |
| Represent missing evidence explicitly | Unanswerable cases exercise a failure that matters to students. | The evidence threshold needs tuning on separate development questions. |
| Compare retrieval before adding generated prose | Retrieval failures can be diagnosed independently of model behavior. | Early responses will be excerpts with citations. |

## Data contract

Each passage has a unique `id` in `document#section` form, a nonempty `title` and a single paragraph of `text`. Every passage belongs to the fictional institution above.

Each case has a unique `id`, a `question`, an `expected` outcome and a `citations` array. A `supported` case needs one or more distinct passage references with exact quotes. An `insufficient_evidence` case has no citations. Quotes are case-sensitive, contiguous substrings. The checker rejects duplicate JSON keys and unexpected fields.

Review meaning separately. A person should confirm that each cited excerpt answers the question, that all required evidence is present and that unanswered cases genuinely lack support. A passing check proves reference integrity only.
