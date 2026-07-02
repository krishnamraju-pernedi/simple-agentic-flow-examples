"""
tools.py
--------
Defines the tools the agent can use, in the JSON-schema format the
Claude API expects, plus the local Python functions that actually
run when the model decides to call a tool.

Three tools are included on purpose, to show three common patterns:
  1. calculator      - pure computation, no external data
  2. get_weather      - looks up data from a local dict (stand-in for a real API)
  3. web_search_mock  - returns canned results (stand-in for a real search API)
"""

TOOLS = [
    {
        "name": "calculator",
        "description": (
            "Evaluate a basic arithmetic expression, e.g. '23*47' or "
            "'(10+5)/3'. Supports + - * / ( ) and decimals."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Arithmetic expression to evaluate",
                }
            },
            "required": ["expression"],
        },
    },
    {
        "name": "get_weather",
        "description": (
            "Get the current weather for a given city. "
            "NOTE: this is a MOCK tool with fake demo data, not a real API."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "City name, e.g. 'Singapore'",
                }
            },
            "required": ["city"],
        },
    },
    {
        "name": "web_search_mock",
        "description": (
            "Search the web for a query. "
            "NOTE: this is a MOCK tool that returns canned demo results, "
            "not a real search engine."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"}
            },
            "required": ["query"],
        },
    },
]

_MOCK_WEATHER = {
    "singapore": {"condition": "Thunderstorms", "temp_c": 28},
    "new york": {"condition": "Sunny", "temp_c": 24},
    "london": {"condition": "Cloudy", "temp_c": 17},
    "tokyo": {"condition": "Clear", "temp_c": 26},
}


def execute_tool(name: str, tool_input: dict):
    """Dispatch a tool call to its local implementation and return a result.

    In a real project each of these would call a real API (requests.get(...)),
    a database, or another service. Here they're kept local/mocked so the
    whole demo runs with zero external dependencies besides the Claude API
    call itself.
    """
    if name == "calculator":
        expr = tool_input["expression"]
        allowed = set("0123456789+-*/(). ")
        if not set(expr) <= allowed:
            return {"error": "expression contains disallowed characters"}
        try:
            # eval with no builtins is safe for a restricted arithmetic charset
            return {"result": eval(expr, {"__builtins__": {}})}
        except Exception as e:
            return {"error": str(e)}

    if name == "get_weather":
        city = tool_input["city"].strip().lower()
        data = _MOCK_WEATHER.get(
            city, {"condition": "unknown (no mock data for this city)", "temp_c": None}
        )
        return data

    if name == "web_search_mock":
        query = tool_input["query"]
        return {
            "query": query,
            "results": [
                f"[Mock result 1] Overview article about '{query}'",
                f"[Mock result 2] Recent discussion thread on '{query}'",
            ],
            "note": "These are fake results for demo purposes only.",
        }

    return {"error": f"unknown tool '{name}'"}


if __name__ == "__main__":
    # Quick self-test you can run with: python3 tools.py
    print(execute_tool("calculator", {"expression": "23*47"}))
    print(execute_tool("get_weather", {"city": "Singapore"}))
    print(execute_tool("web_search_mock", {"query": "latest AI agent frameworks"}))
