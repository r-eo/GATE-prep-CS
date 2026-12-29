"""
main.py
FastAPI Web Server for GATE CS 2027 Mastery Platform & RAG Intelligent System.
Serves syllabus notes, textbook supplements, PYQ workouts, live quiz grading,
and grounded Gemini RAG tutor.
"""

import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

try:
    from server.rag_engine import rag_engine
except ImportError:
    from rag_engine import rag_engine

BASE_DIR = PROJECT_ROOT
DATA_DIR = BASE_DIR / "server" / "data"
NOTES_DIR = (DATA_DIR / "notes").resolve()
NOTEBOOK_NOTES_DIR = (DATA_DIR / "notebook_notes").resolve()
NOTES_MODULES_DIR = (DATA_DIR / "notes_modules").resolve()
QUESTIONS_DIR = (DATA_DIR / "questions").resolve()
PRACTICE_DIR = (DATA_DIR / "practice").resolve()
MOCKS_DIR = (DATA_DIR / "mocks").resolve()
PUBLIC_DIR = BASE_DIR / "public"
VIDEO_LINKS_PATH = (PUBLIC_DIR / "assets" / "data" / "video_links.json").resolve()

SUBJECT_ID_PATTERN = re.compile(r"^[a-z0-9_]{1,64}$")
MODULE_ID_PATTERN = re.compile(r"^mod-\d{1,2}$")
MOCK_ID_PATTERN = re.compile(r"^mock_\d{2}$")
VALID_QUESTION_TYPES = frozenset({"MCQ", "MSQ", "NAT", "SUBJ"})
VALID_SOURCES = frozenset({"pyq", "practice", "all"})
NAT_RANGE_EPSILON = 1e-6

# Simple in-memory caches keyed by resolved path / (subject_id, source) with mtime_ns validation
_json_cache: dict[Path, tuple[int, Any]] = {}
_filters_cache: dict[tuple[str, str], tuple[tuple[int | None, int | None], dict[str, Any]]] = {}


def _parse_csv_env(name: str, default: list[str]) -> list[str]:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


def _load_json_cached(path: Path) -> Any:
    """Loads JSON from disk and caches it in memory until the file mtime changes."""
    mtime_ns = path.stat().st_mtime_ns
    cached = _json_cache.get(path)
    if cached is not None and cached[0] == mtime_ns:
        return cached[1]
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    _json_cache[path] = (mtime_ns, data)
    return data


def _normalize_source(source: str) -> str:
    norm = (source or "pyq").strip().lower()
    if norm not in VALID_SOURCES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid source '{source}'. Allowed values: pyq, practice, all.",
        )
    return norm


def _resolve_subject_file(
    base_dir: Path,
    subject_id: str,
    label: str,
    *,
    required: bool = True,
) -> Path | None:
    """Validates subject_id strictly and guarantees the resolved path stays inside base_dir."""
    if not SUBJECT_ID_PATTERN.fullmatch(subject_id):
        raise HTTPException(status_code=400, detail=f"Invalid subject_id format: '{subject_id}'.")
    candidate = (base_dir / f"{subject_id}.json").resolve()
    try:
        candidate.relative_to(base_dir)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid subject path.") from exc
    if not candidate.is_file():
        if required:
            raise HTTPException(status_code=404, detail=f"{label} for subject '{subject_id}' not found.")
        return None
    return candidate


def _resolve_mock_file(mock_id: str) -> Path:
    """Validates mock_id strictly against ^mock_\\d{2}$ and keeps resolved path inside MOCKS_DIR."""
    if not MOCK_ID_PATTERN.fullmatch(mock_id):
        raise HTTPException(status_code=400, detail=f"Invalid mock_id format: '{mock_id}'.")
    candidate = (MOCKS_DIR / f"{mock_id}.json").resolve()
    try:
        candidate.relative_to(MOCKS_DIR)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid mock path.") from exc
    if not candidate.is_file():
        raise HTTPException(status_code=404, detail=f"Mock '{mock_id}' not found.")
    return candidate


def _load_subjects_manifest() -> list[dict[str, Any]]:
    manifest_path = (DATA_DIR / "subjects.json").resolve()
    if not manifest_path.is_file():
        raise HTTPException(status_code=404, detail="Subjects manifest not found.")
    data = _load_json_cached(manifest_path)
    return data if isinstance(data, list) else []


def _load_mocks_index() -> dict[str, Any]:
    index_path = (MOCKS_DIR / "index.json").resolve()
    try:
        index_path.relative_to(MOCKS_DIR)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid mocks index path.") from exc
    if not index_path.is_file():
        return {"mocks": [], "total_mocks": 0}
    data = _load_json_cached(index_path)
    if isinstance(data, list):
        return {"mocks": list(data), "total_mocks": len(data)}
    if isinstance(data, dict):
        out = dict(data)
        mocks = out.get("mocks")
        if not isinstance(mocks, list):
            mocks = []
            out["mocks"] = mocks
        out["total_mocks"] = int(out.get("total_mocks") if out.get("total_mocks") is not None else len(mocks))
        return out
    return {"mocks": [], "total_mocks": 0}


