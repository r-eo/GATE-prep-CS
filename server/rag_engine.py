"""
rag_engine.py
RAG Knowledge Base & Gemini AI Integration Engine for GATE CS 2027.
Features:
- Official google-genai Interactions API (default model: gemini-helium; configurable via GEMINI_MODEL)
- Multi-Key Rotation & Load Balancing (GEMINI_API_KEY_1..N) with store=False privacy default
- Thread-safe cumulative token usage tracking (input, output, thought, total)
- Strict Subject/Chapter Context Anchoring over syllabus notes, textbook supplements, and PYQ explanations
"""

import json
import logging
import os
import random
import threading
from pathlib import Path
from typing import Any

import numpy as np
from google import genai
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "server" / "data"
NOTES_DIR = DATA_DIR / "notes"
NOTEBOOK_NOTES_DIR = DATA_DIR / "notebook_notes"
QUESTIONS_DIR = DATA_DIR / "questions"
PRACTICE_DIR = DATA_DIR / "practice"
ENV_PATH = BASE_DIR / ".env"

DEFAULT_MODEL = "gemini-helium"
DEFAULT_THINKING_LEVEL = "low"
API_TIMEOUT_SECONDS = 15.0


def _stringify_value(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, str):
        return val.strip()
    if isinstance(val, list):
        parts = [_stringify_value(item) for item in val]
        return "\n".join(part for part in parts if part)
    if isinstance(val, dict):
        parts = []
        for key, item in val.items():
            text = _stringify_value(item)
            if text:
                parts.append(f"{key}: {text}")
        return "\n".join(parts)
    return str(val).strip()


def _format_answer(q: dict[str, Any]) -> str:
    answer_raw = q.get("answer_raw")
    correct_ans = q.get("correct_answer")
    if isinstance(correct_ans, list):
        correct_str = ", ".join(str(x).strip() for x in correct_ans if x is not None and str(x).strip())
    elif correct_ans is not None:
        correct_str = str(correct_ans).strip()
    else:
        correct_str = ""
    raw_str = str(answer_raw).strip() if answer_raw is not None else ""
    if raw_str and correct_str and raw_str != correct_str:
        return f"{raw_str} (canonical: {correct_str})"
    return raw_str or correct_str


def _build_supplement_text(sub_name: str, supp: dict[str, Any]) -> str:
    sections = [
        ("Subject", sub_name),
        ("Supplement", supp.get("title")),
        ("Professor's Insight", supp.get("professors_insight")),
        ("Core Concepts", supp.get("core_concepts")),
        ("Formal Theorems", supp.get("formal_theorems")),
        ("Worked Examples", supp.get("worked_examples")),
        ("Formula Cheat Sheet", supp.get("formula_cheat_sheet")),
        ("Problem Solving Tricks", supp.get("problem_solving_tricks")),
        ("Common GATE Traps", supp.get("common_gate_traps")),
        ("Edge Cases", supp.get("edge_cases")),
    ]
    blocks = []
    for label, raw_val in sections:
        text = _stringify_value(raw_val)
        if text:
            blocks.append(f"{label}:\n{text}" if "\n" in text or len(text) > 80 else f"{label}: {text}")
    return "\n\n".join(blocks)


def _build_formula_chunk_text(
    sub_name: str,
    ch_title: str,
    priority_label: str,
    formula: dict[str, Any],
) -> str:
    lines = [f"Subject: {sub_name}", f"Chapter: {ch_title}"]
    if priority_label:
        lines.append(f"Priority: {priority_label}")
    name = _stringify_value(formula.get("name"))
    if name:
        lines.append(f"Formula: {name}")
    latex = _stringify_value(formula.get("latex"))
    if latex:
        lines.append(f"Expression: {latex}")

    var_lines = []
    for var in formula.get("variables") or []:
        if not isinstance(var, dict):
            continue
        sym = _stringify_value(var.get("symbol"))
        meaning = _stringify_value(var.get("meaning"))
        constraint = _stringify_value(var.get("constraint"))
        row = f"- {sym}: {meaning}" if sym else f"- {meaning}"
        if constraint:
            row += f" [Constraint: {constraint}]"
        if row != "-":
            var_lines.append(row)
    if var_lines:
        lines.append("Variables:\n" + "\n".join(var_lines))

    twist_lines = []
    for twist in formula.get("twists") or []:
        if not isinstance(twist, dict):
            continue
        label = _stringify_value(twist.get("label"))
        derived = _stringify_value(twist.get("derived_latex"))
        when_used = _stringify_value(twist.get("when_used"))
        parts = [p for p in (label, derived, f"When used: {when_used}" if when_used else "") if p]
        if parts:
            twist_lines.append("- " + " | ".join(parts))
    if twist_lines:
        lines.append("Twists & Variations:\n" + "\n".join(twist_lines))

    partial_uses = _stringify_value(formula.get("partial_uses"))
    if partial_uses:
        lines.append(f"Partial Uses:\n{partial_uses}")

    return "\n\n".join(lines)


