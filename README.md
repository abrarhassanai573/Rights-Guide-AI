# RightsGuide AI

**Clear legal guidance grounded in Pakistan-specific legal sources. Ask a legal question in English, Urdu or Roman Urdu and get an answer built from real law documents, with the sources shown.**

**Live app:** https://rights-guide-ai-h5u2gfckyl2st8uxqepos6.streamlit.app/
**Code:** https://github.com/abrarhassanai573/Rights-Guide-AI

> RightsGuide AI gives general legal information for informational purposes only. It is not a substitute for professional legal advice.

## About the project

Legal information in Pakistan is hard for ordinary people to find, and harder still to understand. RightsGuide AI answers everyday legal questions (tenant and landlord rights, legal notices, criminal and civil rights, consumer and labor issues) in plain language, using only the legal documents loaded into its knowledge base. If the documents do not contain the answer, the app says so instead of guessing.

This was a **six-member hackathon project**. Each member owned a separate part of the work, such as collecting the legal documents, building the retrieval pipeline, connecting the language models, designing the interface, testing and documentation, and presenting. See [Team and my role](#team-and-my-role) below.

## Features

- **Legal Chat:** ask a question and get an answer grounded in the legal documents, with a list of the sources used. Quick-start topics cover tenant and landlord rights, legal notices, and criminal and civil rights.
- **Three answer languages:** English, Roman Urdu and Urdu script, chosen in the sidebar.
- **Sources shown for every answer:** the retrieved passages and their documents appear under each answer, so it can be checked against the source.
- **Grounded answers only:** the app answers from the retrieved legal context. When the knowledge base has no relevant material, it says so.
- **Ask Your PDF:** upload your own text-based PDFs, such as a rent agreement, and ask questions about them. Your files are processed in memory for the session and are never added to the main legal database.
- **Chat history:** start a new chat or return to recent conversations from the sidebar.
- **Provider fallback:** answers use Gemini, with Groq as a fallback if the first provider fails.

## How it works

1. **Collect and clean:** official legal documents are cleaned and split into small chunks.
2. **Embed:** each chunk is converted into a vector with the `all-MiniLM-L6-v2` sentence embedding model.
3. **Retrieve:** a question is embedded the same way and compared with every chunk using cosine similarity. Results are ranked with awareness of jurisdiction (Punjab, Sindh, KPK and Federal law).
4. **Answer:** the best passages are passed to Gemini (or Groq as the fallback) with instructions to answer only from that context and to cite the sources.
5. **Show sources:** the answer is displayed with the documents it came from.

**Knowledge base:** 9 official legal documents split into 1,189 searchable chunks, covering tenant, consumer, labor, family and criminal procedure law across Punjab, Sindh, KPK and Federal jurisdictions.

## Project structure

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit interface: Legal Chat and Ask Your PDF tabs. |
| `clean_text.py` | Cleans text extracted from the legal documents. |
| `chunk_documents.py` | Splits documents into chunks. |
| `build_embeddings.py` | Builds the embeddings for all chunks. |
| `retrieval.py`, `search_laws.py` | Finds the most relevant legal passages for a question. |
| `llm_response.py` | Calls Gemini and Groq and builds the grounded answer. |
| `user_documents.py` | Handles private PDF uploads for Ask Your PDF. |
| `chat_storage.py` | Stores chat history. |
| `chunks.json`, `metadata.json`, `embeddings.npy` | The prepared knowledge base: chunks, their metadata and their vectors. |
| `test_*.py` | Tests for retrieval, the language model calls, PDF handling and user documents. |

## Run it locally

The repository already includes the prepared chunks and embeddings, so the app runs without rebuilding the knowledge base.

1. Clone the repository and install the requirements:

```bash
git clone https://github.com/abrarhassanai573/Rights-Guide-AI.git
cd Rights-Guide-AI
pip install -r requirements.txt
```

2. Add your API keys in `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-gemini-key"
GROQ_API_KEY = "your-groq-key"
```

3. Start the app:

```bash
streamlit run app.py
```

On Streamlit Community Cloud, add the same keys under **App settings > Secrets**. Never commit API keys to GitHub.

## Team and my role

RightsGuide AI was built by a team of six at a hackathon. Every member took one part of the project: collecting the legal documents, the retrieval pipeline, the language model integration, the interface, testing and documentation, and the presentation.

**My part was deployment.** I collected the team's code in one place, reviewed and tested it, pushed it to this GitHub repository, and deployed the app on Streamlit Community Cloud with the API keys stored in Streamlit Secrets. Because I pushed the code, GitHub lists me as the only contributor, but the work behind the project belongs to the whole team.

## Limitations

- The knowledge base holds 9 documents. Questions outside them, such as a general "what is the difference between a criminal and a civil case?", may be answered with "not enough information" instead of an answer.
- Answers about a legal notice reflect only the provisions in the loaded documents. A deadline in one law does not apply to every kind of notice.
- Ask Your PDF works with text-based PDFs only, not scanned images.
- Private uploads and chat history are kept for the session. The free Streamlit and AI provider tiers also have usage limits.
- This is an informational tool. Always confirm important legal matters with a licensed lawyer.
