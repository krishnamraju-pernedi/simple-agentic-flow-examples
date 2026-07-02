"""
oss_agent.py
------------
Same agent LOOP as agent.py, but pointed at a local open-source model via
Ollama instead of the Claude API. No API key, no internet call — the model
runs on your own machine.

Why this file looks slightly different from agent.py:
  - Ollama's chat/tool-calling format is OpenAI-style, not Anthropic-style,
    so tool schemas and message shapes are converted (see to_ollama_tools()
    below) and tool results use role="tool" instead of role="user".
  - Everything else — the loop logic, tools.py, execute_tool() — is
    IDENTICAL to the Claude version. That's the point: the agent PATTERN
    doesn't change, only the wire format for talking to the model.

SETUP (see OLLAMA_SETUP.md for the full checklist):
    1. Install Ollama:            https://ollama.com/download
    2. Pull a small tool-capable model:
           ollama pull llama3.2:3b
    3. pip install ollama
    4. python3 oss_agent.py
"""

import json
import ollama
from tools import TOOLS, execute_tool

# 3B is a safe default for an 8GB machine (~2GB on disk, leaves headroom
# for the OS + Ollama's own overhead). If you have RAM to spare, try
# "qwen2.5:7b-instruct" or "llama3.1:8b" for noticeably better tool-use
# accuracy at the cost of ~4-5GB RAM while running.
MODEL = "llama3.2:3b"

SYSTEM_PROMPT = """You are a helpful research assistant agent.
You can use tools to do arithmetic, check the weather, and search the web.
Think step by step about which tools (if any) you need, call them, then give
the user a clear final answer that pulls together everything you found.
If a tool returns mock/demo data, you may mention that it's illustrative."""


def to_ollama_tools(anthropic_style_tools):
    """Convert Anthropic-style tool specs (name/description/input_schema)
    into the OpenAI-style function specs Ollama expects."""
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


def run_agent(user_message: str, max_turns: int = 6):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]
    print(f"\n{'=' * 70}\nUSER: {user_message}\n{'=' * 70}")

    ollama_tools = to_ollama_tools(TOOLS)

    for turn in range(1, max_turns + 1):
        response = ollama.chat(model=MODEL, messages=messages, tools=ollama_tools)
        msg = response["message"]
        messages.append(msg)

        if msg.get("content"):
            print(f"\n[TURN {turn} | AGENT SAYS]\n{msg['content']}")

        tool_calls = msg.get("tool_calls")
        if not tool_calls:
            print(f"\n{'=' * 70}\nDONE after {turn} turn(s).\n{'=' * 70}")
            return messages

        for call in tool_calls:
            name = call["function"]["name"]
            args = call["function"]["arguments"]  # ollama parses this into a dict already
            print(f"\n[TURN {turn} | TOOL CALL] {name}({json.dumps(args)})")
            result = execute_tool(name, args)
            print(f"[TURN {turn} | TOOL RESULT] {result}")
            messages.append({"role": "tool", "name": name, "content": json.dumps(result)})

    print("\n[STOPPED] Hit max_turns without a final answer.")
    return messages


if __name__ == "__main__":
    run_agent(
        "What's 23 * 47? Also, what's the weather in Singapore, and can you "
        "search for 'latest AI agent frameworks'?"
    )