def _get_live_subjects_summary() -> dict[str, Any]:
    manifest = _load_subjects_manifest()
    enriched: list[dict[str, Any]] = []
    total_pyqs = 0
    total_practice = 0
    total_chapters = 0

    for entry in manifest:
        if not isinstance(entry, dict):
            continue
        item = dict(entry)
        sub_id = str(item.get("id") or "")
        total_chapters += int(item.get("chapter_count") or 0)

        pyq_count = int(item.get("question_count") or 0)
        practice_count = 0
        tier = str(item.get("tier") or "").strip()
        priority_label = str(item.get("priority_label") or "").strip()

        if SUBJECT_ID_PATTERN.fullmatch(sub_id):
            pyq_path = _resolve_subject_file(QUESTIONS_DIR, sub_id, "Questions", required=False)
            if pyq_path is not None:
                pyq_data = _load_json_cached(pyq_path)
                pyq_qs = pyq_data.get("questions")
                if isinstance(pyq_qs, list):
                    pyq_count = len(pyq_qs)

            prac_path = _resolve_subject_file(PRACTICE_DIR, sub_id, "Practice", required=False)
            if prac_path is not None:
                prac_data = _load_json_cached(prac_path)
                prac_qs = prac_data.get("questions")
                if isinstance(prac_qs, list):
                    practice_count = len(prac_qs)

            nb_path = _resolve_subject_file(NOTEBOOK_NOTES_DIR, sub_id, "Notebook notes", required=False)
            if nb_path is not None:
                nb_data = _load_json_cached(nb_path)
                if isinstance(nb_data, dict):
                    tier = str(nb_data.get("tier") or tier).strip()
                    priority_label = str(nb_data.get("priority_label") or priority_label).strip()

        item["pyq_count"] = pyq_count
        item["practice_count"] = practice_count
        item["question_count"] = pyq_count + practice_count
        item["tier"] = tier or "tier2"
        item["priority_label"] = priority_label or "Tier 2 — Core"

        total_pyqs += pyq_count
        total_practice += practice_count
        enriched.append(item)

    return {
        "subjects": enriched,
        "total_subjects": len(enriched),
        "total_chapters": total_chapters,
        "total_pyqs": total_pyqs,
        "total_practice": total_practice,
        "total_questions": total_pyqs + total_practice,
    }


def _load_subject_source_paths(
    subject_id: str,
    source_norm: str,
) -> tuple[Path | None, Path | None]:
    """Resolves PYQ and Practice paths with consistent 400/404 semantics."""
    pyq_path = _resolve_subject_file(QUESTIONS_DIR, subject_id, "Questions", required=False)
    practice_path = _resolve_subject_file(PRACTICE_DIR, subject_id, "Practice", required=False)
    if source_norm == "pyq" and pyq_path is None:
        raise HTTPException(status_code=404, detail=f"Questions for subject '{subject_id}' not found.")
    if source_norm in ("practice", "all") and pyq_path is None and practice_path is None:
        raise HTTPException(status_code=404, detail=f"Questions for subject '{subject_id}' not found.")
    return pyq_path, practice_path


def _load_subject_question_pool(
    subject_id: str,
    source: str = "pyq",
) -> tuple[str | None, list[dict[str, Any]]]:
    source_norm = _normalize_source(source)
    pyq_path, practice_path = _load_subject_source_paths(subject_id, source_norm)

    subject_name: str | None = None
    questions: list[dict[str, Any]] = []

    if source_norm in ("pyq", "all") and pyq_path is not None:
        pyq_data = _load_json_cached(pyq_path)
        subject_name = subject_name or pyq_data.get("subject_name")
        questions.extend(pyq_data.get("questions") or [])

    if source_norm in ("practice", "all") and practice_path is not None:
        prac_data = _load_json_cached(practice_path)
        subject_name = subject_name or prac_data.get("subject_name")
        questions.extend(prac_data.get("questions") or [])

    return subject_name, questions


def _get_question_map(subject_id: str, source: str = "all") -> dict[str, dict[str, Any]]:
    _, questions = _load_subject_question_pool(subject_id, source)
    q_map: dict[str, dict[str, Any]] = {}
    for q in questions:
        qid = q.get("id")
        if qid and qid not in q_map:
            q_map[qid] = q
    return q_map


def _get_subject_dir_question_map(
    subject_id: str,
    pool_name: str,
    pool_cache: dict[tuple[str, str], dict[str, dict[str, Any]]],
) -> dict[str, dict[str, Any]]:
    cache_key = (subject_id, pool_name)
    if cache_key in pool_cache:
        return pool_cache[cache_key]
    base_dir = PRACTICE_DIR if pool_name == "practice" else QUESTIONS_DIR
    label = "Practice" if pool_name == "practice" else "Questions"
    path = _resolve_subject_file(base_dir, subject_id, label, required=False)
    q_map: dict[str, dict[str, Any]] = {}
    if path is not None:
        data = _load_json_cached(path)
        for q in data.get("questions") or []:
            qid = q.get("id")
            if qid:
                q_map[qid] = q
    pool_cache[cache_key] = q_map
    return q_map


def _resolve_mock_item_question(
    item: dict[str, Any],
    pool_cache: dict[tuple[str, str], dict[str, dict[str, Any]]],
) -> dict[str, Any]:
    q_id = str(item.get("q_id") or "").strip()
    subject_id = str(item.get("subject_id") or "").strip()
    source_type = str(item.get("source_type") or "").strip().lower()

    if not q_id or not subject_id:
        raise HTTPException(status_code=500, detail="Malformed mock blueprint item missing q_id or subject_id.")

    if source_type == "practice":
        pools = ("practice",)
    elif source_type == "pyq":
        pools = ("pyq",)
    else:
        pools = ("pyq", "practice")

    for pool_name in pools:
        q_map = _get_subject_dir_question_map(subject_id, pool_name, pool_cache)
        if q_id in q_map:
            return q_map[q_id]

    raise HTTPException(
        status_code=500,
        detail=f"Mock item '{q_id}' ({subject_id}/{item.get('source_type') or 'unknown'}) could not be hydrated.",
    )


def _get_subject_names_by_id() -> dict[str, str]:
    manifest = _load_subjects_manifest()
    return {
        str(s["id"]): str(s.get("name") or s["id"])
        for s in manifest
        if isinstance(s, dict) and s.get("id")
    }


def _dotted_code_sort_key(item: dict[str, Any]) -> tuple[int, tuple[int, ...], str, str]:
    code = item.get("code", "")
    title = item.get("title", "")
    parts = code.split(".") if code else []
    if parts and all(part.isdigit() for part in parts):
        return (0, tuple(int(part) for part in parts), code, title)
    return (1, (), code, title)


