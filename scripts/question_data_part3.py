"""
question_data_part3.py
Generators for:
9. Databases (100 Qs)
10. Computer Networks (100 Qs)
11. General Aptitude (100 Qs)

Enriched with 4-part structured step-wise solutions:
1. Formula / Principle Used
2. Step-by-Step Mathematical Calculation
3. ⚡ High-Speed 30-Second Exam Shortcut / Trick
4. ⚠️ GATE Trap Alert
"""

def format_4part_solution(formula, steps, trick, trap, textbook_ref):
    steps_formatted = "\n".join([f"- **Step {i+1}**: {s}" for i, s in enumerate(steps)])
    return (
        f"### 1. Key Formula / Concept Used\n{formula}\n\n"
        f"### 2. Step-by-Step Mathematical Calculation\n{steps_formatted}\n\n"
        f"### 3. ⚡ High-Speed 30-Second Exam Shortcut / Trick\n{trick}\n\n"
        f"### 4. ⚠️ GATE Trap Alert\n{trap}"
    )

def generate_dbms_questions():
    questions = []
    subtopics = [
        ("ER and Relational Models", "ER Diagrams, Participation and Relational Algebra", 15),
        ("SQL Queries", "Joins, Nested Queries, Aggregations and Group By", 15),
        ("Functional Dependencies", "Armstrong Axioms, Attribute Closure and Candidate Keys", 20),
        ("Normalization", "2NF, 3NF, BCNF, Lossless Join and Dependency Preservation", 20),
        ("Indexing and B-Trees", "B and B+ Trees, Height, Fan-out and Search Cost", 15),
        ("Transactions and Concurrency", "Conflict Serializability, Recoverability, 2PL and Deadlocks", 15)
    ]
    
    q_counter = 1
    for topic, sub, count in subtopics:
        for i in range(1, count + 1):
            qid = f"DBMS-{q_counter:03d}"
            marks = 2 if i % 2 == 0 else 1
            qtype = "MCQ"
            tolerance = None

            if sub == "ER Diagrams, Participation and Relational Algebra":
                q_text = "In an Entity-Relationship (ER) model, an entity set $E$ has TOTAL participation in a binary relationship $R$ with cardinality $N:1$ (many-to-one) from $E$ to $F$. What is the MINIMUM number of tables required in a relational schema representation?"
                opts = [
                    "2 tables (Relationship $R$ merged with entity $E$, and separate table for $F$)",
                    "3 tables (separate tables for $E$, $F$, and $R$)",
                    "1 single table combining all entities",
                    "Cannot be represented without NULL values"
                ]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Many-to-One with Total Participation on Many-side: Merge relationship into Many-side table.}$$",
                    steps=[
                        "Entity $E$ participates totally in $R$, meaning every entity in $E$ is associated with at least one entity in $F$.",
                        "The cardinality is $N:1$, meaning each entity in $E$ associates with AT MOST one entity in $F$.",
                        "Together, each $E$ has EXACTLY ONE associated $F$.",
                        "Therefore, the primary key of $F$ can be stored as a NOT NULL foreign key directly inside $E$'s table, merging $R$ with $E$.",
                        "The schema requires exactly 2 tables: `Table_E(E_pk, ..., F_fk)` and `Table_F(F_pk, ...)`."
                    ],
                    trick="Rule: Total participation on the 'Many' side ALWAYS allows collapsing the relationship into the Many-side table. Result = 2 tables!",
                    trap="If participation was PARTIAL, merging could cause NULL foreign keys (which might still be done, but 3 tables avoids NULLs). Here total participation guarantees zero NULLs.",
                    textbook_ref="Korth Ch 6.6"
                )
                ref = "Korth Ch 6.6"
                pit = "Total participation on many side allows relationship merging."

            elif sub == "SQL Queries":
                q_text = "Which of the following SQL clauses is evaluated AFTER the `GROUP BY` clause to filter out aggregated groups?"
                opts = ["`HAVING`", "`WHERE`", "`ORDER BY`", "`DISTINCT`"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{SQL Execution Order: FROM} \\to \\text{WHERE} \\to \\text{GROUP BY} \\to \\text{HAVING} \\to \\text{SELECT} \\to \\text{ORDER BY}$$",
                    steps=[
                        "`WHERE` filters individual tuple rows BEFORE they are grouped.",
                        "`GROUP BY` aggregates remaining rows into groups.",
                        "`HAVING` filters the aggregated group summaries based on aggregate predicates (e.g. `HAVING COUNT(*) > 5`).",
                        "`SELECT` and `ORDER BY` format and sort the final result set."
                    ],
                    trick="Mnemonic: **W**here filters **W**orking rows; **H**aving filters **H**eaps/groups. Having always comes AFTER Group By!",
                    trap="Using aggregate functions like `COUNT(*)` or `AVG()` inside a `WHERE` clause is an illegal SQL syntax error.",
                    textbook_ref="Korth Ch 3.7"
                )
                ref = "Korth Ch 3.7"
                pit = "WHERE filters rows before grouping; HAVING filters groups after grouping."

            elif sub == "Functional Dependencies":
                q_text = "Given relation $R(A, B, C, D)$ with functional dependencies $F = \\{A \\to B, B \\to C, C \\to D, D \\to A\\}$. How many candidate keys does $R$ possess?"
                opts = ["4", "1", "2", "3"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Candidate Key: Minimal attribute set } K \\text{ such that closure } K^+ = R$$",
                    steps=[
                        "Compute closure of single attribute $A$: $A^+ = \\{A\\} \\to \\{A, B\\} \\to \\{A, B, C\\} \\to \\{A, B, C, D\\} = R$. So $A$ is a candidate key.",
                        "Compute closure of $B$: $B^+ = \\{B, C, D, A\\} = R$. So $B$ is a candidate key.",
                        "Compute closure of $C$: $C^+ = \\{C, D, A, B\\} = R$. So $C$ is a candidate key.",
                        "Compute closure of $D$: $D^+ = \\{D, A, B, C\\} = R$. So $D$ is a candidate key.",
                        "Since each single attribute determines all of $R$, no proper subset exists. Total candidate keys $= 4$."
                    ],
                    trick="Notice the cyclic cycle of dependencies: $A \\to B \\to C \\to D \\to A$. In a cycle of length $n$, EVERY single attribute in the cycle is an individual candidate key! $n = 4$ keys.",
                    trap="Do not combine attributes into pairs like $\\{A, B\\}$ (those are superkeys, but NOT candidate keys because candidate keys must be minimal).",
                    textbook_ref="Korth Ch 8.2"
                )
                ref = "Korth Ch 8.2"
                pit = "Every attribute in a cyclic dependency chain is an independent candidate key."

            elif sub == "Normalization":
                q_text = "A relation schema $R$ is in Boyce-Codd Normal Form (BCNF) if for every non-trivial functional dependency $X \\to Y$ in $F^+$:"
                opts = [
                    "$X$ is a Superkey of $R$",
                    "$Y$ is a prime attribute",
                    "$X$ is a candidate key OR $Y$ is a prime attribute",
                    "$X$ is an atomic attribute"
                ]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{BCNF: For every non-trivial } X \\to Y, \\; X \\text{ MUST be a Superkey.}$$",
                    steps=[
                        "By formal definition, BCNF removes ALL functional dependency anomalies by requiring the determinant $X$ of every non-trivial FD to be a superkey.",
                        "If $X$ is not a superkey, the table must be decomposed into BCNF components.",
                        "Option C describes 3NF ($X$ is superkey OR $Y$ is prime attribute), which is a weaker condition that allows non-superkeys on LHS if RHS is prime."
                    ],
                    trick="BCNF = Superkey on Left-Hand Side! No exceptions! 3NF gives an 'escape route' if the right side is prime.",
                    trap="Confusing 3NF with BCNF. 3NF allows prime attributes on RHS; BCNF strictly forbids non-superkey determinants.",
                    textbook_ref="Korth Ch 8.3"
                )
                ref = "Korth Ch 8.3"
                pit = "BCNF strictly requires the LHS to be a superkey."

            elif sub == "Indexing and B-Trees":
                qtype = "NAT"
                # block=1024, ptr=6, key=10
                # p*6 + (p-1)*10 <= 1024 => 16p - 10 <= 1024 => 16p <= 1034 => p <= 64.62 => p = 64
                # max keys = p - 1 = 63
                q_text = "In a $B^+$ tree, disk block size is $1024$ bytes. Each block pointer takes $6$ bytes, and each search key takes $10$ bytes. What is the maximum number of search keys that can fit in an internal node?"
                ans = "63"
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$p \\cdot \\text{Ptr\\_Size} + (p - 1) \\cdot \\text{Key\\_Size} \\le \\text{Block\\_Size}$$",
                    steps=[
                        "An internal node with order $p$ (capacity for $p$ child block pointers) holds $p - 1$ search keys.",
                        "Formulate size equation: $6p + 10(p - 1) \\le 1024$.",
                        "Expand: $6p + 10p - 10 \\le 1024 \\implies 16p \\le 1034$.",
                        "Solve for integer $p$: $p \\le 1034 / 16 = 64.625 \\implies p = 64$ child pointers.",
                        "Maximum keys $= p - 1 = 64 - 1 = 63$ keys."
                    ],
                    trick="Direct formula: $\\lfloor (\\text{Block} + \\text{Key}) / (\\text{Ptr} + \\text{Key}) \\rfloor = \\lfloor 1034 / 16 \\rfloor = 64$ pointers. Subtract 1 gives 63 keys!",
                    trap="Forgetting that internal nodes hold $p - 1$ keys (1 fewer than the number of pointers). Don't give 64 as the answer!",
                    textbook_ref="Korth Ch 11.3"
                )
                ref = "Korth Ch 11.3"
                pit = "Internal node has p pointers and p - 1 keys."

            else: # Transactions & Concurrency
                q_text = "Which of the following concurrency control protocols GUARANTEES that generated schedules are both Conflict Serializable and Cascadeless?"
                opts = [
                    "Strict Two-Phase Locking (Strict 2PL)",
                    "Basic Two-Phase Locking (Basic 2PL)",
                    "Thomas Write Rule without read locks",
                    "Timestamp Ordering Protocol with early writes"
                ]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Strict 2PL: Basic 2PL rules} + \\text{Hold all EXCLUSIVE (write) locks until COMMIT/ABORT.}$$",
                    steps=[
                        "Basic 2PL guarantees that the precedence graph is acyclic, ensuring Conflict Serializability.",
                        "However, Basic 2PL can release locks before commit, allowing other transactions to read uncommitted data (causing cascading aborts).",
                        "Strict 2PL prevents this by holding all exclusive (X) locks until the transaction commits or aborts.",
                        "This ensures no other transaction can read uncommitted updates, guaranteeing Cascadelessness along with Conflict Serializability."
                    ],
                    trick="Strict 2PL = Serializability + Cascadelessness. Rigorous 2PL = Serializability + Cascadelessness + holds Shared locks too.",
                    trap="Basic 2PL does NOT guarantee cascadelessness (it only guarantees conflict serializability).",
                    textbook_ref="Korth Ch 15.1"
                )
                ref = "Korth Ch 15.1"
                pit = "Strict 2PL guarantees both serializability and cascadeless schedules."

            questions.append({
                "id": qid,
                "subject_id": "databases",
                "subject_name": "Databases",
                "topic": topic,
                "subtopic": sub,
                "type": qtype,
                "difficulty": "Easy" if marks == 1 else "Medium",
                "question": q_text,
                "options": opts,
                "correct_answer": ans,
                "tolerance": tolerance,
                "marks": marks,
                "negative_marks": 0.33 if (qtype == "MCQ" and marks == 1) else (0.66 if (qtype == "MCQ" and marks == 2) else 0.0),
                "detailed_solution": sol,
                "textbook_ref": ref,
                "pitfall_warning": pit
            })
            q_counter += 1

    assert len(questions) == 100
    return questions


