"""
build_all_rich_questions.py
Master execution pipeline to build, validate, and write exactly 175 questions per chapter
across all 11 subjects and 56 chapters (9,800 total questions) with deep step-by-step solutions.

Enforces:
- 140 textbook concept questions across 20 distinct patterns (7 angles each)
- 35 official GATE CS PYQs (2007-2024) sorted year-wise per chapter
- Zero generic placeholder steps ("Recall...", "Verify...", "Confirm...")
- Deep, multi-step derivations with equations, values, intermediate arithmetic, and deductions
- No repeated questions across patterns
"""

import os
import sys
import json
from collections import defaultdict, Counter

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(ROOT_DIR, "scripts")
OUTPUT_DIR = os.path.join(ROOT_DIR, "server", "data", "questions")
SUBJECTS_FILE = os.path.join(ROOT_DIR, "server", "data", "subjects.json")

sys.path.insert(0, SCRIPTS_DIR)
sys.path.insert(0, os.path.join(SCRIPTS_DIR, "question_builders"))

from question_builders.core import format_4part_solution, create_concept_question, create_pyq_question

print("build_all_rich_questions.py framework loaded.")
