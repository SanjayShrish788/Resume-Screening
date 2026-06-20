"""
Extracts plain text from an uploaded resume (PDF / DOCX / TXT) and pulls out
the signals the screening flow needs: which known technical skills appear
anywhere in the resume, education mentions, certification mentions, and
years of experience.
"""
import re

import docx
import pdfplumber

from skills_vocabulary import SKILL_VOCABULARY
from text_sections import extract_section

DEGREE_PATTERN = re.compile(
    r"\b(Ph\.?D|Doctorate|M\.?Tech|B\.?Tech|M\.?Sc|B\.?Sc|MBA|MCA|BCA|Bachelor'?s?|Master'?s?)\b",
    re.IGNORECASE,
)
CERTIFICATION_HEADING_WORD = re.compile(r"\bcertificat\w*\b", re.IGNORECASE)
CERTIFICATION_LINE_PATTERN = re.compile(r".*certif\w*.*", re.IGNORECASE)
NEXT_SECTION_AFTER_CERTIFICATIONS = re.compile(
    r"\b(experience|education|projects?|skills|achievements?|publications?|awards?|"
    r"summary|objective|contact)\b",
    re.IGNORECASE,
)
_BULLET_PREFIX = re.compile(r"^\s*[-•*]\s*")


def extract_text(file_stream, filename):
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return _extract_pdf_text(file_stream)
    if lower.endswith(".docx"):
        return _extract_docx_text(file_stream)
    if lower.endswith(".txt"):
        return file_stream.read().decode("utf-8", errors="ignore")
    raise ValueError("Unsupported file type. Please upload a PDF, DOCX, or TXT resume.")


def _extract_pdf_text(file_stream):
    text_parts = []
    with pdfplumber.open(file_stream) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)


def _extract_docx_text(file_stream):
    document = docx.Document(file_stream)
    return "\n".join(paragraph.text for paragraph in document.paragraphs)


def extract_skills(text, skills_to_check):
    text_lower = text.lower()
    found = []
    for skill in skills_to_check:
        pattern = r"(?<![A-Za-z0-9])" + re.escape(skill.lower()) + r"(?![A-Za-z0-9])"
        if re.search(pattern, text_lower):
            found.append(skill)
    return found


def extract_education(text):
    seen = []
    for match in DEGREE_PATTERN.findall(text):
        if match not in seen:
            seen.append(match)
    return seen


def extract_certifications(text):
    section = extract_section(text, CERTIFICATION_HEADING_WORD, NEXT_SECTION_AFTER_CERTIFICATIONS)
    if section.strip():
        lines = [_BULLET_PREFIX.sub("", line).strip() for line in section.splitlines() if line.strip()]
        return lines[:5]

    # No clear "Certifications" heading — fall back to scanning every line
    # for the word itself, which still catches inline mentions.
    lines = [line.strip() for line in text.splitlines() if CERTIFICATION_LINE_PATTERN.match(line.strip())]
    return lines[:5]


def extract_experience_years(text):
    # Use the FIRST match found (closest to the top of the document, i.e.
    # the actual experience section) rather than the max, which can be
    # inflated by hobby/side-project mentions further down.
    matches = re.findall(r"(\d+)\+?\s*(?:years|yrs)", text, flags=re.IGNORECASE)
    return int(matches[0]) if matches else 0


def parse_resume(text, skills_vocabulary=SKILL_VOCABULARY):
    return {
        "skills": extract_skills(text, skills_vocabulary),
        "education": extract_education(text),
        "certifications": extract_certifications(text),
        "experience_years": extract_experience_years(text),
    }
