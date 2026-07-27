<div align="center">

# TalentInsight AI

### Turn résumés into structured, role-aware hiring intelligence.

Upload a résumé. Add a job description. Get an explainable readiness signal, skill-level role match, and a grounded AI copilot for better interview preparation.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#tech-stack)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=0b1020)](#tech-stack)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](#architecture)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-RAG-FF6F61)](#retrieval--copilot)
[![XGBoost](https://img.shields.io/badge/XGBoost-Benchmark-337AB7)](#ml-benchmark)

</div>

---

## Why TalentInsight AI?

Recruiter workflows often turn a résumé into a binary yes/no decision without showing the evidence behind it. TalentInsight AI makes that process more transparent: it extracts concrete candidate signals, compares them against an uploaded role, and lets users ask follow-up questions grounded in the résumé itself.

> The app provides decision support—not an automated hiring decision.

## Highlights

| Capability | What it does |
| --- | --- |
| **Résumé intelligence** | Extracts education, internship, project, technical-skill, GitHub, and résumé-quality signals from PDF résumés. |
| **Role-aware matching** | Upload a job description to identify required skills present in the résumé and calculate a role-match score. |
| **Explainable readiness** | Produces a transparent candidate-readiness score instead of presenting an ungrounded real-world hiring probability. |
| **Persistent RAG** | Indexes the active résumé with LangChain and ChromaDB so the copilot can retrieve relevant context after a backend restart. |
| **Talent Copilot** | Answers résumé-grounded questions, suggests interview directions, and falls back locally if an LLM API is unavailable. |
| **Polished UX** | Responsive React workspace with drag-and-drop uploads, clear loading/error states, and JD-ready status. |

## Product flow

```mermaid
flowchart LR
    A["Upload Job Description (optional)"] --> B["Upload Résumé PDF"]
    B --> C["Extract candidate signals"]
    A --> D["Required-skill matching"]
    C --> E["Candidate-readiness score"]
    D --> E
    B --> F["LangChain chunking"]
    F --> G["ChromaDB vector store"]
    G --> H["Talent Copilot"]
```

## Architecture

```mermaid
flowchart TB
    UI["React + Vite UI"] --> API["FastAPI"]
    API --> PDF["PyMuPDF PDF extraction"]
    PDF --> Signals["Feature extraction + readiness scoring"]
    PDF --> Splitter["LangChain text splitter"]
    Splitter --> Chroma["ChromaDB persistent vectors"]
    JD["Job description PDF"] --> Matcher["Skill coverage + TF-IDF matcher"]
    API --> Matcher
    Chroma --> Copilot["LLM copilot / local fallback"]
    API --> Copilot
```

## Retrieval & Copilot

The active résumé is processed through a real RAG pipeline:

1. `PyPDFLoader` reads the résumé.
2. `RecursiveCharacterTextSplitter` creates overlapping chunks.
3. `sentence-transformers/all-MiniLM-L6-v2` embeds the chunks.
4. ChromaDB persists the vectors in `backend/vector_store/`.
5. The copilot retrieves the top relevant chunks before answering.

If an embedding model or LLM provider cannot be reached, TalentInsight AI remains usable through a local lexical-retrieval and extractive-answer fallback.

## ML benchmark

The project includes a saved XGBoost experiment in [`notebooks/3_New_Dataset.ipynb`](notebooks/3_New_Dataset.ipynb).

| Metric | Result |
| --- | ---: |
| AI résumé-screening profiles | 30,000 |
| Train / test split | 80% / 20% |
| Test profiles | 6,000 |
| Accuracy | **89.97%** |
| ROC-AUC | **0.9654** |

The experiment is retained as an **offline benchmark**. The product UI uses an explainable readiness signal because raw résumé text cannot reliably supply every feature used by a structured benchmark dataset. See the full [benchmark record](docs/BENCHMARK.md).

## Tech stack

| Layer | Tools |
| --- | --- |
| Frontend | React 19, Vite, Axios, Tailwind CSS |
| Backend | FastAPI, Pydantic, Uvicorn |
| Document processing | PyMuPDF, LangChain Community |
| RAG | LangChain, ChromaDB, Hugging Face embeddings, Sentence Transformers |
| ML | Scikit-learn, XGBoost, Pandas |
| AI assistant | Gemini via LangChain, resilient local fallback |

## Quick start

### 1. Clone and enter the project

```bash
git clone <your-repository-url>
cd TalentInsight-AI
```

### 2. Create a Python environment and install backend dependencies

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
```

### 3. Install frontend dependencies

```bash
cd frontend
npm install
```

### 4. Optional: configure an LLM provider

Create `backend/.env`:

```env
GEMINI_API_KEY=your_key_here
```

> Without an API key, Talent Copilot uses the built-in local fallback.

### 5. Run the application

```bash
npm run dev
```

This starts the React app and FastAPI service together. Open the local URL shown by Vite.

## API surface

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Backend readiness check |
| `POST` | `/upload-jd` | Store an active job-description PDF |
| `GET` | `/job-description-status` | Return active JD status |
| `POST` | `/upload-resume` | Analyze a résumé, score readiness, and index it for RAG |
| `GET` | `/rag-status` | Inspect the active retrieval backend |
| `POST` | `/ask` | Ask a résumé-grounded copilot question |

Interactive OpenAPI documentation is available at `http://127.0.0.1:8000/docs` while the backend is running.

## Project structure

```text
TalentInsight-AI/
├── backend/
│   ├── app.py                 # FastAPI API and upload validation
│   ├── feature_extractor.py   # Résumé signal extraction
│   ├── jd_matcher.py          # Required-skill and role-match scoring
│   ├── rag.py                 # LangChain + persistent ChromaDB retrieval
│   ├── llm.py                 # Grounded LLM and local fallback
│   └── tests/                 # Backend regression tests
├── frontend/
│   ├── src/components/        # Upload, analysis, and copilot UI
│   └── scripts/dev.mjs        # Starts frontend and backend together
├── notebooks/
│   └── 3_New_Dataset.ipynb    # Saved XGBoost benchmark experiment
├── models/
│   └── xgb_model.pkl          # Experimental benchmark pipeline
└── docs/
    └── BENCHMARK.md           # Recorded evaluation details
```

## Validate the project

```bash
# Backend tests
cd backend
../venv/bin/python -m unittest discover -s tests -v

# Frontend production build and lint
cd ../frontend
npm run build
npm run lint
```

## Responsible use

TalentInsight AI is designed to support structured human review. It should not be used as the sole basis for an employment decision, and teams should assess fairness, privacy, data quality, and local legal requirements before any real-world deployment.

## Roadmap

- [ ] Multi-user authentication and role-based access
- [ ] Secure cloud object storage and database-backed candidate history
- [ ] Candidate comparison and exportable evaluation reports
- [ ] Audit logs, feedback capture, and model-monitoring dashboards
- [ ] Dockerized deployment and CI automation

---

## 📸 Screenshots

<p align="center">
  <img src="images/imgai1.png" alt="Home Page" width="90%">
</p>

<p align="center">
  <img src="images/imgai2.png" alt="Resume Analysis" width="90%">
</p>

<p align="center">
  <img src="images/imgai3.png" alt="Talent Copilot" width="90%">
</p>

<div align="center">

Built with care for transparent, evidence-led candidate evaluation.

</div>
