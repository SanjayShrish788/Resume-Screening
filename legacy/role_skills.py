"""
Skill-matching utilities. ROLE_PRESETS are convenience starting points the
UI can use to prefill the required-skills field — the company can edit or
replace the list freely, since screening always runs against whatever
skills were actually submitted with the job requirement, not a fixed
taxonomy.
"""

ROLE_PRESETS = {
    "AI Researcher": ["NLP", "Python", "Pytorch", "TensorFlow"],
    "Cybersecurity Analyst": ["Cybersecurity", "Ethical Hacking", "Linux", "Networking"],
    "Data Scientist": ["Deep Learning", "Machine Learning", "Python", "SQL"],
    "Software Engineer": ["C++", "Java", "React", "SQL"],
    "Machine Learning Engineer": ["Python", "Machine Learning", "Deep Learning", "TensorFlow",
                                  "Pytorch", "SQL", "Docker", "Kubernetes", "AWS", "MLOps"],
    "Data Engineer": ["Python", "SQL", "Spark", "Airflow", "Kafka", "AWS", "Docker", "ETL", "Hadoop"],
    "DevOps Engineer": ["Linux", "Docker", "Kubernetes", "AWS", "Jenkins", "Terraform",
                         "Python", "Networking"],
}


def parse_skill_list(raw_text):
    return [s.strip() for s in raw_text.split(",") if s.strip()]


def skill_match_stats(required_skills, candidate_skills):
    candidate_set = set(candidate_skills)
    required_set = set(required_skills)

    matched = [s for s in required_skills if s in candidate_set]
    missing = [s for s in required_skills if s not in candidate_set]
    extra = [s for s in candidate_skills if s not in required_set]
    match_pct = round(len(matched) / len(required_skills) * 100, 1) if required_skills else 100.0

    return {"matched": matched, "missing": missing, "extra": extra, "match_pct": match_pct}
