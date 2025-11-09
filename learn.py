"""Teach an expert by ingesting all documents in its knowledge folder."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Iterable

from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# --- CONFIGURATION ---
SOURCE_DIR_NAME = "source_documents"
DB_DIR_NAME = "chroma_db"
CHUNK_SIZE = 1500
CHUNK_OVERLAP = 200
# ---------------------

PROJECT_ROOT = Path(__file__).resolve().parent


def ensure_api_key() -> None:
    """Ensure the GOOGLE_API_KEY env var is available before proceeding."""
    load_dotenv()
    if not os.environ.get("GOOGLE_API_KEY"):
        raise EnvironmentError(
            "GOOGLE_API_KEY is not set. Populate .env or export the variable before running learn.py."
        )


def resolve_expert_paths(expert_name: str) -> tuple[Path, Path]:
    expert_dir = PROJECT_ROOT / expert_name
    source_dir = expert_dir / SOURCE_DIR_NAME
    db_dir = expert_dir / DB_DIR_NAME
    return source_dir, db_dir


def load_documents(source_dir: Path) -> list[Document]:
    loader = DirectoryLoader(
        str(source_dir),
        glob="**/*.*",
        show_progress=True,
        use_multithreading=True,
        silent_errors=True,
    )
    return loader.load()


def split_documents(documents: Iterable[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    return splitter.split_documents(documents)


def persist_splits(splits: list[Document], db_dir: Path) -> None:
    embeddings = GoogleGenerativeAIEmbeddings(model="text-embedding-004")
    vectordb = Chroma.from_documents(
        documents=splits,
        embedding=embeddings,
        persist_directory=str(db_dir),
    )
    vectordb.persist()


def main(expert_name: str) -> None:
    ensure_api_key()
    source_dir, db_dir = resolve_expert_paths(expert_name)

    if not source_dir.exists():
        print(f"Error: Source directory not found at {source_dir}", file=sys.stderr)
        print("Create it and add documents before running learn.py.", file=sys.stderr)
        sys.exit(1)

    if not any(source_dir.iterdir()):
        print("No documents detected in source_documents; aborting ingestion.", file=sys.stderr)
        sys.exit(1)

    print(f"Loading documents from {source_dir} ...")
    documents = load_documents(source_dir)
    if not documents:
        print("Loader did not return any documents. Ensure files use supported formats.", file=sys.stderr)
        sys.exit(1)

    print(f"Splitting {len(documents)} document(s) into chunks ...")
    splits = split_documents(documents)

    db_dir.mkdir(parents=True, exist_ok=True)
    print(f"Saving {len(splits)} chunk(s) to {db_dir} ...")
    persist_splits(splits, db_dir)

    print(f"Success: '{expert_name}' knowledge base updated with {len(splits)} chunk(s).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Teach an expert by processing every document in its source_documents folder.",
    )
    parser.add_argument("--expert", required=True, help="Folder name for the expert (e.g., 'mobbin').")
    args = parser.parse_args()
    main(args.expert)
