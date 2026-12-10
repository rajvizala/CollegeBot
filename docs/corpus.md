# Offline sample corpus

[The page snapshots](../fixtures/pages.json) contain four original pages for the fictional Northmere Example University. The catalog, library and registrar reuse the four authored passages from the first milestone. The observatory adds two new sections written for this repository. No external pages were fetched. The existing passage fixture remains the reference for the original citation checker.

From the repository root with the dependencies installed, inspect the imported passages and their page revisions.

```sh
python -c 'from pathlib import Path; from collegebot.corpus import load_passages; print(*load_passages(Path("fixtures/pages.json")), sep="\n")'
```

Each page has an explicit slug and a list of sections with their own slugs, titles and single-line text. The importer joins the slugs as `page#section`. Keep those slugs when editing content so citations stay stable. Distinct sources that happen to share wording retain their own citations.

Each passage carries its page's `sha256:` revision, computed over canonical JSON with sorted keys and sections sorted by ID. Formatting and input order leave the revision unchanged. A change to a section's title, text or ID changes the revision for the whole page. Archive previous snapshots separately when old citations need to be verified. The importer collapses repeats of the same page revision, rejects conflicting revisions of a page in a single import and returns passages sorted by citation ID.
