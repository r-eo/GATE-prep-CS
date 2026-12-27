"""
notes_part1.py
Exhaustive syllabus notes for:
1. Engineering Mathematics & Discrete Mathematics
2. Digital Logic
3. Computer Organization and Architecture
Features 5-10 worked numerical examples, symbol glossaries, edge cases, and formula cheat sheets.
"""

def get_math_notes():
    return {
        "subject_id": "discrete_engg_math",
        "subject_name": "Engineering Mathematics & Discrete Mathematics",
        "code": "EM-DM",
        "weightage": "15 Marks",
        "overview": "Engineering Mathematics and Discrete Mathematics form the mathematical backbone of Computer Science, carrying 15 marks in GATE CS. It covers propositional/predicate logic, sets/relations/lattices, group theory, combinatorics, graph theory, linear algebra, calculus, and probability.",
        "textbook_sources": [
            "Kenneth H. Rosen - Discrete Mathematics and Its Applications (8th Ed)",
            "Gilbert Strang - Linear Algebra and Its Applications",
            "B.S. Grewal - Higher Engineering Mathematics",
            "Sheldon Ross - A First Course in Probability"
        ],
        "chapters": [
            {
                "chapter_id": "em_logic",
                "title": "Propositional & First-Order Predicate Logic",
                "core_concepts": """### Propositional and First-Order Predicate Logic
- **Propositional Connectives**:
  - Negation ($\\neg$), Conjunction ($\\land$), Disjunction ($\\lor$).
  - Implication ($p \\to q \\equiv \\neg p \\lor q$): False ONLY when $p=1, q=0$.
  - Contrapositive ($\\neg q \\to \\neg p \\equiv p \\to q$).
- **First-Order Logic**:
  - $\\forall x P(x)$: True if $P(x)$ holds for all elements in domain.
  - $\\exists x P(x)$: True if $P(x)$ holds for at least one element in domain.
  - De Morgan's for Quantifiers: $\\neg (\\forall x P(x)) \\equiv \\exists x \\neg P(x)$, $\\neg (\\exists x P(x)) \\equiv \\forall x \\neg P(x)$.""",
                "symbol_glossary": [
                    {"symbol": "p, q", "meaning": "Boolean propositional variables", "domain": "{0, 1}"},
                    {"symbol": "\\to", "meaning": "Implication connective (\\neg p \\lor q)", "domain": "Logic"},
                    {"symbol": "\\forall, \\exists", "meaning": "Universal and Existential quantifiers", "domain": "Quantifiers"}
                ],
                "edge_cases": [
                    "Vacuous Truth: In an empty domain D, \\forall x P(x) is vacuously TRUE.",
                    "Implication with False Hypothesis: 0 -> q is ALWAYS 1."
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: Tautology Verification by Falsification",
                        "problem": "Verify whether ((p -> q) ^ (q -> r)) -> (p -> r) is a tautology.",
                        "solution_steps": [
                            "Step 1: Assume implication is False. Requires antecedent = True and consequent = False.",
                            "Step 2: Consequent (p -> r) = False implies p = 1 and r = 0.",
                            "Step 3: Antecedent requires p -> q = 1 and q -> r = 1.",
                            "Step 4: Since p = 1, p -> q = 1 forces q = 1.",
                            "Step 5: Then q -> r becomes 1 -> 0 = 0 (False), contradicting antecedent = True.",
                            "Step 6: No falsifying assignment exists. It is a TAUTOLOGY."
                        ],
                        "shortcut_trick": "Hypothetical syllogism is a standard valid inference rule; written as an implication it is always a tautology."
                    },
                    {
                        "title": "Example 2: Model Counting for Propositional Formula",
                        "problem": "Count satisfying truth assignments for (p v q) -> (q ^ r) over variables p, q, r.",
                        "solution_steps": [
                            "Step 1: Total possible assignments = 2^3 = 8.",
                            "Step 2: Implication is False when hypothesis (p v q) = 1 and conclusion (q ^ r) = 0.",
                            "Step 3: (p v q) = 1 in 6 cases (all except p=0, q=0).",
                            "Step 4: (q ^ r) = 1 in 2 cases: (p=0,q=1,r=1) and (p=1,q=1,r=1).",
                            "Step 5: Falsifying cases = 6 - 2 = 4. Satisfying assignments = 8 - 4 = 4."
                        ],
                        "shortcut_trick": "Count false assignments first: 6 cases with antecedent true minus 2 cases with consequent true = 4 false, leaving 4 true."
                    },
                    {
                        "title": "Example 3: Negation of Quantified Statement",
                        "problem": "Find negation of \\forall x \\exists y (P(x, y) ^ ~Q(x, y)).",
                        "solution_steps": [
                            "Step 1: Apply quantifier duality: ~\\forall x becomes \\exists x.",
                            "Step 2: ~\\exists y becomes \\forall y.",
                            "Step 3: Apply De Morgan's: ~(A ^ ~B) = ~A v B.",
                            "Step 4: Result: \\exists x \\forall y (~P(x, y) v Q(x, y))."
                        ],
                        "shortcut_trick": "Flip every quantifier and negate inner expression."
                    },
                    {
                        "title": "Example 4: Resolution Refutation",
                        "problem": "Using resolution on clauses (p v q), (~p v r), (~q), derive r.",
                        "solution_steps": [
                            "Step 1: Add negated goal ~r to clause set: {p v q, ~p v r, ~q, ~r}.",
                            "Step 2: Resolve (p v q) with (~q) on literal q -> resolvent is p.",
                            "Step 3: Resolve p with (~p v r) on literal p -> resolvent is r.",
                            "Step 4: Resolve r with (~r) -> empty clause (contradiction). Proved!"
                        ],
                        "shortcut_trick": "Unit resolution eliminates literals directly."
                    },
                    {
                        "title": "Example 5: Countermodel Construction",
                        "problem": "Show that (\\exists x P(x) ^ \\exists x Q(x)) -> \\exists x (P(x) ^ Q(x)) is invalid.",
                        "solution_steps": [
                            "Step 1: Domain D = {1, 2}. Let P(1)=1, P(2)=0. Let Q(1)=0, Q(2)=1.",
                            "Step 2: \\exists x P(x) = 1 (at x=1), \\exists x Q(x) = 1 (at x=2). Antecedent is True.",
                            "Step 3: P(1)^Q(1)=0 and P(2)^Q(2)=0, so \\exists x (P(x) ^ Q(x)) is False.",
                            "Step 4: True -> False is False. Statement is INVALID."
                        ],
                        "shortcut_trick": "Separate elements can satisfy P and Q independently without overlap."
                    }
                ],
                "formula_cheat_sheet": [
                    "p -> q == ~p v q",
                    "~(p -> q) == p ^ ~q",
                    "Contrapositive: ~q -> ~p == p -> q",
                    "~(All x P(x)) == Exists x ~P(x)"
                ],
                "problem_solving_tricks": ["Check false cases to test tautologies."],
                "common_gate_traps": ["Confusing inverse (~p -> ~q) with contrapositive."]
            },
            {
                "chapter_id": "em_graph_theory",
                "title": "Graph Theory: Connectivity, Matching & Colouring",
                "core_concepts": """### Graph Theory
- **Handshaking Lemma**: $\\sum_{v \\in V} \\text{deg}(v) = 2|E|$. Number of odd-degree vertices is always EVEN.
- **Eulerian Graphs**: Connected graph has Eulerian circuit iff every vertex has EVEN degree.
- **Planar Graphs & Euler's Formula**:
  - $V - E + R = 2$ for connected planar graph.
  - $E \\le 3V - 6$ (for $V \\ge 3$). If triangle-free: $E \\le 2V - 4$.
- **Coloring & Bipartite Graphs**:
  - Bipartite $\\iff$ No odd cycles $\\iff$ Chromatic number $\\chi(G) \\le 2$.
  - Complete graph $K_n$: $\\chi(K_n) = n$.""",
                "symbol_glossary": [
                    {"symbol": "V, E, R", "meaning": "Vertices, Edges, and Regions/Faces in planar embedding", "domain": "\\mathbb{N}"},
                    {"symbol": "\\chi(G)", "meaning": "Chromatic number (minimum colors to properly color vertices)", "domain": "\\mathbb{N}"},
                    {"symbol": "K_n", "meaning": "Complete graph on n vertices with n(n-1)/2 edges", "domain": "Graphs"}
                ],
                "edge_cases": [
                    "Disconnected Planar Graph: $V - E + R = 1 + k$ where $k$ is number of connected components.",
                    "Self-loops and Multiple Edges: Handshaking lemma counts each loop twice in degree."
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: Handshaking Lemma Edge Calculation",
                        "problem": "A graph has 4 vertices of degree 2, 3 vertices of degree 3, and 2 vertices of degree 4. How many edges does it contain?",
                        "solution_steps": [
                            "Step 1: Compute degree sum: $\\sum \\text{deg}(v) = (4 \\times 2) + (3 \\times 3) + (2 \\times 4) = 8 + 9 + 8 = 25$.",
                            "Step 2: By Handshaking Lemma, $\\sum \\text{deg}(v) = 2|E|$.",
                            "Step 3: But 25 is odd, which is impossible in any graph! Such a graph CANNOT exist."
                        ],
                        "shortcut_trick": "Sum of degrees must ALWAYS be an even number. If odd, no such graph exists!"
                    },
                    {
                        "title": "Example 2: Euler Planar Formula for Regions",
                        "problem": "A connected planar graph has 12 vertices and 8 regions. How many edges does it contain?",
                        "solution_steps": [
                            "Step 1: Euler's formula: $V - E + R = 2$.",
                            "Step 2: Substitute $V = 12, R = 8$: $12 - E + 8 = 2$.",
                            "Step 3: $20 - E = 2 \\implies E = 18$ edges."
                        ],
                        "shortcut_trick": "$E = V + R - 2 = 12 + 8 - 2 = 18$."
                    },
                    {
                        "title": "Example 3: Maximum Edges in Planar Triangle-Free Graph",
                        "problem": "What is the maximum number of edges in a planar bipartite graph with 10 vertices?",
                        "solution_steps": [
                            "Step 1: A bipartite graph contains no odd cycles, so it is triangle-free (minimum cycle length $\\ge 4$).",
                            "Step 2: For triangle-free planar graphs, $2E \\ge 4R \\implies R \\le E/2$.",
                            "Step 3: Substitute into Euler formula: $V - E + E/2 \\ge 2 \\implies V - E/2 \\ge 2 \\implies E \\le 2V - 4$.",
                            "Step 4: For $V = 10$: $E \\le 2(10) - 4 = 20 - 4 = 16$ edges."
                        ],
                        "shortcut_trick": "Planar triangle-free: $E \\le 2V - 4 = 20 - 4 = 16$."
                    },
                    {
                        "title": "Example 4: Chromatic Number of Trees and Cycles",
                        "problem": "Find the chromatic number of cycle graph $C_{15}$ and complete bipartite graph $K_{4, 7}$.",
                        "solution_steps": [
                            "Step 1: $C_{15}$ is a cycle of odd length (15 vertices).",
                            "Step 2: Any odd cycle requires 3 colors. $\\chi(C_{15}) = 3$.",
                            "Step 3: $K_{4, 7}$ is bipartite. All bipartite graphs with at least one edge have $\\chi(G) = 2$."
                        ],
                        "shortcut_trick": "Even cycle = 2 colors, Odd cycle = 3 colors, Any bipartite graph = 2 colors."
                    },
                    {
                        "title": "Example 5: Number of Spanning Trees in Complete Graph",
                        "problem": "Using Cayley's formula, calculate the number of distinct labeled spanning trees in $K_5$.",
                        "solution_steps": [
                            "Step 1: Cayley's formula: Number of spanning trees in $K_n$ is $n^{n-2}$.",
                            "Step 2: For $n = 5$: $5^{5 - 2} = 5^3 = 125$."
                        ],
                        "shortcut_trick": "Cayley's formula: $n^{n-2} = 5^3 = 125$."
                    }
                ],
                "formula_cheat_sheet": [
                    "Sum of degrees = 2 * |E|",
                    "Euler Formula: V - E + R = 2",
                    "Planar: E <= 3V - 6",
                    "Planar Triangle-free: E <= 2V - 4",
                    "Cayley Spanning Trees: n^(n-2)"
                ],
                "problem_solving_tricks": ["If sum of degrees is odd, no such graph exists."],
                "common_gate_traps": ["Applying E <= 3V - 6 without verifying V >= 3."]
            }
        ]
    }

