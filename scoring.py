"""
Ground-truth formula for the resume-strength model. Every signal comes
from the resume itself — there's no external job requirement to gate
against. Project depth (how technical and substantial the candidate's
projects are) and skill breadth carry the most weight; experience,
education and certifications are secondary signals.
"""

SHORTLIST_THRESHOLD = 70
HOLD_THRESHOLD = 45

MAX_SKILLS = 10
MAX_PROJECTS = 5
MAX_EXPERIENCE_YEARS = 8

SKILL_BREADTH_WEIGHT = 0.30
PROJECT_DEPTH_WEIGHT = 0.35
PROJECT_COUNT_WEIGHT = 0.15
EXPERIENCE_WEIGHT = 0.10
EDUCATION_WEIGHT = 0.05
CERTIFICATION_WEIGHT = 0.05


def compute_score(skill_count, technical_depth_pct, project_count, experience_years,
                   has_education, has_certification):
    skill_breadth_score = min(skill_count / MAX_SKILLS, 1.0) * 100
    project_count_score = min(project_count / MAX_PROJECTS, 1.0) * 100
    experience_score = min(experience_years / MAX_EXPERIENCE_YEARS, 1.0) * 100
    education_score = 100 if has_education else 0
    certification_score = 100 if has_certification else 0

    raw_score = (
        SKILL_BREADTH_WEIGHT * skill_breadth_score
        + PROJECT_DEPTH_WEIGHT * technical_depth_pct
        + PROJECT_COUNT_WEIGHT * project_count_score
        + EXPERIENCE_WEIGHT * experience_score
        + EDUCATION_WEIGHT * education_score
        + CERTIFICATION_WEIGHT * certification_score
    )
    # No step-rounding here \u2014 keep the score smooth so the regressor learns a
    # continuous mapping. The app already rounds and clamps the predicted value.
    return max(0.0, min(100.0, raw_score))


def compute_verdict(score):
    if score >= SHORTLIST_THRESHOLD:
        return "Shortlist"
    if score >= HOLD_THRESHOLD:
        return "Hold for Review"
    return "Reject"
