# Multi-Modal RAG — Portfolio Project

This repository contains a small portfolio-grade demo of a multimodal Retrieval-Augmented Generation (RAG) system. It exposes a FastAPI backend that accepts text and image inputs, runs a retrieval/fusion pipeline, and returns model-generated answers. A lightweight frontend is included to interact with the API.

This README explains how to run the project locally and what the components are.

## Highlights

- FastAPI backend with a simple `/rag` endpoint that accepts a `query` and/or an `image` file (multipart form).
- Static frontend (HTML/CSS/JS) served under `/static` and a root endpoint that returns `index.html`.
- Example multimodal retriever and reader components live under `backend/core` (these may require extra ML dependencies).

This is a portfolio project — the code is intended to show architecture and wiring rather than to be a production-ready, fully optimized system.

## Repo structure (important files)

- `main.py` — FastAPI app and static mount (`/static`)
- `frontend/` — static files: `index.html`, `css/style.css`, `js/app.js`
- `backend/` — RAG components, retriever, encoders and indexers
- `data/` — sample data, indexes and preprocessing scripts
- `requirements.txt` — list of Python dependencies (this file)

## Prerequisites

- Python 3.10+ recommended
- Git (optional)
- (Optional) GPU + CUDA for local model acceleration if you plan to run heavy models locally

## Quick start (development)

1. Create and activate a virtual environment (PowerShell example):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Start the development server:

```powershell
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

4. Open the UI in your browser:

- http://127.0.0.1:8000/ (web UI)
- API docs: http://127.0.0.1:8000/docs

5. Verify static assets are reachable:

- http://127.0.0.1:8000/static/css/style.css
- http://127.0.0.1:8000/static/js/app.js

If these return HTTP 200 and show file contents, the frontend should load properly.

## Environment variables / keys

If your project uses external LLM APIs (OpenAI, Anthropic, etc.), set the corresponding environment variables before running the server, for example:

```powershell
# $env:OPENAI_API_KEY = "sk-..."
```

The concrete variables depend on how the `backend/core/` components are configured — check `backend/core/rag/reader.py` and any provider-specific code for exact names.

## Optional heavy ML dependencies

The core demo includes retriever and reader components which may rely on local ML libraries. The `requirements.txt` lists these as optional entries. If you plan to run local embedding models or offline readers, consider installing:

- `torch` (CPU or GPU build)
- `transformers`
- `sentence-transformers`
- `faiss-cpu` (or `faiss-gpu` if you have CUDA)

Install GPU builds of `torch` following the official instructions at https://pytorch.org if you want GPU acceleration.

## Troubleshooting

- 404 for static files: ensure `frontend` exists and files are present under `frontend/css` and `frontend/js`. The app mounts the folder at `/static` in `main.py`.
- 500 errors from `/rag`: check the console for tracebacks. Ensure any external API keys are set and optional ML packages are installed if the reader/retriever use them.

## Notes for portfolio reviewers

- This project demonstrates: API design (FastAPI), static asset serving, handling multipart uploads (images + text), and a modular RAG architecture (separate retriever, encoders, indexers, reader).
- The frontend is intentionally minimal to focus attention on the architecture and integration pieces.

## License

This is a personal portfolio project. Use and modify for reference. If you share or publish, please attribute the original repository.

---

If you want, I can also: mount the frontend at root (`/`) instead of `/static`, add Docker instructions, or pin exact package versions after you confirm which model/backends you want to run locally.
