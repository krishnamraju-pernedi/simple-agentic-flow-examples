"""
tools.py
--------
Five tools for a customer-support triage agent. Notice the shape:
each tool is narrow and does ONE thing. The agent is the one that decides
which tools to call, in what order, and how to combine their results —
that decision-making is what makes this "agentic" rather than a fixed script.

  1. lookup_order              - read order data
  2. search_knowledge_base     - read policy/help articles
  3. check_refund_eligibility  - a business RULE, deliberately not left to
                                  the model's judgment (see note below)
  4. issue_refund               - a real-world WRITE action (mocked here)
  5. escalate_to_human           - the "I'm not confident, hand this off" tool

DESIGN NOTE - why check_refund_eligibility is a tool and not just a prompt
instruction: for anything with money/policy attached, you generally want a
deterministic rule enforced in code, not "please only refund if eligible"
left to the model to compute correctly every time. The agent still decides
WHEN to call it and what to do with the answer - that's the agentic part.
"""

from data import ORDERS, KNOWLEDGE_BASE, TODAY

REFUND_WINDOW_DAYS = 30
AUTO_REFUND_MAX_USD = 200.00  # guardrail: anything pricier needs a human

TOOLS = [
    {
        "name": "lookup_order",
        "description": "Look up an order by its order ID. Returns customer, item, price, order date, and delivery status.",
        "input_schema": {
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "e.g. '1001'"}},
            "required": ["order_id"],
        },
    },
    {
        "name": "search_knowledge_base",
        "description": "Search internal help-center articles for policy or how-to answers (password resets, shipping times, return policy, etc).",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Topic to search for"}},
            "required": ["query"],
        },
    },
    {
        "name": "check_refund_eligibility",
        "description": "Check whether an order is eligible for a refund, per store policy. Call this BEFORE issuing any refund.",
        "input_schema": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
        },
    },
    {
        "name": "issue_refund",
        "description": (
            "Issue a refund for an order. Only call this after check_refund_eligibility "
            "confirms eligibility. Refunds over $200 will be rejected — escalate those instead."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string"},
                "reason": {"type": "string", "description": "Short reason for the refund"},
            },
            "required": ["order_id", "reason"],
        },
    },
    {
        "name": "escalate_to_human",
        "description": "Hand a ticket off to a human support agent, for cases that are high-value, ambiguous, or outside policy.",
        "input_schema": {
            "type": "object",
            "properties": {
                "reason": {"type": "string", "description": "Why this needs a human"}
            },
            "required": ["reason"],
        },
    },
]


def execute_tool(name: str, tool_input: dict):
    if name == "lookup_order":
        order = ORDERS.get(tool_input["order_id"])
        if not order:
            return {"error": f"No order found with id {tool_input['order_id']}"}
        return {**order, "order_date": str(order["order_date"])}

    if name == "search_knowledge_base":
        query = tool_input["query"].lower()
        for topic, article in KNOWLEDGE_BASE.items():
            if topic in query or any(word in topic for word in query.split()):
                return {"topic": topic, "article": article}
        return {"error": "No matching article found"}

    if name == "check_refund_eligibility":
        order = ORDERS.get(tool_input["order_id"])
        if not order:
            return {"error": f"No order found with id {tool_input['order_id']}"}

        days_since_order = (TODAY - order["order_date"]).days
        if order["delivery_status"] == "lost_in_transit":
            return {"eligible": True, "reason": "Order lost in transit — auto-eligible regardless of date."}
        if order["delivery_status"] == "delivered" and days_since_order <= REFUND_WINDOW_DAYS:
            return {"eligible": True, "reason": f"Delivered {days_since_order} days ago, within {REFUND_WINDOW_DAYS}-day window."}
        return {
            "eligible": False,
            "reason": f"Delivered {days_since_order} days ago, outside the {REFUND_WINDOW_DAYS}-day window.",
        }

    if name == "issue_refund":
        order = ORDERS.get(tool_input["order_id"])
        if not order:
            return {"error": f"No order found with id {tool_input['order_id']}"}
        if order["price_usd"] > AUTO_REFUND_MAX_USD:
            return {
                "error": (
                    f"Refund of ${order['price_usd']:.2f} exceeds the ${AUTO_REFUND_MAX_USD:.2f} "
                    "auto-refund limit. This must be escalated to a human instead."
                )
            }
        return {
            "status": "refund_issued",
            "order_id": order["order_id"],
            "amount_usd": order["price_usd"],
            "reason": tool_input["reason"],
        }

    if name == "escalate_to_human":
        return {
            "status": "escalated",
            "reason": tool_input["reason"],
            "note": "A human agent will follow up within 1 business day (mocked).",
        }

    return {"error": f"unknown tool '{name}'"}


if __name__ == "__main__":
    # Quick self-test: python3 tools.py
    print(execute_tool("lookup_order", {"order_id": "1001"}))
    print(execute_tool("check_refund_eligibility", {"order_id": "1001"}))
    print(execute_tool("check_refund_eligibility", {"order_id": "2002"}))
    print(execute_tool("issue_refund", {"order_id": "2002", "reason": "test"}))
    print(execute_tool("search_knowledge_base", {"query": "how do I reset my password"}))
