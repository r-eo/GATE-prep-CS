# GATE CS 2027 Preparation Platform

A local-first FastAPI + vanilla HTML/CSS/JS study workspace for GATE Computer Science 2027 preparation, featuring:

- **Standalone Revision Notes** (`notes.html`): Priority-grouped, variable-level formula cards (with twists and partial-formula uses), niche sub-topics, exam traps, quick worked examples, and 92 curated YouTube lecture links across all 22 chapters.
- **Official Chapter PYQs** (`pyqs.html`): Structured 1987–2026 question bank (`3,823` items across 12 subjects / 22 chapters) with MCQ, MSQ, NAT-range, and subjective handling.
- **Practice Drills** (`workout.html`): `2,183` solver-verified practice questions with 4-part worked derivations.
- **10-Test Full-Length Mock Series** (`mocks.html`): Blind TCS iON-style mock exams (`65` Qs, `100` marks, `180` min each; `650` unique questions, `0` duplicates), scientific calculator, question palette, and subject/section reports.
- **Grounded Gemini AI Mentor** (`/api/ai/ask`): Optional local TF-IDF RAG (`6,573` indexed chunks) backed by the Google Gemini API (`google-genai` Interactions API), with `localStorage`-saved answer history and automatic offline fallback.
- **Offline-first rendering**: Local bundled KaTeX and DOMPurify under `public/assets/vendor/`.

## Local Setup

1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and add your own Gemini API key(s) if you want live AI Mentor responses (optional; offline fallback works without keys):
   ```bash
   cp .env.example .env
   ```
3. Start the server:
   ```bash
   python -m uvicorn server.main:app --host 127.0.0.1 --port 8000
   ```
4. Open `http://127.0.0.1:8000` in your browser.

> **Note:** Raw source PDFs and extracted image assets (`public/assets/q_images/`, `public/assets/study_pages/`) are intentionally excluded from git via `.gitignore`. Place local source PDFs in `filter-vols/` and run `python scripts/extract_filter_vols.py` to regenerate local image assets.

## Tests & Linting

```bash
python -m pytest tests -v
python -m ruff check server tests scripts/extract_filter_vols.py scripts/build_mock_series.py
```

## License

Copyright (c) 2026 r-eo. **All Rights Reserved.**
No copying, redistribution, modification, or commercial use is permitted without explicit written permission. See [LICENSE](LICENSE) for full terms and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for bundled open-source assets.
