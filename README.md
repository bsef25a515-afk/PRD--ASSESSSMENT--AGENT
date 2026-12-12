# PRD Assessment Agent — Localhost Web App

## Requirements
Install Python 3.11+, VS Code and Ollama:
- https://www.python.org/downloads/
- https://code.visualstudio.com/
- https://ollama.com/download

Download the model:
```powershell
ollama pull llama3.2
```

## Run on Windows PowerShell
Open this folder in VS Code, then Terminal > New Terminal:
```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open the URL printed in the terminal, normally http://localhost:8501.
Keep Ollama running in the background. Upload a DOCX, PDF, TXT or MD PRD and click Assess PRD.

## Test
Upload `sample_prd.md` first. Check the three outputs against its deliberately planted flaws.

## Notes
- The web interface is a local Streamlit app; AI inference runs through Ollama on this computer.
- Scanned PDFs require OCR, not included here.
- Product-market fit is assessed using evidence in the PRD; this starter does not independently research customers or markets.
- Human review is required; model scores are judgments, not guaranteed facts.
