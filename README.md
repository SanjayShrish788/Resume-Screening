# 🤖 AI Resume Screening

> **An intelligent, ML-powered resume screening tool that parses, scores, and classifies candidate resumes — no job description required.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.x-black?logo=flask)](https://flask.palletsprojects.com)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange?logo=scikitlearn)](https://scikit-learn.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📸 Screenshots

### Upload Page
![Upload Page](docs/images/upload_page.png)

### Screening Result
![Result Page](docs/images/result_page.png)

---

## 🧠 How It Works

![Architecture](docs/images/architecture.png)

1. **Upload** a resume in PDF, DOCX, or TXT format.
2. **Text Extraction** — `pdfplumber` (PDFs) or `python-docx` (DOCX) extracts all readable text.
3. **NLP Parsing** — regex and word-boundary matching extract:
   - Technical skills (against a curated vocabulary of 80+ skills)
   - Education degrees
   - Certifications
   - Years of experience
   - Projects section with technical depth analysis
4. **Category Classification** — a TF-IDF + Logistic Regression pipeline predicts the candidate's best-fit role from their detected skills.
5. **Score Prediction** — a Random Forest Regressor outputs an AI Score (0–100) based on skill breadth, project depth, project count, experience, education, and certifications.
6. **Verdict** — the score maps to one of three hiring decisions: **Shortlist**, **Hold for Review**, or **Reject**.

---

## ✨ Features

| Feature | Details |
|---|---|
| 📄 Multi-format Support | PDF, DOCX, TXT |
| 🔍 Skill Detection | 80+ technologies across languages, frameworks, cloud, ML, databases, DevOps, security & design |
| 🏷️ Role Classification | 9 categories: Data Scientist, ML Engineer, Software Engineer, Web Developer, DevOps, and more |
| 📊 AI Score (0–100) | Weighted model — project depth (35%), skill breadth (30%), project count (15%), experience (10%), education (5%), certifications (5%) |
| 📋 Resume Health Checklist | Instantly flags missing sections (skills, projects, education, certifications, experience) |
| 🔬 Project Depth Analysis | Measures technical density and description richness within the Projects section |
| 🌐 Drag & Drop Upload | Cross-browser compatible (Chrome, Firefox, Safari) |
| ⚡ No Job Description Needed | Scoring is purely resume-intrinsic — no external job post required |

---

## 🗂️ Project Structure

```
Resume-Screening/
├── app.py                    # Flask app — routes, model loading, prediction pipeline
├── resume_parser.py          # Text extraction (PDF/DOCX/TXT) + NLP parsing
├── project_relevance.py      # Projects section extraction & technical depth scoring
├── scoring.py                # Weighted scoring formula + verdict thresholds
├── text_sections.py          # Heading-based section extractor (shared utility)
├── skills_vocabulary.py      # 80+ recognized technical skills
├── resume_categories.py      # Skill sets per job category (for classifier training)
├── generate_training_data.py # Synthetic training data generator
├── train_model.py            # Trains score regressor + category classifier
├── requirements.txt
├── model/
│   ├── score_regressor.joblib       # Trained Random Forest regressor
│   └── category_classifier.joblib   # Trained TF-IDF + Logistic Regression pipeline
├── templates/
│   ├── base.html
│   ├── index.html            # Upload page
│   └── result.html           # Results page
└── static/
    └── style.css
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/SanjayShrish788/Resume-Screening.git
cd Resume-Screening
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Train the Models

> Skip this step if `model/` already contains `.joblib` files.

```bash
python generate_training_data.py   # generates score_training_data.csv & category_training_data.csv
python train_model.py              # trains both models and saves them to model/
```

### 4. Run the App

```bash
python app.py
```

Then open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

> **Optional:** Set a `SECRET_KEY` environment variable for stable sessions:
> ```bash
> # Windows PowerShell
> $env:SECRET_KEY = "your-secret-key-here"
> python app.py
> ```

---

## 📊 Scoring Model

The AI Score is a weighted combination of six resume signals:

| Signal | Weight | How Measured |
|---|---|---|
| Project Technical Depth | **35%** | Skill density × description richness in the Projects section |
| Skill Breadth | **30%** | Number of recognized skills (capped at 10) |
| Project Count | **15%** | Number of distinct projects (capped at 5) |
| Years of Experience | **10%** | First `N+ years` mention in the document |
| Education | **5%** | Presence of a recognized degree |
| Certifications | **5%** | Presence of certifications section or inline mentions |

### Verdict Thresholds

| Score | Verdict |
|---|---|
| ≥ 70 | ✅ **Shortlist** |
| 45 – 69 | 🟡 **Hold for Review** |
| < 45 | ❌ **Reject** |

---

## 🏷️ Supported Job Categories

The classifier predicts which of these 9 categories best matches the detected skill set:

- 🤖 AI Researcher
- 📈 Data Scientist
- ⚙️ Machine Learning Engineer
- 🔧 Data Engineer
- 🚀 DevOps Engineer
- 🔒 Cybersecurity Analyst
- 💻 Software Engineer
- 🌐 Web Developer
- 🎨 UI/UX Designer

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Web Framework | [Flask](https://flask.palletsprojects.com) |
| ML Models | [scikit-learn](https://scikit-learn.org) (Random Forest, Logistic Regression, TF-IDF) |
| PDF Parsing | [pdfplumber](https://github.com/jsvine/pdfplumber) |
| DOCX Parsing | [python-docx](https://python-docx.readthedocs.io) |
| Data Processing | [pandas](https://pandas.pydata.org), [NumPy](https://numpy.org) |
| Model Persistence | [joblib](https://joblib.readthedocs.io) |
| Frontend | HTML5, Vanilla CSS, Vanilla JS |

---

## 📁 Supported File Formats

| Format | Parser Used |
|---|---|
| `.pdf` | pdfplumber |
| `.docx` | python-docx |
| `.txt` | Built-in UTF-8 decode |

---

## ⚙️ Configuration

Key constants you can tune:

| File | Constant | Default | Effect |
|---|---|---|---|
| `scoring.py` | `SHORTLIST_THRESHOLD` | `70` | Minimum score for Shortlist |
| `scoring.py` | `HOLD_THRESHOLD` | `45` | Minimum score for Hold |
| `scoring.py` | `MAX_SKILLS` | `10` | Skill count ceiling |
| `project_relevance.py` | `MAX_DISTINCT_SKILLS` | `6` | Skills cap in projects |
| `project_relevance.py` | `TARGET_WORDS_PER_PROJECT` | `40` | Expected word count per project |
| `app.py` | `TOP_CATEGORIES_SHOWN` | `3` | How many role predictions to display |

---

## 🤝 Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

## 👤 Author

**Sanjay Shrish**  
GitHub: [@SanjayShrish788](https://github.com/SanjayShrish788)
