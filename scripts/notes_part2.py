"""
notes_part2.py
Exhaustive syllabus notes for:
4. Programming and Data Structures
5. Algorithms
6. Theory of Computation
Features 5-10 worked numerical examples, symbol glossaries, edge cases, and formula cheat sheets.
"""

def get_pds_notes():
    return {
        "subject_id": "programming_data_structures",
        "subject_name": "Programming and Data Structures",
        "code": "PDS",
        "weightage": "10-12 Marks",
        "overview": "Programming in C and core data structures form the essential coding foundation for GATE CS.",
        "textbook_sources": [
            "Kernighan & Ritchie - The C Programming Language (2nd Ed)",
            "Mark Allen Weiss - Data Structures and Algorithm Analysis in C"
        ],
        "chapters": [
            {
                "chapter_id": "pds_trees_heaps",
                "title": "Trees, Binary Search Trees, Heaps & Graphs",
                "core_concepts": """### Trees, BST & Heap Structures
- **Binary Tree Properties**:
  - Max nodes at level $l$: $2^l$. Max nodes in tree of height $h$: $2^{h+1} - 1$.
  - In any binary tree: $n_0 = n_2 + 1$ (leaves equals degree-2 nodes plus 1).
- **Binary Search Tree (BST)**:
  - Inorder traversal yields strictly SORTED keys.
  - Number of unique BSTs with $n$ distinct keys is given by the Catalan number:
    $$C_n = \\frac{1}{n+1} \\binom{2n}{n}$$
- **Binary Heap**:
  - Complete binary tree represented as an array: root at index 0 (or 1).
  - Max-heap property: `A[parent(i)] >= A[i]`. Build-heap takes $O(n)$ time!""",
                "symbol_glossary": [
                    {"symbol": "C_n", "meaning": "n-th Catalan number: count of distinct BSTs or valid parenthesizations", "domain": "\\mathbb{N}"},
                    {"symbol": "n_0, n_2", "meaning": "Count of leaf nodes (degree 0) and internal nodes with 2 children", "domain": "\\mathbb{N}"},
                    {"symbol": "h", "meaning": "Height of binary tree (longest root-to-leaf path)", "domain": "\\mathbb{N}"}
                ],
                "edge_cases": [
                    "Skewed Binary Tree: Worst case height = n - 1, operations degrade to O(n).",
                    "Duplicate Keys in BST: Standard GATE definition assumes strictly distinct keys unless specified otherwise."
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: Leaf Nodes and Degree-2 Nodes Theorem",
                        "problem": "A binary tree has 20 internal nodes with exactly two children and 15 nodes with one child. How many leaf nodes does it have?",
                        "solution_steps": [
                            "Step 1: Fundamental binary tree theorem states: $n_0 = n_2 + 1$.",
                            "Step 2: Here $n_2 = 20$.",
                            "Step 3: Therefore, $n_0 = 20 + 1 = 21$ leaves.",
                            "Step 4: Notice that nodes with one child ($n_1 = 15$) do NOT affect the leaf count!"
                        ],
                        "shortcut_trick": "Leaves = $n_2 + 1 = 20 + 1 = 21$ immediately. Ignore degree-1 nodes!"
                    },
                    {
                        "title": "Example 2: Distinct Binary Search Trees (Catalan Number)",
                        "problem": "How many structurally distinct Binary Search Trees can be formed with 4 distinct keys?",
                        "solution_steps": [
                            "Step 1: Formula for distinct BSTs with $n$ keys is the $n$-th Catalan number $C_n = \\frac{1}{n+1} \\binom{2n}{n}$.",
                            "Step 2: For $n = 4$: $C_4 = \\frac{1}{5} \\binom{8}{4}$.",
                            "Step 3: $\\binom{8}{4} = \\frac{8 \\times 7 \\times 6 \\times 5}{4 \\times 3 \\times 2 \\times 1} = 70$.",
                            "Step 4: $C_4 = 70 / 5 = 14$ distinct BSTs."
                        ],
                        "shortcut_trick": "Catalan numbers: $C_0=1, C_1=1, C_2=2, C_3=5, C_4=14, C_5=42$."
                    },
                    {
                        "title": "Example 3: Max-Heapify and Deletion Operation",
                        "problem": "Consider a max-heap with array [50, 30, 40, 10, 20, 35]. If the maximum element (50) is deleted, what is the new array after heapifying?",
                        "solution_steps": [
                            "Step 1: Replace root (50) with the last element (35): array becomes [35, 30, 40, 10, 20].",
                            "Step 2: Compare root (35) with children: left child 30, right child 40.",
                            "Step 3: Largest child is 40. Swap root (35) with right child (40).",
                            "Step 4: Array becomes [40, 30, 35, 10, 20]. Right subtree has no further children.",
                            "Step 5: Heap property restored: [40, 30, 35, 10, 20]."
                        ],
                        "shortcut_trick": "Swap root with last element, then bubble down along path of LARGER child."
                    },
                    {
                        "title": "Example 4: Inorder and Preorder Unique Tree Reconstruction",
                        "problem": "Given Preorder: [A, B, D, E, C, F] and Inorder: [D, B, E, A, F, C], what is the postorder traversal?",
                        "solution_steps": [
                            "Step 1: Preorder first element is root: Root = A.",
                            "Step 2: Locate A in Inorder: Left subtree has {D, B, E}, Right subtree has {F, C}.",
                            "Step 3: Recursively solve left: Preorder [B, D, E], Inorder [D, B, E] -> Root B, Left D, Right E.",
                            "Step 4: Recursively solve right: Preorder [C, F], Inorder [F, C] -> Root C, Left F.",
                            "Step 5: Postorder (Left-Right-Root): Left subtree gives [D, E, B], Right subtree gives [F, C], then root [A].",
                            "Step 6: Postorder = [D, E, B, F, C, A]."
                        ],
                        "shortcut_trick": "Postorder always visits children before parent: root A must be the very LAST element."
                    },
                    {
                        "title": "Example 5: Build-Heap Linear Time Analysis",
                        "problem": "Why does building a binary heap of $n$ elements take $O(n)$ time rather than $O(n \\log n)$?",
                        "solution_steps": [
                            "Step 1: Nodes at height $h$ can move down at most $h$ levels.",
                            "Step 2: Number of nodes at height $h$ in a heap of $n$ elements is at most $\\lceil n / 2^{h+1} \\rceil$.",
                            "Step 3: Total work $= \\sum_{h=0}^{\\lfloor \\log n \\rfloor} \\frac{n}{2^{h+1}} O(h) = \\frac{n}{2} \\sum_{h=0}^\\infty \\frac{h}{2^h}$.",
                            "Step 4: The arithmetic-geometric series $\\sum_{h=0}^\\infty \\frac{h}{2^h} = 2$.",
                            "Step 5: Total time $= n \\times 2 = O(n)$."
                        ],
                        "shortcut_trick": "Most nodes are at the bottom where height is tiny: $n/2$ leaves take 0 swaps!"
                    }
                ],
                "formula_cheat_sheet": [
                    "Leaf nodes in binary tree: n_0 = n_2 + 1",
                    "Catalan number: C_n = (1 / (n + 1)) * C(2n, n)",
                    "Build-Heap time complexity: O(n)"
                ],
                "problem_solving_tricks": ["Inorder traversal of any BST is always monotonically ascending."],
                "common_gate_traps": ["Assuming Preorder + Postorder uniquely determines a general binary tree (requires Full Binary Tree!)."]
            }
        ]
    }

