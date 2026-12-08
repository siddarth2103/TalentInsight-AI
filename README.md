<div align="center">

<img src="docs/hero.svg?v=3" alt="TalentInsight AI — evidence-backed talent intelligence" width="100%" />

<br />

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](#built-as-a-real-full-stack-system)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=07111f)](#built-as-a-real-full-stack-system)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=for-the-badge&logo=fastapi&logoColor=white)](#built-as-a-real-full-stack-system)
[![XGBoost](https://img.shields.io/badge/XGBoost-ML-EB5B28?style=for-the-badge)](#2-ml-signal)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-RAG-7C5CFC?style=for-the-badge)](#3-grounded-rag-copilot)

[![Build](https://img.shields.io/badge/build-passing-35d0a0?style=flat-square)](#validate)
[![Decision Support](https://img.shields.io/badge/use-decision%20support%20only-6f8cff?style=flat-square)](#responsible-use)
[![License](https://img.shields.io/badge/status-portfolio%20project-182a3b?style=flat-square)](#the-idea)

**Upload a résumé. Add a job description. See the evidence behind the match.**

[Explore the pipeline](#under-the-hood) · [Run locally](#run-it-locally) · [View the benchmark](docs/BENCHMARK.md)

</div>

---

## The idea

Most résumé screeners return a number and hide the reasoning. TalentInsight AI turns screening into an inspectable workflow: it extracts candidate signals, measures role fit, surfaces matched and missing skills, and answers follow-up questions using only evidence retrieved from the résumé.

> [!IMPORTANT]
> TalentInsight AI is a decision-support prototype—not an automated hiring decision system.

<p align="center">
  <img src="docs/proof.svg?v=3" alt="TalentInsight AI benchmark and pipeline highlights" width="100%" />
</p>

## Intelligence that explains itself

| | Capability | Output |
|:--:|---|---|
| 🎯 | **Explainable JD matching** | A weighted match score plus the exact required skills found and missing. |
| 🧠 | **ML screening signal** | Live inference from a persisted six-feature XGBoost pipeline. |
| 🔎 | **Résumé intelligence** | Education, internship, project, technical-skill, GitHub, and résumé-quality signals. |
| 💬 | **Grounded Talent Copilot** | Answers and interview prompts based on retrieved résumé passages—not generic guesses. |
| 💾 | **Persistent context** | The active JD and résumé vector index survive backend restarts. |
| 🛟 | **Offline resilience** | Lexical retrieval and extractive answers keep the core experience useful without an LLM API. |

## A complete recruiter journey

<div align="center">

### 01 · Start with the role

Upload a job description and résumé from one focused workspace.

<img src="images/imgai1.png" alt="TalentInsight AI upload workspace" width="96%" />

<br /><br />

### 02 · Inspect the evidence

Review the shortlisting signal, extracted candidate strengths, and role-specific skill coverage.

<img src="images/imgai2.png" alt="Résumé analysis and role-match results" width="96%" />

<br /><br />

### 03 · Ask better interview questions

Use the Talent Copilot to explore the candidate through answers grounded in retrieved résumé evidence.

<img src="images/imgai3.png" alt="Grounded Talent Copilot" width="96%" />

</div>

<div align="center">

#### ONE CONTINUOUS WORKFLOW

**Configure the role** &nbsp;→&nbsp; **Analyze the résumé** &nbsp;→&nbsp; **Investigate with grounded AI**

</div>

---

## Under the hood

TalentInsight combines three complementary pipelines rather than pretending one score tells the whole story.

```mermaid
flowchart LR
    JD["Job description PDF"] --> JDP["Section + skill extraction"]
    CV["Résumé PDF"] --> PARSE["Text + feature extraction"]
    JDP --> MATCH["JD match engine"]
    PARSE --> MATCH
    MATCH --> RESULT["Score · matched skills · gaps"]
    PARSE --> ML["Saved XGBoost pipeline"]
    ML --> SIGNAL["Experimental screening signal"]
    CV --> CHUNK["Chunk + embed"]
    CHUNK --> VECTOR["Persistent ChromaDB index"]
    Q["Recruiter question"] --> RETRIEVE["Top-k retrieval"]
    VECTOR --> RETRIEVE
    RETRIEVE --> AI["Grounded answer / local fallback"]
```

### 1. JD matching

The role-match score is deliberately easy to explain:

```text
match = (0.70 × required-skill coverage)
      + (0.20 × preferred-skill coverage)
      + (0.10 × TF-IDF cosine similarity)
```

- A curated skill catalog recognizes aliases such as `scikit-learn` / `sklearn`.
- Regex separates required, preferred, and qualification sections.
- Set intersection makes every matched and missing skill inspectable.
- If a dedicated required-skills section is absent, recognized skills across the JD become the required set.
- The active JD is cached in memory and persisted to JSON for fast access after restart.

### 2. ML signal

The saved model receives six résumé-derived features and returns an **experimental shortlisting signal**.

| Benchmark detail | Value |
|---|---:|
| Profiles | 30,000 |
| Train / test split | 80% / 20% |
| Held-out profiles | 6,000 |
| Accuracy | **89.97%** |
| ROC-AUC | **0.9654** |

The model output is not a hiring probability. Live résumé extraction cannot perfectly reproduce every structured training feature—especially GitHub activity—which creates distribution shift. The full methodology and limitations are recorded in the [benchmark note](docs/BENCHMARK.md).

### 3. Grounded RAG copilot

```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI
    participant R as Retriever
    participant V as ChromaDB
    participant L as Gemini / local fallback
    U->>API: Ask about the candidate
    API->>R: Query active résumé
    R->>V: Similarity search (top 3 or 6)
    V-->>R: Relevant chunks
    R-->>L: Question + retrieved evidence
    L-->>U: Résumé-grounded answer
```

`PyPDFLoader` reads the résumé, `RecursiveCharacterTextSplitter` creates overlapping chunks, `all-MiniLM-L6-v2` embeds them, and ChromaDB stores the active index. Broad questions retrieve six chunks; focused questions retrieve three. If embeddings or the LLM are unavailable, a local lexical and extractive path takes over.

## Built as a real full-stack system

| Layer | Responsibility | Technology |
|---|---|---|
| Experience | Uploads, analysis, match breakdown, copilot | React 19, Vite, Tailwind CSS |
| API | Validation, orchestration, status endpoints | FastAPI, Pydantic, Uvicorn |
| Matching | Skill coverage and contextual similarity | Regex, Python sets, TF-IDF, cosine similarity |
| ML | Feature preprocessing and inference | Scikit-learn, XGBoost, Pandas |
| Retrieval | PDF loading, chunking, embedding, persistence | LangChain, Hugging Face, ChromaDB |
| Generation | Evidence-grounded answers | Gemini via LangChain, local fallback |

## Run it locally

### Prerequisites

- Python 3.10+
- Node.js 20+
- npm

```bash
git clone https://github.com/siddarth2103/TalentInsight-AI.git
cd TalentInsight-AI

python -m venv venv
source venv/bin/activate           # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt

cd frontend
npm install
npm run dev
```

The development command starts both Vite and FastAPI. Open the URL printed by Vite; interactive API docs are available at `http://127.0.0.1:8000/docs`.

### Optional LLM configuration

Create `backend/.env`:

```env
GEMINI_API_KEY=your_key_here
```

No key? The built-in local fallback still supports résumé retrieval and extractive answers.

## API

| Method | Endpoint | Purpose |
|:--:|---|---|
| `GET` | `/health` | Check backend readiness |
| `POST` | `/upload-jd` | Extract and persist the active job description |
| `GET` | `/job-description-status` | Inspect active JD state |
| `POST` | `/upload-resume` | Extract features, run inference, match the JD, and build the RAG index |
| `GET` | `/rag-status` | Inspect the active retrieval backend |
| `POST` | `/ask` | Ask a résumé-grounded question |

## Repository map

```text
TalentInsight-AI/
├── backend/
│   ├── app.py                 # FastAPI routes and orchestration
│   ├── resume_parser.py       # PDF text extraction
│   ├── feature_extractor.py   # Six résumé signals
│   ├── predict.py             # Saved-model inference
│   ├── jd_matcher.py          # Weighted role matching
│   ├── rag.py                 # Persistent retrieval
│   ├── llm.py                 # Grounded response generation
│   └── tests/                 # API regression tests
├── frontend/                  # React application
├── models/xgb_model.pkl       # Experimental fitted pipeline
├── notebooks/                 # EDA, training, and dataset work
├── docs/BENCHMARK.md          # Evaluation record and caveats
└── images/                    # Product screenshots
```

## Validate

```bash
# Backend
cd backend
../venv/bin/python -m unittest discover -s tests -v

# Frontend
cd ../frontend
npm run build
npm run lint
```

## Responsible use

- Keep a human reviewer responsible for every employment decision.
- Treat scores as decision support, not candidate truth.
- Validate data quality, fairness, privacy, and legal requirements before deployment.
- Monitor extraction drift and retrain only on representative, consented data.

## Roadmap

- [ ] Multi-user authentication and role-based access
- [ ] Secure object storage and database-backed candidate history
- [ ] Side-by-side candidate comparison and exportable reports
- [ ] Audit logs, reviewer feedback, and model monitoring
- [ ] Docker deployment and CI automation

---

<div align="center">

### Built for transparent, evidence-led candidate evaluation.

If the project helps you, consider giving it a ⭐

</div>
