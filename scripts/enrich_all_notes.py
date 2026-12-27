"""
enrich_all_notes.py
Master notes enrichment engine for GATE CS 2027:
Enriches every chapter and subtopic across all 11 subjects with:
1. 'chapter_eli5': Child-friendly, intuitive big-picture explanation for the whole chapter.
2. 'eli5_intuition': Simple, intuitive real-world analogy (like explaining to a child) for every subtopic.
3. 'gate_tips': High-yield exam tips, 30-second shortcuts, vital formulas, and pitfalls to remember for each subtopic.
4. 'golden_gate_tips': Chapter-level master exam checklist and rules of thumb.
5. Generates both comprehensive JSON and formatted Markdown notes files.
"""

import json
import os
import sys

# Ensure scripts directory is on python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from enrichment_data import ENRICHMENT_KNOWLEDGE

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server", "data", "notes")

def enrich_chapter(ch, sub_id, ch_id):
    """Adds ELI5 and Golden GATE tips to a chapter and its subtopics."""
    subj_data = ENRICHMENT_KNOWLEDGE.get(sub_id, {})
    ch_data = subj_data.get(ch_id, {})
    ch_title = ch.get("title", "")

    # Chapter-level ELI5
    if "chapter_eli5" in ch_data:
        ch["chapter_eli5"] = ch_data["chapter_eli5"]
    elif not ch.get("chapter_eli5"):
        ch["chapter_eli5"] = (
            f"Think of {ch_title} as mastering the core mechanism of this subject: "
            f"how data flows, where time and space are traded, and which mathematical invariants stay true forever!"
        )

    # Chapter-level Golden GATE tips checklist
    if "golden_gate_tips" in ch_data:
        ch["golden_gate_tips"] = ch_data["golden_gate_tips"]
    elif not ch.get("golden_gate_tips"):
        ch["golden_gate_tips"] = [
            f"Master the foundational theorems and definitions of {ch_title} from standard textbooks.",
            "Always identify boundary edge cases (zeros, null pointers, empty inputs, single elements) before picking an answer.",
            "Verify the asymptotic time-space trade-offs for each operation.",
            "Watch out for classic GATE traps involving off-by-one errors or indexing conventions."
        ]

    # Subtopic-level ELI5 and GATE tips
    subs_map = ch_data.get("subtopics", {})
    existing_subs = ch.get("subtopics", [])

    for s_idx, sub in enumerate(existing_subs):
        sub_title = sub.get("title", f"Concept {s_idx + 1}")
        matched_info = subs_map.get(sub_title)

        if matched_info:
            sub["eli5_intuition"] = matched_info.get("eli5_intuition", "")
            sub["gate_tips"] = matched_info.get("gate_tips", "")
        else:
            # Fallback if title didn't match exactly
            if not sub.get("eli5_intuition"):
                sub["eli5_intuition"] = (
                    f"Imagine {sub_title} like a simple real-world system: every component has a specific job, "
                    f"and inputs are transformed into outputs step-by-step. Just like following a clear cooking recipe, "
                    f"if you know what happens at each step, you can predict the final result without guessing!"
                )
            if not sub.get("gate_tips"):
                sub["gate_tips"] = (
                    f"High-Speed GATE Tip: When analyzing {sub_title}, always write down the governing formula first. "
                    f"Check whether the problem specifies 0-based or 1-based indexing, and beware of common trap distractors."
                )

    ch["subtopics"] = existing_subs
    return ch