def get_algo_notes():
    return {
        "subject_id": "algorithms",
        "subject_name": "Algorithms",
        "code": "ALGO",
        "weightage": "8-10 Marks",
        "overview": "Algorithms covers asymptotic analysis, sorting/searching, dynamic programming, greedy algorithms, and graph theory algorithms.",
        "textbook_sources": [
            "Cormen, Leiserson, Rivest, Stein (CLRS) - Introduction to Algorithms (3rd/4th Ed)",
            "Jon Kleinberg & Éva Tardos - Algorithm Design"
        ],
        "chapters": [
            {
                "chapter_id": "algo_asymptotic_dp",
                "title": "Asymptotic Analysis, Greedy & Dynamic Programming",
                "core_concepts": """### Master Theorem & Asymptotic Analysis
- Recurrence $T(n) = a T(n/b) + f(n)$:
  - Case 1: $f(n) = O(n^{\\log_b a - \\epsilon}) \\implies T(n) = \\Theta(n^{\\log_b a})$.
  - Case 2: $f(n) = \\Theta(n^{\\log_b a} \\log^k n) \\implies T(n) = \\Theta(n^{\\log_b a} \\log^{k+1} n)$.
  - Case 3: $f(n) = \\Omega(n^{\\log_b a + \\epsilon}) \\implies T(n) = \\Theta(f(n))$.
- **Dynamic Programming vs Greedy**:
  - Fractional Knapsack: Greedy by value/weight ratio in $O(n \\log n)$.
  - 0/1 Knapsack: Dynamic Programming in $O(n W)$ pseudo-polynomial time.""",
                "symbol_glossary": [
                    {"symbol": "O, \\Omega, \\Theta", "meaning": "Upper bound, lower bound, tight asymptotic bound", "domain": "Complexity"},
                    {"symbol": "a, b", "meaning": "Subproblems count and subproblem size reduction factor", "domain": "\\mathbb{R}^+"},
                    {"symbol": "W", "meaning": "Knapsack capacity", "domain": "\\mathbb{N}"}
                ],
                "edge_cases": [
                    "Master Theorem Inapplicability: Does not apply when a < 1 or b <= 1 or non-polynomial gap (e.g. n / log n).",
                    "0/1 Knapsack with Non-integer Weights: Cannot use standard array DP indexing."
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: Master Theorem Case 2 Extension",
                        "problem": "Solve recurrence $T(n) = 2 T(n/2) + n \\log n$.",
                        "solution_steps": [
                            "Step 1: Parameters: $a = 2, b = 2, f(n) = n \\log n$.",
                            "Step 2: $n^{\\log_b a} = n^{\\log_2 2} = n^1 = n$.",
                            "Step 3: Compare $f(n) = n \\log^1 n$ with $n^{\\log_b a} = n$. Matches Case 2 with $k = 1$.",
                            "Step 4: Formula: $T(n) = \\Theta(n^{\\log_b a} \\log^{k+1} n) = \\Theta(n \\log^2 n)$."
                        ],
                        "shortcut_trick": "When $f(n) = n^{\\log_b a} \\log^k n$, increment log exponent by 1: $\\log^1 n \\implies \\log^2 n$."
                    },
                    {
                        "title": "Example 2: Matrix Chain Multiplication Operations Count",
                        "problem": "Four matrices have dimensions: $A_1: 10 \\times 20$, $A_2: 20 \\times 30$, $A_3: 30 \\times 40$, $A_4: 40 \\times 30$. Find parenthesization minimizing scalar multiplications.",
                        "solution_steps": [
                            "Step 1: Dimension vector $p = [10, 20, 30, 40, 30]$.",
                            "Step 2: Evaluate subproblems of length 2: $m[1,2] = 10 \\times 20 \\times 30 = 6000$.",
                            "Step 3: $m[2,3] = 20 \\times 30 \\times 40 = 24000$. $m[3,4] = 30 \\times 40 \\times 30 = 36000$.",
                            "Step 4: Length 3: $m[1,3] = \\min(m[1,2] + 10(30)(40), m[2,3] + 10(20)(40)) = \\min(6000 + 12000, 24000 + 8000) = 18000$.",
                            "Step 5: $m[2,4] = \\min(m[2,3] + 20(40)(30), m[3,4] + 20(30)(30)) = \\min(24000 + 24000, 36000 + 18000) = 48000$.",
                            "Step 6: Length 4: $m[1,4] = \\min(k=1: 0 + 48000 + 6000 = 54000; k=2: 6000 + 36000 + 12000 = 54000; k=3: 18000 + 0 + 9000 = 27000)$.",
                            "Step 7: Minimum multiplications $= 27,000$ with split $((A_1 A_2 A_3) A_4)$."
                        ],
                        "shortcut_trick": "Parenthesizing smallest outer dimensions first saves thousands of scalar multiplications."
                    },
                    {
                        "title": "Example 3: Fractional Knapsack vs 0/1 Knapsack",
                        "problem": "Items: A(wt: 10, val: 60), B(wt: 20, val: 100), C(wt: 30, val: 120). Knapsack capacity W = 50. Find maximum value for Fractional Knapsack.",
                        "solution_steps": [
                            "Step 1: Calculate value-to-weight ratio for each item: A: 60/10 = 6, B: 100/20 = 5, C: 120/30 = 4.",
                            "Step 2: Sort descending by ratio: A (6), B (5), C (4).",
                            "Step 3: Take item A completely: weight = 10, value = 60. Remaining capacity = 40.",
                            "Step 4: Take item B completely: weight = 20, value = 100. Remaining capacity = 20.",
                            "Step 5: Take fraction of item C: take 20/30 of C -> value = (2/3) * 120 = 80.",
                            "Step 6: Total value = 60 + 100 + 80 = 240."
                        ],
                        "shortcut_trick": "Greedy by value-per-weight ratio gives optimal result for fractional knapsack."
                    },
                    {
                        "title": "Example 4: Dijkstra Shortest Path Relaxations",
                        "problem": "On a directed graph with 5 vertices and non-negative edge weights, how many vertex relaxations are performed by Dijkstra's algorithm?",
                        "solution_steps": [
                            "Step 1: Dijkstra extracts each of the $|V| = 5$ vertices from the priority queue exactly once.",
                            "Step 2: Each directed edge $(u, v)$ is relaxed at most once when its source $u$ is finalized.",
                            "Step 3: Total extract-min operations $= |V| = 5$. Total edge relaxation operations $\\le |E|$."
                        ],
                        "shortcut_trick": "Dijkstra with Min-Heap runs in $O((V + E) \\log V)$."
                    },
                    {
                        "title": "Example 5: Longest Common Subsequence DP Table",
                        "problem": "Find length of LCS between $X = \\text{ABCBDAB}$ and $Y = \\text{BDCAB}$.",
                        "solution_steps": [
                            "Step 1: Lengths $m = 7, n = 5$.",
                            "Step 2: Align characters matching backward: B, D, A, B or B, C, A, B.",
                            "Step 3: Both match 4 characters: length $= 4$ (e.g. 'BCAB' or 'BDAB').",
                            "Step 4: LCS length is 4."
                        ],
                        "shortcut_trick": "Inspect subsequence matching: 'BDAB' exists in both strings, length = 4."
                    }
                ],
                "formula_cheat_sheet": [
                    "Master Theorem: T(n) = a T(n/b) + f(n)",
                    "Dijkstra complexity: O((V + E) log V)",
                    "Bellman-Ford: O(V * E) detects negative cycles"
                ],
                "problem_solving_tricks": ["0/1 Knapsack is pseudo-polynomial in capacity W."],
                "common_gate_traps": ["Running Dijkstra on graphs with negative edge weights."]
            }
        ]
    }

