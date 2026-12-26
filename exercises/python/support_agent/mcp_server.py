"""Lab 4: expose the Lab 1 tools over MCP. Claude Code starts this via .mcp.json."""

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from support_agent import tools
from support_agent.data import REFUND_POLICY

server = MCPServer("support")


def call(name: str, args: dict) -> str:
    """Run a Lab 1 tool. ToolError becomes an is_error result Claude can read."""
    content, is_error = tools.run_tool(name, args)
    if is_error:
        raise ToolError(content)
    return content


# Worked example. The docstring becomes the tool description.
@server.tool(annotations=ToolAnnotations(read_only_hint=True))
def get_customer(email: str) -> str:
    """Find a customer by email and return customer_id, name and tier.
    Do not use it for order questions; use lookup_order for those."""
    return call("get_customer", {"email": email})


# TODO 1: add lookup_order (read-only).
# TODO 2: add process_refund with read_only_hint=False and destructive_hint=True.
#         Hints inform the client; they do not enforce anything.
# TODO 3: add a resource with @server.resource("support://policies/refunds") that
#         returns REFUND_POLICY. A tool is an action; a resource is content to read.


if __name__ == "__main__":
    server.run()  # stdio: never print() here, stdout carries the protocol
