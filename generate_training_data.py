"""
Generates two synthetic training sets:

1. score_training_data.csv — numeric features (skill_count, technical
   depth %, project_count, experience_years, has_education,
   has_certification) -> ai_score, labeled from scoring.compute_score
   with light noise so the regressor learns a smooth mapping.

2. category_training_data.csv — short skill-keyword documents -> resume
   category, sampled from resume_categories.CATEGORY_SKILLS (with some
   cross-category noise skills mixed in, since real resumes rarely have
   perfectly pure skill sets) for the TF-IDF category classifier.

Run with: python generate_training_data.py
"""
import random

import pandas as pd

from resume_categories import CATEGORY_SKILLS
from scoring import compute_score

N_SCORE_ROWS = 4000
N_DOCS_PER_CATEGORY = 300
SCORE_OUTPUT_PATH = "score_training_data.csv"
CATEGORY_OUTPUT_PATH = "category_training_data.csv"

ALL_SKILLS = sorted({skill for skills in CATEGORY_SKILLS.values() for skill in skills})


def generate_score_data(rng):
    rows = []
    for _ in range(N_SCORE_ROWS):
        skill_count = rng.randint(0, 14)
        technical_depth_pct = rng.uniform(0, 100)
        project_count = rng.randint(0, 8)
        experience_years = rng.uniform(0, 12)
        has_education = rng.random() < 0.75
        has_certification = rng.random() < 0.5

        score = compute_score(
            skill_count, technical_depth_pct, project_count, experience_years,
            has_education, has_certification,
        )
        score = max(0, min(100, score + rng.gauss(0, 1.5)))
        score = round(score / 5) * 5

        rows.append({
            "skill_count": skill_count,
            "technical_depth_pct": round(technical_depth_pct, 1),
            "project_count": project_count,
            "experience_years": round(experience_years, 1),
            "has_education": int(has_education),
            "has_certification": int(has_certification),
            "ai_score": score,
        })
    return pd.DataFrame(rows)


def generate_category_data(rng):
    rows = []
    for category, skills in CATEGORY_SKILLS.items():
        for _ in range(N_DOCS_PER_CATEGORY):
            k = rng.randint(3, min(7, len(skills)))
            sampled = rng.sample(skills, k=k)

            if rng.random() < 0.3:
                # Exclude already-sampled skills so no duplicates appear in the doc.
                noise_pool = [s for s in ALL_SKILLS if s not in sampled]
                sampled += rng.sample(noise_pool, k=min(2, len(noise_pool)))

            rng.shuffle(sampled)
            rows.append({"skills_text": " ".join(sampled), "category": category})
    return pd.DataFrame(rows)


def main():
    rng = random.Random(42)

    score_df = generate_score_data(rng)
    score_df.to_csv(SCORE_OUTPUT_PATH, index=False)
    print(f"Wrote {len(score_df)} rows to {SCORE_OUTPUT_PATH}")

    category_df = generate_category_data(rng)
    category_df.to_csv(CATEGORY_OUTPUT_PATH, index=False)
    print(f"Wrote {len(category_df)} rows to {CATEGORY_OUTPUT_PATH}")


if __name__ == "__main__":
    main()
