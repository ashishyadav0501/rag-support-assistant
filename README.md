# Support RAG Assistant

A retrieval-augmented generation (RAG) chatbot that answers questions **only** from a
document set, cites the document it used, and says it does not know when the answer is
not in the documents. Built on a zero-cost stack (local embeddings + Groq free tier).

## How it works

```
Ingestion (run once)
  data/*.md -> chunk (800 chars, 120 overlap) -> embed locally -> ChromaDB

Question time
  question -> embed -> top-5 similar chunks -> LLM (answer only from context, cite titles)
           -> answer + sources
```

## Stack

| Part | Choice |
|------|--------|
| Embeddings | `all-MiniLM-L6-v2` via Chroma's default function (local, free) |
| Vector store | ChromaDB (persistent, local) |
| LLM | `openai/gpt-oss-120b` on Groq (OpenAI-compatible API, free tier) |
| API | FastAPI (`POST /ask`, `GET /health`) |
| UI | Streamlit chat |
| Evaluation | Custom harness: retrieval hit-rate@5, answer keyword check, latency |

## Knowledge base

Five original markdown documents for a fictional product (Nimbus Cloud, a project
management tool): getting started, billing and plans, tasks and workflows, security and
access, troubleshooting. They produce 10 chunks. Replace the files in `data/` with your
own `.md` or `.txt` files to use another knowledge base.

## Setup (Windows PowerShell)

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
notepad .env            # paste your free Groq key after GROQ_API_KEY=
python app\ingest.py    # builds the vector index
uvicorn app.main:app --reload --port 8000
```

In a second terminal (activate the venv again):

```
streamlit run frontend\streamlit_app.py
```

Get a free Groq key at https://console.groq.com/keys (no card needed).

## Evaluation

```
python eval\run_eval.py
```

15 questions over the 5 documents (one is deliberately unanswerable).

| Metric | Result |
|--------|--------|
| Retrieval hit-rate@5 | 100% (15/15) |
| Answer correctness, manually verified | 100% (15/15) |
| Automated keyword accuracy | 66.7% (see below) |
| Average latency | 4-6 s on the free tier (about 1 s when not rate-limited) |

The automated keyword score under-reports accuracy. Reading every failure showed the
answers were correct but did not match the expected text exactly: the model wrote "three"
instead of "3", used special Unicode spaces and hyphens (for example in "AES-256"), or
paraphrased ("you won't receive a refund" instead of "no refund"). The harness's text
cleanup is incomplete, so it does not catch all of these.

## Limitations

- **Tiny corpus.** With 10 chunks and top-5 retrieval, a 100% hit-rate@5 is almost
  guaranteed. It shows the pipeline works, not that the retriever is strong.
- The test questions were written by the same person who wrote the documents.
- Answer scoring is keyword matching, with no LLM-as-judge.
- The "Sources" line lists every retrieved document, not only those the answer used.
- No hybrid (keyword + vector) search and no reranking.

## Planned improvements

Real documentation as the corpus, 30-50 harder test questions, hybrid search, a stricter
retrieval metric (MRR), LLM-as-judge grading, showing only cited sources, and a free
public demo.

## Troubleshooting

- `pip install` fails building `chroma-hnswlib`: install Microsoft C++ Build Tools.
- `unexpected keyword argument 'proxies'`: keep `httpx==0.27.2` (pinned in requirements).
- `model_not_found` from Groq: the model may not be available to your account. List the
  models your key can use with a GET request to `https://api.groq.com/openai/v1/models`
  and set `GENERATION_MODEL` in `app/rag.py`.
- "Failed to send telemetry event" messages from Chroma are harmless.
