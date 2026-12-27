"""
extract_filter_vols.py
Reusable, geometry-based extractor for the 3 GATE CS/IT filter-vols PDFs.

Produces:
- Cropped, crisp PNG question images (stitching multi-page questions seamlessly)
  under public/assets/q_images/<vol_tag>/<chapter_slug>/<ref>.png
- Crisp PNG study-sheet pages (Topic-wise Key Concepts, Quick Formula Reference,
  Important Tips for GATE) under public/assets/study_pages/<vol_tag>/<chapter_slug>/page_XX.png
- Clean structured JSON for questions (with searchable text, subtopic, year,
  difficulty, tags, official Answer Key parsed as MCQ / MSQ / NAT / SUBJ, and image paths)
- Clean structured JSON for chapter notes (aligned verbatim to filter-vols chapters & subtopics)

Usage:
  python scripts/extract_filter_vols.py --volume 1
  python scripts/extract_filter_vols.py --volume 2
  python scripts/extract_filter_vols.py --volume 3
  python scripts/extract_filter_vols.py --volume 3 --pilot-chapter 1 --max-questions 15
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import pymupdf

ROOT_DIR = Path(__file__).resolve().parent.parent
FILTER_DIR = ROOT_DIR / "filter-vols"
DATA_DIR = ROOT_DIR / "server" / "data"
QUESTIONS_DIR = DATA_DIR / "questions"
NOTES_DIR = DATA_DIR / "notes"
PUBLIC_QIMG_DIR = ROOT_DIR / "public" / "assets" / "q_images"
PUBLIC_SPG_DIR = ROOT_DIR / "public" / "assets" / "study_pages"

# Exact curriculum mapping aligned verbatim to filter-vols chapter TOCs
VOLUME_CONFIG: dict[int, dict[str, Any]] = {
    1: {
        "pdf": "filter1_volume1.pdf",
        "vol_tag": "vol1",
        "subjects": [
            {
                "id": "discrete_mathematics",
                "name": "Discrete Mathematics",
                "code": "DM",
                "weightage": "8-10 Marks",
                "volume": 1,
                "toc_chapters": [1, 2, 3, 4],
                "legacy_note": "discrete_engg_math",
                "textbooks": [
                    "Kenneth H. Rosen - Discrete Mathematics and Its Applications (7th & 8th Ed.)",
                ],
                "overview": "Combinatory, Graph Theory, Mathematical Logic, and Set Theory & Algebra — exact filter-vols chapters with official GATE PYQs (1987-2026).",
            },
            {
                "id": "engineering_mathematics",
                "name": "Engineering Mathematics",
                "code": "EM",
                "weightage": "5-7 Marks",
                "volume": 1,
                "toc_chapters": [5, 6, 7],
                "legacy_note": "discrete_engg_math",
                "textbooks": [
                    "B. S. Grewal - Higher Engineering Mathematics",
                ],
                "overview": "Calculus, Linear Algebra, and Probability — exact filter-vols chapters with official GATE PYQs (1987-2026).",
            },
            {
                "id": "general_aptitude",
                "name": "General Aptitude",
                "code": "GA",
                "weightage": "15 Marks",
                "volume": 1,
                "toc_chapters": [8, 9, 10, 11],
                "legacy_note": "general_aptitude",
                "textbooks": [
                    "Official GATE CS General Aptitude Papers (2010-2026)",
                ],
                "overview": "Analytical, Quantitative, Spatial, and Verbal Aptitude — exact filter-vols chapters with official GATE PYQs.",
            },
        ],
    },
    2: {
        "pdf": "filter1_volume2.pdf",
        "vol_tag": "vol2",
        "subjects": [
            {
                "id": "algorithms",
                "name": "Algorithms",
                "code": "ALGO",
                "weightage": "8-10 Marks",
                "volume": 2,
                "toc_chapters": [1],
                "legacy_note": "algorithms",
                "textbooks": [
                    "Cormen, Leiserson, Rivest, Stein - Introduction to Algorithms (3rd Ed.)",
                ],
                "overview": "Asymptotics, Recurrences, Sorting, Greedy, Dynamic Programming, and Graph Algorithms — official GATE PYQs (1987-2026).",
            },
            {
                "id": "compiler_design",
                "name": "Compiler Design",
                "code": "CD",
                "weightage": "4-6 Marks",
                "volume": 2,
                "toc_chapters": [2],
                "legacy_note": "compiler_design",
                "textbooks": [
                    "Aho, Lam, Sethi, Ullman - Compilers: Principles, Techniques, and Tools (2nd Ed.)",
                ],
                "overview": "Lexical Analysis, Parsing, Syntax-Directed Translation, Intermediate Code, and Optimization — official GATE PYQs (1987-2026).",
            },
            {
                "id": "programming_data_structures",
                "name": "Programming & Data Structures",
                "code": "PDS",
                "weightage": "10-12 Marks",
                "volume": 2,
                "toc_chapters": [3, 4, 5],
                "legacy_note": "programming_data_structures",
                "textbooks": [
                    "Kernighan & Ritchie - The C Programming Language (2nd Ed.)",
                    "Cormen et al. - Introduction to Algorithms (3rd Ed.)",
                ],
                "overview": "Data Structures, Programming concepts, and Programming in C — exact filter-vols chapters with official GATE PYQs (1987-2026).",
            },
            {
                "id": "theory_of_computation",
                "name": "Theory of Computation",
                "code": "TOC",
                "weightage": "7-9 Marks",
                "volume": 2,
                "toc_chapters": [6],
                "legacy_note": "theory_of_computation",
                "textbooks": [
                    "Hopcroft, Motwani, Ullman / Ullman TOC",
                ],
                "overview": "Finite Automata, Regular & Context-Free Languages, PDAs, Turing Machines, and Decidability — official GATE PYQs (1987-2026).",
            },
        ],
    },
    3: {
        "pdf": "filter1_volume3.pdf",
        "vol_tag": "vol3",
        "subjects": [
            {
                "id": "computer_organization",
                "name": "Computer Organization & Architecture",
                "code": "COA",
                "weightage": "8-10 Marks",
                "volume": 3,
                "toc_chapters": [1],
                "legacy_note": "computer_organization",
                "textbooks": [
                    "Carl Hamacher et al. - Computer Organization",
                ],
                "overview": "Addressing Modes, ALU, Control Unit, Cache & Memory Hierarchy, Virtual Memory, I/O, and Pipelining — official GATE PYQs (1987-2026).",
            },
            {
                "id": "computer_networks",
                "name": "Computer Networks",
                "code": "CN",
                "weightage": "8-10 Marks",
                "volume": 3,
                "toc_chapters": [2],
                "legacy_note": "computer_networks",
                "textbooks": [
                    "Behrouz Forouzan - Data Communications and Networking",
                    "Kurose & Ross / Tanenbaum Computer Networks",
                ],
                "overview": "Data Link, MAC/CSMA-CD, IPv4/CIDR, Routing, TCP Congestion Control, and Application Layer — official GATE PYQs (1987-2026).",
            },
            {
                "id": "databases",
                "name": "Databases",
                "code": "DBMS",
                "weightage": "6-8 Marks",
                "volume": 3,
                "toc_chapters": [3],
                "legacy_note": "databases",
                "textbooks": [
                    "Silberschatz, Korth, Sudarshan - Database System Concepts",
                ],
                "overview": "ER Model, Relational Algebra, SQL, Normalization (3NF/BCNF), B+ Trees, Transactions, and Recovery — official GATE PYQs (1987-2026).",
            },
            {
                "id": "digital_logic",
                "name": "Digital Logic",
                "code": "DL",
                "weightage": "5-7 Marks",
                "volume": 3,
                "toc_chapters": [4],
                "legacy_note": "digital_logic",
                "textbooks": [
                    "M. Morris Mano & Michael Ciletti - Digital Design (5th Ed.)",
                ],
                "overview": "Boolean Algebra, K-Maps, Combinational & Sequential Circuits, Number Representation & Arithmetic — official GATE PYQs (1987-2026).",
            },
            {
                "id": "operating_systems",
                "name": "Operating Systems",
                "code": "OS",
                "weightage": "8-10 Marks",
                "volume": 3,
                "toc_chapters": [5],
                "legacy_note": "operating_systems",
                "textbooks": [
                    "Silberschatz, Galvin, Gagne - Operating System Concepts (9th Ed.)",
                ],
                "overview": "Scheduling, Synchronization, Deadlocks, Virtual Memory, Paging, File Systems, and Disks — official GATE PYQs (1987-2026).",
            },
        ],
    },
}

REF_RE = re.compile(r"^(\d+\.\d+\.\d+)$")
SUBTOPIC_RE = re.compile(r"^(\d+\.\d+)\s+(.+?)(?:\s*\((\d+)\))?$")
CHAP_TITLE_RE = re.compile(r"^(\d+)\s+(.+?)\s*\((\d+)\)\s*$")
YEAR_RE = re.compile(r"(?:GATE\s*(?:CSE|CS|IT|DA|EC|EE)?\s*|gate(?:cse|it)?[- ])((?:19|20)\d{2})", re.I)
DIFF_RE = re.compile(r"\b(easy|normal|medium|hard|difficult)\b", re.I)


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return re.sub(r"_+", "_", s)[:64] or "item"


def parse_chapter_toc(doc: pymupdf.Document) -> dict[int, dict[str, Any]]:
    """Extracts exact chapter boundaries, subtopics, and answer-key page from PDF TOC."""
    toc = doc.get_toc()
    lvl1: list[tuple[int, str, int]] = []
    for lvl, title, page in toc:
        if lvl == 1 and title not in ("Table of Contents", "Contributors"):
            m = CHAP_TITLE_RE.match(title.strip())
            if m:
                lvl1.append((int(m.group(1)), title.strip(), page))

    chapters: dict[int, dict[str, Any]] = {}
    for idx, (ch_num, raw_title, start_page) in enumerate(lvl1):
        end_page = lvl1[idx + 1][2] - 1 if idx + 1 < len(lvl1) else doc.page_count
        m = CHAP_TITLE_RE.match(raw_title)
        assert m is not None
        clean_title = m.group(2).strip()
        expected_count = int(m.group(3))

        # Gather subtopics & answer-key page within [start_page, end_page]
        subtopics: list[dict[str, Any]] = []
        ak_page: int | None = None
        first_q_page: int | None = None
        for lvl, title, page in toc:
            if page < start_page or page > end_page:
                continue
            t = title.strip()
            if lvl == 2 and t.lower() == "answer keys":
                ak_page = page
            elif lvl == 2:
                sm = SUBTOPIC_RE.match(t)
                if sm and sm.group(1).startswith(f"{ch_num}."):
                    subtopics.append({
                        "code": sm.group(1),
                        "title": sm.group(2).strip(),
                        "expected_count": int(sm.group(3)) if sm.group(3) else 0,
                        "start_page": page,
                    })
                    if first_q_page is None:
                        first_q_page = page

        if ak_page is None:
            ak_page = end_page

        # Study pages run from start_page up to first_q_page (inclusive only if tips share page with 1.1)
        study_end = (first_q_page - 1) if (first_q_page and first_q_page > start_page) else start_page
        # Include first_q_page in study pages if it also contains Quick Formula/Tips
        if first_q_page and first_q_page >= start_page:
            p_txt = doc[first_q_page - 1].get_text("text")
            if "Important Tips for GATE" in p_txt or "Quick Formula Reference" in p_txt:
                study_end = first_q_page

        chapters[ch_num] = {
            "ch_num": ch_num,
            "raw_title": raw_title,
            "title": clean_title,
            "expected_count": expected_count,
            "start_page": start_page,
            "end_page": end_page,
            "study_start": start_page,
            "study_end": study_end,
            "first_q_page": first_q_page or start_page,
            "ak_page": ak_page,
            "subtopics": subtopics,
        }
    return chapters


def parse_answer_keys(doc: pymupdf.Document, ak_start: int, end_page: int, ch_num: int) -> dict[str, str]:
    """Parses Answer Keys table from ak_start..end_page for chapter ch_num."""
    keys: dict[str, str] = {}
    prefix = f"{ch_num}."
    found_header = False

    for pno in range(ak_start, end_page + 1):
        pg = doc[pno - 1]
        words = pg.get_text("words")  # (x0, y0, x1, y1, word, block, line, word_no)
        # Group lines by (block, line) or y-coordinate
        if not found_header:
            full_t = pg.get_text("text")
            idx = full_t.find("Answer Keys")
            if idx == -1:
                continue
            found_header = True
            # Find y-coordinate of "Answer Keys"
            ak_y = 0.0
            for b in pg.get_text("blocks"):
                if "Answer Keys" in b[4]:
                    ak_y = b[1]
                    break
            words = [w for w in words if w[1] >= ak_y - 2]

        # Sort words by reading row then x0 to pair ref -> answer value reliably
        # Detect multi-column or single-column key tables by finding every ref token
        ref_tokens = [w for w in words if REF_RE.match(w[4]) and w[4].startswith(prefix)]
        for rt in ref_tokens:
            rx0, ry0, rx1, ry1, ref = rt[0], rt[1], rt[2], rt[3], rt[4]
            # Look for value on same horizontal band to the right (wide tables may span full page width)
            same_row = [
                w for w in words
                if abs(((w[1] + w[3]) / 2) - ((ry0 + ry1) / 2)) <= 6.0
                and w[0] > rx1 + 1.0
                and not REF_RE.match(w[4])
            ]
            if same_row:
                same_row.sort(key=lambda w: w[0])
                ans_val = same_row[0][4].strip()
                keys[ref] = ans_val
            else:
                # Fallback: check immediately below within 20pt in same x-column
                below = [
                    w for w in words
                    if w[1] >= ry1 - 1 and w[1] <= ry1 + 20
                    and abs(w[0] - rx0) <= 25
                    and not REF_RE.match(w[4])
                ]
                if below:
                    below.sort(key=lambda w: (w[1], w[0]))
                    keys[ref] = below[0][4].strip()
    return keys


def classify_answer(raw: str | None) -> dict[str, Any]:
    """Classifies raw filter-vols Answer Key string into MCQ / MSQ / NAT / SUBJ."""
    if raw is None:
        return {"type": "SUBJ", "correct_answer": None, "answer_raw": None}
    val = raw.strip()
    if not val or val.upper() in ("N/A", "NA", "NONE", "-", "MARKS-TO-ALL", "MTA"):
        if val.upper() in ("MARKS-TO-ALL", "MTA"):
            return {"type": "SUBJ", "correct_answer": "MTA", "answer_raw": val}
        return {"type": "SUBJ", "correct_answer": None, "answer_raw": val or "N/A"}

    # MSQ: A;B or A;B;C;D or A,B
    if re.fullmatch(r"[A-D](?:[;,][A-D])+", val, re.I):
        parts = sorted({p.strip().upper() for p in re.split(r"[;,]", val) if p.strip()})
        return {"type": "MSQ", "correct_answer": parts, "answer_raw": val}

    # Single MCQ: A, B, C, or D
    if re.fullmatch(r"[A-D]", val, re.I):
        return {"type": "MCQ", "correct_answer": val.upper(), "answer_raw": val.upper()}

    # NAT range: 11.83:11.87 or -2.5:-2.4 or 4:4
    m_range = re.fullmatch(r"(-?\d+(?:\.\d+)?)\s*:\s*(-?\d+(?:\.\d+)?)", val)
    if m_range:
        lo, hi = float(m_range.group(1)), float(m_range.group(2))
        if lo > hi:
            lo, hi = hi, lo
        mid = round((lo + hi) / 2.0, 4)
        tol = round((hi - lo) / 2.0, 4)
        return {
            "type": "NAT",
            "correct_answer": f"{mid:g}" if lo != hi else f"{lo:g}",
            "answer_min": lo,
            "answer_max": hi,
            "tolerance": max(tol, 0.01) if lo == hi else tol,
            "answer_raw": val,
        }

    # NAT single numeric value
    m_num = re.fullmatch(r"-?\d+(?:\.\d+)?", val)
    if m_num:
        num = float(val)
        return {
            "type": "NAT",
            "correct_answer": val,
            "answer_min": num,
            "answer_max": num,
            "tolerance": 0.05,
            "answer_raw": val,
        }

    return {"type": "SUBJ", "correct_answer": val, "answer_raw": val}


def _trim_whitespace_pixmap(pix: pymupdf.Pixmap, pad: int = 8) -> pymupdf.Pixmap | None:
    """Trims blank top/bottom whitespace rows from a rendered RGB pixmap."""
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    # Row is non-white if any pixel channel < 245
    non_white_rows = np.where(np.min(arr[:, :, :3], axis=(1, 2)) < 245)[0]
    if non_white_rows.size == 0:
        return None
    y0 = max(0, int(non_white_rows[0]) - pad)
    y1 = min(pix.height, int(non_white_rows[-1]) + pad + 1)
    # Keep full horizontal crop for consistent alignment in UI
    trimmed = arr[y0:y1, :, :3].copy()
    out = pymupdf.Pixmap(pymupdf.csRGB, trimmed.shape[1], trimmed.shape[0], trimmed.tobytes(), False)
    return out


def _stitch_pngs(segments: list[pymupdf.Pixmap], out_path: Path) -> bool:
    """Stitches 1+ RGB pixmap segments vertically and saves a crisp PNG."""
    valid = [s for s in segments if s is not None and s.height >= 8]
    if not valid:
        return False
    if len(valid) == 1:
        valid[0].save(str(out_path))
        return True
    width = max(s.width for s in valid)
    sep = 6
    total_h = sum(s.height for s in valid) + sep * (len(valid) - 1)
    canvas = np.full((total_h, width, 3), 255, dtype=np.uint8)
    y = 0
    for idx, s in enumerate(valid):
        arr = np.frombuffer(s.samples, dtype=np.uint8).reshape(s.height, s.width, s.n)[:, :, :3]
        canvas[y : y + s.height, : s.width, :] = arr
        y += s.height
        if idx + 1 < len(valid):
            # Subtle light divider line across page break
            canvas[y + sep // 2, 16 : width - 16, :] = 220
            y += sep
    stitched = pymupdf.Pixmap(pymupdf.csRGB, width, total_h, canvas.tobytes(), False)
    stitched.save(str(out_path))
    return True


def _find_question_markers(
    doc: pymupdf.Document,
    start_page: int,
    ak_page: int,
    ch_num: int,
) -> list[dict[str, Any]]:
    """Finds every question start marker (e.g. '1.1.1' at left margin x < 90) in chapter."""
    prefix = f"{ch_num}."
    markers: list[dict[str, Any]] = []
    ak_stop_y: dict[int, float] = {}

    for pno in range(start_page, ak_page + 1):
        pg = doc[pno - 1]
        blocks = pg.get_text("blocks")
        for b in blocks:
            if pno == ak_page and b[4].strip().startswith("Answer Keys"):
                ak_stop_y[pno] = b[1]
                break

        words = pg.get_text("words")
        stop_y = ak_stop_y.get(pno, pg.rect.height)
        for w in sorted(words, key=lambda item: (item[1], item[0])):
            if w[1] >= stop_y - 2:
                continue
            if w[0] <= 90.0 and REF_RE.match(w[4]) and w[4].startswith(prefix):
                # Avoid duplicate hits of the exact same ref
                if not markers or markers[-1]["ref"] != w[4]:
                    markers.append({
                        "ref": w[4],
                        "page": pno,
                        "y0": max(0.0, w[1] - 4.0),
                    })

    # Compute exact end (page, y1) for each marker
    for i, mk in enumerate(markers):
        if i + 1 < len(markers):
            nxt = markers[i + 1]
            mk["end_page"] = nxt["page"]
            mk["end_y"] = nxt["y0"]
        else:
            mk["end_page"] = ak_page
            mk["end_y"] = ak_stop_y.get(ak_page, doc[ak_page - 1].rect.height - 25.0)

        # Tighten end to "Answer key" footer if present inside the range
        for pno in range(mk["page"], mk["end_page"] + 1):
            pg = doc[pno - 1]
            min_y = mk["y0"] + 6.0 if pno == mk["page"] else 0.0
            max_y = mk["end_y"] if pno == mk["end_page"] else pg.rect.height
            ak_hits = []
            for b in pg.get_text("blocks"):
                if b[1] >= min_y and b[1] < max_y and "Answer key" in b[4]:
                    ak_hits.append(b[1])
            if ak_hits:
                mk["end_page"] = pno
                mk["end_y"] = min(max_y, min(ak_hits) - 1.5)
                break

    return markers


def _render_question_image(
    doc: pymupdf.Document,
    mk: dict[str, Any],
    out_path: Path,
    dpi: int = 140,
) -> bool:
    """Renders question bounding range (handling multi-page spans cleanly) into out_path."""
    scale = dpi / 72.0
    mat = pymupdf.Matrix(scale, scale)
    segments: list[pymupdf.Pixmap] = []

    p_start = mk["page"]
    p_end = mk["end_page"]
    # Safety cap: never stitch more than 4 pages per single question
    if p_end - p_start > 3:
        p_end = p_start + 3

    for pno in range(p_start, p_end + 1):
        pg = doc[pno - 1]
        x0, x1 = 22.0, pg.rect.width - 18.0
        y0 = max(0.0, mk["y0"]) if pno == p_start else 36.0
        y1 = min(pg.rect.height, mk["end_y"]) if pno == p_end else pg.rect.height - 32.0
        if y1 - y0 < 12.0:
            continue
        clip = pymupdf.Rect(x0, y0, x1, y1)
        pix = pg.get_pixmap(matrix=mat, clip=clip, alpha=False)
        trimmed = _trim_whitespace_pixmap(pix, pad=6)
        if trimmed is not None:
            segments.append(trimmed)

    return _stitch_pngs(segments, out_path)


def _extract_question_text(doc: pymupdf.Document, mk: dict[str, Any]) -> str:
    """Extracts plain searchable text inside a question's exact bounding range."""
    chunks: list[str] = []
    for pno in range(mk["page"], min(mk["end_page"], mk["page"] + 3) + 1):
        pg = doc[pno - 1]
        y0 = max(0.0, mk["y0"]) if pno == mk["page"] else 30.0
        y1 = min(pg.rect.height, mk["end_y"]) if pno == mk["end_page"] else pg.rect.height - 30.0
        if y1 - y0 < 8.0:
            continue
        txt = pg.get_text("text", clip=pymupdf.Rect(28.0, y0, pg.rect.width - 24.0, y1))
        if txt.strip():
            chunks.append(txt.strip())
    full = "\n".join(chunks)
    # Remove trailing "Answer key☟" marker
    full = re.sub(r"Answer key\s*☟?\s*$", "", full, flags=re.I).strip()
    return full


