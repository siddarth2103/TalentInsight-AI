from pydantic import BaseModel, Field

class Candidate(BaseModel):
    years_experience: float = Field(ge=0, le=50)
    skills_match_score: float = Field(ge=0, le=100)
    education_level: str
    project_count: int = Field(ge=0, le=100)
    resume_length: int = Field(ge=1, le=20_000)
    github_activity: int = Field(ge=0, le=100)
    internship_count: int = Field(default=0, ge=0, le=20)
    technical_skills_found: int = Field(default=0, ge=0, le=200)
    relevant_education: int = Field(default=0, ge=0, le=1)
