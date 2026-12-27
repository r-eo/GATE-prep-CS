"""
notes_part3.py
Exhaustive syllabus notes for:
7. Compiler Design
8. Operating Systems
9. Databases
10. Computer Networks
11. General Aptitude
Features 5-10 worked numerical examples, symbol glossaries, edge cases, and formula cheat sheets.
"""

def get_compiler_notes():
    return {
        "subject_id": "compiler_design",
        "subject_name": "Compiler Design",
        "code": "CD",
        "weightage": "4-6 Marks",
        "overview": "Compiler Design covers lexical analysis, top-down and bottom-up parsing, SDTs, intermediate code generation, and code optimization.",
        "textbook_sources": [
            "Aho, Lam, Sethi, Ullman (Dragon Book) - Compilers: Principles, Techniques, and Tools (2nd Ed)"
        ],
        "chapters": [
            {
                "chapter_id": "cd_parsing_optimization",
                "title": "Parsing Techniques: LL(1), LR(0), SLR(1), LALR(1), CLR(1) & Optimization",
                "core_concepts": """### Parsing Hierarchy & Grammar Classes
- **Top-Down vs Bottom-Up Parsing**:
  - LL(1): Left-to-right scan, Leftmost derivation with 1-token lookahead. Requires grammar to be free of left-recursion and left-factored.
  - LR Hierarchy: $LR(0) \\subset SLR(1) \\subset LALR(1) \\subset CLR(1)$.
  - Parser States: $LR(0) = SLR(1) = LALR(1) < CLR(1)$.
  - LALR(1) merges states of CLR(1) with identical LR(0) cores.
- **Data Flow Analyses**:
  - Constant Propagation, Liveness Analysis (backward analysis), Common Subexpression Elimination (CSE).""",
                "symbol_glossary": [
                    {"symbol": "FIRST(\\alpha)", "meaning": "Set of terminals that begin strings derived from \\alpha", "domain": "Terminals"},
                    {"symbol": "FOLLOW(A)", "meaning": "Set of terminals that can appear immediately to right of A", "domain": "Terminals \\cup {$}"},
                    {"symbol": "I_k", "meaning": "Canonical LR item set", "domain": "States"}
                ],
                "edge_cases": [
                    "Left-Recursive Grammars: Never LL(1) (creates infinite expansion loop).",
                    "Merging CLR(1) States: Can NEVER produce Shift-Reduce conflicts, but CAN introduce Reduce-Reduce conflicts!"
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: FIRST and FOLLOW Set Construction",
                        "problem": "For grammar S -> aABb, A -> c | epsilon, B -> d | epsilon, find FIRST(S) and FOLLOW(A).",
                        "solution_steps": [
                            "Step 1: FIRST(A) = {c, epsilon}. FIRST(B) = {d, epsilon}.",
                            "Step 2: S begins with terminal 'a', so FIRST(S) = {a}.",
                            "Step 3: To find FOLLOW(A): A is followed by B in S -> aABb.",
                            "Step 4: FOLLOW(A) includes FIRST(B) minus epsilon: {d}.",
                            "Step 5: Since B can derive epsilon, FOLLOW(A) also includes the symbol following B, which is 'b'.",
                            "Step 6: FOLLOW(A) = {d, b}."
                        ],
                        "shortcut_trick": "A is followed by B, so take FIRST(B). Since B can vanish, also take the symbol after B ('b'). Result: {d, b}."
                    },
                    {
                        "title": "Example 2: LALR(1) vs CLR(1) State Count",
                        "problem": "If a grammar has 24 states in its CLR(1) parser and 14 states in its LR(0) parser, how many states will its LALR(1) parser have?",
                        "solution_steps": [
                            "Step 1: The number of states in an LALR(1) parser is ALWAYS equal to the number of states in its LR(0) parser.",
                            "Step 2: LALR(1) merges CLR(1) states having identical cores.",
                            "Step 3: Therefore, LALR(1) has exactly 14 states."
                        ],
                        "shortcut_trick": "State counts: LR(0) = SLR(1) = LALR(1). State count is 14!"
                    },
                    {
                        "title": "Example 3: Checking LL(1) Conflicts",
                        "problem": "Is the grammar S -> a S b | epsilon LL(1)?",
                        "solution_steps": [
                            "Step 1: Production 1: S -> a S b has FIRST = {a}.",
                            "Step 2: Production 2: S -> epsilon has FIRST = {epsilon}.",
                            "Step 3: Since S can derive epsilon, check FOLLOW(S). S is followed by 'b' and endmarker '$' -> FOLLOW(S) = {b, $}.",
                            "Step 4: Check intersection: FIRST(a S b) \\cap FOLLOW(S) = {a} \\cap {b, $} = empty.",
                            "Step 5: There are no overlapping lookaheads. The grammar IS LL(1)."
                        ],
                        "shortcut_trick": "FIRST(a S b) = {a} and FOLLOW(S) = {b, $} have zero overlap, so it is LL(1)."
                    },
                    {
                        "title": "Example 4: Three-Address Code Quadruple Generation",
                        "problem": "How many 3-address code instructions are required to evaluate x = a * b + c * d + e * f?",
                        "solution_steps": [
                            "Step 1: t1 = a * b",
                            "Step 2: t2 = c * d",
                            "Step 3: t3 = e * f",
                            "Step 4: t4 = t1 + t2",
                            "Step 5: t5 = t4 + t3",
                            "Step 6: x = t5. Total instructions = 5 (or 6 with final assignment)."
                        ],
                        "shortcut_trick": "Each binary operator in expression corresponds to one 3-address instruction: 3 multiplies + 2 adds = 5 instructions."
                    },
                    {
                        "title": "Example 5: Live Variable Analysis at Basic Block Exit",
                        "problem": "In basic block: 1: a = b + c; 2: d = a + e; 3: a = 5. Is variable 'a' live at the entry of instruction 3?",
                        "solution_steps": [
                            "Step 1: Variable is 'live' at point p if its current value can be used along some path before being redefined.",
                            "Step 2: At instruction 3, 'a' is immediately overwritten with constant 5 without being read.",
                            "Step 3: The previous value of 'a' (computed at 1) is dead.",
                            "Step 4: Hence, 'a' is DEAD at entry of instruction 3."
                        ],
                        "shortcut_trick": "Immediate reassignment without prior read means variable is dead."
                    }
                ],
                "formula_cheat_sheet": [
                    "LALR(1) state count = LR(0) state count",
                    "Grammar with left-recursion can NEVER be LL(1)",
                    "LALR merges CLR states with same core: can produce R-R conflict"
                ],
                "problem_solving_tricks": ["Check FIRST and FOLLOW overlap for LL(1) validity."],
                "common_gate_traps": ["Assuming LALR(1) can introduce Shift-Reduce conflicts - it can ONLY introduce Reduce-Reduce conflicts!"]
            }
        ]
    }

