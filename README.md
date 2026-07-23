# 🎤 AI Event Coordination Assistant

An AI-powered assistant that automates the repetitive parts of running a
student or community event — sponsorship outreach, attendee FAQs, and
run-of-show planning — using well-structured, purpose-built prompts rather
than one generic chatbot box.

Built after coordinating **Shayrana Shaam 2.0**, a musical & poetry evening
for the Rotaract Club of Indus University, and automating the exact tasks
that ate up the most manual time during that process.

## Features

- **💌 Sponsorship Pitch Generator** — turns event details + a sponsor
  category into a tailored outreach email, ready to send.
- **🤖 Event FAQ Agent** — answers attendee questions grounded *only* in
  the real event details provided, and openly says "I don't know" instead
  of guessing (a lightweight retrieval-augmented generation pattern).
- **🗓️ Day-of Schedule Generator** — converts a rough list of activities
  into a structured, time-boxed run-of-show table, with volunteer roles
  assigned.

## How it works

Each tool has its **own system prompt** — a distinct role, explicit
constraints, and a required output format — instead of one shared "ask
the AI anything" prompt. This is the core practice of prompt engineering:
the same underlying model behaves very differently depending on how it's
instructed.

The sidebar acts as a simple router between tools, similar in spirit to
how a larger AI agent decides which capability to invoke based on user
intent — here done manually for simplicity, with automatic intent-based
routing (via LLM function-calling) as a natural next step.

All model calls go through one shared `call_llm()` helper, keeping the
provider, model choice, and error handling centralized — making it
straightforward to swap providers, add retries, or add logging later.

## Tech stack

- [Streamlit](https://streamlit.io/) — UI
- [Groq](https://groq.com/) — fast, free-tier LLM inference (Llama 3.3 70B),
  accessed via an OpenAI-compatible API
- Python, `python-dotenv` for local config

## Setup

```bash
git clone https://github.com/<your-username>/ai-event-assistant.git
cd ai-event-assistant
pip install -r requirements.txt
```

Create a free API key at https://console.groq.com/keys (no card required),
then create a file named `.env` in this folder (a template is in
`.env.example`) with:

```
GROQ_API_KEY=your_key_here
```

The app loads this automatically — you never need to paste the key into
the browser. `.env` is already in `.gitignore`, so it will never be
committed or made public even if you push this repo to GitHub.

```bash
streamlit run app.py
```

## Using a different provider

The app talks to Groq through an OpenAI-compatible client, so swapping
providers is a small change. To use OpenAI or Anthropic instead, update
the client setup in `app.py`:

```python
from anthropic import Anthropic
client = Anthropic(api_key=api_key)

def call_llm(system_prompt, user_prompt, temperature=0.6):
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=600,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return response.content[0].text
```

## Roadmap

- [ ] Automatic tool routing via LLM function-calling, replacing the manual sidebar
- [ ] Persist event context so it doesn't need to be re-entered each session
- [ ] Streaming responses
- [ ] Real document upload for the FAQ tool (event PDF, WhatsApp announcements, etc.), moving toward full RAG with chunking and retrieval

## License

MIT
