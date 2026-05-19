def calculate_weighted_score(
    hard_skills_score: int,
    experience_score: int,
    soft_skills_score: int,
    hard_weight: int,
    experience_weight: int,
    soft_weight: int,
) -> int:
    total_weight = hard_weight + experience_weight + soft_weight

    if total_weight != 100:
        raise ValueError("Сумма весов должна быть равна 100%")

    final_score = (
        hard_skills_score * hard_weight
        + experience_score * experience_weight
        + soft_skills_score * soft_weight
    ) / 100

    return round(final_score)