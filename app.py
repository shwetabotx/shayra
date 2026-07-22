"""
AI Event Coordination Assistant
---------------------------------
A small AI agent that helps student/community event organizers with three
real coordination tasks:

  1. Sponsorship Pitch Generator  -> drafts a tailored outreach email
  2. Event FAQ Agent              -> answers attendee questions, grounded
                                      in the event's actual details (a
                                      lightweight retrieval-augmented
                                      generation pattern)
  3. Day-of Schedule Generator    -> turns rough event info into a
                                      structured run-of-show / checklist

Each tool uses a distinct, carefully engineered prompt (role, constraints,
output format, few-shot hints) instead of one generic "ask the AI" box.
The sidebar acts as a simple router, the way a larger AI agent would pick
which "tool" to call based on user intent.

Run:
    pip install -r requirements.txt
    streamlit run app.py

You'll need a free Groq API key (console.groq.com/keys). This uses the
`openai` Python package purely as a generic OpenAI-compatible HTTP client,
pointed at Groq's servers via base_url below - it never talks to OpenAI.
(Swap in Anthropic's client instead - see README.md for the 5-line change.)
"""

import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI as OpenAICompatibleClient

load_dotenv()  # reads .env in the project folder and loads it into os.environ

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

st.set_page_config(page_title="AI Event Coordination Assistant", page_icon="🎤", layout="centered")

api_key = os.environ.get("GROQ_API_KEY") or st.sidebar.text_input(
    "Groq API Key", type="password", help="Free key from console.groq.com/keys. Stored only for this session."
)

# Groq exposes an OpenAI-compatible endpoint, so we reuse the OpenAI client
# and just point it at Groq's base_url instead of OpenAI's servers.
client = OpenAICompatibleClient(api_key=api_key, base_url="https://api.groq.com/openai/v1") if api_key else None

MODEL = "llama-3.3-70b-versatile"  # free on Groq, strong quality/speed tradeoff


