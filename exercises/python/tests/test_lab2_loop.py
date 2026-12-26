from support_agent.loop import run_loop


def test_answers_without_tools(fake):
    client = fake.client(fake.reply("end_turn", fake.text("Hello")))
    result = run_loop(client, "test", "Hi")
    assert (result.status, result.text, result.turns) == ("done", "Hello", 1)


def test_returns_all_tool_results_in_one_message(fake):
    client = fake.client(
        fake.reply(
            "tool_use",
            fake.text("All done!"),  # misleading text: only stop_reason counts
            fake.tool_use("t1", "lookup_order", order_id="A100"),
            fake.tool_use("t2", "lookup_order", order_id="Z9"),
        ),
        fake.reply("end_turn", fake.text("A100 is delivered")),
    )
    result = run_loop(client, "test", "Status of A100 and Z9?")
    assert (result.status, result.turns) == ("done", 2)

    user, assistant, results = client.requests[1]["messages"]
    assert (user["role"], assistant["role"], results["role"]) == ("user", "assistant", "user")
    assert len(assistant["content"]) == 3, "Append the whole response.content"
    assert [b["tool_use_id"] for b in results["content"]] == ["t1", "t2"]
    assert [b["is_error"] for b in results["content"]] == [False, True]


def test_stops_at_max_turns(fake):
    calls = [fake.reply("tool_use", fake.tool_use(f"t{i}", "lookup_order", order_id="A100"))
             for i in range(3)]
    client = fake.client(*calls)
    assert run_loop(client, "test", "Loop", max_turns=3).status == "max_turns"
    assert len(client.requests) == 3


def test_reports_other_stop_reasons_and_runs_no_tools(fake):
    client = fake.client(
        fake.reply("max_tokens", fake.tool_use("t1", "process_refund", order_id="A100", amount=1))
    )
    result = run_loop(client, "test", "Refund")
    assert result.status == "max_tokens"
    assert len(client.requests) == 1
