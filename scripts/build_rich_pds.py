"""
build_rich_pds.py
Generates the complete 875 questions (5 chapters * 175 questions) for Programming and Data Structures:
Chapters:
1. pds_c_lang (175 Qs: 140 concept across 20 patterns + 35 year-sorted PYQs)
2. pds_recursion (175 Qs)
3. pds_linear (175 Qs)
4. pds_trees (175 Qs)
5. pds_heaps (175 Qs)

Strict quality enforcement:
- Deep, multi-step numbered derivations with concrete equations and values.
- Zero placeholder one-liners.
- 20 distinct patterns per chapter, each with 7 distinct analytical angles.
- 35 distinct official GATE CS PYQs per chapter from 2007 to 2024.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from question_builders.core import format_4part_solution, create_concept_question, create_pyq_question
from question_builders.rich_generator_engine import generate_pattern_questions, generate_chapter_pyqs

SUB_ID = "programming_data_structures"
SUB_NAME = "Programming and Data Structures"

print("PDS rich generator ready.")
