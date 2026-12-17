"""
Evaluation harness for the RAG pipeline.

Measures two things against eval_questions.json:
  1. Retrieval hit-rate@k  - did the expected source document appear among the
     top-k retrieved chunks?
  2. Answer correctness    - does the generated answer contain the expected
     keyword(s)? (A simple, transparent proxy for correctness; for a stronger
     eval you'd add LLM-as-judge grading on top of this.)

Run with (from the project root, after ingest.py has been run):
    python eval/run_eval.py
"""

import unicodedata
import json
import time
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))
from app.rag import RAGPipeline  # noqa: E402

EVAL_FILE = Path(__file__).parent / "eval_questions.json"
TOP_K = 5


def run_evaluation():
    with open(EVAL_FILE) as f:
        eval_set = json.load(f)

    pipeline = RAGPipeline()

    retrieval_hits = 0
    answer_correct = 0
    latencies = []
    results_log = []

    for i, item in enumerate(eval_set, 1):
        question = item["question"]
        expected_source = item["expected_source"]
        expected_keywords = item["expected_answer_contains"]

        start = time.time()
        result = pipeline.ask(question, top_k=TOP_K)
        latency = time.time() - start
        latencies.append(latency)

        retrieved_sources = {c["source"] for c in result["retrieved_chunks"]}
        retrieval_hit = (expected_source is None) or (expected_source in retrieved_sources)
        if retrieval_hit:
            retrieval_hits += 1

        normalized_answer = unicodedata.normalize("NFKC", result["answer"])
        for bad, good in {"\u202f": " ", "\u00a0": " ", "\u2011": "-", "\u2013": "-", "\u2014": "-"}.items():
            normalized_answer = normalized_answer.replace(bad, good)
        answer_lower = normalized_answer.lower()
        keyword_hit = any(kw.lower() in answer_lower for kw in expected_keywords)
        if keyword_hit:
            answer_correct += 1

        status = "PASS" if (retrieval_hit and keyword_hit) else "FAIL"
        print(f"[{i:02d}/{len(eval_set)}] {status} | retrieval={'hit' if retrieval_hit else 'miss'} "
              f"answer={'hit' if keyword_hit else 'miss'} | {latency:.2f}s | {question}")

        results_log.append({
            "question": question,
            "answer": result["answer"],
            "expected_source": expected_source,
            "retrieved_sources": list(retrieved_sources),
            "retrieval_hit": retrieval_hit,
            "answer_keyword_hit": keyword_hit,
            "latency_seconds": round(latency, 2),
        })

    n = len(eval_set)
    retrieval_hit_rate = retrieval_hits / n * 100
    answer_accuracy = answer_correct / n * 100
    avg_latency = sum(latencies) / n

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)
    print(f"Questions evaluated:      {n}")
    print(f"Retrieval hit-rate@{TOP_K}:     {retrieval_hit_rate:.1f}%")
    print(f"Answer keyword accuracy:  {answer_accuracy:.1f}%")
    print(f"Average latency:          {avg_latency:.2f}s")
    print("=" * 60)
    print("\nUse these numbers (retrieval hit-rate, answer accuracy, avg latency)")
    print("to replace the target placeholders on your resume with real results.")

    with open(Path(__file__).parent / "eval_results.json", "w") as f:
        json.dump({
            "retrieval_hit_rate_pct": round(retrieval_hit_rate, 1),
            "answer_accuracy_pct": round(answer_accuracy, 1),
            "avg_latency_seconds": round(avg_latency, 2),
            "results": results_log,
        }, f, indent=2)
    print(f"\nFull results saved to {Path(__file__).parent / 'eval_results.json'}")


if __name__ == "__main__":
    run_evaluation()
