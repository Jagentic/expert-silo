# Expert Silo · Local-First RAG Engine

Expert Silo builds durable, on-disk "experts" from any corpus of documents. Two lightweight Python scripts keep the workflow transparent:

- `learn.py` ingests everything under `<expert>/source_documents`, chunks it, calls Google Generative AI embeddings (`text-embedding-004`), and persists a Chroma vector store locally.
- `ask.py` retrieves the most relevant chunks for a query so you can paste the context into any LLM and force it to reason only over your curated knowledge.

> Designed for portfolio-grade credibility: clean structure, reproducible setup, and copy-ready guidance for hiring managers or collaborators.

## ✨ Features
- **Local-first & private** – vectors live inside each expert folder; delete the folder to revoke.
- **LLM-agnostic** – copy the returned context into Gemini, Claude, ChatGPT, etc.
- **Modular silos** – create as many experts as you want (e.g., `mobbin`, `salesforce`, `internal-playbooks`).
- **Human-verifiable** – no hidden agents or servers; just Python, Chroma, and your docs.

## 📁 Repository Layout
```
expert-silo/
├── ask.py
├── learn.py
├── requirements.txt
├── .env.example          # template for GOOGLE_API_KEY
├── .gitignore            # blocks secrets, caches, vector stores
├── README.md             # you are here
├── examples/
│   └── mobbin/
│       └── source_documents/
│           └── mobbin_pattern_playbook.md
└── docs/
    └── WORKFLOWS.md      # extended usage playbooks
```
Create real experts at the repo root (e.g., `mobbin/`, `salesforce/`). Each expert follows the same structure:
```
<expert>/
├── source_documents/   # Markdown, PDF, TXT, HTML, etc.
└── chroma_db/          # auto-created, do not edit by hand
```

## 🚀 Quickstart
```bash
# 1. Clone
 git clone https://github.com/jagentic/expert-silo.git
 cd expert-silo

# 2. Bootstrap Python env (3.11 recommended)
 python3 -m venv .venv
 source .venv/bin/activate
 pip install --upgrade pip
 pip install -r requirements.txt

# 3. Configure credentials
 cp .env.example .env
 # edit .env and set GOOGLE_API_KEY=<your Google AI Studio key>
```
> Expert Silo uses Google AI Studio (Generative Language API) for embeddings. Create a key at https://aistudio.google.com/app/apikey, keep it private, and rotate if compromised.

## 🧠 Workflow A · Teach an Expert
```bash
mkdir -p mobbin/source_documents
cp examples/mobbin/source_documents/mobbin_pattern_playbook.md mobbin/source_documents/
source .venv/bin/activate
python learn.py --expert mobbin
```
Steps executed under the hood:
1. Load every file under `mobbin/source_documents/` (supports nested folders).
2. Chunk text via `RecursiveCharacterTextSplitter` (1500 chars / 200 overlap).
3. Request embeddings from `text-embedding-004`.
4. Persist chunks + vectors to `mobbin/chroma_db/`.

If you add more docs later, re-run the same command to refresh the knowledge base.

## 💬 Workflow B · Ask the Expert
```bash
source .venv/bin/activate
python ask.py --expert mobbin --query "How do I get the most out of Mobbin's pattern library?"
```
Example output:
```
==================================================
CONTEXT FOR 'MOBBIN' EXPERT:
==================================================
--- [Relevant Chunk 1 from mobbin_pattern_playbook.md] ---
Mobbin is a UI pattern search engine built from thousands...

==================================================
👆 Copy all text above and paste it into your LLM 👆
==================================================
```
Paste that block into any LLM chat and immediately append:
```
Based only on the context provided above, answer my question: <repeat the query>
```
This prompt fences the LLM to your curated knowledge so it behaves like a scoped expert.

## 🔧 Troubleshooting & Enhancements
| Issue | Fix |
| --- | --- |
| `libmagic is unavailable` | `brew install libmagic` (better MIME detection for PDFs/HTML) |
| `nltk_data` missing (`punkt`, `averaged_perceptron_tagger`) | `python -m nltk.downloader punkt punkt_tab averaged_perceptron_tagger averaged_perceptron_tagger_eng` |
| `DNS resolution failed for generativelanguage.googleapis.com` | Ensure your Mac has outbound DNS (VPN/Firewall/Hotspot). Retry once network is restored. |
| Want fully offline embeddings | Swap `GoogleGenerativeAIEmbeddings` for `HuggingFaceEmbeddings` (e.g., `sentence-transformers/all-MiniLM-L6-v2`) and remove the Google dependency. |

## 🧭 Roadmap Ideas
- CLI helper (Typer) to list experts, trigger learn/ask interactively.
- Optional Hugging Face fallback for air-gapped deployments.
- GitHub Actions smoke test running `python -m py_compile ask.py learn.py` on PRs.
- Frontend wrapper (Streamlit/Tauri) for drag-and-drop document ingestion.

## 🤝 License & Attribution
Released under the MIT License (see `LICENSE`). Created by JEDEDIAH "Jagentic" Regenwether with AI-augmented collaborators (Gemini, Claude, Codex). Contributions welcome—open an issue or PR if you extend the toolkit.

For portfolio placements, link directly to this repo from LinkedIn/GitHub so reviewers can trace the end-to-end Expert Silo workflow.
