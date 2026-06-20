import io
import logging
import os
import sys

import joblib
import pandas as pd
from flask import Flask, flash, redirect, render_template, request, url_for

from project_relevance import compute_project_depth, extract_projects_section
from resume_parser import extract_text, parse_resume
from scoring import compute_verdict
from skills_vocabulary import SKILL_VOCABULARY

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}
MODEL_DIR = "model"
SCORE_FEATURE_COLUMNS = [
    "skill_count", "technical_depth_pct", "project_count",
    "experience_years", "has_education", "has_certification",
]
TOP_CATEGORIES_SHOWN = 3

app = Flask(__name__)
# Read secret key from env; fall back to a random dev key with a clear warning.
_secret_key = os.environ.get("SECRET_KEY")
if not _secret_key:
    import secrets
    _secret_key = secrets.token_hex(32)
    logging.warning(
        "SECRET_KEY env var not set — using a random key. "
        "Sessions will be invalidated on every restart."
    )
app.secret_key = _secret_key

# Load models once at startup; fail loudly with a human-readable message.
try:
    score_regressor = joblib.load(os.path.join(MODEL_DIR, "score_regressor.joblib"))
    category_classifier = joblib.load(os.path.join(MODEL_DIR, "category_classifier.joblib"))
except FileNotFoundError as exc:
    sys.exit(
        f"[ERROR] Could not load model file: {exc}\n"
        "Run 'python generate_training_data.py' then 'python train_model.py' first."
    )


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def predict_categories(skills):
    skills_text = " ".join(skills)
    proba = category_classifier.predict_proba([skills_text])[0]
    ranked = sorted(zip(category_classifier.classes_, proba), key=lambda pair: pair[1], reverse=True)
    return [{"category": cat, "confidence": round(p * 100, 1)} for cat, p in ranked[:TOP_CATEGORIES_SHOWN]]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    uploaded_file = request.files.get("resume")

    if not uploaded_file or uploaded_file.filename == "":
        flash("Please choose a resume file to upload.")
        return redirect(url_for("index"))

    if not allowed_file(uploaded_file.filename):
        flash("Unsupported file type. Please upload a PDF, DOCX, or TXT resume.")
        return redirect(url_for("index"))

    try:
        text = extract_text(io.BytesIO(uploaded_file.read()), uploaded_file.filename)
    except Exception as exc:
        logging.exception("Failed to extract text from uploaded file: %s", exc)
        flash("Could not read that file. Please upload a valid PDF, DOCX, or TXT resume.")
        return redirect(url_for("index"))

    if not text.strip():
        flash("No readable text found in that resume. Try a different file.")
        return redirect(url_for("index"))

    parsed = parse_resume(text)
    projects_section = extract_projects_section(text)
    project_info = compute_project_depth(SKILL_VOCABULARY, projects_section)

    has_education = bool(parsed["education"])
    has_certification = bool(parsed["certifications"])

    features = pd.DataFrame([{
        "skill_count": len(parsed["skills"]),
        "technical_depth_pct": project_info["technical_depth_pct"],
        "project_count": project_info["project_count"],
        "experience_years": parsed["experience_years"],
        "has_education": int(has_education),
        "has_certification": int(has_certification),
    }], columns=SCORE_FEATURE_COLUMNS)

    ai_score = round(float(score_regressor.predict(features)[0]), 1)
    ai_score = max(0.0, min(100.0, ai_score))
    verdict = compute_verdict(ai_score)

    categories = predict_categories(parsed["skills"])

    checklist = {
        "has_skills": bool(parsed["skills"]),
        "has_projects": project_info["project_count"] > 0,
        "has_education": has_education,
        "has_certification": has_certification,
        "has_experience": parsed["experience_years"] > 0,
    }

    return render_template(
        "result.html",
        filename=uploaded_file.filename,
        ai_score=ai_score,
        verdict=verdict,
        categories=categories,
        parsed=parsed,
        project_info=project_info,
        projects_section=projects_section,
        checklist=checklist,
    )


if __name__ == "__main__":
    app.run(debug=True)
