"""
notes_generator.py
Generates comprehensive, textbook-level notes for all 11 GATE CS subjects
based on CS_GATE2027_Syllabus.pdf and standard reference textbooks.
"""

def generate_all_notes():
    notes_map = {}
    
    # 1. Engineering Mathematics & Discrete Mathematics
    notes_map["discrete_engg_math"] = {
        "subject_id": "discrete_engg_math",
        "subject_name": "Engineering Mathematics & Discrete Mathematics",
        "code": "EM-DM",
        "weightage": "15 Marks",
        "overview": "Engineering Mathematics and Discrete Mathematics form the mathematical backbone of Computer Science, carrying 15 marks in GATE CS. It tests rigorous mathematical reasoning, combinatorial counting, algebraic structures, linear transformations, and calculus.",
        "textbook_sources": [
            "Kenneth H. Rosen - Discrete Mathematics and Its Applications (7th/8th Ed)",
            "B.S. Grewal - Higher Engineering Mathematics",
            "Gilbert Strang - Linear Algebra and Its Applications"
        ],
        "chapters": [
            {
                "chapter_id": "dm_logic",
                "title": "Mathematical Logic & Predicate Calculus",
                "core_concepts": """### 1. Propositional Logic
- **Proposition**: A declarative statement that is either True (T) or False (F), but not both.
- **Logical Connectives**: Negation (~), Conjunction (^), Disjunction (v), Implication (->), Biconditional (<->).
- **Truth Table Properties**:
  - $p \\to q \\equiv \\neg p \\lor q$
  - Contrapositive: $\\neg q \\to \\neg p \\equiv p \\to q$ (Logically Equivalent)
  - Converse: $q \\to p$ (NOT logically equivalent to $p \\to q$)
  - Inverse: $\\neg p \\to \\neg q$ (NOT logically equivalent to $p \\to q$)
- **Tautology**: A compound proposition that is always True regardless of the truth values of its proposition variables. E.g., $(p \\to q) \\lor (q \\to p)$.
- **Contradiction**: A compound proposition that is always False. E.g., $p \\land \\neg p$.
- **First-Order Predicate Logic**:
  - Universal Quantifier ($\\forall x$): True if $P(x)$ is true for ALL $x$ in domain.
  - Existential Quantifier ($\\exists x$): True if $P(x)$ is true for AT LEAST ONE $x$ in domain.
  - De Morgan's Laws for Quantifiers:
    $$\\neg (\\forall x P(x)) \\equiv \\exists x \\neg P(x)$$
    $$\\neg (\\exists x P(x)) \\equiv \\forall x \\neg P(x)$$""",
                "formula_cheat_sheet": [
                    "p -> q == ~p v q",
                    "~(p -> q) == p ^ ~q",
                    "p <-> q == (p -> q) ^ (q -> p)",
                    "Distributive: p ^ (q v r) == (p ^ q) v (p ^ r)",
                    "Resolution Rule: (p v q) ^ (~p v r) => (q v r)"
                ],
                "problem_solving_tricks": [
                    "To test if a formula is a tautology, try to make it FALSE. For implication A -> B, set A=True and B=False. If no consistent assignment exists, it is a tautology!",
                    "When negating 'All cats love milk', negate the quantifier and the predicate: 'There exists a cat that does not love milk'."
                ],
                "common_gate_traps": [
                    "Confusing (~p -> q) with ~(p -> q).",
                    "Assuming 'All x (P(x) v Q(x))' implies '(All x P(x)) v (All x Q(x))' - this is FALSE!"
                ]
            },
            {
                "chapter_id": "dm_sets_relations_groups",
                "title": "Sets, Relations, Lattices and Group Theory",
                "core_concepts": """### 1. Relations
Let $R \\subseteq A \\times A$ where $|A| = n$:
- **Reflexive**: $\\forall a \\in A, (a, a) \\in R$. Number of reflexive relations = $2^{n(n-1)}$.
- **Symmetric**: $(a, b) \\in R \\implies (b, a) \\in R$. Number of symmetric relations = $2^{n(n+1)/2}$.
- **Antisymmetric**: $(a, b) \\in R \\land (b, a) \\in R \\implies a = b$. Number = $2^n \\cdot 3^{n(n-1)/2}$.
- **Equivalence Relation**: Reflexive, Symmetric, and Transitive. Partitions $A$ into disjoint equivalence classes.
- **Partial Order (Poset)**: Reflexive, Antisymmetric, and Transitive. Represented by Hasse diagrams.

### 2. Lattices
- A Poset $(L, \\le)$ is a **Lattice** if every pair of elements $a, b \\in L$ has a unique **Least Upper Bound (LUB / join $\\lor$)** and a unique **Greatest Lower Bound (GLB / meet $\\land$)**.
- **Distributive Lattice**: Meets and joins distribute over each other: $a \\land (b \\lor c) = (a \\land b) \\lor (a \\land c)$.
- **Complemented Lattice**: Has elements 0 (least) and 1 (greatest), and every element $a$ has a complement $a'$ such that $a \\lor a' = 1$ and $a \\land a' = 0$.
- **Boolean Algebra**: A complemented distributive lattice. Must have $2^k$ elements!

### 3. Group Theory
- **Semigroup**: Closed and Associative.
- **Monoid**: Semigroup with an Identity element.
- **Group**: Monoid where every element has an Inverse.
- **Abelian Group**: Group where operation is Commutative ($a * b = b * a$).
- **Lagrange's Theorem**: The order of any subgroup $H$ divides the order of a finite group $G$: $|H| \\mid |G|$.""",
                "formula_cheat_sheet": [
                    "Total relations on set of size n: 2^(n^2)",
                    "Reflexive relations: 2^(n(n-1))",
                    "Symmetric relations: 2^(n(n+1)/2)",
                    "Reflexive + Symmetric: 2^(n(n-1)/2)",
                    "Number of elements in a finite Boolean algebra: always a power of 2 (2^k)"
                ],
                "problem_solving_tricks": [
                    "To verify a Hasse diagram is a lattice: check if any pair has two non-comparable minimal upper bounds. If so, LUB is not unique, so it's NOT a lattice!",
                    "Order of an element in a group must divide the order of the group."
                ],
                "common_gate_traps": [
                    "A poset with 6 elements CANNOT be a Boolean algebra because 6 is not a power of 2.",
                    "Confusing asymmetric with antisymmetric relations."
                ]
            },
            {
                "chapter_id": "dm_graph_theory",
                "title": "Graph Theory: Connectivity, Planarity and Coloring",
                "core_concepts": """### 1. Fundamental Graph Theorems
- **Handshaking Lemma**: In any graph $G = (V, E)$, the sum of degrees of all vertices equals twice the number of edges:
  $$\\sum_{v \\in V} \\text{deg}(v) = 2|E|$$
  *Corollary*: The number of vertices with odd degree is ALWAYS even.
- **Eulerian Graphs**: Connected graph has an Eulerian Circuit (traverses every edge once and returns) iff EVERY vertex has EVEN degree.
- **Hamiltonian Graphs**: Contains a cycle visiting every vertex exactly once (NP-complete to determine).
- **Planar Graphs & Euler's Formula**:
  For any connected planar graph with $V$ vertices, $E$ edges, and $R$ regions/faces:
  $$V - E + R = 2$$
  *Planarity bounds*: If $V \\ge 3$, then $E \\le 3V - 6$. For triangle-free planar graphs: $E \\le 2V - 4$.
- **Graph Coloring**:
  - A graph is 2-colorable $\\iff$ it is Bipartite $\\iff$ contains NO odd-length cycles.
  - Complete graph $K_n$ has chromatic number $\\chi(K_n) = n$.
  - Tree has $\\chi(T) = 2$ ($V \\ge 2$).""",
                "formula_cheat_sheet": [
                    "Sum of degrees = 2 * |E|",
                    "Euler Formula: V - E + R = 2",
                    "Max edges in planar graph: E <= 3V - 6",
                    "Max edges in bipartite graph: |V|^2 / 4",
                    "Chromatic number of bipartite graph: 2"
                ],
                "problem_solving_tricks": [
                    "If a problem asks if a graph is bipartite: run BFS and check if any edge connects two vertices at the same BFS level. If yes, odd cycle exists -> not bipartite!",
                    "Kuratsowski's Theorem: A graph is planar iff it does not contain a subgraph homeomorphic to K_5 or K_{3,3}."
                ],
                "common_gate_traps": [
                    "Assuming every planar graph has E <= 3V - 6 without checking V >= 3.",
                    "Confusing Hamiltonian path (visits every vertex) with Eulerian path (visits every edge)."
                ]
            },
            {
                "chapter_id": "la_calculus_prob",
                "title": "Linear Algebra, Calculus & Probability",
                "core_concepts": """### 1. Linear Algebra
- **Matrix Properties**:
  - $\\text{det}(A \\cdot B) = \\text{det}(A) \\cdot \\text{det}(B)$
  - $\\text{det}(k \\cdot A) = k^n \\cdot \\text{det}(A)$ for an $n \\times n$ matrix.
  - $\\text{Trace}(A) = \\sum_{i=1}^n \\lambda_i$ (Sum of eigenvalues).
  - $\\text{det}(A) = \\prod_{i=1}^n \\lambda_i$ (Product of eigenvalues).
- **Cayley-Hamilton Theorem**: Every square matrix satisfies its own characteristic equation: $P(A) = 0$.
- **System of Equations ($AX = B$)**:
  - Unique Solution: $\\text{rank}(A) = \\text{rank}(A|B) = n$.
  - Infinitely Many Solutions: $\\text{rank}(A) = \\text{rank}(A|B) < n$.
  - Inconsistent (No Solution): $\\text{rank}(A) < \\text{rank}(A|B)$.

### 2. Calculus
- **Limits**: $\\lim_{x \\to 0} \\frac{\\sin x}{x} = 1$, $\\lim_{x \\to 0} (1 + x)^{1/x} = e$.
- **Mean Value Theorem (Lagrange)**: If $f(x)$ is continuous on $[a, b]$ and differentiable on $(a, b)$, $\\exists c \\in (a, b)$ such that $f'(c) = \\frac{f(b) - f(a)}{b - a}$.
- **Maxima & Minima**: Critical point $f'(c) = 0$. If $f''(c) < 0 \\implies$ Local Maximum; if $f''(c) > 0 \\implies$ Local Minimum.

### 3. Probability
- **Bayes' Theorem**:
  $$P(A_i | B) = \\frac{P(B | A_i) P(A_i)}{\\sum_j P(B | A_j) P(A_j)}$$
- **Distributions**:
  - **Poisson**: $P(X = k) = \\frac{\\lambda^k e^{-\\lambda}}{k!}$, $\\text{Mean} = \\lambda$, $\\text{Variance} = \\lambda$.
  - **Exponential**: $f(x) = \\lambda e^{-\\lambda x}$, $\\text{Mean} = 1/\\lambda$, Memoryless property: $P(X > s + t | X > s) = P(X > t)$.""",
                "formula_cheat_sheet": [
                    "Trace(A) = sum of eigenvalues",
                    "Det(A) = product of eigenvalues",
                    "Eigenvalues of A^k are lambda_i^k",
                    "Poisson Distribution: E[X] = Var(X) = lambda",
                    "Exponential: Memoryless P(X > s+t | X > s) = P(X > t)"
                ],
                "problem_solving_tricks": [
                    "To find A^100 or A^-1, use Cayley-Hamilton to express high powers in terms of lower powers.",
                    "If a 3x3 matrix has rows that sum to a constant S, then S is GUARANTEED to be an eigenvalue with eigenvector [1, 1, 1]^T!"
                ],
                "common_gate_traps": [
                    "Forgetting that det(k*A) = k^n * det(A), NOT k * det(A).",
                    "Assuming non-singular implies symmetric."
                ]
            }
        ]
    }
    
    # 2. Digital Logic
    notes_map["digital_logic"] = {
        "subject_id": "digital_logic",
        "subject_name": "Digital Logic",
        "code": "DL",
        "weightage": "5-7 Marks",
        "overview": "Digital Logic forms the hardware foundation of computation, covering Boolean minimization, combinational building blocks, clocked sequential systems, counters, and binary arithmetic.",
        "textbook_sources": [
            "M. Morris Mano & Michael Ciletti - Digital Design (5th Edition)",
            "R.P. Jain - Modern Digital Electronics"
        ],
        "chapters": [
            {
                "chapter_id": "dl_boolean_combinational",
                "title": "Boolean Algebra & Combinational Circuits",
                "core_concepts": """### 1. Boolean Minimization
- **Canonical Forms**: Sum of Products (SOP - Minterms $\\Sigma m$), Product of Sums (POS - Maxterms $\\Pi M$).
- **Implicant Definitions**:
  - *Implicant*: Any product term covering 1 or more minterms.
  - *Prime Implicant (PI)*: A maximal rectangular group of $2^k$ adjacent minterms that cannot be combined with any other group.
  - *Essential Prime Implicant (EPI)*: A PI that covers at least one minterm not covered by any other PI.
- **Multiplexers (MUX)**:
  - $2^n$-to-1 MUX has $n$ select lines.
  - An arbitrary $n$-variable Boolean function can be implemented using a $2^{n-1}$-to-1 MUX by connecting $n-1$ variables to select lines and the remaining variable ($x, \\bar{x}, 0, 1$) to data inputs (Shannon's Expansion Theorem).
- **Adders & Carry Propagation**:
  - Full Adder: $\\text{Sum} = A \\oplus B \\oplus C_{\\text{in}}$, $\\text{Carry} = AB + BC_{\\text{in}} + AC_{\\text{in}}$.
  - Ripple Carry Adder (RCA): Carry ripples sequentially: Delay $= (n - 1) t_{\\text{carry}} + t_{\\text{sum}}$.
  - Carry Lookahead Adder (CLA): Uses Carry Generate $G_i = A_i B_i$ and Carry Propagate $P_i = A_i \\oplus B_i$ for $O(1)$ carry evaluation.""",
                "formula_cheat_sheet": [
                    "Full Adder Sum = A ^ B ^ Cin",
                    "Full Adder Carry = AB + BCin + ACin",
                    "Carry Generate Gi = Ai * Bi",
                    "Carry Propagate Pi = Ai ^ Bi",
                    "Total MUX of size 2-to-1 needed for 2^n-to-1 MUX = 2^n - 1"
                ],
                "problem_solving_tricks": [
                    "Shannon's Expansion: F(x1, x2, ..., xn) = x1 * F(1, x2, ..., xn) + x1' * F(0, x2, ..., xn).",
                    "XOR gate is an inverter when one input is tied to 1; it acts as a buffer when tied to 0."
                ],
                "common_gate_traps": [
                    "Assuming all prime implicants in a minimal cover are essential.",
                    "Calculating RCA delay as n * (t_sum + t_carry) instead of (n-1)*t_carry + t_sum."
                ]
            },
            {
                "chapter_id": "dl_sequential_circuits",
                "title": "Sequential Logic, Counters & FSMs",
                "core_concepts": """### 1. Latches & Flip-Flops
- **Characteristic Equations**:
  - **SR Flip-Flop**: $Q_{n+1} = S + R' Q_n$ (Invalid when $SR = 1$)
  - **JK Flip-Flop**: $Q_{n+1} = J Q_n' + K' Q_n$ (Overcomes invalid state: toggles when $J = K = 1$)
  - **D Flip-Flop**: $Q_{n+1} = D$ (Transparent data storage)
  - **T Flip-Flop**: $Q_{n+1} = T \\oplus Q_n$ (Frequency divider when $T = 1$)
- **Race-Around Condition**:
  Occurs in level-triggered JK flip-flops when $J = K = 1$ and pulse width $t_p > t_{pd}$ (propagation delay of flip-flop). Prevented by:
  1. Master-Slave flip-flop configuration.
  2. Edge-triggered flip-flops.

### 2. Counters
- **Asynchronous (Ripple) Counter**: Output of one flip-flop clocks the next flip-flop. Clock delay accumulates: $T_{\\text{total}} = n \\cdot t_{pd}$. Max operating frequency $f_{\\max} = \\frac{1}{n \\cdot t_{pd}}$.
- **Synchronous Counter**: Common clock connected simultaneously to all flip-flops. $f_{\\max} = \\frac{1}{t_{pd} + t_{\\text{logic}}}$.
- **Ring Counter vs Johnson Counter**:
  - $n$-bit Ring Counter has $n$ states (Mod-n).
  - $n$-bit Johnson (Twisted Ring) Counter has $2n$ states (Mod-2n).

### 3. Number Systems & IEEE 754
- **2's Complement Range** for $n$ bits: $[-2^{n-1}, +2^{n-1} - 1]$.
- **Overflow Detection**: Occurs when adding two numbers of same sign yields result with opposite sign:
  $$\\text{Overflow} = C_{\\text{in}} \\oplus C_{\\text{out}} \\text{ of the sign bit}$$
- **IEEE 754 Single Precision (32-bit)**:
  - 1 sign bit ($S$), 8 exponent bits ($E$, bias 127), 23 mantissa bits ($M$).
  - Value $= (-1)^S \\times (1.M) \\times 2^{E - 127}$.""",
                "formula_cheat_sheet": [
                    "JK Characteristic: Q+ = J*Q' + K'*Q",
                    "T Characteristic: Q+ = T ^ Q",
                    "Mod-N Ripple Counter: f_out = f_in / N",
                    "n-bit Ring Counter states = n; Johnson Counter states = 2n",
                    "IEEE 754 Single Precision bias = 127; Double Precision bias = 1023"
                ],
                "problem_solving_tricks": [
                    "To find sequence of counter: Write current state (Q1 Q0), determine flip-flop inputs (J, K or D or T), evaluate next state from characteristic table, cycle repeats.",
                    "If clock is connected to positive edge and /Q is connected to clock of next stage, it counts UP; if Q is connected to clock, it counts DOWN."
                ],
                "common_gate_traps": [
                    "Confusing Johnson counter states (2n) with Ring counter states (n).",
                    "Forgetting to check for unused states lock-out in counter designs."
                ]
            }
        ]
    }
    
    # 3. Computer Organization and Architecture
    notes_map["computer_organization"] = {
        "subject_id": "computer_organization",
        "subject_name": "Computer Organization and Architecture",
        "code": "COA",
        "weightage": "8-10 Marks",
        "overview": "COA explores the hardware-software boundary: how instructions execute, memory hierarchies, cache mathematics, pipelined execution, hazards, and high-speed I/O.",
        "textbook_sources": [
            "Carl Hamacher - Computer Organization and Embedded Systems",
            "David Patterson & John Hennessy - Computer Organization and Design",
            "William Stallings - Computer Organization and Architecture"
        ],
        "chapters": [
            {
                "chapter_id": "coa_cache_memory",
                "title": "Memory Hierarchy, Cache Mapping & AMAT",
                "core_concepts": """### 1. Cache Organization & Address Mapping
For a 32-bit physical address space:
- **Direct Mapped Cache**:
  - Address Breakdown: `[ TAG | SET/LINE INDEX | WORD/BYTE OFFSET ]`
  - Block/Line Offset bits $= \\log_2(\\text{Block Size})$
  - Line Index bits $= \\log_2(\\text{Number of Cache Lines})$
  - Tag bits $= \\text{Address bits} - \\text{Index bits} - \\text{Offset bits}$
- **Fully Associative Cache**:
  - Block can be placed in ANY cache line.
  - No Index bits! Address Breakdown: `[ TAG | WORD OFFSET ]`
  - Tag bits $= \\text{Address bits} - \\text{Offset bits}$
- **k-Way Set-Associative Cache**:
  - Cache is divided into Sets, each set contains $k$ lines.
  - Number of Sets $= \\frac{\\text{Total Cache Lines}}{k} = \\frac{\\text{Cache Size}}{k \\times \\text{Block Size}}$
  - Set Index bits $= \\log_2(\\text{Number of Sets})$

### 2. Cache Performance & AMAT
- **Average Memory Access Time (AMAT)**:
  $$\\text{AMAT} = T_{\\text{cache}} + (1 - h) \\times T_{\\text{miss\\_penalty}}$$
- **Two-Level Cache Hierarchy**:
  $$\\text{AMAT} = T_{L1} + (1 - h_1) \\times [T_{L2} + (1 - h_2) \\times T_{\\text{main\\_memory}}]$$
- **Write Policies**:
  - *Write-Through*: Updates both cache and main memory simultaneously (uses write buffer).
  - *Write-Back*: Updates only cache; written to memory only when block is evicted (requires **Dirty Bit**).""",
                "formula_cheat_sheet": [
                    "Number of Sets = Cache Size / (k * Block Size)",
                    "Offset bits = log2(Block Size)",
                    "Set bits = log2(Number of Sets)",
                    "Tag bits = Physical Address bits - Set bits - Offset bits",
                    "AMAT = T_hit + Miss_Rate * Miss_Penalty"
                ],
                "problem_solving_tricks": [
                    "Tag Directory Size Calculation: Tag Directory = (Number of Lines) * (Tag bits + Valid bit + Dirty bit + Replacement bits).",
                    "LRU in k-way set associative requires ceil(log2(k)) bits per line for tree pseudo-LRU or k*(k-1)/2 matrix bits."
                ],
                "common_gate_traps": [
                    "Confusing total cache lines with number of sets in set-associative cache.",
                    "Forgetting that block size determines offset bits, which applies equally across all mapping techniques."
                ]
            },
            {
                "chapter_id": "coa_pipelining",
                "title": "Instruction Pipelining & Hazard Analysis",
                "core_concepts": """### 1. Pipeline Basics & Speedup
- An $n$-stage pipeline processes multiple instructions concurrently.
- **Clock Cycle Time**:
  $$\\tau = \\max(\\text{stage delays}) + t_{\\text{latch}}$$
- **Time to execute $N$ instructions**:
  $$T_k = [k + (N - 1)] \\cdot \\tau$$
- **Ideal Speedup ($S$)** over non-pipelined system:
  $$S = \\frac{N \\cdot k \\cdot \\tau}{[k + (N - 1)] \\cdot \\tau} \\xrightarrow{N \\to \\infty} k$$

### 2. Pipeline Hazards
1. **Structural Hazards**: Hardware resource conflict (e.g., single memory port for Instruction Fetch and Data access). Resolved by adding duplicate hardware or inserting bubbles.
2. **Data Hazards**: Instruction depends on result of a previous instruction still in the pipeline.
   - **RAW (Read After Write / True Data Dependency)**: Must be resolved by Operand Forwarding (bypassing) or stalls.
   - **WAR (Write After Read / Anti-dependency)**: Avoided in in-order pipelines.
   - **WAW (Write After Write / Output dependency)**.
3. **Control Hazards (Branch Hazards)**: Caused by conditional branches.
   - Penalty $= (\\text{Branch Target Calculation Stage} - 1)$ cycles.
   - Reduced by Branch Prediction (Static 1-bit, Dynamic 2-bit saturating counter) and Delayed Branching.""",
                "formula_cheat_sheet": [
                    "Pipeline Cycle time = max(Stage Delays) + Latch Delay",
                    "Time for N instructions in k stages = (k + N - 1) * Clock_Cycle",
                    "Ideal Speedup S = k (number of stages)",
                    "Speedup with stalls = Ideal CPI / (1 + Stalls per instruction)",
                    "Branch Penalty = Branch Resolution Stage - 1"
                ],
                "problem_solving_tricks": [
                    "With operand forwarding, data is forwarded directly from EX/MEM or MEM/WB pipeline registers to the EX stage of the dependent instruction, eliminating 1 or 2 stalls.",
                    "Load-Use data hazard CANNOT be fully eliminated by forwarding alone: it always requires at least 1 stall cycle!"
                ],
                "common_gate_traps": [
                    "Assuming forwarding eliminates all stalls (Load-Use data hazard still needs 1 stall).",
                    "Forgetting the register latch delay when computing clock period."
                ]
            }
        ]
    }
    
    # 4. Programming and Data Structures
    notes_map["programming_data_structures"] = {
        "subject_id": "programming_data_structures",
        "subject_name": "Programming and Data Structures",
        "code": "PDS",
        "weightage": "10-12 Marks",
        "overview": "PDS covers low-level programming constructs in C (pointers, scopes, arrays, recursion) along with core linear and non-linear data structures (stacks, queues, trees, heaps, graphs).",
        "textbook_sources": [
            "Brian W. Kernighan & Dennis M. Ritchie - The C Programming Language",
            "Thomas H. Cormen (CLRS) - Introduction to Algorithms"
        ],
        "chapters": [
            {
                "chapter_id": "pds_c_pointers_recursion",
                "title": "C Language: Pointers, Scoping & Recursion",
                "core_concepts": """### 1. Pointer Mechanics & Arithmetic
- `int *p = &x;` -> `p` holds address of `x`; `*p` dereferences value.
- `int arr[5] = {10, 20, 30, 40, 50};`
  - `arr` decays to `&arr[0]`.
  - `arr + 1` points to `arr[1]` (advances by `sizeof(int)` bytes).
  - `&arr + 1` advances by the ENTIRE array size (`5 * sizeof(int)` bytes).
- **Pointer to Pointer**: `int **pp = &p;` -> `**pp` accesses `x`.
- **Function Pointers**: `int (*fp)(int, int) = &add;` allows passing callbacks.

### 2. Storage Classes & Scope
- **Automatic (`auto`)**: Local stack variable, destroyed upon function exit.
- **Static (`static`)**: Retains value across function calls, initialized only ONCE in data segment.
- **Register (`register`)**: Suggests CPU register storage; cannot take address using `&`.
- **Extern (`extern`)**: Global declaration defined in another compilation unit.

### 3. Recursion & Call Stack
- Each recursive call creates a new **Activation Record (Stack Frame)** containing parameters, local variables, return address, and saved registers.
- Tail Recursion: Recursive call is the last statement executed; can be optimized by compilers into a loop with $O(1)$ stack space.""",
                "formula_cheat_sheet": [
                    "arr[i] == *(arr + i) == i[arr]",
                    "*(p++) dereferences original address, then increments pointer",
                    "(*p)++ increments the value pointed to by p",
                    "*++p increments pointer first, then dereferences",
                    "Row-Major 2D: Address(A[i][j]) = Base + ((i - L1)*N2 + (j - L2)) * Element_Size"
                ],
                "problem_solving_tricks": [
                    "To trace pointer expressions like `*p++`, break down operator precedence: postfix `++` has higher precedence than `*`, but yields the un-incremented pointer to `*`.",
                    "Static variables preserve values between recursive invocations!"
                ],
                "common_gate_traps": [
                    "Assuming `sizeof(arr)` is pointer size when declared in the same scope (it is the full array byte size!).",
                    "Dangling pointer after calling `free(p)` without setting `p = NULL`."
                ]
            },
            {
                "chapter_id": "pds_trees_heaps",
                "title": "Trees, Binary Search Trees & Binary Heaps",
                "core_concepts": """### 1. Binary Tree Properties
For a binary tree with $n$ nodes and height $h$ (root at height 0):
- Maximum nodes at level $l = 2^l$.
- Maximum total nodes for height $h = 2^{h+1} - 1$.
- Minimum height for $n$ nodes $= \\lceil \\log_2(n + 1) \\rceil - 1$.
- **Strict (Full) Binary Tree**: Every node has either 0 or 2 children.
  *Property*: Number of leaf nodes $L = I + 1$ (where $I$ is internal nodes).

### 2. Binary Search Tree (BST)
- Left subtree keys $<$ Root key $<$ Right subtree keys.
- **In-order traversal of a BST ALWAYS visits keys in ascending sorted order.**
- Search, Insertion, Deletion:
  - Best/Average Case: $O(\\log n)$.
  - Worst Case (Skewed Tree): $O(n)$.
- Deletion cases:
  1. Leaf node: simply remove.
  2. Node with 1 child: replace with child.
  3. Node with 2 children: replace with In-order Successor (minimum of right subtree) or In-order Predecessor.

### 3. Binary Heaps
- **Complete Binary Tree** satisfying heap property (Min-Heap: Parent $\\le$ Children; Max-Heap: Parent $\\ge$ Children).
- Array Representation: Root at index 0. Left child at $2i + 1$, Right child at $2i + 2$, Parent at $\\lfloor (i - 1)/2 \\rfloor$.
- **Build-Heap** from unsorted array runs in **$O(n)$ time** (NOT $O(n \\log n)$).
- Insert and Extract-Min/Max run in $O(\\log n)$ time.""",
                "formula_cheat_sheet": [
                    "Full Binary Tree leaf count: L = I + 1",
                    "Max nodes in binary tree of height h: 2^(h+1) - 1",
                    "Build-Heap time complexity: O(n)",
                    "Heapify time complexity: O(log n)",
                    "Array index of parent: floor((i - 1) / 2)"
                ],
                "problem_solving_tricks": [
                    "To reconstruct a unique binary tree, you MUST have In-order traversal PLUS either Pre-order or Post-order traversal.",
                    "Level-order traversal of a complete binary tree corresponds exactly to contiguous array indices."
                ],
                "common_gate_traps": [
                    "Pre-order + Post-order DOES NOT yield a unique binary tree unless the tree is strictly full.",
                    "Confusing O(n) Build-Heap with n successive inserts O(n log n)."
                ]
            }
        ]
    }
    
    # 5. Algorithms
    notes_map["algorithms"] = {
        "subject_id": "algorithms",
        "subject_name": "Algorithms",
        "code": "ALGO",
        "weightage": "7-9 Marks",
        "overview": "Algorithms focuses on designing efficient solutions, formal asymptotic bounds, divide-and-conquer recurrences, greedy paradigms, dynamic programming, and fundamental graph traversals.",
        "textbook_sources": [
            "Thomas H. Cormen, Charles Leiserson, Ronald Rivest, Clifford Stein (CLRS) - Introduction to Algorithms"
        ],
        "chapters": [
            {
                "chapter_id": "algo_asymptotics_greedy_dp",
                "title": "Asymptotic Analysis, Greedy & Dynamic Programming",
                "core_concepts": """### 1. Asymptotic Notations
- $f(n) = O(g(n)) \\iff \\exists c > 0, n_0 > 0$ such that $f(n) \\le c \\cdot g(n), \\forall n \\ge n_0$. (Upper bound)
- $f(n) = \\Omega(g(n)) \\iff \\exists c > 0, n_0 > 0$ such that $f(n) \\ge c \\cdot g(n), \\forall n \\ge n_0$. (Lower bound)
- $f(n) = \\Theta(g(n)) \\iff f(n) = O(g(n))$ and $f(n) = \\Omega(g(n))$. (Tight bound)
- Standard Growth Hierarchy:
  $$1 < \\log(\\log n) < \\log n < \\sqrt{n} < n < n \\log n < n^2 < n^3 < 2^n < n! < n^n$$

### 2. Master Theorem for Recurrences
$$T(n) = a T(n/b) + f(n), \\quad a \\ge 1, b > 1$$
Compare $f(n)$ with $n^{\\log_b a}$:
- **Case 1**: $f(n) = O(n^{\\log_b a - \\epsilon}) \\implies T(n) = \\Theta(n^{\\log_b a})$.
- **Case 2**: $f(n) = \\Theta(n^{\\log_b a} \\log^k n) \\implies T(n) = \\Theta(n^{\\log_b a} \\log^{k+1} n)$.
- **Case 3**: $f(n) = \\Omega(n^{\\log_b a + \\epsilon})$ and regularity condition holds $\\implies T(n) = \\Theta(f(n))$.

### 3. Dynamic Programming vs Greedy
- **Greedy Strategy**: Makes the locally optimal choice at each step (e.g., Fractional Knapsack, Huffman Coding, Dijkstra, Kruskal).
- **Dynamic Programming**: Solves overlapping subproblems with optimal substructure by memoization or bottom-up tabulation:
  - 0/1 Knapsack: $O(n W)$ pseudo-polynomial time.
  - Longest Common Subsequence (LCS): $O(m n)$ time.
  - Matrix Chain Multiplication: $O(n^3)$ time.""",
                "formula_cheat_sheet": [
                    "Master Theorem: T(n) = aT(n/b) + Theta(n^k log^p n)",
                    "If log_b(a) > k => Theta(n^(log_b a))",
                    "If log_b(a) == k => Theta(n^k log^(p+1) n)",
                    "If log_b(a) < k => Theta(n^k log^p n)",
                    "0/1 Knapsack: O(nW) time, O(nW) space"
                ],
                "problem_solving_tricks": [
                    "When comparing exotic growth functions like $n^{\\log n}$ vs $2^{\\sqrt{n}}$, take natural log of both sides!",
                    "Fractional knapsack is solved greedily by sorting value/weight ratio in decreasing order."
                ],
                "common_gate_traps": [
                    "Applying Master Theorem when $b \\le 1$ or when $a$ is not constant.",
                    "Thinking 0/1 Knapsack can be solved greedily."
                ]
            },
            {
                "chapter_id": "algo_graphs",
                "title": "Graph Algorithms: Traversals, MST & Shortest Paths",
                "core_concepts": """### 1. Traversals: BFS & DFS
- **Breadth-First Search (BFS)**: Uses Queue. Finds shortest path in unweighted graphs in $O(V + E)$ time. Produces Tree and Cross edges.
- **Depth-First Search (DFS)**: Uses Stack / Recursion. Runs in $O(V + E)$ time.
  *Edge Classification in DFS*:
  - **Tree Edges**: Visited first time.
  - **Back Edges**: Point to an ancestor -> **Indicate a CYCLE!**
  - **Forward Edges**: Point to a non-child descendant.
  - **Cross Edges**: Point to previously visited nodes in different subtree.
  - A directed graph is a DAG $\\iff$ DFS yields NO Back Edges.

### 2. Minimum Spanning Tree (MST)
- Graph must be connected and undirected. MST has $V$ vertices and $V - 1$ edges.
- **Kruskal's Algorithm**: Greedy on edges. Sorts edges, uses Disjoint Set Union (Union-Find) to detect cycles. Time: $O(E \\log E)$.
- **Prim's Algorithm**: Greedy on vertices. Grows a cut using Min-Heap. Time: $O(E + V \\log V)$ with Fibonacci heap.

### 3. Shortest Path Algorithms
- **Dijkstra's Algorithm**: Single-Source Shortest Path (SSSP) for **non-negative** edge weights. Greedy. Time: $O((V + E) \\log V)$.
- **Bellman-Ford Algorithm**: SSSP that handles **negative edge weights** and detects negative weight cycles. Dynamic Programming. Runs in $O(V \\cdot E)$ time.
- **Floyd-Warshall Algorithm**: All-Pairs Shortest Path (APSP). DP formulation $D_{ij}^{(k)} = \\min(D_{ij}^{(k-1)}, D_{ik}^{(k-1)} + D_{kj}^{(k-1)})$. Time: $O(V^3)$.""",
                "formula_cheat_sheet": [
                    "BFS / DFS Time: O(V + E)",
                    "Kruskal MST Time: O(E log V)",
                    "Prim MST Time: O(E + V log V)",
                    "Dijkstra Time: O(E + V log V)",
                    "Bellman-Ford Time: O(V * E)",
                    "Floyd-Warshall Time: O(V^3)"
                ],
                "problem_solving_tricks": [
                    "To detect a negative cycle: Run Bellman-Ford for $V - 1$ iterations. If any distance relaxes on the $V$-th iteration, a negative cycle exists!",
                    "Cut Property: For any cut in graph, the lightest edge crossing the cut belongs to EVERY MST."
                ],
                "common_gate_traps": [
                    "Using Dijkstra on graphs with negative edges.",
                    "Assuming the shortest path is always part of the MST."
                ]
            }
        ]
    }
    
    # 6. Theory of Computation
    notes_map["theory_of_computation"] = {
        "subject_id": "theory_of_computation",
        "subject_name": "Theory of Computation",
        "code": "TOC",
        "weightage": "8-10 Marks",
        "overview": "Theory of Computation formalizes mathematical models of computation: Finite Automata, Pushdown Automata, Turing Machines, formal grammars, and decidability boundaries.",
        "textbook_sources": [
            "Peter Linz - An Introduction to Formal Languages and Automata (6th Edition)",
            "Michael Sipser - Introduction to the Theory of Computation"
        ],
        "chapters": [
            {
                "chapter_id": "toc_automata_regular",
                "title": "Finite Automata & Regular Languages",
                "core_concepts": """### 1. Finite Automata (DFA and NFA)
- **DFA**: 5-tuple $(Q, \\Sigma, \\delta, q_0, F)$ where $\\delta: Q \\times \\Sigma \\to Q$ is deterministic.
- **NFA**: $\\delta: Q \\times \\Sigma \\to 2^Q$. Accepts if AT LEAST ONE path reaches an accept state.
- **Equivalence**: Every NFA can be converted to an equivalent DFA via Subset Construction (at most $2^{|Q|}$ states).
- **DFA Minimization**: Uses Myhill-Nerode theorem / Table-Filling algorithm to merge equivalent states.

### 2. Regular Expressions & Properties
- Standard Identities:
  - $(r^*)^* = r^*$
  - $(r + s)^* = (r^* s^*)^* = (r^* + s^*)^*$
  - $r(s + t) = rs + rt$
- **Pumping Lemma for Regular Languages**:
  If $L$ is regular, $\\exists p \\ge 1$ such that any $w \\in L$ with $|w| \\ge p$ can be written as $w = xyz$ where:
  1. $|y| > 0$
  2. $|xy| \\le p$
  3. $\\forall i \\ge 0, xy^i z \\in L$.
- **Closure Properties of Regular Languages**:
  Closed under Union, Intersection, Complement, Concatenation, Kleene Star, Difference, Reversal, Homomorphism, and Inverse Homomorphism!""",
                "formula_cheat_sheet": [
                    "Max states in DFA from n-state NFA: 2^n",
                    "Arden Theorem: R = Q + RP => R = QP* (epsilon not in P)",
                    "Regular languages are closed under ALL standard operations",
                    "All decision problems for Regular languages are DECIDABLE"
                ],
                "problem_solving_tricks": [
                    "To show a language is NOT regular: Pick a string $w \\in L$ in terms of pumping length $p$ (e.g., $a^p b^p$), pump $y$ to show $w' \\notin L$.",
                    "Any finite language is AUTOMATICALLY regular!"
                ],
                "common_gate_traps": [
                    "Assuming $L = {a^n b^n | n \\le 10^{100}}$ is non-regular (it is FINITE, hence REGULAR!).",
                    "Forgetting that subset of regular language is NOT necessarily regular."
                ]
            },
            {
                "chapter_id": "toc_pda_tm_decidability",
                "title": "Grammars, Turing Machines & Decidability",
                "core_concepts": """### 1. Chomsky Hierarchy
1. **Type 3 (Regular)**: Finite Automata, $A \\to aB$ or $A \\to a$.
2. **Type 2 (Context-Free)**: Non-deterministic PDA, $A \\to \\alpha$.
3. **Type 1 (Context-Sensitive)**: Linear Bounded Automata, $\\alpha A \\beta \\to \\alpha \\gamma \\beta$.
4. **Type 0 (Recursively Enumerable)**: Turing Machine, unrestricted.

### 2. Decidability & Halting Problem
- **Decidable (Recursive Language - REC)**: A Turing machine halts on EVERY input, accepting if $w \\in L$ and rejecting if $w \\notin L$.
- **Turing-Recognizable (Recursively Enumerable - RE)**: A TM halts and accepts if $w \\in L$, but may run forever if $w \\notin L$.
- **Halting Problem ($H_{\\text{TM}}$)**: Undecidable! Given $\\langle M, w \\rangle$, does $M$ halt on $w$?
- **Rice's Theorem**:
  Any non-trivial semantic property of the language of a Turing Machine is **UNDECIDABLE**.""",
                "formula_cheat_sheet": [
                    "Regular: Decidable for Emptiness, Equivalence, Finiteness, Membership",
                    "CFL: Decidable for Emptiness, Finiteness, Membership. UNDECIDABLE for Equivalence, Ambiguity",
                    "Rice Theorem: Non-trivial language properties of TMs are UNDECIDABLE",
                    "L is Recursive <=> Both L and L_complement are Recursively Enumerable"
                ],
                "problem_solving_tricks": [
                    "To prove undecidability with Rice's Theorem: check if the property concerns the LANGUAGE accepted by TM and is satisfied by some TM languages but not all.",
                    "CFL is NOT closed under intersection or complementation."
                ],
                "common_gate_traps": [
                    "Thinking Rice's Theorem applies to syntactic properties (e.g. 'does TM have 10 states?' is DECIDABLE).",
                    "Assuming DCFL is closed under intersection (it is NOT)."
                ]
            }
        ]
    }
    
    # 7. Compiler Design
    notes_map["compiler_design"] = {
        "subject_id": "compiler_design",
        "subject_name": "Compiler Design",
        "code": "CD",
        "weightage": "4-6 Marks",
        "overview": "Compiler Design translates high-level code into executable machine instructions through lexical scanning, syntax parsing, semantic translation, intermediate code generation, and optimization.",
        "textbook_sources": [
            "Alfred V. Aho, Monica S. Lam, Ravi Sethi, Jeffrey D. Ullman - Compilers: Principles, Techniques, & Tools (Dragon Book)"
        ],
        "chapters": [
            {
                "chapter_id": "cd_parsing",
                "title": "Parsing Techniques: LL(1), LR(0), SLR(1), LALR(1), CLR(1)",
                "core_concepts": """### 1. Top-Down Parsing: LL(1)
- Left-to-right scan, Leftmost derivation, 1 lookahead token.
- **FIRST(X)**: Set of terminals that begin strings derived from $X$.
- **FOLLOW(A)**: Set of terminals that can appear immediately to the right of non-terminal $A$ in some sentential form.
- **LL(1) Condition**: For every production $A \\to \\alpha \\mid \\beta$:
  1. $\\text{FIRST}(\\alpha) \\cap \\text{FIRST}(\\beta) = \\emptyset$.
  2. If $\\epsilon \\in \\text{FIRST}(\\alpha)$, then $\\text{FIRST}(\\beta) \\cap \\text{FOLLOW}(A) = \\emptyset$.
- Grammars with **Left Recursion** or **Ambiguity** can NEVER be LL(1)!

### 2. Bottom-Up (LR) Parsing Hierarchy
$$\\text{LR}(0) \\subset \\text{SLR}(1) \\subset \\text{LALR}(1) \\subset \\text{CLR}(1)$$
- **LR(0)**: No lookaheads in items. Places reduce action across the ENTIRE row.
- **SLR(1)**: Same state count as LR(0). Places reduce action $A \\to \\alpha$ ONLY under terminals in $\\text{FOLLOW}(A)$.
- **CLR(1) (Canonical LR)**: Items include specific lookaheads $[A \\to \\alpha \\cdot \\beta, a]$. Most powerful, but large state count.
- **LALR(1)**: Merges CLR(1) states that have identical core LR(0) items.
  *Important*: Merging states in LALR(1) can introduce **Reduce-Reduce (R-R)** conflicts, but NEVER **Shift-Reduce (S-R)** conflicts!""",
                "formula_cheat_sheet": [
                    "Number of states: LR(0) == SLR(1) == LALR(1) < CLR(1)",
                    "LALR(1) can introduce R-R conflicts, NEVER S-R conflicts",
                    "Ambiguous grammars are NEVER LR(k) for any k",
                    "FOLLOW of Start symbol always contains $"
                ],
                "problem_solving_tricks": [
                    "To eliminate Left Recursion $A \\to A \\alpha \\mid \\beta$: Rewrite as $A \\to \\beta A'$ and $A' \\to \\alpha A' \\mid \\epsilon$.",
                    "In bottom-up parsing, the handle is always reduced to the LHS non-terminal at the top of the parse stack."
                ],
                "common_gate_traps": [
                    "Putting epsilon in FOLLOW sets (FOLLOW sets NEVER contain epsilon!).",
                    "Assuming LALR(1) has more states than SLR(1) (they have the EXACT same number of states)."
                ]
            },
            {
                "chapter_id": "cd_sdt_optimization",
                "title": "Syntax-Directed Translation & Code Optimization",
                "core_concepts": """### 1. Syntax-Directed Translation (SDT)
- **Synthesized Attribute**: Computed from attribute values of children in parse tree.
- **Inherited Attribute**: Computed from parent or sibling attributes.
- **S-Attributed Definition**: Uses ONLY synthesized attributes. Can be evaluated bottom-up during LR parsing.
- **L-Attributed Definition**: Allows synthesized attributes, plus inherited attributes that depend ONLY on left siblings or parent. Can be evaluated during top-down LL parsing.

### 2. Intermediate Code & Optimization
- **Three-Address Code (TAC)**: Instructions of form $x = y \\text{ op } z$ with at most one operator on RHS.
- **Basic Block**: Sequence of consecutive statements with single entry point and single exit point (no jumps in or out).
- **Data Flow Analysis**:
  - **Liveness Analysis**: Backward data-flow problem. Identifies if variable is read before next assignment.
  - **Available Expressions**: Forward data-flow problem. Identifies common subexpressions.
  - **Reaching Definitions**: Forward data-flow problem.""",
                "formula_cheat_sheet": [
                    "S-attributed is a strict subset of L-attributed",
                    "Basic Block Leaders: First statement, target of jump, statement following jump",
                    "Liveness is a BACKWARD data-flow analysis",
                    "Available Expressions is a FORWARD data-flow analysis"
                ],
                "problem_solving_tricks": [
                    "To count Basic Blocks: Find all Leaders. Each leader begins a new basic block extending to the next leader.",
                    "Constant propagation replaces variables with known constants, enabling dead code elimination."
                ],
                "common_gate_traps": [
                    "Allowing an L-attributed inherited attribute to depend on right siblings (violates top-down evaluation order).",
                    "Confusing synthesized with inherited dependencies."
                ]
            }
        ]
    }
    
    # 8. Operating Systems
    notes_map["operating_systems"] = {
        "subject_id": "operating_systems",
        "subject_name": "Operating Systems",
        "code": "OS",
        "weightage": "8-10 Marks",
        "overview": "Operating Systems manages hardware resources: CPU scheduling, concurrency and process synchronization, deadlock prevention, multi-level paging, virtual memory, and file structures.",
        "textbook_sources": [
            "Abraham Silberschatz, Peter B. Galvin, Greg Gagne - Operating System Concepts (9th/10th Ed)"
        ],
        "chapters": [
            {
                "chapter_id": "os_scheduling_sync",
                "title": "CPU Scheduling, Synchronization & Deadlocks",
                "core_concepts": """### 1. CPU Scheduling Algorithms
- **FCFS**: Non-preemptive, suffers from Convoy Effect.
- **SJF / SRTF**: Optimal average waiting time. Preemptive SJF is Shortest Remaining Time First.
- **Round Robin (RR)**: Preemptive based on time quantum $q$.
  - Large $q \\to$ FCFS.
  - Small $q \\to$ High context switch overhead.
- **Turnaround Time (TAT)**: $\\text{Completion Time} - \\text{Arrival Time}$.
- **Waiting Time (WT)**: $\\text{Turnaround Time} - \\text{Burst Time}$.

### 2. Synchronization & Critical Section
- **Three Mandatory Requirements**:
  1. **Mutual Exclusion**: At most one process in critical section.
  2. **Progress**: Only processes not in remainder section decide who enters; decision cannot be postponed indefinitely.
  3. **Bounded Waiting**: Bound on number of times other processes enter CS after request is made.
- **Semaphores**:
  - `wait(S)`: `while (S <= 0); S--;`
  - `signal(S)`: `S++;`

### 3. Deadlocks
- **Four Necessary Conditions (Coffman Conditions)**:
  1. Mutual Exclusion, 2. Hold and Wait, 3. No Preemption, 4. Circular Wait.
- **Banker's Algorithm**: Deadlock avoidance algorithm.
  - $\\text{Need}[i][j] = \\text{Max}[i][j] - \\text{Allocation}[i][j]$.
  - System is in SAFE STATE if a safe sequence exists where all processes finish.""",
                "formula_cheat_sheet": [
                    "TAT = Completion Time - Arrival Time",
                    "WT = TAT - Burst Time",
                    "Response Time = First CPU Allocation - Arrival Time",
                    "Deadlock Free Condition: Total Resources R >= sum(Max_i - 1) + 1",
                    "Banker Need Matrix = Max - Allocation"
                ],
                "problem_solving_tricks": [
                    "Minimum resources to guarantee NO deadlock among $n$ processes where each process requires at most $m$ resources: $R \\ge n(m - 1) + 1$.",
                    "Draw Gantt chart carefully for SRTF when new processes arrive midway!"
                ],
                "common_gate_traps": [
                    "Assuming Unsafe State == Deadlocked State (Unsafe means deadlock is POSSIBLE, not guaranteed).",
                    "Forgetting arrival time when calculating waiting time."
                ]
            },
            {
                "chapter_id": "os_memory_paging",
                "title": "Memory Management, Paging & Virtual Memory",
                "core_concepts": """### 1. Paging & Page Tables
- Logical Address: `[ Page Number (p) | Page Offset (d) ]`.
- Page size $= 2^d$ bytes. Offset $d = \\log_2(\\text{Page Size})$.
- Physical Address: `[ Frame Number (f) | Page Offset (d) ]`.
- **Page Table Size**:
  $$\\text{Size} = (\\text{Number of Pages}) \\times (\\text{Page Table Entry Size})$$
- **Multi-Level Paging**: Used to avoid storing huge contiguous page tables.
  - If a page table does not fit in one frame, add another paging level!

### 2. Virtual Memory & Page Replacement
- **Effective Memory Access Time (EMAT)**:
  $$\\text{EMAT} = (1 - p) \\times T_{\\text{mem}} + p \\times T_{\\text{page\\_fault\\_service}}$$
- **Page Replacement Algorithms**:
  - **FIFO**: First In First Out. Can suffer from **Belady's Anomaly** (increasing frame count increases page faults).
  - **Optimal (OPT / MIN)**: Replaces page that will not be used for longest period of time. Minimum page faults, but unimplementable in practice.
  - **LRU (Least Recently Used)**: Replaces page that has not been used for longest period in the past. Stack algorithm (immune to Belady's Anomaly).""",
                "formula_cheat_sheet": [
                    "Number of pages = Virtual Address Space / Page Size",
                    "Number of frames = Physical Memory Size / Frame Size",
                    "EMAT with TLB = t_tlb + h * t_mem + (1-h) * (2 * t_mem)",
                    "FIFO can suffer from Belady's Anomaly; LRU and Optimal never do"
                ],
                "problem_solving_tricks": [
                    "For multi-level paging: Number of entries per page table = Page Size / Entry Size.",
                    "In inverted page tables, the table size is proportional to PHYSICAL memory frames, not virtual memory pages!"
                ],
                "common_gate_traps": [
                    "Confusing Virtual Address bits with Physical Address bits when computing page table size.",
                    "Forgetting that TLB miss still requires accessing main memory for the page table."
                ]
            }
        ]
    }
    
    # 9. Databases
    notes_map["databases"] = {
        "subject_id": "databases",
        "subject_name": "Databases",
        "code": "DBMS",
        "weightage": "7-9 Marks",
        "overview": "Databases provides relational data modeling, query optimization, functional dependencies, normal forms (BCNF/3NF), indexing (B/B+ trees), and transaction concurrency control.",
        "textbook_sources": [
            "Abraham Silberschatz, Henry F. Korth, S. Sudarshan - Database System Concepts (6th/7th Ed)"
        ],
        "chapters": [
            {
                "chapter_id": "dbms_normalization",
                "title": "Functional Dependencies & Normalization (1NF to BCNF)",
                "core_concepts": """### 1. Functional Dependencies & Keys
- $X \\to Y$ holds if tuples agreeing on $X$ MUST agree on $Y$.
- **Attribute Closure ($X^+$)**: Set of all attributes functionally determined by $X$ under $F$.
- **Candidate Key**: Minimal superkey (closure equals entire relation $R$, and no proper subset has closure equal to $R$).
- **Prime Attribute**: Attribute that is part of ANY candidate key. Non-prime: not in any candidate key.

### 2. Normal Forms
- **1NF**: Atomic attribute values (no multi-valued or composite attributes).
- **2NF**: In 1NF and **NO Partial Dependency** (no non-prime attribute depends on a proper subset of a candidate key).
- **3NF**: In 2NF and for every non-trivial $X \\to Y$:
  - Either $X$ is a Superkey, OR $Y$ is a Prime Attribute. (No Transitive Dependency).
- **BCNF**: For every non-trivial $X \\to Y$, $X$ MUST be a Superkey.
- **Decomposition Properties**:
  - *Lossless Join*: $R_1 \\cap R_2 \\to R_1$ OR $R_1 \\cap R_2 \\to R_2$.
  - *Dependency Preservation*: Can enforce all FDs without joining tables.""",
                "formula_cheat_sheet": [
                    "Candidate Key = Minimal Superkey",
                    "3NF Condition: X is Superkey OR Y is Prime Attribute",
                    "BCNF Condition: X is Superkey",
                    "Lossless condition: (R1 int R2) -> R1 OR (R1 int R2) -> R2",
                    "3NF decomposition is ALWAYS Lossless and Dependency Preserving"
                ],
                "problem_solving_tricks": [
                    "To test Lossless Join of R into R1 and R2: Compute R1 intersect R2. Check if (R1 intersect R2)+ covers either all of R1 or all of R2.",
                    "BCNF decomposition guarantees Lossless Join, but may NOT preserve functional dependencies!"
                ],
                "common_gate_traps": [
                    "Assuming every relation in 3NF is also in BCNF.",
                    "Missing alternate candidate keys when identifying prime attributes."
                ]
            },
            {
                "chapter_id": "dbms_transactions_indexing",
                "title": "Transactions, Concurrency Control & B+ Trees",
                "core_concepts": """### 1. ACID Properties & Schedules
- **Conflict Serializability**: A schedule is conflict serializable if its Precedence (Serialization) Graph contains **NO CYCLES**.
  - Conflicting operations: belonging to different transactions, accessing SAME data item, and AT LEAST ONE is a WRITE.
- **Recoverability**:
  - *Recoverable*: If $T_j$ reads from $T_i$, then $T_i$ commits BEFORE $T_j$ commits.
  - *Cascadeless*: A transaction reads ONLY committed values. (Prevents cascading aborts).
  - *Strict*: A transaction can neither read nor overwrite uncommitted values.

### 2. Concurrency Protocols
- **Two-Phase Locking (2PL)**: Growing phase (locks acquired) followed by Shrinking phase (locks released). **Guarantees Conflict Serializability**, but can suffer from DEADLOCK!
- **Strict 2PL**: Holds all exclusive locks until commit/abort. Guarantees Cascadelessness and Serializability.

### 3. B and B+ Trees
- **B+ Tree Properties**:
  - Keys stored in internal nodes only guide routing.
  - ALL actual records/data pointers are stored in LEAF nodes.
  - Leaf nodes are linked via a singly or doubly linked list for fast range queries.
  - Order $p$: Max child pointers in internal node $= p$; Max keys $= p - 1$.""",
                "formula_cheat_sheet": [
                    "Precedence graph acyclic <=> Conflict Serializable",
                    "Recoverable: Commit of writer before commit of reader",
                    "Cascadeless: Read only committed data",
                    "Internal node: max p pointers, max p-1 keys",
                    "B+ tree internal node: p * Pointer_Size + (p-1) * Key_Size <= Block_Size"
                ],
                "problem_solving_tricks": [
                    "Draw precedence graph with directed edge $T_i \\to T_j$ for conflicts. Use topological sort to find equivalent serial schedule.",
                    "Strict 2PL schedules are ALWAYS conflict serializable and cascadeless."
                ],
                "common_gate_traps": [
                    "Thinking 2PL prevents deadlocks (Basic 2PL does NOT prevent deadlocks).",
                    "Confusing order of B-tree (max pointers) with max number of keys."
                ]
            }
        ]
    }
    
    # 10. Computer Networks
    notes_map["computer_networks"] = {
        "subject_id": "computer_networks",
        "subject_name": "Computer Networks",
        "code": "CN",
        "weightage": "8-10 Marks",
        "overview": "Computer Networks covers layered communication: flow & error control in Data Link Layer, IP addressing, subnetting and routing in Network Layer, TCP flow/congestion control, and application protocols.",
        "textbook_sources": [
            "Behrouz A. Forouzan - Data Communications and Networking",
            "Andrew S. Tanenbaum - Computer Networks"
        ],
        "chapters": [
            {
                "chapter_id": "cn_dll_mac",
                "title": "Data Link Layer, Sliding Windows & MAC Protocols",
                "core_concepts": """### 1. Delays & Flow Control
- **Transmission Delay**: $T_{\\text{tx}} = \\frac{L}{B}$ ($L$ = packet length, $B$ = bandwidth).
- **Propagation Delay**: $T_p = \\frac{d}{v}$ ($d$ = distance, $v$ = wave propagation velocity).
- **Sliding Window ARQ Protocols**:
  - $a = \\frac{T_p}{T_{\\text{tx}}}$.
  - **Stop-and-Wait**: Sender Window $W_s = 1$, Receiver Window $W_r = 1$. Efficiency $\\eta = \\frac{1}{1 + 2a}$.
  - **Go-Back-N (GBN)**: $W_s = 2^k - 1$, $W_r = 1$. Efficiency $\\eta = \\frac{W_s}{1 + 2a}$. Cumulative ACKs.
  - **Selective Repeat (SR)**: $W_s = W_r = 2^{k-1}$. Efficiency $\\eta = \\frac{W_s}{1 + 2a}$. Independent ACKs.

### 2. MAC & Collision Detection (CSMA/CD)
- **Minimum Frame Size condition**:
  $$T_{\\text{tx}} \\ge 2 \\times T_p \\implies L_{\\min} \\ge 2 \\times T_p \\times B$$
  Ensures sender detects collision before transmission completes!
- **Throughput of ALOHA**:
  - Pure ALOHA: Max efficiency $= G e^{-2G} = 1/(2e) \\approx 18.4\\%$.
  - Slotted ALOHA: Max efficiency $= G e^{-G} = 1/e \\approx 36.8\\%$.""",
                "formula_cheat_sheet": [
                    "Tx Delay = L / Bandwidth; Prop Delay = Distance / Velocity",
                    "Parameter a = Prop_Delay / Tx_Delay",
                    "Efficiency Stop-and-Wait = 1 / (1 + 2a)",
                    "Efficiency GBN / SR = W / (1 + 2a)",
                    "CSMA/CD Min Frame Size = 2 * Prop_Delay * Bandwidth"
                ],
                "problem_solving_tricks": [
                    "For 100% sliding window efficiency: sender window size $W \\ge 1 + 2a$.",
                    "Minimum sequence number bits $k$ required: $W_s + W_r \\le 2^k$."
                ],
                "common_gate_traps": [
                    "Using one-way propagation delay $T_p$ instead of round trip $2 T_p$ for CSMA/CD frame size.",
                    "Confusing bits and bytes in bandwidth and packet sizes."
                ]
            },
            {
                "chapter_id": "cn_network_transport",
                "title": "Network Layer, Routing & TCP Congestion Control",
                "core_concepts": """### 1. IPv4 Addressing & CIDR
- 32-bit address: `[ Network ID | Host ID ]`.
- Slash notation `/n`: First $n$ bits are network prefix. Host bits $= 32 - n$.
- Usable host addresses $= 2^{32 - n} - 2$ (subtract network address and direct broadcast address).
- **Fragmentation**:
  - Offset field units: 8-byte blocks!
  - `Offset = (Bytes transmitted before) / 8`.
  - `More Fragments (MF) flag`: 1 for all fragments except the last fragment (which has MF = 0).

### 2. Transport Layer: TCP
- Connection-oriented, full duplex, byte-stream service with 3-way handshake.
- **TCP Congestion Control**:
  1. **Slow Start**: Congestion Window ($cwnd$) doubles every RTT (exponential growth: $1, 2, 4, 8, ...$).
  2. **Congestion Avoidance**: Once $cwnd \\ge ssthresh$, $cwnd$ increments by 1 MSS per RTT (linear additive increase).
  3. **Packet Loss**:
     - *Timeout*: $ssthresh = cwnd / 2$, and $cwnd$ drops to **1 MSS**. Slow start restarts.
     - *3 Duplicate ACKs (Fast Retransmit & Recovery)*: $ssthresh = cwnd / 2$, and $cwnd = ssthresh + 3 \\text{ MSS}$. Enters Congestion Avoidance directly!""",
                "formula_cheat_sheet": [
                    "Fragmentation Offset = Byte_Offset / 8",
                    "Timeout: cwnd drops to 1 MSS, ssthresh = cwnd / 2",
                    "3 Duplicate ACKs: cwnd = ssthresh + 3, ssthresh = cwnd / 2",
                    "Usable hosts in /n subnet = 2^(32-n) - 2"
                ],
                "problem_solving_tricks": [
                    "Effective TCP window size = min(Congestion Window cwnd, Receiver Advertised Window rwnd).",
                    "Count to Infinity problem in distance-vector routing is solved by Split Horizon with Poison Reverse."
                ],
                "common_gate_traps": [
                    "Forgetting that fragment offset is measured in units of 8 bytes.",
                    "Setting cwnd to 1 on 3 duplicate ACKs (it only drops to 1 on TIMEOUT)."
                ]
            }
        ]
    }
    
    # 11. General Aptitude
    notes_map["general_aptitude"] = {
        "subject_id": "general_aptitude",
        "subject_name": "General Aptitude",
        "code": "GA",
        "weightage": "15 Marks (Compulsory)",
        "overview": "General Aptitude carries 15 compulsory marks in GATE CS. It evaluates verbal reasoning, grammar, vocabulary, quantitative computation, data interpretation, logic deductions, and spatial 2D/3D visualization.",
        "textbook_sources": [
            "R.S. Aggarwal - Quantitative Aptitude",
            "R.S. Aggarwal - A Modern Approach to Verbal & Non-Verbal Reasoning"
        ],
        "chapters": [
            {
                "chapter_id": "ga_quant_analytical",
                "title": "Quantitative Computation & Analytical Reasoning",
                "core_concepts": """### 1. Arithmetic & Algebra
- **Work & Time**: If $A$ completes work in $x$ days, rate $= 1/x$ per day. If $A$ and $B$ work together: $\\text{Time} = \\frac{xy}{x + y}$.
- **Speed, Distance & Time**: $\\text{Speed} = \\frac{\\text{Distance}}{\\text{Time}}$. Average speed for equal distances at speeds $u$ and $v$ is $\\frac{2uv}{u + v}$ (Harmonic Mean).
- **Percentages & Profit/Loss**:
  - $\\text{Selling Price} = \\text{Cost Price} \\times (1 + \\frac{\\text{Profit}\\%}{100})$.
- **Permutations and Combinations**:
  $$P(n, r) = \\frac{n!}{(n-r)!}, \\quad C(n, r) = \\frac{n!}{r!(n-r)!}$$

### 2. Analytical Reasoning & Syllogisms
- Statements: 'All A are B', 'Some A are B', 'No A is B'.
- Rule of deduction: Use Euler / Venn diagrams to test whether conclusions necessarily follow across all possible representations.""",
                "formula_cheat_sheet": [
                    "Average Speed for equal distances = 2uv / (u + v)",
                    "Work rate = 1 / time",
                    "Combinations: C(n, r) = n! / (r! * (n-r)!)",
                    "Sum of n natural numbers = n(n+1)/2",
                    "Sum of squares of n numbers = n(n+1)(2n+1)/6"
                ],
                "problem_solving_tricks": [
                    "For speed/distance problems, harmonic mean applies when DISTANCES are equal; arithmetic mean applies when TIMES are equal!",
                    "When testing syllogisms, search for a valid counter-example Venn diagram."
                ],
                "common_gate_traps": [
                    "Calculating average speed as arithmetic average (u + v) / 2 when distances are equal.",
                    "Calculating profit percentage over selling price instead of cost price."
                ]
            },
            {
                "chapter_id": "ga_verbal_spatial",
                "title": "Verbal Grammar & Spatial Visualization",
                "core_concepts": """### 1. English Grammar & Usage
- **Subject-Verb Agreement**:
  - 'Either... or...' and 'Neither... nor...': Verb agrees with the CLOSER subject (Rule of Proximity).
  - 'Along with', 'as well as', 'in addition to': Verb agrees with the FIRST subject.
- **Tense Consistency & Conditionals**:
  - Type 1: If it rains (present), we will cancel (future).
  - Type 2: If I won (past), I would travel (conditional).
  - Type 3: If I had known (past perfect), I would have told (conditional perfect).

### 2. Spatial Aptitude
- **Shape Transformations**: Translation, 2D/3D rotation, Reflection (mirror imaging).
- **Paper Folding & Unfolding**: Trace punching locations by reflecting coordinates across the fold line in reverse sequence.""",
                "formula_cheat_sheet": [
                    "Neither... nor... => Verb agrees with closest subject",
                    "Subject as well as X => Verb agrees with original Subject",
                    "Paper folding symmetry: reflection across each fold line",
                    "Opposite faces of standard dice always sum to 7"
                ],
                "problem_solving_tricks": [
                    "To identify 3D folded cube from a 2D cross net: alternate squares in the net are opposite faces and CANNOT be adjacent in the 3D cube!",
                    "Look for dangling modifiers in sentences beginning with participial phrases."
                ],
                "common_gate_traps": [
                    "Selecting plural verbs after 'Each of the...', 'Everyone...', 'Neither of...'.",
                    "Confusing mirror reflection with 180-degree rotation."
                ]
            }
        ]
    }
    
    return notes_map

if __name__ == "__main__":
    notes = generate_all_notes()
    print(f"Generated notes for {len(notes)} subjects successfully.")