def _compute_subject_filters(
    subject_id: str,
    subject_name: str | None,
    questions: list[dict[str, Any]],
    source_norm: str,
) -> dict[str, Any]:
    chapters_map: dict[str, dict[str, Any]] = {}
    types_count: dict[str, int] = {}
    difficulties_count: dict[str, int] = {}
    tiers_count: dict[str, int] = {}
    years_set: set[int] = set()

    for q in questions:
        ch_id = str(q.get("chapter_id") or "")
        ch_title = str(q.get("chapter") or q.get("topic") or ch_id)
        if ch_id not in chapters_map:
            chapters_map[ch_id] = {
                "chapter_id": ch_id,
                "title": ch_title,
                "count": 0,
                "_subtopics": {},
            }
        ch_entry = chapters_map[ch_id]
        ch_entry["count"] += 1

        st_code = str(q.get("subtopic_code") or "").strip()
        st_title = str(q.get("subtopic") or q.get("topic") or "").strip()
        if st_code or st_title:
            st_key = (st_code, st_title)
            sub_map = ch_entry["_subtopics"]
            if st_key not in sub_map:
                sub_map[st_key] = {"code": st_code, "title": st_title, "count": 0}
            sub_map[st_key]["count"] += 1

        q_type = str(q.get("type") or "").strip().upper()
        if q_type:
            types_count[q_type] = types_count.get(q_type, 0) + 1

        diff = str(q.get("difficulty") or "").strip().lower()
        if diff:
            difficulties_count[diff] = difficulties_count.get(diff, 0) + 1

        tier = str(q.get("tier") or "").strip().lower()
        if tier:
            tiers_count[tier] = tiers_count.get(tier, 0) + 1

        yr = q.get("year")
        if isinstance(yr, int) and not isinstance(yr, bool):
            years_set.add(yr)

    chapters_out: list[dict[str, Any]] = []
    for ch_entry in chapters_map.values():
        subtopics_list = sorted(ch_entry["_subtopics"].values(), key=_dotted_code_sort_key)
        chapters_out.append({
            "chapter_id": ch_entry["chapter_id"],
            "title": ch_entry["title"],
            "count": ch_entry["count"],
            "subtopics": subtopics_list,
        })

    type_order = ("MCQ", "MSQ", "NAT", "SUBJ")
    ordered_types = {t: types_count[t] for t in type_order if t in types_count}
    for t in sorted(types_count):
        if t not in ordered_types:
            ordered_types[t] = types_count[t]

    diff_order = ("easy", "normal", "hard")
    ordered_diffs = {d: difficulties_count[d] for d in diff_order if d in difficulties_count}
    for d in sorted(difficulties_count):
        if d not in ordered_diffs:
            ordered_diffs[d] = difficulties_count[d]

    tier_order = ("tier1", "tier2", "high_yield")
    ordered_tiers = {t: tiers_count[t] for t in tier_order if t in tiers_count}
    for t in sorted(tiers_count):
        if t not in ordered_tiers:
            ordered_tiers[t] = tiers_count[t]

    return {
        "subject_id": subject_id,
        "subject_name": subject_name,
        "source": source_norm,
        "total_questions": len(questions),
        "chapters": chapters_out,
        "types": ordered_types,
        "difficulties": ordered_diffs,
        "tiers": ordered_tiers,
        "years": sorted(years_set, reverse=True),
    }


def _get_subject_filters_cached(subject_id: str, source: str = "pyq") -> dict[str, Any]:
    source_norm = _normalize_source(source)
    pyq_path, practice_path = _load_subject_source_paths(subject_id, source_norm)

    pyq_mtime = pyq_path.stat().st_mtime_ns if (source_norm in ("pyq", "all") and pyq_path is not None) else None
    prac_mtime = (
        practice_path.stat().st_mtime_ns if (source_norm in ("practice", "all") and practice_path is not None) else None
    )
    mtime_token = (pyq_mtime, prac_mtime)
    cache_key = (subject_id, source_norm)

    cached = _filters_cache.get(cache_key)
    if cached is not None and cached[0] == mtime_token:
        return cached[1]

    subject_name: str | None = None
    questions: list[dict[str, Any]] = []
    if source_norm in ("pyq", "all") and pyq_path is not None:
        pyq_data = _load_json_cached(pyq_path)
        subject_name = subject_name or pyq_data.get("subject_name")
        questions.extend(pyq_data.get("questions") or [])
    if source_norm in ("practice", "all") and practice_path is not None:
        prac_data = _load_json_cached(practice_path)
        subject_name = subject_name or prac_data.get("subject_name")
        questions.extend(prac_data.get("questions") or [])

    if subject_name is None:
        subject_name = _get_subject_names_by_id().get(subject_id)

    filters = _compute_subject_filters(subject_id, subject_name, questions, source_norm)
    _filters_cache[cache_key] = (mtime_token, filters)
    return filters


def _matches_search(q: dict[str, Any], needle: str) -> bool:
    for field in ("question", "header", "subtopic", "ref_code"):
        val = q.get(field)
        if val is not None and needle in str(val).lower():
            return True
    tags = q.get("tags")
    if isinstance(tags, list):
        return any(tag is not None and needle in str(tag).lower() for tag in tags)
    return False


def _parse_finite_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        num = float(text)
    except (TypeError, ValueError):
        return None
    return num if math.isfinite(num) else None


ALLOWED_ORIGINS = _parse_csv_env(
    "ALLOWED_ORIGINS",
    ["http://127.0.0.1:8000", "http://localhost:8000"],
)
ALLOWED_HOSTS = _parse_csv_env(
    "ALLOWED_HOSTS",
    ["127.0.0.1", "localhost", "testserver"],
)

app = FastAPI(
    title="GATE CS 2027 Comprehensive Workout Platform",
    description="Intelligent preparation platform with syllabus notes, textbook supplements, real PYQs, and grounded Gemini RAG tutor.",
    version="1.2.0",
)

app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.middleware("http")
async def add_security_and_cache_headers(request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path.endswith((".js", ".css", ".html")) or path == "/":
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"

    # Baseline defense-in-depth headers (no third-party origins required once KaTeX/DOMPurify are local)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; "
        "font-src 'self' data:; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "frame-ancestors 'none'"
    )
    return response


# Request Models
class QuizSubmission(BaseModel):
    subject_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-z0-9_]+$")
    answers: dict[str, Any] = Field(default_factory=dict)

    @field_validator("answers")
    @classmethod
    def validate_answers_size(cls, value: dict[str, Any]) -> dict[str, Any]:
        if len(value) > 5000:
            raise ValueError("Too many answers submitted in a single request (max 5000).")
        return value


