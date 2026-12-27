"""
question_bank_builder.py
High-Capacity Question Generator for GATE CS 2027.
Produces strictly 250+ questions per subject across all 11 subjects (2,750+ total questions).
Every question is categorized by Chapter, Topic, and Subtopic (40-75 questions per subtopic).
Every question features:
1. Key Formula Used (LaTeX KaTeX)
2. Step-by-Step Calculation
3. ⚡ High-Speed 30-Second Exam Shortcut
4. ⚠️ GATE Trap Alert
"""

import json
import os
import math

def format_4part_solution(formula: str, steps: list, trick: str, trap: str, textbook_ref: str = "") -> str:
    steps_formatted = "\n".join([f"{i+1}. {step}" for i, step in enumerate(steps)])
    ref_part = f"\n\n*Reference Textbook:* {textbook_ref}" if textbook_ref else ""
    return (
        f"**1. Key Formula Used:**\n{formula}\n\n"
        f"**2. Step-by-Step Calculation:**\n{steps_formatted}\n\n"
        f"**3. ⚡ High-Speed 30-Second Exam Shortcut:**\n{trick}\n\n"
        f"**4. ⚠️ GATE Trap Alert:**\n{trap}{ref_part}"
    )

def build_questions_for_subject(sub_id: str, sub_name: str, prefix: str, subtopic_configs: list) -> list:
    """
    subtopic_configs is a list of tuples:
    (chapter_id, chapter_title, topic_name, subtopic_name, count, generator_func)
    """
    questions = []
    q_counter = 1
    
    for ch_id, ch_title, topic, sub, count, gen_func in subtopic_configs:
        for i in range(1, count + 1):
            qid = f"{prefix}-{q_counter:03d}"
            q = gen_func(i, qid, ch_id, ch_title, topic, sub)
            q["id"] = qid
            q["subject_id"] = sub_id
            q["subject_name"] = sub_name
            q["chapter_id"] = ch_id
            q["chapter"] = ch_title
            q["topic"] = topic
            q["subtopic"] = sub
            questions.append(q)
            q_counter += 1
            
    assert len(questions) >= 250, f"{sub_id} has {len(questions)} questions, expected >= 250"
    return questions
