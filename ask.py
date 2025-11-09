"""Retrieve high-signal context for any trained expert."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Iterable

from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

DB_DIR_NAME = "chroma_db"
NUM_RESULTS_TO_FETCH = 4
PROJECT_ROOT = Path(__file__).resolve().parent


def ensure_api_key() -> None:
    load_dotenv()
    if not os.environ.get("GOOGLE_API_KEY"):
        raise EnvironmentError(
            "GOOGLE_API_KEY is not set. Populate .env or export the variable before running ask.py."
        )


def resolve_db_dir(expert_name: str) -> Path:
    return PROJECT_ROOT / expert_name / DB_DIR_NAME


def load_vector_store(db_dir: Path) -> Chroma:
    embeddings = GoogleGenerativeAIEmbeddings(model="text-embedding-004")
    return Chroma(persist_directory=str(db_dir), embedding_function=embeddings)


def print_results(expert_name: str, results: Iterable[Document]) -> None:
    print("\n" + "=" * 50)
    print(f"CONTEXT FOR '{expert_name.upper()}' EXPERT:")
    print("=" * 50 + "\n")
    any_results = False
    for idx, doc in enumerate(results, start=1):
        any_results = True
        source_name = Path(doc.metadata.get("source", "unknown")).name
        print(f"--- [Relevant Chunk {idx} from {source_name}] ---")
        print(doc.page_content.strip())
        print("\n")
    if not any_results:
        print("No relevant information found in the knowledge base for this query.")
    print("=" * 50)
    print("👆 Copy all text above and paste it into your LLM 👆")
    print("=" * 50 + "\n")


def main(expert_name: str, query: str) -> None:
    ensure_api_key()
    db_dir = resolve_db_dir(expert_name)

    if not db_dir.exists():
        print(
            f"Error: No knowledge base found for '{expert_name}'. Run learn.py --expert {expert_name} before asking questions.",
            file=sys.stderr,
        )
        sys.exit(1)

    vectordb = load_vector_store(db_dir)
    results = vectordb.similarity_search(query, k=NUM_RESULTS_TO_FETCH)
    print_results(expert_name, results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ask a trained expert for relevant context.")
    parser.add_argument("--expert", required=True, help="Folder name for the expert (e.g., 'salesforce').")
    parser.add_argument("--query", required=True, help="Question to pose to the expert knowledge base.")
    args = parser.parse_args()
    main(args.expert, args.query)