class MockSubmission(BaseModel):
    answers: dict[str, Any] = Field(default_factory=dict)

    @field_validator("answers")
    @classmethod
    def validate_answers_size(cls, value: dict[str, Any]) -> dict[str, Any]:
        if len(value) > 100:
            raise ValueError("Too many answers submitted for a mock exam (max 100).")
        return value


class AIAskRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    subject_id: str | None = Field(default=None, max_length=64)
    question_id: str | None = Field(default=None, max_length=64)
    chapter_id: str | None = Field(default=None, max_length=128)
    chapter_title: str | None = Field(default=None, max_length=256)
    subtopic: str | None = Field(default=None, max_length=256)

    @field_validator("subject_id")
    @classmethod
    def validate_subject_id(cls, value: str | None) -> str | None:
        if value is not None and not SUBJECT_ID_PATTERN.fullmatch(value):
            raise ValueError("Invalid subject_id format.")
        return value


@app.get("/api/subjects")
def get_subjects():
    summary = _get_live_subjects_summary()
    return {
        "subjects": summary["subjects"],
        "total_subjects": summary["total_subjects"],
        "total_pyqs": summary["total_pyqs"],
        "total_practice": summary["total_practice"],
        "total_questions": summary["total_questions"],
    }


@app.get("/api/notebook/{subject_id}")
def get_subject_notebook(subject_id: str):
    nb_path = _resolve_subject_file(NOTEBOOK_NOTES_DIR, subject_id, "Notebook notes")
    return _load_json_cached(nb_path)


def _tier_sort_rank(tier: str) -> int:
    t = (tier or "").strip().lower()
    if t == "tier1":
        return 0
    if t == "high_yield":
        return 2
    return 1


def _load_video_links_cached() -> dict[str, Any]:
    if not VIDEO_LINKS_PATH.is_file():
        return {}
    return _load_json_cached(VIDEO_LINKS_PATH)


