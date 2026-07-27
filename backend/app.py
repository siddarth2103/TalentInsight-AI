import logging
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from schemas import Candidate
from predict import predict_candidate
from resume_parser import extract_text
from feature_extractor import extract_features
from jd_matcher import add_job_description, get_match_details, job_description_status
from rag import load_resume, rag_status, retrieve
from llm import answer_question

app = FastAPI(
    title="TalentInsight AI",
    version="1.0.0"
)

logger = logging.getLogger(__name__)

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
MAX_UPLOAD_BYTES = 10 * 1024 * 1024


# ---------------------- Models ----------------------

class Question(BaseModel):
    question: str = Field(min_length=2, max_length=500)


async def _store_pdf(file: UploadFile, label: str):
    filename = Path(file.filename or f"{label}.pdf").name
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail=f"Only PDF {label}s are supported.")

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail=f"The uploaded {label} is empty.")
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"The uploaded {label} exceeds the 10 MB limit.")
    if not contents.lstrip().startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid PDF.")

    file_path = UPLOAD_DIR / f"{uuid4().hex}.pdf"
    file_path.write_bytes(contents)
    return file_path, filename


# ---------------------- Home ----------------------

@app.get("/")
def home():
    return {
        "message": "TalentInsight AI Backend Running!"
    }

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/job-description-status")
def get_job_description_status():
    return job_description_status()


@app.get("/rag-status")
def get_rag_status():
    return rag_status()


# ---------------------- ML Prediction ----------------------

@app.post("/predict")
def predict(candidate: Candidate):
    return predict_candidate(candidate.model_dump())


# ---------------------- Resume Upload ----------------------

@app.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):
    file_path, filename = await _store_pdf(file, "résumé")
    try:
        text = extract_text(file_path)
        if not text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text was found in this PDF. Try exporting it as a text-based PDF.",
            )

        load_resume(file_path)
        features = extract_features(text)
    except HTTPException:
        raise
    except Exception:
        logger.exception("Résumé analysis failed")
        raise HTTPException(
            status_code=500,
            detail="We couldn't process this résumé. Try a text-based PDF and upload it again.",
        )
    finally:
        file_path.unlink(missing_ok=True)

    match_details = get_match_details(text)
    match_score = match_details["score"] if match_details else "No Job Description Uploaded"

    prediction = predict_candidate(
        features,
        match_score if isinstance(match_score, (int, float)) else None,
    )

    return {
        "filename": filename,
        "match_score": match_score,
        "match_details": match_details,
        "retrieval_backend": rag_status()["backend"],
        "features": features,
        "prediction": prediction
    }


# ---------------------- Job Description Upload ----------------------

@app.post("/upload-jd")
async def upload_jd(file: UploadFile = File(...)):
    file_path, filename = await _store_pdf(file, "job description")
    try:
        jd_text = extract_text(file_path)
        if not jd_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text was found in this job-description PDF.",
            )
        add_job_description(jd_text, filename)
    except HTTPException:
        raise
    except Exception:
        logger.exception("Job-description processing failed")
        raise HTTPException(
            status_code=500,
            detail="We couldn't process this job description. Try a text-based PDF and upload it again.",
        )
    finally:
        file_path.unlink(missing_ok=True)

    return {
        "message": "Job Description uploaded successfully"
    }


# ---------------------- RAG Question Answering ----------------------

@app.post("/ask")
def ask(q: Question):
    context = retrieve(q.question)
    if not context:
        raise HTTPException(
            status_code=409,
            detail="Upload and analyze a résumé before asking Talent Copilot a question.",
        )

    answer = answer_question(
        q.question,
        context
    )

    return {
        "question": q.question,
        "answer": answer
    }
