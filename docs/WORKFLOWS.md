# Expert Silo Workflows

This reference captures the repeatable loops you can hand to any agent (human or automated) so they interact with Expert Silo the same way every time.

## 1. Environment Bootstrap
1. `cd expert-silo`
2. `python3 -m venv .venv`
3. `source .venv/bin/activate`
4. `pip install -r requirements.txt`
5. `cp .env.example .env` and populate `GOOGLE_API_KEY` (AI Studio key)

## 2. Teach Workflow (per expert)
1. `mkdir -p <expert>/source_documents`
2. Drop trusted files inside `source_documents/`
3. `source .venv/bin/activate`
4. `python learn.py --expert <expert>`
5. Verify `<expert>/chroma_db/` now exists

## 3. Ask Workflow
1. `source .venv/bin/activate`
2. `python ask.py --expert <expert> --query "<question>"`
3. Copy context block, paste into LLM, append prompt: `Based only on the context provided above, answer my question: <question>`

## 4. Refresh / Purge
- To refresh with new docs, repeat Teach Workflow.
- To wipe knowledge, delete `<expert>/chroma_db/` and rerun Teach Workflow.

## 5. Troubleshooting Escalation Path
| Symptom | Action |
| --- | --- |
| Google API failures | Check `.env` + network; rotate key in AI Studio if rate-limited |
| Missing NLTK tokenizers | `python -m nltk.downloader punkt punkt_tab averaged_perceptron_tagger averaged_perceptron_tagger_eng` |
| Unsupported file types | Convert to `.md`/`.txt` or install `libmagic` for better detection |
| Large PDFs | Split into smaller files or raise `CHUNK_SIZE`/lower `CHUNK_OVERLAP` in `learn.py` |

Share this doc with other agents so they maintain the same operational rhythm.
