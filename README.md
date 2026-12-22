# ABHYAS V3
**Your Exams. Decoded.**

A first functional foundation for evidence-led revision prioritisation.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Included
- Board, class, subject and exam setup
- Syllabus topic input
- PDF, DOCX and TXT text extraction
- Topic-level relative priority ranking
- PDF export of the top 10
- Midnight Navy, Electric Blue, White, Cool Light Blue and Slate theme

## Not included yet
AI semantic matching, official curriculum web research, OCR, verified exam weightage, competency-based practice generation and sourced similar-question matching. This is a starter MVP, not a reliable exam prediction engine. Review the evidence and ranking before relying on it. Scanned PDFs may not yield text.
