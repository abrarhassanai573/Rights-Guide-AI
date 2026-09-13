# RightsGuide AI — Legal Rights Assistant for Pakistan

A RAG-powered chatbot that helps everyday citizens in Pakistan understand
their basic legal rights (tenant, consumer, labor, family, and criminal
procedure law) in English, Urdu, or Roman Urdu — grounded in real
Pakistani legal documents, with source citations.

## Features

- Multilingual Q&A (English / Urdu / Roman Urdu)
- RAG retrieval over 9 Pakistani legal documents (1189 chunks)
- Gemini (primary) + Groq (fallback) LLM answers
- Upload your own PDF to ask document-specific questions
- Professional ChatGPT-style chat interface with saved chat history
- 100% free-tier tools — no paid services required

## Tech Stack

- **LLM:** Google Gemini API, Groq API (fallback)
- **RAG:** SentenceTransformers (`all-MiniLM-L6-v2`) + NumPy cosine similarity
- **UI:** Streamlit
- **Storage:** SQLite (per-session chat history)

## Setup (Local)

```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# then edit .streamlit/secrets.toml and add your API keys
streamlit run app.py
```

## Disclaimer

RightsGuide AI provides general legal information for informational
purposes only. It is not a substitute for professional legal advice.