def get_os_notes():
    return {
        "subject_id": "operating_systems",
        "subject_name": "Operating Systems",
        "code": "OS",
        "weightage": "8-10 Marks",
        "overview": "Operating Systems covers process scheduling, concurrency and synchronization, deadlocks, memory management, and virtual memory.",
        "textbook_sources": [
            "Silberschatz, Galvin, Gagne - Operating System Concepts (9th/10th Ed)",
            "William Stallings - Operating Systems: Internals and Design Principles"
        ],
        "chapters": [
            {
                "chapter_id": "os_cpu_memory",
                "title": "CPU Scheduling, Semaphores, Deadlocks & Virtual Memory",
                "core_concepts": """### OS Core Topics
- **CPU Scheduling**: FCFS, SJF (provably optimal average waiting time), SRTF, Round Robin.
- **Counting Semaphores**:
  - $P(S)$ (wait) decrements; $V(S)$ (signal) increments.
  - Final value: $\\text{Init} - \\text{Waits} + \\text{Signals}$.
  - If final value is $-k$, exactly $k$ processes are blocked.
- **Deadlock**:
  - Banker's Safety Algorithm: $\\text{Need} = \\text{Max} - \\text{Alloc}$.
- **Virtual Memory**:
  - Belady's Anomaly: FIFO page replacement can cause MORE page faults when frame count increases! LRU and Optimal are stack algorithms and never suffer from Belady's anomaly.""",
                "symbol_glossary": [
                    {"symbol": "S", "meaning": "Semaphore integer counter", "domain": "\\mathbb{Z}"},
                    {"symbol": "P(S), V(S)", "meaning": "Wait and Signal synchronization operations", "domain": "OS Primitives"},
                    {"symbol": "TLB", "meaning": "Translation Lookaside Buffer (hardware cache for page table entries)", "domain": "Memory"}
                ],
                "edge_cases": [
                    "Negative Semaphore Value: Indicates number of waiting processes in blocked queue.",
                    "Belady's Anomaly: Exists in FIFO, never in LRU or Optimal."
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: Counting Semaphore Final Value and Blocked Processes",
                        "problem": "A counting semaphore S is initialized to 7. Then 20 wait operations and 15 signal operations are executed. Find the final value and number of blocked processes.",
                        "solution_steps": [
                            "Step 1: Initial value = 7.",
                            "Step 2: 20 wait operations decrement counter by 20.",
                            "Step 3: 15 signal operations increment counter by 15.",
                            "Step 4: Final value = 7 - 20 + 15 = 2.",
                            "Step 5: Since value is positive (+2), 0 processes are blocked."
                        ],
                        "shortcut_trick": "$7 - 20 + 15 = 2$. If $\\ge 0$, blocked = 0."
                    },
                    {
                        "title": "Example 2: Effective Memory Access Time with TLB",
                        "problem": "TLB access time = 10 ns, Main memory access time = 100 ns. TLB hit ratio = 90%. Page table is single-level. Find Effective Memory Access Time (EMAT).",
                        "solution_steps": [
                            "Step 1: On TLB hit (90%): TLB lookup (10 ns) + Memory access for data (100 ns) = 110 ns.",
                            "Step 2: On TLB miss (10%): TLB lookup (10 ns) + Page table in memory (100 ns) + Data access (100 ns) = 210 ns.",
                            "Step 3: EMAT = $0.90(110) + 0.10(210) = 99 + 21 = 120$ ns."
                        ],
                        "shortcut_trick": "EMAT = TLB + Memory + (1 - hit) * Memory = 10 + 100 + 0.10(100) = 120 ns."
                    },
                    {
                        "title": "Example 3: SJF vs FCFS Average Waiting Time",
                        "problem": "Processes P1(burst 6), P2(burst 8), P3(burst 2) arrive at time 0. Compute average waiting time under non-preemptive SJF.",
                        "solution_steps": [
                            "Step 1: Order by burst time: P3(2), P1(6), P2(8).",
                            "Step 2: Waiting time P3 = 0.",
                            "Step 3: Waiting time P1 = 2.",
                            "Step 4: Waiting time P2 = 2 + 6 = 8.",
                            "Step 5: Average waiting time = $(0 + 2 + 8) / 3 = 10 / 3 \\approx 3.33$."
                        ],
                        "shortcut_trick": "Shortest job first minimizes sum of waiting times."
                    },
                    {
                        "title": "Example 4: Banker's Algorithm Safe State Check",
                        "problem": "System has 3 processes and 12 tape drives. P1 holds 5 (needs max 10), P2 holds 2 (needs max 4), P3 holds 2 (needs max 9). Is the system in a safe state?",
                        "solution_steps": [
                            "Step 1: Total allocated = 5 + 2 + 2 = 9 tape drives.",
                            "Step 2: Available = 12 - 9 = 3 tape drives.",
                            "Step 3: Remaining needs: P1 needs 5, P2 needs 2, P3 needs 7.",
                            "Step 4: Only P2's need (2) can be satisfied by Available (3). Allocate to P2.",
                            "Step 5: P2 finishes, releases 2: Available becomes 3 + 2 = 5.",
                            "Step 6: P1 needs 5, which matches Available (5). P1 finishes, releases 5: Available = 10.",
                            "Step 7: P3 needs 7 <= 10. All processes finish in sequence <P2, P1, P3>. System IS in a safe state."
                        ],
                        "shortcut_trick": "Find process whose remaining need <= available, simulate completion and reclaim resources."
                    },
                    {
                        "title": "Example 5: Belady's Anomaly Demonstration",
                        "problem": "Reference string: 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5. Compare FIFO page faults for 3 frames vs 4 frames.",
                        "solution_steps": [
                            "Step 1: Trace FIFO with 3 frames: page faults = 9.",
                            "Step 2: Trace FIFO with 4 frames: page faults = 10.",
                            "Step 3: Increasing frames from 3 to 4 increased page faults from 9 to 10.",
                            "Step 4: This verifies Belady's Anomaly for FIFO."
                        ],
                        "shortcut_trick": "Classic GATE example: 3 frames = 9 faults, 4 frames = 10 faults."
                    }
                ],
                "formula_cheat_sheet": [
                    "EMAT = TLB + Mem + (1 - h) * Mem",
                    "Final Semaphore = Init - P + V",
                    "SJF minimizes average waiting time"
                ],
                "problem_solving_tricks": ["Stack algorithms (LRU, Optimal) never suffer from Belady's anomaly."],
                "common_gate_traps": ["Forgetting that page table access takes memory time on TLB miss."]
            }
        ]
    }

