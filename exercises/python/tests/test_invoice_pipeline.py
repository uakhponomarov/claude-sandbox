import json

import pytest

from invoice_pipeline.batch import build_requests, failed_ids
from invoice_pipeline.pipeline import extract
from invoice_pipeline.run import HERE, wrong_fields

EXPECTED = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
ITEMS = {"01_clean": [200, 50], "02_email": [120, 30], "03_missing": [45], "04_wrong_total": [400, 80]}


def document(name):
    return (HERE / "docs" / f"{name}.txt").read_text(encoding="utf-8")


def answer(name, **changes):
    items = [{"description": "x", "amount": a} for a in ITEMS[name]]
    return {**EXPECTED[name], "other_type": None, "line_items": items, **changes}


def fake_claude(*answers):
    prompts, queue = [], list(answers)

    def ask(prompt):
        prompts.append(prompt)
        return queue.pop(0)
    return ask, prompts


@pytest.mark.parametrize("name", ["01_clean", "02_email"])
def test_good_document_is_automatic(name):
    ask, _ = fake_claude(answer(name))
    result = extract(ask, document(name))
    assert (result.attempts, result.review) == (1, [])
    assert wrong_fields(result, EXPECTED[name]) == []


def test_missing_data_goes_to_a_human_without_retry():
    ask, _ = fake_claude(answer("03_missing"))
    result = extract(ask, document("03_missing"))
    assert result.attempts == 1
    assert result.review == ["date is missing", "currency is unclear"]


@pytest.mark.parametrize("bad, hint", [
    ({"invoice_number": "INV-9999"}, "INV-9999"),
    ({"stated_total": 330.0}, "330.0"),
    ({"date": "3 Nov 2026"}, "date"),
])
def test_mistake_is_retried_with_the_exact_problem(bad, hint):
    ask, prompts = fake_claude(answer("01_clean", **bad), answer("01_clean"))
    result = extract(ask, document("01_clean"))
    assert (result.attempts, result.review) == (2, [])
    problem = prompts[1].split("Problem:")[1]
    assert hint in problem and "INV-1001" in prompts[1]


def test_real_conflict_goes_to_a_human():
    ask, _ = fake_claude(answer("04_wrong_total"), answer("04_wrong_total"))
    result = extract(ask, document("04_wrong_total"))
    assert result.attempts == 2
    assert result.review == ["items plus tax are 500.0, but stated_total is 550.0"]
    assert result.invoice.stated_total == 550.0


def test_batch_links_results_by_custom_id():
    requests = build_requests({"a": "x", "b": "y"}, model="test")
    assert [r["custom_id"] for r in requests] == ["a", "b"]
    assert requests[0]["params"]["tool_choice"] == {"type": "tool", "name": "save_invoice"}
    results = [{"custom_id": "b", "result": {"type": "errored"}},
               {"custom_id": "a", "result": {"type": "succeeded"}}]
    assert failed_ids(results) == ["b"]