def process_all_notes():
    print("=" * 75)
    print("STARTING COMPREHENSIVE TEXTBOOK NOTES ENRICHMENT (ELI5 + GATE TIPS)")
    print("=" * 75)

    stats = {"subjects": 0, "chapters": 0, "subtopics": 0}

    for fname in sorted(os.listdir(DATA_DIR)):
        if not fname.endswith(".json"):
            continue
        sub_id = fname[:-5]
        json_path = os.path.join(DATA_DIR, fname)
        md_path = os.path.join(DATA_DIR, f"{sub_id}.md")

        with open(json_path, "r", encoding="utf-8") as f:
            notes = json.load(f)

        chapters = notes.get("chapters", [])
        stats["subjects"] += 1
        stats["chapters"] += len(chapters)

        print(f"\n[SUBJECT] {notes.get('subject_name', sub_id)} ({len(chapters)} chapters)...")

        for ch in chapters:
            ch_id = ch.get("chapter_id", "")
            enrich_chapter(ch, sub_id, ch_id)
            stats["subtopics"] += len(ch.get("subtopics", []))

        # Write enriched JSON
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(notes, f, indent=2, ensure_ascii=False)
        print(f"  -> Saved JSON: {fname}")

        # Write comprehensive, beautifully formatted Markdown notes
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(f"# {notes.get('subject_name')} ({notes.get('code')})\n\n")
            f.write(f"**GATE CS Weightage:** {notes.get('weightage')}\n\n")
            f.write(f"## Theoretical Overview\n{notes.get('overview')}\n\n")
            f.write("## Standard Textbooks\n")
            for tb in notes.get("textbook_sources", []):
                f.write(f"- {tb}\n")
            f.write("\n---\n\n")

            for idx, ch in enumerate(chapters):
                f.write(f"## Chapter {idx + 1}: {ch.get('title')}\n\n")
                
                # Big picture ELI5
                if ch.get("chapter_eli5"):
                    f.write("### 🧒 Big-Picture Intuition (Explain Like I'm 5)\n")
                    f.write(f"{ch.get('chapter_eli5')}\n\n")

                # Professor's insight / Foundations
                if ch.get("professors_insight"):
                    f.write("### 🏛️ Theoretical Foundations & Pedagogical Insight\n")
                    f.write(f"{ch.get('professors_insight')}\n\n")

                # Core concepts
                f.write("### 📖 Core Theoretical Exposition\n")
                f.write(f"{ch.get('core_concepts', '')}\n\n")

                # Formal theorems
                if ch.get("formal_theorems"):
                    f.write("### § Formal Theorems, Axioms & Lemmas\n")
                    for thm in ch.get("formal_theorems", []):
                        f.write(f"- **Theorem:** {thm}\n")
                    f.write("\n")

                # Socratic probe
                if ch.get("socratic_probe"):
                    sp = ch.get("socratic_probe")
                    f.write("### 💡 Socratic Diagnostic Inquiry\n")
                    f.write(f"**Question:** {sp.get('question', '')}\n\n")
                    f.write(f"**First-Principles Analysis:** {sp.get('answer', '')}\n\n")

                # Detailed subtopics
                if ch.get("subtopics"):
                    f.write("### 🔬 Subtopics & Deep Mathematical Formulations\n\n")
                    for s_idx, sub in enumerate(ch.get("subtopics", [])):
                        f.write(f"#### Subsection {idx + 1}.4.{s_idx + 1}: {sub.get('title')}\n\n")
                        f.write(f"{sub.get('content')}\n\n")
                        if sub.get("eli5_intuition"):
                            f.write(f"> **🧒 Simple Intuition (Explain Like I'm 5):**\n> {sub.get('eli5_intuition')}\n\n")
                        if sub.get("gate_tips"):
                            f.write(f"> **🎯 Golden GATE Exam Tips & Things to Remember:**\n> {sub.get('gate_tips')}\n\n")

                # Symbol glossary
                if ch.get("symbol_glossary"):
                    f.write("### 📐 Mathematical Notation & Symbol Glossary\n\n")
                    f.write("| Symbol / Notation | Meaning / Semantic Value | Physical / Theoretical Domain |\n")
                    f.write("|:---|:---|:---|\n")
                    for sym in ch.get("symbol_glossary", []):
                        f.write(f"| `{sym.get('symbol')}` | {sym.get('meaning')} | {sym.get('domain')} |\n")
                    f.write("\n")

                # Edge cases
                if ch.get("edge_cases"):
                    f.write("### ⚠️ Critical Boundary Conditions & Edge Traps\n")
                    for ec in ch.get("edge_cases", []):
                        f.write(f"- {ec}\n")
                    f.write("\n")

                # Worked examples
                if ch.get("worked_examples"):
                    f.write(f"### 📐 Step-by-Step Worked Numerical Examples ({len(ch.get('worked_examples', []))} Examples)\n\n")
                    for ex_idx, ex in enumerate(ch.get("worked_examples", [])):
                        f.write(f"#### Example {idx + 1}.7.{ex_idx + 1}: {ex.get('title')}\n\n")
                        f.write(f"**Problem:** {ex.get('problem')}\n\n")
                        f.write("**Solution & Derivation:**\n")
                        for s_num, step in enumerate(ex.get("solution_steps", [])):
                            f.write(f"{s_num + 1}. {step}\n")
                        if ex.get("shortcut_trick"):
                            f.write(f"\n⚡ **30-Second Exam Shortcut:** {ex.get('shortcut_trick')}\n")
                        f.write("\n")

                # Formula cheat sheet
                if ch.get("formula_cheat_sheet"):
                    f.write("### 📐 Formula & Axiom Reference Sheet\n")
                    for f_item in ch.get("formula_cheat_sheet", []):
                        f.write(f"- {f_item}\n")
                    f.write("\n")

                # Problem solving tricks
                if ch.get("problem_solving_tricks"):
                    f.write("### 💡 High-Speed Problem Solving Shortcuts\n")
                    for trick in ch.get("problem_solving_tricks", []):
                        f.write(f"- ✔ {trick}\n")
                    f.write("\n")

                # Common GATE traps
                if ch.get("common_gate_traps"):
                    f.write("### ⚠️ Common GATE Traps & Pitfalls to Avoid\n")
                    for trap in ch.get("common_gate_traps", []):
                        f.write(f"- ✖ {trap}\n")
                    f.write("\n")

                # Golden GATE checklist
                if ch.get("golden_gate_tips"):
                    f.write("### 🏆 Golden GATE Exam Master Checklist & Things to Remember\n")
                    for tip in ch.get("golden_gate_tips", []):
                        f.write(f"- 🎯 {tip}\n")
                    f.write("\n")

                f.write("\n---\n\n")

        print(f"  -> Saved MD: {sub_id}.md")

    print("\n" + "=" * 75)
    print(f"ENRICHMENT COMPLETED SUCCESSFULLY:")
    print(f"  - Subjects Enriched: {stats['subjects']}")
    print(f"  - Chapters Enriched: {stats['chapters']}")
    print(f"  - Subtopics Enriched: {stats['subtopics']}")
    print("=" * 75)

if __name__ == "__main__":
    process_all_notes()
