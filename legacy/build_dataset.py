"""
Recomputes AI Score and Recruiter Decision for every row in
AI_Resume_Screening.csv using the skill-match-driven formula in scoring.py,
instead of the dataset's original labels (which barely depended on skills
at all and were dominated by Experience/Projects). Candidate attributes
(Name, Skills, Experience, Education, Certifications, Job Role, Salary,
Projects) are left untouched.

Run with: python build_dataset.py
"""
import shutil

import pandas as pd

from role_skills import skill_match_stats
from scoring import compute_decision, compute_score

CSV_PATH = "AI_Resume_Screening.csv"
BACKUP_PATH = "AI_Resume_Screening.original.csv"


def recompute_row(row):
    skills = [s.strip() for s in row["Skills"].split(",") if s.strip()]
    stats = skill_match_stats(row["Job Role"], skills)
    score = compute_score(
        skill_match_pct=stats["match_pct"],
        experience_years=row["Experience (Years)"],
        education=row["Education"],
        certification=row["Certifications"],
    )
    return score, compute_decision(score)


def main():
    shutil.copy(CSV_PATH, BACKUP_PATH)

    df = pd.read_csv(CSV_PATH)
    results = df.apply(recompute_row, axis=1, result_type="expand")
    df["AI Score (0-100)"] = results[0]
    df["Recruiter Decision"] = results[1]

    df.to_csv(CSV_PATH, index=False)
    print(f"Backed up original labels to {BACKUP_PATH}")
    print(f"Recomputed AI Score / Recruiter Decision for {len(df)} rows")
    print(df["Recruiter Decision"].value_counts())


if __name__ == "__main__":
    main()
