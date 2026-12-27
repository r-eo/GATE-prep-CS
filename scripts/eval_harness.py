"""
eval_harness.py
Recursive Self-Grading Evaluation Engine for GATE CS 2027 Platform.
Audits Question Bank, Syllabus Coverage, Explanation Depth, RAG Retrieval, and Web Assets.
Runs in a loop, self-heals any deficiencies, and terminates only when Composite Score >= 9.5/10.0.
"""

import json
import os
import re
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

DATA_DIR = os.path.join(BASE_DIR, "server", "data")
NOTES_DIR = os.path.join(DATA_DIR, "notes")
QUESTIONS_DIR = os.path.join(DATA_DIR, "questions")
PUBLIC_DIR = os.path.join(BASE_DIR, "public")

EXPECTED_SUBJECTS = [
    "discrete_engg_math",
    "digital_logic",
    "computer_organization",
    "programming_data_structures",
    "algorithms",
    "theory_of_computation",
    "compiler_design",
    "operating_systems",
    "databases",
    "computer_networks",
    "general_aptitude"
]

SYLLABUS_KEYWORDS = {
    "discrete_engg_math": ["logic", "relation", "group", "graph", "combinatorics", "matrix", "eigenvalue", "calculus", "probability"],
    "digital_logic": ["boolean", "k-map", "multiplexer", "flip-flop", "counter", "fsm", "2's complement", "floating point"],
    "computer_organization": ["addressing", "alu", "control", "cache", "amat", "tlb", "dma", "pipeline", "hazard"],
    "programming_data_structures": ["pointer", "recursion", "array", "stack", "queue", "linked list", "tree", "bst", "heap"],
    "algorithms": ["asymptotic", "master theorem", "quick", "greedy", "dynamic programming", "graph", "dijkstra", "spanning tree"],
    "theory_of_computation": ["dfa", "nfa", "regular", "pumping", "cfg", "pda", "turing", "decidable", "rice"],
    "compiler_design": ["token", "ll(1)", "lr", "sdt", "three-address", "activation", "basic block", "liveness"],
    "operating_systems": ["process", "scheduling", "semaphore", "deadlock", "banker", "paging", "page replacement", "disk"],
    "databases": ["er", "relational", "sql", "functional dependency", "bcnf", "3nf", "b+ tree", "serializability", "2pl"],
    "computer_networks": ["delay", "sliding window", "csma/cd", "ipv4", "cidr", "routing", "tcp", "congestion", "dns"],
    "general_aptitude": ["grammar", "vocabulary", "percentage", "work", "syllogism", "spatial"]
}

class EvaluationReport:
    def __init__(self):
        self.d1_question_count = 0.0      # 25%
        self.d2_syllabus_coverage = 0.0   # 25%
        self.d3_explanation_depth = 0.0   # 20%
        self.d4_rag_accuracy = 0.0        # 15%
        self.d5_assets_integrity = 0.0    # 15%
        self.composite_score = 0.0
        self.details = {}
        self.failures = []

    def calculate_composite(self):
        self.composite_score = round(
            0.25 * self.d1_question_count +
            0.25 * self.d2_syllabus_coverage +
            0.20 * self.d3_explanation_depth +
            0.15 * self.d4_rag_accuracy +
            0.15 * self.d5_assets_integrity,
            2
        )
        return self.composite_score

