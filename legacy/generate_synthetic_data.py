"""
Extends AI_Resume_Screening.csv with synthetic rows for new job roles so the
trained model has real signal for them, instead of just adding empty
dropdown options. Score/decision generation mirrors the patterns observed in
the original data: AI Score is driven mainly by experience (plus smaller
bonuses for skills/education/certification), rounded to the nearest 5, and
Recruiter Decision is deterministic on that score (Hire if score >= 65).

Run with: python generate_synthetic_data.py
"""
import random

import pandas as pd

CSV_PATH = "AI_Resume_Screening.csv"
ROWS_PER_ROLE = 150

EDUCATION_LEVELS = ["B.Sc", "B.Tech", "M.Tech", "MBA", "PhD"]
EDUCATION_BONUS = {"B.Sc": 0, "B.Tech": 2, "M.Tech": 4, "MBA": 3, "PhD": 5}
CERTIFICATIONS = ["None", "AWS Certified", "Google ML", "Deep Learning Specialization"]

FIRST_NAMES = ["James", "Mary", "Robert", "Patricia", "Michael", "Linda", "David", "Barbara",
               "Daniel", "Susan", "Karen", "Mark", "Laura", "Steven", "Sarah", "Kevin",
               "Nancy", "George", "Betty", "Edward"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
              "Rodriguez", "Martinez", "Wilson", "Anderson", "Taylor", "Moore", "Jackson",
              "Martin", "Lee", "Perez", "Thompson", "White"]

NEW_ROLES = {
    "Machine Learning Engineer": ["Python", "Machine Learning", "Deep Learning", "TensorFlow",
                                   "Pytorch", "SQL", "Docker", "Kubernetes", "AWS", "MLOps"],
    "Data Engineer": ["Python", "SQL", "Spark", "Airflow", "Kafka", "AWS", "Docker", "ETL", "Hadoop"],
    "DevOps Engineer": ["Linux", "Docker", "Kubernetes", "AWS", "Jenkins", "Terraform",
                         "Python", "Networking"],
}


def make_score(rng, experience, n_skills, education, certification):
    score = 40 + experience * 6 + n_skills * 3
    score += EDUCATION_BONUS[education]
    score += 0 if certification == "None" else 5
    score += rng.choice([-10, -5, 0, 5, 10])
    score = round(score / 5) * 5
    return max(15, min(100, score))


def generate_rows(rng, role, skill_pool, start_id):
    rows = []
    for i in range(ROWS_PER_ROLE):
        experience = rng.randint(0, 10)
        n_skills = rng.randint(2, 4)
        skills = rng.sample(skill_pool, k=min(n_skills, len(skill_pool)))
        education = rng.choice(EDUCATION_LEVELS)
        certification = rng.choice(CERTIFICATIONS)
        score = make_score(rng, experience, len(skills), education, certification)
        decision = "Hire" if score >= 65 else "Reject"
        rows.append({
            "Resume_ID": start_id + i,
            "Name": f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
            "Skills": ", ".join(skills),
            "Experience (Years)": experience,
            "Education": education,
            "Certifications": certification,
            "Job Role": role,
            "Recruiter Decision": decision,
            "Salary Expectation ($)": rng.randint(45000, 130000),
            "Projects Count": rng.randint(0, 9),
            "AI Score (0-100)": score,
        })
    return rows


def main():
    rng = random.Random(42)
    df = pd.read_csv(CSV_PATH)
    next_id = int(df["Resume_ID"].max()) + 1

    new_rows = []
    for role, skill_pool in NEW_ROLES.items():
        new_rows.extend(generate_rows(rng, role, skill_pool, next_id))
        next_id += ROWS_PER_ROLE

    combined = pd.concat([df, pd.DataFrame(new_rows)], ignore_index=True)
    combined.to_csv(CSV_PATH, index=False)
    print(f"Added {len(new_rows)} rows for roles: {', '.join(NEW_ROLES)}")
    print(f"Total rows now: {len(combined)}")


if __name__ == "__main__":
    main()
