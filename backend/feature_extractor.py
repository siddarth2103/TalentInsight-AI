import re


TECHNICAL_SKILLS = (
    "python", "java", "c++", "sql", "dart", "html", "css", "fastapi",
    "flask", "spring boot", "react", "flutter", "machine learning", "xgboost",
    "scikit-learn", "pandas", "numpy", "langchain", "chromadb", "rag", "ollama",
    "openai", "gemini", "docker", "git", "github", "rest api", "firebase",
    "mysql", "data structures", "algorithms", "object oriented programming", "oop",
)


def _count_projects(text):
    projects_section = re.search(
        r"\bprojects?\b(.*?)(?:\bachievements?\b|\bcertifications?\b|$)",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not projects_section:
        return 0

    project_titles = re.findall(r"^\s*[^•\n][^\n|]{2,80}\s*\|", projects_section.group(1), re.MULTILINE)
    return max(len(project_titles), 1)


def _internship_count(text):
    experience_section = re.search(
        r"\bexperience\b(.*?)(?:\bprojects?\b|\bachievements?\b|$)",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not experience_section:
        return 0
    return len(re.findall(r"\bintern(?:ship)?\b", experience_section.group(1), re.IGNORECASE))


def extract_features(text):
    text_lower = text.lower()

    if "phd" in text_lower:
        education = "PhD"
    elif "master" in text_lower or "m.tech" in text_lower or "mtech" in text_lower:
        education = "Masters"
    else:
        education = "Bachelors"

    years = 0.0
    year_matches = re.findall(r"(\d+(?:\.\d+)?)\+?\s+years?", text_lower)
    if year_matches:
        years = max(float(value) for value in year_matches)

    skills_found = sum(skill in text_lower for skill in TECHNICAL_SKILLS)
    project_count = _count_projects(text)
    internships = _internship_count(text)
    resume_length = len(text.split())
    github_activity = 100 if "github" in text_lower else 0
    education_relevant = int(bool(re.search(r"computer science|software engineering|information technology", text_lower)))

    return {
        "years_experience": years,
        "skills_match_score": min(100, round(skills_found / 14 * 100)),
        "education_level": education,
        "project_count": project_count,
        "resume_length": resume_length,
        "github_activity": github_activity,
        "internship_count": internships,
        "technical_skills_found": skills_found,
        "relevant_education": education_relevant,
    }