def _index_notebook_notes(chunks: list[dict[str, Any]]) -> None:
    if not NOTEBOOK_NOTES_DIR.is_dir():
        return
    for fpath in sorted(NOTEBOOK_NOTES_DIR.glob("*.json")):
        try:
            with fpath.open("r", encoding="utf-8") as f:
                nb = json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"[RAG] Error loading notebook note {fpath.name}: {exc}")
            continue

        sub_id = nb.get("subject_id")
        sub_name = nb.get("subject_name", sub_id)
        priority_label = _stringify_value(nb.get("priority_label"))

        for ch in nb.get("chapters") or []:
            if not isinstance(ch, dict):
                continue
            ch_id = str(ch.get("chapter_id") or "")
            ch_title = _stringify_value(ch.get("title")) or ch_id

            hook = _stringify_value(ch.get("one_line_hook"))
            order = _stringify_value(ch.get("must_know_order"))
            if hook or order:
                overview_parts = [f"Subject: {sub_name}", f"Chapter: {ch_title}"]
                if priority_label:
                    overview_parts.append(f"Priority: {priority_label}")
                if hook:
                    overview_parts.append(f"Core Hook: {hook}")
                if order:
                    overview_parts.append(f"Study Order:\n{order}")
                chunks.append({
                    "id": f"nb_{sub_id}_{ch_id}_overview",
                    "source": "Handwritten Notebook Guide",
                    "subject_id": sub_id,
                    "subject_name": sub_name,
                    "chapter_id": ch_id,
                    "chapter_title": ch_title,
                    "title": f"{sub_name}: {ch_title} - Notebook Overview",
                    "text": "\n\n".join(overview_parts),
                })

            for idx, formula in enumerate(ch.get("formulas") or []):
                if not isinstance(formula, dict):
                    continue
                f_name = _stringify_value(formula.get("name")) or f"Formula {idx + 1}"
                chunks.append({
                    "id": f"nb_{sub_id}_{ch_id}_f_{idx}",
                    "source": "Handwritten Notebook Formula",
                    "subject_id": sub_id,
                    "subject_name": sub_name,
                    "chapter_id": ch_id,
                    "chapter_title": ch_title,
                    "title": f"{sub_name}: {f_name}",
                    "text": _build_formula_chunk_text(sub_name, ch_title, priority_label, formula),
                })

            for idx, niche in enumerate(ch.get("niche_subtopics") or []):
                if not isinstance(niche, dict):
                    continue
                n_title = _stringify_value(niche.get("title")) or f"Niche Rule {idx + 1}"
                n_lines = [f"Subject: {sub_name}", f"Chapter: {ch_title}", f"Niche Subtopic: {n_title}"]
                for label, key in (
                    ("Trigger in Question", "trigger_in_question"),
                    ("Exact Rule", "exact_rule"),
                    ("Mini Example", "mini_example"),
                ):
                    val = _stringify_value(niche.get(key))
                    if val:
                        n_lines.append(f"{label}: {val}")
                chunks.append({
                    "id": f"nb_{sub_id}_{ch_id}_niche_{idx}",
                    "source": "Notebook Niche Subtopic",
                    "subject_id": sub_id,
                    "subject_name": sub_name,
                    "chapter_id": ch_id,
                    "chapter_title": ch_title,
                    "title": f"{sub_name}: {n_title}",
                    "text": "\n\n".join(n_lines),
                })

            trap_lines = []
            for trap in ch.get("traps") or []:
                if not isinstance(trap, dict):
                    continue
                mistake = _stringify_value(trap.get("mistake"))
                reality = _stringify_value(trap.get("reality"))
                quick_check = _stringify_value(trap.get("quick_check"))
                block = []
                if mistake:
                    block.append(f"Mistake: {mistake}")
                if reality:
                    block.append(f"Reality: {reality}")
                if quick_check:
                    block.append(f"Quick Check: {quick_check}")
                if block:
                    trap_lines.append(" | ".join(block))
            if trap_lines:
                chunks.append({
                    "id": f"nb_{sub_id}_{ch_id}_traps",
                    "source": "Notebook Trap Sheet",
                    "subject_id": sub_id,
                    "subject_name": sub_name,
                    "chapter_id": ch_id,
                    "chapter_title": ch_title,
                    "title": f"{sub_name}: {ch_title} - Common Traps",
                    "text": f"Subject: {sub_name}\nChapter: {ch_title}\n\n" + "\n".join(f"- {t}" for t in trap_lines),
                })

            for idx, hs in enumerate(ch.get("handwritten_sections") or []):
                if not isinstance(hs, dict):
                    continue
                heading = _stringify_value(hs.get("heading")) or f"Notes {idx + 1}"
                points = _stringify_value(hs.get("points"))
                if points:
                    chunks.append({
                        "id": f"nb_{sub_id}_{ch_id}_hs_{idx}",
                        "source": "Handwritten Notebook Notes",
                        "subject_id": sub_id,
                        "subject_name": sub_name,
                        "chapter_id": ch_id,
                        "chapter_title": ch_title,
                        "title": f"{sub_name}: {heading}",
                        "text": f"Subject: {sub_name}\nChapter: {ch_title}\n{heading}:\n{points}",
                    })

            ex_lines = []
            for ex in ch.get("quick_examples") or []:
                if not isinstance(ex, dict):
                    continue
                ex_title = _stringify_value(ex.get("title"))
                problem = _stringify_value(ex.get("problem"))
                sol_lines = _stringify_value(ex.get("solution_lines"))
                parts = [p for p in (ex_title, problem, sol_lines) if p]
                if parts:
                    ex_lines.append("\n".join(parts))
            if ex_lines:
                chunks.append({
                    "id": f"nb_{sub_id}_{ch_id}_examples",
                    "source": "Notebook Quick Examples",
                    "subject_id": sub_id,
                    "subject_name": sub_name,
                    "chapter_id": ch_id,
                    "chapter_title": ch_title,
                    "title": f"{sub_name}: {ch_title} - Quick Examples",
                    "text": f"Subject: {sub_name}\nChapter: {ch_title}\n\n" + "\n\n".join(ex_lines),
                })

            for t_idx, topic in enumerate(ch.get("textbook_topics") or []):
                if not isinstance(topic, dict):
                    continue
                t_title = _stringify_value(topic.get("title")) or f"Topic {t_idx + 1}"
                t_parts = [f"Subject: {sub_name}", f"Chapter: {ch_title}", f"Topic: {t_title}"]
                big_idea = _stringify_value(topic.get("big_idea"))
                if big_idea:
                    t_parts.append(f"Big Idea: {big_idea}")
                for blk in topic.get("blocks") or []:
                    if not isinstance(blk, dict):
                        continue
                    b_type = str(blk.get("type") or "").lower()
                    if b_type in ("explain", "callout"):
                        h = _stringify_value(blk.get("heading") or blk.get("label"))
                        body = _stringify_value(blk.get("body"))
                        if body:
                            t_parts.append(f"{h}: {body}" if h else body)
                    elif b_type == "formula":
                        ft = _stringify_value(blk.get("title"))
                        fx = _stringify_value(blk.get("latex"))
                        fm = _stringify_value(blk.get("meaning"))
                        if fx or fm:
                            t_parts.append(f"Key Formula ({ft}): {fx}\n{fm}")
                    elif b_type == "example":
                        et = _stringify_value(blk.get("title"))
                        ep = _stringify_value(blk.get("problem"))
                        ea = _stringify_value(blk.get("answer"))
                        es = _stringify_value(blk.get("walkthrough"))
                        t_parts.append(f"{et}\nProblem: {ep}\nSteps: {es}\nAnswer: {ea}")
                    elif b_type == "try_it":
                        tp = _stringify_value(blk.get("prompt"))
                        ts = _stringify_value(blk.get("solution"))
                        if tp:
                            t_parts.append(f"Try It: {tp}\nSolution: {ts}")
                gate_bridge = _stringify_value(topic.get("how_gate_asks_it"))
                if gate_bridge:
                    t_parts.append(f"How GATE Asks This: {gate_bridge}")
                chunks.append({
                    "id": f"nb_{sub_id}_{ch_id}_tb_{t_idx}",
                    "source": "Textbook Study Guide",
                    "subject_id": sub_id,
                    "subject_name": sub_name,
                    "chapter_id": ch_id,
                    "chapter_title": ch_title,
                    "title": f"{sub_name}: {t_title}",
                    "text": "\n\n".join(t_parts),
                })