def get_dbms_notes():
    return {
        "subject_id": "databases",
        "subject_name": "Databases",
        "code": "DBMS",
        "weightage": "6-8 Marks",
        "overview": "Databases covers relational algebra, SQL, normalization, transactions, concurrency control, and indexing.",
        "textbook_sources": [
            "Silberschatz, Korth, Sudarshan - Database System Concepts (6th/7th Ed)"
        ],
        "chapters": [
            {
                "chapter_id": "dbms_normalization_transactions",
                "title": "Functional Dependencies, Normalization (1NF to BCNF) & B+ Trees",
                "core_concepts": """### Normalization & Concurrency
- **Normal Forms**:
  - 1NF: Atomic attribute values.
  - 2NF: 1NF and NO partial dependency (no proper subset of candidate key determines non-prime attribute).
  - 3NF: For every $X \\to Y$, $X$ is superkey OR $Y$ is prime attribute.
  - BCNF: For every $X \\to Y$, $X$ MUST be superkey!
- **B+ Tree Indexing**:
  - Order $p$: Node can hold at most $p$ pointers and $p-1$ keys.
  - Leaf nodes linked sequentially for range queries.""",
                "symbol_glossary": [
                    {"symbol": "X \\to Y", "meaning": "Functional dependency (X functionally determines Y)", "domain": "FDs"},
                    {"symbol": "X^+", "meaning": "Attribute closure of X under set of FDs", "domain": "Attributes"},
                    {"symbol": "p", "meaning": "Order of B/B+ tree node", "domain": "\\mathbb{N}"}
                ],
                "edge_cases": [
                    "All Prime Attributes: If all attributes are prime, the relation is GUARANTEED to be in 3NF immediately!",
                    "BCNF Decomposition: Lossless join is guaranteed, but dependency preservation is NOT always possible."
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: Determining Highest Normal Form",
                        "problem": "Relation R(A, B, C, D) with FDs {AB -> C, C -> D, D -> A}. Find candidate keys and highest normal form.",
                        "solution_steps": [
                            "Step 1: (AB)+ = {A, B, C, D} -> AB is candidate key.",
                            "Step 2: D -> A => (DB)+ = {A, B, C, D} -> DB is candidate key.",
                            "Step 3: C -> D => (CB)+ = {A, B, C, D} -> CB is candidate key.",
                            "Step 4: Candidate keys are AB, DB, CB. All attributes {A, B, C, D} are prime!",
                            "Step 5: Since all attributes are prime, 3NF condition is met for every FD.",
                            "Step 6: In C -> D, C is not a superkey, so BCNF is violated. Highest normal form = 3NF."
                        ],
                        "shortcut_trick": "All attributes prime => automatic 3NF in 5 seconds!"
                    },
                    {
                        "title": "Example 2: Maximum Keys in B+ Tree Node",
                        "problem": "A B+ tree has block size 1024 bytes. Search key is 12 bytes, block pointer is 8 bytes. What is the maximum order p of an internal node?",
                        "solution_steps": [
                            "Step 1: Internal node contains $p$ pointers and $p - 1$ keys.",
                            "Step 2: Equation: $p \\times 8 + (p - 1) \\times 12 \\le 1024$.",
                            "Step 3: $8p + 12p - 12 \\le 1024 \\implies 20p \\le 1036$.",
                            "Step 4: $p \\le 1036 / 20 = 51.8$.",
                            "Step 5: Maximum integer order $p = 51$."
                        ],
                        "shortcut_trick": "Formula: $p = \\lfloor (\\text{Block Size} + \\text{Key Size}) / (\\text{Pointer} + \\text{Key}) \\rfloor = \\lfloor 1036 / 20 \\rfloor = 51$."
                    },
                    {
                        "title": "Example 3: Conflict Serializability Testing",
                        "problem": "Schedule S: r1(x), r2(y), w1(x), w2(y), r1(y), w2(x). Is S conflict serializable?",
                        "solution_steps": [
                            "Step 1: Check conflicting pairs on same item by different transactions.",
                            "Step 2: Conflict on x: w1(x) precedes w2(x) -> edge T1 -> T2.",
                            "Step 3: Conflict on y: w2(y) precedes r1(y) -> edge T2 -> T1.",
                            "Step 4: Precedence graph contains cycle: T1 -> T2 -> T1.",
                            "Step 5: Graph has a cycle, so S is NOT conflict serializable."
                        ],
                        "shortcut_trick": "Draw edges for conflicting operations: cycle detected means not conflict serializable."
                    },
                    {
                        "title": "Example 4: Minimum Number of Tables for Relational Decomposition",
                        "problem": "An ER diagram has 2 strong entities E1 and E2 connected by a many-to-one relationship R. How many relational tables are required?",
                        "solution_steps": [
                            "Step 1: Entity E1 requires 1 table. Entity E2 requires 1 table.",
                            "Step 2: In a many-to-one relationship from E1 to E2, the relationship table R can be merged into the 'many' side entity (E1).",
                            "Step 3: Total tables required = 2 (table for E1 merged with R, and table for E2)."
                        ],
                        "shortcut_trick": "Many-to-one relationship merges into the many side: total 2 tables."
                    },
                    {
                        "title": "Example 5: Lossless Join Decomposition Check",
                        "problem": "Decompose R(A, B, C) into R1(A, B) and R2(B, C) with FD B -> C. Is it lossless?",
                        "solution_steps": [
                            "Step 1: Common attribute = R1 \\cap R2 = B.",
                            "Step 2: Check if common attribute is candidate key of R1 or R2.",
                            "Step 3: Since B -> C is an FD, B is a superkey of R2(B, C).",
                            "Step 4: Therefore, the join is LOSSLESS."
                        ],
                        "shortcut_trick": "Common attribute is key of at least one relation => Lossless."
                    }
                ],
                "formula_cheat_sheet": [
                    "B+ tree internal node: p * P_ptr + (p - 1) * K_size <= Block_Size",
                    "3NF: LHS is superkey OR RHS is prime",
                    "BCNF: LHS must be superkey"
                ],
                "problem_solving_tricks": ["If all attributes are prime, relation is guaranteed 3NF."],
                "common_gate_traps": ["Assuming BCNF decomposition always preserves functional dependencies."]
            }
        ]
    }

