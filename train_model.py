"""
Trains the two models behind the screening result:
  1. A regressor predicting the overall AI Score (0-100) from resume
     signals: skill_count, technical_depth_pct, project_count,
     experience_years, has_education, has_certification.
  2. A TF-IDF + Logistic Regression text classifier predicting the
     candidate's best-fit resume category from their detected skills.

Run generate_training_data.py first if the CSVs don't exist.

Run with: python train_model.py
"""
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

MODEL_DIR = "model"
SCORE_FEATURE_COLUMNS = [
    "skill_count", "technical_depth_pct", "project_count",
    "experience_years", "has_education", "has_certification",
]


def train_score_regressor():
    df = pd.read_csv("score_training_data.csv")
    X = df[SCORE_FEATURE_COLUMNS]
    y = df["ai_score"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    reg = RandomForestRegressor(n_estimators=200, random_state=42)
    reg.fit(X_train, y_train)
    pred = reg.predict(X_test)
    print(f"[Score regressor] R2={r2_score(y_test, pred):.3f} MAE={mean_absolute_error(y_test, pred):.3f}")

    joblib.dump(reg, f"{MODEL_DIR}/score_regressor.joblib")


def train_category_classifier():
    df = pd.read_csv("category_training_data.csv")
    X = df["skills_text"]
    y = df["category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = Pipeline(steps=[
        ("tfidf", TfidfVectorizer()),
        ("clf", LogisticRegression(max_iter=1000)),
    ])
    pipeline.fit(X_train, y_train)
    pred = pipeline.predict(X_test)
    print(f"[Category classifier] accuracy={accuracy_score(y_test, pred):.3f} "
          f"f1={f1_score(y_test, pred, average='macro'):.3f}")

    joblib.dump(pipeline, f"{MODEL_DIR}/category_classifier.joblib")


if __name__ == "__main__":
    train_score_regressor()
    train_category_classifier()
    print(f"Saved models to {MODEL_DIR}/")
