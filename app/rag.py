"""
FREE VERSION: uses Groq's free API (OpenAI-compatible) for answer generation,
and the local embedding model for retrieval — no OpenAI billing required.
"""

import os
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

CHROMA_DIR = Path(__file__).parent.parent / "chroma_db"
COLLECTION_NAME = "support_docs"
TOP_K = 5
GENERATION_MODEL = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """You are a support assistant that answers questions using ONLY the provided context.

Rules:
- Answer only using information found in the context below. Do not use outside knowledge.
- If the context does not contain enough information to answer, say exactly: "I don't have enough information to answer that."
- When you answer, cite the source document title(s) you used in square brackets, e.g. [Billing And Plans].
- Be concise and direct. Do not pad the answer with filler."""


class RAGPipeline:
    def __init__(self):
        groq_api_key = os.environ.get("GROQ_API_KEY")
        if not groq_api_key:
            raise RuntimeError("GROQ_API_KEY is not set. Add it to your .env file (see README).")

        self.client = OpenAI(api_key=groq_api_key, base_url="https://api.groq.com/openai/v1")
        self.embed_fn = embedding_functions.DefaultEmbeddingFunction()

        chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        try:
            self.collection = chroma_client.get_collection(name=COLLECTION_NAME, embedding_function=self.embed_fn)
        except Exception as e:
            raise RuntimeError(
                "Vector store not found or empty. Run `python app/ingest.py` first."
            ) from e

    def retrieve(self, question: str, top_k: int = TOP_K) -> list[dict]:
        results = self.collection.query(query_texts=[question], n_results=top_k)
        retrieved = []
        for doc, meta, dist in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):
            retrieved.append({"text": doc, "source": meta["source"], "title": meta["title"], "distance": dist})
        return retrieved

    def generate_answer(self, question: str, retrieved_chunks: list[dict]) -> str:
        context = "\n\n---\n\n".join(
            f"[{c['title']}]\n{c['text']}" for c in retrieved_chunks
        )
        user_prompt = f"Context:\n{context}\n\nQuestion: {question}"

        response = self.client.chat.completions.create(
            model=GENERATION_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.1,
        )
        return response.choices[0].message.content

    def ask(self, question: str, top_k: int = TOP_K) -> dict:
        retrieved_chunks = self.retrieve(question, top_k=top_k)
        answer = self.generate_answer(question, retrieved_chunks)
        sources = sorted({c["title"] for c in retrieved_chunks})
        return {
            "answer": answer,
            "sources": sources,
            "retrieved_chunks": retrieved_chunks,
        }