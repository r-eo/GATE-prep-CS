"""
build_mock_series.py
Generates a 10-Test Full-Length GATE CS 2027 Mock Series under server/data/mocks/.

Each mock strictly follows the official GATE CS blueprint:
- 65 questions, 100 marks, 180 minutes
- Section GA (General Aptitude): 10 questions (5 x 1m + 5 x 2m = 15 marks)
- Section CS (Computer Science & IT): 55 questions (25 x 1m + 30 x 2m = 85 marks)
- Zero SUBJ questions; zero duplicate question IDs across all 10 tests (650 unique Qs)
- Balanced MCQ/MSQ/NAT mix, weighted toward Tier 1 scoring subjects (DM, GA, PDS, DBMS, CN)
  and keeping Tier 3 (COA, DL) focused on high-yield PYQs and core patterns.
- Deterministic seeded selection (seed = 2027) for reproducibility.
"""

from __future__ import annotations

import json
import math
import random
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "server" / "data"
QUESTIONS_DIR = DATA_DIR / "questions"
PRACTICE_DIR = DATA_DIR / "practice"
MOCKS_DIR = DATA_DIR / "mocks"

AUTO_TYPES = frozenset({"MCQ", "MSQ", "NAT"})

# Official-aligned + Tier-1-prioritized CS subject quotas per mock (sum = 55)
CS_SUBJECT_QUOTAS: list[tuple[str, int]] = [
    ("programming_data_structures", 7),  # Tier 1
    ("discrete_mathematics", 6),         # Tier 1
    ("databases", 6),                    # Tier 1
    ("computer_networks", 6),            # Tier 1
    ("algorithms", 6),                   # Tier 2
    ("engineering_mathematics", 5),      # Tier 2
    ("operating_systems", 5),            # Tier 2
    ("theory_of_computation", 5),        # Tier 2
    ("compiler_design", 3),              # Tier 2
    ("computer_organization", 3),        # Tier 3 High-Yield
    ("digital_logic", 3),                # Tier 3 High-Yield
]

# Target 1-mark count per CS subject per mock (sums to exactly 25; remaining 30 are 2-mark)
# Alternates cleanly for odd/even mocks to keep every subject balanced across 1m & 2m.
CS_ONE_MARK_QUOTAS_EVEN: dict[str, int] = {
    "programming_data_structures": 3,
    "discrete_mathematics": 3,
    "databases": 3,
    "computer_networks": 3,
    "algorithms": 2,
    "engineering_mathematics": 2,
    "operating_systems": 2,
    "theory_of_computation": 2,
    "compiler_design": 2,
    "computer_organization": 1,
    "digital_logic": 2,
}
CS_ONE_MARK_QUOTAS_ODD: dict[str, int] = {
    "programming_data_structures": 3,
    "discrete_mathematics": 3,
    "databases": 2,
    "computer_networks": 2,
    "algorithms": 3,
    "engineering_mathematics": 3,
    "operating_systems": 2,
    "theory_of_computation": 2,
    "compiler_design": 1,
    "computer_organization": 2,
    "digital_logic": 2,
}