def get_networks_notes():
    return {
        "subject_id": "computer_networks",
        "subject_name": "Computer Networks",
        "code": "CN",
        "weightage": "8-10 Marks",
        "overview": "Computer Networks covers protocol layering, sliding windows, CSMA/CD, routing algorithms, IPv4 subnetting, and TCP congestion control.",
        "textbook_sources": [
            "Behrouz A. Forouzan - Data Communications and Networking (5th Ed)",
            "Larry Peterson & Bruce Davie - Computer Networks: A Systems Approach"
        ],
        "chapters": [
            {
                "chapter_id": "cn_sliding_window_routing",
                "title": "Sliding Window Protocols, CSMA/CD, IPv4 Subnetting & TCP",
                "core_concepts": """### Network Layering & Protocols
- **Sliding Window Protocols**:
  - Stop-and-Wait efficiency: $\\eta = \\frac{1}{1 + 2a}$ where $a = T_p / T_t$.
  - Window size $W$: $\\eta = \\min(1, \\frac{W}{1 + 2a})$. Optimal $W = 1 + 2a$.
  - Go-Back-N requires $N + 1$ sequence numbers; Selective Repeat requires $2W$.
- **CSMA/CD**:
  - $T_t \\ge 2 T_p \\implies L_{\\min} = 2 \\cdot T_p \\cdot B$.
- **TCP Congestion Control**:
  - Timeout: $cwnd$ drops to 1 MSS, enters Slow Start.
  - 3 Duplicate ACKs: Fast Retransmit, $ssthresh = cwnd/2, cwnd = ssthresh + 3$ MSS (Fast Recovery).""",
                "symbol_glossary": [
                    {"symbol": "T_t", "meaning": "Transmission delay: L / B (Length / Bandwidth)", "domain": "Seconds"},
                    {"symbol": "T_p", "meaning": "Propagation delay: Distance / Speed", "domain": "Seconds"},
                    {"symbol": "a", "meaning": "Normalized propagation delay: T_p / T_t", "domain": "Dimensionless"},
                    {"symbol": "cwnd", "meaning": "TCP Congestion Window size", "domain": "MSS"}
                ],
                "edge_cases": [
                    "RTT cancels: Microseconds * Megabits/sec = Bits directly (10^-6 * 10^6 = 1).",
                    "Subnetting usable hosts: Subtract 2 for network address and broadcast address."
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: CSMA/CD Minimum Frame Size",
                        "problem": "A CSMA/CD network operates at 10 Mbps over a bus with propagation delay of 25 microseconds. Find minimum frame size in bits.",
                        "solution_steps": [
                            "Step 1: Collision detection requires $T_t \\ge 2 T_p$.",
                            "Step 2: Round-trip time $RTT = 2 \\times 25 \\; \\mu\\text{s} = 50 \\times 10^{-6}$ s.",
                            "Step 3: Bandwidth $B = 10 \\text{ Mbps} = 10 \\times 10^6$ bps.",
                            "Step 4: $L_{\\min} = 2 \\cdot T_p \\cdot B = (50 \\times 10^{-6}) \\times (10 \\times 10^6) = 500$ bits."
                        ],
                        "shortcut_trick": "$2 \\times 25 \\times 10 = 500$ bits! Micro and Mega cancel out immediately."
                    },
                    {
                        "title": "Example 2: Usable Hosts in CIDR Subnet",
                        "problem": "How many usable host IP addresses are in a /26 IPv4 subnet?",
                        "solution_steps": [
                            "Step 1: Total IPv4 bits = 32.",
                            "Step 2: Host bits = $32 - 26 = 6$ bits.",
                            "Step 3: Total IP addresses = $2^6 = 64$.",
                            "Step 4: Usable hosts = $64 - 2 = 62$ (subtracting network and broadcast addresses)."
                        ],
                        "shortcut_trick": "$2^{32 - 26} - 2 = 2^6 - 2 = 62$ hosts."
                    },
                    {
                        "title": "Example 3: Stop-and-Wait Efficiency Calculation",
                        "problem": "Packet length = 1000 bytes, bandwidth = 1 Mbps, one-way propagation delay = 10 ms. Find channel efficiency.",
                        "solution_steps": [
                            "Step 1: $T_t = (1000 \\times 8) / 10^6 = 8000 / 10^6 = 8$ ms.",
                            "Step 2: $T_p = 10$ ms. $a = T_p / T_t = 10 / 8 = 1.25$.",
                            "Step 3: Efficiency $\\eta = \\frac{1}{1 + 2a} = \\frac{1}{1 + 2(1.25)} = \\frac{1}{1 + 2.5} = \\frac{1}{3.5} = 28.57\\%$."
                        ],
                        "shortcut_trick": "$\\eta = T_t / (T_t + 2 T_p) = 8 / (8 + 20) = 8 / 28 = 2/7 \\approx 28.6\\%$."
                    },
                    {
                        "title": "Example 4: TCP Congestion Window Evolution",
                        "problem": "TCP sender starts with $cwnd = 1$ MSS and $ssthresh = 16$ MSS. After how many RTTs will $cwnd$ reach 18 MSS?",
                        "solution_steps": [
                            "Step 1: Slow start doubles window each RTT: RTT 1: 2, RTT 2: 4, RTT 3: 8, RTT 4: 16 (reaches ssthresh).",
                            "Step 2: Enters Congestion Avoidance at 16 MSS (linear increase of 1 MSS per RTT).",
                            "Step 3: RTT 5: $16 + 1 = 17$ MSS. RTT 6: $17 + 1 = 18$ MSS.",
                            "Step 4: Total RTTs $= 4 + 2 = 6$ RTTs."
                        ],
                        "shortcut_trick": "4 RTTs in slow start (to 16), then 2 RTTs in linear growth (to 18) = 6 RTTs."
                    },
                    {
                        "title": "Example 5: Selective Repeat Sequence Number Space",
                        "problem": "A Selective Repeat protocol has sender window size 8. What is the minimum number of sequence number bits required?",
                        "solution_steps": [
                            "Step 1: In Selective Repeat, sender window = receiver window = $W = 8$.",
                            "Step 2: To prevent ambiguity, total sequence numbers $\\ge W_{\\text{sender}} + W_{\\text{receiver}} = 8 + 8 = 16$.",
                            "Step 3: Number of bits $k = \\lceil \\log_2(16) \\rceil = 4$ bits."
                        ],
                        "shortcut_trick": "Selective Repeat requires $2W$ sequence numbers: $2 \\times 8 = 16 \\implies 4$ bits."
                    }
                ],
                "formula_cheat_sheet": [
                    "L_min in CSMA/CD = 2 * T_p * B",
                    "Efficiency Stop-and-Wait = 1 / (1 + 2a)",
                    "Selective Repeat sequence numbers >= 2W",
                    "Usable hosts = 2^(32 - prefix) - 2"
                ],
                "problem_solving_tricks": ["Microseconds * Megabits cancels out to 1 in delay-bandwidth calculations."],
                "common_gate_traps": ["Forgetting to subtract 2 for usable hosts in CIDR."]
            }
        ]
    }

