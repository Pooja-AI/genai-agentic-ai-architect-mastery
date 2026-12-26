# Module 04 — Day 02: Document Ingestion & Parsing
**GenAI & Agentic AI Architect Mastery | 2/20 learning days prepared | 3 hours**

Today: source connectors, parsing heterogeneous files, normalization, structural provenance, scanned PDF detection and local OCR, source-version/ACL fingerprints, incremental ingestion and failure handling. Day 03 will chunk the parsed evidence.

1. Study learning-notes.md and mathematical-intuition.md.
2. Run the notebook (standalone; generates synthetic fixtures in temporary files), or examples.py and unittest.
3. Inspect samples/ and parsed-records.jsonl. No real company data; generated synthetic examples.
4. Review enterprise-architecture-case.md, revision-cheatsheet.md, interview-questions.md and assessment.md; separate answer key.
5. Update daily-tracker.md with actual study and score.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```
PDF extraction uses pypdf, DOCX uses python-docx, HTML uses lxml; reportlab and Pillow create fixtures; PyMuPDF renders pages for optional Tesseract CLI OCR. Tesseract system executable and English language data are optional (follow https://tesseract-ocr.github.io/tessdoc/Installation.html and configure PATH on Windows). Core parser detects empty image-only pages and quarantines by default. If Tesseract is installed in your system, `python examples.py --ocr` demonstrates OCR; otherwise the core lab still runs. OCR quality is not certified; review output. The fixture lab is not a hardened parser service or real connector/vector DB, and does not use any real credentials or internet. No embedding/chunking yet.
