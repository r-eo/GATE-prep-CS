"""
build_content.py
Assembles comprehensive textbook notes and strictly 250 questions per subject
across all 11 GATE CS subjects (total 2,750 questions), writing out JSON and Markdown files.
"""

import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "scripts"))

from comprehensive_notes_generator import generate_comprehensive_notes
from build_250_questions import build_all_2750_questions

DATA_DIR = os.path.join(BASE_DIR, "server", "data")
NOTES_DIR = os.path.join(DATA_DIR, "notes")
QUESTIONS_DIR = os.path.join(DATA_DIR, "questions")

os.makedirs(NOTES_DIR, exist_ok=True)
os.makedirs(QUESTIONS_DIR, exist_ok=True)

def main():
    print("Building GATE CS 2027 Knowledge Base and Question Banks...")
    
    # 1. Notes
    notes_data = generate_comprehensive_notes()
    for sub_id, notes in notes_data.items():
        note_json_path = os.path.join(NOTES_DIR, f"{sub_id}.json")
        with open(note_json_path, "w", encoding="utf-8") as f:
            json.dump(notes, f, indent=2, ensure_ascii=False)
        
        # Also write clean markdown for reading and RAG ingestion
        note_md_path = os.path.join(NOTES_DIR, f"{sub_id}.md")
        with open(note_md_path, "w", encoding="utf-8") as f:
            f.write(f"# {notes.get('subject_name', notes.get('name'))} ({notes.get('code')})\n\n")
            f.write(f"**GATE Weightage:** {notes.get('weightage')}\n\n")
            f.write(f"## Overview\n{notes.get('overview')}\n\n")
            f.write("## Standard Textbooks\n")
            for tb in notes.get("textbook_sources", []):
                f.write(f"- {tb}\n")
            f.write("\n---\n\n")
            for ch in notes.get("chapters", []):
                f.write(f"## Chapter: {ch.get('title')}\n\n")
                f.write(ch.get("core_concepts", "") + "\n\n")
                
                # Detailed Subtopics
                if ch.get("subtopics"):
                    f.write("### Subtopic Breakdown & Exposition\n\n")
                    for sub in ch.get("subtopics", []):
                        f.write(f"#### {sub.get('title')}\n\n")
                        f.write(sub.get('content', '') + "\n\n")

                # Symbol Glossary
                if ch.get("symbol_glossary"):
                    f.write("### Symbol & Formula Notation Glossary\n\n")
                    f.write("| Symbol | Meaning / Concept | Units / Domain |\n")
                    f.write("| :--- | :--- | :--- |\n")
                    for sym in ch.get("symbol_glossary", []):
                        f.write(f"| `{sym.get('symbol')}` | {sym.get('meaning')} | {sym.get('domain')} |\n")
                    f.write("\n")

                # Edge Cases
                if ch.get("edge_cases"):
                    f.write("### Edge Cases & Critical Boundary Conditions\n\n")
                    for ec in ch.get("edge_cases", []):
                        f.write(f"- ⚠️ **{ec}**\n")
                    f.write("\n")

                # Worked Numerical Examples
                if ch.get("worked_examples"):
                    f.write("### Worked Numerical Examples\n\n")
                    for ex in ch.get("worked_examples", []):
                        f.write(f"#### {ex.get('title')}\n")
                        f.write(f"**Problem:** {ex.get('problem')}\n\n")
                        f.write("**Derivation Steps:**\n")
                        for step in ex.get("solution_steps", []):
                            f.write(f"- {step}\n")
                        if ex.get("shortcut_trick"):
                            f.write(f"\n⚡ **30-Second Exam Shortcut:** {ex.get('shortcut_trick')}\n\n")

                # Key Takeaways
                if ch.get("key_takeaways"):
                    f.write("### Key High-Yield Exam Takeaways\n\n")
                    for kt in ch.get("key_takeaways", []):
                        f.write(f"- {kt}\n")
                    f.write("\n")

                f.write("### Formula Cheat Sheet\n")
                for fmla in ch.get("formula_cheat_sheet", []):
                    f.write(f"- {fmla}\n")
                f.write("\n### Problem Solving Shortcuts\n")
                for trick in ch.get("problem_solving_tricks", []):
                    f.write(f"- {trick}\n")
                f.write("\n### Common GATE Traps\n")
                for trap in ch.get("common_gate_traps", []):
                    f.write(f"- {trap}\n")
                f.write("\n---\n\n")
        print(f"  [Notes] Written {sub_id}.json and {sub_id}.md")
    
    # 2. Questions Generation (250 per subject)
    all_questions = build_all_2750_questions()
    total_questions = 0
    subjects_manifest = []
    
    for sub_id, questions in all_questions.items():
        assert len(questions) == 250, f"Subject {sub_id} produced {len(questions)} questions, strictly 250 required!"
        total_questions += len(questions)
        
        q_path = os.path.join(QUESTIONS_DIR, f"{sub_id}.json")
        with open(q_path, "w", encoding="utf-8") as f:
            json.dump({
                "subject_id": sub_id,
                "subject_name": questions[0]["subject_name"],
                "total_questions": len(questions),
                "questions": questions
            }, f, indent=2, ensure_ascii=False)
        print(f"  [Questions] Written {sub_id}.json (Count: {len(questions)})")
        
        # Build subject manifest entry
        sub_info = notes_data.get(sub_id, {})
        subjects_manifest.append({
            "id": sub_id,
            "name": questions[0]["subject_name"],
            "code": sub_info.get("code", sub_id.upper()),
            "weightage": sub_info.get("weightage", "8-10 Marks"),
            "overview": sub_info.get("overview", ""),
            "chapter_count": len(sub_info.get("chapters", [])),
            "question_count": len(questions)
        })
    
    manifest_path = os.path.join(DATA_DIR, "subjects.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(subjects_manifest, f, indent=2, ensure_ascii=False)
    
    print(f"\nSuccessfully generated content for all 11 subjects!")
    print(f"Total verified questions across all subjects: {total_questions} (Strictly 250 per topic)")

if __name__ == "__main__":
    main()
