import json
import re
import urllib.request
from pathlib import Path
from docx import Document
from pypdf import PdfReader

MODEL = "llama3.2"
OLLAMA_URL = "http://localhost:11434/api/chat"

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
        text = "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    else:
        raise ValueError("Use DOCX, PDF, TXT or MD.")
    if not text.strip():
        raise ValueError("No readable text found. Scanned PDFs need OCR.")
    return text

def ask_model(prd_text):
    prompt = Path(__file__).with_name("system_prompt.md").read_text(encoding="utf-8")
    payload = {
        "model": MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": "Assess this PRD. Return all three marked deliverables.\n\n" + prd_text}
        ],
        "options": {"temperature": 0.2, "num_ctx": 8192, "num_predict": 8192}
    }
    req = urllib.request.Request(
        OLLAMA_URL, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=600) as response:
        return json.loads(response.read().decode())["message"]["content"]

def section(answer, start, end):
    match = re.search(re.escape(start) + r"(.*?)" + re.escape(end), answer, re.S)
    return match.group(1).strip() if match else ""
