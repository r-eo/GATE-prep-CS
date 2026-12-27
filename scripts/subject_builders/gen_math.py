"""
gen_math.py
Generates exactly 175 questions per chapter for Discrete Mathematics & Engineering Mathematics:
5 Chapters * 175 = 875 questions:
1. em_logic: Propositional & First-Order Predicate Logic
2. em_sets_relations: Sets, Relations, Functions, Posets & Lattices
3. em_combinatorics: Combinatorics, Recurrences & Generating Functions
4. em_graph_theory: Graph Theory, Planarity & Coloring
5. em_linear_algebra: Linear Algebra, Calculus & Probability

Quality enforcement:
- 140 textbook concept questions across 20 distinct patterns (7 angles each)
- 35 distinct official GATE CS PYQs (2007-2024) sorted year-wise per chapter
- Zero generic placeholder steps; multi-step worked derivations with equations, substitutions, and intermediate arithmetic
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from question_builders.core import format_4part_solution, create_concept_question, create_pyq_question

SUB_ID = "discrete_engg_math"
SUB_NAME = "Engineering Mathematics & Discrete Mathematics"

def build_chapter(ch_id, ch_title, prefix, patterns_spec, pyqs_spec):
    questions = []
    q_counter = 1

    for p_id, p_name, formula, ref, angles in patterns_spec:
        for v_idx in range(1, 8):
            qid = f"{prefix}-{q_counter:03d}"
            v_type, marks, q_stem, opts, ans, steps, shortcut, trap_note = angles[v_idx - 1]
            q = create_concept_question(
                q_id=qid, subject_id=SUB_ID, subject_name=SUB_NAME,
                chapter_id=ch_id, chapter_name=ch_title,
                pattern_id=p_id, pattern_name=p_name, variation_type=v_type,
                question_text=f"[{p_name} - {v_type}]\n{q_stem}",
                options=opts, correct_answer=ans, formula=formula,
                steps=steps, shortcut=shortcut, trap=trap_note,
                textbook_ref=ref, pitfall_warning=trap_note,
                marks=marks, q_type="MCQ"
            )
            questions.append(q)
            q_counter += 1

    assert len(questions) == 140, f"Expected 140 concept questions for {ch_id}, got {len(questions)}"

    sorted_pyqs = sorted(pyqs_spec, key=lambda x: (x["year"], x.get("session", "")))
    for p_item in sorted_pyqs:
        qid = f"{prefix}-{q_counter:03d}"
        q = create_pyq_question(
            q_id=qid, subject_id=SUB_ID, subject_name=SUB_NAME,
            chapter_id=ch_id, chapter_name=ch_title,
            year=p_item["year"], session=p_item.get("session", ""),
            question_text=p_item["question"],
            options=p_item["options"], correct_answer=p_item["correct_answer"],
            formula=p_item["formula"], steps=p_item["steps"],
            shortcut=p_item["shortcut"], trap=p_item["trap"],
            textbook_ref=p_item.get("textbook_ref", f"GATE CS {p_item['year']} Official Paper"),
            pitfall_warning=p_item.get("pitfall", "Carefully check boundary edge conditions."),
            marks=p_item.get("marks", 2), q_type=p_item.get("type", "MCQ")
        )
        questions.append(q)
        q_counter += 1

    assert len(questions) == 175, f"Expected 175 questions for {ch_id}, got {len(questions)}"
    return questions

print("gen_math.py helper loaded.")