def _index_question_dir(
    directory: Path,
    chunks: list[dict[str, Any]],
    *,
    is_practice: bool = False,
) -> None:
    if not directory.is_dir():
        return
    id_prefix = "prac_" if is_practice else "q_"
    for fpath in sorted(directory.glob("*.json")):
        try:
            with fpath.open("r", encoding="utf-8") as f:
                q_data = json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            kind = "practice" if is_practice else "questions"
            print(f"[RAG] Error loading {kind} {fpath.name}: {exc}")
            continue

        sub_id = q_data.get("subject_id")
        sub_name = q_data.get("subject_name", sub_id)
        for q in q_data.get("questions") or []:
            q_id = q.get("id", "")
            ref_code = _stringify_value(q.get("ref_code"))
            year = q.get("year")
            q_type = _stringify_value(q.get("type"))
            chapter = _stringify_value(q.get("chapter") or q.get("topic"))
            topic = _stringify_value(q.get("topic"))
            subtopic = _stringify_value(q.get("subtopic"))
            tier = _stringify_value(q.get("tier"))
            header = _stringify_value(q.get("header"))
            answer_display = _format_answer(q)
            is_pyq = (not is_practice) and str(q.get("source_type") or "").upper() == "PYQ"

            q_lines = [f"Subject: {sub_name}"]
            if ref_code:
                q_lines.append(f"Ref Code: {ref_code}")
            if isinstance(year, int) and not isinstance(year, bool):
                q_lines.append(f"Year: {year}")
            if tier:
                q_lines.append(f"Tier: {tier}")
            if q_type:
                q_lines.append(f"Type: {q_type}")
            if chapter:
                q_lines.append(f"Chapter: {chapter}")
            if topic or subtopic:
                q_lines.append(f"Topic: {topic} / {subtopic}".strip(" /"))
            if header:
                q_lines.append(f"Header: {header}")
            question_body = _stringify_value(q.get("question"))
            if question_body:
                q_lines.append(f"Question: {question_body}")
            if answer_display:
                q_lines.append(f"Answer: {answer_display}")
            solution_text = _stringify_value(q.get("detailed_solution"))
            if solution_text:
                q_lines.append(f"Detailed Solution: {solution_text}")
            textbook_ref = _stringify_value(q.get("textbook_ref"))
            if textbook_ref:
                q_lines.append(f"Reference: {textbook_ref}")
            pitfall = _stringify_value(q.get("pitfall_warning"))
            if pitfall:
                q_lines.append(f"Pitfall: {pitfall}")

            if is_practice:
                tier_part = f" ({tier})" if tier else ""
                label_core = f"Practice {ref_code or q_id}{tier_part}"
                source_label = "Practice Drill & Verified Solution"
                year_part = ""
            else:
                label_core = f"PYQ {ref_code}" if ref_code else f"Question {q_id}"
                source_label = "GATE PYQ & Verified Solution" if is_pyq else "Question Bank & Verified Solution"
                year_part = f" ({year})" if isinstance(year, int) and not isinstance(year, bool) else ""

            topic_part = f" - {subtopic or topic}" if (subtopic or topic) else ""
            chunks.append({
                "id": f"{id_prefix}{q_id}",
                "source": source_label,
                "subject_id": sub_id,
                "subject_name": sub_name,
                "chapter_id": q.get("chapter_id", ""),
                "chapter_title": chapter,
                "title": f"{label_core}{year_part}{topic_part}",
                "text": "\n".join(q_lines),
            })


