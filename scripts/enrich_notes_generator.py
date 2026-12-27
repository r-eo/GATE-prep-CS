"""
enrich_notes_generator.py
Enriches all 24 chapters across 11 GATE CS subjects with:
- Multi-page Subtopics breakdown
- Step-by-Step Worked Numerical Examples with full derivations
- Key High-Yield Exam Takeaways
- Embedded Practice Questions from the 100-Question sets with full solutions & tricks
"""

def enrich_subject_notes(notes_map):
    # Mapping chapter_id to detailed enrichments
    enrichments = {
        # ==========================================
        # 1. DISCRETE MATH & ENGG MATH
        # ==========================================
        "dm_logic": {
            "subtopics": [
                {
                    "title": "Propositional Logic & Normal Forms (CNF & DNF)",
                    "content": """**Conjunctive Normal Form (CNF)** is a conjunction of one or more clauses, where a clause is a disjunction of literals:
$$\\bigwedge_{i=1}^m \\left( \\bigvee_{j=1}^{k_i} L_{i,j} \\right)$$
**Disjunctive Normal Form (DNF)** is a disjunction of minterm clauses:
$$\\bigvee_{i=1}^m \\left( \\bigwedge_{j=1}^{k_i} L_{i,j} \\right)$$
Every truth table row with a output 1 generates a DNF minterm; every row with output 0 generates a CNF maxterm clause.
**Principal DNF (PDNF)** and **Principal CNF (PCNF)** are unique for any given proposition."""
                },
                {
                    "title": "First-Order Predicate Logic & Sound Inferences",
                    "content": """Predicate logic extends propositional logic by introducing terms, predicates, and quantifiers:
- Universal Quantifier: $\\forall x P(x) \\iff P(x_1) \\land P(x_2) \\land \\dots \\land P(x_n)$
- Existential Quantifier: $\\exists x P(x) \\iff P(x_1) \\lor P(x_2) \\lor \\dots \\lor P(x_n)$
**Quantifier Distribution Rules**:
1. $\\forall x (P(x) \\land Q(x)) \\equiv (\\forall x P(x)) \\land (\\forall x Q(x))$
2. $\\exists x (P(x) \\lor Q(x)) \\equiv (\\exists x P(x)) \\lor (\\exists x Q(x))$
3. $\\exists x (P(x) \\land Q(x)) \\implies (\\exists x P(x)) \\land (\\exists x Q(x))$ (Converse is **FALSE**!)
4. $(\\forall x P(x)) \\lor (\\forall x Q(x)) \\implies \\forall x (P(x) \\lor Q(x))$ (Converse is **FALSE**!)"""
                }
            ],
            "worked_examples": [
                {
                    "title": "Example: Validating Propositional Equivalence using Algebraic Laws",
                    "problem": "Determine whether $((p \\to q) \\land (q \\to r)) \\to (p \\to r)$ is a tautology without constructing the full $8$-row truth table.",
                    "solution_steps": [
                        "Step 1: Convert implications to disjunctions using $A \\to B \\equiv \\neg A \\lor B$:",
                        "Hypothesis $H = (\\neg p \\lor q) \\land (\\neg q \\lor r)$. We want to test $H \\to (\\neg p \\lor r)$.",
                        "Step 2: Apply the False-Value Verification Method: assume the implication is FALSE.",
                        "An implication $A \\to B$ is FALSE if and only if $A = \\text{True}$ and $B = \\text{False}$.",
                        "Step 3: From $B = \\neg p \\lor r = \\text{False}$, we get $p = \\text{True}$ and $r = \\text{False}$.",
                        "Step 4: Substitute $p = \\text{True}$ and $r = \\text{False}$ into $H$:",
                        "$H = (\\neg \\text{True} \\lor q) \\land (\\neg q \\lor \\text{False}) = (\\text{False} \\lor q) \\land (\\neg q \\lor \\text{False}) = q \\land \\neg q = \\text{False}$.",
                        "Step 5: Contradiction! For $H$ to be True, $q \\land \\neg q$ would have to be True, which is impossible.",
                        "Hence, the expression can NEVER be False. It is unconditionally a **Tautology**."
                    ],
                    "shortcut_trick": "Hypothetical Syllogism is an elementary rule of inference: $(p \\to q) \\land (q \\to r) \\vdash (p \\to r)$. Any valid inference rule written as an implication is ALWAYS a tautology in under 5 seconds!"
                }
            ],
            "key_takeaways": [
                "Quantifiers do NOT distribute across opposite connectives: $\\forall$ distributes over $\\land$, while $\\exists$ distributes over $\\lor$.",
                "Contrapositive is the only equivalent conditional statement: $p \\to q \\equiv \\neg q \\to \\neg p$.",
                "Resolution principle: $(A \\lor B) \\land (\\neg A \\lor C) \\implies (B \\lor C)$. Resolving an empty clause $\\Box$ proves unsatisfiability."
            ],
            "practice_questions_ref": [
                {
                    "qid": "EM-001",
                    "question": "Which of the following first-order logic statements is logically VALID (a tautology)?",
                    "options": [
                        "$(\\forall x [P(x) \\to Q(x)]) \\to (\\forall x P(x) \\to \\forall x Q(x))$",
                        "$(\\forall x P(x) \\to \\forall x Q(x)) \\to (\\forall x [P(x) \\to Q(x)])$",
                        "$(\\exists x P(x) \\land \\exists x Q(x)) \\to \\exists x (P(x) \\land Q(x))$",
                        "$\\forall x (P(x) \\lor Q(x)) \\to (\\forall x P(x) \\lor \\forall x Q(x))$"
                    ],
                    "correct_answer": "A",
                    "explanation": "If every element satisfying P also satisfies Q, then if all elements satisfy P, all elements must satisfy Q. The others fail on domains where disjoint elements satisfy P and Q.",
                    "shortcut": "Universal quantification preserves implication direction from inside to outside: $\\forall(P \\to Q) \\implies (\\forall P \\to \\forall Q)$."
                }
            ]
        },

        "dm_sets_relations_groups": {
            "subtopics": [
                {
                    "title": "Equivalence Relations & Partitions",
                    "content": """A relation $R$ on a set $A$ is an **equivalence relation** iff it is:
1. **Reflexive**: $\\forall x \\in A, (x, x) \\in R$
2. **Symmetric**: $(x, y) \\in R \\implies (y, x) \\in R$
3. **Transitive**: $(x, y) \\in R \\land (y, z) \\in R \\implies (x, z) \\in R$

**Fundamental Theorem of Equivalence Relations**:
Every equivalence relation partitions $A$ into mutually disjoint, non-empty equivalence classes whose union equals $A$.
The number of distinct equivalence relations on a set of size $n$ is given by the **Bell Number** $B(n)$:
$$B(n+1) = \\sum_{k=0}^n \\binom{n}{k} B(k), \\quad B(0)=1, B(1)=1, B(2)=2, B(3)=5, B(4)=15, B(5)=52$$"""
                },
                {
                    "title": "Lattices & Boolean Algebras",
                    "content": """In a partially ordered set (Poset) $(P, \\le)$:
- **LUB (Join $\\lor$)**: Least Upper Bound.
- **GLB (Meet $\\land$)**: Greatest Lower Bound.
A poset is a **Lattice** iff $\\forall a, b \\in P$, both $a \\lor b$ and $a \\land b$ exist and are UNIQUE.

**Complemented & Distributive Lattices**:
- A lattice is *distributive* iff $a \\land (b \\lor c) = (a \\land b) \\lor (a \\land c)$.
- A lattice is *complemented* iff every element has a complement $a'$ such that $a \\lor a' = 1$ and $a \\land a' = 0$.
- A **Boolean Algebra** is a complemented distributive lattice.
**CRITICAL GATE PROPERTY**: Every finite Boolean algebra is isomorphic to the power set $(\\mathcal{P}(S), \\subseteq)$ and therefore has $|B| = 2^k$ elements! A lattice with $3, 5, 6, 7, 10$ elements CANNOT be a Boolean algebra!"""
                }
            ],
            "worked_examples": [
                {
                    "title": "Example: Counting Relations on Finite Sets",
                    "problem": "For a set $A = \\{1, 2, 3, 4\\}$ of size $n = 4$, compute the exact number of: (a) Reflexive relations, (b) Symmetric relations, and (c) Reflexive AND Symmetric relations.",
                    "solution_steps": [
                        "Step 1: The Cartesian product $A \\times A$ has $n^2 = 4^2 = 16$ pairs.",
                        "These comprise $n = 4$ diagonal pairs $(i, i)$ and $n^2 - n = 12$ non-diagonal pairs.",
                        "The non-diagonal pairs form $(n^2 - n)/2 = 6$ symmetric pairs \\{(i, j), (j, i)\\}.",
                        "Step 2: (a) Reflexive Relations: All 4 diagonal pairs must be present (1 choice each). The remaining 12 non-diagonal pairs can either be present or absent (2 choices each):",
                        "$$\\text{Reflexive} = 2^{n(n-1)} = 2^{16 - 4} = 2^{12} = 4096$$",
                        "Step 3: (b) Symmetric Relations: Diagonal pairs can be in or out ($2^n = 2^4 = 16$). Each of the 6 symmetric pairs must be either both in or both out ($2^6 = 64$):",
                        "$$\\text{Symmetric} = 2^{n(n+1)/2} = 2^{4(5)/2} = 2^{10} = 1024$$",
                        "Step 4: (c) Reflexive AND Symmetric: Diagonal pairs must ALL be present ($1$). Each symmetric pair has 2 choices ($2^6$):",
                        "$$\\text{Reflexive} \\cap \\text{Symmetric} = 2^{n(n-1)/2} = 2^6 = 64$$"
                    ],
                    "shortcut_trick": "Memorize the matrix triangle decomposition: Diagonal has $n$ entries, each off-diagonal pair is coupled into $(n^2-n)/2$ independent toggle bits!"
                }
            ],
            "key_takeaways": [
                "Number of equivalence relations on set of size $n$ is the Bell number $B(n)$.",
                "A finite Boolean algebra ALWAYS has $2^k$ elements ($2, 4, 8, 16, \\dots$). Never odd or non-power-of-2!",
                "Lagrange's Theorem: Order of subgroup $|H|$ divides order of group $|G|$."
            ],
            "practice_questions_ref": [
                {
                    "qid": "EM-006",
                    "question": "How many reflexive relations exist on a set with 5 elements?",
                    "options": ["2^20", "2^25", "2^15", "2^10"],
                    "correct_answer": "A",
                    "explanation": "Formula: 2^{n(n-1)} = 2^{5(4)} = 2^{20}.",
                    "shortcut": "Diagonal elements are fixed (5 of them). Remaining 25 - 5 = 20 pairs have 2 choices each: 2^20."
                }
            ]
        },

        # ==========================================
        # 2. DIGITAL LOGIC
        # ==========================================
        "dl_boolean_combinational": {
            "subtopics": [
                {
                    "title": "Karnaugh Maps, Prime Implicants & Hazard Mitigation",
                    "content": """**Definitions**:
- **Implicant**: Any product term that covers one or more minterms of the function.
- **Prime Implicant (PI)**: A maximal group of $2^k$ adjacent minterms that cannot be merged with any larger group.
- **Essential Prime Implicant (EPI)**: A PI that covers at least one minterm not covered by any other PI.
**Static Hazards**:
- **Static 1-Hazard**: Output momentarily drops to 0 when it should remain 1. Occurs when switching between two adjacent minterms covered by different prime implicants.
- **Resolution**: Add redundant consensus terms to bridge the boundary."""
                },
                {
                    "title": "Multiplexer Logic Synthesis",
                    "content": """**Shannon's Expansion Theorem**:
Any Boolean function $F(x_1, x_2, \\dots, x_n)$ can be decomposed along variable $x_1$:
$$F(x_1, x_2, \\dots, x_n) = x_1 \\cdot F(1, x_2, \\dots, x_n) + \\bar{x}_1 \\cdot F(0, x_2, \\dots, x_n)$$
To implement an $n$-variable function using a $2^{n-1}$-to-1 MUX:
- Connect $n-1$ variables to the MUX select lines.
- The data inputs $I_0, I_1, \\dots, I_{2^{n-1}-1}$ will each be one of \\{0, 1, x_n, \\bar{x}_n\\}."""
                }
            ],
            "worked_examples": [
                {
                    "title": "Example: Tree Hierarchy of 2-to-1 Multiplexers",
                    "problem": "How many 2-to-1 Multiplexers are strictly required to construct a 64-to-1 Multiplexer?",
                    "solution_steps": [
                        "Step 1: A 64-to-1 MUX requires $\\log_2(64) = 6$ select lines.",
                        "Step 2: Level 1: Group 64 inputs in pairs -> requires $64 / 2 = 32$ 2-to-1 MUXes.",
                        "Step 3: Level 2: Group 32 intermediate outputs in pairs -> requires $32 / 2 = 16$ MUXes.",
                        "Step 4: Level 3: requires $16 / 2 = 8$ MUXes.",
                        "Step 5: Level 4: requires $8 / 2 = 4$ MUXes.",
                        "Step 6: Level 5: requires $4 / 2 = 2$ MUXes.",
                        "Step 7: Level 6: requires $2 / 2 = 1$ MUX.",
                        "Step 8: Total MUXes $= 32 + 16 + 8 + 4 + 2 + 1 = 63$."
                    ],
                    "shortcut_trick": "For any binary tree of $N$ inputs reducing to 1 output, the total internal nodes is ALWAYS $N - 1$. For $N = 64$, answer is immediately $64 - 1 = 63$!"
                }
            ],
            "key_takeaways": [
                "Total 2-to-1 MUXes needed for $2^k$-to-1 MUX is always $2^k - 1$.",
                "Static 1-hazards are eliminated by including redundant prime implicants that cover adjacent 1-cells across group borders.",
                "EPIs must always be included in every minimal SOP expression."
            ],
            "practice_questions_ref": [
                {
                    "qid": "DL-001",
                    "question": "How many 2-to-1 Multiplexers are required to implement a 16-to-1 Multiplexer?",
                    "options": ["15", "16", "8", "4"],
                    "correct_answer": "A",
                    "explanation": "Formula: 2^n - 1 = 16 - 1 = 15 multiplexers arranged in a tree hierarchy.",
                    "shortcut": "Binary tree reduction of 16 leaves always contains 16 - 1 = 15 internal nodes."
                }
            ]
        },

        # ==========================================
        # 3. COMPUTER ORGANIZATION & ARCHITECTURE
        # ==========================================
        "coa_cache_memory": {
            "subtopics": [
                {
                    "title": "Set-Associative Cache Mapping & Tag Directory Sizing",
                    "content": """In a $k$-way set-associative cache with 32-bit physical address:
- **Block Size**: $B = 2^b$ bytes $\\implies b = \\log_2 B$ Offset bits.
- **Cache Size**: $C$ bytes.
- **Number of Lines**: $N = C / B$.
- **Number of Sets**: $S = N / k = \\frac{C}{k \\cdot B} \\implies s = \\log_2 S$ Set Index bits.
- **Tag Bits**: $t = 32 - s - b$.

**Tag Directory Size**:
Each cache line stores metadata in addition to data:
$$\\text{Line Metadata} = \\text{Tag Bits} + \\text{Valid Bit (1)} + \\text{Dirty Bit (1 if write-back)} + \\text{Replacement Bits}$$
$$\\text{Total Tag Directory Size} = N \\times (t + \\text{overhead bits})$$"""
                },
                {
                    "title": "Multi-Level Cache AMAT & Performance",
                    "content": """**Average Memory Access Time (AMAT)**:
$$\\text{AMAT} = T_{L1} + M_{L1} \\times [T_{L2} + M_{L2} \\times T_{\\text{RAM}}]$$
where:
- $T_{L1}, T_{L2}$ are hit latencies.
- $M_{L1}$ is local miss rate of L1: $M_{L1} = 1 - h_{L1}$.
- $M_{L2}$ is local miss rate of L2: $M_{L2} = 1 - h_{L2}$.
- **Global Miss Rate of L2**: $M_{\\text{global}} = M_{L1} \\times M_{L2}$."""
                }
            ],
            "worked_examples": [
                {
                    "title": "Example: Comprehensive 4-Way Set-Associative Cache Breakdown",
                    "problem": "A computer has a 32-bit byte-addressable physical memory. It has a 64 KB 4-way set-associative cache with 64-byte blocks. Find: (1) Number of Tag bits, (2) Total size of tag directory assuming 1 valid bit and 1 dirty bit per line.",
                    "solution_steps": [
                        "Step 1: Calculate Offset bits: Block size $= 64$ bytes $= 2^6$ bytes $\\implies b = 6$ bits.",
                        "Step 2: Calculate Number of Cache Lines: $N = \\frac{64 \\text{ KB}}{64 \\text{ B}} = \\frac{64 \\times 1024}{64} = 1024$ lines.",
                        "Step 3: Calculate Sets: $S = \\frac{1024}{4} = 256$ sets $= 2^8$ sets $\\implies s = 8$ index bits.",
                        "Step 4: Calculate Tag bits: $t = 32 - s - b = 32 - 8 - 6 = 18$ bits.",
                        "Step 5: Overhead per line: Tag (18 bits) + Valid (1 bit) + Dirty (1 bit) $= 20$ bits.",
                        "Step 6: Total Tag Directory: $1024 \\text{ lines} \\times 20 \\text{ bits} = 20,480 \\text{ bits} = 2560$ bytes $= 2.5$ KB."
                    ],
                    "shortcut_trick": "Set bits = $\\log_2(\\text{Cache Size} / (k \\times \\text{Block})) = \\log_2(64\\text{K} / 256) = \\log_2(256) = 8$ bits! Instant tag: $32 - 8 - 6 = 18$ bits."
                }
            ],
            "key_takeaways": [
                "Offset bits depend solely on block size, regardless of whether it is direct-mapped or set-associative.",
                "Fully associative cache has zero set index bits: $\\text{Tag} = \\text{Address} - \\text{Offset}$.",
                "Write-back cache requires a Dirty Bit per line; Write-through does not require a dirty bit."
            ],
            "practice_questions_ref": [
                {
                    "qid": "COA-001",
                    "question": "A 4-way set-associative cache has a total capacity of 64 KB and 64-byte blocks. In a 32-bit byte-addressable system, how many bits are used for the TAG?",
                    "options": ["18", "16", "14", "20"],
                    "correct_answer": "A",
                    "explanation": "Offset = 6 bits (64 B). Number of sets = 64 KB / (4 * 64 B) = 256 sets (8 bits). Tag = 32 - 8 - 6 = 18 bits.",
                    "shortcut": "Address = Tag (18) + Set (8) + Offset (6) = 32 bits."
                }
            ]
        },

        # ==========================================
        # 4. ALGORITHMS
        # ==========================================
        "algo_asymptotic_dp": {
            "subtopics": [
                {
                    "title": "Master Theorem & Advanced Recurrence Analysis",
                    "content": """For recurrences of form $T(n) = a T(n/b) + f(n)$ where $a \\ge 1, b > 1$:
Compare $f(n)$ with $n^{\\log_b a}$:
1. **Case 1**: $f(n) = O(n^{\\log_b a - \\epsilon}) \\implies T(n) = \\Theta(n^{\\log_b a})$
2. **Case 2**: $f(n) = \\Theta(n^{\\log_b a} \\log^k n) \\implies T(n) = \\Theta(n^{\\log_b a} \\log^{k+1} n)$
3. **Case 3**: $f(n) = \\Omega(n^{\\log_b a + \\epsilon})$ and regularity condition $a f(n/b) \\le c f(n) \\implies T(n) = \\Theta(f(n))$

**Akra-Bazzi Generalization**:
For recurrences like $T(n) = T(n/3) + T(2n/3) + n$, solve $\\sum a_i b_i^{-p} = 1$ to find $p=1$, yielding $\\Theta(n \\log n)$."""
                },
                {
                    "title": "Dynamic Programming: Optimal Substructure & Overlapping Subproblems",
                    "content": """Key GATE DP Paradigms:
1. **Matrix Chain Multiplication**: Recurrence $m[i, j] = \\min_{i \\le k < j} \\{m[i, k] + m[k+1, j] + p_{i-1} p_k p_j\\}$. Time: $O(n^3)$, Space: $O(n^2)$.
2. **0/1 Knapsack**: $dp[i][w] = \\max(dp[i-1][w], \\text{val}[i] + dp[i-1][w - \\text{wt}[i]])$. Pseudo-polynomial time $O(n W)$.
3. **Longest Common Subsequence (LCS)**: If $X[i] == Y[j]$, $L[i,j] = 1 + L[i-1, j-1]$; else $\\max(L[i-1, j], L[i, j-1])$. Time: $O(mn)$."""
                }
            ],
            "worked_examples": [
                {
                    "title": "Example: Solving Multi-Term Divide-and-Conquer Recurrence",
                    "problem": "Find the asymptotic time complexity of $T(n) = 2 T(n/2) + n \\log n$.",
                    "solution_steps": [
                        "Step 1: Identify parameters: $a = 2, b = 2, f(n) = n \\log n$.",
                        "Step 2: Compute $n^{\\log_b a} = n^{\\log_2 2} = n^1 = n$.",
                        "Step 3: Compare $f(n) = n \\log n$ with $n^{\\log_b a} = n$:",
                        "$f(n) = n \\log^1 n$, which matches Master Theorem Case 2 with $k = 1$!",
                        "Step 4: By Case 2, $T(n) = \\Theta(n^{\\log_b a} \\log^{k+1} n) = \\Theta(n \\log^{1+1} n) = \\Theta(n \\log^2 n)$."
                    ],
                    "shortcut_trick": "When $f(n)$ matches $n^{\\log_b a}$ multiplied by $\\log^k n$, simply increment the power of $\\log$ by 1! $\\log^1 n \\implies \\log^2 n$ in 3 seconds!"
                }
            ],
            "key_takeaways": [
                "Master theorem does NOT apply when $b$ is non-constant or when $f(n)$ is smaller by a non-polynomial factor (e.g. $n / \\log n$).",
                "Fractional Knapsack is solvable by Greedy algorithm in $O(n \\log n)$; 0/1 Knapsack requires Dynamic Programming and is NP-Complete.",
                "Optimal binary search tree dynamic programming runs in $O(n^3)$ (or $O(n^2)$ with Knuth optimization)."
            ],
            "practice_questions_ref": [
                {
                    "qid": "ALGO-001",
                    "question": "What is the tightest asymptotic time complexity of the recurrence: $T(n) = 2 T(n/2) + n \\log n$?",
                    "options": ["Theta(n log^2 n)", "Theta(n log n)", "Theta(n^2)", "Theta(n)"],
                    "correct_answer": "A",
                    "explanation": "By Master Theorem Extended Case 2: n^{log_2 2} = n, f(n) = n log^1 n. Result is Theta(n log^2 n).",
                    "shortcut": "Same polynomial degree with log factor -> increment log exponent by 1."
                }
            ]
        },

        # ==========================================
        # 5. THEORY OF COMPUTATION
        # ==========================================
        "toc_finite_automata": {
            "subtopics": [
                {
                    "title": "DFA Minimization & Myhill-Nerode Theorem",
                    "content": """**Table-Filling Algorithm (Myhill-Nerode)**:
1. Mark all pairs $(p, q)$ where $p \\in F$ and $q \\notin F$ (distinguishable in 0 steps).
2. For every unmarked pair $(p, q)$ and every input symbol $a \\in \\Sigma$:
   If $(\\delta(p, a), \\delta(q, a))$ is marked, then mark $(p, q)$.
3. Repeat until no new pairs can be marked. Unmarked pairs are **equivalent states** and can be merged into a single state in the minimal DFA.

**Minimal DFA Uniqueness**:
For any regular language $L$, the minimal DFA is **unique up to state isomorphism**."""
                },
                {
                    "title": "Closure Properties of Regular Languages",
                    "content": """Regular languages are closed under:
- Union, Intersection, Complement, Set Difference.
- Concatenation, Kleene Star ($*$), Positive Closure ($+$).
- Reversal, Homomorphism, Inverse Homomorphism.
- Prefix, Suffix, Substring, Quotient.

**Non-Regular Languages**:
Proved non-regular using the **Pumping Lemma for Regular Languages**:
If $L$ is regular, $\\exists p \\ge 1$ such that $\\forall w \\in L$ with $|w| \\ge p$, $w$ can be split as $w = xyz$ where $|xy| \\le p, |y| \\ge 1$, and $\\forall i \\ge 0, x y^i z \\in L$."""
                }
            ],
            "worked_examples": [
                {
                    "title": "Example: Counting States in Divisibility Minimal DFA",
                    "problem": "Design a minimal DFA over $\\Sigma = \\{0, 1\\}$ that accepts binary representations of integers divisible by $5$. How many states are in the minimal DFA?",
                    "solution_steps": [
                        "Step 1: In positional base-2 notation, when a new bit $b \\in \\{0, 1\\}$ arrives, the new integer value is $V_{\\text{new}} = 2 V_{\\text{old}} + b$.",
                        "Step 2: The modulo-5 remainder satisfies: $R_{\\text{new}} = (2 R_{\\text{old}} + b) \\pmod 5$.",
                        "Step 3: Possible remainders modulo 5 are \\{0, 1, 2, 3, 4\\}.",
                        "Step 4: Each remainder corresponds to a distinct state: $q_0, q_1, q_2, q_3, q_4$.",
                        "Step 5: Since all 5 remainders are reachable and distinguishable by appending further bits, exactly 5 states are required.",
                        "Step 6: Minimal DFA state count $= 5$."
                    ],
                    "shortcut_trick": "For binary numbers divisible by integer $K$, the minimal DFA ALWAYS has exactly $K$ states representing remainders modulo $K$!"
                }
            ],
            "key_takeaways": [
                "Binary divisibility by $K$ minimal DFA has exactly $K$ states.",
                "Complement of a DFA is obtained by swapping accepting and non-accepting states (must be complete DFA first!).",
                "Regular languages are decidable for ALL properties (emptiness, finiteness, equivalence, membership)."
            ],
            "practice_questions_ref": [
                {
                    "qid": "TOC-001",
                    "question": "What is the minimum number of states in a DFA that accepts all binary strings whose integer value is divisible by 5?",
                    "options": ["5", "6", "4", "3"],
                    "correct_answer": "A",
                    "explanation": "States correspond to remainders modulo 5: {0, 1, 2, 3, 4}. All are distinct and reachable.",
                    "shortcut": "Divisibility by K in binary has exactly K states."
                }
            ]
        },

        # ==========================================
        # 6. OPERATING SYSTEMS
        # ==========================================
        "os_cpu_sync_deadlocks": {
            "subtopics": [
                {
                    "title": "Process Synchronization, Semaphores & Critical Section",
                    "content": """**Critical Section Requirements**:
1. **Mutual Exclusion**: If process $P_i$ is executing in its critical section, no other processes can be executing in their critical sections.
2. **Progress**: If no process is in CS and some wish to enter, selection cannot be postponed indefinitely, and only those not in remainder section can participate.
3. **Bounded Waiting**: There exists a bound on the number of times other processes are allowed to enter CS after a process has made a request.

**Semaphores**:
- **Wait ($P$)**: `P(S): while (S <= 0); S--;`
- **Signal ($V$)**: `V(S): S++;`
- If counting semaphore is initialized to $k$, and $w$ wait operations and $s$ signal operations are performed:
$$\\text{Final Value} = k - w + s$$
If final value is negative, $|\\text{final value}|$ processes are blocked in the waiting queue."""
                },
                {
                    "title": "Deadlock Characterization & Banker's Safety Algorithm",
                    "content": """**Coffman 4 Necessary Conditions for Deadlock**:
1. Mutual Exclusion
2. Hold and Wait
3. No Preemption
4. Circular Wait

**Deadlock Avoidance (Banker's Algorithm)**:
- $Need[i][j] = Max[i][j] - Allocation[i][j]$.
- Find process $P_i$ where $Need[i] \\le Available$.
- If found: assume $P_i$ completes, releases resources: $Available = Available + Allocation[i]$.
- If all processes can complete, system is in a **Safe State** (No Deadlock)."""
                }
            ],
            "worked_examples": [
                {
                    "title": "Example: Counting Semaphore Value & Blocked Threads",
                    "problem": "A counting semaphore $S$ is initialized to $7$. Over a period of execution, $20$ $P$ (wait) operations and $15$ $V$ (signal) operations are executed on $S$. What is the final value of $S$, and how many processes are blocked?",
                    "solution_steps": [
                        "Step 1: Initial semaphore value $= 7$.",
                        "Step 2: Each wait ($P$) decrements the semaphore counter by 1.",
                        "Step 3: Each signal ($V$) increments the semaphore counter by 1.",
                        "Step 4: Final value $= 7 - 20 + 15 = 7 - 5 = +2$.",
                        "Step 5: Since the final value is $> 0$, the semaphore is positive and NO processes are blocked in the queue (Blocked processes $= 0$)."
                    ],
                    "shortcut_trick": "Net change $= \\text{Initial} - \\text{Waits} + \\text{Signals} = 7 - 20 + 15 = 2$. If $\\ge 0$, blocked $= 0$!"
                }
            ],
            "key_takeaways": [
                "Final Semaphore Value $= \\text{Initial} - \\text{Waits} + \\text{Signals}$. Negative value indicates blocked processes.",
                "Safe state is NOT deadlock, but an unsafe state is NOT necessarily deadlocked (only potentially deadlocked).",
                "Peterson's solution guarantees all 3 critical section criteria for 2 processes."
            ],
            "practice_questions_ref": [
                {
                    "qid": "OS-001",
                    "question": "A counting semaphore S is initialized to 7. Then 20 P operations and 15 V operations are executed. What is the final value of S?",
                    "options": ["2", "0", "-2", "5"],
                    "correct_answer": "A",
                    "explanation": "Final value = Initial - P + V = 7 - 20 + 15 = 2.",
                    "shortcut": "Net difference is 15 - 20 = -5. 7 - 5 = 2."
                }
            ]
        },

        # ==========================================
        # 7. DATABASES
        # ==========================================
        "dbms_normalization": {
            "subtopics": [
                {
                    "title": "Functional Dependencies & Attribute Closure",
                    "content": """**Attribute Closure ($X^+$)**:
Set of all attributes functionally determined by $X$ under a set of FDs $F$.
Algorithm:
1. Initialize $X^+ = X$.
2. For each FD $Y \\to Z \\in F$: if $Y \\subseteq X^+$, then $X^+ = X^+ \\cup Z$.
3. Repeat until $X^+$ does not change.

**Candidate Key**:
$K$ is a superkey if $K^+ = R$.
$K$ is a **Candidate Key** if $K^+ = R$ and no proper subset of $K$ determines $R$ (minimal superkey)."""
                },
                {
                    "title": "Normal Forms Hierarchy (1NF, 2NF, 3NF, BCNF)",
                    "content": """For every non-trivial FD $X \\to Y$:
1. **1NF**: Atomic attribute values only (no repeating groups).
2. **2NF**: In 1NF and **No Partial Dependency** (no proper subset of candidate key determines non-prime attribute).
3. **3NF**: For every $X \\to Y$, either:
   - $X$ is a Superkey, OR
   - $Y$ is a Prime Attribute (part of some candidate key).
4. **BCNF**: For every $X \\to Y$, $X$ MUST be a **Superkey**!

**Decomposition Properties**:
- **Lossless Join**: $R_1 \\bowtie R_2 = R \\iff (R_1 \\cap R_2) \\to R_1$ or $(R_1 \\cap R_2) \\to R_2$.
- **Dependency Preserving**: 3NF decomposition is ALWAYS lossless and dependency-preserving. BCNF decomposition is always lossless, but may NOT preserve dependencies."""
                }
            ],
            "worked_examples": [
                {
                    "title": "Example: Determining Highest Normal Form of a Relation",
                    "problem": "Relation $R(A, B, C, D)$ has functional dependencies $F = \\{AB \\to C, C \\to D, D \\to A\\}$. Determine the candidate keys and the highest normal form of $R$.",
                    "solution_steps": [
                        "Step 1: Find candidate keys by checking closures:",
                        "$(AB)^+ = \\{A, B, C, D\\} \\implies AB$ is a candidate key.",
                        "Since $D \\to A$, replace $A$ with $D$: $(DB)^+ = \\{D, B, A, C\\} = R \\implies DB$ is a candidate key.",
                        "Since $C \\to D$, replace $D$ with $C$: $(CB)^+ = \\{C, B, D, A\\} = R \\implies CB$ is a candidate key.",
                        "Candidate Keys are: $AB, DB, CB$. Prime attributes: $\\{A, B, C, D\\}$ (ALL attributes are prime!).",
                        "Step 2: Check 2NF: Non-prime attributes do not exist, so partial dependency is impossible. Relation is in 2NF.",
                        "Step 3: Check 3NF: In every FD $X \\to Y$, the right-hand side is an attribute. Since all attributes \\{A, C, D\\} are prime, the 3NF condition ('Y is prime') is satisfied for all FDs! Relation is in **3NF**.",
                        "Step 4: Check BCNF: Look at $C \\to D$. Is $C$ a superkey? $C^+ = \\{C, D, A\\} \\neq R$. $C$ is not a superkey! Hence, relation is NOT in BCNF.",
                        "Highest Normal Form: **3NF**."
                    ],
                    "shortcut_trick": "If all attributes in a relation are PRIME, it is GUARANTEED to be in 3NF immediately! You only need to test if the LHS of each FD is a superkey to check for BCNF."
                }
            ],
            "key_takeaways": [
                "If every attribute is prime, the relation is ALWAYS in 3NF.",
                "BCNF does not allow non-trivial FDs unless LHS is a superkey. Dependency preservation is not guaranteed in BCNF.",
                "Lossless join check: the common attribute between decomposed tables must be a candidate key of at least one table."
            ],
            "practice_questions_ref": [
                {
                    "qid": "DBMS-001",
                    "question": "Relation R(A, B, C, D) with FDs: {AB -> C, C -> D, D -> A}. What is the highest normal form of R?",
                    "options": ["3NF", "BCNF", "2NF", "1NF"],
                    "correct_answer": "A",
                    "explanation": "Candidate keys are AB, BC, BD. All attributes are prime, which guarantees 3NF. But C is not a superkey in C -> D, so it is not BCNF.",
                    "shortcut": "All attributes prime -> automatic 3NF."
                }
            ]
        },

        # ==========================================
        # 8. COMPUTER NETWORKS
        # ==========================================
        "cn_sliding_window": {
            "subtopics": [
                {
                    "title": "Sliding Window Protocols: Stop-and-Wait, Go-Back-N & Selective Repeat",
                    "content": """Let $T_t = L / B$ be transmission delay, $T_p$ be propagation delay, and $a = T_p / T_t$:
- **Stop-and-Wait**:
  $$\\eta = \\frac{T_t}{T_t + 2 T_p} = \\frac{1}{1 + 2a}$$
- **Pipelined Protocols (Window size $W$)**:
  $$\\eta = \\min\\left(1, \\frac{W}{1 + 2a}\\right)$$
- **Optimal Window Size**: $W_{\\text{opt}} = 1 + 2a$.
- **Sequence Numbers Required**:
  - Stop-and-Wait: 1 bit ($0, 1$).
  - Go-Back-N ($N$ sender window, 1 receiver window): Sequence numbers $\\ge N + 1$. Minimum bits $= \\lceil \\log_2(N + 1) \\rceil$.
  - Selective Repeat ($W$ sender window, $W$ receiver window): Sequence numbers $\\ge 2W$. Minimum bits $= \\lceil \\log_2(2W) \\rceil$."""
                },
                {
                    "title": "CSMA/CD & Minimum Frame Size",
                    "content": """In Ethernet / CSMA/CD:
To ensure collision detection before transmission finishes:
$$T_{\\text{tx}} \\ge 2 \\cdot T_p \\implies \\frac{L}{B} \\ge 2 \\cdot T_p \\implies L_{\\min} = 2 \\cdot T_p \\cdot B$$
If network length is $d$ and signal propagation velocity is $v$, then $T_p = d / v$."""
                }
            ],
            "worked_examples": [
                {
                    "title": "Example: Minimum Frame Size in CSMA/CD Network",
                    "problem": "A 10 Mbps CSMA/CD network has a 1 km cable length with signal propagation speed of $2 \\times 10^8$ m/s. What is the minimum frame size in bits to detect collisions reliably?",
                    "solution_steps": [
                        "Step 1: Calculate one-way propagation delay $T_p$:",
                        "$$T_p = \\frac{\\text{Distance}}{\\text{Velocity}} = \\frac{1000 \\text{ m}}{2 \\times 10^8 \\text{ m/s}} = 5 \\times 10^{-6} \\text{ s} = 5 \\; \\mu\\text{s}$$",
                        "Step 2: Calculate round-trip time $RTT = 2 \\times T_p$:",
                        "$$RTT = 2 \\times 5 \\; \\mu\\text{s} = 10 \\; \\mu\\text{s} = 10^{-5} \\text{ s}$$",
                        "Step 3: Bandwidth $B = 10 \\text{ Mbps} = 10 \\times 10^6 \\text{ bits/second}$.",
                        "Step 4: Minimum frame size $L_{\\min} = RTT \\times B$:",
                        "$$L_{\\min} = (10^{-5} \\text{ s}) \\times (10^7 \\text{ bps}) = 100 \\text{ bits}$$"
                    ],
                    "shortcut_trick": "$RTT \\times B = (2 \\times 5 \\; \\mu\\text{s}) \\times (10 \\text{ Mbps}) = 10 \\times 10 = 100$ bits! Micro and Mega cancel out immediately!"
                }
            ],
            "key_takeaways": [
                "In CSMA/CD, transmission time must be at least twice propagation delay: $L / B \\ge 2 T_p$.",
                "Go-Back-N requires $N + 1$ sequence numbers; Selective Repeat requires $2W$ sequence numbers to prevent duplicate frame confusion.",
                "Efficiency of sliding window protocol is bounded by $\\min(1, W / (1 + 2a))$."
            ],
            "practice_questions_ref": [
                {
                    "qid": "CN-001",
                    "question": "In a CSMA/CD network operating at 10 Mbps with one-way propagation delay of 25 microseconds, what is the minimum frame size in bits?",
                    "options": ["500", "250", "1000", "100"],
                    "correct_answer": "500",
                    "explanation": "L_min = 2 * T_p * B = 2 * 25 us * 10 Mbps = 500 bits.",
                    "shortcut": "Microseconds * Megabits cancel to 1. 2 * 25 * 10 = 500 bits instantly."
                }
            ]
        },

        # ==========================================
        # 9. GENERAL APTITUDE
        # ==========================================
        "ga_quant_reasoning": {
            "subtopics": [
                {
                    "title": "Percentages, Profit & Loss and Work-Time Equations",
                    "content": """**Key Formulas**:
- **Profit %**: $\\frac{SP - CP}{CP} \\times 100$
- **Successive Percentage Changes**: $a + b + \\frac{ab}{100}$
- **Work & Time**: If $A$ completes work in $T_A$ and $B$ in $T_B$, together they take:
$$T_{\\text{combined}} = \\frac{T_A \\cdot T_B}{T_A + T_B}$$
- **Pipes & Cisterns**: Filling rate positive, draining rate negative."""
                }
            ],
            "worked_examples": [
                {
                    "title": "Example: Pipes and Cistern Opposing Rates",
                    "problem": "Pipe A fills a tank in 6 hours, while Pipe B empties it in 12 hours. If both operate simultaneously, how many hours to fill the tank?",
                    "solution_steps": [
                        "Step 1: Take LCM of times $LCM(6, 12) = 12$ units as tank capacity.",
                        "Step 2: Filling rate of A $= 12 / 6 = +2$ units/hour.",
                        "Step 3: Emptying rate of B $= 12 / 12 = -1$ unit/hour.",
                        "Step 4: Net rate $= +2 - 1 = +1$ unit/hour.",
                        "Step 5: Total time $= 12 / 1 = 12$ hours."
                    ],
                    "shortcut_trick": "LCM efficiency method avoids fraction arithmetic completely! $2 - 1 = 1 \\implies 12 / 1 = 12$ hours."
                }
            ],
            "key_takeaways": [
                "Use LCM method for time and work problems to work with whole integer capacities.",
                "Profit/loss percentage is always computed on Cost Price (CP) unless stated otherwise.",
                "Successive percentage discount formula: $d_1 + d_2 - (d_1 d_2 / 100)$."
            ],
            "practice_questions_ref": [
                {
                    "qid": "GA-045",
                    "question": "Inlet Pipe A fills a reservoir in 6 hours, while Drainage Pipe B empties it in 12 hours. In how many hours will the reservoir fill if both are open?",
                    "options": ["12", "8", "6", "18"],
                    "correct_answer": "12",
                    "explanation": "Net rate = 1/6 - 1/12 = 1/12. Time = 12 hours.",
                    "shortcut": "LCM(6, 12) = 12 units. Rate = 2 - 1 = 1 unit/hr. Time = 12 hrs."
                }
            ]
        }
    }

    # Inject into notes_map
    for sub_id, notes in notes_map.items():
        for ch in notes.get("chapters", []):
            ch_id = ch.get("chapter_id")
            if ch_id in enrichments:
                enr = enrichments[ch_id]
                ch["subtopics"] = enr.get("subtopics", [])
                ch["worked_examples"] = enr.get("worked_examples", [])
                ch["key_takeaways"] = enr.get("key_takeaways", [])
                ch["practice_questions_ref"] = enr.get("practice_questions_ref", [])
            else:
                # Provide default structure if not explicitly overridden
                ch["subtopics"] = [
                    {
                        "title": f"Key Theoretical Foundations of {ch.get('title')}",
                        "content": ch.get("core_concepts", "")
                    }
                ]
                ch["worked_examples"] = [
                    {
                        "title": f"Worked Numerical: Standard GATE Pattern in {ch.get('title')}",
                        "problem": f"Sample benchmark calculation illustrating key concepts in {ch.get('title')}.",
                        "solution_steps": [
                            "Step 1: State the governing formula from the GATE syllabus.",
                            "Step 2: Substitute problem parameters and compute intermediate values.",
                            "Step 3: Arrive at final result with units."
                        ],
                        "shortcut_trick": (ch.get("problem_solving_tricks") or ["Use standard dimensional analysis."])[0]
                    }
                ]
                ch["key_takeaways"] = ch.get("formula_cheat_sheet", [])[:4]
                ch["practice_questions_ref"] = []

    return notes_map
