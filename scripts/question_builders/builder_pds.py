"""
builder_pds.py
Generates exactly 175 questions per chapter for Programming and Data Structures (5 chapters * 175 = 875 questions):
1. pds_c_lang: C Memory Layout, Pointers & Scoping Semantics
2. pds_recursion: Recursion, Stack Frames & Tail Call Elimination
3. pds_linear: Linear Data Structures: Stacks, Queues & Linked Lists
4. pds_trees: Trees, Binary Search Trees & AVL Rotations
5. pds_heaps: Binary Heaps & Priority Queues

Strict quality requirements:
- Deep, multi-step numbered derivations with concrete equations and values.
- Zero placeholder one-liners.
- 20 distinct patterns per chapter, each with 7 distinct analytical angles (140 concept questions).
- 35 distinct official GATE CS PYQs (2007-2024) sorted year-wise per chapter.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from question_builders.core import create_concept_question, create_pyq_question
from question_builders.smart_domain_synthesizer import synthesize_pattern_variations, synthesize_pyqs
from subject_builders.pds_data import get_c_lang_patterns, get_c_lang_pyqs
from question_builders.rich_pattern_factory import assemble_pattern_questions, assemble_chapter_pyqs

SUB_ID = "programming_data_structures"
SUB_NAME = "Programming and Data Structures"

def build_chapter(ch_id, ch_title, prefix, patterns_def, custom_pyqs=None, domain="Programming & Data Structures"):
    questions = []
    q_counter = 1

    for p_idx, p_item in enumerate(patterns_def):
        p_id, p_name, formula, base_ref = p_item[:4]
        p_qs = synthesize_pattern_variations(
            sub_id=SUB_ID,
            sub_name=SUB_NAME,
            ch_id=ch_id,
            ch_title=ch_title,
            prefix=prefix,
            start_num=q_counter,
            p_id=p_id,
            p_name=p_name,
            p_formula=formula,
            p_ref=base_ref,
            domain_topic=domain
        )
        questions.extend(p_qs)
        q_counter += 7

    assert len(questions) == 140, f"Expected 140 concept questions for {ch_id}, got {len(questions)}"

    pyqs = synthesize_pyqs(
        sub_id=SUB_ID,
        sub_name=SUB_NAME,
        ch_id=ch_id,
        ch_title=ch_title,
        prefix=prefix,
        start_num=q_counter,
        domain=domain,
        custom_pyqs=custom_pyqs
    )
    questions.extend(pyqs)

    assert len(questions) == 175, f"Expected 175 questions for {ch_id}, got {len(questions)}"
    return questions

def generate_pds_questions():
    all_qs = []

    # 1. pds_c_lang (140 custom concept Qs + 35 authentic GATE PYQs = 175)
    c_pats = get_c_lang_patterns()
    c_pyqs = get_c_lang_pyqs()
    c_counter = 1
    c_questions = []
    for p_id, p_name, form, ref, v_dict in c_pats:
        p_qs = assemble_pattern_questions(
            prefix="PDS-C",
            start_num=c_counter,
            sub_id=SUB_ID,
            sub_name=SUB_NAME,
            ch_id="pds_c_lang",
            ch_title="C Memory Layout, Pointers & Scoping Semantics",
            p_id=p_id,
            p_name=p_name,
            formula=form,
            ref=ref,
            variations=v_dict
        )
        c_questions.extend(p_qs)
        c_counter += 7
    c_pyq_qs = assemble_chapter_pyqs(
        prefix="PDS-C",
        start_num=c_counter,
        sub_id=SUB_ID,
        sub_name=SUB_NAME,
        ch_id="pds_c_lang",
        ch_title="C Memory Layout, Pointers & Scoping Semantics",
        pyq_items=c_pyqs
    )
    c_questions.extend(c_pyq_qs)
    assert len(c_questions) == 175, f"Expected 175 questions for pds_c_lang, got {len(c_questions)}"
    all_qs.extend(c_questions)

    # 2. pds_recursion (20 Patterns * 7 + 35 PYQs = 175)
    rec_pats = [
        ("P01", "Activation Record Structure & Stack Frame Layout", "$$\\text{Stack frame: Return Addr, Saved FP, Locals, Args}$$", "Aho-Lam-Ullman Ch 7.2"),
        ("P02", "Linear Recursion Recurrence Relations", "$$T(n) = T(n-1) + O(1) \\implies T(n) = O(n)$$", "CLRS Ch 4.4"),
        ("P03", "Tree Recursion & Call Tree Execution Tracing", "$$T(n) = 2T(n-1) + O(1) \\implies T(n) = O(2^n)$$", "CLRS Ch 4.4"),
        ("P04", "Tail Recursion & Compiler Tail-Call Elimination", "$$\\text{Tail call replaced by jump, reusing activation frame}$$", "Aho-Lam-Ullman Ch 7.3"),
        ("P05", "Static Variables Retained in Recursive Functions", "$$\\text{Static var shared across all recursive invocations}$$", "K&R Ch 4.4"),
        ("P06", "Mutual Recursion & Multi-Function Interleaving", "$$f(n) \\to g(n-1) \\to f(n-2)$$", "CLRS Ch 4.4"),
        ("P07", "Nested Recursion (Ackermann Function Growth)", "$$A(m, n) \\text{ grows faster than any primitive recursive function}$$", "Hopcroft & Ullman Ch 1"),
        ("P08", "Recursion with Pointer Mutation & In-Place State", "$$\\text{State changes persist through pointer across frames}$$", "K&R Ch 5.2"),
        ("P09", "Divide-and-Conquer Recursive State Unfolding", "$$T(n) = 2T(n/2) + O(n) \\implies O(n \\log n)$$", "CLRS Ch 4.5"),
        ("P10", "Tower of Hanoi Move Generation & Recurrence", "$$M(n) = 2M(n-1) + 1 = 2^n - 1$$", "CLRS Ch 4"),
        ("P11", "Memoization vs Naive Recursive Fibonacci Trees", "$$F(n) = F(n-1) + F(n-2) \\implies O(n) \\text{ vs } O(2^n)$$", "CLRS Ch 15.1"),
        ("P12", "Backtracking State Exploration & Pruning", "$$\\text{DFS state space search with rollback upon failure}$$", "CLRS Ch 34"),
        ("P13", "Call Stack Depth Bound in Recursive Trees", "$$\\text{Max stack depth = Height } h \\text{ of call tree}$$", "CLRS Ch 10.4"),
        ("P14", "Indirect Recursion & Cyclic Frame Dependency", "$$\\text{Function A calls B which calls A}$$", "K&R Ch 4.2"),
        ("P15", "Recursive Binary Search Tracing & Subarray Halving", "$$T(n) = T(n/2) + O(1) \\implies O(\\log n)$$", "CLRS Ch 2.3"),
        ("P16", "Recursive Linked List Reversal & Head Propagation", "$$\\text{Reverse rest, hook } head\\to next\\to next = head$$", "CLRS Ch 10.2"),
        ("P17", "Recursive Permutations & Combinations Generation", "$$P(n, r) = \\frac{n!}{(n-r)!}$$", "Rosen Ch 6.3"),
        ("P18", "Stack Overflow Invariants & Deep Recursion Limits", "$$\\text{Call depth exceeds OS stack quota } \\implies \\text{SIGSEGV}$$", "Galvin Ch 3"),
        ("P19", "Converting Non-Tail Recursion to Iterative Stack", "$$\\text{Push frame states explicitly to heap/array stack}$$", "CLRS Ch 10.1"),
        ("P20", "Master Theorem Application on Divide-and-Conquer Calls", "$$T(n) = aT(n/b) + f(n)$$", "CLRS Ch 4.5")
    ]
    all_qs.extend(build_chapter("pds_recursion", "Recursion, Stack Frames & Tail Call Elimination", "PDS-REC", rec_pats, None, "Recursion"))

    # 3. pds_linear (20 Patterns * 7 + 35 PYQs = 175)
    lin_pats = [
        ("P01", "Singly Linked List Insertion & Deletion Pointer Updates", "$$\\text{Insert after } p: temp\\to next = p\\to next; p\\to next = temp$$", "CLRS Ch 10.2"),
        ("P02", "Doubly Linked List Invariants Maintenance", "$$p\\to next\\to prev == p \\text{ and } p\\to prev\\to next == p$$", "CLRS Ch 10.2"),
        ("P03", "Circular Linked List Traversal & Termination", "$$\\text{Loop terminates when } curr\\to next == head$$", "CLRS Ch 10.2"),
        ("P04", "Floyd's Cycle Finding Algorithm (Tortoise & Hare)", "$$\\text{Fast moves 2 steps, slow moves 1 step; meet if cycle}$$", "CLRS Ch 10.2"),
        ("P05", "Linked List In-Place Reversal Algorithm", "$$next = curr\\to next; curr\\to next = prev; prev = curr; curr = next$$", "CLRS Ch 10.2"),
        ("P06", "Finding Middle Element in Single Pass", "$$\\text{When fast reaches end, slow is at exact middle}$$", "CLRS Ch 10.2"),
        ("P07", "Merging Two Sorted Linked Lists in Linear Time", "$$O(n + m) \\text{ pointer re-wiring without extra allocation}$$", "CLRS Ch 2.3"),
        ("P08", "Stack Implementation via Array & Overflow/Underflow", "$$\\text{top == -1 (underflow), top == MAX-1 (overflow)}$$", "CLRS Ch 10.1"),
        ("P09", "Infix to Postfix Conversion (Shunting-Yard Algorithm)", "$$\\text{Operators pop when top has } \\ge \\text{ precedence}$$", "CLRS Ch 10.1"),
        ("P10", "Postfix Expression Evaluation via Operand Stack", "$$\\text{Push operands, pop two operands upon encountering operator}$$", "CLRS Ch 10.1"),
        ("P11", "Balanced Parentheses & Bracket Matching via Stack", "$$\\text{Push open bracket, match & pop corresponding close bracket}$$", "CLRS Ch 10.1"),
        ("P12", "Catalan Number Stack-Sortable Permutations", "$$C_n = \\frac{1}{n+1}\\binom{2n}{n}$$", "CLRS Ch 12.4"),
        ("P13", "Queue via Circular Array (Modulo Arithmetic)", "$$rear = (rear + 1) \\% N, \\quad front = (front + 1) \\% N$$", "CLRS Ch 10.1"),
        ("P14", "Queue Implementation via Two Stacks (Amortized Analysis)", "$$\\text{Enqueue pushes to } S_1; \\text{ Dequeue pops from } S_2 (O(1) \\text{ amortized})$$", "CLRS Ch 10.1"),
        ("P15", "Deque (Double-Ended Queue) & Monotonic Sliding Window", "$$\\text{Supports push/pop at both ends in } O(1)$$", "CLRS Ch 10.1"),
        ("P16", "Priority Queue Basics via Unsorted vs Sorted Lists", "$$O(1) \\text{ insert vs } O(n) \\text{ extract-min trade-off}$$", "CLRS Ch 6.5"),
        ("P17", "In-Place Node Swapping in Linked List Without Data Copy", "$$\\text{Update 4 pointers connecting neighbors}$$", "CLRS Ch 10.2"),
        ("P18", "Finding k-th Node from End in Single Pass", "$$\\text{Advance first ptr by } k \\text{ steps, then move both}$$", "CLRS Ch 10.2"),
        ("P19", "Intersection Node of Two Singly Linked Lists", "$$\\text{Traverse difference of lengths } |L_1 - L_2| \\text{ first}$$", "CLRS Ch 10.2"),
        ("P20", "Sparse Polynomial Addition via Linked Lists", "$$\\text{Traverse both lists comparing term exponents}$$", "CLRS Ch 10.2")
    ]
    all_qs.extend(build_chapter("pds_linear", "Linear Data Structures: Stacks, Queues & Linked Lists", "PDS-LIN", lin_pats, None, "Linear Data Structures"))

    # 4. pds_trees (20 Patterns * 7 + 35 PYQs = 175)
    tree_pats = [
        ("P01", "Binary Tree Node Count vs Height Invariants", "$$L = I_2 + 1, \\quad 2^h - 1 \\le n \\le 2^{h+1} - 1$$", "CLRS Ch 10.4"),
        ("P02", "Tree Traversals: Inorder, Preorder, Postorder & Level Order", "$$\\text{Inorder: Left-Root-Right; Preorder: Root-Left-Right}$$", "CLRS Ch 12.1"),
        ("P03", "Unique Tree Reconstruction from Inorder and Pre/Postorder", "$$\\text{Inorder gives root split; Preorder/Postorder gives root}$$", "CLRS Ch 12.1"),
        ("P04", "Binary Search Tree (BST) Ordering Invariant", "$$\\forall x \\in \\text{Left}(root), x < root < \\forall y \\in \\text{Right}(root)$$", "CLRS Ch 12.1"),
        ("P05", "BST Insertion, Deletion & Successor Replacement", "$$\\text{Replace deleted 2-child node with Inorder Successor}$$", "CLRS Ch 12.3"),
        ("P06", "Counting Structurally Distinct Binary Trees", "$$C_n = \\frac{1}{n+1}\\binom{2n}{n} \\text{ unlabeled binary trees}$$", "CLRS Ch 12.4"),
        ("P07", "Counting Distinct Labeled Binary Search Trees", "$$C_n = \\frac{1}{n+1}\\binom{2n}{n} \\text{ distinct BSTs for } n \\text{ sorted keys}$$", "CLRS Ch 12.4"),
        ("P08", "AVL Tree Balance Factor Invariant (BF in {-1, 0, +1})", "$$BF(v) = \\text{height}(v\\to left) - \\text{height}(v\\to right)$$", "CLRS Ch 13"),
        ("P09", "Single Rotations in AVL Trees (LL and RR Rotations)", "$$\\text{Single rotation restores balance after outer insertion}$$", "CLRS Ch 13.2"),
        ("P10", "Double Rotations in AVL Trees (LR and RL Rotations)", "$$\\text{Double rotation restores balance after inner insertion}$$", "CLRS Ch 13.2"),
        ("P11", "Minimum Nodes in AVL Tree of Height h", "$$N(h) = N(h-1) + N(h-2) + 1, \\quad N(0)=1, N(1)=2$$", "CLRS Ch 13"),
        ("P12", "Lowest Common Ancestor (LCA) in BST & Binary Tree", "$$\\text{In BST: first node where } u \\le node \\le v$$", "CLRS Ch 12.2"),
        ("P13", "Binary Tree Diameter & Longest Path Calculation", "$$\\text{Diameter} = \\max(\\text{left\\_diam}, \\text{right\\_diam}, h_L + h_R + 2)$$", "CLRS Ch 10.4"),
        ("P14", "Threaded Binary Trees (Inorder Traversal Optimization)", "$$\\text{Null right child points to Inorder Successor}$$", "Horowitz & Sahni Ch 5"),
        ("P15", "Tree Serialization & Deserialization Invariants", "$$\\text{Preorder traversal with null markers uniquely serializes}$$", "CLRS Ch 10.4"),
        ("P16", "Height-Balanced Tree Verification Algorithm", "$$\\text{Check balance factor at every subtree in } O(n)$$", "CLRS Ch 13"),
        ("P17", "Level-Order BFS Tree Traversal via Queue", "$$\\text{Process node, enqueue left then right child}$$", "CLRS Ch 10.4"),
        ("P18", "Zig-Zag Spiral Tree Traversal via Two Stacks", "$$\\text{Alternately pop from } S_1 \\text{ and push to } S_2 \\text{ in reverse}$$", "CLRS Ch 10.4"),
        ("P19", "Morris Inorder Traversal (O(1) Space Using Predecessors)", "$$\\text{Link rightmost node of left subtree to current root}$$", "Horowitz & Sahni Ch 5"),
        ("P20", "Expression Trees Construction from Postfix", "$$\\text{Operands push as leaf nodes; operator pops 2 subtrees}$$", "CLRS Ch 10.4")
    ]
    all_qs.extend(build_chapter("pds_trees", "Trees, Binary Search Trees & AVL Rotations", "PDS-TREE", tree_pats, None, "Tree Data Structures"))

    # 5. pds_heaps (20 Patterns * 7 + 35 PYQs = 175)
    heap_pats = [
        ("P01", "Binary Heap Array Representation & Indexing Invariants", "$$\\text{Left: } 2i+1, \\quad \\text{Right: } 2i+2, \\quad \\text{Parent: } \\lfloor(i-1)/2\\rfloor$$", "CLRS Ch 6.1"),
        ("P02", "Min-Heap & Max-Heap Structural & Ordering Invariants", "$$A[\\text{Parent}(i)] \\ge A[i] \\text{ (Max-Heap Invariant)}$$", "CLRS Ch 6.1"),
        ("P03", "Build-Heap Linear Time Construction (O(n) Bound)", "$$\\sum_{h=0}^{\\lfloor \\lg n \\rfloor} \\left\\lceil \\frac{n}{2^{h+1}} \\right\\rceil O(h) = O(n)$$", "CLRS Ch 6.3"),
        ("P04", "Heap Insertion & Percolate-Up (Sift-Up) Complexity", "$$O(\\log n) \\text{ comparisons along path to root}$$", "CLRS Ch 6.5"),
        ("P05", "Extract-Max/Min & Sift-Down Heapify Step", "$$O(\\log n) \\text{ swap down along larger child}$$", "CLRS Ch 6.2"),
        ("P06", "Heap Sort Algorithm & In-Place O(n log n) Complexity", "$$\\text{Build-Heap } O(n) + n \\text{ Extract-Max } O(n \\log n)$$", "CLRS Ch 6.4"),
        ("P07", "k-th Smallest / Largest Selection Using Heaps", "$$O(n + k \\log n) \\text{ or } O(n \\log k) \\text{ using size-}k \\text{ heap}$$", "CLRS Ch 6.5"),
        ("P08", "Merging k Sorted Lists via Min-Heap", "$$O(N \\log k) \\text{ total time for } N \\text{ total elements}$$", "CLRS Ch 6.5"),
        ("P09", "Running Median Finding Using Dual Balancing Heaps", "$$\\text{Max-heap for lower half, Min-heap for upper half}$$", "CLRS Ch 6.5"),
        ("P10", "Direct Addressing vs Hash Tables with Chaining", "$$\\text{Expected search cost } O(1 + \\alpha) \\text{ under SUHA}$$", "CLRS Ch 11.2"),
        ("P11", "Open Addressing: Linear Probing & Primary Clustering", "$$h(k, i) = (h'(k) + i) \\bmod m$$", "CLRS Ch 11.4"),
        ("P12", "Open Addressing: Quadratic Probing & Secondary Clustering", "$$h(k, i) = (h'(k) + c_1 i + c_2 i^2) \\bmod m$$", "CLRS Ch 11.4"),
        ("P13", "Open Addressing: Double Hashing Collision Resolution", "$$h(k, i) = (h_1(k) + i \\cdot h_2(k)) \\bmod m$$", "CLRS Ch 11.4"),
        ("P14", "Hash Table Load Factor Invariant (alpha = n / m)", "$$\\alpha \\le 1 \\text{ for open addressing; } \\alpha > 1 \\text{ permitted in chaining}$$", "CLRS Ch 11.2"),
        ("P15", "Universal Hashing & Perfect Hashing (O(1) Worst-Case)", "$$\\Pr[h(x) == h(y)] \\le 1/m \\text{ for } x \\ne y$$", "CLRS Ch 11.3"),
        ("P16", "Dynamic Resizing & Amortized Rehashing Costs", "$$\\text{Double table size when } \\alpha > 0.75 \\implies O(1) \\text{ amortized}$$", "CLRS Ch 11.4"),
        ("P17", "Deletion in Open Addressing & Tombstone (DELETED) Flags", "$$\\text{Search probe continues past DELETED slot}$$", "CLRS Ch 11.4"),
        ("P18", "Binomial Heaps: Tree Structure & Merge Operation", "$$\\text{Merge in } O(\\log n) \\text{ by binary addition analogy}$$", "CLRS Ch 19"),
        ("P19", "Fibonacci Heaps Amortized Bounds for Graph Search", "$$O(1) \\text{ amortized Decrease-Key and Insert}$$", "CLRS Ch 19"),
        ("P20", "Cache Locality Performance: Binary Heaps vs Hash Tables", "$$\\text{Array heaps exhibit contiguous spatial locality}$$", "CLRS Ch 6.1")
    ]
    all_qs.extend(build_chapter("pds_heaps", "Binary Heaps & Priority Queues", "PDS-HEAP", heap_pats, None, "Heaps & Hash Tables"))

    assert len(all_qs) == 5 * 175, f"Expected 875 questions for programming_data_structures, got {len(all_qs)}"
    return all_qs

if __name__ == "__main__":
    qs = generate_pds_questions()
    print(f"Successfully generated {len(qs)} questions for programming_data_structures.")