def _build_chapter_lookup(nb_data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {c["chapter_id"]: c for c in nb_data.get("chapters", []) if isinstance(c, dict) and c.get("chapter_id")}


def _compute_module_metrics(mod: dict[str, Any], ch_map: dict[str, dict[str, Any]]) -> tuple[dict[str, int], int]:
    topics = mod.get("topics") or []
    examples = 0
    try_its = 0
    est_minutes = 0
    for ref in topics:
        ch = ch_map.get(ref.get("chapter_id", ""))
        if not ch:
            continue
        for t in ch.get("textbook_topics") or []:
            if t.get("topic_id") == ref.get("topic_id"):
                est_minutes += int(t.get("est_minutes") or 8)
                for blk in t.get("blocks") or []:
                    bt = blk.get("type")
                    if bt == "example":
                        examples += 1
                    elif bt == "try_it":
                        try_its += 1
                break
    counts = {
        "topics": len(topics),
        "examples": examples,
        "try_its": try_its,
        "formulas": len(mod.get("formulas") or []),
        "niche": len(mod.get("niche") or []),
        "hw": len(mod.get("hw") or []),
        "traps": len(mod.get("traps") or []),
        "quick_examples": len(mod.get("quick_examples") or []),
        "videos": len(mod.get("videos") or []),
    }
    return counts, max(est_minutes, 5)


def _ordered_notes_subjects() -> list[dict[str, Any]]:
    manifest = _load_subjects_manifest()
    ordered = []
    for entry in manifest:
        sub_id = entry.get("id")
        if not sub_id:
            continue
        nb_path = _resolve_subject_file(NOTEBOOK_NOTES_DIR, sub_id, "Notebook notes", required=False)
        mod_path = _resolve_subject_file(NOTES_MODULES_DIR, sub_id, "Notes modules", required=False)
        if not nb_path or not mod_path:
            continue
        nb = _load_json_cached(nb_path)
        mod_data = _load_json_cached(mod_path)
        ch_map = _build_chapter_lookup(nb)
        mods = mod_data.get("modules") or []
        total_topics = 0
        total_examples = 0
        total_formulas = 0
        total_videos = 0
        total_minutes = 0
        for m in mods:
            counts, mins = _compute_module_metrics(m, ch_map)
            total_topics += counts["topics"]
            total_examples += counts["examples"]
            total_formulas += counts["formulas"]
            total_videos += counts["videos"]
            total_minutes += mins
        ordered.append({
            "id": sub_id,
            "name": nb.get("subject_name") or entry.get("name") or sub_id,
            "code": nb.get("code") or entry.get("code") or "",
            "tier": nb.get("tier") or entry.get("tier") or "tier2",
            "priority_label": nb.get("priority_label") or entry.get("priority_label") or "",
            "weightage": nb.get("weightage") or entry.get("weightage") or "",
            "module_count": len(mods),
            "topic_count": total_topics,
            "example_count": total_examples,
            "formula_count": total_formulas,
            "video_count": total_videos,
            "est_minutes": total_minutes,
            "pyq_count": int(entry.get("pyq_count") or entry.get("question_count") or 0),
            "practice_count": int(entry.get("practice_count") or 0),
        })
    ordered.sort(key=lambda s: (_tier_sort_rank(s["tier"]), s["name"]))
    return ordered


@app.get("/api/notes-index")
def get_notes_index():
    return {"subjects": _ordered_notes_subjects()}


@app.get("/api/notes-modules/{subject_id}")
def get_subject_notes_modules(subject_id: str):
    nb_path = _resolve_subject_file(NOTEBOOK_NOTES_DIR, subject_id, "Notebook notes")
    mod_path = _resolve_subject_file(NOTES_MODULES_DIR, subject_id, "Notes modules")
    nb = _load_json_cached(nb_path)
    mod_data = _load_json_cached(mod_path)
    ch_map = _build_chapter_lookup(nb)
    all_subs = _ordered_notes_subjects()
    idx = next((i for i, s in enumerate(all_subs) if s["id"] == subject_id), -1)
    prev_sub = {"id": all_subs[idx - 1]["id"], "name": all_subs[idx - 1]["name"], "code": all_subs[idx - 1]["code"]} if idx > 0 else None
    next_sub = {"id": all_subs[idx + 1]["id"], "name": all_subs[idx + 1]["name"], "code": all_subs[idx + 1]["code"]} if 0 <= idx < len(all_subs) - 1 else None
    sub_meta = all_subs[idx] if idx >= 0 else {}

    cards = []
    for m in mod_data.get("modules") or []:
        counts, est_minutes = _compute_module_metrics(m, ch_map)
        cards.append({
            "module_id": m["module_id"],
            "number": m["number"],
            "title": m["title"],
            "summary": m.get("summary", ""),
            "syllabus_items": m.get("syllabus_items") or [],
            "source_chapter_ids": m.get("source_chapter_ids") or [],
            "est_minutes": est_minutes,
            "counts": counts,
        })

    return {
        "subject_id": subject_id,
        "subject_name": nb.get("subject_name") or sub_meta.get("name") or subject_id,
        "code": nb.get("code") or sub_meta.get("code") or "",
        "tier": nb.get("tier") or sub_meta.get("tier") or "tier2",
        "priority_label": nb.get("priority_label") or sub_meta.get("priority_label") or "",
        "weightage": nb.get("weightage") or sub_meta.get("weightage") or "",
        "pyq_count": sub_meta.get("pyq_count", 0),
        "practice_count": sub_meta.get("practice_count", 0),
        "total_topics": sub_meta.get("topic_count", 0),
        "total_examples": sub_meta.get("example_count", 0),
        "total_formulas": sub_meta.get("formula_count", 0),
        "total_videos": sub_meta.get("video_count", 0),
        "est_minutes": sub_meta.get("est_minutes", 0),
        "modules": cards,
        "prev_subject": prev_sub,
        "next_subject": next_sub,
    }


@app.get("/api/notes-modules/{subject_id}/{module_id}")
def get_single_notes_module(subject_id: str, module_id: str):
    if not MODULE_ID_PATTERN.fullmatch(module_id):
        raise HTTPException(status_code=400, detail=f"Invalid module_id format: '{module_id}'.")
    nb_path = _resolve_subject_file(NOTEBOOK_NOTES_DIR, subject_id, "Notebook notes")
    mod_path = _resolve_subject_file(NOTES_MODULES_DIR, subject_id, "Notes modules")
    nb = _load_json_cached(nb_path)
    mod_data = _load_json_cached(mod_path)
    mods = mod_data.get("modules") or []
    m_idx = next((i for i, m in enumerate(mods) if m.get("module_id") == module_id), -1)
    if m_idx < 0:
        raise HTTPException(status_code=404, detail=f"Module '{module_id}' not found in '{subject_id}'.")

    m = mods[m_idx]
    ch_map = _build_chapter_lookup(nb)
    vid_map = _load_video_links_cached().get(subject_id, {})

    def pick_by_idx(key: str, field: str) -> list[Any]:
        items = []
        for ref in m.get(key) or []:
            ch = ch_map.get(ref.get("chapter_id", ""))
            if not ch:
                continue
            arr = ch.get(field) or []
            i = ref.get("idx")
            if isinstance(i, int) and 0 <= i < len(arr):
                items.append(arr[i])
        return items

    topics = []
    for ref in m.get("topics") or []:
        ch = ch_map.get(ref.get("chapter_id", ""))
        if not ch:
            continue
        for t in ch.get("textbook_topics") or []:
            if t.get("topic_id") == ref.get("topic_id"):
                topics.append(t)
                break

    order_items = []
    for ref in m.get("order") or []:
        ch = ch_map.get(ref.get("chapter_id", ""))
        if not ch:
            continue
        arr = ch.get("must_know_order") or []
        i = ref.get("idx")
        if isinstance(i, int) and 0 <= i < len(arr):
            order_items.append({"key": f"{ref['chapter_id']}::{i}", "text": arr[i]})

    videos = []
    for ref in m.get("videos") or []:
        cid = ref.get("chapter_id", "")
        url = ref.get("url", "")
        for v in vid_map.get(cid) or []:
            if v.get("url") == url:
                videos.append(v)
                break

    counts, est_minutes = _compute_module_metrics(m, ch_map)
    all_modules = [
        {"module_id": x["module_id"], "number": x["number"], "title": x["title"]}
        for x in mods
    ]
    prev_mod = all_modules[m_idx - 1] if m_idx > 0 else None
    next_mod = all_modules[m_idx + 1] if m_idx < len(all_modules) - 1 else None

    return {
        "subject_id": subject_id,
        "subject_name": nb.get("subject_name") or subject_id,
        "code": nb.get("code") or "",
        "tier": nb.get("tier") or "tier2",
        "priority_label": nb.get("priority_label") or "",
        "weightage": nb.get("weightage") or "",
        "module_id": m["module_id"],
        "number": m["number"],
        "title": m["title"],
        "summary": m.get("summary", ""),
        "syllabus_items": m.get("syllabus_items") or [],
        "source_chapter_ids": m.get("source_chapter_ids") or [],
        "est_minutes": est_minutes,
        "counts": counts,
        "must_know_order": order_items,
        "textbook_topics": topics,
        "formulas": pick_by_idx("formulas", "formulas"),
        "niche_subtopics": pick_by_idx("niche", "niche_subtopics"),
        "handwritten_sections": pick_by_idx("hw", "handwritten_sections"),
        "traps": pick_by_idx("traps", "traps"),
        "quick_examples": pick_by_idx("quick_examples", "quick_examples"),
        "videos": videos,
        "all_modules": all_modules,
        "prev_module": prev_mod,
        "next_module": next_mod,
    }


@app.get("/api/notes/{subject_id}")
def get_subject_notes(subject_id: str):
    note_path = _resolve_subject_file(NOTES_DIR, subject_id, "Notes")
    return _load_json_cached(note_path)


@app.get("/api/filters/{subject_id}")
def get_subject_filters(
    subject_id: str,
    source: str = Query(default="pyq"),
):
    return _get_subject_filters_cached(subject_id, source=source)


@app.get("/api/questions/{subject_id}")
def get_questions(
    subject_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(500, ge=1, le=5000),
    source: str = Query(default="pyq"),
    tier: str | None = Query(default=None),
    topic: str | None = None,
    subtopic: str | None = None,
    chapter_id: str | None = None,
    difficulty: str | None = None,
    q_type: str | None = Query(default=None),
    year: int | None = Query(default=None, ge=1900, le=2100),
    search: str | None = Query(default=None, max_length=200),
):
    source_norm = _normalize_source(source)
    subject_name, all_qs = _load_subject_question_pool(subject_id, source=source_norm)

    if tier:
        tier_norm = tier.strip().lower()
        if tier_norm:
            all_qs = [q for q in all_qs if str(q.get("tier") or "").strip().lower() == tier_norm]
    if chapter_id:
        all_qs = [q for q in all_qs if q.get("chapter_id") == chapter_id]
    if topic:
        all_qs = [q for q in all_qs if q.get("topic") == topic or q.get("subtopic") == topic]
    if subtopic:
        all_qs = [
            q
            for q in all_qs
            if q.get("subtopic") == subtopic
            or (q.get("subtopic_code") is not None and q.get("subtopic_code") == subtopic)
        ]
    if difficulty:
        diff_norm = difficulty.strip().lower()
        if diff_norm:
            all_qs = [q for q in all_qs if str(q.get("difficulty") or "").strip().lower() == diff_norm]
    if q_type:
        type_norm = q_type.strip().upper()
        if type_norm:
            if type_norm not in VALID_QUESTION_TYPES:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid q_type '{q_type}'. Allowed values: MCQ, MSQ, NAT, SUBJ.",
                )
            all_qs = [q for q in all_qs if str(q.get("type") or "").strip().upper() == type_norm]
    if year is not None:
        all_qs = [
            q
            for q in all_qs
            if isinstance(q.get("year"), int) and not isinstance(q.get("year"), bool) and q.get("year") == year
        ]
    if search:
        search_norm = search.strip().lower()
        if search_norm:
            all_qs = [q for q in all_qs if _matches_search(q, search_norm)]

    total_count = len(all_qs)
    start = (page - 1) * limit
    end = start + limit
    paginated_qs = all_qs[start:end]

    return {
        "subject_id": subject_id,
        "subject_name": subject_name or _get_subject_names_by_id().get(subject_id),
        "source": source_norm,
        "total_available": total_count,
        "page": page,
        "limit": limit,
        "questions": paginated_qs,
    }


