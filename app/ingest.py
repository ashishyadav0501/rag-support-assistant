"""
FREE VERSION: uses Chroma's built-in local embedding model (downloads once,
runs on your own machine, no API key or cost) instead of OpenAI embeddings.
"""

import os
import glob
import hashlib
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv

load_dotenv()

DATA_DIR = Path(__file__).parent.parent / "data"
CHROMA_DIR = Path(__file__).parent.parent / "chroma_db"
COLLECTION_NAME = "support_docs"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 120


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks = []
    current = ""

    for para in paragraphs:
        if len(current) + len(para) + 2 <= chunk_size:
            current = f"{current}\n\n{para}" if current else para
        else:
            if current:
                chunks.append(current)
            if len(para) > chunk_size:
                start = 0
                while start < len(para):
                    end = start + chunk_size
                    chunks.append(para[start:end])
                    start = end - overlap
                current = ""
            else:
                current = para

    if current:
        chunks.append(current)

    overlapped = []
    for i, c in enumerate(chunks):
        if i == 0:
            overlapped.append(c)
        else:
            prev_tail = chunks[i - 1][-overlap:]
            overlapped.append(prev_tail + "\n\n" + c)

    return overlapped


def load_documents() -> list[dict]:
    docs = []
    for filepath in sorted(glob.glob(str(DATA_DIR / "*.md"))) + sorted(glob.glob(str(DATA_DIR / "*.txt"))):
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
        title = Path(filepath).stem.replace("_", " ").title()
        docs.append({"source": Path(filepath).name, "title": title, "text": text})
    return docs


def build_index():
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    # FREE: local embedding model, downloads once (~80MB), then runs with no API calls
    embed_fn = embedding_functions.DefaultEmbeddingFunction()

    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    collection = client.create_collection(name=COLLECTION_NAME, embedding_function=embed_fn)

    documents = load_documents()
    if not documents:
        raise RuntimeError(f"No .md or .txt files found in {DATA_DIR}")

    all_chunks, all_ids, all_metadatas = [], [], []
    for doc in documents:
        chunks = chunk_text(doc["text"])
        for i, chunk in enumerate(chunks):
            chunk_id = hashlib.sha1(f"{doc['source']}-{i}".encode()).hexdigest()
            all_chunks.append(chunk)
            all_ids.append(chunk_id)
            all_metadatas.append({"source": doc["source"], "title": doc["title"], "chunk_index": i})

    collection.add(documents=all_chunks, ids=all_ids, metadatas=all_metadatas)

    print(f"Ingested {len(documents)} documents into {len(all_chunks)} chunks.")
    print(f"Vector store persisted at: {CHROMA_DIR}")
    print("Used FREE local embedding model (no API cost).")


if __name__ == "__main__":
    build_index()