# (id, title, focus, description, target_pyq_ratio, difficulty_mode)
MOCK_SPECS: list[tuple[str, str, str, str, float, str]] = [
    (
        "mock_01",
        "Mock Test 01 — PYQ Foundation I",
        "PYQ-Heavy Foundation (80% PYQ / 20% Practice)",
        "Classic official GATE CS questions paired with core Tier-1 warm-up drills to calibrate pacing and accuracy.",
        0.80,
        "foundation",
    ),
    (
        "mock_02",
        "Mock Test 02 — PYQ Foundation II",
        "PYQ-Heavy Foundation (80% PYQ / 20% Practice)",
        "Broad syllabus coverage anchored in recent GATE papers with zero overlap against Mock 01.",
        0.80,
        "foundation",
    ),
    (
        "mock_03",
        "Mock Test 03 — PYQ Foundation III",
        "PYQ-Heavy Foundation (75% PYQ / 25% Practice)",
        "Official multi-year GATE PYQs supplemented with solver-verified numerical and MSQ checkpoints.",
        0.75,
        "foundation",
    ),
    (
        "mock_04",
        "Mock Test 04 — Balanced Simulation I",
        "Balanced Official Simulation (55% PYQ / 45% Practice)",
        "Mirrors modern GATE CS MCQ/MSQ/NAT structure with balanced emphasis across Tier 1 and Tier 2.",
        0.55,
        "balanced",
    ),
    (
        "mock_05",
        "Mock Test 05 — Balanced Simulation II",
        "Balanced Official Simulation (55% PYQ / 45% Practice)",
        "Full-length exam stamina test mixing contemporary PYQs with fresh textbook-derived derivations.",
        0.55,
        "balanced",
    ),
    (
        "mock_06",
        "Mock Test 06 — Balanced Simulation III",
        "Balanced Official Simulation (50% PYQ / 50% Practice)",
        "Equal blend of official GATE questions and solver-verified drills targeting partial-formula twists.",
        0.50,
        "balanced",
    ),
    (
        "mock_07",
        "Mock Test 07 — Tier-1 Mastery Sprint I",
        "Tier-1 Scoring Challenge (35% PYQ / 65% Practice)",
        "Sharp focus on high-yield scoring traps in DM, GA, PDS, DBMS, and CN alongside tougher 2-mark NAT/MSQ items.",
        0.35,
        "hard",
    ),
    (
        "mock_08",
        "Mock Test 08 — Tier-1 Mastery Sprint II",
        "Tier-1 Scoring Challenge (35% PYQ / 65% Practice)",
        "High-discrimination mock testing edge cases, multi-select reasoning, and time pressure management.",
        0.35,
        "hard",
    ),
    (
        "mock_09",
        "Mock Test 09 — Grand Finale Capstone I",
        "Full-Difficulty Capstone (40% PYQ / 60% Practice)",
        "Complete GATE 2027 dress rehearsal combining tricky PYQs with demanding solver-verified problems.",
        0.40,
        "capstone",
    ),
    (
        "mock_10",
        "Mock Test 10 — Grand Finale Capstone II",
        "Full-Difficulty Capstone (40% PYQ / 60% Practice)",
        "Final full-length GATE CS 2027 mock designed to stress-test elimination, virtual calculator speed, and accuracy.",
        0.40,
        "capstone",
    ),
]


def _is_finite_num(val: Any) -> bool:
    if isinstance(val, bool) or val is None:
        return False
    try:
        return math.isfinite(float(val))
    except (TypeError, ValueError):
        return False


def _is_gradable(q: dict[str, Any]) -> bool:
    q_type = str(q.get("type") or "").strip().upper()
    if q_type not in AUTO_TYPES:
        return False
    if not str(q.get("id") or "").strip():
        return False

    if q_type == "NAT":
        has_range = _is_finite_num(q.get("answer_min")) and _is_finite_num(q.get("answer_max"))
        has_val = _is_finite_num(q.get("correct_answer"))
        return has_range or has_val

    if q_type == "MSQ":
        ans = q.get("correct_answer")
        if isinstance(ans, list):
            return len([x for x in ans if str(x).strip()]) >= 1
        return isinstance(ans, str) and bool(ans.strip())

    # MCQ
    ans = q.get("correct_answer")
    return isinstance(ans, str) and ans.strip().upper() in {"A", "B", "C", "D"}


def _has_question_asset(q: dict[str, Any]) -> bool:
    if q.get("images"):
        return all((ROOT / "public" / str(p).lstrip("/")).is_file() for p in q["images"])
    return bool(str(q.get("question") or "").strip())


def _canonical_marks(q: dict[str, Any]) -> int:
    raw = q.get("marks")
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return 2 if float(raw) >= 1.5 else 1
    diff = str(q.get("difficulty") or "").strip().lower()
    return 2 if diff == "hard" else 1


def _negative_for(q_type: str, marks: int) -> float:
    if q_type != "MCQ":
        return 0.0
    return 0.67 if marks == 2 else 0.33


