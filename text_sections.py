"""
Shared heading-based section extraction: find a heading line matching a
keyword pattern, and return everything up to the next recognized section
heading. Used for both the "Projects" section (project_relevance.py) and
the "Certifications" section (resume_parser.py) — listing items under a
heading is a much more reliable signal than per-line keyword matching,
since not every certification line repeats the word "certificate".

Callers must supply their own next-heading pattern rather than relying on
one shared default: a short content line can innocently contain a generic
heading word (e.g. "Used core skills in this project"), so each section
type excludes whatever its own heading word is to avoid ending itself early.
"""
import re

MAX_HEADING_LEN = 60


def is_heading_line(line, keyword_pattern):
    # Strip surrounding whitespace and trailing colon first, then also strip
    # leading bullet markers (\u2022, -, *) so they don't cause false matches
    # inside bulleted lists or PDF-extracted headings like "\u2022 Projects".
    stripped = line.strip().rstrip(":").lstrip("-•* ")
    return bool(stripped) and len(stripped) <= MAX_HEADING_LEN and bool(keyword_pattern.search(stripped))


def extract_section(text, heading_pattern, next_heading_pattern):
    lines = text.splitlines()

    start = None
    for i, line in enumerate(lines):
        if is_heading_line(line, heading_pattern):
            start = i + 1
            break
    if start is None:
        return ""

    end = len(lines)
    for i in range(start, len(lines)):
        if is_heading_line(lines[i], next_heading_pattern):
            end = i
            break

    return "\n".join(lines[start:end]).strip()
