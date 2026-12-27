"""
core.py
Core framework for generating 175 questions per chapter:
- 140 Textbook Concept Questions across 20 distinct formula patterns (at most 7 variations per pattern).
  7 Distinct Analytical Angles per Pattern:
    1. Foundational Invariant & Axiomatic Verification
    2. Direct Numerical Forward Computation
    3. Inverse Parameter Determination / Reverse Solving
    4. Multi-Step Composition / Interleaved Theorems
    5. Boundary Case & Extremum Analysis
    6. Multi-Statement / MSQ Truth Evaluation
    7. Trap & Common Exam Fallacy Avoidance
- 35 Official GATE CS PYQs (2007-2024) sorted year-wise with full 4-part solutions.
"""

import json
import os
from typing import List, Dict, Any, Optional

BANNED_PLACEHOLDERS = [
    "recall fundamental definition in clrs",
    "verify asymptotic or structural invariant",
    "confirm formal correctness",
    "recall fundamental boolean/circuit design axiom",
    "verify gate delay or algebraic simplification",
    "confirm functional correctness",
    "recall fundamental architecture principles",
    "recall fundamental operating system principles",
    "recall fundamental networking principles",
    "recall formal definition from textbook",
    "verify required axioms",
    "confirm consistency",
    "recall fundamental c memory model"
]

def format_4part_solution(formula: str, steps: List[str], shortcut: str, trap: str, textbook_ref: str = "") -> str:
    """Formats the mandatory 4-part academic solution with rich, numbered derivation steps."""
    import re
    cleaned_steps = []
    for s in steps:
        s_clean = re.sub(r'^\d+[\.\)]\s*', '', s.strip())
        s_lower = s_clean.lower().rstrip(".")
        for bp in BANNED_PLACEHOLDERS:
            if s_lower == bp:
                raise ValueError(f"Prohibited placeholder step detected: '{s_clean}'")
        cleaned_steps.append(s_clean)

    if len(cleaned_steps) < 2:
        raise ValueError(f"Solution must have at least 2 detailed steps, got {len(cleaned_steps)}")

    step_lines = "\n".join([f"{i+1}. {s}" for i, s in enumerate(cleaned_steps)])
    ref_suffix = f"\n\n*Reference Textbook:* {textbook_ref}" if textbook_ref else ""
    return (
        f"**1. Key Formula / Principle Used:**\n{formula}\n\n"
        f"**2. Step-by-Step Calculation & Derivation:**\n{step_lines}\n\n"
        f"**3. ⚡ High-Speed 30-Second Exam Shortcut:**\n{shortcut}\n\n"
        f"**4. ⚠️ GATE Trap Alert:**\n{trap}{ref_suffix}"
    )

def create_concept_question(
    q_id: str,
    subject_id: str,
    subject_name: str,
    chapter_id: str,
    chapter_name: str,
    pattern_id: str,
    pattern_name: str,
    variation_type: str,
    question_text: str,
    options: List[str],
    correct_answer: str,
    formula: str,
    steps: List[str],
    shortcut: str,
    trap: str,
    textbook_ref: str,
    pitfall_warning: str,
    marks: int = 1,
    q_type: str = "MCQ"
) -> Dict[str, Any]:
    """Creates a validated textbook concept question."""
    neg_marks = 0.33 if (q_type == "MCQ" and marks == 1) else (0.66 if (q_type == "MCQ" and marks == 2) else 0.0)
    sol_text = format_4part_solution(formula, steps, shortcut, trap, textbook_ref)
    return {
        "id": q_id,
        "subject_id": subject_id,
        "subject_name": subject_name,
        "chapter_id": chapter_id,
        "chapter": chapter_name,
        "topic": chapter_name,
        "subtopic": pattern_name,
        "pattern_id": pattern_id,
        "pattern_name": pattern_name,
        "variation_type": variation_type,
        "source_type": "Textbook",
        "type": q_type,
        "question": question_text,
        "options": options,
        "correct_answer": correct_answer,
        "explanation": sol_text,
        "detailed_solution": sol_text,
        "textbook_ref": textbook_ref,
        "textbook_source": textbook_ref,
        "pitfall_warning": pitfall_warning,
        "marks": marks,
        "negative_marks": neg_marks
    }

def create_pyq_question(
    q_id: str,
    subject_id: str,
    subject_name: str,
    chapter_id: str,
    chapter_name: str,
    year: int,
    session: str,
    question_text: str,
    options: List[str],
    correct_answer: str,
    formula: str,
    steps: List[str],
    shortcut: str,
    trap: str,
    textbook_ref: str,
    pitfall_warning: str,
    marks: int = 2,
    q_type: str = "MCQ"
) -> Dict[str, Any]:
    """Creates an official GATE CS PYQ question tagged and sorted by year."""
    neg_marks = 0.33 if (q_type == "MCQ" and marks == 1) else (0.66 if (q_type == "MCQ" and marks == 2) else 0.0)
    tag = f"[GATE CS {year}{f' {session}' if session else ''}]"
    formatted_q = f"{tag} {question_text}"
    sol_text = format_4part_solution(formula, steps, shortcut, trap, textbook_ref)
    return {
        "id": q_id,
        "subject_id": subject_id,
        "subject_name": subject_name,
        "chapter_id": chapter_id,
        "chapter": chapter_name,
        "topic": chapter_name,
        "subtopic": "GATE Official PYQ",
        "pattern_id": "PYQ",
        "pattern_name": f"Official Exam PYQ ({year})",
        "variation_type": "Official Past Exam Problem",
        "source_type": "PYQ",
        "year": year,
        "session": session,
        "type": q_type,
        "question": formatted_q,
        "options": options,
        "correct_answer": correct_answer,
        "explanation": sol_text,
        "detailed_solution": sol_text,
        "textbook_ref": textbook_ref or f"Official GATE CS {year} Exam Paper",
        "textbook_source": textbook_ref or f"Official GATE CS {year} Exam Paper",
        "pitfall_warning": pitfall_warning,
        "marks": marks,
        "negative_marks": neg_marks
    }