def _extract_options_preview(q_text: str) -> list[str]:
    """Best-effort extraction of A/B/C/D option text for search/RAG (images are primary display)."""
    opts = []
    for letter in ("A", "B", "C", "D"):
        m = re.search(rf"(?m)^{letter}\.\s*(.+)$", q_text)
        opts.append(f"{letter}) {m.group(1).strip()}" if m else f"{letter})")
    return opts


def _parse_metadata_from_text(q_text: str) -> dict[str, Any]:
    lines = [ln.strip() for ln in q_text.splitlines() if ln.strip()]
    header = lines[1] if len(lines) >= 2 and REF_RE.match(lines[0]) else (lines[0] if lines else "")
    year_match = YEAR_RE.search(q_text)
    year = int(year_match.group(1)) if year_match else None

    # Last non-answer-key line usually holds lowercase tags like: gatecse-2008 virtual-memory normal
    tag_line = ""
    for ln in reversed(lines):
        if re.match(r"^[a-z0-9][a-z0-9 \-]+$", ln) and ("gate" in ln or "easy" in ln or "normal" in ln or "hard" in ln):
            tag_line = ln
            break
    tags = tag_line.split() if tag_line else []
    diff = "normal"
    dm = DIFF_RE.search(tag_line)
    if dm:
        raw_d = dm.group(1).lower()
        diff = {"easy": "easy", "normal": "normal", "medium": "normal", "hard": "hard", "difficult": "hard"}[raw_d]

    return {
        "header": header[:180],
        "year": year,
        "difficulty": diff,
        "tags": tags,
    }