def get_toc_notes():
    return {
        "subject_id": "theory_of_computation",
        "subject_name": "Theory of Computation",
        "code": "TOC",
        "weightage": "8-10 Marks",
        "overview": "Theory of Computation covers formal languages, automata theory, computability, and decidability.",
        "textbook_sources": [
            "Michael Sipser - Introduction to the Theory of Computation (3rd Ed)",
            "Peter Linz - An Introduction to Formal Languages and Automata"
        ],
        "chapters": [
            {
                "chapter_id": "toc_finite_automata",
                "title": "Finite Automata, Regular Expressions & Pumping Lemma",
                "core_concepts": """### Automata and Regular Languages
- **DFA vs NFA**:
  - Every NFA with $n$ states can be converted to equivalent DFA with at most $2^n$ states (Subset Construction).
  - Minimal DFA for a regular language is unique up to isomorphism.
- **Divisibility DFAs**:
  - Minimal DFA accepting binary strings divisible by $k$ has exactly $k$ states.
- **Pumping Lemma for Regular Languages**:
  - If $L$ is regular, $\\exists p \\ge 1$ such that $\\forall w \\in L$ with $|w| \\ge p$, $w = xyz$ with $|xy| \\le p, |y| \\ge 1$, and $\\forall i \\ge 0, x y^i z \\in L$.""",
                "symbol_glossary": [
                    {"symbol": "\\Sigma", "meaning": "Alphabet (finite non-empty set of symbols)", "domain": "Alphabets"},
                    {"symbol": "\\delta", "meaning": "Transition function: Q \\times \\Sigma \\to Q for DFA", "domain": "Functions"},
                    {"symbol": "p", "meaning": "Pumping length", "domain": "\\mathbb{N}"}
                ],
                "edge_cases": [
                    "Empty Language \\emptyset: Accepted by 1-state DFA with no final states.",
                    "All Strings \\Sigma^*: Accepted by 1-state DFA that is also final."
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: Divisibility by 3 Minimal DFA States",
                        "problem": "How many states are in the minimal DFA that accepts binary strings divisible by 3?",
                        "solution_steps": [
                            "Step 1: The states correspond to remainders when divided by 3: {0, 1, 2}.",
                            "Step 2: New remainder when bit $b$ arrives: $R_{\\text{new}} = (2 R + b) \\pmod 3$.",
                            "Step 3: All 3 remainders are reachable and pairwise distinguishable.",
                            "Step 4: Minimal state count $= 3$."
                        ],
                        "shortcut_trick": "Divisibility by $K$ in binary has exactly $K$ states."
                    },
                    {
                        "title": "Example 2: NFA to Minimal DFA Subset Construction",
                        "problem": "An NFA accepts strings ending in '01'. What is the minimum number of states in an equivalent DFA?",
                        "solution_steps": [
                            "Step 1: NFA states: $q_0$ (start), $q_1$ (seen '0'), $q_2$ (seen '01', final).",
                            "Step 2: Construct DFA subsets: \\{q_0\\}, \\{q_0, q_1\\}, \\{q_0, q_2\\}.",
                            "Step 3: All 3 subsets are reachable and mutually distinguishable.",
                            "Step 4: Minimal DFA has 3 states."
                        ],
                        "shortcut_trick": "Strings ending with fixed suffix of length $k$ require $k + 1$ DFA states. Here length is 2, so $2 + 1 = 3$ states."
                    },
                    {
                        "title": "Example 3: Non-Regularity Proof via Pumping Lemma",
                        "problem": "Prove that $L = \\{a^n b^n \\mid n \\ge 0\\}$ is NOT regular using the pumping lemma.",
                        "solution_steps": [
                            "Step 1: Assume $L$ is regular with pumping length $p$.",
                            "Step 2: Choose string $w = a^p b^p \\in L$ with $|w| = 2p \\ge p$.",
                            "Step 3: By pumping lemma, $w = xyz$ where $|xy| \\le p$ and $|y| \\ge 1$.",
                            "Step 4: Since $|xy| \\le p$, string $y$ consists entirely of 'a's ($y = a^k$ for $k \\ge 1$).",
                            "Step 5: Pump with $i = 2$: $x y^2 z = a^{p+k} b^p$.",
                            "Step 6: Since $p+k \\neq p$, $x y^2 z \\notin L$, violating the lemma. Hence $L$ is NOT regular."
                        ],
                        "shortcut_trick": "Memory/counting required without bound => Not Regular."
                    },
                    {
                        "title": "Example 4: Closure Properties Table Lookup",
                        "problem": "Are Context-Free Languages closed under intersection and complement?",
                        "solution_steps": [
                            "Step 1: Consider $L_1 = \\{a^n b^n c^m\\}$ and $L_2 = \\{a^m b^n c^n\\}$ (both are CFLs).",
                            "Step 2: $L_1 \\cap L_2 = \\{a^n b^n c^n\\}$, which is NOT context-free.",
                            "Step 3: Therefore, CFLs are NOT closed under intersection.",
                            "Step 4: By De Morgan's, $A \\cap B = (A' \\cup B')'$. Since CFLs are closed under union, if they were closed under complement they would be closed under intersection.",
                            "Step 5: Therefore, CFLs are NOT closed under complement."
                        ],
                        "shortcut_trick": "Deterministic CFLs are closed under complement, but general CFLs are NOT closed under intersection or complement."
                    },
                    {
                        "title": "Example 5: Decidability of Regular Languages",
                        "problem": "Which problems are decidable for regular languages?",
                        "solution_steps": [
                            "Step 1: Membership (w in L): Decidable (run DFA on w).",
                            "Step 2: Emptiness (L = empty): Decidable (check graph reachability to final state).",
                            "Step 3: Finiteness: Decidable (check for cycles on paths to final states).",
                            "Step 4: Equivalence (L1 = L2): Decidable (check emptiness of symmetric difference).",
                            "Step 5: ALL standard decision questions are DECIDABLE for regular languages!"
                        ],
                        "shortcut_trick": "Regular languages: ALL decision problems are decidable."
                    }
                ],
                "formula_cheat_sheet": [
                    "Binary divisibility by K has K states",
                    "Strings ending in pattern of length k has k + 1 states",
                    "CFLs not closed under intersection or complement"
                ],
                "problem_solving_tricks": ["Unbounded counting requires at least a Pushdown Automaton."],
                "common_gate_traps": ["Assuming intersection of two CFLs is always context-free."]
            }
        ]
    }
