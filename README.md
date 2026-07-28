# RAGForge

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=flat&logo=langchain&logoColor=white)
![FAISS](https://img.shields.io/badge/Vector%20Search-FAISS-4285F4?style=flat)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

**A PDF question-answering system that doesn't fall apart the moment you ask it something other than "summarize this."**

RAGForge lets you drop in one or more PDFs and actually talk to them — ask questions, get a full summary, ask about one specific page, or just check what's currently loaded. Instead of routing every request through the same retrieval pipeline, it figures out *what kind* of question you're asking first, then sends it to the service built for that job.

![PDF Uploaded](assets/GIF1.gif)
![Question](assets/GIF2.gif)
---

## Table of Contents

- [Why This Exists](#why-this-exists)
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [How the Pipelines Actually Differ](#how-the-pipelines-actually-differ)
- [Engineering Notes](#engineering-notes)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Why This Exists

Every beginner RAG tutorial teaches you the same four-step pipeline: embed the document, retrieve some chunks, stuff them in a prompt, done. It works great in a demo and falls apart the second you want to add a second feature, because "summarize the whole document" and "answer this one question" are not the same problem — they just look similar from the outside.

Summarization doesn't care about retrieval at all; it needs to walk the *entire* document. A question about page 17 shouldn't be answered using chunks from page 3 just because they scored well on a similarity search. And "what documents do I have uploaded?" isn't a retrieval problem in the first place — it's a metadata lookup wearing a chatbot costume.

So instead of forcing all of that through one pipeline, RAGForge routes each request based on intent and hands it to a service built specifically for that job. It's a bit more code up front. It's a lot easier to extend six months later, which is really the whole point.

---

## Features

**Semantic Q&A** — Ask a natural-language question about your uploaded PDFs and get an answer grounded in the chunks that are actually relevant, not the whole document dumped into context.

**Full Document Summarization** — Long documents don't fit in a single context window, so summarization skips retrieval entirely and works page-by-page in batches (map), then folds those batch summaries into one coherent final summary (reduce).

**Page-Level Explanation** — "Explain page 17 of Computer Networks.pdf" sends the model *only* page 17. No neighboring context, no risk of the answer quietly borrowing facts from page 12.

**Metadata Queries** — "What's currently uploaded?" is answered directly from the document store, without invoking the LLM or the retriever at all.

**Multi-PDF Support** — Upload several documents at once. The FAISS index rebuilds automatically whenever the document set changes, so retrieval never runs against a stale index.

---

## Architecture

```
                   User Question
                         │
                         ▼
                  Intent Detection
                         │
      ┌──────────────────┼─────────────────────┐
      │                  │                     │
      ▼                  ▼                     ▼
 Question          Summary Request       Page Request
      │                  │                     │
      ▼                  ▼                     ▼
 Retriever          MapReduce Summary     Page Service
      │                  │                     │
      ▼                  ▼                     ▼
 Context           Batch Summaries       Single Page
      │                  │                     │
      └──────────────┬───┴─────────────────────┘
                      ▼
                  Groq LLM
                      ▼
                 Final Response
```

The intent router is the only thing that touches all three paths. Everything downstream of it is isolated — `retrieval.py` doesn't know `summarizer.py` exists, and neither of them knows about `page_service.py`. That isolation is intentional: it's what lets a new capability get bolted on without anyone needing to re-read the whole codebase first.

---

## Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | Streamlit | Fast to iterate on, no separate frontend build step |
| LLM | Groq — Llama 3.3 70B | Groq's inference speed makes multi-step routing feel instant instead of laggy |
| Embeddings | Ollama (`nomic-embed-text`) | Runs locally, no per-embedding API cost while iterating |
| Vector Store | FAISS | Local, dependency-light similarity search — no hosted vector DB needed for a single-user app |
| Orchestration | LangChain | Handles the chunking/loader/chain plumbing so the app code stays focused on routing logic |
| PDF Parsing | PyPDFLoader | Straightforward page-level extraction, which the page-explanation feature depends on directly |

---

## Project Structure

```
RAGForge
│
├── src/
│   ├── chatbot.py          # entry point — wires the router to the services
│   ├── intent.py           # classifies each incoming request
│   ├── query_processor.py  # shared preprocessing before a request hits a service
│   ├── retrieval.py        # embedding + FAISS similarity search
│   ├── summarizer.py       # map-reduce summarization pipeline
│   ├── page_service.py     # single-page extraction + explanation
│   ├── document_service.py # upload, delete, metadata, index rebuilds
│   └── config.py
│
├── UI/
├── tests/
├── data/
├── streamlit_app.py
└── requirements.txt
```

---

## Getting Started

**Prerequisites:** Python 3.10+, [Ollama](https://ollama.com) installed locally, and a Groq API key.

```bash
# clone it
git clone https://github.com/yourusername/RAGForge.git
cd RAGForge

# install dependencies
pip install -r requirements.txt

# pull the local embedding model
ollama pull nomic-embed-text
```

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_api_key_here
```

Then run it:

```bash
streamlit run streamlit_app.py
```

---

## How the Pipelines Actually Differ

It's easy to assume "summarize" is just "retrieve everything," but that's not how RAGForge treats it — and the distinction is worth spelling out.

**Retrieval (Q&A) pipeline:**
```
Question → Embed → FAISS similarity search → top-k chunks → prompt → Groq LLM
```
Only the chunks that matched get sent to the model. This keeps answers grounded and keeps token usage proportional to the question, not the document.

**Summarization pipeline:**
```
PDF → page loader → batch generator → map summaries → reduce summary → final summary
```
No embeddings, no similarity search. The document gets walked page-by-page in batches small enough to fit the context window, each batch gets summarized independently, and those summaries get folded together into one final pass. It's slower than retrieval by design — it's supposed to see everything.

Treating these as the same pipeline with different prompts was the first version of this project, and it produced summaries that quietly ignored half the document. Splitting them apart fixed that.

---

## Engineering Notes

A few things this project reinforced that I didn't fully appreciate until I hit them:

- **Retrieval and summarization are not variations of the same problem** — they need different data flows entirely, not just different prompts.
- **A router earns its keep fast.** The moment you have more than one type of request, funneling everything through one pipeline turns every new feature into a refactor of the old ones.
- **Better prompts can't fix bad retrieval.** If the wrong chunks get pulled, no amount of prompt tuning saves the answer — the fix has to happen upstream, at the retrieval step.
- **Isolating routing from business logic pays off immediately**, not just eventually. Debugging "why did this get classified as a summary request" is a lot easier when `intent.py` isn't tangled up with the summarization code itself.

---

## Roadmap

- [ ] Hybrid search (semantic + keyword retrieval)
- [ ] OCR support for scanned PDFs
- [ ] Citation generation with source page references
- [ ] Table extraction
- [ ] Image understanding
- [ ] Conversation memory across turns
- [ ] Multi-document comparison
- [ ] Metadata filtering at retrieval time
- [ ] Agentic workflows for multi-step document analysis

---

## Contributing

This started as a personal project, but issues and PRs are welcome — especially around the roadmap items above. If you're picking one up, opening an issue first is a good way to avoid duplicate work.

---

## License

MIT — see [LICENSE](LICENSE) for details.

---

Built by [Your Name]. Questions or feedback? Open an issue or find me on [LinkedIn](#).
