import json

import pytest

from support_agent.extract import ExtractionError, Ticket, extract_ticket

EMAIL = "Hi, order A100 arrived broken. I want my money back."


def ticket(order_id):
    return json.dumps({"intent": "refund", "summary": "Broken item", "order_id": order_id})


def test_schema_is_strict_and_order_id_nullable():
    schema = Ticket.model_json_schema()
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == {"intent", "summary", "order_id"}
    order_id = schema["properties"]["order_id"]
    assert {"type": "null"} in order_id["anyOf"]
    assert order_id.get("description")


def test_first_try(fake):
    client = fake.client(fake.reply("end_turn", fake.text(ticket("A100"))))
    assert extract_ticket(client, "test", EMAIL).order_id == "A100"
    assert client.requests[0]["output_config"]["format"]["type"] == "json_schema"


def test_missing_id_is_null_not_an_error(fake):
    client = fake.client(fake.reply("end_turn", fake.text(ticket(None))))
    assert extract_ticket(client, "test", "I want a refund").order_id is None


def test_invented_id_is_retried_with_the_specific_problem(fake):
    client = fake.client(
        fake.reply("end_turn", fake.text(ticket("Z999"))),
        fake.reply("end_turn", fake.text(ticket("A100"))),
    )
    assert extract_ticket(client, "test", EMAIL).order_id == "A100"
    retry = client.requests[1]["messages"]
    assert [m["role"] for m in retry] == ["user", "assistant", "user"]
    assert "Z999" in str(retry[-1]["content"])


def test_gives_up_after_max_attempts(fake):
    bad = [fake.reply("end_turn", fake.text(ticket("Z999"))) for _ in range(2)]
    with pytest.raises(ExtractionError):
        extract_ticket(fake.client(*bad), "test", EMAIL, max_attempts=2)


@pytest.mark.parametrize("stop_reason", ["max_tokens", "refusal"])
def test_does_not_trust_incomplete_output(fake, stop_reason):
    client = fake.client(fake.reply(stop_reason, fake.text(ticket("A100"))))
    with pytest.raises(ExtractionError):
        extract_ticket(client, "test", EMAIL)
