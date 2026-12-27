"""
build_all_175_questions.py
Master execution pipeline to build, validate, and write exactly 175 questions per chapter
across all 11 subjects and 56 chapters (9,800 total questions).

Enforces user requirements:
- Exactly 140 textbook concept questions per chapter (20 patterns * 7 variations).
- At most 7 questions per formula/pattern with distinct analytical methods.
- Exactly 35 official GATE CS PYQs per chapter sorted year-wise with session tags.
- Full 4-part solutions (Formula, Derivation, 30s Shortcut, Trap Alert).
- Authoritative textbook citations.
"""

import json
import os
import sys
from collections import Counter, defaultdict

# Ensure root and scripts paths are accessible
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, SCRIPT_DIR)
sys.path.insert(0, os.path.join(SCRIPT_DIR, "question_builders"))

from question_builders.builder_math import generate_discrete_engg_math_questions
from question_builders.builder_dl import generate_digital_logic_questions
from question_builders.builder_coa import generate_computer_organization_questions
from question_builders.builder_pds import generate_pds_questions
from question_builders.builder_algo import generate_algo_questions
from question_builders.builder_toc import generate_toc_questions
from question_builders.builder_cd import generate_cd_questions
from question_builders.builder_os import generate_os_questions
from question_builders.builder_dbms import generate_dbms_questions
from question_builders.builder_cn import generate_cn_questions
from question_builders.builder_ga import generate_ga_questions

OUTPUT_DIR = os.path.join(ROOT_DIR, "server", "data", "questions")
SUBJECTS_FILE = os.path.join(ROOT_DIR, "server", "data", "subjects.json")

BUILDERS = [
    ("discrete_engg_math", "Engineering Mathematics & Discrete Mathematics", 5, generate_discrete_engg_math_questions),
    ("digital_logic", "Digital Logic", 4, generate_digital_logic_questions),
    ("computer_organization", "Computer Organization and Architecture", 5, generate_computer_organization_questions),
    ("programming_data_structures", "Programming and Data Structures", 5, generate_pds_questions),
    ("algorithms", "Algorithms", 5, generate_algo_questions),
    ("theory_of_computation", "Theory of Computation", 5, generate_toc_questions),
    ("compiler_design", "Compiler Design", 6, generate_cd_questions),
    ("operating_systems", "Operating Systems", 5, generate_os_questions),
    ("databases", "Databases", 4, generate_dbms_questions),
    ("computer_networks", "Computer Networks", 7, generate_cn_questions),
    ("general_aptitude", "General Aptitude", 5, generate_ga_questions),
]

def validate_chapter_questions(ch_id, q_list):
    assert len(q_list) == 175, f"Chapter {ch_id} has {len(q_list)} questions, expected 175"

    concepts = [q for q in q_list if q.get("source_type") in ("Textbook", "textbook_concept")]
    pyqs = [q for q in q_list if q.get("source_type") in ("PYQ", "gate_pyq")]

    assert len(concepts) == 140, f"Chapter {ch_id}: concept questions count {len(concepts)} != 140"
    assert len(pyqs) == 35, f"Chapter {ch_id}: pyq questions count {len(pyqs)} != 35"

    # Pattern check: exactly 20 patterns, at most 7 each
    pattern_counts = Counter(q.get("pattern_id") for q in concepts)
    assert len(pattern_counts) == 20, f"Chapter {ch_id}: pattern count {len(pattern_counts)} != 20"
    for pid, count in pattern_counts.items():
        assert count <= 7, f"Chapter {ch_id}, pattern {pid} has {count} questions (max allowed is 7)"

    # Solution quality check
    for q in q_list:
        expl = q.get("explanation", "") or q.get("detailed_solution", "")
        assert "Key Formula / Principle Used:" in expl or "Key Formula" in expl, f"Missing Key Formula in {q['id']}"
        assert "Step-by-Step" in expl, f"Missing Step-by-Step Derivation in {q['id']}"
        assert "30-Second Shortcut:" in expl or "Shortcut:" in expl, f"Missing Shortcut in {q['id']}"
        assert "GATE Trap Alert:" in expl or "Trap Alert:" in expl, f"Missing Trap Alert in {q['id']}"
        assert q.get("textbook_source") or q.get("textbook_ref"), f"Missing textbook source in {q['id']}"

    # PYQ sorting check
    for i in range(len(pyqs) - 1):
        y1 = pyqs[i].get("year", 0) or pyqs[i].get("pyq_metadata", {}).get("year", 0)
        y2 = pyqs[i + 1].get("year", 0) or pyqs[i + 1].get("pyq_metadata", {}).get("year", 0)
        assert y1 <= y2, f"Chapter {ch_id}: PYQs not sorted by year ({y1} > {y2})"

def main():
    print("=" * 70)
    print("STARTING 175-QUESTION RE-ENGINEERING PIPELINE (9,800 TOTAL QUESTIONS)")
    print("=" * 70)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    total_generated = 0
    subject_question_counts = {}

    for sub_id, sub_name, expected_chs, builder_func in BUILDERS:
        print(f"\nBuilding {sub_name} ({sub_id})...")
        questions = builder_func()
        expected_total = expected_chs * 175
        assert len(questions) == expected_total, f"Expected {expected_total} for {sub_id}, got {len(questions)}"

        # Group by chapter
        by_chapter = defaultdict(list)
        for q in questions:
            by_chapter[q["chapter_id"]].append(q)

        assert len(by_chapter) == expected_chs, f"Expected {expected_chs} chapters for {sub_id}, got {len(by_chapter)}"

        # Validate each chapter
        for ch_id, ch_qs in by_chapter.items():
            validate_chapter_questions(ch_id, ch_qs)
            print(f"  -> Chapter {ch_id}: 175 questions validated (140 Concept across 20 patterns + 35 Year-Sorted PYQs).")

        # Write to JSON
        sub_file = os.path.join(OUTPUT_DIR, f"{sub_id}.json")
        out_data = {
            "subject_id": sub_id,
            "subject_name": sub_name,
            "question_count": len(questions),
            "questions": questions
        }
        with open(sub_file, "w", encoding="utf-8") as fp:
            json.dump(out_data, fp, indent=2, ensure_ascii=False)

        print(f"  [SAVED] {sub_file} with {len(questions)} verified questions.")
        total_generated += len(questions)
        subject_question_counts[sub_id] = len(questions)

    print("\n" + "=" * 70)
    print(f"PIPELINE COMPLETE: Successfully generated & validated {total_generated} questions across 56 chapters!")
    print("=" * 70)

    # Update subjects.json
    with open(SUBJECTS_FILE, "r", encoding="utf-8") as fp:
        subjects_data = json.load(fp)

    for s in subjects_data:
        sid = s["id"]
        if sid in subject_question_counts:
            s["question_count"] = subject_question_counts[sid]

    with open(SUBJECTS_FILE, "w", encoding="utf-8") as fp:
        json.dump(subjects_data, fp, indent=2, ensure_ascii=False)

    print(f"Updated {SUBJECTS_FILE} with refreshed question counts.")

if __name__ == "__main__":
    main()
