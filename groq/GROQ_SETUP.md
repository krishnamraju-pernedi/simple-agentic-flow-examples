# Groq free hosted API — setup checklist

Runs the same agent pattern with zero local resource usage — the model
runs on Groq's servers, you just need internet + a free key.

## TODO — get it running

- [ ] **1. Create a free Groq account** at https://console.groq.com
      (no credit card required).
- [ ] **2. Create an API key**: left sidebar -> API Keys -> Create API Key.
      Copy it immediately (it's only shown once), starts with `gsk_...`.
- [ ] **3. Set it as an environment variable:**
      ```bash
      export GROQ_API_KEY=gsk_your_key_here
      ```
- [ ] **4. Install the client library** (Groq uses the OpenAI SDK format):
      ```bash
      pip install openai
      ```
- [ ] **5. Run it:**
      ```bash
      python3 groq_agent.py
      ```

## Free tier notes (check console.groq.com for current limits)

Groq's free tier includes generous per-minute and per-day request limits
on open models like `llama-3.3-70b-versatile` and `llama-3.1-8b-instant` —
plenty for classroom demos and personal testing. If you hit a rate limit
mid-demo, switch `MODEL` in `groq_agent.py` to `llama-3.1-8b-instant`
(faster, lighter, separate limit bucket).

## Other free options, if you want to compare

- **OpenRouter** (https://openrouter.ai) — sign up, grab a key, look for
  models tagged `:free` (e.g. `meta-llama/llama-3.1-8b-instruct:free`).
  Same OpenAI-compatible format — you'd only need to change `base_url` to
  `https://openrouter.ai/api/v1` and the `MODEL` string.
- **Together AI** (https://together.ai) — small free credit on signup,
  also OpenAI-compatible.
- **Hugging Face Inference API** — free but rate-limited and slower;
  best for quick one-off tests rather than a live demo.

Swapping between any of these is just: change `base_url`, change `MODEL`,
change which env var you read the key from. The agent loop itself
(`groq_agent.py`'s `run_agent()`) doesn't change at all — that's the
benefit of them all speaking the OpenAI-compatible format.

## Comparing all three versions side by side

You now have three versions of the exact same agent:

| File | Where it runs | Cost | Setup effort |
|---|---|---|---|
| `agent.py` (earlier) | Anthropic API | Paid (small $) | API key only |
| `oss_agent.py` | Your machine (Ollama) | Free | Install + download model |
| `groq_agent.py` | Groq's servers | Free | API key only |

Running the same prompt through all three and comparing tool-call
accuracy and response quality is a genuinely useful classroom exercise —
it makes "model capability" concrete instead of abstract.

## Troubleshooting

- **`GROQ_API_KEY is not set`** — the export didn't persist in your shell;
  re-run it or add it to your shell profile.
- **`AuthenticationError`** — key copied wrong, or regenerated since —
  create a fresh one in the console.
- **`RateLimitError`** — you've hit the free-tier cap; wait a bit or
  switch to `llama-3.1-8b-instant`.
