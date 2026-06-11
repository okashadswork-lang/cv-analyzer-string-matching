# Intelligent CV Analyzer

A Flask-based web application that automates CV screening using three classical string-matching algorithms — **Brute Force**, **Rabin-Karp**, and **KMP** — to extract skills and rank candidates against job descriptions.

---

## 🚀 Features

- **Two analysis modes:** Single CV upload and Batch processing of entire directories
- **Three algorithms** with live performance comparison (execution time + character comparisons)
- **Supports PDF and DOCX** files with automated text extraction
- **Weighted scoring** — mandatory vs. preferred skills
- **Case-sensitive / insensitive** matching toggle
- **Pre-defined job descriptions:** Data Scientist, Web Developer, Software Tester
- Ranked results showing matched and missing keywords per candidate

---

## 🤖 Algorithms Implemented

| Algorithm | Preprocessing | Search Time | Best For |
|-----------|-------------|-------------|----------|
| Brute Force | None — O(0) | O(m × n) | Small files, few keywords |
| Rabin-Karp | O(m) | O(n + m) avg | Low collision environments |
| KMP | O(m) | O(n) | Large files, production use ✅ |

> **Conclusion:** KMP is the recommended algorithm for real-world use. In batch tests across 375 CVs, KMP completed in **2717ms** vs Brute Force at **3058ms**, with KMP's advantage growing significantly on larger documents.

---

## 📊 Experimental Results (375 CVs — Data Scientist Job)

| Algorithm | Total Comparisons | Total Time (ms) |
|-----------|------------------|-----------------|
| KMP | 16,536,300 | 2,717 |
| Rabin-Karp | 16,047,630 | 6,738 |
| Brute Force | 16,499,774 | 3,058 |

---

## 🛠 Tech Stack

- **Backend:** Python, Flask
- **Text Extraction:** PyPDF2, python-docx
- **Visualization:** Matplotlib, Pandas
- **Frontend:** Bootstrap 5, Bootstrap Icons

---

## ⚙️ Installation & Running

```bash
# 1. Clone the repo
git clone https://github.com/okashadswork-lang/cv-analyzer-string-matching.git
cd cv-analyzer-string-matching

# 2. Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Then open your browser at `http://127.0.0.1:5000`

---

## 📁 Project Structure

```
CV_Analyzer/
├── app.py                  # Main Flask application
├── algorithms/
│   ├── brute_force.py      # Brute Force implementation
│   ├── rabin_karp.py       # Rabin-Karp implementation
│   └── kmp.py              # KMP implementation
├── templates/              # HTML templates
├── static/                 # CSS, JS, charts
├── job_descriptions/       # Predefined job description files
├── requirements.txt
└── README.md
```

---

## 👤 Author

**Okasha Yamin** — [@okashadswork-lang](https://github.com/okashadswork-lang)