@app.get("/api/question/{subject_id}/{question_id}")
def get_single_question(subject_id: str, question_id: str):
    q_map = _get_question_map(subject_id)
    question = q_map.get(question_id)
    if question is None:
        raise HTTPException(status_code=404, detail=f"Question {question_id} not found.")
    return question


def _grade_answer(
    q_type: str,
    user_ans: Any,
    correct_ans: Any,
    tolerance: float,
    answer_min: Any = None,
    answer_max: Any = None,
) -> bool | None:
    norm_type = str(q_type or "MCQ").strip().upper()
    if norm_type == "SUBJ":
        return None

    if norm_type == "NAT":
        val_user = _parse_finite_float(user_ans)
        if val_user is None:
            return False
        val_min = _parse_finite_float(answer_min)
        val_max = _parse_finite_float(answer_max)
        if val_min is not None and val_max is not None and val_min <= val_max:
            return (val_min - NAT_RANGE_EPSILON) <= val_user <= (val_max + NAT_RANGE_EPSILON)
        val_correct = _parse_finite_float(correct_ans)
        tol = _parse_finite_float(tolerance)
        if val_correct is None or tol is None or tol < 0:
            return False
        return abs(val_user - val_correct) <= tol

    if norm_type == "MSQ":
        if isinstance(user_ans, list) and isinstance(correct_ans, list):
            norm_user = {str(x).strip().upper() for x in user_ans if x is not None and str(x).strip()}
            norm_correct = {str(x).strip().upper() for x in correct_ans if x is not None and str(x).strip()}
            return bool(norm_user) and bool(norm_correct) and norm_user == norm_correct
        if isinstance(correct_ans, list) or user_ans is None or correct_ans is None:
            return False
        user_str = str(user_ans).strip().upper()
        correct_str = str(correct_ans).strip().upper()
        return bool(user_str) and user_str == correct_str

    if user_ans is None or correct_ans is None:
        return False
    user_str = str(user_ans).strip().upper()
    correct_str = str(correct_ans).strip().upper()
    return bool(user_str) and user_str == correct_str


@app.post("/api/quiz/evaluate")
def evaluate_quiz(sub: QuizSubmission):
    q_dict = _get_question_map(sub.subject_id)

    total_questions = len(q_dict)
    attempted = 0
    correct = 0
    incorrect = 0
    subjective_skipped = 0
    score = 0.0
    max_marks = sum(q["marks"] if q.get("marks") is not None else 1 for q in q_dict.values())
    breakdown = []

    for q_id, user_ans in sub.answers.items():
        if q_id not in q_dict or user_ans is None or user_ans == "" or user_ans == []:
            continue
        if isinstance(user_ans, str) and not user_ans.strip():
            continue

        q = q_dict[q_id]
        attempted += 1
        q_type = str(q.get("type") or "MCQ").strip().upper()
        correct_ans = q.get("correct_answer")
        marks = float(q["marks"] if q.get("marks") is not None else 1)
        neg = float(q.get("negative_marks") or 0.0)
        parsed_tol = _parse_finite_float(q.get("tolerance"))
        tolerance = parsed_tol if parsed_tol is not None and parsed_tol >= 0 else 0.05

        is_correct = _grade_answer(
            q_type,
            user_ans,
            correct_ans,
            tolerance,
            answer_min=q.get("answer_min"),
            answer_max=q.get("answer_max"),
        )

        if q_type == "SUBJ":
            subjective_skipped += 1
            earned = 0.0
            needs_self_review = True
        elif is_correct:
            correct += 1
            score += marks
            earned = marks
            needs_self_review = False
        else:
            incorrect += 1
            score -= neg
            earned = -neg
            needs_self_review = False

        breakdown.append({
            "id": q_id,
            "type": q_type,
            "is_correct": is_correct,
            "needs_self_review": needs_self_review,
            "user_answer": user_ans,
            "correct_answer": correct_ans,
            "answer_raw": q.get("answer_raw"),
            "marks_earned": round(earned, 2),
            "detailed_solution": q.get("detailed_solution"),
            "pitfall_warning": q.get("pitfall_warning"),
            "textbook_ref": q.get("textbook_ref"),
        })

    clamped_score = max(0.0, score)
    return {
        "subject_id": sub.subject_id,
        "total_questions": total_questions,
        "attempted": attempted,
        "correct": correct,
        "incorrect": incorrect,
        "subjective_skipped": subjective_skipped,
        "unattempted": max(0, total_questions - attempted),
        "total_score": round(clamped_score, 2),
        "max_marks": max_marks,
        "percentage": round((clamped_score / max_marks) * 100, 2) if max_marks > 0 else 0.0,
        "breakdown": breakdown,
    }


