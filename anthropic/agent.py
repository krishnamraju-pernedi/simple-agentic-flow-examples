"""
agent.py
--------
A customer-support triage agent for a fictional store, "Northwind Gadgets".

Same core loop as any agent (see the diagram from earlier in this chat):
  1. Send the ticket + tool definitions to the model.
  2. If it wants a tool, run it locally and feed the result back.
  3. Repeat until it produces a final resolution.

What makes THIS demo more "real world" than a toy example:
  - Multiple tickets are run back to back, and each one takes a DIFFERENT
    path through the same set of tools — that's the "agentic" part: the
    logic isn't hardcoded per-ticket, the model figures out the right
    sequence of tool calls each time.
  - There's a genuine business guardrail (the $200 auto-refund cap) that
    the agent must respect and route around by escalating instead.

Run with:
    python3 agent.py
"""

import os
import json
from anthropic import Anthropic
from tools import TOOLS, execute_tool

MODEL = "claude-sonnet-5"

SYSTEM_PROMPT = """You are a customer support triage agent for Northwind Gadgets,
an online electronics store. For every ticket:

1. Gather whatever info you need using lookup_order and/or search_knowledge_base.
2. If the customer wants a refund, ALWAYS call check_refund_eligibility before
   doing anything else with money.
3. If eligible AND issue_refund succeeds, resolve the ticket by summarizing
   the outcome for the customer.
4. If issue_refund is rejected (e.g. over the auto-refund limit), or the
   situation is ambiguous, or the customer is upset about something policy
   doesn't clearly cover, call escalate_to_human instead of guessing.
5. If the question is a simple how-to/policy question, answer it directly
   from search_knowledge_base without touching orders at all.

Keep your reasoning brief (1-2 sentences) before each tool call, and end
with a short, clear final message as if speaking directly to the customer."""


def run_agent(client: Anthropic, ticket: str, max_turns: int = 6):
    messages = [{"role": "user", "content": ticket}]
    print(f"\n{'=' * 70}\nTICKET: {ticket}\n{'=' * 70}")

    for turn in range(1, max_turns + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        for block in response.content:
            if block.type == "text" and block.text.strip():
                print(f"\n[TURN {turn} | AGENT]\n{block.text}")

        if response.stop_reason != "tool_use":
            print(f"\n{'-' * 70}\nRESOLVED after {turn} turn(s).\n{'-' * 70}")
            return messages

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"\n[TURN {turn} | TOOL CALL] {block.name}({json.dumps(block.input)})")
                result = execute_tool(block.name, block.input)
                print(f"[TURN {turn} | TOOL RESULT] {result}")
                tool_results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(result)}
                )
        messages.append({"role": "user", "content": tool_results})

    print("\n[STOPPED] Hit max_turns without a final resolution.")
    return messages


SAMPLE_TICKETS = [
    # Path A: lookup -> eligibility check -> refund issued (auto-resolved)
    "Hi, my order #1001 (wireless earbuds) never showed up, tracking says lost. Can I get a refund?",
    # Path B: knowledge-base-only answer, no order tools needed at all
    "How do I reset my account password?",
    # Path C: lookup -> eligibility check -> refund rejected (over $200 + outside window) -> escalate
    "I want a refund for order #2002, the $850 laptop. I bought it 45 days ago, I just don't like the color.",
]


if __name__ == "__main__":
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise SystemExit(
            "ANTHROPIC_API_KEY is not set.\n"
            "Copy .env.example to .env, add your key, then:\n"
            "  export $(cat .env | xargs)\n"
            "  python3 agent.py"
        )

    client = Anthropic(api_key=api_key)
    for ticket in SAMPLE_TICKETS:
        run_agent(client, ticket)