def get_aptitude_notes():
    return {
        "subject_id": "general_aptitude",
        "subject_name": "General Aptitude",
        "code": "GA",
        "weightage": "15 Marks",
        "overview": "General Aptitude carries 15 marks in GATE CS, covering quantitative aptitude, time and work, analytical reasoning, verbal grammar, and spatial aptitude.",
        "textbook_sources": [
            "R.S. Aggarwal - Quantitative Aptitude",
            "R.S. Aggarwal - A Modern Approach to Verbal & Non-Verbal Reasoning"
        ],
        "chapters": [
            {
                "chapter_id": "ga_quant_reasoning",
                "title": "Quantitative Aptitude, Logical Deductions & Spatial Reasoning",
                "core_concepts": """### General Aptitude Mastery
- **Work and Time**:
  - If A does work in $T_A$ and B in $T_B$, combined time is $\\frac{T_A T_B}{T_A + T_B}$.
  - Drainage pipes do negative work.
- **Percentages & Profit**:
  - Profit % is always on Cost Price (CP): $\\frac{SP - CP}{CP} \\times 100$.
- **Spatial Reasoning**:
  - Alternate faces in a cube net are OPPOSITE faces in the folded 3D cube.""",
                "symbol_glossary": [
                    {"symbol": "CP, SP", "meaning": "Cost Price and Selling Price", "domain": "Currency"},
                    {"symbol": "T_A, T_B", "meaning": "Individual task completion times", "domain": "Hours / Days"}
                ],
                "edge_cases": [
                    "Profit Margin: Calculated strictly on CP, not SP.",
                    "Alternate faces in nets NEVER share an edge."
                ],
                "worked_examples": [
                    {
                        "title": "Example 1: Pipes and Cistern Opposing Rates",
                        "problem": "Inlet Pipe A fills a tank in 6 hours. Drain Pipe B empties it in 12 hours. If both open simultaneously, how many hours to fill?",
                        "solution_steps": [
                            "Step 1: LCM of 6 and 12 is 12 units (tank capacity).",
                            "Step 2: Pipe A fills at $+12/6 = +2$ units/hour.",
                            "Step 3: Pipe B drains at $-12/12 = -1$ unit/hour.",
                            "Step 4: Net filling rate $= +2 - 1 = +1$ unit/hour.",
                            "Step 5: Total time $= 12 / 1 = 12$ hours."
                        ],
                        "shortcut_trick": "LCM method: capacity 12. Rate = $2 - 1 = 1$. Time = $12 / 1 = 12$ hours."
                    },
                    {
                        "title": "Example 2: Selling Price with Profit Margin",
                        "problem": "An item with Cost Price Rs. 500 is sold at 20% profit. What is the selling price?",
                        "solution_steps": [
                            "Step 1: Profit amount $= 20\\% \\times 500 = 0.20 \\times 500 = 100$ Rs.",
                            "Step 2: Selling Price $= 500 + 100 = 600$ Rs."
                        ],
                        "shortcut_trick": "$500 \\times 1.20 = 600$ Rs in 2 seconds."
                    },
                    {
                        "title": "Example 3: Relative Speed for Moving Trains",
                        "problem": "Two trains of length 150 m and 250 m travel in opposite directions at 54 km/h and 90 km/h. How many seconds do they take to cross each other?",
                        "solution_steps": [
                            "Step 1: Total distance to cover $= 150 + 250 = 400$ m.",
                            "Step 2: Relative speed in opposite directions $= 54 + 90 = 144$ km/h.",
                            "Step 3: Convert km/h to m/s: $144 \\times (5/18) = 8 \\times 5 = 40$ m/s.",
                            "Step 4: Time to cross $= 400 / 40 = 10$ seconds."
                        ],
                        "shortcut_trick": "Distance / Relative Speed = $400 / (144 \\times 5/18) = 400 / 40 = 10$ s."
                    },
                    {
                        "title": "Example 4: Syllogism Conversion Validity",
                        "problem": "Statements: 1. All engineers are mathematicians. 2. Some mathematicians are poets. Conclusion: Some mathematicians are engineers.",
                        "solution_steps": [
                            "Step 1: Statement 1 is 'All A are B' (Engineers \\subseteq Mathematicians).",
                            "Step 2: By immediate conversion, 'All A are B' guarantees 'Some B are A'.",
                            "Step 3: Therefore, 'Some mathematicians are engineers' is ALWAYS VALID."
                        ],
                        "shortcut_trick": "'All A are B' always implies 'Some B are A'."
                    },
                    {
                        "title": "Example 5: Cube Folding Opposite Faces",
                        "problem": "In an unfolded standard cross-shaped cube net, which squares fold to become opposite faces?",
                        "solution_steps": [
                            "Step 1: In any straight line of squares in a net, alternate squares fold into parallel opposite faces.",
                            "Step 2: Adjacent squares always fold to perpendicular touching faces.",
                            "Step 3: Therefore, alternate squares are opposite faces."
                        ],
                        "shortcut_trick": "Alternate faces in a net never touch: they form opposite faces."
                    }
                ],
                "formula_cheat_sheet": [
                    "Combined work time: (T_A * T_B) / (T_A + T_B)",
                    "km/h to m/s: multiply by 5/18",
                    "Net efficiency = Fill rate - Drain rate"
                ],
                "problem_solving_tricks": ["Use LCM method for time & work to avoid fractional arithmetic."],
                "common_gate_traps": ["Computing profit percentage on SP instead of CP."]
            }
        ]
    }