def _render_study_pages(
    doc: pymupdf.Document,
    ch_meta: dict[str, Any],
    vol_tag: str,
    ch_slug: str,
    dpi: int = 125,
) -> tuple[list[str], str]:
    """Renders crisp concept/formula/tips pages for a chapter and extracts searchable text."""
    out_dir = PUBLIC_SPG_DIR / vol_tag / ch_slug
    out_dir.mkdir(parents=True, exist_ok=True)
    scale = dpi / 72.0
    mat = pymupdf.Matrix(scale, scale)

    urls: list[str] = []
    texts: list[str] = []
    for pno in range(ch_meta["study_start"], ch_meta["study_end"] + 1):
        pg = doc[pno - 1]
        # Stop study page right before first question if shared page
        y1 = pg.rect.height - 24.0
        if pno == ch_meta["first_q_page"]:
            for w in pg.get_text("words"):
                if w[0] <= 90.0 and re.fullmatch(rf"{ch_meta['ch_num']}\.1", w[4]):
                    y1 = max(80.0, w[1] - 10.0)
                    break
        clip = pymupdf.Rect(24.0, 28.0, pg.rect.width - 24.0, y1)
        if clip.height < 60.0:
            continue
        pix = pg.get_pixmap(matrix=mat, clip=clip, alpha=False)
        trimmed = _trim_whitespace_pixmap(pix, pad=10)
        if trimmed is None:
            continue
        fname = f"page_{pno:03d}.png"
        trimmed.save(str(out_dir / fname))
        urls.append(f"/assets/study_pages/{vol_tag}/{ch_slug}/{fname}")
        t = pg.get_text("text", clip=clip).strip()
        if t:
            texts.append(t)

    return urls, "\n\n".join(texts)


