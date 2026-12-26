"""Lab 1: tool contracts and structured errors."""

import json

from support_agent.data import CUSTOMERS, ORDERS, REFUND_LIMIT


class ToolFailure(Exception):
    """An expected failure that the model should read and react to."""

    def __init__(self, category: str, message: str, retryable: bool = False):
        super().__init__(message)
        # category is one of: validation, not_found, business, transient
        self.payload = {
            "category": category,
            "message": message,
            "retryable": retryable,
        }


# Worked example: the description says what the tool returns, when to use it,
# and when to use another tool instead. That is how Claude chooses.
TOOLS = [
    {
        "name": "get_customer",
        "description": (
            "Find a customer by email and return customer_id, name and tier. "
            "Use it when you have an email address. "
            "Do not use it for order questions; use lookup_order for those."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "email": {
                    "type": "string",
                    "description": "Email, e.g. ana@example.com",
                }
            },
            "required": ["email"],
            "additionalProperties": False,
        },
    },
    {
        "name": "lookup_order",
        "description": (
            "Find an order by order_id and return customer_id, status and total. "
            "Use it when you have an order ID. "
            "Do not use it for customer questions; use get_customer for those."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID, e.g. A100"}
            },
            "required": ["order_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "process_refund",
        "description": (
            "Process a refund for an order by order_id and amount. "
            "Return order_id, refunded amount and status. "
            "Use it when you have an order ID and the refund amount. "
            "Make sure to look up the order first using lookup_order. "
            "Do not use it to check an order's status; use lookup_order for that. "
            "Do not use it for customer questions; use get_customer for those."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID, e.g. A100"},
                "amount": {"type": "number", "description": "Refund amount"},
            },
            "required": ["order_id", "amount"],
            "additionalProperties": False,
        },
    },
    # TODO 1: add lookup_order (order_id: string). | DONE
    # TODO 2: add process_refund (order_id: string, amount: number).
    #         Say in its description that the order must be looked up first.
]


def get_customer(email: str) -> dict:
    customer = CUSTOMERS.get(email.strip().lower())
    if customer is None:
        raise ToolFailure(
            "not_found", f"No customer with email {email}. Ask for another email."
        )
    return customer


def lookup_order(order_id: str) -> dict:
    # TODO 3: return the order, or raise ToolFailure("not_found", ...). | DONE
    order = ORDERS.get(order_id)
    if order is None:
        raise ToolFailure(
            "not_found", f"No order with ID {order_id}. Ask for another order ID."
        )
    return order


def process_refund(order_id: str, amount: float) -> dict:
    # TODO 4: return {"order_id", "refunded", "status": "refunded"}. Raise ToolFailure: | DONE
    #   - "validation" if amount <= 0 or amount > the order total
    #   - "business"   if the order is not "delivered"
    #   - "business"   if amount > REFUND_LIMIT (tell the model to escalate)
    order = lookup_order(order_id)
    if not 0 < amount <= order["total"]:
        raise ToolFailure(
            "validation",
            f"Refund amount must be above 0 and at most {order['total']}. Correct the amount.",
        )
    if order["status"] != "delivered":
        raise ToolFailure(
            "business",
            f"Order {order_id} is {order['status']}, not delivered, so it cannot be refunded.",
        )
    if amount > REFUND_LIMIT:
        raise ToolFailure(
            "business",
            f"Refund of {amount} is above the limit of {REFUND_LIMIT}. Escalate to a human agent; do not retry.",
        )
    return {"order_id": order_id, "refunded": amount, "status": "refunded"}


HANDLERS = {
    "get_customer": get_customer,
    "lookup_order": lookup_order,
    "process_refund": process_refund,
}


def run_tool(name: str, args: dict) -> tuple[str, bool]:
    """Run a tool and return (JSON text for the model, is_error). Never raise."""
    # TODO 5: unknown tool name            -> category "validation", is_error True | DONE
    # TODO 6: ToolFailure                  -> its payload, is_error True | DONE
    # TODO 7: wrong arguments (TypeError)  -> category "validation", is_error True | DONE
    # TODO 8: success                      -> json.dumps(result), False | DONE
    handler = HANDLERS.get(name)
    if handler is None:
        failure = ToolFailure(
            "validation", f"Unknown tool {name}. Use one of: {', '.join(HANDLERS)}."
        )
        return json.dumps(failure.payload), True
    try:
        result = handler(**args)
    except ToolFailure as failure:
        return json.dumps(failure.payload), True
    except TypeError as error:
        failure = ToolFailure("validation", f"Wrong arguments for {name}: {error}")
        return json.dumps(failure.payload), True
    return json.dumps(result), False
