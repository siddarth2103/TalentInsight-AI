import os
import re

from dotenv import load_dotenv


load_dotenv()


def _section(text, heading, stop_headings):
    stop_pattern = "|".join(re.escape(item) for item in stop_headings)
    match = re.search(
        rf"\b{re.escape(heading)}\b(.*?)(?=\b(?:{stop_pattern})\b|$)",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    return match.group(1).strip() if match else ""


def _compact(text, limit):
    normalized = re.sub(r"\s+", " ", text).strip(" •-–")
    if len(normalized) <= limit:
        return normalized
    return normalized[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def _experience_summary(context):
    education = _section(context, "Education", ["Technical Skills", "Experience", "Projects"])
    experience = _section(context, "Experience", ["Projects", "Achievements", "Certifications"])
    projects = _section(context, "Projects", ["Achievements", "Certifications"])
    skills = _section(context, "Technical Skills", ["Experience", "Projects"])

    sections = []
    if education:
        sections.append(f"**Education** — {_compact(education, 220)}")
    if experience:
        sections.append(f"**Experience** — {_compact(experience, 420)}")
    if projects:
        sections.append(f"**Projects** — {_compact(projects, 520)}")
    if skills:
        sections.append(f"**Technical strengths** — {_compact(skills, 320)}")

    if sections:
        return "Here’s a detailed candidate summary:\n\n" + "\n\n".join(sections)
    return ""


def _local_answer(question, context):
    if not context.strip():
        return "I couldn't find résumé context yet. Upload and analyze a résumé first."

    if re.search(r"\b(summarize|summary|overview|background|experience|profile)\b", question, re.IGNORECASE):
        summary = _experience_summary(context)
        if summary:
            return summary

    question_words = set(re.findall(r"[a-z0-9+#.]{3,}", question.lower()))
    sentences = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", context)
        if len(sentence.strip()) > 20
    ]

    def sentence_score(sentence):
        words = set(re.findall(r"[a-z0-9+#.]{3,}", sentence.lower()))
        return len(words & question_words)

    ranked = sorted(sentences, key=sentence_score, reverse=True)
    useful = [sentence for sentence in ranked[:5] if sentence_score(sentence) > 0]

    if not useful:
        useful = ranked[:3]
    if not useful:
        return "I couldn't find that information in the résumé."

    return "Based on the résumé:\n\n- " + "\n- ".join(useful)


def answer_question(question, context):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return _local_answer(question, context)

    try:
        from langchain_core.prompts import PromptTemplate
        from langchain_google_genai import ChatGoogleGenerativeAI

        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=0.2,
        )
        prompt = PromptTemplate(
            input_variables=["context", "question"],
            template=(
                "You are TalentInsight AI. Use only the context below. "
                "Give a useful, specific answer rather than a one-line response. "
                "For summary or experience questions, synthesize education, work experience, "
                "key projects, and technical strengths into 3–6 concise bullets. "
                "If the answer is not present, say you could not find it.\n\n"
                "Context:\n{context}\n\nQuestion:\n{question}"
            ),
        )
        response = (prompt | llm).invoke({"context": context, "question": question})
        return response.content
    except Exception:
        return _local_answer(question, context)
