import json
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


SKILL_CATALOG = {
    "Python": ("python",),
    "FastAPI": ("fastapi",),
    "Machine Learning": ("machine learning",),
    "Scikit-learn": ("scikit-learn", "sklearn"),
    "XGBoost": ("xgboost",),
    "Pandas": ("pandas",),
    "NumPy": ("numpy",),
    "SQL": ("sql",),
    "Git": ("git", "github"),
    "REST APIs": ("rest api", "restful"),
    "Object-Oriented Programming": ("object-oriented", "object oriented", "oop"),
    "Data Structures & Algorithms": ("data structures", "algorithms", "dsa"),
    "LangChain": ("langchain",),
    "ChromaDB": ("chromadb",),
    "HuggingFace": ("huggingface",),
    "Google Gemini": ("google gemini", "gemini"),
    "OpenAI API": ("openai",),
    "React.js": ("react",),
    "Docker": ("docker",),
    "Linux": ("linux",),
    "Prompt Engineering": ("prompt engineering",),
    "Vector Databases": ("vector database", "chromadb"),
}

STATE_FILE = Path(__file__).resolve().parent / "uploads" / "active_job_description.json"
job_description = None
job_description_filename = None


def _load_saved_job_description():
    global job_description, job_description_filename
    if not STATE_FILE.exists():
        return
    try:
        saved = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        job_description = saved.get("text") or None
        job_description_filename = saved.get("filename") or None
    except (json.JSONDecodeError, OSError):
        job_description = None
        job_description_filename = None


_load_saved_job_description()


def add_job_description(text, filename=None):
    global job_description, job_description_filename
    job_description = text.strip()
    job_description_filename = filename
    STATE_FILE.parent.mkdir(exist_ok=True)
    STATE_FILE.write_text(
        json.dumps({"text": job_description, "filename": filename}),
        encoding="utf-8",
    )


def job_description_status():
    return {
        "configured": bool(job_description),
        "filename": job_description_filename,
    }


def _section(text, start, end=None):
    pattern = rf"{start}(.*?){end if end else '$'}"
    match = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
    return match.group(1) if match else ""


def _skills_in(text):
    lowered = text.lower()
    return {
        name
        for name, aliases in SKILL_CATALOG.items()
        if any(alias in lowered for alias in aliases)
    }


def get_match_details(resume_text):
    if not job_description:
        return None

    required_text = _section(job_description, r"required skills", r"preferred skills|qualifications")
    preferred_text = _section(job_description, r"preferred skills", r"qualifications")
    required = _skills_in(required_text) or _skills_in(job_description)
    preferred = _skills_in(preferred_text)
    candidate = _skills_in(resume_text)

    required_coverage = len(required & candidate) / max(len(required), 1)
    preferred_coverage = len(preferred & candidate) / max(len(preferred), 1) if preferred else 0

    vectors = TfidfVectorizer(stop_words="english").fit_transform([job_description, resume_text])
    contextual_similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]

    score = round((required_coverage * 0.7 + preferred_coverage * 0.2 + contextual_similarity * 0.1) * 100, 2)
    return {
        "score": float(min(score, 100)),
        "matched_skills": sorted(required & candidate),
        "missing_skills": sorted(required - candidate),
    }


def match_resume(resume_text):
    details = get_match_details(resume_text)
    if not details:
        raise ValueError("No job description has been uploaded")
    return details["score"]