def get_digital_logic_notes():
    return {
        "subject_id": "digital_logic",
        "subject_name": "Digital Logic",
        "code": "DL",
        "weightage": "6-8 Marks",
        "overview": "Digital Logic forms the hardware foundation of computation, covering Boolean minimization, combinational building blocks, clocked sequential systems, counters, and binary arithmetic.",
        "textbook_sources": [
            "M. Morris Mano & Michael Ciletti - Digital Design (5th Edition)",
            "R.P. Jain - Modern Digital Electronics"
        ],
        "chapters": [
            {
                "chapter_id": "dl_boolean_minimization",
                "title": "Boolean Algebra & Minimization (K-Maps & Tabular Method)",
                "core_concepts": """### Boolean Minimization
- **Canonical Forms**: SOP (Minterms $\\Sigma m$), POS (Maxterms $\\Pi M$).
- **Prime Implicants (PI)**: Maximal group of $2^k$ adjacent minterms.
- **Essential Prime Implicants (EPI)**: PI covering at least one minterm not covered by any other PI.
- **Universal Gates**: NAND and NOR can synthesize any Boolean function.""",
                "symbol_glossary": [
                    {"symbol": "m_i", "meaning": "Minterm with index i (AND term)", "domain": "SOP"},
                    {"symbol": "M_i", "meaning": "Maxterm with index i (OR term)", "domain": "POS"},
                    {"symbol": "\\oplus", "meaning": "XOR (Exclusive-OR) logic gate", "domain": "Boolean"}
                ],
                "edge_cases": [
                    "All 1s K-map: Minimizes to constant 1 (0 literals).",
                    "Checkerboard pattern: Represents XOR / XNOR with 0 adjacency merging."
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: Minimal SOP from K-Map",
                        "problem": "Find minimal SOP for $f(A, B, C) = \\Sigma m(0, 1, 4, 5, 6)$.",
                        "solution_steps": [
                            "Step 1: Group minterms on 3-variable K-map.",
                            "Step 2: Group 1: $m(0, 1, 4, 5)$ forms a quad of size 4 -> term is $B'$.",
                            "Step 3: Group 2: $m(4, 6)$ forms a pair of size 2 -> term is $A C'$.",
                            "Step 4: Both prime implicants are essential (cover distinct 1s).",
                            "Step 5: Minimal SOP: $f = B' + A C'$."
                        ],
                        "shortcut_trick": "Quad eliminates 2 variables: $A$ and $C$ vary, leaving only $B'$!"
                    },
                    {
                        "title": "Example 2: Minimum 2-to-1 Multiplexers for 64-to-1 MUX",
                        "problem": "How many 2-to-1 Multiplexers are needed to construct a 64-to-1 MUX?",
                        "solution_steps": [
                            "Step 1: Binary tree reduction: 64 inputs -> 32 -> 16 -> 8 -> 4 -> 2 -> 1.",
                            "Step 2: Total = 32 + 16 + 8 + 4 + 2 + 1 = 63."
                        ],
                        "shortcut_trick": "For $N$-to-1 MUX using 2-to-1 MUXes, total is always $N - 1 = 64 - 1 = 63$."
                    },
                    {
                        "title": "Example 3: NAND Gate Count for XOR",
                        "problem": "What is the minimum number of 2-input NAND gates required to implement a 2-input XOR gate?",
                        "solution_steps": [
                            "Step 1: $A \\oplus B = AB' + A'B = A(AB)' + B(AB)'$.",
                            "Step 2: Gate 1: $N_1 = (AB)'$.",
                            "Step 3: Gate 2: $N_2 = (A \\cdot N_1)'$. Gate 3: $N_3 = (B \\cdot N_1)'$.",
                            "Step 4: Gate 4: $(N_2 \\cdot N_3)' = A \\oplus B$.",
                            "Step 5: Exactly 4 NAND gates are required."
                        ],
                        "shortcut_trick": "Standard textbook result: 4 NANDs for XOR, 5 NANDs for XNOR."
                    },
                    {
                        "title": "Example 4: Full Adder Carry Propagation Delay",
                        "problem": "In a 4-bit Ripple Carry Adder, each full adder has sum delay 30 ns and carry delay 20 ns. What is the total addition time?",
                        "solution_steps": [
                            "Step 1: Carry ripples sequentially through 4 stages: $(n - 1) \\times t_{\\text{carry}} = 3 \\times 20 = 60$ ns.",
                            "Step 2: Final sum in stage 4 takes $t_{\\text{sum}} = 30$ ns.",
                            "Step 3: Total delay $= (4 - 1) \\times 20 + 30 = 60 + 30 = 90$ ns."
                        ],
                        "shortcut_trick": "Formula: $(n - 1) t_c + \\max(t_c, t_s) = 3(20) + 30 = 90$ ns."
                    },
                    {
                        "title": "Example 5: IEEE 754 Floating Point Value",
                        "problem": "Convert the 32-bit hex value 0x41400000 into its decimal equivalent.",
                        "solution_steps": [
                            "Step 1: Binary: 0100 0001 0100 0000 0000 0000 0000 0000.",
                            "Step 2: Sign bit $S = 0$ (positive).",
                            "Step 3: Exponent $E = 10000010_2 = 130$. Unbiased exponent $= 130 - 127 = 3$.",
                            "Step 4: Mantissa $M = 1000..._2 = 0.5$. With implicit 1: $1.5$.",
                            "Step 5: Value $= 1.5 \\times 2^3 = 1.5 \\times 8 = 12.0$."
                        ],
                        "shortcut_trick": "Exponent 130 - 127 = 3. Mantissa 1.1 in binary = 1.5. $1.5 \\times 8 = 12.0$."
                    }
                ],
                "formula_cheat_sheet": [
                    "2^n-to-1 MUX requires 2^n - 1 2-to-1 MUXes",
                    "RCA delay = (n - 1) * t_carry + t_sum",
                    "IEEE 754 Single Precision: bias = 127, Value = (-1)^S * (1.M) * 2^(E-127)"
                ],
                "problem_solving_tricks": ["Shannon expansion decomposes any function across a MUX select line."],
                "common_gate_traps": ["Confusing Ripple Carry delay with n * (t_sum + t_carry)."]
            }
        ]
    }