def call_llm(system_prompt: str, user_prompt: str, temperature: float = 0.6) -> str:
    """Single shared helper so every tool goes through one consistent,
    logged call path — makes it easy to add caching, retries, or swap
    providers in one place later."""
    if client is None:
        return "⚠️ Add your Groq API key in the sidebar to run this."
    response = client.chat.completions.create(
        model=MODEL,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

st.title("🎤 AI Event Coordination Assistant")
st.caption("Built for student/community event organizers — sponsorships, attendee FAQs, and run-of-show planning, powered by prompt-engineered AI tools.")

tool = st.sidebar.radio(
    "Choose a tool",
    ["Sponsorship Pitch Generator", "Event FAQ Agent", "Day-of Schedule Generator"],
)

# ---------------------------------------------------------------------------
# TOOL 1: Sponsorship Pitch Generator
# ---------------------------------------------------------------------------

if tool == "Sponsorship Pitch Generator":
    st.header("💌 Sponsorship Pitch Generator")
    st.write("Generates a tailored sponsor outreach email — the kind you'd actually send, not generic fluff.")

    col1, col2 = st.columns(2)
    with col1:
        event_name = st.text_input("Event name", "Shayrana Shaam 2.0")
        event_type = st.text_input("Event type", "Musical & poetry evening")
        audience_size = st.text_input("Expected audience", "300+ college students")
    with col2:
        sponsor_name = st.text_input("Sponsor / company name", "")
        sponsor_type = st.selectbox("Sponsor category", ["Cafe/Restaurant", "Ed-tech", "Local business", "Clothing/Lifestyle brand", "Other"])
        ask = st.text_input("What you're asking for", "₹10,000 or in-kind vouchers, in exchange for stage branding + social shoutouts")

    if st.button("Generate Pitch", type="primary"):
        system_prompt = (
            "You are an experienced student event coordinator writing sponsorship "
            "outreach emails. Your emails are warm but concise, lead with what's in "
            "it for the sponsor (visibility, audience access), state a clear specific "
            "ask, and end with an easy next step (a call or reply). Never sound "
            "generic or templated — reference the specific event details given. "
            "Keep it under 180 words. Output only the email, with a subject line."
        )
        user_prompt = f"""
Event: {event_name} ({event_type})
Expected audience: {audience_size}
Sponsor: {sponsor_name or 'a local business'} ({sponsor_type})
What we're asking for: {ask}

Write the sponsorship pitch email.
"""
        with st.spinner("Drafting pitch..."):
            result = call_llm(system_prompt, user_prompt)
        st.markdown("### Draft")
        st.write(result)

# ---------------------------------------------------------------------------
# TOOL 2: Event FAQ Agent (grounded / mini-RAG)
# ---------------------------------------------------------------------------

elif tool == "Event FAQ Agent":
    st.header("🤖 Event FAQ Agent")
    st.write(
        "Paste your real event details once — the agent answers attendee questions "
        "**grounded only in that context**, and says so honestly when it doesn't know."
    )

    default_context = """Event: Shayrana Shaam 2.0
Date: Saturday, 15th, 6:00 PM onwards
Venue: Indus University Auditorium
Entry: Free, registration required via QR code at the gate
Lineup: Open-mic poetry (first hour), followed by a live acoustic musical set
Organizer: Rotaract Club of Indus University
Contact: rotaract.indus@example.com
Notes: Outside food not allowed. Limited seating (first-come basis). Parking available in Block C."""

    context = st.text_area("Event context (this is what the agent is allowed to answer from)", default_context, height=200)
    question = st.text_input("Attendee question", "Can I bring my own snacks?")

    if st.button("Get Answer", type="primary"):
        system_prompt = (
            "You are an FAQ assistant for a live event. Answer ONLY using facts "
            "present in the provided event context. If the answer isn't in the "
            "context, say clearly that you don't have that information and suggest "
            "contacting the organizer — never invent details. Keep answers short, "
            "friendly, and direct."
        )
        user_prompt = f"""EVENT CONTEXT:
{context}

ATTENDEE QUESTION: {question}

Answer the question using only the context above."""
        with st.spinner("Thinking..."):
            result = call_llm(system_prompt, user_prompt, temperature=0.2)
        st.markdown("### Answer")
        st.write(result)

# ---------------------------------------------------------------------------
# TOOL 3: Day-of Schedule Generator
# ---------------------------------------------------------------------------

else:
    st.header("🗓️ Day-of Schedule Generator")
    st.write("Turns rough event info into a structured run-of-show your volunteer team can follow.")

    event_name = st.text_input("Event name", "Shayrana Shaam 2.0")
    start_time = st.text_input("Start time", "6:00 PM")
    end_time = st.text_input("End time", "9:30 PM")
    segments = st.text_area(
        "Rough list of segments/activities (any order, any format)",
        "Registration & seating\nWelcome speech\nOpen mic poetry\nShort break\nMusical performance\nVote of thanks",
    )
    team_size = st.text_input("Volunteer team size", "8")

    if st.button("Generate Schedule", type="primary"):
        system_prompt = (
            "You are an experienced event operations coordinator. Convert a rough "
            "list of segments into a precise, time-boxed run-of-show table with "
            "columns: Time | Segment | Owner/Volunteer Role | Notes. Distribute the "
            "volunteer team sensibly across roles (registration, stage, sound, "
            "ushering, etc). Include buffer time between segments. Output as a "
            "markdown table only, no extra commentary."
        )
        user_prompt = f"""
Event: {event_name}
Start: {start_time}  End: {end_time}
Segments (unordered): {segments}
Volunteer team size: {team_size}

Generate the run-of-show.
"""
        with st.spinner("Building schedule..."):
            result = call_llm(system_prompt, user_prompt, temperature=0.4)
        st.markdown("### Run-of-Show")
        st.write(result)

st.sidebar.divider()
st.sidebar.caption("Each tool uses its own system prompt (role + constraints + output format) rather than one generic prompt — this is the core prompt-engineering pattern behind the app.")