# Local open-source agent — setup checklist (8GB RAM friendly)

Runs the exact same agent pattern as `agent.py`, but on a small open-source
model on your own machine via Ollama. No API key. No internet call at
inference time (only to download the model once).

## TODO — get it running

- [ ] **1. Install Ollama** — https://ollama.com/download (macOS/Windows/Linux).
      This is the piece that runs the model locally and exposes a local API.
- [ ] **2. Pull a small, tool-capable model:**
      ```bash
      ollama pull llama3.2:3b
      ```
      ~2GB download. Chosen specifically because (a) it fits comfortably on
      8GB RAM, and (b) it supports tool/function calling — a lot of small
      models don't, and the agent loop won't work without that.
- [ ] **3. Install the Python client:**
      ```bash
      pip install ollama
      ```
- [ ] **4. Sanity-check Ollama is running:**
      ```bash
      ollama list        # should show llama3.2:3b
      ```
- [ ] **5. Run the demo:**
      ```bash
      python3 oss_agent.py
      ```

## RAM guidance for an 8GB machine

| Model | Approx RAM while running | Tool calling? | Notes |
|---|---|---|---|
| `llama3.2:3b` | ~2-3GB | Yes | **Recommended default** for 8GB total RAM |
| `qwen2.5:3b-instruct` | ~2-3GB | Yes | Good alternative, slightly different style |
| `qwen2.5:7b-instruct` | ~4.5-5GB | Yes | Better quality, but tight — close everything else first |
| `llama3.1:8b` | ~4.7-5GB | Yes | Same tightness caveat as above |

Rule of thumb: leave at least 2-3GB free for your OS + browser + editor.
On an 8GB machine, stick to the 3B-class models unless you close everything
else first.

## Set expectations before you demo this to students

Be upfront that **small local models are noticeably less reliable at tool
calling than Claude.** Things you may see that you won't with the Claude
version:
- Calling a tool with slightly malformed arguments
- Answering directly instead of using a tool when it should have
- Occasionally calling a tool it doesn't need

This is actually a good teaching moment on its own: it's a concrete,
visible illustration of why model capability matters for agentic
reliability, not just for "smarter answers." Consider running the SAME
prompt through both `agent.py` (Claude) and `oss_agent.py` (local model)
side by side and comparing tool-call accuracy.

## Troubleshooting

- **`ConnectionError` / can't reach Ollama** — make sure the Ollama app/service
  is actually running in the background (it usually starts automatically
  after install; on Linux you may need `ollama serve` in a separate terminal).
- **Model never calls tools, just talks** — try rephrasing the prompt to be
  more explicit ("use the calculator tool to compute..."), or try
  `qwen2.5:7b-instruct` if you have the RAM — smaller models are more prompt-sensitive.
- **Machine feels sluggish while it's running** — that's expected on 8GB;
  close other heavy apps, or switch back to the Claude API version for a
  smoother class demo and use this one just to show "what running locally
  looks like."