def generate_networks_questions():
    questions = []
    subtopics = [
        ("Layering and Switching", "OSI, TCP/IP and Delays (Tx, Prop, BDP)", 15),
        ("Data Link Layer", "Framing, Flow Control (Stop-and-Wait, GBN, SR)", 15),
        ("Data Link Layer", "Error Control (CRC, Hamming) and MAC (ALOHA, CSMA/CD)", 15),
        ("Network Layer", "IPv4 Addressing, Subnetting, CIDR and NAT", 20),
        ("Network Layer", "Fragmentation, MTU and Routing (Distance Vector, Link State)", 15),
        ("Transport Layer", "TCP 3-Way Handshake, Flow Control and Congestion Control", 10),
        ("Application Layer", "DNS and HTTP Protocols", 10)
    ]
    
    q_counter = 1
    for topic, sub, count in subtopics:
        for i in range(1, count + 1):
            qid = f"CN-{q_counter:03d}"
            marks = 2 if i % 2 == 0 else 1
            qtype = "MCQ"
            tolerance = None

            if sub == "OSI, TCP/IP and Delays (Tx, Prop, BDP)":
                qtype = "NAT"
                dist = 2000 # km
                speed = 2e8 # m/s
                tp_ms = (dist * 1000) / speed * 1000 # 10 ms
                q_text = f"A link has a distance of ${dist}$ km and signal propagation speed of $2 \\times 10^8$ m/s. What is the propagation delay in milliseconds?"
                ans = f"{int(tp_ms)}"
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$T_p = \\frac{\\text{Distance}}{\\text{Propagation Speed}}$$",
                    steps=[
                        f"Distance in meters: $d = {dist} \\text{{ km}} = {dist} \\times 10^3 = 2 \\times 10^6$ meters.",
                        f"Propagation speed: $v = 2 \\times 10^8$ m/s.",
                        f"Calculate propagation delay: $T_p = \\frac{{2 \\times 10^6}}{{2 \\times 10^8}} = 0.01$ seconds.",
                        f"Convert to milliseconds: $0.01 \\times 1000 = {int(tp_ms)}$ ms."
                    ],
                    trick="Distance in thousands of km over speed in $10^8$: $2000 \\text{ km} / 200 = 10$ ms directly!",
                    trap="Propagation delay depends ONLY on distance and media speed. Bandwidth plays zero role in propagation delay.",
                    textbook_ref="Forouzan Ch 3.6"
                )
                ref = "Forouzan Ch 3.6"
                pit = "Propagation delay is distance divided by speed, independent of bandwidth."

            elif sub == "Framing, Flow Control (Stop-and-Wait, GBN, SR)":
                q_text = "In a Go-Back-N (GBN) sliding window protocol with $k$-bit sequence numbers, what is the MAXIMUM sender window size ($W_s$) allowed to avoid protocol ambiguity?"
                opts = ["$2^k - 1$", "$2^{k-1}$", "$2^k$", "$2^{k-1} - 1$"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$W_s + W_r \\le 2^k \\quad (\\text{In GBN: } W_r = 1) \\implies W_s \\le 2^k - 1$$",
                    steps=[
                        "In GBN ARQ, the receiver window size is strictly $W_r = 1$.",
                        "To prevent ambiguity where the receiver cannot distinguish between duplicate retransmitted frames and newly transmitted frames, the sum of sender and receiver window sizes must not exceed available sequence numbers: $W_s + W_r \\le 2^k$.",
                        "Substitute $W_r = 1$: $W_s + 1 \\le 2^k \\implies W_s \\le 2^k - 1$."
                    ],
                    trick="In GBN: $W_s = 2^k - 1$ (leave 1 space for $W_r=1$). In Selective Repeat: $W_s = W_r = 2^{k-1}$ (split window in half)!",
                    trap="Do not choose $2^k$. If $W_s = 2^k$ and all ACKs are lost, retransmitted frames would look like brand new frames.",
                    textbook_ref="Forouzan Ch 11.2"
                )
                ref = "Forouzan Ch 11.2"
                pit = "In GBN, sender window size is 2^k - 1."

            elif sub == "Error Control (CRC, Hamming) and MAC (ALOHA, CSMA/CD)":
                qtype = "NAT"
                bw = 10 # Mbps
                tp_us = 25 # us
                # L >= 2 * Tp * B = 2 * 25e-6 * 10e6 = 500 bits
                min_frame = int(2 * (tp_us * 1e-6) * (bw * 1e6))
                q_text = f"A CSMA/CD network operates at ${bw}$ Mbps over a broadcast bus with one-way propagation delay of ${tp_us}$ microseconds. What is the MINIMUM frame size in bits to detect collisions?"
                ans = str(min_frame)
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$T_{\\text{tx}} \\ge 2 \\cdot T_p \\implies \\frac{L}{B} \\ge 2 T_p \\implies L_{\\min} = 2 \\cdot T_p \\cdot B$$",
                    steps=[
                        f"Round-Trip Time ($RTT$): $2 \\times T_p = 2 \\times {tp_us} \\; \\mu\\text{{s}} = 50 \\times 10^{{-6}}$ seconds.",
                        f"Bandwidth: $B = {bw} \\text{{ Mbps}} = {bw} \\times 10^6$ bits/second.",
                        f"Calculate frame length: $L_{{\\min}} = (50 \\times 10^{{-6}} \\text{{ s}}) \\times ({bw} \\times 10^6 \\text{{ bps}}) = {min_frame}$ bits."
                    ],
                    trick="Microseconds $\\times$ Megabits cancel out ($10^{-6} \\times 10^6 = 1$)! Simply: $2 \\times 25 \\times 10 = 500$ bits! Instant 5-second mental math.",
                    trap="Using one-way delay $T_p$ instead of round trip $2 T_p$. The collision signal takes round-trip time to return to the transmitter.",
                    textbook_ref="Forouzan Ch 12.1"
                )
                ref = "Forouzan Ch 12.1"
                pit = "Collision detection requires transmission time >= 2 * propagation delay."

            elif sub == "IPv4 Addressing, Subnetting, CIDR and NAT":
                slash = 26
                host_bits = 32 - slash # 6
                usable = (2**host_bits) - 2 # 62
                q_text = f"In an IPv4 network using CIDR notation, what is the maximum number of USABLE host addresses in a `/{slash}` subnet?"
                opts = [str(usable), str(2**host_bits), str(usable + 1), str(usable - 1)]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Usable Hosts} = 2^{(32 - \\text{prefix})} - 2$$",
                    steps=[
                        f"Total IPv4 address bits $= 32$.",
                        f"Host bits $= 32 - \\text{{prefix}} = 32 - {slash} = {host_bits}$ bits.",
                        f"Total IP addresses allocated $= 2^{{{host_bits}}} = {2**host_bits}$.",
                        f"Subtract 2 reserved addresses (Network ID with all host 0s, and Direct Broadcast with all host 1s): ${2**host_bits} - 2 = {usable}$ usable hosts."
                    ],
                    trick="/26 has $32 - 26 = 6$ host bits. $2^6 - 2 = 64 - 2 = 62$ hosts instantly.",
                    trap="Forgetting to subtract 2. The question asks for USABLE hosts, not total IP addresses.",
                    textbook_ref="Forouzan Ch 19.2"
                )
                ref = "Forouzan Ch 19.2"
                pit = "Always subtract 2 for network address and broadcast address."

            elif sub == "Fragmentation, MTU and Routing (Distance Vector, Link State)":
                q_text = "The Count-to-Infinity problem in Distance Vector routing algorithms is caused by:"
                opts = [
                    "Routing loops and slow convergence when a link fails",
                    "Packet fragmentation when MTU is exceeded",
                    "Dijkstra shortest path algorithm negative cycles",
                    "TTL field reaching zero"
                ]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Bellman-Ford Distance Vector: Nodes only know neighbors' distance estimates without full topology.}$$",
                    steps=[
                        "In distance-vector routing, each node exchanges distance vectors only with direct neighbors.",
                        "When a link breaks, node $A$ learns of the breakage, but neighbor $B$ still advertises a path through $A$ to the destination.",
                        "$A$ mistakenly thinks $B$ has an alternative path, incrementing its metric, which $B$ then adopts and increments again.",
                        "This mutual reinforcement causes the metric to slowly count up to infinity until an upper bound (e.g. 16 in RIP) is reached."
                    ],
                    trick="Count-to-Infinity = Routing loop in Distance Vector! Solved by Split Horizon with Poison Reverse.",
                    trap="Link State routing does NOT suffer from Count-to-Infinity because every node has the complete global topology map.",
                    textbook_ref="Forouzan Ch 20.2"
                )
                ref = "Forouzan Ch 20.2"
                pit = "Count-to-infinity is specific to distance vector routing."

            elif sub == "Transport Layer":
                q_text = "In TCP Congestion Control, upon receiving 3 DUPLICATE ACKs, the Fast Retransmit and Fast Recovery mechanism sets the Congestion Window ($cwnd$) to:"
                opts = [
                    "$ssthresh + 3 \\text{ MSS}$ (where $ssthresh = cwnd / 2$)",
                    "$1 \\text{ MSS}$",
                    "Original initial window size ($2 \\text{ MSS}$)",
                    "Receiver advertised window ($rwnd$)"
                ]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{3 Duplicate ACKs: } ssthresh = cwnd / 2, \\quad cwnd = ssthresh + 3 \\cdot \\text{MSS} \\quad (\\text{Fast Recovery})$$",
                    steps=[
                        "Receiving 3 duplicate ACKs indicates that a packet was lost, but subsequent packets are still reaching the receiver (light congestion).",
                        "TCP immediately retransmits the missing segment (Fast Retransmit).",
                        "Instead of dropping $cwnd$ all the way to 1 MSS (which happens only on a severe TIMEOUT), it sets $ssthresh = cwnd / 2$ and inflates $cwnd = ssthresh + 3$ MSS to account for the 3 segments that left the network.",
                        "It then stays in Congestion Avoidance (linear growth) without restarting Slow Start."
                    ],
                    trick="Timeout = Severe crash (drops to $1$ MSS)! 3 Duplicate ACKs = Minor hiccup (drops to HALF $+ 3$ MSS in Fast Recovery)!",
                    trap="Confusing Timeout (resets to 1 MSS) with 3 Duplicate ACKs (enters Fast Recovery at half window).",
                    textbook_ref="Forouzan Ch 24.3"
                )
                ref = "Forouzan Ch 24.3"
                pit = "3 duplicate ACKs triggers Fast Recovery, not a reset to 1 MSS."

            else: # Application Layer
                q_text = "Which transport layer protocol and default port is primarily utilized by the Domain Name System (DNS) for standard user name resolution queries?"
                opts = ["UDP on Port 53", "TCP on Port 53", "UDP on Port 80", "TCP on Port 443"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{DNS standard query: UDP Port 53} \\quad \\text{vs} \\quad \\text{DNS Zone transfer: TCP Port 53}$$",
                    steps=[
                        "DNS client queries are short, single request-response transactions.",
                        "UDP on port 53 is used because it requires no connection setup (no 3-way handshake overhead), delivering minimal latency.",
                        "TCP on port 53 is only used when the response exceeds 512 bytes or during authoritative zone transfers between DNS servers."
                    ],
                    trick="DNS lookups need speed $\\implies$ connectionless UDP on port 53!",
                    trap="Remembering only TCP or only UDP. DNS uses UDP for lookups and TCP for zone transfers.",
                    textbook_ref="Forouzan Ch 25.1"
                )
                ref = "Forouzan Ch 25.1"
                pit = "DNS uses UDP 53 for queries and TCP 53 for zone transfers."

            questions.append({
                "id": qid,
                "subject_id": "computer_networks",
                "subject_name": "Computer Networks",
                "topic": topic,
                "subtopic": sub,
                "type": qtype,
                "difficulty": "Easy" if marks == 1 else "Medium",
                "question": q_text,
                "options": opts,
                "correct_answer": ans,
                "tolerance": tolerance,
                "marks": marks,
                "negative_marks": 0.33 if (qtype == "MCQ" and marks == 1) else (0.66 if (qtype == "MCQ" and marks == 2) else 0.0),
                "detailed_solution": sol,
                "textbook_ref": ref,
                "pitfall_warning": pit
            })
            q_counter += 1

    assert len(questions) == 100
    return questions


