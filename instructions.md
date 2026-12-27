# 🏗️ Agent Instructions: Build a Competitive Exam Preparation Platform

> **Purpose**: Step-by-step blueprint for a coding agent to build a full-stack exam preparation platform — modeled after the GATE CS 2027 Mastery Platform — for **any** competitive exam, certification, or course.
>
> **Reference Implementation**: `GATE2027/` codebase (FastAPI + vanilla HTML/CSS/JS + Gemini RAG)

---

## Table of Contents

1. [High-Level Architecture](#1-high-level-architecture)
2. [Prerequisites & Environment](#2-prerequisites--environment)
3. [Phase 1 — Syllabus Extraction & Subject Registry](#3-phase-1--syllabus-extraction--subject-registry)
4. [Phase 2 — Textbook Notes Generator](#4-phase-2--textbook-notes-generator)
5. [Phase 3 — Question Bank Builder Pipeline](#5-phase-3--question-bank-builder-pipeline)
6. [Phase 4 — FastAPI Backend Server](#6-phase-4--fastapi-backend-server)
7. [Phase 5 — RAG Engine (AI Mentor)](#7-phase-5--rag-engine-ai-mentor)
8. [Phase 6 — Frontend (Dashboard, Study, Workout)](#8-phase-6--frontend-dashboard-study-workout)
9. [Phase 7 — Validation, Testing & Launch](#9-phase-7--validation-testing--launch)
10. [Data Schemas (Exact JSON Contracts)](#10-data-schemas-exact-json-contracts)
11. [Adaptation Checklist (For Other Exams)](#11-adaptation-checklist-for-other-exams)

---

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        PROJECT ROOT                             │
├──────────┬──────────┬──────────┬──────────┬─────────────────────┤
│  public/ │ server/  │ scripts/ │  tests/  │  <Exam>_Syllabus.pdf│
│  (FE)    │  (BE)    │ (Build)  │  (QA)    │  syllabus_extracted │
├──────────┴──────────┴──────────┴──────────┴─────────────────────┤
│                                                                  │
│  public/                                                         │
│  ├── index.html          — Dashboard (subject grid + stats)      │
│  ├── study.html          — Textbook notes reader                 │
│  ├── workout.html        — Chapter-wise quiz engine              │
│  └── assets/                                                     │
│      ├── css/style.css   — Full design system                    │
│      └── js/                                                     │
│          ├── app.js      — SPA routing, API calls, quiz logic    │
│          └── calculator.js — (Optional) embedded calculator      │
│                                                                  │
│  server/                                                         │
│  ├── main.py             — FastAPI app (serves API + static)     │
│  ├── rag_engine.py       — TF-IDF retrieval + Gemini API         │
│  └── data/                                                       │
│      ├── subjects.json   — Subject registry manifest             │
│      ├── notes/          — One JSON per subject (notes)          │
│      └── questions/      — One JSON per subject (question bank)  │
│                                                                  │
│  scripts/                                                        │
│  ├── question_builders/                                          │
│  │   ├── core.py         — Shared question factory functions     │
│  │   ├── builder_<subject>.py — Per-subject question generator   │
│  │   └── smart_domain_synthesizer.py — Pattern variation engine  │
│  ├── build_all_175_questions.py  — Master orchestrator           │
│  └── notes_generator.py / notes_builder_*.py                    │
│                                                                  │
│  .env                    — GEMINI_API_KEY_1, _2, _3              │
└──────────────────────────────────────────────────────────────────┘
```

### Core Design Principles

| Principle | Implementation |
|-----------|---------------|
| **Offline-first** | All notes & questions are pre-generated JSON. The app works without internet. |
| **AI-augmented** | Gemini RAG provides live tutoring grounded in your own content. |
| **Strict validation** | Every chapter must have exactly N questions, checked by assertions. |
| **4-part solutions** | Every question ships with: Formula → Derivation → Shortcut → Trap Alert. |
| **LaTeX-native** | All math uses `$...$` / `$$...$$` rendered by KaTeX on the frontend. |

---

## 2. Prerequisites & Environment

### 2.1 Required Software

```bash
# Python 3.10+
python --version

# Required Python packages
pip install fastapi uvicorn numpy scikit-learn pydantic

# Optional: for PDF syllabus extraction
pip install pdfplumber   # or PyMuPDF
```

### 2.2 Project Initialization

```bash
mkdir <EXAM_NAME>
cd <EXAM_NAME>

# Create directory skeleton
mkdir -p public/assets/css public/assets/js
mkdir -p server/data/notes server/data/questions
mkdir -p scripts/question_builders
mkdir -p tests
```

### 2.3 Environment Variables

Create `.env` in the project root:

```env
GEMINI_API_KEY_1 = "your-gemini-api-key-here"
GEMINI_API_KEY_2 = "optional-second-key-for-rotation"
GEMINI_API_KEY_3 = "optional-third-key-for-rotation"
```

> [!TIP]
> Multiple API keys enable load-balanced rotation. If one key is rate-limited, the engine automatically rotates to the next.

---

## 3. Phase 1 — Syllabus Extraction & Subject Registry

### 3.1 Extract the Syllabus

1. Obtain the official exam syllabus PDF.
2. Extract it to a plain text file (`syllabus_extracted.txt`).
3. Structure it with clear section markers:

```text
Section 1:
Subject Name
Topic 1: Description of topic 1...
Topic 2: Description of topic 2...

Section 2:
Subject Name
Topic 1: Description of topic 1...
```

### 3.2 Create the Subject Registry (`server/data/subjects.json`)

This is the **master manifest** that drives the entire platform.

```json
[
  {
    "id": "subject_snake_case_id",
    "name": "Full Subject Display Name",
    "code": "SHORT_CODE",
    "weightage": "X-Y Marks",
    "overview": "1-2 sentence description of the subject and its exam importance.",
    "chapter_count": 5,
    "question_count": 875
  }
]
```

**Rules**:
- `id` must be a unique `snake_case` identifier (used as filename for notes/questions JSON).
- `chapter_count` × questions per chapter = `question_count`.
- The reference implementation uses **175 questions per chapter** (140 concept + 35 PYQ), but you can adjust this ratio.

### 3.3 Decide Your Question Distribution

| Component | Per Chapter | Description |
|-----------|-------------|-------------|
| **Concept Questions** | 140 | 20 formula patterns × 7 analytical variations each |
| **Past Year Questions (PYQs)** | 35 | Official exam PYQs sorted by year |
| **Total** | 175 | Per chapter |

**The 7 Analytical Variations per Pattern:**

1. **Foundational Invariant** — Identify the core axiom/definition
2. **Forward Computation** — Given inputs, compute the result
3. **Inverse Parameter** — Given the result, find the unknown input
4. **Multi-Step Composition** — Chain multiple theorems/steps
5. **Boundary Case** — Analyze edge cases and extrema
6. **MSQ Truth Evaluation** — Multi-select correctness evaluation
7. **Trap Avoidance** — Identify the common exam pitfall

---

## 4. Phase 2 — Textbook Notes Generator

### 4.1 Notes JSON Schema (per subject)

Create one file per subject at `server/data/notes/<subject_id>.json`:

```json
{
  "subject_id": "algorithms",
  "subject_name": "Algorithms",
  "code": "ALGO",
  "weightage": "8-10 Marks",
  "overview": "Subject overview paragraph...",
  "textbook_sources": [
    "Author - Book Title (Edition)"
  ],
  "chapters": [
    {
      "chapter_id": "algo_asymptotic",
      "title": "Chapter Title",
      "core_concepts": "### Markdown content with $LaTeX$ formulas...",
      "professors_insight": "Deep insight paragraph...",
      "formal_theorems": [
        "Theorem 1: Statement...",
        "Theorem 2: Statement..."
      ],
      "socratic_probe": {
        "question": "A thought-provoking question...",
        "answer": "Detailed answer..."
      },
      "subtopics": [
        {
          "title": "Subtopic Name",
          "content": "Detailed explanation with $LaTeX$...",
          "eli5_intuition": "Simple analogy or explanation...",
          "gate_tips": "Exam-specific tip..."
        }
      ],
      "symbol_glossary": [
        {
          "symbol": "O, Ω, Θ",
          "meaning": "Upper, lower, tight asymptotic bounds",
          "domain": "Complexity"
        }
      ],
      "edge_cases": [
        "Edge case 1 description...",
        "Edge case 2 description..."
      ],
      "worked_examples": [
        {
          "title": "Example Title",
          "problem": "Problem statement...",
          "solution_steps": [
            "Step 1: ...",
            "Step 2: ..."
          ],
          "shortcut_trick": "Quick solving method..."
        }
      ],
      "formula_cheat_sheet": [
        "Formula 1: $expression$",
        "Formula 2: $expression$"
      ],
      "problem_solving_tricks": [
        "Trick 1 description...",
        "Trick 2 description..."
      ],
      "common_gate_traps": [
        "Trap 1: description...",
        "Trap 2: description..."
      ]
    }
  ]
}
```

### 4.2 Notes Generation Strategy

1. **Manual approach**: Write notes JSON by hand from textbook references.
2. **Scripted approach**: Build Python generators (like `notes_generator.py`) that programmatically assemble the JSON from structured data dictionaries.
3. **AI-assisted approach**: Use an LLM to draft notes content, then validate and edit.

> [!IMPORTANT]
> All LaTeX must use `$...$` for inline and `$$...$$` for display math. The frontend renders these via KaTeX. Never use bare LaTeX commands like `\neg` without dollar sign wrappers.

---

## 5. Phase 3 — Question Bank Builder Pipeline

This is the most complex and critical phase. The reference implementation uses a layered architecture:

### 5.1 Core Framework (`scripts/question_builders/core.py`)

Create the shared question factory with two main functions:

#### `create_concept_question()`
Builds a textbook concept question with full metadata:

```python
def create_concept_question(
    q_id: str,           # e.g., "ALGO-ASYMP-001"
    subject_id: str,     # e.g., "algorithms"
    subject_name: str,   # e.g., "Algorithms"
    chapter_id: str,     # e.g., "algo_asymptotic"
    chapter_name: str,   # e.g., "Asymptotic Analysis & Recurrence Relations"
    pattern_id: str,     # e.g., "P01"
    pattern_name: str,   # e.g., "Big-O, Big-Omega, Big-Theta Definitions"
    variation_type: str,  # One of the 7 analytical angles
    question_text: str,
    options: List[str],  # 4 options for MCQ
    correct_answer: str, # "A", "B", "C", or "D"
    formula: str,        # The key formula/principle
    steps: List[str],    # Step-by-step derivation (minimum 2 steps)
    shortcut: str,       # 30-second exam shortcut
    trap: str,           # GATE trap alert
    textbook_ref: str,   # e.g., "CLRS Ch 3.1"
    pitfall_warning: str,
    marks: int = 1,      # 1 or 2
    q_type: str = "MCQ"  # "MCQ", "MSQ", or "NAT"
) -> Dict[str, Any]
```

#### `create_pyq_question()`
Builds a past year question with year/session tagging:

```python
def create_pyq_question(
    q_id, subject_id, subject_name, chapter_id, chapter_name,
    year: int,           # e.g., 2023
    session: str,        # e.g., "Session 1" or ""
    question_text, options, correct_answer,
    formula, steps, shortcut, trap, textbook_ref, pitfall_warning,
    marks=2, q_type="MCQ"
) -> Dict[str, Any]
```

#### `format_4part_solution()`
Every solution MUST have exactly 4 parts:

```python
def format_4part_solution(formula, steps, shortcut, trap, textbook_ref=""):
    """
    Returns:
    **1. Key Formula / Principle Used:**
    <formula>

    **2. Step-by-Step Calculation & Derivation:**
    1. <step1>
    2. <step2>
    ...

    **3. ⚡ High-Speed 30-Second Exam Shortcut:**
    <shortcut>

    **4. ⚠️ GATE Trap Alert:**
    <trap>

    *Reference Textbook:* <ref>
    """
```

#### Quality Guards

Add a banned placeholders list to prevent lazy/generic solutions:

```python
BANNED_PLACEHOLDERS = [
    "recall fundamental definition",
    "verify axiom",
    "confirm correctness",
    # Add more generic phrases that indicate low-quality content
]
```

### 5.2 Per-Subject Builders (`scripts/question_builders/builder_<subject>.py`)

Create one builder file per subject. Each builder:

1. Defines `SUB_ID` and `SUB_NAME` constants.
2. Defines a `build_chapter()` function that takes:
   - `ch_id`, `ch_title`, `prefix` (ID prefix like `"ALGO-ASYMP"`)
   - `patterns_def` — a list of 20 pattern tuples: `(pattern_id, pattern_name, formula, textbook_ref)`
3. Generates exactly **140 concept questions** (20 patterns × 7 variations).
4. Generates exactly **35 PYQs** sorted by year.
5. Asserts the total is exactly **175**.
6. Exposes a top-level `generate_<subject>_questions()` function that calls `build_chapter()` for each chapter and returns the combined list.

**Example builder structure:**

```python
# builder_algo.py

SUB_ID = "algorithms"
SUB_NAME = "Algorithms"

def build_chapter(ch_id, ch_title, prefix, patterns_def, custom_pyqs=None):
    questions = []
    q_counter = 1

    for p_idx, p_item in enumerate(patterns_def):
        p_id, p_name, formula, base_ref = p_item[:4]
        # Generate 7 variations for this pattern
        p_qs = synthesize_pattern_variations(
            sub_id=SUB_ID, sub_name=SUB_NAME,
            ch_id=ch_id, ch_title=ch_title,
            prefix=prefix, start_num=q_counter,
            p_id=p_id, p_name=p_name,
            p_formula=formula, p_ref=base_ref
        )
        questions.extend(p_qs)
        q_counter += 7

    assert len(questions) == 140, f"Expected 140 concepts for {ch_id}"

    # Generate 35 PYQs
    pyqs = synthesize_pyqs(
        sub_id=SUB_ID, sub_name=SUB_NAME,
        ch_id=ch_id, ch_title=ch_title,
        prefix=prefix, start_num=q_counter
    )
    questions.extend(pyqs)
    assert len(questions) == 175, f"Expected 175 for {ch_id}"
    return questions

def generate_algo_questions():
    all_qs = []

    # Chapter 1
    all_qs += build_chapter(
        ch_id="algo_asymptotic",
        ch_title="Asymptotic Analysis & Recurrence Relations",
        prefix="ALGO-ASYMP",
        patterns_def=[
            ("P01", "Big-O Definitions", "$$f(n) = O(g(n))$$", "CLRS Ch 3.1"),
            ("P02", "Master Theorem", "$$T(n) = aT(n/b) + f(n)$$", "CLRS Ch 4.5"),
            # ... 20 patterns total
        ]
    )
    # Chapter 2, 3, 4, 5...
    return all_qs
```

### 5.3 Master Build Orchestrator (`scripts/build_all_175_questions.py`)

This script:

1. Imports all 11 subject builder functions.
2. Calls each builder and collects the questions.
3. Validates every chapter with strict assertions:
   - Exactly 175 questions per chapter
   - 140 concept + 35 PYQ split
   - 20 unique patterns with ≤ 7 questions each
   - Every solution contains all 4 parts
   - Every question has a textbook reference
   - PYQs are sorted by year
4. Writes each subject's questions to `server/data/questions/<subject_id>.json`.
5. Updates `subjects.json` with the correct `question_count`.

### 5.4 Question ID Convention

Use a consistent naming scheme:

```
<SUBJECT_CODE>-<CHAPTER_CODE>-<3_DIGIT_NUMBER>
```

Examples:
- `ALGO-ASYMP-001` through `ALGO-ASYMP-175`
- `DL-BOOL-001` through `DL-BOOL-175`
- `OS-PROC-001` through `OS-PROC-175`

---

## 6. Phase 4 — FastAPI Backend Server

### 6.1 Server Structure (`server/main.py`)

```python
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="<Exam> Preparation Platform")

# CORS for development
app.add_middleware(CORSMiddleware, allow_origins=["*"], ...)

# No-cache middleware for development
@app.middleware("http")
async def no_cache(request, call_next):
    response = await call_next(request)
    if request.url.path.endswith((".js", ".css", ".html")):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response
```

### 6.2 Required API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/api/subjects` | Returns subject registry manifest |
| `GET` | `/api/notes/{subject_id}` | Returns full textbook notes for a subject |
| `GET` | `/api/questions/{subject_id}` | Returns question bank with filtering & pagination |
| `GET` | `/api/question/{subject_id}/{question_id}` | Returns a single question by ID |
| `POST` | `/api/quiz/evaluate` | Evaluates submitted quiz answers and returns scores |
| `POST` | `/api/ai/ask` | Queries the AI mentor (RAG + Gemini) |
| `GET` | `/api/health` | Health check with stats |

### 6.3 Quiz Evaluation Logic

The evaluator must handle three question types:

```python
# MCQ: Simple string comparison (case-insensitive)
if q_type == "MCQ":
    is_correct = user_answer.strip().upper() == correct_answer.strip().upper()

# NAT (Numerical Answer Type): Float comparison with tolerance
if q_type == "NAT":
    tolerance = q.get("tolerance", 0.05)
    is_correct = abs(float(user_answer) - float(correct_answer)) <= tolerance

# MSQ (Multi-Select): Sorted list comparison
if q_type == "MSQ":
    is_correct = sorted(user_answer) == sorted(correct_answer)
```

**Scoring:**
- Correct: `+marks` (1 or 2)
- Incorrect MCQ: `-negative_marks` (0.33 for 1-mark, 0.66 for 2-mark)
- Incorrect NAT/MSQ: `0` negative marks
- Unattempted: `0`

### 6.4 Pydantic Models

```python
class QuizSubmission(BaseModel):
    subject_id: str
    answers: Dict[str, Any]  # question_id -> user answer

class AIAskRequest(BaseModel):
    query: str
    subject_id: Optional[str] = None
    question_id: Optional[str] = None
    chapter_id: Optional[str] = None
    chapter_title: Optional[str] = None
    subtopic: Optional[str] = None
```

### 6.5 Static File Serving

Mount the `public/` directory as the root static file server:

```python
app.mount("/", StaticFiles(directory=PUBLIC_DIR, html=True), name="public")
```

> [!WARNING]
> The static file mount MUST be the last route registered, otherwise it will shadow all API routes.

### 6.6 Running the Server

```python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server.main:app", host="127.0.0.1", port=8000, reload=False)
```

---

## 7. Phase 5 — RAG Engine (AI Mentor)

### 7.1 Architecture (`server/rag_engine.py`)

The RAG engine combines TF-IDF vector retrieval with Gemini API calls:

```
User Query → TF-IDF Retrieval (top-K chunks) → Context Assembly → Gemini API → Structured Response
```

### 7.2 Knowledge Index Building

At startup, the engine indexes ALL content into searchable chunks:

```python
class RAGEngine:
    def __init__(self):
        self.api_keys = get_api_keys()  # Multi-key rotation
        self.chunks = []
        self.vectorizer = None
        self.tfidf_matrix = None
        self._build_index()

    def _build_index(self):
        # 1. Index all notes (subject overviews + chapter content)
        # 2. Index all questions + their detailed solutions
        # 3. Fit TF-IDF vectorizer over the combined corpus

        corpus = [chunk["text"] for chunk in self.chunks]
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=35000
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
```

### 7.3 Chunk Format

Each indexed chunk must have:

```python
{
    "id": "note_algorithms_algo_asymptotic",  # Unique chunk ID
    "source": "Textbook Chapter Notes",        # or "Question Bank & Verified Solution"
    "subject_id": "algorithms",
    "subject_name": "Algorithms",
    "chapter_id": "algo_asymptotic",
    "chapter_title": "Asymptotic Analysis & Recurrence Relations",
    "title": "Algorithms: Asymptotic Analysis & Recurrence Relations",
    "text": "Full text content for vectorization..."
}
```

### 7.4 Subject-Anchored Retrieval

When the user asks a question within a specific subject context:

1. **Filter chunks** to only the active subject.
2. **Augment query** with chapter title if provided.
3. **Compute cosine similarity** over the filtered subset.
4. **Boost scores** for chunks matching the active chapter (2× multiplier).
5. **Return top-K** results (default K=4).

### 7.5 Multi-Key API Rotation

```python
def get_next_key(self):
    key = self.api_keys[self.key_counter % len(self.api_keys)]
    self.key_counter = (self.key_counter + 1) % len(self.api_keys)
    return key
```

On API failure, automatically rotate to the next key and retry (up to 3 attempts).

### 7.6 System Prompt Design

The system prompt to Gemini should enforce:

1. **Subject anchoring**: "You are mentoring on [Subject] → [Chapter]."
2. **No flattery/filler**: "Do NOT use greetings, honorifics, or conversational filler."
3. **LaTeX formatting**: "ALWAYS enclose math in `$...$` or `$$...$$`."
4. **Table formatting**: "Use GitHub-Flavored Markdown tables."
5. **Structured output**: "(1) Core Concept, (2) Derivation, (3) Boundary Cases, (4) Exam Trap."
6. **Completeness**: "Never leave sections unfinished."

### 7.7 Offline Fallback

If all API keys fail, return a graceful fallback using the locally stored solution text:

```python
if question_context:
    fallback = question_context.get("detailed_solution", "")
elif retrieved_chunks:
    fallback = retrieved_chunks[0]["text"][:1200]
else:
    fallback = "Could not reach AI service. Please check internet."
```

---

## 8. Phase 6 — Frontend (Dashboard, Study, Workout)

### 8.1 Design System (`public/assets/css/style.css`)

Build a premium dark-themed design system with CSS custom properties:

```css
:root {
    /* Color Palette */
    --bg-primary: #0a0e1a;
    --bg-secondary: #111827;
    --bg-card: #1a1f35;
    --text-primary: #f0f4ff;
    --text-secondary: #a0aec0;
    --text-muted: #6b7a99;
    --accent-primary: #6366f1;     /* Indigo */
    --accent-success: #10b981;     /* Emerald */
    --accent-warning: #f59e0b;     /* Amber */
    --accent-danger: #ef4444;      /* Red */
    --accent-cyan: #22d3ee;        /* Cyan */
    --border-subtle: rgba(255,255,255,0.08);

    /* Typography */
    --font-primary: 'Inter', 'Segoe UI', system-ui, sans-serif;
    --font-mono: 'JetBrains Mono', 'Fira Code', monospace;

    /* Spacing */
    --radius-sm: 8px;
    --radius-md: 12px;
    --radius-lg: 16px;

    /* Effects */
    --shadow-card: 0 4px 24px rgba(0,0,0,0.3);
    --glass-bg: rgba(26, 31, 53, 0.85);
    --glass-border: rgba(255,255,255,0.06);
}
```

**Key CSS classes to implement:**
- `.navbar` — Sticky top navigation with glassmorphism
- `.hero-banner` — Full-width hero section with stats grid
- `.subject-grid` — Responsive card grid for subjects
- `.question-card` — Individual question display with options
- `.ai-modal-overlay` / `.ai-modal-window` — Full-screen AI chat modal
- `.btn`, `.btn-primary`, `.btn-success`, `.btn-outline` — Button styles
- `.mode-toggle-group` — Tab navigation for chapters

### 8.2 Page Structure

#### `index.html` — Dashboard
- Navbar with brand badge + navigation links
- Hero banner with key stats (subjects, questions, coverage)
- Subject grid (dynamically populated from `/api/subjects`)
- Each card links to `study.html?subject=<id>` and `workout.html?subject=<id>`

#### `study.html` — Textbook Notes Reader
- Chapter tab navigation (horizontal scrollable)
- Chapter content card showing:
  - Core concepts (rendered markdown with KaTeX)
  - Formula cheat sheet
  - Worked examples
  - Problem-solving tricks
  - Common traps
- AI Mentor modal (floating button to open)

#### `workout.html` — Interactive Quiz Engine
- Chapter filter buttons
- Question list (MCQ cards with radio buttons, NAT cards with text input)
- Submit & Evaluate button
- Evaluation results modal with:
  - Score summary (correct/incorrect/unattempted)
  - Per-question breakdown with solution reveal
- Per-question "Ask AI" button for doubt resolution

### 8.3 JavaScript Application (`public/assets/js/app.js`)

The main JS file should handle:

1. **SPA-style routing** via URL query parameters (`?subject=algorithms&chapter=algo_asymptotic`)
2. **API calls** using `fetch()` to the FastAPI backend
3. **Dynamic rendering** of subjects, notes, and questions
4. **KaTeX rendering** after DOM updates:
   ```javascript
   function renderMathInElement(element) {
       renderMathInElement(element, {
           delimiters: [
               {left: '$$', right: '$$', display: true},
               {left: '$', right: '$', display: false}
           ]
       });
   }
   ```
5. **Quiz state management** — tracking user answers in a local object
6. **Quiz submission** — POST to `/api/quiz/evaluate` and display results
7. **AI chat** — POST to `/api/ai/ask` with subject/chapter context

### 8.4 External Dependencies (CDN)

```html
<!-- KaTeX for LaTeX math rendering -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>
```

### 8.5 Optional: Embedded Calculator

If the exam allows a specific calculator (e.g., TCS iON Virtual Calculator for GATE), build a custom calculator widget in `calculator.js` with:
- Standard arithmetic operations
- Scientific functions (sin, cos, log, exp, sqrt)
- Memory operations (M+, M-, MR, MC)
- Keyboard shortcuts

---

## 9. Phase 7 — Validation, Testing & Launch

### 9.1 Build & Validate All Content

```bash
# Generate all questions
python scripts/build_all_175_questions.py

# This script will:
# 1. Call all 11 subject builders
# 2. Validate 175 questions per chapter (140 concept + 35 PYQ)
# 3. Check pattern distribution (20 patterns × ≤ 7 each)
# 4. Verify 4-part solution format
# 5. Confirm PYQs are year-sorted
# 6. Write to server/data/questions/
# 7. Update subjects.json counts
```

### 9.2 API Tests (`tests/test_api.py`)

```python
import requests

BASE = "http://127.0.0.1:8000"

def test_subjects():
    r = requests.get(f"{BASE}/api/subjects")
    assert r.status_code == 200
    data = r.json()
    assert len(data["subjects"]) >= 1

def test_notes():
    r = requests.get(f"{BASE}/api/notes/algorithms")
    assert r.status_code == 200
    assert "chapters" in r.json()

def test_questions():
    r = requests.get(f"{BASE}/api/questions/algorithms")
    assert r.status_code == 200
    assert r.json()["total_available"] > 0

def test_health():
    r = requests.get(f"{BASE}/api/health")
    assert r.json()["status"] == "online"
```

### 9.3 Launch

```bash
# Start the server
python -m server.main

# Or with uvicorn directly
uvicorn server.main:app --host 127.0.0.1 --port 8000

# Open in browser
# http://127.0.0.1:8000
```

---

## 10. Data Schemas (Exact JSON Contracts)

### 10.1 Subject Manifest Entry

```json
{
  "id": "string (snake_case, unique)",
  "name": "string (display name)",
  "code": "string (2-4 char abbreviation)",
  "weightage": "string (e.g., '8-10 Marks')",
  "overview": "string (1-2 sentences)",
  "chapter_count": "integer",
  "question_count": "integer (chapter_count × 175)"
}
```

### 10.2 Notes Chapter Entry

```json
{
  "chapter_id": "string (snake_case, unique within subject)",
  "title": "string",
  "core_concepts": "string (markdown with $LaTeX$)",
  "professors_insight": "string",
  "formal_theorems": ["string", "..."],
  "socratic_probe": {
    "question": "string",
    "answer": "string"
  },
  "subtopics": [
    {
      "title": "string",
      "content": "string (markdown)",
      "eli5_intuition": "string",
      "gate_tips": "string"
    }
  ],
  "symbol_glossary": [
    {
      "symbol": "string",
      "meaning": "string",
      "domain": "string"
    }
  ],
  "edge_cases": ["string"],
  "worked_examples": [
    {
      "title": "string",
      "problem": "string",
      "solution_steps": ["string"],
      "shortcut_trick": "string"
    }
  ],
  "formula_cheat_sheet": ["string"],
  "problem_solving_tricks": ["string"],
  "common_gate_traps": ["string"]
}
```

### 10.3 Question Entry (Concept)

```json
{
  "id": "string (e.g., 'ALGO-ASYMP-001')",
  "subject_id": "string",
  "subject_name": "string",
  "chapter_id": "string",
  "chapter": "string (chapter title)",
  "topic": "string",
  "subtopic": "string (pattern name)",
  "pattern_id": "string (P01-P20)",
  "pattern_name": "string",
  "variation_type": "string (one of 7 types)",
  "source_type": "Textbook",
  "type": "MCQ | MSQ | NAT",
  "question": "string (with $LaTeX$)",
  "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
  "correct_answer": "string (A/B/C/D or numeric for NAT)",
  "explanation": "string (4-part solution)",
  "detailed_solution": "string (same as explanation)",
  "textbook_ref": "string (e.g., 'CLRS Ch 3.1')",
  "textbook_source": "string",
  "pitfall_warning": "string",
  "marks": 1,
  "negative_marks": 0.33
}
```

### 10.4 Question Entry (PYQ)

Same as concept, plus:

```json
{
  "source_type": "PYQ",
  "year": 2023,
  "session": "Session 1"
}
```

### 10.5 Quiz Evaluation Response

```json
{
  "subject_id": "string",
  "total_questions": "integer",
  "attempted": "integer",
  "correct": "integer",
  "incorrect": "integer",
  "unattempted": "integer",
  "total_score": "float",
  "max_marks": "float",
  "percentage": "float",
  "breakdown": [
    {
      "id": "string",
      "type": "MCQ | MSQ | NAT",
      "is_correct": "boolean",
      "user_answer": "string",
      "correct_answer": "string",
      "marks_earned": "float",
      "detailed_solution": "string",
      "pitfall_warning": "string",
      "textbook_ref": "string"
    }
  ]
}
```

### 10.6 AI Mentor Response

```json
{
  "source": "Gemini 2.5 Flash (Grounded & Load-Balanced)",
  "answer": "string (markdown with $LaTeX$)",
  "retrieved_context": [
    {
      "title": "string",
      "source": "string",
      "score": "float (0-1)"
    }
  ]
}
```

---

## 11. Adaptation Checklist (For Other Exams)

Use this checklist when adapting the platform for a different exam:

### Step 1: Define Your Exam

| Field | Your Value |
|-------|------------|
| Exam Name | e.g., UPSC CSE, GRE, USMLE, CFA Level I |
| Total Subjects | |
| Chapters per Subject | |
| Questions per Chapter | |
| Question Types | MCQ / MSQ / NAT / Essay / etc. |
| Scoring Scheme | Positive marks, negative marks |
| Reference Textbooks | |
| Past Papers Available? | Years covered |

### Step 2: Modify Constants

- [ ] Update `subjects.json` with your exam's subjects
- [ ] Adjust `chapter_count` and `question_count` for each subject
- [ ] Modify the 175 → N questions-per-chapter ratio if needed
- [ ] Adjust the 140/35 (concept/PYQ) split if needed
- [ ] Update the 20 patterns × 7 variations if needed
- [ ] Change the marks/negative_marks scheme

### Step 3: Build Content

- [ ] Extract and format your exam's syllabus
- [ ] Write or generate notes for each chapter
- [ ] Build question builders for each subject
- [ ] Source past year questions
- [ ] Run the build pipeline and fix validation errors

### Step 4: Customize Frontend

- [ ] Update branding (exam name, organizing body)
- [ ] Adjust color scheme if desired
- [ ] Add/remove features (calculator, timer, etc.)
- [ ] Update meta tags and SEO titles
- [ ] Modify the AI system prompt for your exam's context

### Step 5: Deploy

- [ ] Set up Gemini API keys
- [ ] Run full validation suite
- [ ] Start the server
- [ ] Test all pages and features end-to-end

---

> [!NOTE]
> **File Sizes for Reference** (from the GATE CS 2027 implementation):
> - Each subject's question JSON: ~2-4 MB (700-1250 questions with full solutions)
> - Each subject's notes JSON: ~44-72 KB
> - Total question bank: ~30 MB across 11 subjects
> - Frontend CSS: ~37 KB | Frontend JS: ~65 KB + 15 KB calculator
> - RAG engine indexes ~5,000+ chunks at startup

---

> [!TIP]
> **Quick Start**: If you want to build a minimal version first, start with just 1 subject, 2 chapters, and 50 questions per chapter. Get the full pipeline working end-to-end, then scale up to the full exam.
