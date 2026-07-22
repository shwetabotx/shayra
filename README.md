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





## Possible next steps 

- Automatic tool routing via LLM function-calling instead of a manual sidebar
- Persist event context in a small database instead of re-pasting it
- Add streaming responses for a snappier feel
- Swap the FAQ tool's context box for real document upload (event PDF,
  WhatsApp group rules, etc.)