def generate_aptitude_questions():
    questions = []
    subtopics = [
        ("Verbal Aptitude", "Grammar, Subject-Verb Agreement and Tenses", 15),
        ("Verbal Aptitude", "Vocabulary, Synonyms, Antonyms and Analogies", 15),
        ("Quantitative Aptitude", "Number Systems, Percentages, Profit and Loss", 20),
        ("Quantitative Aptitude", "Work & Time, Speed Distance & Time, Ratios", 20),
        ("Analytical Aptitude", "Logical Deductions, Syllogisms and Blood Relations", 15),
        ("Spatial Aptitude", "Paper Folding, 2D Transformations and Rotation", 15)
    ]
    
    q_counter = 1
    for topic, sub, count in subtopics:
        for i in range(1, count + 1):
            qid = f"GA-{q_counter:03d}"
            marks = 2 if i % 2 == 0 else 1
            qtype = "MCQ"
            tolerance = None

            if sub == "Grammar, Subject-Verb Agreement and Tenses":
                q_text = "Select the grammatically correct option to fill in the blank:\n\"Neither the project manager nor the software developers ________ present at yesterday's emergency briefing.\""
                opts = ["were", "was", "is", "have"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$\\text{Rule of Proximity: In 'Neither... nor...', the verb agrees with the CLOSER subject.}$",
                    steps=[
                        "Two subjects are joined by 'Neither... nor...': Subject 1 = 'the project manager' (singular), Subject 2 = 'the software developers' (plural).",
                        "By the grammatical rule of proximity, the verb must agree with the subject closest to the verb position.",
                        "Subject 2 ('the software developers') is plural and closest to the blank.",
                        "The sentence refers to past time ('yesterday'), so the plural past verb 'were' is required."
                    ],
                    trick="Look directly at the word immediately before the blank! 'developers' is plural $\\implies$ use plural verb 'were'!",
                    trap="Do not let 'neither' deceive you into choosing singular 'was'. With 'nor', proximity to the closer noun governs agreement.",
                    textbook_ref="R.S. Aggarwal Verbal Reasoning"
                )
                ref = "R.S. Aggarwal Verbal Reasoning"
                pit = "Verb agrees with the closer subject in neither-nor constructions."

            elif sub == "Vocabulary, Synonyms, Antonyms and Analogies":
                q_text = "Choose the word that is most nearly OPPOSITE in meaning (Antonym) to **EPHEMERAL**:"
                opts = ["Permanent", "Fleeting", "Transient", "Evanescent"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Ephemeral } = \\text{Lasting for a very short time; transient.}$$",
                    steps=[
                        "Definition: 'Ephemeral' originates from Greek 'ephemeros' (lasting only one day).",
                        "Synonyms: Fleeting, transient, evanescent, momentary.",
                        "Antonym: Permanent, perpetual, eternal, everlasting.",
                        "The exact antonym is 'Permanent'."
                    ],
                    trick="Ephemeral sounds like 'effervescent' (bubbles that vanish quickly). The opposite is something that lasts forever: Permanent.",
                    trap="Options B, C, D are all synonyms. Do not pick a synonym when an antonym is requested.",
                    textbook_ref="R.S. Aggarwal Verbal Reasoning"
                )
                ref = "R.S. Aggarwal Verbal Reasoning"
                pit = "Fleeting and transient are synonyms, not antonyms."

            elif sub == "Number Systems, Percentages, Profit and Loss":
                qtype = "NAT"
                cp = 500
                profit_pct = 20
                sp = cp * (1 + profit_pct / 100.0) # 600
                q_text = f"An item purchased at a Cost Price of Rs. ${cp}$ is sold at a profit margin of ${profit_pct}\\%$. What is the Selling Price in Rs.?"
                ans = f"{int(sp)}"
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$\\text{Selling Price} = \\text{Cost Price} \\times \\left(1 + \\frac{\\text{Profit } \\%}{100}\\right)$$",
                    steps=[
                        f"Cost Price ($CP$) = Rs. ${cp}$.",
                        f"Profit percentage = ${profit_pct}\\%$.",
                        f"Profit amount $= {cp} \\times \\frac{{{profit_pct}}}{{100}} = {cp * profit_pct // 100}$ Rs.",
                        f"Selling Price $= CP + \\text{{Profit}} = {cp} + {cp * profit_pct // 100} = {int(sp)}$ Rs."
                    ],
                    trick="$20\\%$ of $500 = 100$. $500 + 100 = 600$ Rs! 3-second calculation.",
                    trap="Profit percentage is ALWAYS computed relative to the Cost Price (CP), never the Selling Price (SP).",
                    textbook_ref="R.S. Aggarwal Quantitative Aptitude"
                )
                ref = "R.S. Aggarwal Quantitative Aptitude"
                pit = "Profit is calculated on cost price."

            elif sub == "Work & Time, Speed Distance & Time, Ratios":
                qtype = "NAT"
                t_pipeA = 6
                t_pipeB = 12
                # 1/6 - 1/12 = 1/12 => 12 hours
                net_t = 12
                q_text = f"Inlet Pipe A can fill a reservoir in ${t_pipeA}$ hours, while Drainage Pipe B can completely empty it in ${t_pipeB}$ hours. If both pipes are opened simultaneously when the reservoir is empty, in how many hours will the reservoir be completely full?"
                ans = str(net_t)
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$\\text{Net Rate} = \\frac{1}{T_{\\text{fill}}} - \\frac{1}{T_{\\text{drain}}} = \\frac{1}{T_{\\text{net}}}$$",
                    steps=[
                        f"Inlet filling rate $= +1/{t_pipeA}$ tank per hour.",
                        f"Drainage emptying rate $= -1/{t_pipeB}$ tank per hour.",
                        f"Net filling rate $= \\frac{{1}}{{{t_pipeA}}} - \\frac{{1}}{{{t_pipeB}}} = \\frac{{2 - 1}}{{12}} = \\frac{{1}}{{12}}$ tank per hour.",
                        f"Total time required to fill $= 1 / (1/12) = {net_t}$ hours."
                    ],
                    trick="Assume total capacity is $\\text{LCM}(6, 12) = 12$ units. Pipe A fills $+2$ units/hr. Pipe B empties $-1$ unit/hr. Net fills $+1$ unit/hr. Total time $= 12 / 1 = 12$ hours!",
                    trap="Remember that drainage pipes do NEGATIVE work: subtract emptying rate from filling rate.",
                    textbook_ref="R.S. Aggarwal Quantitative Aptitude"
                )
                ref = "R.S. Aggarwal Quantitative Aptitude"
                pit = "Drainage pipes perform negative work."

            elif sub == "Analytical Aptitude":
                q_text = "Statements:\n1. All algorithm researchers are mathematicians.\n2. Some mathematicians are philosophers.\nConclusions:\nI. Some algorithm researchers are philosophers.\nII. Some mathematicians are algorithm researchers."
                opts = ["Only Conclusion II follows", "Only Conclusion I follows", "Both Conclusions I and II follow", "Neither Conclusion follows"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$\\text{Syllogism Conversion: 'All A are B' } \\implies \\text{'Some B are A' is ALWAYS valid.}$",
                    steps=[
                        "Analyze Statement 1: 'All algorithm researchers are mathematicians' ($A \\subseteq M$).",
                        "Conversion: Since $A \\subseteq M$ and $A \\neq \\emptyset$, it logically follows that $M \\cap A \\neq \\emptyset$ ('Some mathematicians are algorithm researchers'). Thus, Conclusion II is ALWAYS valid.",
                        "Analyze Conclusion I: 'Some algorithm researchers are philosophers'. Statement 2 says 'Some mathematicians are philosophers' ($M \\cap P \\neq \\emptyset$).",
                        "However, the philosophers could belong entirely to the part of $M$ that does NOT overlap with $A$. We can draw a valid Venn diagram where $A \\cap P = \\emptyset$.",
                        "Therefore, Conclusion I does not necessarily follow. Only Conclusion II follows."
                    ],
                    trick="Immediate conversion: 'All A are B' immediately implies 'Some B are A'. Conclusion II is guaranteed in 2 seconds!",
                    trap="Do not assume transitive overlap across 'Some': 'All A are B' and 'Some B are C' does NOT guarantee 'Some A are C'.",
                    textbook_ref="R.S. Aggarwal Non-Verbal Reasoning"
                )
                ref = "R.S. Aggarwal Non-Verbal Reasoning"
                pit = "All A are B implies Some B are A; transitive some is invalid."

            else: # Spatial Aptitude
                q_text = "When an unfolded 2D paper net of a standard cube has alternate squares in a single row, in the folded 3D cube those two squares will ALWAYS be:"
                opts = [
                    "OPPOSITE faces to each other",
                    "ADJACENT faces sharing an edge",
                    "Intersecting faces",
                    "Diagonally skewed edges"
                ]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Cube Folding Rule: Alternate squares in a straight row/column fold into OPPOSITE faces.}$$",
                    steps=[
                        "In any standard cube net, consider three contiguous squares in a straight line: $X - Y - Z$.",
                        "When folded along the two crease lines at 90 degrees each, square $Y$ acts as the connecting base.",
                        "Square $X$ folds up to form one wall, and square $Z$ folds up to form the parallel opposing wall.",
                        "Therefore, alternate squares $X$ and $Z$ become parallel OPPOSITE faces and can never touch or share an edge."
                    ],
                    trick="The Golden Rule of Dice Nets: Alternate faces NEVER touch! They are always on opposite sides of the 3D cube.",
                    trap="Assuming adjacent faces in the net are opposite. Adjacent squares fold to perpendicular faces; alternate squares fold to opposite faces.",
                    textbook_ref="GATE Spatial Aptitude Guidelines"
                )
                ref = "GATE Spatial Aptitude Guidelines"
                pit = "Alternate squares in net are opposite faces in 3D cube."

            questions.append({
                "id": qid,
                "subject_id": "general_aptitude",
                "subject_name": "General Aptitude",
                "topic": topic,
                "subtopic": sub,
                "type": qtype,
                "difficulty": "Easy" if marks == 1 else "Medium",
                "question": q_text,
                "options": opts,
                "correct_answer": ans,
                "tolerance": tolerance,
                "marks": marks,
                "negative_marks": 0.33 if (qtype == "MCQ" and marks == 1) else (0.66 if (qtype == "MCQ" and marks == 2) else 0.0),
                "detailed_solution": sol,
                "textbook_ref": ref,
                "pitfall_warning": pit
            })
            q_counter += 1

    assert len(questions) == 100
    return questions

if __name__ == "__main__":
    db = generate_dbms_questions()
    net = generate_networks_questions()
    ga = generate_aptitude_questions()
    print(f"Generated enriched part 3: DBMS={len(db)}, CN={len(net)}, GA={len(ga)}")
