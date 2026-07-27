def predict_candidate(candidate_data, match_score=None):
    """Return an explainable readiness score, not a literal chance of being hired."""
    skills_score = float(match_score) if isinstance(match_score, (int, float)) else float(candidate_data["skills_match_score"])
    projects_score = min(float(candidate_data["project_count"]) / 3, 1) * 16
    experience_score = min(float(candidate_data["years_experience"]) / 2, 1) * 8
    internship_score = min(int(candidate_data.get("internship_count", 0)), 2) / 2 * 12
    education_score = 9 if candidate_data.get("relevant_education") else 5
    github_score = 4 if candidate_data.get("github_activity") else 0
    length = float(candidate_data["resume_length"])
    clarity_score = 5 if 300 <= length <= 1100 else 2

    readiness = round(
        skills_score * 0.46
        + projects_score
        + experience_score
        + internship_score
        + education_score
        + github_score
        + clarity_score,
        1,
    )
    readiness = max(0, min(readiness, 100))

    if readiness >= 75:
        recommendation = "Strong Match"
    elif readiness >= 58:
        recommendation = "Promising Candidate"
    else:
        recommendation = "Needs Review"

    return {
        "prediction": recommendation,
        "hiring_probability": readiness / 100,
        "score_type": "candidate_readiness",
    }