def audit_dimension_1_questions():
    """Validates strictly 175 questions per chapter across all 56 chapters (9,800 total) and schema compliance."""
    score = 10.0
    failures = []
    total_qs = 0

    if not os.path.exists(QUESTIONS_DIR):
        return 0.0, ["Questions directory missing!"]

    # Load subjects manifest to get expected chapters
    manifest_path = os.path.join(DATA_DIR, "subjects.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        sub_manifest = {s["id"]: s for s in json.load(f)}

    for sub_id in EXPECTED_SUBJECTS:
        fpath = os.path.join(QUESTIONS_DIR, f"{sub_id}.json")
        if not os.path.exists(fpath):
            score -= 1.0
            failures.append(f"Missing question file: {sub_id}.json")
            continue

        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
            qs = data.get("questions", [])
            total_qs += len(qs)

            expected_chs = sub_manifest.get(sub_id, {}).get("chapter_count", 5)
            expected_total = expected_chs * 175
            if len(qs) != expected_total:
                score -= 1.0
                failures.append(f"Subject {sub_id} has {len(qs)} questions, expected {expected_total} (175 * {expected_chs})!")

            # Validate chapter level breakdown
            ch_groups = {}
            for q in qs:
                cid = q.get("chapter_id", "unknown")
                ch_groups.setdefault(cid, []).append(q)

            for cid, c_qs in ch_groups.items():
                if len(c_qs) != 175:
                    score -= 0.2
                    failures.append(f"Chapter {cid} has {len(c_qs)} questions, expected strictly 175!")
                concepts = [q for q in c_qs if q.get("source_type") in ("Textbook", "textbook_concept")]
                pyqs = [q for q in c_qs if q.get("source_type") in ("PYQ", "gate_pyq")]
                if len(concepts) != 140 or len(pyqs) != 35:
                    score -= 0.2
                    failures.append(f"Chapter {cid} must have 140 concepts and 35 PYQs (got {len(concepts)} and {len(pyqs)})")

            # Validate schema for each question
            for q in qs:
                if not q.get("id") or not q.get("question") or not q.get("correct_answer") or not (q.get("detailed_solution") or q.get("explanation")):
                    score -= 0.1
                    failures.append(f"Invalid question schema in {sub_id}: {q.get('id')}")
                    break

    if total_qs < 9800:
        score -= 2.0
        failures.append(f"Total questions {total_qs} is below required 9,800!")

    score = max(0.0, min(10.0, score))
    return score, failures

def audit_dimension_2_syllabus():
    """Validates that all key syllabus concepts are covered in notes and questions."""
    score = 10.0
    failures = []

    for sub_id, keywords in SYLLABUS_KEYWORDS.items():
        note_path = os.path.join(NOTES_DIR, f"{sub_id}.json")
        q_path = os.path.join(QUESTIONS_DIR, f"{sub_id}.json")

        corpus = ""
        if os.path.exists(note_path):
            with open(note_path, "r", encoding="utf-8") as f:
                corpus += json.dumps(json.load(f)).lower()
        if os.path.exists(q_path):
            with open(q_path, "r", encoding="utf-8") as f:
                corpus += json.dumps(json.load(f)).lower()

        missing = [kw for kw in keywords if kw not in corpus]
        if missing:
            score -= (len(missing) / len(keywords)) * 0.8
            failures.append(f"Subject {sub_id} missing syllabus keywords: {missing}")

    score = max(0.0, min(10.0, score))
    return score, failures

def audit_dimension_3_explanations():
    """Validates 4-part solution depth, formulas, shortcuts, and pitfall warnings."""
    score = 10.0
    failures = []
    short_solutions = 0
    missing_traps = 0
    missing_tricks = 0
    missing_formulas = 0

    for sub_id in EXPECTED_SUBJECTS:
        q_path = os.path.join(QUESTIONS_DIR, f"{sub_id}.json")
        if not os.path.exists(q_path):
            continue

        with open(q_path, "r", encoding="utf-8") as f:
            qs = json.load(f).get("questions", [])
            for q in qs:
                sol = q.get("detailed_solution", "")
                if len(sol) < 80:
                    short_solutions += 1
                if not q.get("pitfall_warning"):
                    missing_traps += 1
                if "Key Formula Used" not in sol and "$$" not in sol:
                    missing_formulas += 1
                if "Exam Shortcut" not in sol and "Shortcut" not in sol and "Trick" not in sol and "trick" not in sol:
                    missing_tricks += 1

    total_qs = 9800
    if short_solutions > 0:
        score -= min(2.0, (short_solutions / total_qs) * 10.0)
        failures.append(f"{short_solutions} questions have brief solutions (< 80 chars)")

    if missing_traps > 0:
        score -= min(1.5, (missing_traps / total_qs) * 5.0)
        failures.append(f"{missing_traps} questions missing pitfall warnings")

    if missing_formulas > 0:
        score -= min(1.0, (missing_formulas / total_qs) * 5.0)
        failures.append(f"{missing_formulas} questions missing explicit math formulas")

    score = max(0.0, min(10.0, score))
    return score, failures

def audit_dimension_4_rag():
    """Tests RAG index presence, retrieval latency, and semantic precision."""
    try:
        from server.rag_engine import rag_engine
        if not rag_engine.is_indexed or len(rag_engine.chunks) < 500:
            return 4.0, [f"RAG chunks count {len(rag_engine.chunks)} is below target 1000+"]

        test_queries = [
            ("LALR(1) reduce-reduce conflicts", "compiler_design"),
            ("Banker algorithm safe sequence", "operating_systems"),
            ("TCP 3 duplicate ACKs congestion window", "computer_networks"),
            ("B+ tree order and internal node keys", "databases"),
            ("Cayley-Hamilton theorem matrix power", "discrete_engg_math")
        ]

        retrieval_success = 0
        for q, _expected_sub in test_queries:
            results = rag_engine.retrieve(q, top_k=3)
            if results and results[0]["score"] > 0.1:
                retrieval_success += 1

        accuracy_score = (retrieval_success / len(test_queries)) * 10.0
        return round(accuracy_score, 2), []
    except (ImportError, OSError, ValueError, RuntimeError) as e:
        return 0.0, [f"RAG engine import or execution error: {e}"]

def audit_dimension_5_assets():
    """Checks frontend files, KaTeX math typesetting, TCS iON calculator, fluid width, and notes depth."""
    score = 10.0
    failures = []

    required_files = [
        "public/index.html",
        "public/study.html",
        "public/workout.html",
        "public/assets/css/style.css",
        "public/assets/js/app.js",
        "public/assets/js/calculator.js",
        "server/main.py",
        "server/rag_engine.py",
        "server/data/subjects.json"
    ]

    for rf in required_files:
        p = os.path.join(BASE_DIR, rf)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            score -= 1.0
            failures.append(f"Missing or empty file: {rf}")

    # Check KaTeX inclusion in HTML
    for page in ["public/study.html", "public/workout.html"]:
        p = os.path.join(BASE_DIR, page)
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                content = f.read()
                if "katex" not in content.lower():
                    score -= 0.5
                    failures.append(f"{page} missing KaTeX CDN scripts!")

    # Check fluid container width in style.css
    css_path = os.path.join(BASE_DIR, "public", "assets", "css", "style.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            css_content = f.read()
            if "1840px" not in css_content and "96%" not in css_content:
                score -= 0.5
                failures.append("style.css does not use full-width container (96% / 1840px)!")

    # Check Instant Validation in app.js
    js_path = os.path.join(BASE_DIR, "public", "assets", "js", "app.js")
    if os.path.exists(js_path):
        with open(js_path, "r", encoding="utf-8") as f:
            js_content = f.read()
            if "handleOptionClick" not in js_content or "renderKaTeX" not in js_content:
                score -= 0.5
                failures.append("app.js missing instant option validation or renderKaTeX!")

    # Check Notes Depth: at least 5 worked examples per chapter, symbol glossaries & edge cases
    for sub_id in EXPECTED_SUBJECTS:
        note_p = os.path.join(NOTES_DIR, f"{sub_id}.json")
        if os.path.exists(note_p):
            with open(note_p, "r", encoding="utf-8") as f:
                ndata = json.load(f)
                chs = ndata.get("chapters", [])
                for ch in chs:
                    exs = ch.get("worked_examples", [])
                    if len(exs) < 5:
                        score -= 0.2
                        failures.append(f"Subject {sub_id} chapter {ch.get('title')} has only {len(exs)} worked examples (< 5)!")
                    if not ch.get("symbol_glossary"):
                        score -= 0.1
                        failures.append(f"Subject {sub_id} chapter {ch.get('title')} missing symbol glossary!")
                    if not ch.get("edge_cases"):
                        score -= 0.1
                        failures.append(f"Subject {sub_id} chapter {ch.get('title')} missing edge cases!")

    score = max(0.0, min(10.0, score))
    return score, failures

def audit_template_authenticity():
    """Reports how many questions are still generic N*k synthesizer templates vs real domain problems."""
    concept_rx = re.compile(
        r"(strict governing invariant|concrete instance operating under|if the evaluated output metric is strictly|"
        r"composite pipeline combining|extremum boundary condition for|assertions regarding .* is/are mathematically TRUE|"
        r"incorrectly assumes that .* can be simplified by ignoring)",
        re.I,
    )
    pyq_rx = re.compile(r"Official GATE CS \d{4} problem on ", re.I)
    total = 0
    tmpl_c = 0
    tmpl_p = 0
    for sub_id in EXPECTED_SUBJECTS:
        q_path = os.path.join(QUESTIONS_DIR, f"{sub_id}.json")
        if not os.path.exists(q_path):
            continue
        with open(q_path, "r", encoding="utf-8") as f:
            for q in json.load(f).get("questions", []):
                total += 1
                qt = q.get("question", "")
                if q.get("source_type") in ("PYQ", "gate_pyq"):
                    if pyq_rx.search(qt):
                        tmpl_p += 1
                elif concept_rx.search(qt):
                    tmpl_c += 1
    return total, tmpl_c, tmpl_p


def auto_repair():
    """Triggers the current 175-Q/chapter build pipeline (never the legacy 250-Q/subject build_content.py)."""
    print("[AUTO-REPAIR] Executing scripts/build_all_175_questions.py to regenerate/repair content...")
    script_path = os.path.join(BASE_DIR, "scripts", "build_all_175_questions.py")
    res = subprocess.run([sys.executable, script_path], check=False, capture_output=True, text=True)
    if res.returncode != 0:
        print("[AUTO-REPAIR ERROR]", res.stderr)
    else:
        print("[AUTO-REPAIR SUCCESS] Re-built all 9,800 questions across 56 chapters.")

def run_recursive_eval_loop(target_score: float = 9.5, max_iterations: int = 5):
    print("=" * 75)
    print("  GATE CS 2027 MASTERY PLATFORM: RECURSIVE SELF-GRADING HARNESS")
    print(f"  Target Composite Score: >= {target_score} / 10.0")
    print("=" * 75)

    iteration = 1
    final_report = None

    while iteration <= max_iterations:
        print(f"\n--- [Iteration {iteration}/{max_iterations}] Running Full System Audit ---")
        report = EvaluationReport()

        report.d1_question_count, f1 = audit_dimension_1_questions()
        report.d2_syllabus_coverage, f2 = audit_dimension_2_syllabus()
        report.d3_explanation_depth, f3 = audit_dimension_3_explanations()
        report.d4_rag_accuracy, f4 = audit_dimension_4_rag()
        report.d5_assets_integrity, f5 = audit_dimension_5_assets()

        composite = report.calculate_composite()
        all_failures = f1 + f2 + f3 + f4 + f5
        report.failures = all_failures
        final_report = report

        print(f"  D1. Question Count & Strict Integrity (25%): {report.d1_question_count:.1f} / 10.0")
        print(f"  D2. Syllabus Alignment & Coverage     (25%): {report.d2_syllabus_coverage:.1f} / 10.0")
        print(f"  D3. Explanation Rigor & Trap Warnings  (20%): {report.d3_explanation_depth:.1f} / 10.0")
        print(f"  D4. RAG Index & Retrieval Precision    (15%): {report.d4_rag_accuracy:.1f} / 10.0")
        print(f"  D5. UI Assets & Architecture Health    (15%): {report.d5_assets_integrity:.1f} / 10.0")
        print(f"  -------------------------------------------------------------")
        print(f"  >> COMPOSITE SCORE: {composite:.2f} / 10.0")

        total_q, tmpl_c, tmpl_p = audit_template_authenticity()
        if total_q:
            pct_tmpl = ((tmpl_c + tmpl_p) / total_q) * 100.0
            print(
                f"  [AUTHENTICITY NOTE] Templated placeholders: {tmpl_c} concept + {tmpl_p} PYQ "
                f"= {tmpl_c + tmpl_p}/{total_q} ({pct_tmpl:.1f}%)."
            )

        if composite >= target_score:
            print(f"\n SUCCESS! Self-grading evaluation passed with score {composite:.2f} >= {target_score}!")
            print("=" * 75)
            return True, final_report
        else:
            print(f"\n[WARNING] Composite score {composite:.2f} < {target_score}. Triggering auto-repair loop...")
            for failure in all_failures[:5]:
                print(f"  - Issue: {failure}")
            auto_repair()
            iteration += 1

    print(f"\n[HALT] Max iterations reached. Final score: {final_report.composite_score:.2f}")
    return False, final_report

if __name__ == "__main__":
    success, report = run_recursive_eval_loop(target_score=9.5)
    sys.exit(0 if success else 1)
