import json
import os
import re
from typing import Dict

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import ValidationError

from models import ResumeAnalysis


load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def extract_json_from_text(text: str) -> str:
    match = re.search(r"\{.*\}", text, re.DOTALL)

    if not match:
        raise ValueError("Не удалось найти JSON в ответе модели")

    return match.group(0)


def repair_json(raw_text: str, model_name: str) -> Dict:
    repair_prompt = f"""
Исправь текст ниже и верни только валидный JSON.
Нельзя добавлять комментарии, markdown или пояснения.

Текст:
{raw_text}
"""

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": "Ты исправляешь JSON и возвращаешь только валидный JSON."},
            {"role": "user", "content": repair_prompt},
        ],
        temperature=0,
    )

    fixed_text = response.choices[0].message.content
    fixed_json = extract_json_from_text(fixed_text)

    return json.loads(fixed_json)


def analyze_resume(
    vacancy_text: str,
    resume_text: str,
    model_name: str,
) -> Dict:
    prompt = f"""
Ты HR-ассистент для прескоринга кандидатов.

Проанализируй резюме кандидата относительно вакансии.

Оцени кандидата по трём критериям от 0 до 100:
1. hard_skills_score — соответствие hard skills вакансии.
2. experience_score — релевантность опыта.
3. soft_skills_score — soft skills и общая коммуникационная пригодность.

Верни строго JSON со следующими полями:
{{
  "score": 0,
  "hard_skills_score": 0,
  "experience_score": 0,
  "soft_skills_score": 0,
  "strengths": ["..."],
  "weaknesses": ["..."],
  "missing_skills": ["..."],
  "summary": "..."
}}

Важно:
- score пока поставь как среднюю предварительную оценку.
- Все оценки должны быть числами от 0 до 100.
- strengths, weaknesses, missing_skills должны быть списками строк.
- summary должен быть коротким выводом на русском языке.
- Не добавляй markdown.
- Не добавляй текст до или после JSON.

Вакансия:
{vacancy_text}

Резюме:
{resume_text}
"""

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": "Ты опытный HR-аналитик и возвращаешь только структурированный JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )

    raw_text = response.choices[0].message.content

    try:
        json_text = extract_json_from_text(raw_text)
        data = json.loads(json_text)
        validated = ResumeAnalysis(**data)
        return validated.model_dump()

    except (json.JSONDecodeError, ValidationError, ValueError):
        repaired_data = repair_json(raw_text, model_name)
        validated = ResumeAnalysis(**repaired_data)
        return validated.model_dump()