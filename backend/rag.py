"""Persistent LangChain + ChromaDB retrieval for the active résumé."""

import re
from collections import Counter
from pathlib import Path

import chromadb
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


BASE_DIR = Path(__file__).resolve().parent
CHROMA_DIRECTORY = BASE_DIR / "vector_store"
COLLECTION_NAME = "active_resume"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

_embeddings = None
_vectorstore = None
_fallback_chunks = []
_backend = "uninitialized"
_last_error = None


def _tokens(text):
    return re.findall(r"[a-z0-9+#.]{2,}", text.lower())


def _chunk_text(text, chunk_size=900, overlap=150):
    normalized = re.sub(r"\s+", " ", text).strip()
    chunks = []
    start = 0

    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))
        if end < len(normalized):
            boundary = normalized.rfind(" ", start, end)
            if boundary > start:
                end = boundary
        chunks.append(normalized[start:end])
        if end >= len(normalized):
            break
        start = max(end - overlap, start + 1)

    return chunks


def _get_embeddings():
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu", "local_files_only": True},
            encode_kwargs={"normalize_embeddings": True},
        )
    return _embeddings


def _reset_collection():
    client = chromadb.PersistentClient(path=str(CHROMA_DIRECTORY))
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        # A collection does not exist on the first upload, which is expected.
        pass


def _load_persisted_vectorstore():
    """Reconnect to the last indexed résumé after an API restart."""
    global _vectorstore, _backend, _last_error
    if _vectorstore is not None or not CHROMA_DIRECTORY.exists():
        return

    try:
        store = Chroma(
            collection_name=COLLECTION_NAME,
            persist_directory=str(CHROMA_DIRECTORY),
            embedding_function=_get_embeddings(),
        )
        if store._collection.count() == 0:
            return
        _vectorstore = store
        _backend = "chroma"
        _last_error = None
    except Exception as exc:
        _last_error = str(exc)


def load_resume(pdf_path):
    """Index the active résumé with LangChain documents and persistent Chroma vectors.

    A small lexical fallback remains available only when the local embedding model
    cannot be initialized (for example, during an offline first run).
    """
    global _vectorstore, _fallback_chunks, _backend, _last_error

    loader = PyPDFLoader(str(pdf_path))
    documents = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=120)
    chunks = splitter.split_documents(documents)
    _fallback_chunks = [chunk.page_content for chunk in chunks if chunk.page_content.strip()]

    if not _fallback_chunks:
        raise ValueError("No readable résumé content was found.")

    try:
        CHROMA_DIRECTORY.mkdir(exist_ok=True)
        _reset_collection()
        _vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=_get_embeddings(),
            collection_name=COLLECTION_NAME,
            persist_directory=str(CHROMA_DIRECTORY),
        )
        _backend = "chroma"
        _last_error = None
    except Exception as exc:
        _vectorstore = None
        _backend = "fallback"
        _last_error = str(exc)


def _fallback_retrieve(question):
    query = Counter(_tokens(question))

    def score(chunk):
        chunk_tokens = Counter(_tokens(chunk))
        overlap = sum(min(count, chunk_tokens[token]) for token, count in query.items())
        return overlap / max(len(query), 1)

    ranked = sorted(_fallback_chunks, key=score, reverse=True)
    limit = 6 if _is_broad_question(question) else 3
    return "\n\n".join(chunk for chunk in ranked[:limit] if chunk)


def _is_broad_question(question):
    return bool(re.search(
        r"\b(summarize|summary|overview|background|experience|profile|tell me about)\b",
        question,
        flags=re.IGNORECASE,
    ))


def retrieve(question):
    _load_persisted_vectorstore()
    if _vectorstore is not None:
        documents = _vectorstore.similarity_search(
            question,
            k=6 if _is_broad_question(question) else 3,
        )
        return "\n\n".join(document.page_content for document in documents)

    if not _fallback_chunks:
        return ""
    return _fallback_retrieve(question)


def rag_status():
    return {
        "backend": _backend,
        "embedding_model": EMBEDDING_MODEL if _backend == "chroma" else None,
        "ready": bool(_vectorstore or _fallback_chunks or CHROMA_DIRECTORY.exists()),
        "fallback_reason": _last_error if _backend == "fallback" else None,
    }
