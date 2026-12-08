"""Validate the offline CollegeBot evidence fixtures. Requires Python 3.10+."""

import json
from pathlib import Path
import re
import sys


FIXTURES = Path(__file__).resolve().parent / "fixtures"
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def read_records(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    except ValueError as exc:
        raise ValueError(f"{path.name}: {exc}") from exc


def fields(record, required, where):
    if not isinstance(record, dict) or set(record) != required:
        raise ValueError(f"{where}: expected fields {sorted(required)}")


def text(value, where):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{where}: expected nonblank text without edge whitespace")
    return value


def records(items, name, required, pattern):
    if not isinstance(items, list) or not items:
        raise ValueError(f"{name}: expected a nonempty array")
    seen = set()
    for index, item in enumerate(items):
        where = f"{name}[{index}]"
        fields(item, required | {"id"}, where)
        key = text(item["id"], f"{where}.id")
        if not re.fullmatch(pattern, key):
            raise ValueError(f"{where}: invalid id {key!r}")
        if key in seen:
            raise ValueError(f"{where}: duplicate id {key!r}")
        seen.add(key)
        yield key, item


def validate(passages, cases):
    sources = {}
    for key, passage in records(passages, "passages", {"title", "text"}, f"{SLUG}#{SLUG}"):
        text(passage["title"], f"{key}.title")
        body = text(passage["text"], f"{key}.text")
        if len(body.splitlines()) != 1:
            raise ValueError(f"{key}: expected a single paragraph")
        sources[key] = body

    citation_count = 0
    questions = set()
    for key, case in records(cases, "cases", {"question", "expected", "citations"}, SLUG):
        question = text(case["question"], f"{key}.question")
        normalized = " ".join(question.casefold().split())
        if normalized in questions:
            raise ValueError(f"{key}: duplicate question")
        questions.add(normalized)
        expected = case["expected"]
        citations = case["citations"]
        if expected not in ("supported", "insufficient_evidence"):
            raise ValueError(f"{key}: unknown outcome")
        if not isinstance(citations, list):
            raise ValueError(f"{key}: citations must be an array")
        if bool(citations) != (expected == "supported"):
            raise ValueError(f"{key}: citations do not match outcome {expected!r}")

        cited = set()
        for index, citation in enumerate(citations):
            where = f"{key}.citations[{index}]"
            fields(citation, {"passage", "quote"}, where)
            ref = text(citation["passage"], f"{where}.passage")
            quote = text(citation["quote"], f"{where}.quote")
            if ref not in sources:
                raise ValueError(f"{where}: unknown passage {ref!r}")
            if ref in cited:
                raise ValueError(f"{where}: duplicate passage {ref!r}")
            if quote not in sources[ref]:
                raise ValueError(f"{where}: quote missing from {ref!r}")
            cited.add(ref)
            citation_count += 1
    return citation_count


def main(directory=FIXTURES):
    try:
        passages = read_records(directory / "passages.json")
        cases = read_records(directory / "cases.json")
        count = validate(passages, cases)
    except (OSError, ValueError) as exc:
        print(f"Fixture check failed: {exc}", file=sys.stderr)
        return 1
    print(f"Validated {len(passages)} passages, {len(cases)} cases and {count} citations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
