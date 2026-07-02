"""
groq_agent.py
-------------
Same agent LOOP again, this time against Groq's free hosted API instead of
a local Ollama model. Groq serves open-source models (Llama 3.x, etc.) over
an OpenAI-compatible endpoint, so the code looks almost identical to
oss_agent.py — just a different base_url and a real (free) API key.

Why this might suit you better than the local Ollama route on 8GB RAM:
  - Nothing runs on your machine, so no RAM/CPU pressure at all.
  - Groq's free tier is genuinely free (no credit card, no trial credits
    that expire) and their custom hardware makes it very fast.
  - Tool-calling on their larger hosted models (e.g. llama-3.3-70b) is
    noticeably more reliable than a 3B model running locally.

SETUP (see GROQ_SETUP.md for the full checklist):
    1. Get a free key: https://console.groq.com  (Sign up -> API Keys -> Create)
    2. export GROQ_API_KEY=gsk_...
    3. pip install openai   (Groq uses the OpenAI client format)
    4. python3 groq_agent.py
"""

import os
import json
from openai import OpenAI
from tools import TOOLS, execute_tool

MODEL = "llama-3.3-70b-versatile"  # swap for "llama-3.1-8b-instant" for a faster/lighter free option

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


def to_openai_tools(anthropic_style_tools):
    """Convert Anthropic-style tool specs into OpenAI-style function specs
    (Groq's API follows the OpenAI format)."""
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["input_schema"],
            },
        }
        for t in anthropic_style_tools
    ]


def run_agent(client: OpenAI, user_message: str, max_turns: int = 6):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]
    print(f"\n{'=' * 70}\nUSER: {user_message}\n{'=' * 70}")

    openai_tools = to_openai_tools(TOOLS)

    for turn in range(1, max_turns + 1):
        response = client.chat.completions.create(
            model=MODEL, messages=messages, tools=openai_tools
        )
        msg = response.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))

        if msg.content:
            print(f"\n[TURN {turn} | AGENT SAYS]\n{msg.content}")

        if not msg.tool_calls:
            print(f"\n{'=' * 70}\nDONE after {turn} turn(s).\n{'=' * 70}")
            return messages

        for call in msg.tool_calls:
            name = call.function.name
            args = json.loads(call.function.arguments)  # OpenAI-format sends arguments as a JSON string
            print(f"\n[TURN {turn} | TOOL CALL] {name}({json.dumps(args)})")
            result = execute_tool(name, args)
            print(f"[TURN {turn} | TOOL RESULT] {result}")
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)}
            )

    print("\n[STOPPED] Hit max_turns without a final answer.")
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
    api_key = ""
    if not api_key:
        raise SystemExit(
            "GROQ_API_KEY is not set.\n"
            "Get a free key at https://console.groq.com, then:\n"
            "  export GROQ_API_KEY=gsk_...\n"
            "  python3 groq_agent.py"
        )

    client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")

    for ticket in SAMPLE_TICKETS:
            run_agent(client, ticket)