@app.get("/api/mocks")
def list_mocks():
    return _load_mocks_index()


@app.get("/api/mocks/{mock_id}")
def get_mock_blueprint(mock_id: str):
    mock_path = _resolve_mock_file(mock_id)
    blueprint = _load_json_cached(mock_path)
    if not isinstance(blueprint, dict):
        raise HTTPException(status_code=500, detail=f"Invalid mock blueprint format for '{mock_id}'.")

    pool_cache: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    subjects_by_id = _get_subject_names_by_id()
    hydrated_sections: list[dict[str, Any]] = []
    total_questions = 0
    total_marks = 0.0

    for section in blueprint.get("sections") or []:
        sec_code = str(section.get("code") or "CS").strip().upper()
        sec_name = str(section.get("name") or sec_code)
        hydrated_items: list[dict[str, Any]] = []
        for item in section.get("items") or []:
            q = _resolve_mock_item_question(item, pool_cache)
            subject_id = str(item.get("subject_id") or q.get("subject_id") or "")
            subject_name = str(q.get("subject_name") or subjects_by_id.get(subject_id) or subject_id)
            marks = item["marks"] if item.get("marks") is not None else (q["marks"] if q.get("marks") is not None else 1)
            negative_marks = (
                item["negative_marks"]
                if item.get("negative_marks") is not None
                else (q["negative_marks"] if q.get("negative_marks") is not None else 0.0)
            )
            images = list(q.get("images") or [])
            # Strict allowlist: answer-key and solution fields are intentionally excluded for blind exams.
            hydrated_items.append({
                "id": q["id"],
                "ref_code": q.get("ref_code") or q["id"],
                "subject_id": subject_id,
                "subject_name": subject_name,
                "chapter": q.get("chapter") or q.get("topic") or "",
                "subtopic": q.get("subtopic") or q.get("topic") or "",
                "source_type": item.get("source_type") or q.get("source_type") or "PYQ",
                "year": q.get("year"),
                "difficulty": q.get("difficulty"),
                "type": str(q.get("type") or "MCQ").strip().upper(),
                "question": q.get("question") or "",
                "images": images,
                "has_image": bool(q.get("has_image") or images),
                "options": list(q.get("options") or []),
                "marks": marks,
                "negative_marks": negative_marks,
            })
            total_questions += 1
            total_marks += float(marks)

        hydrated_sections.append({
            "code": sec_code,
            "name": sec_name,
            "items": hydrated_items,
        })

    return {
        "id": blueprint.get("id") or mock_id,
        "title": blueprint.get("title") or mock_id,
        "description": blueprint.get("description") or "",
        "duration_minutes": blueprint.get("duration_minutes") or 180,
        "total_questions": blueprint.get("total_questions") if blueprint.get("total_questions") is not None else total_questions,
        "total_marks": blueprint.get("total_marks") if blueprint.get("total_marks") is not None else round(total_marks, 2),
        "focus": blueprint.get("focus") or "",
        "sections": hydrated_sections,
    }


