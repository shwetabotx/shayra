# AI Event Coordination Assistant

A small AI-powered assistant for student/community event organizers, built
around three real coordination tasks:

1. **Sponsorship Pitch Generator** — drafts a tailored sponsor outreach email
2. **Event FAQ Agent** — answers attendee questions, grounded only in the
   real event details you give it (a lightweight retrieval-augmented
   generation / RAG pattern)
3. **Day-of Schedule Generator** — converts a rough list of segments into a
   structured, time-boxed run-of-show

Inspired directly by coordinating **Shayrana Shaam 2.0** for the Rotaract
Club of Indus University — this automates the parts of that process
(sponsor emails, attendee FAQs, run-of-show planning) that took the most
manual time.

## Setup (5 minutes)

```bash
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

**Don't have an OpenAI key / prefer Claude?** Swap the `OpenAI` client for
Anthropic's — only `call_llm()` changes:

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

## Why it's built this way (for the interview)

- **Separate system prompts per tool, not one generic prompt.** Each tool
  has a distinct role, explicit constraints, and a required output format
  — this is the actual skill of prompt engineering, not just calling an
  API.
- **The FAQ Agent is grounded, not free-floating.** It's told explicitly to
  answer *only* from the provided context and to admit when it doesn't
  know — this is the core idea behind RAG (retrieval-augmented
  generation) and matters a lot for reducing hallucination in production
  use cases.
- **The sidebar is a simple agent router.** In a larger system, a real AI
  agent decides *which tool to call* based on user intent (e.g. "draft a
  sponsor email" → pitch tool, "when does it start" → FAQ tool). Here it's
  manual for simplicity, but the pattern is the same — and it's an easy,
  honest thing to say you'd extend next (e.g. route automatically using
  an LLM function-calling / intent classification step).
- **One shared `call_llm()` helper.** Keeps the model call, temperature,
  and error handling in one place — mirrors how you'd structure this in a
  real codebase so it's easy to add retries, logging, or swap providers.

## Possible next steps 

- Automatic tool routing via LLM function-calling instead of a manual sidebar
- Persist event context in a small database instead of re-pasting it
- Add streaming responses for a snappier feel
- Swap the FAQ tool's context box for real document upload (event PDF,
  WhatsApp group rules, etc.)
