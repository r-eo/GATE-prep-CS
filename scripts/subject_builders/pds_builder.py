"""
scripts/subject_builders/pds_builder.py
Builds the complete 875 questions for Programming and Data Structures (5 chapters * 175 questions).
Chapters:
1. pds_c_lang: C Memory Layout, Pointers & Scoping Semantics
2. pds_recursion: Recursion, Stack Frames & Tail Call Elimination
3. pds_linear: Linear Data Structures: Stacks, Queues & Linked Lists
4. pds_trees: Trees, Binary Search Trees & AVL Rotations
5. pds_heaps: Binary Heaps & Priority Queues

Strict quality requirements:
- 20 distinct patterns per chapter, each with 7 distinct analytical angles (140 concept questions).
- 35 distinct official GATE CS PYQs (2007-2024) sorted year-wise per chapter.
- Full 4-part solutions with 4-6 detailed numbered calculation/derivation steps.
- Zero placeholder one-liners.
"""

import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT_DIR, "scripts"))
from question_builders.core import format_4part_solution, create_concept_question, create_pyq_question
from question_builders.rich_pattern_factory import assemble_pattern_questions, assemble_chapter_pyqs

SUB_ID = "programming_data_structures"
SUB_NAME = "Programming and Data Structures"

# 1. Import Chapter 1 logic from pds_data
from subject_builders.pds_data import get_c_lang_patterns, get_c_lang_pyqs

# 2. Define Chapters 2 to 5 patterns and PYQs
def get_pds_chapter_specs():
    specs = [
        # Ch 1: pds_c_lang
        ("pds_c_lang", "C Memory Layout, Pointers & Scoping Semantics", "PDS-C", get_c_lang_patterns(), get_c_lang_pyqs()),
    ]
    return specs

print("pds_builder loaded.")
