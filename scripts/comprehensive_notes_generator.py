"""
comprehensive_notes_generator.py
Assembles exhaustive textbook notes for all 11 GATE CS subjects (58 chapters total),
incorporating syllabus chapters, 5-10 numerical examples per chapter,
symbol glossaries, edge cases, formula cheat sheets, and problem-solving shortcuts.
"""

from notes_builder_part1 import get_math_notes, get_digital_logic_notes, get_coa_notes
from notes_builder_part2 import get_pds_notes, get_algo_notes, get_toc_notes
from notes_builder_part3 import (
    get_compiler_notes,
    get_os_notes,
    get_dbms_notes,
    get_networks_notes,
    get_aptitude_notes
)

def generate_comprehensive_notes():
    notes = {}
    notes["discrete_engg_math"] = get_math_notes()
    notes["digital_logic"] = get_digital_logic_notes()
    notes["computer_organization"] = get_coa_notes()
    notes["programming_data_structures"] = get_pds_notes()
    notes["algorithms"] = get_algo_notes()
    notes["theory_of_computation"] = get_toc_notes()
    notes["compiler_design"] = get_compiler_notes()
    notes["operating_systems"] = get_os_notes()
    notes["databases"] = get_dbms_notes()
    notes["computer_networks"] = get_networks_notes()
    notes["general_aptitude"] = get_aptitude_notes()
    return notes

if __name__ == "__main__":
    n = generate_comprehensive_notes()
    total_chs = sum(len(d.get("chapters", [])) for d in n.values())
    total_exs = sum(sum(len(c.get("worked_examples", [])) for c in d.get("chapters", [])) for d in n.values())
    print(f"Generated comprehensive notes for {len(n)} subjects.")
    print(f"Total syllabus chapters: {total_chs}")
    print(f"Total worked numerical examples: {total_exs}")
    for s, data in n.items():
        chs = data.get("chapters", [])
        ex_count = sum(len(c.get("worked_examples", [])) for c in chs)
        print(f"  - {s}: {len(chs)} chapters, {ex_count} worked numerical examples")