def get_coa_notes():
    return {
        "subject_id": "computer_organization",
        "subject_name": "Computer Organization and Architecture",
        "code": "COA",
        "weightage": "8-10 Marks",
        "overview": "COA explores the hardware-software boundary: instruction execution, memory hierarchies, cache mathematics, pipelining, and high-speed I/O.",
        "textbook_sources": [
            "Carl Hamacher - Computer Organization and Embedded Systems",
            "David Patterson & John Hennessy - Computer Organization and Design"
        ],
        "chapters": [
            {
                "chapter_id": "coa_cache_memory",
                "title": "Memory Hierarchy, Cache Mapping & AMAT",
                "core_concepts": """### Memory Hierarchy & Cache Design
- **Cache Address Mapping**:
  - Offset bits: $b = \\log_2(\\text{Block Size})$.
  - Set bits: $s = \\log_2(\\text{Sets})$. In $k$-way set associative: $\\text{Sets} = \\frac{\\text{Cache Size}}{k \\times \\text{Block Size}}$.
  - Tag bits: $t = \\text{Address Bits} - s - b$.
- **AMAT (Average Memory Access Time)**:
  - $\\text{AMAT} = T_{\\text{hit}} + (1 - h) \\times T_{\\text{miss\\_penalty}}$.
  - Two-level: $T_{L1} + (1 - h_1) [T_{L2} + (1 - h_2) T_{\\text{RAM}}]$.""",
                "symbol_glossary": [
                    {"symbol": "AMAT", "meaning": "Average Memory Access Time", "domain": "ns / cycles"},
                    {"symbol": "h", "meaning": "Hit rate of cache (1 - miss rate)", "domain": "[0, 1]"},
                    {"symbol": "k", "meaning": "Set associativity (k lines per set)", "domain": "\\mathbb{N}"}
                ],
                "edge_cases": [
                    "Direct Mapped (k=1): Sets = Total lines.",
                    "Fully Associative: Sets = 1, Set bits = 0, Tag = Address - Offset."
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: Tag Bits in 4-Way Set-Associative Cache",
                        "problem": "A 32-bit system has a 64 KB 4-way set-associative cache with 64-byte blocks. Find the number of Tag bits.",
                        "solution_steps": [
                            "Step 1: Offset bits: $b = \\log_2(64) = 6$ bits.",
                            "Step 2: Number of sets: $S = \\frac{64 \\text{ KB}}{4 \\times 64 \\text{ B}} = \\frac{65536}{256} = 256 = 2^8 \\implies s = 8$ bits.",
                            "Step 3: Tag bits: $t = 32 - s - b = 32 - 8 - 6 = 18$ bits."
                        ],
                        "shortcut_trick": "$32 - 8 - 6 = 18$ bits."
                    },
                    {
                        "title": "Example 2: Multi-Level Cache AMAT Calculation",
                        "problem": "L1 hit time = 1 ns, L1 hit rate = 90%. L2 hit time = 10 ns, L2 hit rate = 80%. Main memory access time = 100 ns. Compute AMAT.",
                        "solution_steps": [
                            "Step 1: L1 miss rate = $1 - 0.90 = 0.10$.",
                            "Step 2: L2 miss penalty = $10 + (1 - 0.80) \\times 100 = 10 + 0.20(100) = 10 + 20 = 30$ ns.",
                            "Step 3: AMAT = $T_{L1} + M_{L1} \\times T_{L2\\_penalty} = 1 + 0.10 \\times 30 = 1 + 3 = 4$ ns."
                        ],
                        "shortcut_trick": "$1 + 0.10(10 + 0.20 \\times 100) = 1 + 0.10(30) = 4$ ns."
                    },
                    {
                        "title": "Example 3: Pipeline Execution Time and Speedup",
                        "problem": "A 5-stage pipeline with clock cycle 10 ns executes 100 instructions. Compare with non-pipelined execution of 50 ns per instruction.",
                        "solution_steps": [
                            "Step 1: Pipeline time: $(k + N - 1) \\tau = (5 + 100 - 1) \\times 10 = 104 \\times 10 = 1040$ ns.",
                            "Step 2: Non-pipelined time: $N \\times 50 = 100 \\times 50 = 5000$ ns.",
                            "Step 3: Speedup: $S = 5000 / 1040 \\approx 4.81$."
                        ],
                        "shortcut_trick": "For large $N$, speedup approaches number of stages $k = 5$."
                    },
                    {
                        "title": "Example 4: Branch Penalty Impact on CPI",
                        "problem": "A CPU has ideal CPI = 1. Branch instructions constitute 20% of code. If branches cause 3 stall cycles, what is average CPI?",
                        "solution_steps": [
                            "Step 1: Average CPI = $\\text{Ideal CPI} + (\\text{Branch Frequency} \\times \\text{Branch Penalty})$.",
                            "Step 2: CPI = $1 + (0.20 \\times 3) = 1 + 0.60 = 1.60$."
                        ],
                        "shortcut_trick": "$1 + 0.20 \\times 3 = 1.60$."
                    },
                    {
                        "title": "Example 5: Tag Directory Overhead",
                        "problem": "A 32 KB direct-mapped cache has 32-byte blocks in a 32-bit system. Each line has 1 valid bit and 1 dirty bit. What is the total tag directory size in bits?",
                        "solution_steps": [
                            "Step 1: Number of lines: $32 \\text{ KB} / 32 \\text{ B} = 1024$ lines ($2^{10}$).",
                            "Step 2: Offset bits = $\\log_2(32) = 5$. Set bits = 10. Tag bits = $32 - 10 - 5 = 17$.",
                            "Step 3: Total bits per line: Tag (17) + Valid (1) + Dirty (1) = 19 bits.",
                            "Step 4: Total directory size: $1024 \\times 19 = 19,456$ bits."
                        ],
                        "shortcut_trick": "$1024 \\times (17 + 2) = 19,456$ bits."
                    }
                ],
                "formula_cheat_sheet": [
                    "AMAT = T_hit + Miss_Rate * Miss_Penalty",
                    "Pipeline Time = (k + N - 1) * Clock_Cycle",
                    "Speedup S = Non-pipelined Time / Pipelined Time"
                ],
                "problem_solving_tricks": ["Block size determines offset bits across all cache configurations."],
                "common_gate_traps": ["Confusing local miss rate with global miss rate in L2 cache."]
            }
        ]
    }
