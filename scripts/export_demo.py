"""Export the fictional corpus and Python-verified example answers."""

from dataclasses import asdict
import json

from check_fixtures import FIXTURES, read_records
from collegebot.answers import answer_question
from collegebot.corpus import load_passages
from collegebot.retrieval import SearchIndex


def export():
    passages = load_passages(FIXTURES / "pages.json")
    index = SearchIndex(passages)
    cases = {case["id"]: case for case in read_records(FIXTURES / "cases.json")}
    examples = {}
    for key in ("audit-deadline", "summer-refund"):
        question = cases[key]["question"]
        examples[key] = {"question": question, "answer": asdict(answer_question(index, question))}
    return {"passages": [asdict(passage) for passage in passages], "examples": examples}


if __name__ == "__main__":
    print(json.dumps(export(), ensure_ascii=False, indent=2))
