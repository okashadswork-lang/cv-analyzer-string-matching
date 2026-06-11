# Intelligent CV Analyzer (Web)

This is a minimal Flask-based web application demonstrating the use of three string matching algorithms (Brute Force, Rabin-Karp, KMP) to extract skills from CVs and compare them to job description keywords.

Quick start (Windows PowerShell):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python code\webapp\app.py
```

Open http://127.0.0.1:5000 in your browser. Upload CV files (txt/docx/pdf) and paste job keywords or upload a job description file.

Files created:
- `code/webapp/` - Flask app and logic
- `dataset/job_descriptions/` - sample job descriptions

Next steps: run experiments with multiple CVs and compare algorithm performance.
