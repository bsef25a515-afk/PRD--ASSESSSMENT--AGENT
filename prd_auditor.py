
import json
import re
import os
import urllib.request
import urllib.error
from pathlib import Path

import streamlit as st
from docx import Document
from pypdf import PdfReader

MODEL = "openai/gpt-oss-120b"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def read_prd(path):
    path = Path(path)
    ext = path.suffix.lower()

    if ext in (".txt", ".md"):
        text = path.read_text(encoding="utf-8")

    elif ext == ".docx":
        doc = Document(str(path))
        chunks = [p.text for p in doc.paragraphs if p.text.strip()]

        for table in doc.tables:
            for row in table.rows:
                chunks.append(" | ".join(c.text for c in row.cells))

        text = "\n".join(chunks)

    elif ext == ".pdf":
        text = "\n".join(
            page.extract_text() or ""
            for page in PdfReader(str(path)).pages
        )

    else:
        raise ValueError("Use DOCX, PDF, TXT or MD.")

    if not text.strip():
        raise ValueError("No readable text found. Scanned PDFs need OCR.")

    return text


def ask_model(prd_text):
    prompt = Path(__file__).with_name(
        "system_prompt.md"
    ).read_text(encoding="utf-8")

    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except Exception:
        api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing. Configure Streamlit Secrets."
        )

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": prompt},
            {
                "role": "user",
                "content": (
                    "Assess this PRD. Return all three marked deliverables.\n\n"
                    + prd_text
                )
            }
        ],
        "temperature": 0.2,
        "max_completion_tokens": 8192
    }

    req = urllib.request.Request(
        GROQ_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "PRD-Assessment-Agent/1.0"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=600) as response:
            result = json.loads(response.read().decode("utf-8"))

    except urllib.error.HTTPError as e:
        error_details = e.read().decode(
            "utf-8", errors="replace"
        )
        raise RuntimeError(
            f"Groq API error ({e.code}): {error_details}"
        ) from e

    return result["choices"][0]["message"]["content"]


def section(answer, start, end):
    match = re.search(
        re.escape(start) + r"(.*?)" + re.escape(end),
        answer,
        re.S
    )

    return match.group(1).strip() if match else ""


