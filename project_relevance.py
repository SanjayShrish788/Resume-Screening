"""
Extracts the "Projects" section of a resume and scores how technically
substantial it is — how many distinct recognized technical skills are
actually demonstrated while describing the work, and how detailed the
write-ups are. This is deliberately not relative to a single fixed
target list: it's a general read on technical depth, scored against the
full skills vocabulary.
"""
import re

from text_sections import extract_section

PROJECT_HEADING_WORD = re.compile(r"\bprojects?\b", re.IGNORECASE)
NEXT_SECTION_AFTER_PROJECTS = re.compile(
    r"\b(experience|education|certifications?|certificates?|achievements?|publications?|awards?|"
    r"summary|objective|contact)\b",
    re.IGNORECASE,
)
_BULLET_LINE = re.compile(r"^(\s*)[-•*]\s+\S")
_STARTS_LOWERCASE = re.compile(r"^\s*[a-z]")

MAX_DISTINCT_SKILLS = 6
TARGET_WORDS_PER_PROJECT = 40
SKILL_DENSITY_WEIGHT = 0.65
DESCRIPTION_RICHNESS_WEIGHT = 0.35


def _classify_line(line):
    """
    'bullet' = a detail point. 'title' = a real new heading (non-bullet,
    starts uppercase/digit/symbol). 'continuation' = the wrapped tail of a
    sentence that started on a previous bullet line — PDF text extraction
    often wraps one bullet across several physical lines with no marker on
    the later ones, and those wraps reliably start lowercase since they're
    mid-sentence, unlike a real title.
    """
    if _BULLET_LINE.match(line):
        return "bullet"
    if _STARTS_LOWERCASE.match(line):
        return "continuation"
    return "title"


def extract_projects_section(text):
    section = extract_section(text, PROJECT_HEADING_WORD, NEXT_SECTION_AFTER_PROJECTS)
    return "\n".join(_trim_leading_non_project_lines(section.splitlines())).strip()


def _trim_leading_non_project_lines(lines):
    """
    A combined "Skills and Projects" heading means the section starts with
    skill-category lines (e.g. "Programming: Python, Java") before any real
    project content begins. Find the first line that's actually a project
    title — i.e. a non-bullet line confirmed by a bullet appearing before
    the next non-bullet line — and drop everything before it. If nothing
    looks bulleted at all, there's nothing reliable to trim, so leave as-is.
    """
    non_empty = [line for line in lines if line.strip()]
    if not any(_BULLET_LINE.match(line) for line in non_empty):
        return lines

    pending_start = None
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        if _BULLET_LINE.match(line):
            if pending_start is not None:
                return lines[pending_start:]
        else:
            pending_start = i

    return lines


def count_projects(section_text):
    """
    A project entry is usually one title/header line followed by several
    detail bullets describing it — so detail bullets, and any leading
    skill-listing lines, must NOT be counted as separate projects.
      1. Blank-line-separated blocks (most common format) -> one per block.
      2. Mixed bullet/non-bullet lines -> count non-bullet lines that are
         actually confirmed as a title by a bullet appearing before the
         next non-bullet line (skips skill-category lines and wrapped
         continuation text that's never followed by a bullet).
      3. Every line is a bullet (no titles) -> count only the shallowest
         indentation level, treating deeper-indented bullets as sub-details.
      4. No bullets anywhere -> guess one project per two lines.
    """
    if not section_text.strip():
        return 0

    blocks = [b.strip() for b in re.split(r"\n\s*\n", section_text) if b.strip()]
    if len(blocks) > 1:
        return len(blocks)

    lines = [line for line in section_text.splitlines() if line.strip()]
    if not lines:
        return 0

    classes = [_classify_line(line) for line in lines]

    if all(c == "bullet" for c in classes):
        indents = [len(_BULLET_LINE.match(line).group(1)) for line in lines]
        min_indent = min(indents)
        top_level_count = sum(1 for i in indents if i == min_indent)
        return top_level_count if top_level_count else len(lines)

    if not any(c == "bullet" for c in classes):
        title_count = classes.count("title")
        return title_count if title_count else max(1, len(lines) // 2)

    count = 0
    pending_title = False
    for cls in classes:
        if cls == "bullet":
            if pending_title:
                count += 1
                pending_title = False
        elif cls == "title":
            pending_title = True
        # "continuation" lines are ignored: they neither confirm nor reset pending_title
    return count if count else classes.count("title")


def _skills_mentioned(text, skills):
    text_lower = text.lower()
    found = []
    for skill in skills:
        pattern = r"(?<![A-Za-z0-9])" + re.escape(skill.lower()) + r"(?![A-Za-z0-9])"
        if re.search(pattern, text_lower):
            found.append(skill)
    return found


def compute_project_depth(skill_vocabulary, projects_text):
    project_count = count_projects(projects_text)

    if not projects_text.strip():
        return {"technical_depth_pct": 0.0, "project_count": 0, "skills_demonstrated": []}

    skills_demonstrated = _skills_mentioned(projects_text, skill_vocabulary)
    skill_density_pct = min(len(skills_demonstrated) / MAX_DISTINCT_SKILLS, 1.0) * 100

    word_count = len(projects_text.split())
    # If no projects were counted, richness contributes nothing \u2014 avoid
    # dividing by zero or inflating the score with raw word count.
    if project_count:
        avg_words_per_project = word_count / project_count
        richness_pct = min(avg_words_per_project / TARGET_WORDS_PER_PROJECT, 1.0) * 100
    else:
        richness_pct = 0.0

    technical_depth_pct = round(
        SKILL_DENSITY_WEIGHT * skill_density_pct + DESCRIPTION_RICHNESS_WEIGHT * richness_pct, 1
    )

    return {
        "technical_depth_pct": technical_depth_pct,
        "project_count": project_count,
        "skills_demonstrated": skills_demonstrated,
    }
