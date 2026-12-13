"""Verify the saved source-date comparison. No API, network or credentials."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main():
    sources = read("app/data/source-manifest.json")["sources"]
    inputs = [read(f"reports/examples/{name}.json") for name in ("no-evidence", "history-2021")]
    assert inputs[0]["question"] == inputs[1]["question"]
    assert len(sources) == 4
    for saved, expected_sources, expected_claims in zip(inputs, [0, 1], [0, 5]):
        eligible = {src["id"] for src in sources if src["published"] <= saved["as_of"]}
        assert len(saved["sources"]) == len(eligible) == expected_sources
        assert len(saved["claims"]) == expected_claims
        assert not saved["brief_complete"]
        for claim in saved["claims"]:
            assert claim["section"] == "regulatory" and claim["citations"]
            assert all(cite["source_id"] in eligible for cite in claim["citations"])
        print(saved["as_of"], sorted(eligible), saved["status"], len(saved["claims"]), "claims")
    assert inputs[0]["status"] == "insufficient_evidence"
    print("These checks establish source identity and date eligibility only.")


if __name__ == "__main__":
    main()