def _load_legacy_note_supplements(legacy_note_id: str) -> dict[str, Any] | None:
    backup_path = DATA_DIR / "legacy_backup" / "notes" / f"{legacy_note_id}.json"
    live_path = NOTES_DIR / f"{legacy_note_id}.json"
    src = backup_path if backup_path.is_file() else live_path
    if not src.is_file():
        return None
    try:
        return json.loads(src.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def extract_volume(
    vol_num: int,
    pilot_chapter: int | None = None,
    max_questions: int | None = None,
    dpi: int = 140,
    skip_study_pages: bool = False,
) -> dict[str, Any]:
    cfg = VOLUME_CONFIG[vol_num]
    pdf_path = FILTER_DIR / cfg["pdf"]
    vol_tag = cfg["vol_tag"]
    doc = pymupdf.open(pdf_path)
    toc_chapters = parse_chapter_toc(doc)

    QUESTIONS_DIR.mkdir(parents=True, exist_ok=True)
    NOTES_DIR.mkdir(parents=True, exist_ok=True)

    summary: dict[str, Any] = {"volume": vol_num, "pdf": cfg["pdf"], "subjects": []}

    for sub in cfg["subjects"]:
        sub_id = sub["id"]
        sub_name = sub["name"]
        sub_code = sub["code"]
        target_chs = [c for c in sub["toc_chapters"] if pilot_chapter is None or c == pilot_chapter]
        if not target_chs:
            continue

        legacy = _load_legacy_note_supplements(sub["legacy_note"])
        sub_questions: list[dict[str, Any]] = []
        sub_note_chapters: list[dict[str, Any]] = []
        type_counts: dict[str, int] = defaultdict(int)

        for ch_num in target_chs:
            ch_meta = toc_chapters[ch_num]
            ch_title = ch_meta["title"]
            ch_slug = f"ch{ch_num:02d}_{slugify(ch_title)}"
            ch_id = f"{sub_id}_{ch_slug}"

            subtopic_lookup = {st["code"]: st["title"] for st in ch_meta["subtopics"]}
            answer_keys = parse_answer_keys(doc, ch_meta["ak_page"], ch_meta["end_page"], ch_num)
            markers = _find_question_markers(doc, ch_meta["first_q_page"], ch_meta["ak_page"], ch_num)
            if max_questions is not None:
                markers = markers[:max_questions]

            q_img_dir = PUBLIC_QIMG_DIR / vol_tag / ch_slug
            q_img_dir.mkdir(parents=True, exist_ok=True)

            ch_sub_counts: dict[str, int] = defaultdict(int)
            ch_q_count = 0

            for mk in markers:
                ref = mk["ref"]
                parts = ref.split(".")
                st_code = f"{parts[0]}.{parts[1]}"
                st_title = subtopic_lookup.get(st_code, f"Topic {st_code}")

                img_fname = f"{ref.replace('.', '_')}.png"
                img_path = q_img_dir / img_fname
                rendered = _render_question_image(doc, mk, img_path, dpi=dpi)
                img_url = f"/assets/q_images/{vol_tag}/{ch_slug}/{img_fname}" if rendered else None

                q_text = _extract_question_text(doc, mk)
                meta = _parse_metadata_from_text(q_text)
                ans_info = classify_answer(answer_keys.get(ref))
                q_type = ans_info["type"]
                type_counts[q_type] += 1
                ch_sub_counts[st_title] += 1
                ch_q_count += 1

                # Keep question ID unique and readable
                q_id = f"{sub_code}-{ref.replace('.', '-')}"
                q_obj: dict[str, Any] = {
                    "id": q_id,
                    "ref_code": ref,
                    "subject_id": sub_id,
                    "subject_name": sub_name,
                    "chapter_id": ch_id,
                    "chapter": ch_title,
                    "topic": ch_title,
                    "subtopic": st_title,
                    "subtopic_code": st_code,
                    "source_type": "PYQ",
                    "source_pdf": cfg["pdf"],
                    "source_page": mk["page"],
                    "year": meta["year"],
                    "difficulty": meta["difficulty"],
                    "tags": meta["tags"],
                    "header": meta["header"],
                    "type": q_type,
                    "question": q_text,
                    "images": [img_url] if img_url else [],
                    "has_image": bool(img_url),
                    "options": _extract_options_preview(q_text) if q_type in ("MCQ", "MSQ") else [],
                    "correct_answer": ans_info["correct_answer"],
                    "answer_raw": ans_info["answer_raw"],
                    "marks": 2 if meta["difficulty"] == "hard" else 1,
                    "negative_marks": 0.33 if q_type == "MCQ" else 0.0,
                    "detailed_solution": (
                        f"**Official Answer Key (`{ref}`):** {ans_info['answer_raw'] or 'N/A'}\n\n"
                        f"**Source:** `filter-vols/{cfg['pdf']}` (Page {mk['page']})\n\n"
                        f"**Subtopic:** {st_title} | **Difficulty:** {meta['difficulty'].title()}"
                        + (f" | **Year:** {meta['year']}" if meta["year"] else "")
                        + "\n\n*Use 'Ask Gemini AI' for a step-by-step derivation and trap breakdown.*"
                    ),
                    "pitfall_warning": "",
                    "textbook_ref": f"filter-vols/{cfg['pdf']} p.{mk['page']} ({ref})",
                }
                if q_type == "NAT":
                    q_obj["answer_min"] = ans_info["answer_min"]
                    q_obj["answer_max"] = ans_info["answer_max"]
                    q_obj["tolerance"] = ans_info["tolerance"]
                sub_questions.append(q_obj)

            # Render study pages (Key Concepts, Quick Formula Reference, Important Tips)
            study_urls: list[str] = []
            study_text = ""
            if not skip_study_pages:
                study_urls, study_text = _render_study_pages(doc, ch_meta, vol_tag, ch_slug, dpi=125)

            # Build chapter notes entry aligned to filter-vols verbatim
            subtopic_entries = [
                {
                    "code": st["code"],
                    "title": st["title"],
                    "question_count": ch_sub_counts.get(st["title"], st["expected_count"]),
                }
                for st in ch_meta["subtopics"]
            ]

            sub_note_chapters.append({
                "chapter_id": ch_id,
                "chapter_number": ch_num,
                "title": ch_title,
                "expected_question_count": ch_meta["expected_count"],
                "question_count": ch_q_count,
                "study_pages": study_urls,
                "subtopics_index": subtopic_entries,
                "core_concepts": study_text[:18000] if study_text else f"Study sheet for {ch_title} from {cfg['pdf']}.",
                "source_pdf": cfg["pdf"],
                "source_page_range": [ch_meta["start_page"], ch_meta["end_page"]],
                "formula_cheat_sheet": [],
                "problem_solving_tricks": [],
                "common_gate_traps": [],
                "worked_examples": [],
            })

            print(
                f"  [Vol {vol_num}] {sub_code} | Ch {ch_num} '{ch_title}': "
                f"{ch_q_count}/{ch_meta['expected_count']} Qs | "
                f"keys={len(answer_keys)} | study_pages={len(study_urls)}"
            )

        if pilot_chapter is not None:
            summary["subjects"].append({
                "id": sub_id,
                "extracted": len(sub_questions),
                "types": dict(type_counts),
                "sample": sub_questions[0]["ref_code"] if sub_questions else None,
            })
            continue

        # Write question bank JSON
        q_out = {
            "subject_id": sub_id,
            "subject_name": sub_name,
            "code": sub_code,
            "volume": vol_num,
            "source_pdf": cfg["pdf"],
            "question_count": len(sub_questions),
            "type_counts": dict(type_counts),
            "questions": sub_questions,
        }
        (QUESTIONS_DIR / f"{sub_id}.json").write_text(
            json.dumps(q_out, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

        # Attach legacy textbook notes as supplemental reading (matched cleanly by subject)
        textbook_supplements = []
        if legacy and isinstance(legacy.get("chapters"), list):
            for lch in legacy["chapters"]:
                textbook_supplements.append({
                    "title": lch.get("title", ""),
                    "professors_insight": lch.get("professors_insight", ""),
                    "core_concepts": lch.get("core_concepts", ""),
                    "formal_theorems": lch.get("formal_theorems", []),
                    "worked_examples": lch.get("worked_examples", []),
                    "formula_cheat_sheet": lch.get("formula_cheat_sheet", []),
                    "problem_solving_tricks": lch.get("problem_solving_tricks", []),
                    "common_gate_traps": lch.get("common_gate_traps", []),
                    "edge_cases": lch.get("edge_cases", []),
                })

        notes_out = {
            "subject_id": sub_id,
            "subject_name": sub_name,
            "code": sub_code,
            "weightage": sub["weightage"],
            "volume": vol_num,
            "overview": sub["overview"],
            "textbook_sources": sub["textbooks"],
            "chapters": sub_note_chapters,
            "textbook_supplements": textbook_supplements,
        }
        (NOTES_DIR / f"{sub_id}.json").write_text(
            json.dumps(notes_out, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

        summary["subjects"].append({
            "id": sub_id,
            "name": sub_name,
            "code": sub_code,
            "weightage": sub["weightage"],
            "volume": vol_num,
            "overview": sub["overview"],
            "chapter_count": len(sub_note_chapters),
            "question_count": len(sub_questions),
            "type_counts": dict(type_counts),
        })

    doc.close()
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract real GATE PYQs & study pages from filter-vols PDFs.")
    parser.add_argument("--volume", type=int, choices=[1, 2, 3], required=True)
    parser.add_argument("--pilot-chapter", type=int, default=None, help="Run non-destructive pilot on 1 chapter.")
    parser.add_argument("--max-questions", type=int, default=None)
    parser.add_argument("--dpi", type=int, default=140)
    parser.add_argument("--skip-study-pages", action="store_true")
    args = parser.parse_args()

    res = extract_volume(
        vol_num=args.volume,
        pilot_chapter=args.pilot_chapter,
        max_questions=args.max_questions,
        dpi=args.dpi,
        skip_study_pages=args.skip_study_pages,
    )
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
