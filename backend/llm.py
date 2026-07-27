import os
import re

from dotenv import load_dotenv


load_dotenv()


def _local_answer(question, context):
    if not context.strip():
        return "I couldn't find résumé context yet. Upload and analyze a résumé first."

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
    useful = [sentence for sentence in ranked[:3] if sentence_score(sentence) > 0]

    if not useful:
        useful = ranked[:2]
    if not useful:
        return "I couldn't find that information in the résumé."

    return "Based on the résumé: " + " ".join(useful)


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
                "If the answer is not present, say you could not find it.\n\n"
                "Context:\n{context}\n\nQuestion:\n{question}"
            ),
        )
        response = (prompt | llm).invoke({"context": context, "question": question})
        return response.content
    except Exception:
        return _local_answer(question, context)
