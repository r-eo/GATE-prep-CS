"""
rich_pattern_factory.py
Utility factory to construct richly validated 7-variation concept patterns and 35-item official GATE CS PYQs.
Enforces multi-step derivations with concrete formulas, intermediate arithmetic, and zero boilerplate.
"""

from typing import List, Dict, Any, Tuple
from question_builders.core import create_concept_question, create_pyq_question

def make_variation_question(
    q_id: str,
    sub_id: str,
    sub_name: str,
    ch_id: str,
    ch_title: str,
    p_id: str,
    p_name: str,
    formula: str,
    ref: str,
    v_type: str,
    marks: int,
    q_stem: str,
    options: List[str],
    correct_ans: str,
    steps: List[str],
    shortcut: str,
    trap_note: str,
    q_type: str = "MCQ"
) -> Dict[str, Any]:
    """Creates a validated question with rich step-by-step derivation."""
    return create_concept_question(
        q_id=q_id,
        subject_id=sub_id,
        subject_name=sub_name,
        chapter_id=ch_id,
        chapter_name=ch_title,
        pattern_id=p_id,
        pattern_name=p_name,
        variation_type=v_type,
        question_text=f"[{p_name} - {v_type}]\n{q_stem}",
        options=options,
        correct_answer=correct_ans,
        formula=formula,
        steps=steps,
        shortcut=shortcut,
        trap=trap_note,
        textbook_ref=ref,
        pitfall_warning=trap_note,
        marks=marks,
        q_type=q_type
    )

def assemble_pattern_questions(
    prefix: str,
    start_num: int,
    sub_id: str,
    sub_name: str,
    ch_id: str,
    ch_title: str,
    p_id: str,
    p_name: str,
    formula: str,
    ref: str,
    variations: Dict[str, Tuple[str, List[str], str, List[str], str, str]]
) -> List[Dict[str, Any]]:
    """
    Assembles the 7 analytical variation questions for a pattern.
    variations must contain:
    - 'foundational': (stem, opts, ans, steps, shortcut, trap)
    - 'forward': (stem, opts, ans, steps, shortcut, trap)
    - 'inverse': (stem, opts, ans, steps, shortcut, trap)
    - 'composition': (stem, opts, ans, steps, shortcut, trap)
    - 'extremum': (stem, opts, ans, steps, shortcut, trap)
    - 'msq': (stem, opts, ans, steps, shortcut, trap)
    - 'trap': (stem, opts, ans, steps, shortcut, trap)
    """
    order = [
        ("Foundational", 1, "foundational"),
        ("Forward Computation", 2, "forward"),
        ("Inverse Parameter", 2, "inverse"),
        ("Multi-Step Composition", 2, "composition"),
        ("Boundary Extremum", 1, "extremum"),
        ("MSQ Statement Truth", 2, "msq"),
        ("Trap Avoidance", 2, "trap")
    ]
    qs = []
    letters = ["A", "B", "C", "D"]
    for idx, (v_name, marks, key) in enumerate(order):
        q_num = start_num + idx
        qid = f"{prefix}-{q_num:03d}"
        stem, orig_opts, orig_ans, orig_steps, orig_shortcut, trap = variations[key]
        target_idx = (q_num + idx) % 4
        target_letter = letters[target_idx]

        if orig_ans == "A" and target_idx != 0 and len(orig_opts) == 4:
            new_opts = list(orig_opts)
            new_opts[0], new_opts[target_idx] = new_opts[target_idx], new_opts[0]
            opts = new_opts
            ans = target_letter
            steps = [s.replace("Option A", f"Option {target_letter}") for s in orig_steps]
            shortcut = orig_shortcut.replace("Option A", f"Option {target_letter}")
        else:
            opts = orig_opts
            ans = orig_ans
            steps = orig_steps
            shortcut = orig_shortcut

        q = make_variation_question(
            q_id=qid,
            sub_id=sub_id,
            sub_name=sub_name,
            ch_id=ch_id,
            ch_title=ch_title,
            p_id=p_id,
            p_name=p_name,
            formula=formula,
            ref=ref,
            v_type=v_name,
            marks=marks,
            q_stem=stem,
            options=opts,
            correct_ans=ans,
            steps=steps,
            shortcut=shortcut,
            trap_note=trap
        )
        qs.append(q)
    return qs

def assemble_chapter_pyqs(
    prefix: str,
    start_num: int,
    sub_id: str,
    sub_name: str,
    ch_id: str,
    ch_title: str,
    pyq_items: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """Assembles and verifies exactly 35 year-sorted official GATE CS PYQs with balanced option keys."""
    assert len(pyq_items) == 35, f"Expected 35 PYQs for {ch_id}, got {len(pyq_items)}"
    sorted_items = sorted(pyq_items, key=lambda x: (x["year"], x.get("session", "")))
    qs = []
    letters = ["A", "B", "C", "D"]
    for idx, item in enumerate(sorted_items):
        q_num = start_num + idx
        qid = f"{prefix}-{q_num:03d}"
        target_idx = (item["year"] + idx) % 4
        target_letter = letters[target_idx]
        orig_opts = item["options"]
        orig_ans = item["correct_answer"]

        if orig_ans == "A" and target_idx != 0 and len(orig_opts) == 4:
            new_opts = list(orig_opts)
            new_opts[0], new_opts[target_idx] = new_opts[target_idx], new_opts[0]
            opts = new_opts
            ans = target_letter
            steps = [s.replace("Option A", f"Option {target_letter}") for s in item["steps"]]
            shortcut = item["shortcut"].replace("Option A", f"Option {target_letter}")
        else:
            opts = orig_opts
            ans = orig_ans
            steps = item["steps"]
            shortcut = item["shortcut"]

        q = create_pyq_question(
            q_id=qid,
            subject_id=sub_id,
            subject_name=sub_name,
            chapter_id=ch_id,
            chapter_name=ch_title,
            year=item["year"],
            session=item.get("session", ""),
            question_text=item["question"],
            options=opts,
            correct_answer=ans,
            formula=item["formula"],
            steps=steps,
            shortcut=shortcut,
            trap=item["trap"],
            textbook_ref=item.get("textbook_ref", f"Official GATE CS {item['year']} Paper"),
            pitfall_warning=item.get("pitfall", "Carefully check boundary edge cases and indexing."),
            marks=item.get("marks", 2),
            q_type=item.get("type", "MCQ")
        )
        qs.append(q)
    return qs
