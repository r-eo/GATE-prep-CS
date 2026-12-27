"""
common.py
Shared schema builder, deterministic option shuffler, and strict quality validator
for solver-verified GATE CS 2027 practice questions (server/data/practice/*.json).
"""

from __future__ import annotations

import json
import math
import random
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
PRACTICE_DIR = ROOT_DIR / "server" / "data" / "practice"
CURRICULUM_PATH = ROOT_DIR / "server" / "data" / "curriculum_map.json"

BANNED_PHRASES = [
    "strict governing invariant",
    "concrete instance operating under",
    "if the evaluated output metric is strictly",
    "composite pipeline combining",
    "extremum boundary condition for",
    "incorrectly assumes that",
    "official gate cs",
    "metric = n",
    "recall fundamental definition",
    "verify axiom",
    "confirm correctness",
    "todo",
    "placeholder",
]


def load_curriculum() -> dict[str, list[dict[str, Any]]]:
    return json.loads(CURRICULUM_PATH.read_text(encoding="utf-8"))


def make_mcq(
    *,
    q_id: str,
    subject_id: str,
    subject_name: str,
    chapter_id: str,
    chapter_title: str,
    subtopic: str,
    tier: str,
    difficulty: str,
    marks: int,
    question: str,
    correct_text: str,
    distractors: list[str],
    formula: str,
    steps: list[str],
    shortcut: str,
    trap: str,
    textbook_ref: str,
    seed_key: str | None = None,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Builds a validated MCQ with 4 unique options and deterministically shuffled answer position."""
    cleaned_d = [str(d).strip() for d in distractors if str(d).strip() and str(d).strip() != str(correct_text).strip()]
    # Deduplicate preserving order
    unique_d: list[str] = []
    for d in cleaned_d:
        if d not in unique_d:
            unique_d.append(d)
    if len(unique_d) < 3:
        raise ValueError(f"{q_id}: need 3 distinct distractors different from '{correct_text}', got {unique_d}")

    pool = [str(correct_text).strip(), unique_d[0], unique_d[1], unique_d[2]]
    rng = random.Random(seed_key or q_id)
    rng.shuffle(pool)
    letters = ["A", "B", "C", "D"]
    ans_letter = letters[pool.index(str(correct_text).strip())]
    options = [f"{letters[i]}) {pool[i]}" for i in range(4)]

    neg = 0.33 if marks == 1 else 0.66
    sol = format_solution(formula, steps, shortcut, trap, textbook_ref)
    return {
        "id": q_id,
        "ref_code": q_id,
        "subject_id": subject_id,
        "subject_name": subject_name,
        "chapter_id": chapter_id,
        "chapter": chapter_title,
        "topic": chapter_title,
        "subtopic": subtopic,
        "source_type": "Practice",
        "tier": tier,
        "difficulty": difficulty,
        "tags": tags or [subject_id, difficulty, tier, "practice"],
        "header": f"{subtopic} ({marks} Mark{'s' if marks > 1 else ''}, {difficulty.title()})",
        "type": "MCQ",
        "question": question.strip(),
        "images": [],
        "has_image": False,
        "options": options,
        "correct_answer": ans_letter,
        "answer_raw": ans_letter,
        "marks": marks,
        "negative_marks": neg,
        "detailed_solution": sol,
        "pitfall_warning": trap.strip(),
        "textbook_ref": textbook_ref.strip(),
        "year": None,
    }


def make_msq(
    *,
    q_id: str,
    subject_id: str,
    subject_name: str,
    chapter_id: str,
    chapter_title: str,
    subtopic: str,
    tier: str,
    difficulty: str,
    marks: int,
    question: str,
    options_with_truth: list[tuple[str, bool]],
    formula: str,
    steps: list[str],
    shortcut: str,
    trap: str,
    textbook_ref: str,
    seed_key: str | None = None,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Builds a validated MSQ (1 to 4 true options, 0 negative marks)."""
    if len(options_with_truth) != 4:
        raise ValueError(f"{q_id}: MSQ requires exactly 4 options")
    texts = [t.strip() for t, _ in options_with_truth]
    if len(set(texts)) != 4:
        raise ValueError(f"{q_id}: MSQ options must be unique: {texts}")
    if not any(flag for _, flag in options_with_truth):
        raise ValueError(f"{q_id}: MSQ must have at least 1 true option")

    items = [(t.strip(), bool(f)) for t, f in options_with_truth]
    rng = random.Random(seed_key or q_id)
    rng.shuffle(items)
    letters = ["A", "B", "C", "D"]
    options = [f"{letters[i]}) {items[i][0]}" for i in range(4)]
    correct_letters = [letters[i] for i in range(4) if items[i][1]]
    sol = format_solution(formula, steps, shortcut, trap, textbook_ref)
    return {
        "id": q_id,
        "ref_code": q_id,
        "subject_id": subject_id,
        "subject_name": subject_name,
        "chapter_id": chapter_id,
        "chapter": chapter_title,
        "topic": chapter_title,
        "subtopic": subtopic,
        "source_type": "Practice",
        "tier": tier,
        "difficulty": difficulty,
        "tags": tags or [subject_id, difficulty, tier, "msq", "practice"],
        "header": f"{subtopic} (MSQ, {marks} Mark{'s' if marks > 1 else ''}, {difficulty.title()})",
        "type": "MSQ",
        "question": question.strip(),
        "images": [],
        "has_image": False,
        "options": options,
        "correct_answer": correct_letters,
        "answer_raw": ";".join(correct_letters),
        "marks": marks,
        "negative_marks": 0.0,
        "detailed_solution": sol,
        "pitfall_warning": trap.strip(),
        "textbook_ref": textbook_ref.strip(),
        "year": None,
    }


def make_nat(
    *,
    q_id: str,
    subject_id: str,
    subject_name: str,
    chapter_id: str,
    chapter_title: str,
    subtopic: str,
    tier: str,
    difficulty: str,
    marks: int,
    question: str,
    value: float | int,
    tolerance: float = 0.0,
    formula: str,
    steps: list[str],
    shortcut: str,
    trap: str,
    textbook_ref: str,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Builds a validated NAT question with exact finite min/max range (0 negative marks)."""
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{q_id}: NAT value must be finite, got {value}")
    tol = abs(float(tolerance))
    lo = round(num - tol, 4)
    hi = round(num + tol, 4)
    # Format integer values cleanly
    if isinstance(value, int) or (tol == 0.0 and num.is_integer()):
        ans_str = str(int(round(num)))
        raw = ans_str if tol == 0.0 else f"{lo:g}:{hi:g}"
    else:
        ans_str = f"{round(num, 4):g}"
        raw = f"{lo:g}:{hi:g}" if tol > 0 else ans_str
    sol = format_solution(formula, steps, shortcut, trap, textbook_ref)
    return {
        "id": q_id,
        "ref_code": q_id,
        "subject_id": subject_id,
        "subject_name": subject_name,
        "chapter_id": chapter_id,
        "chapter": chapter_title,
        "topic": chapter_title,
        "subtopic": subtopic,
        "source_type": "Practice",
        "tier": tier,
        "difficulty": difficulty,
        "tags": tags or [subject_id, difficulty, tier, "nat", "practice"],
        "header": f"{subtopic} (NAT, {marks} Mark{'s' if marks > 1 else ''}, {difficulty.title()})",
        "type": "NAT",
        "question": question.strip(),
        "images": [],
        "has_image": False,
        "options": [],
        "correct_answer": ans_str,
        "answer_raw": raw,
        "answer_min": lo,
        "answer_max": hi,
        "tolerance": max(tol, 0.01) if tol == 0.0 and not num.is_integer() else tol,
        "marks": marks,
        "negative_marks": 0.0,
        "detailed_solution": sol,
        "pitfall_warning": trap.strip(),
        "textbook_ref": textbook_ref.strip(),
        "year": None,
    }


def format_solution(formula: str, steps: list[str], shortcut: str, trap: str, textbook_ref: str) -> str:
    cleaned = [re.sub(r"^\d+[\.\)]\s*", "", s.strip()) for s in steps if s.strip()]
    if len(cleaned) < 1:
        raise ValueError(f"Solution needs at least 1 concrete derivation step, got {len(cleaned)}")
    step_lines = "\n".join(f"{i+1}. {s}" for i, s in enumerate(cleaned))
    return (
        f"**1. Key Formula / Principle Used:**\n{formula.strip()}\n\n"
        f"**2. Step-by-Step Derivation:**\n{step_lines}\n\n"
        f"**3. 30-Second Exam Shortcut:**\n{shortcut.strip()}\n\n"
        f"**4. GATE Trap Alert:**\n{trap.strip()}\n\n"
        f"*Reference:* {textbook_ref.strip()}"
    )


def validate_and_save(
    *,
    subject_id: str,
    subject_name: str,
    code: str,
    tier: str,
    questions: list[dict[str, Any]],
) -> dict[str, Any]:
    """Strictly validates every question and writes server/data/practice/<subject_id>.json."""
    if not questions:
        raise ValueError(f"{subject_id}: empty question list")

    seen_ids: set[str] = set()
    seen_stems: set[str] = set()
    for q in questions:
        qid = q["id"]
        if qid in seen_ids:
            raise ValueError(f"{subject_id}: duplicate ID '{qid}'")
        seen_ids.add(qid)

        stem_norm = re.sub(r"\s+", " ", q["question"].lower()).strip()
        if stem_norm in seen_stems:
            raise ValueError(f"{subject_id}: duplicate question stem in '{qid}': {q['question'][:90]}")
        seen_stems.add(stem_norm)

        low_q = (q["question"] + " " + q["detailed_solution"]).lower()
        for bad in BANNED_PHRASES:
            if bad in low_q:
                raise ValueError(f"{subject_id}/{qid}: banned template phrase '{bad}'")

        if q["type"] == "MCQ":
            assert len(q["options"]) == 4, f"{qid}: MCQ needs 4 options"
            assert q["correct_answer"] in ("A", "B", "C", "D"), f"{qid}: bad MCQ answer"
            raw_opts = [re.sub(r"^[A-D]\)\s*", "", o).strip() for o in q["options"]]
            assert len(set(raw_opts)) == 4, f"{qid}: duplicate MCQ option text: {raw_opts}"
        elif q["type"] == "MSQ":
            assert len(q["options"]) == 4, f"{qid}: MSQ needs 4 options"
            assert isinstance(q["correct_answer"], list) and len(q["correct_answer"]) >= 1
        elif q["type"] == "NAT":
            assert math.isfinite(float(q["answer_min"])) and math.isfinite(float(q["answer_max"]))
            assert q["answer_min"] <= q["answer_max"]
        else:
            raise ValueError(f"{qid}: unexpected practice type '{q['type']}'")

        if len(q["detailed_solution"]) < 140:
            raise ValueError(f"{qid}: solution too thin ({len(q['detailed_solution'])} chars)")

    tcounts = dict(Counter(q["type"] for q in questions))
    mcq_dist = dict(Counter(q["correct_answer"] for q in questions if q["type"] == "MCQ"))
    ch_counts = dict(Counter(q["chapter_id"] for q in questions))

    PRACTICE_DIR.mkdir(parents=True, exist_ok=True)
    out = {
        "subject_id": subject_id,
        "subject_name": subject_name,
        "code": code,
        "tier": tier,
        "question_count": len(questions),
        "type_counts": tcounts,
        "chapter_counts": ch_counts,
        "mcq_answer_distribution": mcq_dist,
        "questions": questions,
    }
    out_path = PRACTICE_DIR / f"{subject_id}.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[SAVED] {out_path.name}: {len(questions)} Qs | types={tcounts} | mcq_dist={mcq_dist}")
    return out
