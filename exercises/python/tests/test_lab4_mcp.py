import asyncio
import json

from mcp import Client

from support_agent.mcp_server import server


def with_client(action):
    async def main():
        async with Client(server) as client:  # in memory: no process, no network
            return await action(client)
    return asyncio.run(main())


def test_tools_and_annotations():
    tools = {t.name: t for t in with_client(lambda c: c.list_tools()).tools}
    assert set(tools) == {"get_customer", "lookup_order", "process_refund"}
    assert all(t.description for t in tools.values())
    assert tools["lookup_order"].annotations.read_only_hint is True
    assert tools["process_refund"].annotations.destructive_hint is True


def test_call_succeeds():
    result = with_client(lambda c: c.call_tool("lookup_order", {"order_id": "A100"}))
    assert not result.is_error
    assert json.loads(result.content[0].text)["status"] == "delivered"


def test_failure_reaches_the_model_as_a_readable_error():
    result = with_client(
        lambda c: c.call_tool("process_refund", {"order_id": "A200", "amount": 150}))
    assert result.is_error
    assert "business" in result.content[0].text


def test_policy_is_a_resource():
    result = with_client(lambda c: c.read_resource("support://policies/refunds"))
    assert "Refunds" in result.contents[0].text