def get_api_keys() -> list[str]:
    """Extracts active Gemini API keys from .env and OS environment variables without logging values."""
    keys: list[str] = []

    def _add(val: str) -> None:
        cleaned = val.strip().strip('"').strip("'")
        if cleaned and not cleaned.lower().startswith("your-") and cleaned not in keys:
            keys.append(cleaned)

    if ENV_PATH.is_file():
        with ENV_PATH.open("r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if not stripped or stripped.startswith("#") or "=" not in stripped:
                    continue
                env_k, env_v = stripped.split("=", 1)
                if "GEMINI_API_KEY" in env_k.strip():
                    _add(env_v)

    for env_k, env_v in os.environ.items():
        if "GEMINI_API_KEY" in env_k and env_v:
            _add(env_v)

    return keys


def _get_model_name() -> str:
    env_model = os.environ.get("GEMINI_MODEL", "").strip()
    if env_model:
        return env_model
    if ENV_PATH.is_file():
        with ENV_PATH.open("r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if stripped.startswith("GEMINI_MODEL") and "=" in stripped:
                    val = stripped.split("=", 1)[1].strip().strip('"').strip("'")
                    if val:
                        return val
    return DEFAULT_MODEL


def _get_thinking_level() -> str:
    env_level = os.environ.get("GEMINI_THINKING_LEVEL", "").strip().lower()
    if env_level:
        return env_level
    return DEFAULT_THINKING_LEVEL


class RAGEngine:
    def __init__(self) -> None:
        self.api_keys: list[str] = get_api_keys()
        self.model_name: str = _get_model_name()
        self.thinking_level: str = _get_thinking_level()
        self._lock = threading.Lock()
        self._clients: dict[str, Any] = {}
        self.key_counter: int = random.randint(0, max(0, len(self.api_keys) - 1)) if self.api_keys else 0
        self.chunks: list[dict[str, Any]] = []
        self.vectorizer: TfidfVectorizer | None = None
        self.tfidf_matrix: Any = None
        self.is_indexed: bool = False
        self._token_stats: dict[str, int] = {
            "requests": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "thought_tokens": 0,
            "total_tokens": 0,
        }
        self._build_index()

    @property
    def api_key(self) -> str:
        return self.api_keys[0] if self.api_keys else ""

    def get_next_key(self) -> str | None:
        if not self.api_keys:
            return None
        with self._lock:
            key = self.api_keys[self.key_counter % len(self.api_keys)]
            self.key_counter = (self.key_counter + 1) % len(self.api_keys)
        return key

    def _get_client(self, api_key: str) -> Any:
        with self._lock:
            client = self._clients.get(api_key)
            if client is None:
                client = genai.Client(api_key=api_key)
                self._clients[api_key] = client
            return client

    def get_token_stats(self) -> dict[str, int]:
        with self._lock:
            return dict(self._token_stats)

    def _record_usage(self, usage_obj: Any) -> dict[str, int]:
        inp = int(getattr(usage_obj, "total_input_tokens", None) or 0)
        out = int(getattr(usage_obj, "total_output_tokens", None) or 0)
        thought = int(getattr(usage_obj, "total_thought_tokens", None) or 0)
        total = int(getattr(usage_obj, "total_tokens", None) or (inp + out + thought))
        with self._lock:
            self._token_stats["requests"] += 1
            self._token_stats["input_tokens"] += inp
            self._token_stats["output_tokens"] += out
            self._token_stats["thought_tokens"] += thought
            self._token_stats["total_tokens"] += total
        return {
            "input_tokens": inp,
            "output_tokens": out,
            "thought_tokens": thought,
            "total_tokens": total,
        }

    def _build_index(self) -> None:
        print("[RAG] Indexing syllabus notes, notebook notes, PYQs, and practice drills...")
        chunks: list[dict[str, Any]] = []

        # 1. Index Notes
        if NOTES_DIR.is_dir():
            for fpath in sorted(NOTES_DIR.glob("*.json")):
                try:
                    with fpath.open("r", encoding="utf-8") as f:
                        note = json.load(f)
                except (OSError, json.JSONDecodeError) as exc:
                    print(f"[RAG] Error loading note {fpath.name}: {exc}")
                    continue

                sub_id = note.get("subject_id")
                sub_name = note.get("subject_name", sub_id)

                overview = _stringify_value(note.get("overview"))
                textbook_sources = _stringify_value(note.get("textbook_sources"))
                if overview or textbook_sources:
                    overview_lines = [f"Subject: {sub_name}"]
                    if overview:
                        overview_lines.append(f"Overview: {overview}")
                    if textbook_sources:
                        overview_lines.append(f"Textbooks: {textbook_sources}")
                    chunks.append({
                        "id": f"note_{sub_id}_overview",
                        "source": "Notes Overview",
                        "subject_id": sub_id,
                        "subject_name": sub_name,
                        "chapter_id": "overview",
                        "chapter_title": "Subject Overview",
                        "title": f"{sub_name} - Overview",
                        "text": "\n".join(overview_lines),
                    })

                for ch in note.get("chapters", []):
                    ch_id = ch.get("chapter_id", "")
                    ch_title = ch.get("title", "")
                    parts = [f"Subject: {sub_name}", f"Chapter: {ch_title}"]

                    source_pdf = _stringify_value(ch.get("source_pdf"))
                    page_range = _stringify_value(ch.get("source_page_range"))
                    if source_pdf or page_range:
                        meta = " ".join(p for p in (source_pdf, f"pages {page_range}" if page_range else "") if p)
                        parts.append(f"Source: {meta}")

                    subtopic_index_lines = []
                    for item in ch.get("subtopics_index") or []:
                        if isinstance(item, dict):
                            code = str(item.get("code") or "").strip()
                            st_title = str(item.get("title") or "").strip()
                            q_cnt = item.get("question_count")
                            label = f"{code} {st_title}".strip()
                            if label:
                                subtopic_index_lines.append(
                                    f"- {label} ({q_cnt} PYQs)" if q_cnt is not None else f"- {label}"
                                )
                        elif isinstance(item, str) and item.strip():
                            subtopic_index_lines.append(f"- {item.strip()}")
                    if subtopic_index_lines:
                        parts.append("Subtopics Index:\n" + "\n".join(subtopic_index_lines))

                    for label, key in (
                        ("Theoretical Exposition", "core_concepts"),
                        ("Formulas", "formula_cheat_sheet"),
                        ("Problem Solving Tricks", "problem_solving_tricks"),
                        ("Traps to Avoid", "common_gate_traps"),
                    ):
                        val_text = _stringify_value(ch.get(key))
                        if val_text:
                            parts.append(f"{label}:\n{val_text}")

                    subtopics_blocks = []
                    for sub in ch.get("subtopics") or []:
                        if isinstance(sub, dict):
                            st_title = _stringify_value(sub.get("title"))
                            st_content = _stringify_value(sub.get("content"))
                            if st_title or st_content:
                                subtopics_blocks.append(f"Subtopic: {st_title}\n{st_content}".strip())
                    if subtopics_blocks:
                        parts.append("\n\n".join(subtopics_blocks))

                    chunks.append({
                        "id": f"note_{sub_id}_{ch_id}",
                        "source": "Textbook Chapter Notes",
                        "subject_id": sub_id,
                        "subject_name": sub_name,
                        "chapter_id": ch_id,
                        "chapter_title": ch_title,
                        "title": f"{sub_name}: {ch_title}",
                        "text": "\n\n".join(parts),
                    })

                for idx, supp in enumerate(note.get("textbook_supplements") or []):
                    if not isinstance(supp, dict):
                        continue
                    supp_text = _build_supplement_text(sub_name, supp)
                    if not supp_text:
                        continue
                    supp_title = _stringify_value(supp.get("title")) or f"Supplement {idx + 1}"
                    chunks.append({
                        "id": f"supp_{sub_id}_{idx}",
                        "source": "Textbook Supplement",
                        "subject_id": sub_id,
                        "subject_name": sub_name,
                        "chapter_id": str(supp.get("chapter_id") or f"supplement_{idx}"),
                        "chapter_title": supp_title,
                        "title": f"{sub_name}: {supp_title}",
                        "text": supp_text,
                    })

        # 2. Index Handwritten Notebook Notes (formulas, variables, twists, partial_uses, niche_subtopics, traps)
        _index_notebook_notes(chunks)

        # 3. Index Official PYQs & Practice Drills
        _index_question_dir(QUESTIONS_DIR, chunks, is_practice=False)
        _index_question_dir(PRACTICE_DIR, chunks, is_practice=True)

        self.chunks = chunks
        if self.chunks:
            corpus = [c["text"] for c in self.chunks]
            self.vectorizer = TfidfVectorizer(
                stop_words="english",
                ngram_range=(1, 2),
                max_features=45000,
            )
            self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
            self.is_indexed = True
            print(f"[RAG] Successfully built index over {len(self.chunks)} knowledge chunks.")

    def retrieve(
        self,
        query: str,
        subject_id: str | None = None,
        chapter_title: str | None = None,
        chapter_id: str | None = None,
        top_k: int = 4,
    ) -> list[dict[str, Any]]:
        """Retrieves context chunks with strict subject anchoring and chapter focus."""
        if not self.is_indexed or self.vectorizer is None or self.tfidf_matrix is None:
            return []

        search_query = query
        if chapter_title and chapter_title.lower() not in query.lower():
            search_query = f"{chapter_title} {query}"

        target_chunks = self.chunks
        chunk_indices = list(range(len(self.chunks)))

        if subject_id:
            subject_indices = [i for i, c in enumerate(self.chunks) if c.get("subject_id") == subject_id]
            if subject_indices:
                target_chunks = [self.chunks[i] for i in subject_indices]
                chunk_indices = subject_indices

        query_vec = self.vectorizer.transform([search_query])
        candidate_matrix = self.tfidf_matrix[chunk_indices]
        scores = cosine_similarity(query_vec, candidate_matrix).flatten()

        ch_lower = chapter_title.lower() if chapter_title else ""
        if ch_lower or chapter_id:
            for idx, c in enumerate(target_chunks):
                id_match = bool(chapter_id and c.get("chapter_id") == chapter_id)
                title_match = bool(
                    ch_lower
                    and (
                        ch_lower in c.get("chapter_title", "").lower()
                        or ch_lower in c.get("title", "").lower()
                    )
                )
                if id_match or title_match:
                    scores[idx] *= 2.0

        top_local_indices = np.argsort(scores)[::-1][:top_k]
        results: list[dict[str, Any]] = []
        for loc_idx in top_local_indices:
            chunk = target_chunks[loc_idx].copy()
            chunk["score"] = float(scores[loc_idx])
            results.append(chunk)

        return results

    def _build_offline_fallback(
        self,
        subject_focus: str,
        reason: str,
        retrieved_chunks: list[dict[str, Any]],
        question_context: dict[str, Any] | None,
    ) -> dict[str, Any]:
        sections = [f"### Offline Solution & Concept Guide ({subject_focus})"]
        if question_context:
            ans_display = _format_answer(question_context)
            if ans_display:
                sections.append(f"**Answer:** {ans_display}")
            solution = _stringify_value(question_context.get("detailed_solution"))
            if solution:
                sections.append(f"**Step-by-Step Solution:**\n{solution}")
            pitfall = _stringify_value(question_context.get("pitfall_warning"))
            if pitfall:
                sections.append(f"**GATE Pitfall Warning:**\n{pitfall}")
            ref = _stringify_value(question_context.get("textbook_ref"))
            if ref:
                sections.append(f"**Textbook Reference:**\n{ref}")
            if len(sections) == 1 and retrieved_chunks:
                sections.append(f"**Ground Truth Reference:**\n{retrieved_chunks[0]['text'][:1200]}")
        elif retrieved_chunks:
            sections.append(f"**Ground Truth Reference:**\n{retrieved_chunks[0]['text'][:1200]}")
        else:
            sections.append("Could not reach Gemini live service. Please check your internet connection.")

        fallback_answer = "\n\n".join(sections) + "\n"
        return {
            "source": f"Offline RAG Fallback ({reason})",
            "answer": fallback_answer,
            "usage": None,
            "retrieved_context": [
                {"title": c["title"], "source": c["source"], "score": round(c["score"], 3)}
                for c in retrieved_chunks
            ],
        }

    def query_gemini(
        self,
        user_query: str,
        subject_id: str | None = None,
        chapter_id: str | None = None,
        chapter_title: str | None = None,
        question_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Calls Gemini via google-genai Interactions API with key rotation, store=False, and token tracking."""
        retrieved_chunks = self.retrieve(
            query=user_query,
            subject_id=subject_id,
            chapter_title=chapter_title,
            chapter_id=chapter_id,
            top_k=4,
        )

        context_str = "\n\n---\n\n".join(
            f"Source [{c['source']} - {c['title']}]:\n{c['text'][:1400]}"
            for c in retrieved_chunks
        )

        q_info = ""
        if question_context:
            q_lines = ["\nQUESTION IN FOCUS:"]
            for label, val in (
                ("ID", question_context.get("id")),
                ("Ref Code", question_context.get("ref_code")),
                ("Year", question_context.get("year")),
                ("Type", question_context.get("type")),
                ("Subject", question_context.get("subject_name")),
                ("Topic", f"{question_context.get('topic') or ''} / {question_context.get('subtopic') or ''}".strip(" /")),
                ("Header", question_context.get("header")),
                ("Statement", question_context.get("question")),
                ("Options", question_context.get("options")),
                ("Answer", _format_answer(question_context)),
                ("Official Explanation", question_context.get("detailed_solution")),
                ("Trap Warning", question_context.get("pitfall_warning")),
                ("Textbook Reference", question_context.get("textbook_ref")),
            ):
                text = _stringify_value(val)
                if text:
                    q_lines.append(f"{label}: {text}")
            q_info = "\n".join(q_lines) + "\n"

        subject_focus = f"Subject: {subject_id or 'GATE Computer Science'}"
        if chapter_title:
            subject_focus += f" | Chapter / Topic: {chapter_title}"

        system_instruction = (
            f"You are the Chief Academic Mentor for GATE Computer Science 2027. "
            f"Currently mentoring the student on: [{subject_focus}]. "
            "You MUST strictly answer within this subject and chapter context. Do not divert to unrelated subjects. "
            "Do NOT use greetings, honorifics, flattery, or conversational filler. Immediately explain the material "
            "with deep academic clarity and step-by-step rigor. "
            "Use the provided syllabus notes, textbook references, and verified solutions as your primary ground truth. "
            "FORMATTING RULES: "
            "(1) ALWAYS enclose ALL LaTeX math and symbols inside $...$ (inline) or $$...$$ (display). "
            "NEVER emit bare LaTeX commands without dollar sign delimiters. "
            "(2) Use standard GitHub-Flavored Markdown tables with divider rows (|:---:|:---:|) and $...$ inside cells. "
            "(3) Structure cleanly with: (1) Core Conceptual Intuition, (2) Step-by-Step Derivation or Truth Table / Worked Example, "
            "(3) Common Boundary Cases & Gotchas, and (4) The exact GATE exam trap to watch out for. "
            "Keep explanations concise, high-yield, and 100% finished—never leave bullets or sections incomplete."
        )

        user_prompt = (
            f"RELEVANT TEXTBOOK & SYLLABUS CONTEXT:\n{context_str}\n\n"
            f"{q_info}\n"
            f"STUDENT QUESTION / DOUBT:\n{user_query}\n\n"
            f"Please provide a complete, concise, structured explanation specifically for [{subject_focus}]:"
        )

        if not self.api_keys:
            return self._build_offline_fallback(
                subject_focus=subject_focus,
                reason="API Key Missing",
                retrieved_chunks=retrieved_chunks,
                question_context=question_context,
            )

        max_attempts = min(3, len(self.api_keys))
        last_error_type = "UnknownError"

        gen_config: dict[str, Any] = {
            "temperature": 0.2,
            "max_output_tokens": 2500,
        }
        if self.thinking_level:
            gen_config["thinking_level"] = self.thinking_level

        for attempt in range(max_attempts):
            api_key = self.get_next_key()
            if not api_key:
                break
            try:
                client = self._get_client(api_key)
                interaction = client.interactions.create(
                    model=self.model_name,
                    system_instruction=system_instruction,
                    input=user_prompt,
                    generation_config=gen_config,
                    store=False,
                    timeout=API_TIMEOUT_SECONDS,
                )
                ans_text = interaction.output_text or ""
                if not ans_text.strip():
                    raise ValueError("Empty response text returned from Gemini Interactions API.")
                usage = self._record_usage(getattr(interaction, "usage", None))
                print(
                    f"[RAG] {self.model_name} OK | tokens in={usage['input_tokens']} "
                    f"out={usage['output_tokens']} total={usage['total_tokens']}"
                )
                return {
                    "source": f"{self.model_name} (Grounded & Load-Balanced)",
                    "answer": ans_text,
                    "usage": usage,
                    "retrieved_context": [
                        {"title": c["title"], "source": c["source"], "score": round(c["score"], 3)}
                        for c in retrieved_chunks
                    ],
                }
            except Exception as exc:  # noqa: BLE001 - retry boundary across backup API keys
                last_error_type = type(exc).__name__
                # Never log raw exception details that could include request credentials
                logger.warning("[RAG] Key attempt %d failed (%s). Rotating key.", attempt + 1, last_error_type)
                print(f"[RAG] Key attempt {attempt + 1} failed ({last_error_type}). Rotating to next key...")

        return self._build_offline_fallback(
            subject_focus=subject_focus,
            reason=last_error_type,
            retrieved_chunks=retrieved_chunks,
            question_context=question_context,
        )


# Singleton instance
rag_engine = RAGEngine()