def _load_pool(subject_id: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    pyq_qs: list[dict[str, Any]] = []
    prac_qs: list[dict[str, Any]] = []

    pyq_path = QUESTIONS_DIR / f"{subject_id}.json"
    if pyq_path.is_file():
        data = json.loads(pyq_path.read_text(encoding="utf-8"))
        for q in data.get("questions") or []:
            if _is_gradable(q) and _has_question_asset(q):
                pyq_qs.append(q)

    prac_path = PRACTICE_DIR / f"{subject_id}.json"
    if prac_path.is_file():
        data = json.loads(prac_path.read_text(encoding="utf-8"))
        for q in data.get("questions") or []:
            if _is_gradable(q) and _has_question_asset(q):
                prac_qs.append(q)

    return pyq_qs, prac_qs


def _score_candidate(
    q: dict[str, Any],
    *,
    source_type: str,
    want_marks: int,
    want_pyq: bool,
    difficulty_mode: str,
    rng: random.Random,
    prefer_type: str | None = None,
) -> tuple[float, float]:
    score = 0.0
    actual_source_match = (source_type == "PYQ") == want_pyq
    score += 40.0 if actual_source_match else 0.0

    # Prefer natural marks match strongly so 1m/2m pacing feels authentic
    q_marks = _canonical_marks(q)
    score += 20.0 if q_marks == want_marks else -5.0

    q_type = str(q.get("type") or "MCQ").strip().upper()
    if prefer_type and q_type == prefer_type:
        score += 12.0

    # Prefer modern PYQs (2014+) for cleaner GATE phrasing and official MSQ/NAT style
    if source_type == "PYQ":
        yr = q.get("year")
        if isinstance(yr, int) and not isinstance(yr, bool):
            if yr >= 2020:
                score += 8.0
            elif yr >= 2014:
                score += 5.0
            elif yr >= 2005:
                score += 2.0

    # Difficulty alignment
    diff = str(q.get("difficulty") or "medium").strip().lower()
    if diff == "normal":
        diff = "medium"
    if difficulty_mode == "foundation":
        score += {"easy": 4.0, "medium": 5.0, "hard": 1.0}.get(diff, 2.0)
    elif difficulty_mode == "balanced":
        score += {"easy": 3.0, "medium": 6.0, "hard": 3.0}.get(diff, 2.0)
    elif difficulty_mode == "hard":
        score += {"easy": 0.5, "medium": 4.5, "hard": 7.0}.get(diff, 2.0)
    else:  # capstone
        score += {"easy": 1.0, "medium": 5.0, "hard": 6.5}.get(diff, 2.0)

    # Small boost for clean MCQ option lists (avoid bare A/B/C/D when options text exists)
    opts = q.get("options") or []
    if q_type in ("MCQ", "MSQ") and len(opts) >= 4:
        score += 1.0

    return (score, rng.random())


def _pick_unique(
    pool_pyq: list[dict[str, Any]],
    pool_prac: list[dict[str, Any]],
    used_ids: set[str],
    *,
    want_marks: int,
    want_pyq: bool,
    difficulty_mode: str,
    rng: random.Random,
    prefer_type: str | None = None,
) -> tuple[dict[str, Any], str]:
    best_tuple: tuple[tuple[float, float], dict[str, Any], str] | None = None

    for q in pool_pyq:
        qid = q["id"]
        if qid in used_ids:
            continue
        key = _score_candidate(
            q,
            source_type="PYQ",
            want_marks=want_marks,
            want_pyq=want_pyq,
            difficulty_mode=difficulty_mode,
            rng=rng,
            prefer_type=prefer_type,
        )
        if best_tuple is None or key > best_tuple[0]:
            best_tuple = (key, q, "PYQ")

    for q in pool_prac:
        qid = q["id"]
        if qid in used_ids:
            continue
        key = _score_candidate(
            q,
            source_type="Practice",
            want_marks=want_marks,
            want_pyq=want_pyq,
            difficulty_mode=difficulty_mode,
            rng=rng,
            prefer_type=prefer_type,
        )
        if best_tuple is None or key > best_tuple[0]:
            best_tuple = (key, q, "Practice")

    if best_tuple is None:
        raise RuntimeError("Exhausted unique question pool while building mock series!")

    _, chosen_q, chosen_src = best_tuple
    used_ids.add(chosen_q["id"])
    return chosen_q, chosen_src


def build_mocks() -> None:
    assert sum(q for _, q in CS_SUBJECT_QUOTAS) == 55
    assert sum(CS_ONE_MARK_QUOTAS_EVEN.values()) == 25
    assert sum(CS_ONE_MARK_QUOTAS_ODD.values()) == 25

    rng = random.Random(2027)
    MOCKS_DIR.mkdir(parents=True, exist_ok=True)

    all_subject_ids = ["general_aptitude"] + [sid for sid, _ in CS_SUBJECT_QUOTAS]
    pools: dict[str, tuple[list[dict[str, Any]], list[dict[str, Any]]]] = {
        sid: _load_pool(sid) for sid in all_subject_ids
    }

    print("Loaded eligible (non-SUBJ, gradable, verified-asset) pools:")
    for sid in all_subject_ids:
        pyq_l, prac_l = pools[sid]
        print(f"  {sid:30s}: PYQ={len(pyq_l):4d}  Practice={len(prac_l):3d}  Total={len(pyq_l)+len(prac_l):4d}")

    used_ids: set[str] = set()
    index_entries: list[dict[str, Any]] = []

    for idx, (mock_id, title, focus, desc, pyq_ratio, diff_mode) in enumerate(MOCK_SPECS, start=1):
        # 1. Section GA: 5 x 1m + 5 x 2m = 10 Qs, 15 marks
        ga_marks_plan = [1, 1, 1, 1, 1, 2, 2, 2, 2, 2]
        ga_pyq_target = round(len(ga_marks_plan) * pyq_ratio)
        ga_source_plan = [True] * ga_pyq_target + [False] * (len(ga_marks_plan) - ga_pyq_target)
        rng.shuffle(ga_source_plan)

        ga_items: list[dict[str, Any]] = []
        type_mix: Counter[str] = Counter()
        source_mix: Counter[str] = Counter()
        ga_pyq_pool, ga_prac_pool = pools["general_aptitude"]

        for slot_i, (m_val, want_pyq) in enumerate(zip(ga_marks_plan, ga_source_plan, strict=True)):
            # Gently introduce 1-2 NAT/MSQ when picking Practice GA so GA feels crisp
            pref_type = "NAT" if (not want_pyq and slot_i % 3 == 0) else None
            q, src = _pick_unique(
                ga_pyq_pool,
                ga_prac_pool,
                used_ids,
                want_marks=m_val,
                want_pyq=want_pyq,
                difficulty_mode=diff_mode,
                rng=rng,
                prefer_type=pref_type,
            )
            qt = str(q["type"]).strip().upper()
            ga_items.append({
                "q_id": q["id"],
                "subject_id": "general_aptitude",
                "source_type": src,
                "marks": m_val,
                "negative_marks": _negative_for(qt, m_val),
            })
            type_mix[qt] += 1
            source_mix[src] += 1

        # 2. Section CS: 55 Qs (25 x 1m + 30 x 2m = 85 marks)
        one_mark_map = CS_ONE_MARK_QUOTAS_ODD if (idx % 2 == 1) else CS_ONE_MARK_QUOTAS_EVEN
        cs_slots: list[tuple[str, int]] = []
        for sid, total_q in CS_SUBJECT_QUOTAS:
            n_1m = one_mark_map[sid]
            n_2m = total_q - n_1m
            cs_slots.extend([(sid, 1)] * n_1m)
            cs_slots.extend([(sid, 2)] * n_2m)

        assert len(cs_slots) == 55
        assert sum(m for _, m in cs_slots) == 85

        cs_pyq_target = round(len(cs_slots) * pyq_ratio)
        cs_source_plan = [True] * cs_pyq_target + [False] * (len(cs_slots) - cs_pyq_target)
        rng.shuffle(cs_source_plan)

        # Target balanced GATE CS question-type mix (~31 MCQ, ~11 MSQ, ~13 NAT out of 55 CS)
        cs_pref_types = ["MCQ"] * 30 + ["NAT"] * 15 + ["MSQ"] * 10
        rng.shuffle(cs_pref_types)

        cs_items_1m: list[dict[str, Any]] = []
        cs_items_2m: list[dict[str, Any]] = []
        subject_counts: Counter[str] = Counter({"general_aptitude": 10})

        for (sid, m_val), want_pyq, pref_type in zip(cs_slots, cs_source_plan, cs_pref_types, strict=True):
            pyq_pool, prac_pool = pools[sid]
            q, src = _pick_unique(
                pyq_pool,
                prac_pool,
                used_ids,
                want_marks=m_val,
                want_pyq=want_pyq,
                difficulty_mode=diff_mode,
                rng=rng,
                prefer_type=pref_type,
            )
            qt = str(q["type"]).strip().upper()
            item = {
                "q_id": q["id"],
                "subject_id": sid,
                "source_type": src,
                "marks": m_val,
                "negative_marks": _negative_for(qt, m_val),
            }
            if m_val == 1:
                cs_items_1m.append(item)
            else:
                cs_items_2m.append(item)
            type_mix[qt] += 1
            source_mix[src] += 1
            subject_counts[sid] += 1

        # Match official GATE exam ordering: 1-mark items first, then 2-mark items
        rng.shuffle(cs_items_1m)
        rng.shuffle(cs_items_2m)
        cs_items = cs_items_1m + cs_items_2m

        # Validate per-mock invariants strictly
        all_items = ga_items + cs_items
        assert len(all_items) == 65
        assert len(ga_items) == 10 and sum(i["marks"] for i in ga_items) == 15
        assert len(cs_items) == 55 and sum(i["marks"] for i in cs_items) == 85
        assert sum(i["marks"] for i in all_items) == 100
        assert len({i["q_id"] for i in all_items}) == 65
        assert sum(1 for i in ga_items if i["marks"] == 1) == 5
        assert sum(1 for i in ga_items if i["marks"] == 2) == 5
        assert sum(1 for i in cs_items if i["marks"] == 1) == 25
        assert sum(1 for i in cs_items if i["marks"] == 2) == 30

        blueprint = {
            "id": mock_id,
            "title": title,
            "description": desc,
            "focus": focus,
            "duration_minutes": 180,
            "total_questions": 65,
            "total_marks": 100,
            "source_mix": dict(source_mix),
            "type_mix": dict(type_mix),
            "subject_counts": dict(subject_counts),
            "sections": [
                {"code": "GA", "name": "General Aptitude", "items": ga_items},
                {"code": "CS", "name": "Computer Science & Information Technology", "items": cs_items},
            ],
        }
        out_path = MOCKS_DIR / f"{mock_id}.json"
        out_path.write_text(json.dumps(blueprint, indent=2, ensure_ascii=False), encoding="utf-8")

        index_entries.append({
            "id": mock_id,
            "title": title,
            "description": desc,
            "focus": focus,
            "duration_minutes": 180,
            "total_questions": 65,
            "total_marks": 100,
            "source_mix": dict(source_mix),
            "type_mix": dict(type_mix),
            "sections_summary": {"GA": 15, "CS": 85},
        })
        print(
            f"[SAVED] {mock_id}.json | 65 Qs | 100 marks | "
            f"PYQ={source_mix['PYQ']:2d} Prac={source_mix['Practice']:2d} | "
            f"MCQ={type_mix['MCQ']:2d} MSQ={type_mix['MSQ']:2d} NAT={type_mix['NAT']:2d}"
        )

    assert len(used_ids) == 650, f"Expected 650 unique Qs across 10 mocks, got {len(used_ids)}"
    index_payload = {
        "total_mocks": len(index_entries),
        "unique_questions_total": len(used_ids),
        "blueprint": "Official GATE CS: 10 GA (15 marks) + 55 CS (85 marks) = 65 Qs, 100 marks, 180 min",
        "mocks": index_entries,
    }
    (MOCKS_DIR / "index.json").write_text(json.dumps(index_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[DONE] Generated 10 full-length mocks with {len(used_ids)} unique questions (0 duplicates, 0 SUBJ).")


if __name__ == "__main__":
    build_mocks()
