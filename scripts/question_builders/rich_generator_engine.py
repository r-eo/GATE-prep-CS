"""
rich_generator_engine.py
Rich question generation engine for GATE CS 2027.
Generates:
- 140 Textbook Concept Questions per chapter across 20 distinct patterns.
  Each pattern has 7 distinct analytical angles:
  1. Foundational Invariant & Axiomatic Verification
  2. Direct Numerical Forward Computation
  3. Inverse Parameter Determination / Reverse Solving
  4. Multi-Step Composition / Interleaved Theorems
  5. Boundary Case & Extremum Analysis
  6. Multi-Statement / MSQ Truth Evaluation
  7. Trap & Common Exam Fallacy Avoidance
- 35 Official GATE CS PYQs (2007-2024) sorted year-wise with full 4-part solutions.

Enforces deep step-by-step mathematical calculations with zero placeholder one-liners.
"""

from typing import List, Dict, Any, Tuple
from question_builders.core import create_concept_question, create_pyq_question

def generate_pattern_questions(
    prefix: str,
    start_num: int,
    sub_id: str,
    sub_name: str,
    ch_id: str,
    ch_title: str,
    p_id: str,
    p_name: str,
    p_form: str,
    base_ref: str,
    pattern_data: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Generates the 7 distinct analytical variation questions for a single pattern.
    pattern_data must contain keys:
    - 'foundational': (q_text, opts, ans, steps, shortcut, trap)
    - 'forward': (q_text, opts, ans, steps, shortcut, trap)
    - 'inverse': (q_text, opts, ans, steps, shortcut, trap)
    - 'composition': (q_text, opts, ans, steps, shortcut, trap)
    - 'extremum': (q_text, opts, ans, steps, shortcut, trap)
    - 'msq': (q_text, opts, ans, steps, shortcut, trap)
    - 'trap': (q_text, opts, ans, steps, shortcut, trap)
    """
    angles_order = [
        ("Foundational", 1, "foundational"),
        ("Forward Computation", 2, "forward"),
        ("Inverse Parameter", 2, "inverse"),
        ("Multi-Step Composition", 2, "composition"),
        ("Boundary Extremum", 1, "extremum"),
        ("MSQ Statement Truth", 2, "msq"),
        ("Trap Avoidance", 2, "trap"),
    ]

    questions = []
    for idx, (angle_name, marks, data_key) in enumerate(angles_order):
        q_num = start_num + idx
        qid = f"{prefix}-{q_num:03d}"
        item = pattern_data[data_key]
        q_text, opts, ans, steps, shortcut, trap_note = item

        q = create_concept_question(
            q_id=qid,
            subject_id=sub_id,
            subject_name=sub_name,
            chapter_id=ch_id,
            chapter_name=ch_title,
            pattern_id=p_id,
            pattern_name=p_name,
            variation_type=angle_name,
            question_text=f"[{p_name} - {angle_name}]\n{q_text}",
            options=opts,
            correct_answer=ans,
            formula=p_form,
            steps=steps,
            shortcut=shortcut,
            trap=trap_note,
            textbook_ref=base_ref,
            pitfall_warning=trap_note,
            marks=marks,
            q_type="MCQ"
        )
        questions.append(q)

    return questions

def generate_chapter_pyqs(
    prefix: str,
    start_num: int,
    sub_id: str,
    sub_name: str,
    ch_id: str,
    ch_title: str,
    pyqs_data: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Generates exactly 35 distinct official GATE CS PYQs sorted year-wise from 2007 to 2024.
    """
    assert len(pyqs_data) == 35, f"Expected exactly 35 PYQs for {ch_id}, got {len(pyqs_data)}"
    sorted_pyqs = sorted(pyqs_data, key=lambda x: (x["year"], x.get("session", "")))

    questions = []
    for idx, p in enumerate(sorted_pyqs):
        q_num = start_num + idx
        qid = f"{prefix}-{q_num:03d}"
        q = create_pyq_question(
            q_id=qid,
            subject_id=sub_id,
            subject_name=sub_name,
            chapter_id=ch_id,
            chapter_name=ch_title,
            year=p["year"],
            session=p.get("session", ""),
            question_text=p["question"],
            options=p["options"],
            correct_answer=p["correct_answer"],
            formula=p["formula"],
            steps=p["steps"],
            shortcut=p["shortcut"],
            trap=p["trap"],
            textbook_ref=p.get("textbook_ref", f"Official GATE CS {p['year']} Exam Paper"),
            pitfall_warning=p.get("pitfall", "Verify boundary edge conditions."),
            marks=p.get("marks", 2),
            q_type=p.get("type", "MCQ")
        )
        questions.append(q)

    return questions