@app.post("/api/mocks/{mock_id}/evaluate")
def evaluate_mock(mock_id: str, sub: MockSubmission):
    mock_path = _resolve_mock_file(mock_id)
    blueprint = _load_json_cached(mock_path)
    if not isinstance(blueprint, dict):
        raise HTTPException(status_code=500, detail=f"Invalid mock blueprint format for '{mock_id}'.")

    pool_cache: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    subjects_by_id = _get_subject_names_by_id()

    total_questions = 0
    attempted = 0
    correct = 0
    incorrect = 0
    subjective_skipped = 0
    unattempted = 0
    total_score = 0.0
    max_marks = 0.0

    section_breakdown: dict[str, dict[str, Any]] = {}
    subject_breakdown: dict[str, dict[str, Any]] = {}
    breakdown: list[dict[str, Any]] = []

    for section in blueprint.get("sections") or []:
        sec_code = str(section.get("code") or "CS").strip().upper()
        if sec_code not in section_breakdown:
            section_breakdown[sec_code] = {
                "correct": 0,
                "incorrect": 0,
                "unattempted": 0,
                "score": 0.0,
                "max_marks": 0.0,
                "total": 0,
            }
        sec_stats = section_breakdown[sec_code]

        for item in section.get("items") or []:
            q = _resolve_mock_item_question(item, pool_cache)
            q_id = q["id"]
            subject_id = str(item.get("subject_id") or q.get("subject_id") or "")
            subject_name = str(q.get("subject_name") or subjects_by_id.get(subject_id) or subject_id)
            if subject_id not in subject_breakdown:
                subject_breakdown[subject_id] = {
                    "name": subject_name,
                    "correct": 0,
                    "incorrect": 0,
                    "unattempted": 0,
                    "score": 0.0,
                    "max_marks": 0.0,
                    "total": 0,
                }
            subj_stats = subject_breakdown[subject_id]

            q_type = str(q.get("type") or "MCQ").strip().upper()
            marks = float(
                item["marks"] if item.get("marks") is not None else (q["marks"] if q.get("marks") is not None else 1)
            )
            neg = float(
                item["negative_marks"]
                if item.get("negative_marks") is not None
                else (q["negative_marks"] if q.get("negative_marks") is not None else 0.0)
            )
            correct_ans = q.get("correct_answer")
            parsed_tol = _parse_finite_float(q.get("tolerance"))
            tolerance = parsed_tol if parsed_tol is not None and parsed_tol >= 0 else 0.05

            total_questions += 1
            max_marks += marks
            sec_stats["total"] += 1
            sec_stats["max_marks"] += marks
            subj_stats["total"] += 1
            subj_stats["max_marks"] += marks

            raw_user_ans = sub.answers.get(q_id)
            is_unattempted = (
                q_id not in sub.answers
                or raw_user_ans is None
                or raw_user_ans == ""
                or raw_user_ans == []
                or (isinstance(raw_user_ans, str) and not raw_user_ans.strip())
            )

            if is_unattempted:
                unattempted += 1
                sec_stats["unattempted"] += 1
                subj_stats["unattempted"] += 1
                is_correct: bool | None = None
                earned = 0.0
                needs_self_review = False
            else:
                attempted += 1
                is_correct = _grade_answer(
                    q_type,
                    raw_user_ans,
                    correct_ans,
                    tolerance,
                    answer_min=q.get("answer_min"),
                    answer_max=q.get("answer_max"),
                )
                if q_type == "SUBJ":
                    subjective_skipped += 1
                    earned = 0.0
                    needs_self_review = True
                elif is_correct:
                    correct += 1
                    earned = marks
                    total_score += marks
                    sec_stats["correct"] += 1
                    sec_stats["score"] += marks
                    subj_stats["correct"] += 1
                    subj_stats["score"] += marks
                    needs_self_review = False
                else:
                    incorrect += 1
                    earned = -neg
                    total_score -= neg
                    sec_stats["incorrect"] += 1
                    sec_stats["score"] -= neg
                    subj_stats["incorrect"] += 1
                    subj_stats["score"] -= neg
                    needs_self_review = False

            images = list(q.get("images") or [])
            breakdown.append({
                "id": q_id,
                "ref_code": q.get("ref_code") or q_id,
                "source_type": item.get("source_type") or q.get("source_type") or "PYQ",
                "section_code": sec_code,
                "subject_id": subject_id,
                "subject_name": subject_name,
                "type": q_type,
                "marks": marks,
                "negative_marks": neg,
                "question": q.get("question") or "",
                "images": images,
                "has_image": bool(q.get("has_image") or images),
                "options": list(q.get("options") or []),
                "user_answer": None if is_unattempted else raw_user_ans,
                "correct_answer": correct_ans,
                "answer_raw": q.get("answer_raw"),
                "answer_min": q.get("answer_min"),
                "answer_max": q.get("answer_max"),
                "is_correct": is_correct,
                "needs_self_review": needs_self_review,
                "marks_earned": round(earned, 2),
                "detailed_solution": q.get("detailed_solution"),
                "pitfall_warning": q.get("pitfall_warning"),
                "textbook_ref": q.get("textbook_ref"),
            })

    for stats in section_breakdown.values():
        stats["score"] = round(stats["score"], 2)
        stats["max_marks"] = round(stats["max_marks"], 2)
    for stats in subject_breakdown.values():
        stats["score"] = round(stats["score"], 2)
        stats["max_marks"] = round(stats["max_marks"], 2)

    rounded_score = round(total_score, 2)
    rounded_max = round(max_marks, 2)
    clamped_for_pct = max(0.0, rounded_score)
    percentage = round((clamped_for_pct / rounded_max) * 100, 2) if rounded_max > 0 else 0.0

    return {
        "mock_id": blueprint.get("id") or mock_id,
        "title": blueprint.get("title") or mock_id,
        "total_questions": total_questions,
        "attempted": attempted,
        "correct": correct,
        "incorrect": incorrect,
        "subjective_skipped": subjective_skipped,
        "unattempted": unattempted,
        "total_score": rounded_score,
        "max_marks": rounded_max,
        "percentage": percentage,
        "section_breakdown": section_breakdown,
        "subject_breakdown": subject_breakdown,
        "breakdown": breakdown,
    }


@app.post("/api/ai/ask")
def ask_gemini_ai(req: AIAskRequest):
    q_ctx = None
    if req.subject_id and req.question_id:
        q_map = _get_question_map(req.subject_id)
        q_ctx = q_map.get(req.question_id)

    return rag_engine.query_gemini(
        user_query=req.query,
        subject_id=req.subject_id,
        chapter_id=req.chapter_id,
        chapter_title=req.chapter_title,
        question_context=q_ctx,
    )


@app.get("/api/health")
def health_check():
    summary = _get_live_subjects_summary()
    total_subjects = summary["total_subjects"]
    total_chapters = summary["total_chapters"]
    total_pyqs = summary["total_pyqs"]
    total_practice = summary["total_practice"]
    total_questions = summary["total_questions"]
    notebook_subjects = (
        sum(1 for p in NOTEBOOK_NOTES_DIR.glob("*.json") if p.is_file())
        if NOTEBOOK_NOTES_DIR.is_dir()
        else 0
    )
    total_mocks = _load_mocks_index()["total_mocks"]

    return {
        "status": "online",
        "api": "FastAPI",
        "gemini_model": rag_engine.model_name,
        "gemini_active": bool(rag_engine.api_keys),
        "rag_chunks_indexed": len(rag_engine.chunks),
        "token_usage": rag_engine.get_token_stats(),
        "total_subjects": total_subjects,
        "total_chapters": total_chapters,
        "total_pyqs": total_pyqs,
        "total_practice": total_practice,
        "total_questions": total_questions,
        "notebook_subjects": notebook_subjects,
        "total_mocks": total_mocks,
        "avg_questions_per_chapter": round(total_questions / total_chapters, 1) if total_chapters > 0 else 0.0,
    }


# Mount static frontend last so it does not shadow /api/* routes
if PUBLIC_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(PUBLIC_DIR), html=True), name="public")

if __name__ == "__main__":
    import uvicorn

    print("\n" + "=" * 60)
    print("GATE CS 2027 Comprehensive Platform Starting...")
    print("URL: http://127.0.0.1:8000")
    print("=" * 60 + "\n")
    uvicorn.run("server.main:app", host="127.0.0.1", port=8000, reload=False)
