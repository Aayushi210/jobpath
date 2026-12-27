"""Reads uploaded resumes (PDF, DOCX, TXT) and picks out details the user can confirm."""
import io
import re
import zipfile

from .skills import find_skills

MAX_BYTES = 5 * 1024 * 1024


class ResumeError(Exception):
    pass


def extract_text(filename: str, data: bytes) -> str:
    if len(data) > MAX_BYTES:
        raise ResumeError("The file is over 5 MB. Export a smaller PDF and upload that.")
    ext = filename.rsplit(".", 1)[-1].lower()
    try:
        if ext == "pdf":
            from pypdf import PdfReader
            text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages[:15])
        elif ext == "docx":
            if sum(i.file_size for i in zipfile.ZipFile(io.BytesIO(data)).infolist()) > 50_000_000:
                raise ResumeError("This Word file is too large to read. Upload a PDF instead.")
            from docx import Document
            d = Document(io.BytesIO(data))
            text = "\n".join([p.text for p in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells])
        elif ext == "txt":
            text = data.decode("utf-8", "replace")
        else:
            raise ResumeError("Upload a PDF, Word (.docx) or text file.")
    except ResumeError:
        raise
    except Exception:
        raise ResumeError("This file could not be opened. Check that it is not password-protected, or paste the text instead.")
    text = re.sub(r"[ \t]+", " ", text.replace("\x00", "")).strip()
    if len(text) < 80:
        raise ResumeError("No readable text was found. Scanned resumes are pictures, so paste the text instead.")
    return text[:40000]


def details(text: str) -> dict:
    def first(p):
        m = re.search(p, text, re.I)
        return m.group(0).strip().rstrip(".,/)") if m else ""

    years = re.search(r"(\d{1,2}(?:\.\d)?)\s*\+?\s*(?:years|yrs)", text, re.I)
    return {
        "skills": find_skills(re.sub(r"\S+\.(?:com|in|io|org|net)/\S*", " ", text)),  # a github.com link is not a skill
        "answers": {k: v for k, v in {
            "phone": first(r"(?<!\d)(?:\+\d{1,3}[ -]?)?\d{5}[ -]?\d{5}(?!\d)"),
            "linkedin": first(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[\w%-]+"),
            "portfolio": first(r"(?:https?://)?(?:www\.)?github\.com/[\w-]+"),
            "experience": years.group(1) if years else "",
        }.items() if v},
    }
