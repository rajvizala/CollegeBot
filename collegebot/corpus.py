"""Import offline policy pages into a deterministic passage corpus."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re


SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


@dataclass(frozen=True)
class Passage:
    id: str
    title: str
    text: str
    source_revision: str


def _slug(record, where):
    key = record.get("id") if isinstance(record, dict) else None
    if not isinstance(key, str) or not SLUG.fullmatch(key):
        raise ValueError(f"{where}: expected a slug ID")
    return key


def _unique_keys(pairs):
    record = {}
    for key, value in pairs:
        if key in record:
            raise ValueError(f"duplicate JSON key {key!r}")
        record[key] = value
    return record


def load_passages(path: Path) -> tuple[Passage, ...]:
    """Read UTF-8 page snapshots and return passages in citation ID order."""
    try:
        pages = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
        return import_pages(pages)
    except ValueError as exc:
        raise ValueError(f"{path.name}: {exc}") from exc


def import_pages(pages) -> tuple[Passage, ...]:
    """Collapse repeated snapshots and reject conflicting uses of a page ID."""
    if not isinstance(pages, list) or not pages:
        raise ValueError("expected a nonempty array of pages")

    passages = []
    revisions = {}
    for index, page in enumerate(pages):
        page_id = _slug(page, f"page {index}")
        if set(page) != {"id", "sections"}:
            raise ValueError(f"{page_id}: expected id and sections")
        sections = page["sections"]
        if not isinstance(sections, list) or not sections:
            raise ValueError(f"{page_id}: expected a nonempty array of sections")

        by_id = {}
        for section in sections:
            section_id = _slug(section, page_id)
            citation_id = f"{page_id}#{section_id}"
            if set(section) != {"id", "title", "text"}:
                raise ValueError(f"{citation_id}: expected id, title and text")
            if section_id in by_id:
                raise ValueError(f"{citation_id}: duplicate section ID")
            for field in ("title", "text"):
                value = section[field]
                if (
                    not isinstance(value, str)
                    or value != value.strip()
                    or len(value.splitlines()) != 1
                ):
                    raise ValueError(f"{citation_id}.{field}: expected one nonblank line")
            by_id[section_id] = section

        ordered_sections = [by_id[key] for key in sorted(by_id)]
        canonical = json.dumps(
            {"id": page_id, "sections": ordered_sections},
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        )
        revision = "sha256:" + sha256(canonical.encode("utf-8")).hexdigest()
        if page_id in revisions:
            if revisions[page_id] != revision:
                raise ValueError(f"{page_id}: conflicting source revisions")
            continue

        revisions[page_id] = revision
        passages.extend(
            Passage(f"{page_id}#{section['id']}", section["title"], section["text"], revision)
            for section in ordered_sections
        )

    return tuple(sorted(passages, key=lambda passage: passage.id))
