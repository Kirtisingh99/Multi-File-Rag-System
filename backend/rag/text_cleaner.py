"""Text cleaning.

Light-touch normalization applied to raw document text before chunking:
collapses excessive whitespace, normalizes line breaks, and strips control
characters. Kept intentionally simple to avoid destroying meaningful content.
"""

from __future__ import annotations

import re

# Matches 3+ consecutive newlines (paragraph gaps we want to collapse to 2).
_MULTI_NEWLINE = re.compile(r"\n{3,}")
# Matches runs of spaces/tabs.
_MULTI_SPACE = re.compile(r"[ \t]{2,}")
# Matches non-printable control characters (except newline/tab).
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def clean_text(text: str) -> str:
    """Normalize whitespace and remove control characters from text."""
    if not text:
        return ""

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _CONTROL_CHARS.sub("", text)
    text = _MULTI_SPACE.sub(" ", text)
    text = _MULTI_NEWLINE.sub("\n\n", text)

    # Trim trailing spaces on each line.
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    return text.strip()
