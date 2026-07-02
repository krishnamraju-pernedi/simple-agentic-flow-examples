# Support-triage agent demo — setup & TODO checklist

A more realistic agent example: an AI customer-support agent for a
fictional store, "Northwind Gadgets", that triages tickets by looking up
orders, checking a refund-eligibility rule, issuing refunds within a
guardrail, or escalating to a human when it shouldn't decide alone.

## Files in this project

| File | Purpose |
|---|---|
| `data.py` | Mock "database": orders + a knowledge base of help articles |
| `tools.py` | 5 tools (lookup, search, eligibility check, refund, escalate) + a real guardrail |
| `agent.py` | The agent loop, system prompt, and 3 sample tickets that take 3 different paths |
| `requirements.txt` | Python dependency (`anthropic` SDK) |
| `.env.example` | Template for your API key |
| `sample_demo_output.txt` | What a full run looks like, with notes on why each path differs |

## TODO — get it running

- [ ] **1. Install Python 3.9+** (`python3 --version` to check).
- [ ] **2. Get an Anthropic API key** at https://console.anthropic.com/
- [ ] **3. Create a virtual environment**:
      ```bash
      python3 -m venv venv
      source venv/bin/activate      # Windows: venv\Scripts\activate
      ```
- [ ] **4. Install dependencies**: `pip install -r requirements.txt`
- [ ] **5. Set your API key**:
      ```bash
      cp .env.example .env
      # edit .env, paste your real key
      export $(cat .env | xargs)
      ```
- [ ] **6. Run the demo**: `python3 agent.py`
      It processes 3 sample tickets in a row — compare the output to
      `sample_demo_output.txt` to see if the agent took the same paths.
- [ ] **7. (Optional) Add a 4th ticket** to `SAMPLE_TICKETS` in `agent.py`
      that's deliberately tricky, e.g. an order ID that doesn't exist, or
      a customer asking for a refund AND a password reset in one message.
      Watch which tools the agent reaches for.
- [ ] **8. (Optional) Break the guardrail on purpose** — temporarily set
      `AUTO_REFUND_MAX_USD = 2000` in `tools.py`, rerun the $850 laptop
      ticket, and see the agent auto-resolve it instead of escalating.
      This is a good discussion point: guardrails belong in code, not
      just in the prompt.
- [ ] **9. (Optional) Swap the mock data for something real** — point
      `lookup_order` at a real database or REST API. The agent loop in
      `agent.py` doesn't need to change at all.

## Suggested classroom flow (~20-30 min)

1. **Show the diagram** of the generic agent loop (model decides tool vs.
   answer, tool runs, result feeds back, repeat).
2. **Walk through `tools.py`** — emphasize that each tool is small and
   single-purpose, and that `check_refund_eligibility` is a hard business
   rule in code, not something the model is trusted to compute itself.
3. **Run `agent.py` live** and let students watch the three tickets take
   three different paths through the *same* tools and *same* prompt.
4. **Pause on ticket 3** (the $850 laptop) — ask students to predict what
   happens before revealing the escalation. This is the moment that best
   shows "agentic" behavior: the model routes around a blocked action
   instead of forcing it or hallucinating a refund.
5. **Live-edit challenge**: have a student suggest a 4th ticket, add it,
   and predict the tool sequence before running it.

## What makes this "agentic" (vs. a normal script)

A traditional script would need an `if/elif` for every ticket type you
can imagine. Here, the *branching logic itself* is inferred by the model
at run time from the ticket text — the Python code only defines what
tools exist and what they're allowed to do (including refusing to do
the $850 refund). That split — model decides "what to do next", code
enforces "what's actually allowed" — is the core pattern behind most
production agents.

## Troubleshooting

- **`ANTHROPIC_API_KEY is not set`** — you skipped step 5.
- **`ModuleNotFoundError: No module named 'anthropic'`** — skipped step 4,
  or not inside the venv (`source venv/bin/activate`).
- **Agent tries to refund the $850 laptop anyway** — check `tools.py`;
  `issue_refund` should still reject anything over `AUTO_REFUND_MAX_USD`
  regardless of what the model asks for. The guardrail lives in code on
  purpose, so it holds even if the prompt/model gets it wrong.
