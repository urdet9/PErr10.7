from pydantic import BaseModel
from typing import List


class ResumeAnalysis(BaseModel):
    score: int

    hard_skills_score: int
    experience_score: int
    soft_skills_score: int

    strengths: List[str]
    weaknesses: List[str]
    missing_skills: List[str]

    summary: str