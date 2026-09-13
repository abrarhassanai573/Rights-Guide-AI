"""
Phase 3 — LLM Integration for RightsGuide AI

Connects Phase 2's retrieval.py (legal knowledge base) to Gemini (primary)
and Groq (fallback) to generate simplified, source-grounded legal answers.

Usage:
    from llm_response import get_legal_answer

    result = get_legal_answer(
        "My landlord is trying to evict me. What are my rights?",
        language="roman_urdu"
    )

    print(result["answer"])
    print(result["sources"])
    print(result["provider_used"])
"""

import os
from retrieval import retrieve

# --------------------------------------------------
# API Client Setup (keys are never hardcoded here)
#
# Key lookup order:
#   1. Streamlit Secrets (used automatically on Streamlit
#      Community Cloud, and also works locally if you have
#      a .streamlit/secrets.toml file)
#   2. Environment variables (.env locally, Colab Secrets
#      in Google Colab)
# --------------------------------------------------

def get_api_key(name):
    """Look up an API key from Streamlit Secrets first, then
    fall back to a plain environment variable. Works the same
    way whether running locally, in Colab, or deployed."""

    try:
        import streamlit as st
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        # Not running inside Streamlit, or no secrets.toml —
        # fall back to environment variables below.
        pass

    return os.environ.get(name)


GEMINI_API_KEY = get_api_key("GEMINI_API_KEY")
GROQ_API_KEY = get_api_key("GROQ_API_KEY")

GEMINI_MODEL = "gemini-2.0-flash"
GROQ_MODEL = "llama-3.3-70b-versatile"

DEFAULT_TOP_K = 5


# --------------------------------------------------
# Language instructions
# --------------------------------------------------

LANGUAGE_INSTRUCTIONS = {
    "english": "Answer in clear, simple English.",
    "urdu": "Answer in simple, easy-to-read Urdu script (اردو).",
    "roman_urdu": "Answer in Roman Urdu (Urdu written in English letters), "
                  "in a simple, conversational tone.",
}


# --------------------------------------------------
# Build context from retrieved chunks
# --------------------------------------------------

def build_context(results):
    """
    Turn retrieval.py results into a labeled context block
    the LLM can cite from directly.
    """
    context_parts = []

    for i, result in enumerate(results, start=1):
        if result["page_start"] == result["page_end"]:
            page_info = f'Page {result["page_start"]}'
        else:
            page_info = f'Pages {result["page_start"]}-{result["page_end"]}'

        source = f'{result["law_name"]} ({result["jurisdiction"]}, {result["year"]}), {page_info}'

        context_parts.append(
            f"[Source {i}: {source}]\n{result['text']}"
        )

    return "\n\n".join(context_parts)


# --------------------------------------------------
# Build the final prompt
# --------------------------------------------------

def build_prompt(question, context, language):
    language_instruction = LANGUAGE_INSTRUCTIONS.get(
        language, LANGUAGE_INSTRUCTIONS["roman_urdu"]
    )

    prompt = f"""You are RightsGuide AI, a legal-rights assistant for citizens of Pakistan.

Answer the user's question using ONLY the legal context provided below.
Do not use outside knowledge. Do not invent laws, sections, or facts.

Rules:
1. {language_instruction}
2. Keep the answer simple and easy to understand for a non-lawyer.
3. If the context does not contain enough information to answer confidently,
   say so clearly instead of guessing.
4. At the end, list which sources (by law name) you used.
5. Add one short line reminding the user this is general legal information,
   not a substitute for a licensed lawyer.

Legal Context:
{context}

User's Question:
{question}

Answer:"""

    return prompt


# --------------------------------------------------
# Gemini call
# --------------------------------------------------

def call_gemini(prompt):
    from google import genai

    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY not set in environment.")

    client = genai.Client(api_key=GEMINI_API_KEY)

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )

    return response.text


# --------------------------------------------------
# Groq call (fallback)
# --------------------------------------------------

def call_groq(prompt):
    from groq import Groq

    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY not set in environment.")

    client = Groq(api_key=GROQ_API_KEY)

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )

    return response.choices[0].message.content


# --------------------------------------------------
# Main function — used by Phase 4 / Phase 5
# --------------------------------------------------

def get_legal_answer(question, language="roman_urdu", top_k=DEFAULT_TOP_K):
    """
    Full Phase 3 pipeline:
    1. Retrieve relevant legal chunks (Phase 2)
    2. Build a grounded prompt
    3. Try Gemini, fall back to Groq if it fails
    4. Return answer + structured sources

    Returns:
        {
            "answer": str,
            "sources": [ {law_name, jurisdiction, year, page_start, page_end}, ... ],
            "provider_used": "gemini" | "groq",
            "question": str
        }
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be a non-empty string.")

    results = retrieve(question, top_k=top_k)

    if not results:
        return {
            "answer": "Maaf kijiye, is sawal ke liye koi relevant legal "
                      "information knowledge base mein nahi mili.",
            "sources": [],
            "provider_used": None,
            "question": question,
        }

    context = build_context(results)
    prompt = build_prompt(question, context, language)

    answer = None
    provider_used = None

    try:
        answer = call_gemini(prompt)
        provider_used = "gemini"
    except Exception as gemini_error:
        try:
            answer = call_groq(prompt)
            provider_used = "groq"
        except Exception as groq_error:
            raise RuntimeError(
                f"Both providers failed.\n"
                f"Gemini error: {gemini_error}\n"
                f"Groq error: {groq_error}"
            )

    sources = [
        {
            "law_name": r["law_name"],
            "jurisdiction": r["jurisdiction"],
            "year": r["year"],
            "page_start": r["page_start"],
            "page_end": r["page_end"],
            "score": r["score"],
        }
        for r in results
    ]

    return {
        "answer": answer,
        "sources": sources,
        "provider_used": provider_used,
        "question": question,
    }
