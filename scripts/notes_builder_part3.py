"""
notes_builder_part3.py
Exhaustive IIT-Professor Lecture-Grade Textbook Notes for:
7. Compiler Design (6 chapters, with Three-Address Code)
8. Operating Systems (6 chapters)
9. Databases (6 chapters)
10. Computer Networks (6 chapters, with DNS Application Layer)
11. General Aptitude (5 chapters)

Every chapter features:
- IIT Professor's Conceptual Foundation & First-Principles Genesis
- Formal Mathematical Formulations, Lemmas & Invariants ($$ and $)
- Socratic Diagnostic Question & Conceptual Paradox Resolution
- Multi-Paragraph Detailed Subtopic Exposition
- Symbol & Notation Glossary with Mathematical Domains
- Critical Edge Cases & Boundary Conditions
- 5 Worked Numerical Examples with Complete Step-by-Step Derivations & 30-Second Exam Shortcuts
- Formula Cheat Sheet, Problem-Solving Tricks, and Common GATE Traps
"""

def create_worked_ex(title, problem, steps, trick):
    return {
        "title": title,
        "problem": problem,
        "solution_steps": steps,
        "shortcut_trick": trick
    }

def get_compiler_notes():
    return {
        "subject_id": "compiler_design",
        "subject_name": "Compiler Design",
        "code": "CD",
        "weightage": "4-6 Marks",
        "overview": "Compiler Design bridges high-level algorithmic abstractions and concrete target machine instructions through syntax-directed phases: lexical analysis, context-free parsing, attribute evaluation, intermediate three-address code generation, and machine code optimization.",
        "textbook_sources": [
            "Alfred V. Aho, Monica S. Lam, Ravi Sethi, Jeffrey D. Ullman - Compilers: Principles, Techniques, and Tools (Dragon Book, 2nd Ed)",
            "Keith D. Cooper & Linda Torczon - Engineering a Compiler (3rd Ed)"
        ],
        "chapters": [
            {
                "chapter_id": "cd_lex",
                "title": "Lexical Analysis & Regular Expressions",
                "core_concepts": """### Lexical Analysis: Automata-Driven Tokenization
The Lexical Analyzer (Scanner) reads the continuous character stream of source code and groups characters into meaningful atomic units called **tokens**.

#### 1. Terminology
- **Token**: Abstract syntactic category returned to parser (e.g. `<id, pointer>`, `<num, 42>`, `<relop, LE>`).
- **Lexeme**: The concrete sequence of characters in the source text matching a pattern (e.g. `count`, `3.1415`).
- **Pattern**: The formal regular expression defining the lexical specification of a token.

#### 2. Input Buffering & Lookahead
- Scanning identifiers and numbers requires lookahead. Using a two-buffer scheme (each of size $N$ bytes, with EOF sentinels) prevents disk thrashing.
- Pointers: `lexeme_beginning` and `forward`. If `forward` reaches the end of buffer 1, buffer 2 is reloaded.
- Maximum lexeme length safely recognized without reload conflicts is strictly bounded by buffer size $N$.

#### 3. Conflict Resolution Rules in Lexical Analyzers
1. **Longest Match (Maximal Munch)**: The lexer greedily prefers the longest prefix matching any pattern (e.g. `---x` is tokenized as `--` followed by `-` followed by `x`, NOT three subtractions).
2. **Rule Priority (First Match)**: If multiple patterns match the exact same longest prefix, the rule listed earliest in the Lex specification wins (e.g. keyword `while` takes precedence over general identifier pattern `[a-z]+`).""",
                "professors_insight": "In GATE token counting questions, the most common trap is string literals. A string literal like `\"Value = %d\\n\"` is ONE single token, regardless of spaces, punctuation, or format specifiers inside it! Also, preprocessor directives (like `#include <stdio.h>`) and comments are discarded by the preprocessor/lexer and do NOT count as tokens in the compiled translation unit.",
                "formal_theorems": [
                    "Maximal Munch Invariant: At each step, the scanner transitions until no valid DFA state exists, then rolls back to the most recently visited accepting state.",
                    "Thompson's NFA Construction Theorem: An NFA recognizing regex r of length n can be constructed in O(n) time with at most 2n states."
                ],
                "socratic_probe": {
                    "question": "Why are comments stripped in the lexical analysis phase rather than parsed by Context-Free Grammars?",
                    "answer": "Comments can legally appear between any two tokens in a programming language. If comments were handled in the grammar, every single production rule in the CFG would have to interleave optional comment non-terminals, causing an exponential explosion in parser table states and parsing overhead. The lexer discards comments in simple linear time O(n)."
                },
                "subtopics": [
                    {
                        "title": "Lexical Error Detection and Panic Mode Recovery",
                        "content": "A lexical error occurs when no prefix of the remaining input matches any regular expression pattern. Panic mode recovery deletes successive characters until a recognized character is encountered. Other recovery strategies include deleting an extraneous character, inserting a missing character, replacing an invalid character, or transposing two adjacent characters."
                    },
                    {
                        "title": "DFA State Minimization in Lex Tools",
                        "content": "Automated tools like `lex` and `flex` convert regular expressions into an NFA using Thompson's construction, convert the NFA to a DFA using Subset Construction, and minimize the resulting DFA using Hopcroft's partition refinement algorithm to guarantee optimal tokenization speed."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "\\Sigma", "meaning": "Source character set alphabet (ASCII/UTF-8)", "domain": "Lexical Analysis"},
                    {"symbol": "<id, \\text{entry}>", "meaning": "Token tuple (token class, symbol table index)", "domain": "Tokens"}
                ],
                "edge_cases": [
                    "Nested comment syntax: Standard regex cannot match nested comments /* /* */ */ because regular languages cannot maintain unbounded counting of nesting depth.",
                    "Lookahead for float literals: In Fortran `DO 10 I = 1.25` is an assignment to variable `DO10I`, while `DO 10 I = 1, 25` is a loop; requires lookahead past the number to see the comma."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Strict Token Count in C Program Fragment",
                        "Count exact tokens in: printf(\"%d + %d = %d\", a, b, a + b);",
                        [
                            "Step 1: Identify tokens sequentially:",
                            "  1. printf (identifier)",
                            "  2. ( (left parenthesis)",
                            "  3. \"%d + %d = %d\" (string literal - counts as ONE token)",
                            "  4. , (comma)",
                            "  5. a (identifier)",
                            "  6. , (comma)",
                            "  7. b (identifier)",
                            "  8. , (comma)",
                            "  9. a (identifier)",
                            "  10. + (arithmetic operator)",
                            "  11. b (identifier)",
                            "  12. ) (right parenthesis)",
                            "  13. ; (semicolon)",
                            "Step 2: Total count = 13 tokens."
                        ],
                        "Total = 13 tokens (string literal counts as 1 single token)."
                    ),
                    create_worked_ex(
                        "Example 2: Maximal Munch Tokenization Conflict",
                        "How is the character sequence 'x+++++y' tokenized in C under the maximal munch rule?",
                        [
                            "Step 1: First token: 'x' (identifier).",
                            "Step 2: From '+++++y': Longest match for '++' matches post-increment operator (two characters).",
                            "Step 3: Next longest match for '++' matches another increment operator.",
                            "Step 4: Next is single '+' (addition operator).",
                            "Step 5: Finally 'y' (identifier).",
                            "Step 6: Resulting token sequence: [x, ++, ++, +, y]."
                        ],
                        "Tokens: x, ++, ++, +, y."
                    ),
                    create_worked_ex(
                        "Example 3: Buffer Pairs Window Bound",
                        "A lexer uses two buffers of size 4096 bytes each. What is the maximum lexeme length it can safely read without risking a buffer reload overwrite?",
                        [
                            "Step 1: With two buffers of size N, the forward pointer can advance at most N bytes ahead of lexeme_beginning.",
                            "Step 2: If a lexeme exceeds N = 4096 bytes, reloading the inactive buffer would overwrite the start of the uncommitted lexeme.",
                            "Step 3: Maximum safe lexeme length = N = 4096 bytes."
                        ],
                        "Max length = N = 4096 bytes."
                    ),
                    create_worked_ex(
                        "Example 4: Regular Expression for C Floating-Point Constants",
                        "Construct a regular expression that accepts unsigned decimal floating-point numbers with optional fractional and exponential parts.",
                        [
                            "Step 1: Digits: D = [0-9]+.",
                            "Step 2: Optional fraction: ('.' D)?",
                            "Step 3: Optional exponent: ([eE] [+-]? D)?",
                            "Step 4: Combined: D '.' D ([eE] [+-]? D)? | D [eE] [+-]? D."
                        ],
                        "Regex: [0-9]+ ('.' [0-9]+)? ([eE] [+-]? [0-9]+)?"
                    ),
                    create_worked_ex(
                        "Example 5: Keywords vs Identifiers Priority Resolution",
                        "If keyword 'if' and identifier pattern '[a-z]+' are both valid, why is 'if' tokenized as KEYWORD?",
                        [
                            "Step 1: Both patterns match the 2-character lexeme 'if' with equal length.",
                            "Step 2: Maximal munch results in a tie.",
                            "Step 3: Lexer breaks ties by Rule Priority: the pattern declared first in the specification file wins.",
                            "Step 4: Since keyword rules precede general identifier rules, 'if' is recognized as a KEYWORD."
                        ],
                        "Rule Priority breaks length ties in favor of keywords."
                    )
                ],
                "formula_cheat_sheet": [
                    "Maximal munch: Longest prefix match wins",
                    "Tie break: First declared rule wins",
                    "Buffer pair max lexeme: N bytes",
                    "String literal: Exactly 1 token"
                ],
                "problem_solving_tricks": [
                    "Treat string literals as a single token regardless of what is written inside the quotes.",
                    "Operators with multiple characters (++, ==, ->, <=) are always matched before single characters."
                ],
                "common_gate_traps": [
                    "Counting individual words or format specifiers inside a printf string literal as tokens.",
                    "Counting #include lines or comments as tokens (preprocessor eliminates them!)."
                ]
            },
            {
                "chapter_id": "cd_parsing_topdown",
                "title": "Top-Down Parsing: LL(1), FIRST & FOLLOW",
                "core_concepts": """### Top-Down Syntax Analysis & LL(1) Grammars
Top-down parsers construct parse trees starting from the root start symbol down to the leaves, predicting productions via lookahead.

#### 1. FIRST and FOLLOW Sets
- **$\\text{FIRST}(\\alpha)$**: Set of terminals that can appear as the first symbol of a string derived from $\\alpha$.
  - If $\\alpha \\Rightarrow^* \\epsilon$, then $\\epsilon \\in \\text{FIRST}(\\alpha)$.
- **$\\text{FOLLOW}(A)$**: Set of terminals that can appear immediately to the right of non-terminal $A$ in some sentential form ($S \\Rightarrow^* \\alpha A a \\beta$).
  - $\\$ \\in \\text{FOLLOW}(S)$ (end-marker is in FOLLOW of start symbol).
  - If $A \\to \\alpha B \\beta$, then $(\\text{FIRST}(\\beta) \\setminus \\{\\epsilon\\}) \\subseteq \\text{FOLLOW}(B)$.
  - If $A \\to \\alpha B$ OR ($A \\to \\alpha B \\beta$ and $\\epsilon \\in \\text{FIRST}(\\beta)$), then $\\text{FOLLOW}(A) \\subseteq \\text{FOLLOW}(B)$.
  - **$\\epsilon$ NEVER belongs to any FOLLOW set!**

#### 2. LL(1) Grammar Invariant
A grammar is $LL(1)$ ($L$: Left-to-right scan; $L$: Leftmost derivation; $1$: 1 terminal lookahead) if and only if for every non-terminal production choice $A \\to \\alpha \\mid \\beta$:
1. $\\text{FIRST}(\\alpha) \\cap \\text{FIRST}(\\beta) = \\emptyset$.
2. If $\\alpha \\Rightarrow^* \\epsilon$, then $\\text{FIRST}(\\beta) \\cap \\text{FOLLOW}(A) = \\emptyset$.
- **Disqualifiers for LL(1)**:
  - Any grammar with **Left Recursion** ($A \\to A \\alpha$) is **NEVER LL(1)**!
  - Any grammar that is **Ambiguous** is **NEVER LL(1)**!
  - Any grammar requiring **Left Factoring** ($A \\to \\alpha \\beta_1 \\mid \\alpha \\beta_2$) is **NOT LL(1)**.""",
                "professors_insight": "In GATE, you can immediately disqualify a grammar from being LL(1) without computing full FIRST/FOLLOW tables if: 1. It contains direct or indirect left recursion. 2. It has common prefixes (needs left factoring). 3. It is ambiguous (like dangling else). If a grammar has $A \\to \\alpha \\mid \\epsilon$, the cell in the LL(1) table for row $A$ and column $a$ contains multiple entries if $a \\in \\text{FIRST}(\\alpha) \\cap \\text{FOLLOW}(A)$.",
                "formal_theorems": [
                    "LL(1) Determinism Condition: A CFG is LL(1) iff for all A -> alpha | beta, FIRST(alpha . FOLLOW(A)) ^ FIRST(beta . FOLLOW(A)) = emptyset.",
                    "Left Recursion Elimination Theorem: A -> A alpha | beta converts to A -> beta A', A' -> alpha A' | epsilon."
                ],
                "socratic_probe": {
                    "question": "Can an ambiguous grammar ever be converted into an LL(1) grammar?",
                    "answer": "Sometimes yes, sometimes no! If the language is inherently ambiguous, NO LL(1) grammar can ever exist (because LL(1) grammars are strictly unambiguous). However, if only the grammar specification was ambiguous (e.g. dangling else or operator precedence), rewrite rules can disambiguate it into an equivalent LL(1) grammar."
                },
                "subtopics": [
                    {
                        "title": "Left Recursion Elimination Algorithm",
                        "content": "Direct left recursion: $A \\to A \\alpha_1 \\mid \\dots \\mid A \\alpha_m \\mid \\beta_1 \\mid \\dots \\mid \\beta_n$ (where $\\beta_i$ do not start with $A$) is eliminated by introducing a new non-terminal: $A \\to \\beta_1 A' \\mid \\dots \\mid \\beta_n A'$ and $A' \\to \\alpha_1 A' \\mid \\dots \\mid \\alpha_m A' \\mid \\epsilon$."
                    },
                    {
                        "title": "Recursive Descent Parser Architecture",
                        "content": "In a predictive recursive descent parser, each non-terminal maps to a program procedure. The lookahead symbol indexes into the LL(1) parsing table to execute the matching production clause without backtracking."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "\\text{FIRST}(\\alpha)", "meaning": "Set of initial terminal symbols derived from string \\alpha", "domain": "Top-Down Parsing"},
                    {"symbol": "\\text{FOLLOW}(A)", "meaning": "Set of terminal symbols that can follow non-terminal A", "domain": "Top-Down Parsing"},
                    {"symbol": "\\$", "meaning": "Input end-marker sentinel", "domain": "Parsing"}
                ],
                "edge_cases": [
                    "Epsilon in FOLLOW: FOLLOW sets NEVER contain epsilon; they only contain terminal symbols and $.",
                    "Nullable non-terminals: If A -> eps, eps must be included in FIRST(A)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: FIRST and FOLLOW Computation",
                        "Compute FIRST and FOLLOW for: S -> A B, A -> a | eps, B -> b | eps.",
                        [
                            "Step 1: Compute FIRST sets:",
                            "  FIRST(A) = {a, eps}.",
                            "  FIRST(B) = {b, eps}.",
                            "  FIRST(S): Since A can derive eps, FIRST(S) = (FIRST(A) \\ {eps}) U FIRST(B) = {a, b, eps}.",
                            "Step 2: Compute FOLLOW sets:",
                            "  FOLLOW(S) = {$} (start symbol).",
                            "  FOLLOW(A): B follows A. Thus (FIRST(B) \\ {eps}) = {b} is in FOLLOW(A). Since B derives eps, FOLLOW(S) = {$} is also in FOLLOW(A). FOLLOW(A) = {b, $}.",
                            "  FOLLOW(B): B is at the end of S. Thus FOLLOW(S) = {$} is in FOLLOW(B). FOLLOW(B) = {$}.",
                            "Step 3: Summary: FIRST(S)={a,b,eps}, FOLLOW(A)={b,$}, FOLLOW(B)={$}."
                        ],
                        "FIRST(S)={a,b,eps}, FOLLOW(A)={b,$}, FOLLOW(B)={$}"
                    ),
                    create_worked_ex(
                        "Example 2: Testing LL(1) Grammar Condition",
                        "Is the grammar S -> a S b | a b LL(1)?",
                        [
                            "Step 1: Non-terminal S has two choices: alpha = a S b and beta = a b.",
                            "Step 2: Compute FIRST(alpha) = {a}.",
                            "Step 3: Compute FIRST(beta) = {a}.",
                            "Step 4: Check LL(1) condition: FIRST(alpha) n FIRST(beta) = {a} n {a} = {a} != emptyset.",
                            "Step 5: Violates Condition 1. The grammar is NOT LL(1) (requires left factoring!)."
                        ],
                        "NOT LL(1) because FIRST sets intersect: {a}."
                    ),
                    create_worked_ex(
                        "Example 3: Eliminating Left Recursion",
                        "Eliminate left recursion from: E -> E + T | T.",
                        [
                            "Step 1: Here alpha = + T and beta = T.",
                            "Step 2: Apply standard formula: E -> beta E' and E' -> alpha E' | eps.",
                            "Step 3: Resulting productions:",
                            "  E -> T E'",
                            "  E' -> + T E' | eps."
                        ],
                        "E -> T E', E' -> + T E' | eps."
                    ),
                    create_worked_ex(
                        "Example 4: LL(1) Table Conflict Identification",
                        "Grammar: S -> A a, A -> b | eps. Compute LL(1) parsing table entry for M[A, a].",
                        [
                            "Step 1: For production A -> b: placed in M[A, b] (since FIRST(b) = {b}).",
                            "Step 2: For production A -> eps: placed in M[A, terminal] for all terminals in FOLLOW(A).",
                            "Step 3: Compute FOLLOW(A): S -> A a implies 'a' follows A. Thus FOLLOW(A) = {a}.",
                            "Step 4: Entry M[A, a] contains production A -> eps.",
                            "Step 5: Since M[A, a] has exactly 1 production, there is no conflict at this cell."
                        ],
                        "M[A, a] = { A -> eps }."
                    ),
                    create_worked_ex(
                        "Example 5: Left Factoring Transformation",
                        "Left factor grammar: A -> a B 1 | a B 2 | c.",
                        [
                            "Step 1: Common prefix is 'a B'.",
                            "Step 2: Factor out 'a B': A -> a B A' | c.",
                            "Step 3: New production: A' -> 1 | 2.",
                            "Step 4: Now FIRST(a B A') = {a} and FIRST(c) = {c} are disjoint."
                        ],
                        "A -> a B A' | c, A' -> 1 | 2."
                    )
                ],
                "formula_cheat_sheet": [
                    "LL(1) requires: FIRST(alpha) n FIRST(beta) = emptyset",
                    "If nullable: FIRST(beta) n FOLLOW(A) = emptyset",
                    "FOLLOW(S) always contains $",
                    "FOLLOW sets NEVER contain epsilon",
                    "Left recursion grammar is NEVER LL(1)"
                ],
                "problem_solving_tricks": [
                    "Scan for common prefixes or left recursion immediately to disqualify LL(1) in under 5 seconds.",
                    "If a non-terminal derives epsilon, its epsilon-production goes into columns corresponding to its FOLLOW set in the LL(1) table."
                ],
                "common_gate_traps": [
                    "Putting epsilon into a FOLLOW set (mathematically impossible!).",
                    "Forgetting to propagate FOLLOW(Left-Hand-Side) when a trailing non-terminal derives epsilon."
                ]
            },
            {
                "chapter_id": "cd_parsing_bottomup",
                "title": "Bottom-Up LR Parsing: LR(0), SLR(1), LALR(1) & CLR(1)",
                "core_concepts": """### Bottom-Up LR Parsing & Automata
Bottom-up parsers construct parse trees starting from leaves and reducing substrings towards the start symbol (Shift-Reduce parsing).

#### 1. The LR Hierarchy
$$LR(0) \\subset SLR(1) \\subset LALR(1) \\subset CLR(1)$$
- **Parser State Counts**:
  $$|LR(0)| = |SLR(1)| = |LALR(1)| < |CLR(1)|$$
  $LALR(1)$ merges states in $CLR(1)$ that have identical $LR(0)$ cores.

#### 2. Item Formats
- **$LR(0)$ Item**: Production with a dot marker indicating parsing progress: $A \\to \\alpha \\cdot \\beta$.
- **$LR(1)$ Item**: $LR(0)$ item augmented with a lookahead terminal: $[A \\to \\alpha \\cdot \\beta, \\; a]$.

#### 3. Shift-Reduce & Reduce-Reduce Conflicts
- **Shift-Reduce (S-R) Conflict**: State contains both a shift item ($A \\to \\alpha \\cdot a \\beta$) and a reduce item ($B \\to \\gamma \\cdot$) on the same lookahead terminal.
- **Reduce-Reduce (R-R) Conflict**: State contains two distinct reduce items ($A \\to \\alpha \\cdot$ and $B \\to \\beta \\cdot$) on the same lookahead terminal.
- **Merging CLR(1) States into LALR(1)**:
  - Merging states **CANNOT introduce Shift-Reduce conflicts**!
  - Merging states **CAN introduce Reduce-Reduce conflicts**!""",
                "professors_insight": "The golden rule of LR parsing in GATE: LALR(1) state count is ALWAYS strictly equal to LR(0) and SLR(1) state counts. If a question asks: 'A grammar has 20 LR(0) states and 35 CLR(1) states; how many LALR(1) states does it have?' The answer is instantaneously 20! Furthermore, if a grammar is SLR(1), it is GUARANTEED to be LALR(1) and CLR(1).",
                "formal_theorems": [
                    "LALR Conflict Invariant: Merging two CLR(1) states with identical cores cannot create a Shift-Reduce conflict, but may create a Reduce-Reduce conflict.",
                    "LR State Equality: Number of states in LR(0), SLR(1), and LALR(1) parsing tables are strictly identical."
                ],
                "socratic_probe": {
                    "question": "Why can merging CLR(1) states into LALR(1) NEVER introduce a Shift-Reduce conflict?",
                    "answer": "Suppose merging introduces an S-R conflict between shift on terminal 'a' and reduction A -> alpha. That means one merged state had [B -> beta . a gamma, c] and the other had [A -> alpha ., a]. Since both states shared the exact same core, the first state ALREADY had shift on 'a' and the second state ALREADY had reduction on lookahead 'a'. If they were in different states originally, they would have had the conflict already in CLR(1) unless their cores were different, which contradicts having the same core!"
                },
                "subtopics": [
                    {
                        "title": "SLR(1) Parsing Table Reduction Placement",
                        "content": "In $LR(0)$, for item $A \\to \\alpha \\cdot$, reduce action is placed across ALL terminal columns. In $SLR(1)$, reduce action for $A \\to \\alpha \\cdot$ is placed ONLY in columns corresponding to $\\text{FOLLOW}(A)$. If shift and reduce lookaheads are disjoint, SLR(1) resolves the LR(0) conflict."
                    },
                    {
                        "title": "Operator Precedence Parsing",
                        "content": "Bottom-up parsing for operator grammars (no $\\epsilon$-productions, no two adjacent non-terminals). Uses precedence relations $\\lessdot, \\doteq, \\gtrdot$ between adjacent terminals to identify the handle for reduction."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "A \\to \\alpha \\cdot \\beta", "meaning": "LR(0) item with dot parsing position", "domain": "LR Items"},
                    {"symbol": "[A \\to \\alpha \\cdot \\beta, a]", "meaning": "LR(1) item with lookahead terminal a", "domain": "LR(1) Items"}
                ],
                "edge_cases": [
                    "Handle Pruning: A handle is a substring that matches the right side of a production and whose reduction represents one step along the reverse of a rightmost derivation.",
                    "Augmented Grammar: Start production $S' \\to S$ is added to ensure parser has a unique acceptance state when $S' \\to S \\cdot$ is reached."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: LR State Count Equivalence",
                        "A grammar has 18 LR(0) states and 32 CLR(1) states. How many states do SLR(1) and LALR(1) have?",
                        [
                            "Step 1: State count property: |LR(0)| = |SLR(1)| = |LALR(1)|.",
                            "Step 2: SLR(1) has 18 states.",
                            "Step 3: LALR(1) has 18 states."
                        ],
                        "SLR(1) = 18, LALR(1) = 18."
                    ),
                    create_worked_ex(
                        "Example 2: Diagnosing LR(0) vs SLR(1) Conflict",
                        "State contains I = { A -> a ., B -> . b }. FOLLOW(A) = { c }. Does an LR(0) or SLR(1) conflict exist?",
                        [
                            "Step 1: In LR(0): A -> a . places reduce in ALL columns including 'b'. B -> . b shifts on 'b'.",
                            "  Col 'b' has both Shift and Reduce -> Shift-Reduce (S-R) conflict in LR(0)!",
                            "Step 2: In SLR(1): A -> a . places reduce ONLY in FOLLOW(A) = { c }.",
                            "  Shift on 'b' is in column 'b'. Reduce is in column 'c'.",
                            "  Since {b} n {c} = emptyset, the conflict is RESOLVED in SLR(1)!"
                        ],
                        "LR(0) has S-R conflict; SLR(1) is conflict-free."
                    ),
                    create_worked_ex(
                        "Example 3: Reduce-Reduce Conflict Identification",
                        "A state contains I = { A -> alpha ., B -> beta . }. What conflict exists?",
                        [
                            "Step 1: Both items have dot at the end (both are reductions).",
                            "Step 2: Parser cannot choose whether to reduce by rule A or rule B.",
                            "Step 3: This is a REDUCE-REDUCE (R-R) conflict."
                        ],
                        "Reduce-Reduce (R-R) conflict."
                    ),
                    create_worked_ex(
                        "Example 4: Total LR(0) Items in Augmented Grammar",
                        "Grammar: S -> A A, A -> a A | b. Find number of productions in augmented grammar.",
                        [
                            "Step 1: Add augmented production S' -> S.",
                            "Step 2: Productions: 1. S' -> S; 2. S -> A A; 3. A -> a A; 4. A -> b.",
                            "Step 3: Total productions = 4."
                        ],
                        "4 productions."
                    ),
                    create_worked_ex(
                        "Example 5: Error Detection Point: LL(1) vs LR(1)",
                        "Which parser detects syntax errors earliest on invalid input: LL(1) or LR(1)?",
                        [
                            "Step 1: Both LL(1) and LR(1) parsers possess the Valid Prefix Property.",
                            "Step 2: Neither will ever perform a shift or reduction action past the earliest terminal where input cannot be extended to a valid sentence.",
                            "Step 3: Both detect errors at the earliest possible symbol."
                        ],
                        "Both detect errors at earliest possible terminal (Valid Prefix Property)."
                    )
                ],
                "formula_cheat_sheet": [
                    "LR(0) = SLR(1) = LALR(1) states < CLR(1) states",
                    "SLR(1) reduces only in FOLLOW(A)",
                    "LALR merge can create R-R conflicts, NEVER S-R conflicts",
                    "LR hierarchy: LR(0) subset SLR(1) subset LALR(1) subset CLR(1)"
                ],
                "problem_solving_tricks": [
                    "LALR(1) states count is ALWAYS identical to LR(0) state count.",
                    "If a grammar is SLR(1), it is guaranteed to be LALR(1) and CLR(1)."
                ],
                "common_gate_traps": [
                    "Believing LALR(1) merging can cause Shift-Reduce conflicts (it CANNOT!).",
                    "Assuming CLR(1) and LALR(1) have different language recognition powers (they recognize the exact same class of DCFLs!)."
                ]
            },
            {
                "chapter_id": "cd_sdt",
                "title": "Syntax-Directed Translation (SDT)",
                "core_concepts": """### Syntax-Directed Translation & Attribute Grammars
Syntax-Directed Translation (SDT) attaches semantic rules and actions directly to production rules in a CFG.

#### 1. Synthesized vs Inherited Attributes
- **Synthesized Attribute**: Value at node $N$ is computed solely from the attributes of $N$'s **children** (bottom-up flow).
- **Inherited Attribute**: Value at node $N$ is computed from the attributes of $N$'s **parent and/or siblings** (top-down or sideways flow).

#### 2. Attribute Grammar Classifications
- **S-Attributed SDT**:
  - Uses **ONLY synthesized attributes**.
  - Evaluated naturally during bottom-up parsing ($LR$ parsers) on reductions without extra machinery.
- **L-Attributed SDT**:
  - Allows synthesized attributes AND restricted inherited attributes.
  - An inherited attribute of symbol $X_j$ in production $A \\to X_1 X_2 \\dots X_j \\dots X_n$ can depend ONLY on:
    1. Inherited attributes of parent $A$.
    2. Any attributes of symbols $X_1, X_2, \\dots, X_{j-1}$ appearing to the **LEFT of $X_j$**.
  - Can be evaluated in a single depth-first, left-to-right parse tree traversal.
- **Subsumption Invariant**:
  $$\\text{S-Attributed SDT} \\subset \\text{L-Attributed SDT}$$
  Every S-attributed definition is automatically L-attributed!""",
                "professors_insight": "In GATE SDT questions, finding if an SDT is L-attributed takes 5 seconds: Look at the dependencies of inherited attributes. If ANY attribute depends on a symbol to its RIGHT, it is NOT L-attributed! For example, in $A \\to B C \\; \\{ B.i = C.s \\}$, $B$ is inheriting from $C$ (which is to its right). This immediately violates the L-attributed condition!",
                "formal_theorems": [
                    "S-Attributed Bottom-Up Evaluability Theorem: Every S-attributed SDD can be evaluated directly on the parse stack of an LR parser during reductions.",
                    "L-Attributed Depth-First Theorem: Every L-attributed SDD can be evaluated in a single depth-first left-to-right traversal."
                ],
                "socratic_probe": {
                    "question": "Can an S-attributed grammar contain inherited attributes?",
                    "answer": "NO! By formal definition, an S-attributed grammar uses EXCLUSIVELY synthesized attributes. If a single inherited attribute exists, it ceases to be S-attributed."
                },
                "subtopics": [
                    {
                        "title": "Annotated Parse Trees and Dependency Graphs",
                        "content": "An annotated parse tree explicitly displays attribute values at each node. A directed Dependency Graph connects attribute instances where edge $X.a \\to Y.b$ indicates $Y.b$ depends on $X.a$. A valid evaluation order exists if and only if the dependency graph is a Directed Acyclic Graph (DAG), corresponding to a topological sort."
                    },
                    {
                        "title": "Translation Schemes with Embedded Actions",
                        "content": "In a Syntax-Directed Translation Scheme (SDTS), action code blocks `printf`, assignments are embedded directly within productions: $E \\to E_1 + T \\; \\{ \\text{print}('+') \\}$. In bottom-up parsing, embedded actions are handled by introducing marker non-terminals $M \\to \\epsilon$."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "X.s", "meaning": "Synthesized attribute of symbol X", "domain": "Attributes"},
                    {"symbol": "X.i", "meaning": "Inherited attribute of symbol X", "domain": "Attributes"}
                ],
                "edge_cases": [
                    "Circular SDD: An SDD whose dependency graph contains a directed cycle cannot be evaluated for that parse tree.",
                    "Side-effects in SDT: Print statements inside SDTs execute in traversal order, outputting postfix or intermediate code."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Classifying S-Attributed vs L-Attributed SDT",
                        "Classify SDT: A -> B C { B.i = A.i + 1; C.i = B.s + 2; A.s = C.s; }.",
                        [
                            "Step 1: Check B.i: B is child, inherits from parent A.i (Valid for L-attributed).",
                            "Step 2: Check C.i: C inherits from B.s (B is to the left of C -> Valid for L-attributed!).",
                            "Step 3: Check A.s: A synthesizes from child C.s (Valid synthesized).",
                            "Step 4: All dependencies flow parent/left-to-right.",
                            "Step 5: The SDT is L-ATTRIBUTED (but not S-attributed, because it contains inherited attributes)."
                        ],
                        "L-attributed (not S-attributed)."
                    ),
                    create_worked_ex(
                        "Example 2: Detecting Violation of L-Attribution",
                        "Is production A -> B C { B.i = C.s + 1 } L-attributed?",
                        [
                            "Step 1: Inspect B.i: B is inheriting from C.s.",
                            "Step 2: C appears to the RIGHT of B in production body.",
                            "Step 3: L-attributed rules strictly forbid inheriting from right siblings.",
                            "Step 4: The SDT is NOT L-attributed."
                        ],
                        "NOT L-attributed (inherits from right sibling)."
                    ),
                    create_worked_ex(
                        "Example 3: Tracing Postfix Print Output in SDT",
                        "E -> E1 + T { printf('+'); } | T, T -> T1 * F { printf('*'); } | F, F -> id { printf(id.val); }. Trace input '2 + 3 * 4'.",
                        [
                            "Step 1: Parse tree for '2 + 3 * 4': 3 * 4 is reduced first by precedence.",
                            "Step 2: F -> 2 (prints 2). T -> F. E -> T.",
                            "Step 3: F -> 3 (prints 3). F -> 4 (prints 4).",
                            "Step 4: T -> T1 * F executes { printf('*'); } -> prints '*'.",
                            "Step 5: E -> E1 + T executes { printf('+'); } -> prints '+'.",
                            "Step 6: Complete output sequence: 2 3 4 * +."
                        ],
                        "Output: 2 3 4 * + (Postfix translation)."
                    ),
                    create_worked_ex(
                        "Example 4: Value Synthesis in Parse Tree",
                        "S -> L . L, L -> L1 B { L.val = L1.val * 2 + B.val }, L -> B { L.val = B.val }, B -> 0 { B.val = 0 } | 1 { B.val = 1 }. Find L.val for '101'.",
                        [
                            "Step 1: Binary number evaluation.",
                            "Step 2: '1' -> B.val = 1 => L.val = 1.",
                            "Step 3: '1 0' -> L1.val * 2 + 0 = 1 * 2 + 0 = 2.",
                            "Step 4: '1 0 1' -> L1.val * 2 + 1 = 2 * 2 + 1 = 5.",
                            "Step 5: L.val evaluates to 5."
                        ],
                        "L.val = 5 (Binary to decimal conversion)."
                    ),
                    create_worked_ex(
                        "Example 5: Marker Non-Terminal Introduction",
                        "Transform A -> B { printf('mid'); } C into an equivalent grammar without embedded action.",
                        [
                            "Step 1: Introduce fresh marker non-terminal M.",
                            "Step 2: Replace embedded action with M: A -> B M C.",
                            "Step 3: Add production for M: M -> eps { printf('mid'); }."
                        ],
                        "A -> B M C, M -> eps { printf('mid'); }."
                    )
                ],
                "formula_cheat_sheet": [
                    "S-attributed: ONLY synthesized attributes",
                    "L-attributed: Inherits only from parent and LEFT siblings",
                    "S-attributed subset L-attributed",
                    "Dependency graph must be a DAG for valid evaluation"
                ],
                "problem_solving_tricks": [
                    "If an inherited attribute depends on a symbol to its right, it is NEVER L-attributed.",
                    "S-attributed definitions evaluate on LR parsers during reduction actions without modifications."
                ],
                "common_gate_traps": [
                    "Assuming every L-attributed grammar is S-attributed (the reverse is true: S subset L).",
                    "Ignoring parse tree evaluation order when tracing print side effects."
                ]
            },
            {
                "chapter_id": "cd_intermediate_code",
                "title": "Intermediate Code Generation & Three-Address Code",
                "core_concepts": """### Intermediate Code Generation & Three-Address Code (3AC)
Intermediate representations decouple source-language frontend processing from target-machine backend code generation, providing machine independence.

#### 1. Three-Address Code (3AC) Formal Specification
In Three-Address Code, every instruction has at most one operator and at most three address references:
$$x = y \\; \\text{op} \\; z$$
- Standard Forms:
  - Binary arithmetic: `x = y + z`
  - Unary / Copy: `x = -y`, `x = y`
  - Unconditional Jump: `goto L`
  - Conditional Jump: `if x relop y goto L`
  - Procedure calls: `param x`, `call p, n`, `return y`
  - Indexed assignments: `x = y[i]`, `x[i] = y`
  - Pointer assignments: `x = &y`, `x = *y`, `*x = y`

#### 2. Three Concrete Representations of 3AC
1. **Quadruples**: Record with 4 fields: `(op, arg1, arg2, result)`.
   - Results are explicit temporary names (`t1, t2`).
   - Easy to reorder for code optimization.
2. **Triples**: Record with 3 fields: `(op, arg1, arg2)`.
   - Results are implicitly referred to by the **index of the triple** `(i)`.
   - Saves space by eliminating temporary variable names, but reordering instructions requires updating all internal pointer references!
3. **Indirect Triples**: Separate array of pointers to triples.
   - Reordering instructions merely permutes pointers in the array without altering triple contents.

#### 3. Static Single Assignment (SSA) Form
In SSA, **every variable is defined exactly once**. When control flow paths merge (e.g. after an if-else block), a special $\\phi$-function (phi-function) chooses the value depending on the incoming branch:
$$x_3 = \\phi(x_1, x_2)$$
SSA dramatically simplifies data-flow optimizations (constant propagation, dead code elimination).""",
                "professors_insight": "In GATE questions on Three-Address Code and Triples vs Quadruples: A quadruple uses explicit result temporary variables, while a triple refers to earlier expressions using position index pointers (like `(0)`, `(1)`). In array address calculation for `A[i]`, the 3AC requires computing base offset `t1 = i * 4` followed by `t2 = A[t1]`.",
                "formal_theorems": [
                    "3AC Linearization Invariant: Any complex nested expression tree can be linearized into 3AC with at most one operator per instruction using auxiliary temporaries.",
                    "SSA Single Definition Invariant: In SSA form, def-use chains are explicit and unique for every variable."
                ],
                "socratic_probe": {
                    "question": "Why are Indirect Triples preferred over Triples in optimizing compilers?",
                    "answer": "Optimizing compilers frequently reorder instructions (e.g. loop-invariant code motion). In direct Triples, moving triple (i) requires searching and patching every instruction that references (i). In Indirect Triples, the compiler simply moves pointers in the driver array, leaving all internal triple references untouched."
                },
                "subtopics": [
                    {
                        "title": "Quadruples vs Triples Representation Table",
                        "content": "For expression $a = b * -c + b * -c$:\n- **Quadruples**:\n  1. `(-, c, _, t1)`\n  2. `(*, b, t1, t2)`\n  3. `(-, c, _, t3)`\n  4. `(*, b, t3, t4)`\n  5. `(+, t2, t4, t5)`\n  6. `(=, t5, _, a)`\n- **Triples**:\n  0. `(-, c, _)`\n  1. `(*, b, (0))`\n  2. `(-, c, _)`\n  3. `(*, b, (2))`\n  4. `(+, (1), (3))`\n  5. `(=, a, (4))`"
                    },
                    {
                        "title": "Boolean Backpatching for Control Flow",
                        "content": "Backpatching generates code for boolean expressions and jumps in a single pass. Uncompleted jump instructions maintain lists (`truelist`, `falselist`). When the target label is finally resolved, the address is backpatched into all instructions on the list."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "3AC", "meaning": "Three-Address Code intermediate representation", "domain": "IR Generation"},
                    {"symbol": "\\phi(x_1, x_2)", "meaning": "Phi-function in Static Single Assignment", "domain": "SSA Form"},
                    {"symbol": "(op, arg1, arg2, res)", "meaning": "Quadruple tuple", "domain": "3AC Encodings"}
                ],
                "edge_cases": [
                    "Short-circuit evaluation in 3AC: if a or b goto L generates conditional jump on a immediately without evaluating b.",
                    "Array element assignment: A[i] = x uses 3AC x[i] = y, which requires two address registers."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Generating Three-Address Code for Arithmetic",
                        "Generate minimal 3AC for: x = a + b * c - d / e.",
                        [
                            "Step 1: Multiplication has precedence: t1 = b * c.",
                            "Step 2: Division has precedence: t2 = d / e.",
                            "Step 3: Addition (left to right): t3 = a + t1.",
                            "Step 4: Subtraction: t4 = t3 - t2.",
                            "Step 5: Assignment: x = t4.",
                            "Step 6: Exactly 4 temporary variables and 5 instructions."
                        ],
                        "t1 = b * c; t2 = d / e; t3 = a + t1; t4 = t3 - t2; x = t4."
                    ),
                    create_worked_ex(
                        "Example 2: Quadruple Encoding of Array Access",
                        "Write quadruples for: x = A[i].",
                        [
                            "Step 1: Calculate byte offset: t1 = i * 4 (assuming 4-byte elements).",
                            "  Quadruple: (*, i, 4, t1).",
                            "Step 2: Read array offset: t2 = A[t1].",
                            "  Quadruple: (=[], A, t1, t2).",
                            "Step 3: Assign to x: x = t2.",
                            "  Quadruple: (=, t2, _, x)."
                        ],
                        "Three quadruples: (*, i, 4, t1), (=[], A, t1, t2), (=, t2, _, x)."
                    ),
                    create_worked_ex(
                        "Example 3: Triples Representation without Temporaries",
                        "Represent x = -a * b using triples.",
                        [
                            "Step 1: Unary minus: (0): (uminus, a, _).",
                            "Step 2: Multiplication: (1): (*, (0), b).",
                            "Step 3: Assignment: (2): (=, x, (1)).",
                            "Step 4: Notice zero named temporaries are allocated!"
                        ],
                        "(0): (uminus, a, _); (1): (*, (0), b); (2): (=, x, (1))."
                    ),
                    create_worked_ex(
                        "Example 4: Converting Code into SSA Form",
                        "Convert: y = 1; y = y + 2; x = y; into Static Single Assignment (SSA) form.",
                        [
                            "Step 1: First assignment to y: y1 = 1.",
                            "Step 2: Second assignment to y reads y1, defines y2: y2 = y1 + 2.",
                            "Step 3: Assignment to x reads y2: x1 = y2.",
                            "Step 4: Resulting SSA code: y1 = 1; y2 = y1 + 2; x1 = y2."
                        ],
                        "y1 = 1; y2 = y1 + 2; x1 = y2."
                    ),
                    create_worked_ex(
                        "Example 5: Conditional Branching in 3AC",
                        "Generate 3AC for: while (a < b) a = a + 1;",
                        [
                            "Step 1: Label L1 for loop entry: L1: if a >= b goto L2.",
                            "Step 2: Body: a = a + 1.",
                            "Step 3: Jump back: goto L1.",
                            "Step 4: Exit label: L2: ...",
                            "Step 5: Minimal conditional jump representation."
                        ],
                        "L1: if a >= b goto L2; a = a + 1; goto L1; L2:"
                    )
                ],
                "formula_cheat_sheet": [
                    "Quadruples: (op, arg1, arg2, result)",
                    "Triples: (op, arg1, arg2) referencing (index)",
                    "Indirect triples: Pointer array to triples",
                    "SSA: Every variable defined strictly once"
                ],
                "problem_solving_tricks": [
                    "Remember that array access in 3AC requires an explicit multiplication by element size for byte addressing.",
                    "Triples eliminate temporary variable names; quadruples keep temporary names explicit."
                ],
                "common_gate_traps": [
                    "Forgetting the unary minus operation as a separate 3AC instruction.",
                    "Confusing Quadruples (has result field) with Triples (uses instruction index as result)."
                ]
            },
            {
                "chapter_id": "cd_optimization",
                "title": "Code Optimization, Basic Blocks & Liveness",
                "core_concepts": """### Code Optimization & Data-Flow Analysis
Code optimization transforms intermediate code into semantically equivalent code that consumes fewer execution cycles, memory, or registers.

#### 1. Basic Blocks & Control Flow Graphs (CFG)
A Basic Block is a sequence of consecutive 3AC statements where control enters strictly at the beginning and leaves strictly at the end without halting or branching except at the final statement.
- **Algorithm to Identify Leaders**:
  1. Instruction 1 is a leader.
  2. Any instruction that is the **target of a conditional or unconditional branch** is a leader.
  3. Any instruction that **immediately follows a conditional or unconditional branch** is a leader.
- A basic block extends from a leader up to, but not including, the next leader (or end of program).

#### 2. Directed Acyclic Graphs (DAG) for Basic Blocks
Within a single basic block, an expression DAG eliminates local redundancies:
- Leaves represent initial variable values.
- Interior nodes represent operator applications.
- Automatically accomplishes:
  1. **Common Subexpression Elimination (CSE)**
  2. **Dead Code Elimination**
  3. **Algebraic Identities** ($x + 0 = x, x \\times 1 = x, x \\times 0 = 0$).

#### 3. Data-Flow Analysis: Liveness & Available Expressions
- **Liveness Analysis (Backward Flow)**: A variable $v$ is live at point $p$ if there exists an execution path from $p$ along which $v$'s current value is read before any redefinition:
  $$IN[B] = USE[B] \\cup (OUT[B] \\setminus DEF[B]), \\quad OUT[B] = \\bigcup_{S \\in \\text{Succ}(B)} IN[S]$$
- **Available Expressions (Forward Flow)**: Expression $x + y$ is available at point $p$ if every path from entry to $p$ computes $x + y$ without redefinition of $x$ or $y$. Uses intersection meet operator ($\bigcap$).
- **Register Allocation via Graph Coloring**: Variables live simultaneously interfere with each other. Construct an Interference Graph (vertices = variables; edges = concurrent liveness). Minimum registers required equals the chromatic number $\\chi(G)$.""",
                "professors_insight": "In leader identification questions, students frequently forget rule 3: 'The instruction IMMEDIATELY FOLLOWING a conditional jump is a leader'. If instruction 4 is `if t1 > 10 goto 8`, then BOTH instruction 8 (jump target) AND instruction 5 (instruction right after branch) are leaders!",
                "formal_theorems": [
                    "Kempe's Heuristic for Register Allocation: If graph G has node v with degree < K, v can be removed and colored after coloring G \\ {v}.",
                    "Available Expressions Convergence Theorem: Forward data-flow iteration on a semi-lattice with meet intersection converges monotonically to the Maximum Fixed Point (MFP)."
                ],
                "socratic_probe": {
                    "question": "Can Dead Code Elimination change the output of a program?",
                    "answer": "NO! By definition, dead code consists of statements that compute values that are NEVER subsequently used, or code that is unreachable. Removing it preserves exact semantic program behavior while saving cycles and instruction cache footprint."
                },
                "subtopics": [
                    {
                        "title": "Loop Optimizations: Strength Reduction and Invariant Motion",
                        "content": "Loop-Invariant Code Motion moves computations whose operands never change across iterations out of the loop header. Strength Reduction replaces expensive operations with cheaper ones: e.g. replacing induction variable multiplication `t = i * 4` with repeated additions `t = t + 4` inside the loop."
                    },
                    {
                        "title": "Peephole Optimization Techniques",
                        "content": "A local pass inspecting a sliding window of a few target instructions: 1. Redundant load/store elimination (`MOV R0, a` followed by `MOV a, R0`). 2. Unreachable code elimination after unconditional jumps. 3. Strength reduction (`x * 2` replaced with left shift `x << 1`)."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "IN[B], OUT[B]", "meaning": "Data-flow values at entrance and exit of basic block B", "domain": "Data-Flow Analysis"},
                    {"symbol": "DEF[B], USE[B]", "meaning": "Variables defined and used in block B", "domain": "Liveness"},
                    {"symbol": "\\chi(G)", "meaning": "Chromatic number (registers needed for allocation)", "domain": "Register Allocation"}
                ],
                "edge_cases": [
                    "Aliasing in Liveness: Pointers invalidate standard liveness because storing through `*p` can overwrite ANY variable.",
                    "Single-Instruction Basic Block: A branch instruction targeting the very next instruction forms a 1-instruction basic block."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Identifying Leaders and Basic Blocks",
                        "Find number of basic blocks in code:\n1: i = 1\n2: j = 1\n3: t1 = 10 * i\n4: if t1 > 50 goto 7\n5: i = i + 1\n6: goto 3\n7: return",
                        [
                            "Step 1: Rule 1: Instruction 1 is a leader.",
                            "Step 2: Rule 2: Targets of jumps: goto 7 -> (7) is a leader; goto 3 -> (3) is a leader.",
                            "Step 3: Rule 3: Instruction immediately after conditional branch (4) -> (5) is a leader.",
                            "Step 4: Instruction immediately after unconditional branch (6) -> (7) is already a leader.",
                            "Step 5: Complete set of leaders: {1, 3, 5, 7}.",
                            "Step 6: Basic blocks: B1: [1, 2], B2: [3, 4], B3: [5, 6], B4: [7].",
                            "Step 7: Total basic blocks = 4."
                        ],
                        "4 basic blocks (Leaders: 1, 3, 5, 7)."
                    ),
                    create_worked_ex(
                        "Example 2: DAG Construction for Common Subexpression Elimination",
                        "Construct DAG and find operator nodes for: a = b + c; d = b + c; e = a * d.",
                        [
                            "Step 1: Create leaf nodes for 'b' and 'c'.",
                            "Step 2: Create '+' node with children b, c. Label node with 'a'.",
                            "Step 3: For d = b + c: Search DAG. Node '+' with children b, c already exists! Re-label existing node with 'd'.",
                            "Step 4: For e = a * d: Both 'a' and 'd' point to the exact same '+' node. Create '*' node with both left and right children pointing to the '+' node. Label with 'e'.",
                            "Step 5: Total operator nodes = 2 (one '+', one '*')."
                        ],
                        "2 operator nodes ('+' and '*')."
                    ),
                    create_worked_ex(
                        "Example 3: Register Allocation via Interference Graph",
                        "Variables A, B, C, D have live ranges: A interferes with B and C; B interferes with A and D; C interferes with A and D; D interferes with B and C. Minimum registers needed.",
                        [
                            "Step 1: Construct interference graph: Edges (A, B), (A, C), (B, D), (C, D).",
                            "Step 2: Notice this graph is a 4-cycle C4: A - B - D - C - A.",
                            "Step 3: C4 is bipartite (no odd cycles).",
                            "Step 4: Chromatic number of an even cycle = 2.",
                            "Step 5: Minimum registers needed = 2 (Color 1: A, D; Color 2: B, C)."
                        ],
                        "2 registers."
                    ),
                    create_worked_ex(
                        "Example 4: Strength Reduction Optimization",
                        "Apply strength reduction to: for (i=0; i<100; i++) A[i] = i * 8;",
                        [
                            "Step 1: Multiplication by 8 inside the loop is expensive.",
                            "Step 2: Notice i increases by 1 each iteration, so i * 8 increases by 8.",
                            "Step 3: Initialize temporary outside loop: t = 0.",
                            "Step 4: Inside loop: A[i] = t; t = t + 8.",
                            "Step 5: Replaced multiplication with addition (strength reduction)."
                        ],
                        "Replace i * 8 with t = t + 8."
                    ),
                    create_worked_ex(
                        "Example 5: Loop Invariant Code Motion",
                        "Identify loop invariant statement in: for (i=0; i<N; i++) { x = a + b; y = x * i; }",
                        [
                            "Step 1: Neither 'a' nor 'b' is modified within the loop.",
                            "Step 2: Therefore, 'a + b' produces identical result on every iteration.",
                            "Step 3: Move 'x = a + b;' before loop header.",
                            "Step 4: Saves N - 1 redundant additions."
                        ],
                        "x = a + b is loop invariant."
                    )
                ],
                "formula_cheat_sheet": [
                    "Leaders: 1st, jump targets, instruction immediately following jump",
                    "Liveness: IN = USE U (OUT \\ DEF)",
                    "Available expressions: OUT = GEN U (IN \\ KILL) with meet intersection",
                    "Registers needed: Chromatic number of interference graph"
                ],
                "problem_solving_tricks": [
                    "Always check instruction following a conditional branch; it is ALWAYS a leader.",
                    "If the interference graph is bipartite (no odd cycles), exactly 2 registers suffice."
                ],
                "common_gate_traps": [
                    "Forgetting that unconditional jump targets AND the statements following them are both leaders.",
                    "Confusing local optimization (inside basic block via DAG) with global optimization (across CFG via data flow)."
                ]
            }
        ]
    }

def get_os_notes():
    return {
        "subject_id": "operating_systems",
        "subject_name": "Operating Systems",
        "code": "OS",
        "weightage": "8-10 Marks",
        "overview": "Operating Systems govern concurrent process scheduling, synchronization primitives, deadlock avoidance, virtual memory paging, and storage subsystems.",
        "textbook_sources": [
            "Abraham Silberschatz, Peter B. Galvin, Greg Gagne - Operating System Concepts (10th Ed)",
            "Remzi H. Arpaci-Dusseau & Andrea C. Arpaci-Dusseau - Operating Systems: Three Easy Pieces"
        ],
        "chapters": [
            {
                "chapter_id": "os_processes",
                "title": "Process Management & CPU Scheduling",
                "core_concepts": """### Process States, Context Switching & CPU Scheduling Algorithms
A process is a program in execution, represented by its Process Control Block (PCB).

#### 1. Process Lifecycle & State Transitions
- **States**: New -> Ready <-> Running -> Terminated (or Running -> Waiting / Blocked -> Ready).
- **Context Switch Overhead**: CPU state (registers, PC, stack pointer, page table base register) saved to PCB; new PCB restored. During context switch, CPU performs zero useful user work.
- **Preemptive vs Non-Preemptive**:
  - Non-Preemptive: Process holds CPU until voluntary termination or I/O wait (FCFS, Non-Preemptive SJF).
  - Preemptive: OS timer interrupt forces context switch (Round Robin, SRTF, Priority Preemptive).

#### 2. Classic Scheduling Algorithms & Metrics
- **Metrics**:
  - Turnaround Time ($TAT$) $= \\text{Completion Time} - \\text{Arrival Time}$.
  - Waiting Time ($WT$) $= TAT - \\text{Burst Time}$.
  - Response Time ($RT$) $= \\text{Time of first CPU response} - \\text{Arrival Time}$.
- **Shortest Job First (SJF) / Shortest Remaining Time First (SRTF)**:
  - Proven mathematically optimal for minimizing average waiting time!
  - Disadvantage: Starvation of long processes.
- **Round Robin (RR)**: Time quantum $q$.
  - If $q \\to \\infty$, RR degenerates to FCFS.
  - If $q \\to 0$, context switch overhead dominates, causing processor thrashing.""",
                "professors_insight": "In GATE CPU scheduling Gantt chart questions, when multiple processes arrive at the EXACT same time that a running process finishes its time quantum in Round Robin, standard convention dictates: the newly arriving processes enter the Ready Queue BEFORE the preempted process is re-added to the tail! Always check arrival order carefully.",
                "formal_theorems": [
                    "SJF Optimality Theorem: Shortest Job First scheduling minimizes average waiting time among all non-preemptive scheduling algorithms.",
                    "Convoy Effect Theorem: In FCFS, short processes queued behind a long CPU-bound process suffer catastrophic waiting times."
                ],
                "socratic_probe": {
                    "question": "Can Shortest Remaining Time First (SRTF) cause starvation?",
                    "answer": "YES! If short jobs continuously arrive into the system, a long job will repeatedly have its remaining time exceeded by new arrivals, starving indefinitely in the ready queue."
                },
                "subtopics": [
                    {
                        "title": "Multilevel Feedback Queue (MLFQ)",
                        "content": "MLFQ learns process behavior without a priori burst knowledge: 1. New jobs enter highest priority queue with small quantum. 2. If a job uses full quantum, it is demoted to lower queue. 3. I/O-bound jobs remain at high priority. 4. Priority boost periodically moves all jobs to top queue to prevent starvation."
                    },
                    {
                        "title": "Thread Models: User-Level vs Kernel-Level",
                        "content": "User-level threads (Many-to-One): Managed by user library without kernel awareness; ultra-fast context switch, but if one thread blocks on I/O, the ENTIRE process blocks. Kernel-level threads (One-to-One): Kernel schedules each thread individually across multi-core processors, but context switch incurs kernel mode transition."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "TAT", "meaning": "Turnaround Time = Completion - Arrival", "domain": "Scheduling"},
                    {"symbol": "WT", "meaning": "Waiting Time = Turnaround - Burst", "domain": "Scheduling"},
                    {"symbol": "q", "meaning": "Round Robin time quantum", "domain": "Time Units"}
                ],
                "edge_cases": [
                    "Time Quantum Equal to Burst: Round Robin behaves identically to FCFS.",
                    "Zero Burst Time: Processes with 0 burst complete immediately without consuming scheduler cycles."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Round Robin Scheduling Gantt Chart",
                        "Processes P1(Burst 5, Arrival 0), P2(Burst 3, Arrival 1), P3(Burst 1, Arrival 2). Time quantum q = 2. Compute average waiting time.",
                        [
                            "Step 1: Time 0: P1 runs. At time 1, P2 arrives. At time 2, P1 quantum expires (P1 remaining 3). At time 2, P3 arrives.",
                            "  Queue at t=2: P2, P3, P1.",
                            "Step 2: Time 2 to 4: P2 runs (remaining 1). Queue: P3, P1, P2.",
                            "Step 3: Time 4 to 5: P3 runs (burst 1, completes at 5!). Queue: P1, P2.",
                            "Step 4: Time 5 to 7: P1 runs (remaining 1). Queue: P2, P1.",
                            "Step 5: Time 7 to 8: P2 runs (burst 1, completes at 8!). Queue: P1.",
                            "Step 6: Time 8 to 9: P1 runs (burst 1, completes at 9!).",
                            "Step 7: Completion times: P1=9, P2=8, P3=5.",
                            "Step 8: Turnaround times: P1=9-0=9, P2=8-1=7, P3=5-2=3.",
                            "Step 9: Waiting times: P1=9-5=4, P2=7-3=4, P3=3-1=2.",
                            "Step 10: Average Waiting Time = (4 + 4 + 2) / 3 = 10 / 3 = 3.33."
                        ],
                        "Average Waiting Time = 3.33."
                    ),
                    create_worked_ex(
                        "Example 2: SRTF Preemption Points",
                        "P1 arrives at 0 (burst 8). P2 arrives at 1 (burst 4). Show preemption.",
                        [
                            "Step 1: At time 0, P1 starts running.",
                            "Step 2: At time 1, P1 has executed 1 unit (remaining = 7).",
                            "Step 3: P2 arrives at time 1 with burst 4.",
                            "Step 4: Compare remaining: P2(4) < P1(7).",
                            "Step 5: P1 is PREEMPTED; P2 seizes CPU immediately."
                        ],
                        "P1 preempted at time 1."
                    ),
                    create_worked_ex(
                        "Example 3: Convoy Effect Demonstration",
                        "P1(burst 100), P2(burst 1), P3(burst 1) all arrive at 0. Compare FCFS with SJF average waiting time.",
                        [
                            "Step 1: FCFS order P1, P2, P3: WT(P1)=0, WT(P2)=100, WT(P3)=101. Avg = 201 / 3 = 67.",
                            "Step 2: SJF order P2, P3, P1: WT(P2)=0, WT(P3)=1, WT(P1)=2. Avg = 3 / 3 = 1.",
                            "Step 3: SJF reduces average waiting time from 67 to 1!"
                        ],
                        "FCFS avg WT = 67; SJF avg WT = 1."
                    ),
                    create_worked_ex(
                        "Example 4: Context Switch CPU Utilization",
                        "Processes run for average 10 ms before quantum expiration. Context switch takes 1 ms. Find CPU efficiency.",
                        [
                            "Step 1: Total cycle = 10 ms (useful) + 1 ms (overhead) = 11 ms.",
                            "Step 2: Efficiency = Useful / Total = 10 / 11 approx 90.9%."
                        ],
                        "CPU Efficiency = 90.9%."
                    ),
                    create_worked_ex(
                        "Example 5: Highest Response Ratio Next (HRRN)",
                        "Compute Priority in HRRN: Waiting time = 12, Burst time = 4.",
                        [
                            "Step 1: Formula: Response Ratio R = (W + S) / S = 1 + W / S.",
                            "Step 2: R = (12 + 4) / 4 = 16 / 4 = 4.0.",
                            "Step 3: Prevents starvation because as W grows, R grows continuously."
                        ],
                        "Response Ratio = 4.0."
                    )
                ],
                "formula_cheat_sheet": [
                    "TAT = Completion - Arrival",
                    "WT = Turnaround - Burst",
                    "HRRN Ratio = (W + S) / S",
                    "SJF is mathematically optimal for min avg WT"
                ],
                "problem_solving_tricks": [
                    "Always construct the Gantt chart carefully, checking arrivals at every single integer timestamp.",
                    "TAT - Burst Time = Waiting Time."
                ],
                "common_gate_traps": [
                    "Forgetting arrival times when calculating Turnaround Time (TAT is Completion MINUS Arrival, not just Completion!).",
                    "Mixing up preemptive SRTF with non-preemptive SJF."
                ]
            },
            {
                "chapter_id": "os_sync",
                "title": "Synchronization, Semaphores & Classical Problems",
                "core_concepts": """### Concurrency & Process Synchronization Primitives
When concurrent processes share memory, uncoordinated access creates **Race Conditions**.

#### 1. The Critical Section Problem Requirements
Any valid solution to the critical section problem must satisfy three strict conditions:
1. **Mutual Exclusion**: If process $P_i$ is executing in its critical section, no other processes can be executing in their critical sections.
2. **Progress**: If no process is in its critical section and some processes want to enter, only those processes NOT in their remainder section can participate in deciding who enters next, and this selection cannot be postponed indefinitely.
3. **Bounded Waiting**: There must be a bound on the number of times other processes are allowed to enter their critical sections after a process has made a request and before that request is granted (prevents starvation).

#### 2. Peterson's Algorithm (2 Processes)
```c
flag[i] = true;
turn = j;
while (flag[j] && turn == j); // Busy wait
// Critical Section
flag[i] = false;
```
- Satisfies Mutual Exclusion, Progress, and Bounded Waiting!
- Relies on atomic loads and stores. (Fails on modern out-of-order processors without memory barriers).

#### 3. Semaphores (Dijkstra)
A semaphore $S$ is an integer variable accessed only via two atomic operations:
- `wait(S)` (or `P(S)`): `while (S <= 0); S--;`
- `signal(S)` (or `V(S)`): `S++;`
- **Counting Semaphore**: Initialized to resource count $k$.
  - If current value is positive: number of available resources.
  - If current value is negative ($-m$): exactly $m$ processes are **blocked** in the waiting queue!""",
                "professors_insight": "A classic GATE semaphore question gives a counting semaphore initialized to 10. Then 6 P operations and 4 V operations are executed. Final value: $10 - 6 + 4 = 8$. If 15 P operations were executed instead: $10 - 15 = -5$, meaning 5 processes are currently BLOCKED in the queue!",
                "formal_theorems": [
                    "Peterson's Correctness Theorem: Peterson's algorithm guarantees mutual exclusion, progress, and bounded waiting for 2 processes.",
                    "Semaphore Blocked Queue Invariant: When semaphore S < 0, exactly |S| processes reside in the blocked wait queue."
                ],
                "socratic_probe": {
                    "question": "Can strict alternation (turn = 1 - turn) satisfy all three critical section conditions?",
                    "answer": "NO! Strict alternation satisfies Mutual Exclusion and Bounded Waiting, but FAILS the Progress requirement. If Process 0 does not want to enter its critical section, Process 1 cannot enter even if it desperately wants to, because turn remains 0."
                },
                "subtopics": [
                    {
                        "title": "Producer-Consumer with Bounded Buffer",
                        "content": "Uses three semaphores: `mutex = 1` (mutual exclusion), `empty = N` (counts free slots), `full = 0` (counts occupied slots). Producer executes `wait(empty); wait(mutex); ... signal(mutex); signal(full);`. Reversing wait orders (`wait(mutex)` before `wait(empty)`) causes DEADLOCK when buffer is full!"
                    },
                    {
                        "title": "Readers-Writers Problem and Writer Starvation",
                        "content": "First Readers-Writers problem prioritizes readers: readers do not wait unless a writer has already gained access. As long as at least one reader is active, incoming readers continue reading, causing writer starvation."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "P(S) / wait(S)", "meaning": "Decrement semaphore; block if S <= 0", "domain": "Synchronization"},
                    {"symbol": "V(S) / signal(S)", "meaning": "Increment semaphore; wake up blocked process", "domain": "Synchronization"}
                ],
                "edge_cases": [
                    "Wait order deadlocks: In nested semaphores, ALWAYS acquire resource count semaphore before mutual exclusion mutex.",
                    "Binary semaphore range: Strictly {0, 1}; counting semaphore range: (-inf, +inf)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Counting Semaphore Value and Blocked Processes",
                        "A counting semaphore S is initialized to 7. Then 20 P operations and 15 V operations are performed. What is final value of S, and how many processes are blocked?",
                        [
                            "Step 1: Initial value S = 7.",
                            "Step 2: 20 P operations decrement S: 7 - 20 = -13.",
                            "Step 3: 15 V operations increment S: -13 + 15 = +2.",
                            "Step 4: Final value of S = 2.",
                            "Step 5: Since S = +2 > 0, exactly ZERO processes are currently blocked."
                        ],
                        "Final S = 2, 0 processes blocked."
                    ),
                    create_worked_ex(
                        "Example 2: Producer-Consumer Deadlock Identification",
                        "Why does swapping wait(empty) and wait(mutex) in Producer cause deadlock?",
                        [
                            "Step 1: Suppose buffer is FULL (empty = 0).",
                            "Step 2: Producer executes wait(mutex) first -> acquires mutex successfully (mutex becomes 0).",
                            "Step 3: Producer executes wait(empty) -> since empty = 0, producer BLOCKS while holding mutex!",
                            "Step 4: Consumer attempts to consume: executes wait(mutex) -> blocks because producer holds mutex!",
                            "Step 5: Both processes are blocked forever -> DEADLOCK."
                        ],
                        "Deadlock occurs when buffer is full (producer holds mutex while blocked on empty)."
                    ),
                    create_worked_ex(
                        "Example 3: Dining Philosophers Deadlock Prevention",
                        "Five philosophers share 5 chopsticks. How to prevent deadlock?",
                        [
                            "Step 1: Deadlock occurs if all 5 philosophers simultaneously pick up their left chopstick.",
                            "Step 2: Solution 1: Allow at most 4 philosophers to sit at table simultaneously (Pigeonhole principle).",
                            "Step 3: Solution 2: Asymmetric solution: Odd philosophers pick left first; Even philosophers pick right first.",
                            "Step 4: Breaks circular wait condition."
                        ],
                        "Asymmetric chopstick acquisition breaks circular wait."
                    ),
                    create_worked_ex(
                        "Example 4: Peterson's Algorithm Progress Condition",
                        "Why does Peterson's algorithm satisfy Progress?",
                        [
                            "Step 1: Suppose Process 0 wants to enter: sets flag[0] = true, turn = 1.",
                            "Step 2: If Process 1 does not want to enter: flag[1] = false.",
                            "Step 3: Process 0's while condition (flag[1] && turn == 1) evaluates to False immediately.",
                            "Step 4: Process 0 enters without delay. Progress is satisfied."
                        ],
                        "Process entering is unaffected by idle processes."
                    ),
                    create_worked_ex(
                        "Example 5: Test-and-Set Hardware Lock",
                        "boolean TestAndSet(boolean *target) atomically returns *target and sets *target = true. Does while(TestAndSet(&lock)); satisfy Bounded Waiting?",
                        [
                            "Step 1: TestAndSet satisfies Mutual Exclusion and Progress.",
                            "Step 2: However, selection of waiting processes upon lock release is non-deterministic.",
                            "Step 3: A process could theoretically wait forever while other processes repeatedly grab the lock.",
                            "Step 4: It FAILS Bounded Waiting (starvation possible without waiting array)."
                        ],
                        "Fails Bounded Waiting without auxiliary FIFO queue."
                    )
                ],
                "formula_cheat_sheet": [
                    "Blocked processes = |S| when S < 0",
                    "Peterson's algorithm satisfies: Mutex, Progress, Bounded Waiting",
                    "Strict alternation FAILS: Progress",
                    "Bounded buffer: wait(empty) BEFORE wait(mutex)"
                ],
                "problem_solving_tricks": [
                    "If semaphore value is negative (-k), exactly k processes are blocked in the waiting queue.",
                    "Progress is violated if a process outside its critical section can block another process from entering."
                ],
                "common_gate_traps": [
                    "Confusing Progress with Mutual Exclusion (Strict alternation has Mutex, but fails Progress!).",
                    "Acquiring mutex before counting semaphores in Producer-Consumer (causes deadlock when buffer is full/empty!)."
                ]
            },
            {
                "chapter_id": "os_deadlocks",
                "title": "Deadlocks: Coffman Conditions & Banker's Algorithm",
                "core_concepts": """### Deadlocks: Prevention, Avoidance & Recovery
A deadlock is a permanent state where every process in a set is waiting for an event that only another process in the set can cause.

#### 1. The Four Coffman Necessary Conditions
A deadlock can occur if and only if ALL FOUR conditions hold simultaneously:
1. **Mutual Exclusion**: Non-shareable resource allocation.
2. **Hold and Wait**: Processes hold allocated resources while requesting new ones.
3. **No Preemption**: Resources cannot be forcibly confiscated from a process.
4. **Circular Wait**: A closed chain of processes $\\{P_0, P_1, \\dots, P_n\\}$ where $P_i$ waits for a resource held by $P_{i+1}$, and $P_n$ waits for $P_0$.

#### 2. Deadlock Prevention vs Avoidance
- **Prevention**: Invalidate at least ONE Coffman condition by design:
  - Eliminate Circular Wait: Impose a total strict ordering on all resource types $F: R \\to \\mathbb{N}$. Processes can only request resources in strictly increasing order.
- **Avoidance (Banker's Algorithm - Dijkstra)**:
  - Requires a priori declaration of **Max Claim** $Max[i][j]$.
  - $Need[i][j] = Max[i][j] - Allocation[i][j]$.
  - **Safe State**: Exists a safe execution sequence $\\langle P_1, P_2, \\dots, P_n \\rangle$ such that every process can finish using available resources plus resources released by prior processes in sequence.
  - A Safe State is NEVER deadlocked; an Unsafe State MAY lead to deadlock!""",
                "professors_insight": "In GATE resource allocation questions: If there are $m$ identical resource units, and each process needs at most $k$ units, what is the maximum number of processes $N$ that can run WITHOUT any possibility of deadlock? Worst-case allocation: give each process $k - 1$ units. Total allocated $= N(k - 1)$. Deadlock is impossible if at least 1 resource remains: $N(k - 1) + 1 \\le m \\implies N \\le \\lfloor \\frac{m - 1}{k - 1} \\rfloor$.",
                "formal_theorems": [
                    "Deadlock Avoidance Theorem: If a system state is Safe, it is guaranteed to be Deadlock-Free.",
                    "Minimum Resources Theorem: To guarantee deadlock-freedom among N processes each requiring at most k instances of a single resource, total resources must satisfy: m >= N(k - 1) + 1."
                ],
                "socratic_probe": {
                    "question": "Is an unsafe state in Banker's Algorithm necessarily a deadlocked state?",
                    "answer": "NO! An unsafe state is NOT necessarily deadlocked. It simply means the OS can no longer GUARANTEE that all processes will finish if every process simultaneously requests its maximum claim. If some processes release resources early before requesting their maximum, the system can exit the unsafe state without deadlocking."
                },
                "subtopics": [
                    {
                        "title": "Resource Allocation Graph (RAG) Cycles",
                        "content": "In a RAG: If all resource types have strictly 1 single instance, a cycle is NECESSARY and SUFFICIENT for deadlock. If resource types have multiple instances, a cycle is NECESSARY but NOT sufficient (processes outside the cycle can finish and release resources, resolving the cycle)."
                    },
                    {
                        "title": "Safety Algorithm Execution Steps",
                        "content": "Let `Work = Available`, `Finish[i] = false` for all $i$. 1. Find process $i$ such that `Finish[i] == false` and `Need[i] <= Work`. 2. If found: `Work = Work + Allocation[i]`, `Finish[i] = true`, loop to step 1. 3. If all `Finish[i] == true`, state is SAFE. Time complexity $O(m n^2)$."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "Need", "meaning": "Need matrix = Max - Allocation", "domain": "Banker's Algorithm"},
                    {"symbol": "Available", "meaning": "Vector of unallocated resource instances", "domain": "Banker's Algorithm"},
                    {"symbol": "RAG", "meaning": "Resource Allocation Graph", "domain": "Deadlock Detection"}
                ],
                "edge_cases": [
                    "Single-Instance RAG with cycle: Guaranteed to be deadlocked.",
                    "Deadlock detection in O(m n^2): Run safety algorithm treating current requests as Need."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Minimum Resources for Deadlock-Freedom",
                        "A system has 4 processes, each needing at most 3 units of a resource. Find minimum resources m to guarantee deadlock-freedom.",
                        [
                            "Step 1: Worst-case allocation: give each process (k - 1) units.",
                            "  Here N = 4, k = 3. Each gets 3 - 1 = 2 units.",
                            "Step 2: Total resources held in worst-case = 4 * 2 = 8 units.",
                            "Step 3: Deadlock is prevented if at least 1 resource is available to allow one process to finish.",
                            "Step 4: Minimum m = N(k - 1) + 1 = 4(2) + 1 = 9 units."
                        ],
                        "Minimum m = 9 units."
                    ),
                    create_worked_ex(
                        "Example 2: Banker's Algorithm Safe Sequence Verification",
                        "5 processes P0-P4. Available = [3, 3, 2]. Allocation and Max:\n  P0: Alloc [0,1,0], Max [7,5,3]\n  P1: Alloc [2,0,0], Max [3,2,2]\n  P2: Alloc [3,0,2], Max [9,0,2]\n  P3: Alloc [2,1,1], Max [2,2,2]\n  P4: Alloc [0,0,2], Max [4,3,3]\nFind a safe sequence.",
                        [
                            "Step 1: Compute Need = Max - Alloc:\n  P0 Need: [7, 4, 3]\n  P1 Need: [1, 2, 2]\n  P2 Need: [6, 0, 0]\n  P3 Need: [0, 1, 1]\n  P4 Need: [4, 3, 1]",
                            "Step 2: Available = [3, 3, 2].",
                            "  Check P1: Need [1, 2, 2] <= [3, 3, 2] -> P1 runs! Available becomes [3,3,2] + [2,0,0] = [5, 3, 2].",
                            "Step 3: Check P3: Need [0, 1, 1] <= [5, 3, 2] -> P3 runs! Available becomes [5,3,2] + [2,1,1] = [7, 4, 3].",
                            "Step 4: Check P0: Need [7, 4, 3] <= [7, 4, 3] -> P0 runs! Available becomes [7,4,3] + [0,1,0] = [7, 5, 3].",
                            "Step 5: Check P2: Need [6, 0, 0] <= [7, 5, 3] -> P2 runs! Available becomes [7,5,3] + [3,0,2] = [10, 5, 5].",
                            "Step 6: Check P4: Need [4, 3, 1] <= [10, 5, 5] -> P4 runs! Available becomes [10, 5, 7].",
                            "Step 7: All processes finished! Safe sequence: <P1, P3, P0, P2, P4>."
                        ],
                        "Safe sequence: <P1, P3, P0, P2, P4>."
                    ),
                    create_worked_ex(
                        "Example 3: Deadlock Detection in Multi-Instance RAG",
                        "Is a cycle in a multi-instance RAG sufficient for deadlock?",
                        [
                            "Step 1: Consider processes P1, P2 and resources R1, R2 with 2 instances each.",
                            "Step 2: Cycle exists between P1 and P2.",
                            "Step 3: But an external process P3 holds an instance of R1 and needs no resources.",
                            "Step 4: P3 finishes, releases R1 instance, breaking the cycle.",
                            "Step 5: Therefore, a cycle is NOT sufficient for deadlock when multiple instances exist."
                        ],
                        "Not sufficient when multiple instances exist."
                    ),
                    create_worked_ex(
                        "Example 4: Resource Request Algorithm Safety Check",
                        "Using the state in Example 2, P1 requests [1, 0, 2]. Can it be granted immediately?",
                        [
                            "Step 1: Check Request <= Need: [1, 0, 2] <= [1, 2, 2] (True).",
                            "Step 2: Check Request <= Available: [1, 0, 2] <= [3, 3, 2] (True).",
                            "Step 3: Pretend to allocate: New Available = [3,3,2] - [1,0,2] = [2, 3, 0].",
                            "  P1 Alloc = [3, 0, 2], P1 Need = [0, 2, 0].",
                            "Step 4: Run Safety algorithm on new state: P3 Need [0, 1, 1] requires 1 of R3, but Avail R3 is 0.",
                            "  P1 Need [0, 2, 0] <= [2, 3, 0] -> P1 can finish! Releases [3, 0, 2] -> Avail = [5, 3, 2].",
                            "  Then P3 runs, then others. State remains SAFE!",
                            "Step 5: Request can be granted immediately."
                        ],
                        "Request can be granted safely."
                    ),
                    create_worked_ex(
                        "Example 5: Deadlock Prevention via Global Ordering",
                        "Processes access resources in strictly increasing numerical order. Prove no circular wait.",
                        [
                            "Step 1: Suppose circular wait exists: P0 -> P1 -> ... -> Pk -> P0.",
                            "Step 2: P0 holds r0 and waits for r1 -> r0 < r1.",
                            "Step 3: Continuing: r0 < r1 < r2 < ... < rk < r0.",
                            "Step 4: This implies r0 < r0 (impossible!).",
                            "Step 5: Contradiction proves circular wait cannot exist."
                        ],
                        "Strict total ordering prevents circular wait."
                    )
                ],
                "formula_cheat_sheet": [
                    "Need = Max - Allocation",
                    "Min resources for no deadlock: m >= N(k - 1) + 1",
                    "Cycle in single-instance RAG <=> Deadlock",
                    "Safe state => Deadlock-free"
                ],
                "problem_solving_tricks": [
                    "Formula m >= N(k-1) + 1 solves 90% of GATE deadlock threshold problems.",
                    "Always compute the Need matrix first before running the Banker's safety check."
                ],
                "common_gate_traps": [
                    "Thinking an unsafe state is already deadlocked (it merely has the POTENTIAL to deadlock).",
                    "Assuming a cycle in a multi-instance RAG guarantees deadlock (it does NOT!)."
                ]
            },
            {
                "chapter_id": "os_memory",
                "title": "Virtual Memory, Paging & Page Replacement",
                "core_concepts": """### Memory Management: Paging & Page Replacement
Paging eliminates external fragmentation by partitioning logical address space into fixed-size **Pages** and physical memory into **Frames**.

#### 1. Page Table Architecture & Inverted Page Tables
- Logical Address: `[ Page Number (p) | Offset (d) ]`.
- Page Size $= 2^d$ bytes. Number of Pages $= 2^p$.
- Physical Address: `[ Frame Number (f) | Offset (d) ]`.
- **Page Table Size**: $\\text{Number of Pages} \\times \\text{PTE Size}$.
- **Inverted Page Table**: One entry per PHYSICAL frame (rather than per virtual page), indexed via hash table. Eliminates large page table sizes on 64-bit systems.

#### 2. Page Replacement Algorithms
When a page fault occurs and all memory frames are occupied, a victim frame must be replaced:
1. **FIFO (First-In First-Out)**: Replaces the oldest loaded page.
   - **Belady's Anomaly**: For FIFO, increasing the number of physical frames can paradoxically **INCREASE** the number of page faults!
2. **Optimal Page Replacement (OPT / MIN / Clairvoyant)**:
   - Replaces the page that will NOT be used for the longest period in the future.
   - Proven mathematically optimal; impossible to implement in practice (used as benchmark).
3. **Least Recently Used (LRU)**:
   - Replaces the page that has not been used for the longest period of time (approximates OPT using past history).
   - **Stack Algorithm**: Belady's Anomaly **NEVER** occurs in LRU or Optimal!
4. **Clock / Second-Chance Algorithm**: Approximates LRU using a single Reference Bit per page.

#### 3. Thrashing & Working Set Model
- **Thrashing**: Occurs when a process does not have enough frames to support its active working set. The CPU spends more time swapping pages in/out of disk than executing instructions; CPU utilization plunges to near zero!
- **Working Set**: $W(t, \\Delta) = \\text{Set of pages referenced in last } \\Delta \\text{ time units}$.""",
                "professors_insight": "In GATE page replacement questions: Belady's anomaly occurs ONLY in algorithms that are NOT Stack Algorithms (like FIFO). A Stack Algorithm satisfies: the set of pages in an $n$-frame memory is ALWAYS a subset of the pages in an $(n+1)$-frame memory. Both LRU and Optimal are stack algorithms and are immune to Belady's Anomaly.",
                "formal_theorems": [
                    "Stack Algorithm Theorem: An algorithm is a stack algorithm iff the contents of an n-frame memory are a subset of an (n+1)-frame memory for all reference strings.",
                    "Belady's Anomaly Theorem: Non-stack algorithms (FIFO) can exhibit an increase in page faults when physical frames increase."
                ],
                "socratic_probe": {
                    "question": "Why does LRU never suffer from Belady's Anomaly?",
                    "answer": "LRU is a Stack Algorithm. At any instant, the n frames under LRU contain the exact n most recently referenced pages. If memory is expanded to n + 1 frames, it will contain the n + 1 most recently referenced pages, which strictly includes the n pages. Hence, a hit in n frames is guaranteed to be a hit in n + 1 frames."
                },
                "subtopics": [
                    {
                        "title": "Two-Level Page Table Address Slicing",
                        "content": "For a 32-bit address with 4 KB page size ($2^{12} \\implies 12$ offset bits). The 20-bit VPN is split into Page Directory (10 bits) and Page Table (10 bits). Each page table page contains $2^{10} = 1024$ entries $\\times 4$ bytes $= 4$ KB, perfectly matching one page frame!"
                    },
                    {
                        "title": "Thrashing Mitigation via Page Fault Frequency (PFF)",
                        "content": "PFF monitors the page fault rate of each process. If the rate exceeds an upper threshold, the OS allocates more frames to that process. If the rate drops below a lower threshold, frames are reclaimed. If total demand exceeds physical memory, processes are swapped out to swap space."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "PTE", "meaning": "Page Table Entry", "domain": "Virtual Memory"},
                    {"symbol": "\\Delta", "meaning": "Working set window size", "domain": "Thrashing"},
                    {"symbol": "W(t, \\Delta)", "meaning": "Working set of active pages", "domain": "Thrashing"}
                ],
                "edge_cases": [
                    "Belady's Anomaly reference string: 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5 exhibits 9 faults with 3 frames, and 10 faults with 4 frames under FIFO!",
                    "Internal fragmentation in paging: Occurs only in the last page frame allocated to a process (average 0.5 * Page Size)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Demonstrating Belady's Anomaly in FIFO",
                        "Trace FIFO on reference string: 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5 with 3 frames vs 4 frames.",
                        [
                            "Step 1: With 3 frames:\n  1(M), 2(M), 3(M) -> Frames: [1,2,3]\n  4(M) replaces 1 -> [2,3,4]\n  1(M) replaces 2 -> [3,4,1]\n  2(M) replaces 3 -> [4,1,2]\n  5(M) replaces 4 -> [1,2,5]\n  1(H), 2(H)\n  3(M) replaces 1 -> [2,5,3]\n  4(M) replaces 2 -> [5,3,4]\n  5(H).\n  Total faults = 9 faults.",
                            "Step 2: With 4 frames:\n  1(M), 2(M), 3(M), 4(M) -> [1,2,3,4]\n  1(H), 2(H)\n  5(M) replaces 1 -> [2,3,4,5]\n  1(M) replaces 2 -> [3,4,5,1]\n  2(M) replaces 3 -> [4,5,1,2]\n  3(M) replaces 4 -> [5,1,2,3]\n  4(M) replaces 5 -> [1,2,3,4]\n  5(M) replaces 1 -> [2,3,4,5].\n  Total faults = 10 faults!",
                            "Step 3: Faults increased from 9 to 10 when frames increased from 3 to 4! (Belady's Anomaly)."
                        ],
                        "3 frames = 9 faults; 4 frames = 10 faults (Belady's Anomaly)."
                    ),
                    create_worked_ex(
                        "Example 2: Optimal Page Replacement Page Faults",
                        "Reference string: 7, 0, 1, 2, 0, 3, 0, 4, 2, 3 with 3 frames under OPT.",
                        [
                            "Step 1: 7, 0, 1: 3 faults. Frames: [7, 0, 1].",
                            "Step 2: 2: 7 is never used again in future. Replace 7. Frames: [2, 0, 1] (Fault 4).",
                            "Step 3: 0: Hit! Frames: [2, 0, 1].",
                            "Step 4: 3: 1 is never used again. Replace 1. Frames: [2, 0, 3] (Fault 5).",
                            "Step 5: 0: Hit! Frames: [2, 0, 3].",
                            "Step 6: 4: Compare next uses: 2 (next), 3 (next), 0 (none). Replace 0. Frames: [2, 4, 3] (Fault 6).",
                            "Step 7: 2: Hit! 3: Hit!",
                            "Step 8: Total page faults under OPT = 6."
                        ],
                        "Total faults = 6."
                    ),
                    create_worked_ex(
                        "Example 3: Page Table Size in Single-Level Paging",
                        "32-bit virtual address, 4 KB page size, 4-byte Page Table Entry (PTE). Find Page Table size.",
                        [
                            "Step 1: Page size = 4 KB = 2^{12} bytes => Offset d = 12 bits.",
                            "Step 2: Page number bits p = 32 - 12 = 20 bits.",
                            "Step 3: Number of entries = 2^{20} = 1,048,576 pages.",
                            "Step 4: Page table size = 2^{20} * 4 bytes = 4 MB per process!"
                        ],
                        "Page table size = 4 MB."
                    ),
                    create_worked_ex(
                        "Example 4: Inverted Page Table Size",
                        "64-bit virtual address, 4 KB page size, physical memory is 16 GB. PTE size is 8 bytes. Find Inverted Page Table size.",
                        [
                            "Step 1: Inverted page table has 1 entry per PHYSICAL FRAME.",
                            "Step 2: Number of physical frames = RAM Size / Page Size = 16 GB / 4 KB = (16 * 2^{30}) / (4 * 2^{12}) = 4 * 2^{18} = 2^{22} frames.",
                            "Step 3: Inverted page table size = 2^{22} * 8 bytes = 32 MB.",
                            "Step 4: Note: A traditional single-level table would have required millions of Gigabytes on a 64-bit address space!"
                        ],
                        "Inverted table size = 32 MB."
                    ),
                    create_worked_ex(
                        "Example 5: Second-Chance (Clock) Page Replacement",
                        "Frames have (Page, RefBit): [P1:1, P2:0, P3:1]. Clock hand points to P1. New page P4 arrives. Which page is replaced?",
                        [
                            "Step 1: Inspect P1: RefBit is 1 -> Clear bit to 0, advance hand to P2.",
                            "Step 2: Inspect P2: RefBit is 0 -> VICTIM FOUND! Replace P2 with P4.",
                            "Step 3: Set P4 RefBit = 1, advance hand to P3.",
                            "Step 4: P2 is replaced."
                        ],
                        "P2 is replaced."
                    )
                ],
                "formula_cheat_sheet": [
                    "Page size = 2^{offset_bits}",
                    "Page table size = (2^{VPN_bits}) * PTE_size",
                    "Belady's anomaly occurs in FIFO, NEVER in LRU/OPT",
                    "LRU and OPT are Stack Algorithms"
                ],
                "problem_solving_tricks": [
                    "Optimal page replacement looks FORWARD in time; LRU looks BACKWARD in time.",
                    "Inverted page table size depends strictly on PHYSICAL RAM size, completely independent of virtual address bits."
                ],
                "common_gate_traps": [
                    "Assuming LRU can suffer from Belady's Anomaly (Stack algorithms can NEVER suffer from Belady's anomaly!).",
                    "Calculating inverted page table entries based on virtual pages rather than physical frames."
                ]
            },
            {
                "chapter_id": "os_disk",
                "title": "File Systems, Inodes & Disk Scheduling",
                "core_concepts": """### File Systems, UNIX Inodes & Disk Head Scheduling
File systems manage persistent secondary storage.

#### 1. UNIX Inode Architecture
An inode (index node) contains file metadata and block pointers:
- 12 Direct Block Pointers (points directly to data blocks).
- 1 Single Indirect Pointer (points to block of direct pointers).
- 1 Double Indirect Pointer (points to block of single indirect blocks).
- 1 Triple Indirect Pointer.
- **Maximum File Size Calculation**:
  $$\\text{Max Size} = \\left( 12 + \\frac{B}{P} + \\left(\\frac{B}{P}\\right)^2 + \\left(\\frac{B}{P}\\right)^3 \\right) \\times B$$
  where $B$ is block size in bytes, and $P$ is pointer size in bytes.

#### 2. Disk Arm Scheduling Algorithms
Disk head latency components: Seek Time (arm movement) + Rotational Latency (disk spin) + Transfer Time.
- **FCFS**: Head services requests in order of arrival. High head movement.
- **SSTF (Shortest Seek Time First)**: Services request closest to current head position. Minimizes average seek time, but **causes starvation** of distant cylinders!
- **SCAN (Elevator Algorithm)**: Head moves in one direction to the extreme cylinder, servicing all requests along the path, then reverses.
- **C-SCAN (Circular SCAN)**: Head moves in one direction to extreme, then jumps directly back to beginning without servicing requests on return path. Provides uniform waiting time!
- **LOOK / C-LOOK**: Arm goes only as far as the **final request** in that direction, avoiding redundant trips to disk boundaries.""",
                "professors_insight": "The #1 trap in GATE disk scheduling: SCAN vs LOOK! In SCAN, the disk arm travels ALL THE WAY to the physical boundary (e.g. cylinder 0 or 199), even if no request exists there! In LOOK, the disk arm travels only up to the highest or lowest REQUEST, reversing immediately without touching cylinder 0 or 199. Read whether the question states SCAN or LOOK!",
                "formal_theorems": [
                    "UNIX Inode Capacity Theorem: Maximum file size is asymptotically dominated by the highest indirect pointer term: O((B/P)^3 * B).",
                    "SSTF Starvation Invariant: Continuous requests arriving near the current head position can delay distant cylinder requests indefinitely."
                ],
                "socratic_probe": {
                    "question": "Why does C-SCAN provide more uniform waiting times than SCAN?",
                    "answer": "In SCAN, when the arm reverses at the boundary, cylinders near the edge were visited recently, while cylinders at the far end have waited the longest. In C-SCAN, after reaching the end, the arm returns to the start without servicing, treating the disk as a circular buffer and equalizing the average wait time for all cylinders."
                },
                "subtopics": [
                    {
                        "title": "Rotational Latency and Transfer Time",
                        "content": "Average Rotational Latency $= \\frac{1}{2 \\times \\text{RPM}} \\times 60$ seconds. For 7200 RPM disk: $\\frac{60}{2 \\times 7200} = 4.17$ ms. Transfer Time $= \\frac{\\text{Bytes to Transfer}}{\\text{Tracks/sec} \\times \\text{Bytes/Track}}$."
                    },
                    {
                        "title": "RAID Levels and Reliability",
                        "content": "RAID 0 (Striping, no redundancy). RAID 1 (Mirroring, 100% storage overhead). RAID 5 (Block-level striping with distributed parity, tolerates 1 drive failure with $1/N$ overhead). RAID 6 (Dual distributed parity, tolerates 2 drive failures)."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "B", "meaning": "Disk block size in bytes", "domain": "File Systems"},
                    {"symbol": "P", "meaning": "Disk block address pointer size", "domain": "File Systems"},
                    {"symbol": "RPM", "meaning": "Revolutions Per Minute of disk platter", "domain": "Disk Latency"}
                ],
                "edge_cases": [
                    "SCAN vs LOOK boundary: SCAN touches 0 and Max_Cylinder; LOOK stops at lowest and highest requested cylinder.",
                    "File hole in UNIX inode: Unwritten sparse blocks in a file are represented by null pointers in the inode, consuming 0 disk blocks."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: UNIX Inode Maximum File Size Calculation",
                        "Block size B = 1 KB (1024 bytes). Pointer size P = 4 bytes. Inode has 10 direct, 1 single indirect, 1 double indirect pointer. Find max file size.",
                        [
                            "Step 1: Pointers per block = B / P = 1024 / 4 = 256 pointers.",
                            "Step 2: Direct blocks: 10 * 1 KB = 10 KB.",
                            "Step 3: Single indirect: 256 * 1 KB = 256 KB.",
                            "Step 4: Double indirect: 256 * 256 * 1 KB = 65,536 KB = 64 MB.",
                            "Step 5: Total max file size = 10 KB + 256 KB + 65,536 KB = 65,802 KB approx 64.26 MB."
                        ],
                        "Max file size approx 64.26 MB."
                    ),
                    create_worked_ex(
                        "Example 2: SCAN vs LOOK Head Movement",
                        "Requests: 98, 183, 37, 122, 14, 124, 65, 67. Head starts at 53 moving toward larger numbers. Disk has cylinders 0-199. Compare SCAN and LOOK total head movement.",
                        [
                            "Step 1: LOOK: Head moves right to highest request (183), then reverses to lowest request (14).",
                            "  Movement = (183 - 53) + (183 - 14) = 130 + 169 = 299 cylinders.",
                            "Step 2: SCAN: Head moves right all the way to physical boundary (199), then reverses to lowest request (14).",
                            "  Movement = (199 - 53) + (199 - 14) = 146 + 185 = 331 cylinders.",
                            "Step 3: SCAN incurs 331 - 299 = 32 extra cylinders of head travel."
                        ],
                        "LOOK = 299 cylinders; SCAN = 331 cylinders."
                    ),
                    create_worked_ex(
                        "Example 3: Average Rotational Latency Calculation",
                        "Hard drive spins at 10,000 RPM. What is average rotational latency?",
                        [
                            "Step 1: One full rotation = 60 / 10,000 = 0.006 sec = 6 ms.",
                            "Step 2: On average, target sector is half a rotation away.",
                            "Step 3: Average rotational latency = 6 ms / 2 = 3 ms."
                        ],
                        "Average rotational latency = 3 ms."
                    ),
                    create_worked_ex(
                        "Example 4: C-LOOK Total Head Movement",
                        "Requests: 98, 183, 37, 122, 14, 124, 65, 67. Head starts at 53 moving toward larger numbers. C-LOOK total movement.",
                        [
                            "Step 1: Move right from 53 to max request (183): 183 - 53 = 130.",
                            "Step 2: Direct jump to lowest request (14) without servicing: (jump counted or not? standard GATE counts travel): 183 - 14 = 169.",
                            "Step 3: Move right from 14 to largest request before start (37): 37 - 14 = 23.",
                            "Step 4: Total movement = 130 + 169 + 23 = 322 cylinders."
                        ],
                        "Total movement = 322 cylinders."
                    ),
                    create_worked_ex(
                        "Example 5: Disk Access Overhead Identification",
                        "Which component dominates disk access time: Seek Time, Rotational Latency, or Transfer Time?",
                        [
                            "Step 1: Seek time involves moving physical mechanical arm: typically 3-9 ms.",
                            "Step 2: Rotational latency involves physical spinning: typically 2-4 ms.",
                            "Step 3: Transfer time for a block is electrical/magnetic: typically 0.01-0.05 ms.",
                            "Step 4: Seek time and rotational latency dominate total disk latency by over 95%."
                        ],
                        "Seek time and rotational latency dominate."
                    )
                ],
                "formula_cheat_sheet": [
                    "Max file size: (Direct + (B/P) + (B/P)^2 + (B/P)^3) * B",
                    "Avg rotational latency: 60 / (2 * RPM)",
                    "SCAN travels to disk boundary (199 / 0)",
                    "LOOK stops at highest/lowest requests"
                ],
                "problem_solving_tricks": [
                    "In SCAN, add travel to 199 (or 0). In LOOK, stop at the last request.",
                    "SSTF causes starvation of requests far from the current head position."
                ],
                "common_gate_traps": [
                    "Treating SCAN and LOOK identically (SCAN goes to cylinder boundary; LOOK reverses at last request!).",
                    "Forgetting that pointer size P divides block size B to determine pointers per block."
                ]
            }
        ]
    }

def get_dbms_notes():
    return {
        "subject_id": "databases",
        "subject_name": "Databases (DBMS)",
        "code": "DBMS",
        "weightage": "6-8 Marks",
        "overview": "Database Management Systems covers relational algebra, formal normalization (BCNF, 3NF), B+ tree indexing, transaction ACID properties, serializability, and ARIES recovery.",
        "textbook_sources": [
            "Abraham Silberschatz, Henry F. Korth, S. Sudarshan - Database System Concepts (7th Ed)",
            "Raghu Ramakrishnan & Johannes Gehrke - Database Management Systems (3rd Ed)"
        ],
        "chapters": [
            {
                "chapter_id": "dbms_relational",
                "title": "Relational Algebra & Tuple Relational Calculus",
                "core_concepts": """### Relational Model, Relational Algebra & SQL
Relational Algebra is a procedural query language consisting of operations over relations (sets of tuples).

#### 1. Fundamental Relational Algebra Operations
1. **Selection ($\\sigma_p(R)$)**: Filters rows satisfying predicate $p$.
2. **Projection ($\\pi_L(R)$)**: Extracts columns in list $L$ (eliminates duplicate tuples!).
3. **Cartesian Product ($R \\times S$)**: Combines all tuples. $|R \\times S| = |R| \\times |S|$; Degree $= \\text{deg}(R) + \\text{deg}(S)$.
4. **Union ($R \\cup S$)**, **Set Difference ($R \\setminus S$)**: Require **Union Compatibility** (same degree and compatible domains).
5. **Rename ($\\rho_{S}(R)$)**: Renames relation or attributes.

#### 2. Derived Relational Operations
- **Natural Join ($R \\bowtie S$)**: Equi-join on all shared attribute names followed by projection eliminating duplicate join columns.
- **Conditional / Theta Join ($R \\bowtie_\\theta S$)**: $\\sigma_\\theta(R \\times S)$.
- **Division Operator ($R \\div S$)**:
  - Finds tuples in $R$ associated with **ALL** tuples in $S$.
  - Example: 'Find students who have enrolled in ALL courses offered by CSE'.

#### 3. Tuple Relational Calculus (TRC) & Expressive Power
- Non-procedural declarative query language: $\\{ t \\mid P(t) \\}$.
- **Codd's Theorem**: Relational Algebra, Tuple Relational Calculus (TRC), and Domain Relational Calculus (DRC) have IDENTICAL expressive power. A query language that can express all relational algebra operations is called **Relational Complete**.""",
                "professors_insight": "In GATE queries asking for 'students enrolled in ALL courses' or 'suppliers who supply EVERY part': this is the hallmark signature of the DIVISION operator ($R \\div S$) in relational algebra, and universal quantification ($\\forall$) in Tuple Relational Calculus. In SQL, division is expressed using `NOT EXISTS (SELECT ... NOT EXISTS ...)`.",
                "formal_theorems": [
                    "Codd's Equivalence Theorem: Relational Algebra is equivalent in expressive power to Safe Tuple Relational Calculus.",
                    "Relational Division Definition: R / S = pi_{R - S}(R) - pi_{R - S}((pi_{R - S}(R) x S) - R)."
                ],
                "socratic_probe": {
                    "question": "Can a relational algebra projection pi_L(R) produce duplicate rows?",
                    "answer": "NO! In pure relational algebra, a relation is formally defined as a mathematical SET of tuples. Duplicate rows are automatically eliminated after projection. (SQL, by contrast, operates on multisets / bags, preserving duplicates unless DISTINCT is specified)."
                },
                "subtopics": [
                    {
                        "title": "Unsafe Queries in Relational Calculus",
                        "content": "A calculus expression $\\{ t \\mid \\neg(R(t)) \\}$ is unsafe because its result contains an infinite number of tuples not belonging to the database domain. Safe TRC restricts results to the Domain of the expression (active domain)."
                    },
                    {
                        "title": "SQL Group By and Having Semantics",
                        "content": "Processing order: 1. `FROM` (cartesian product/joins). 2. `WHERE` (tuple filtering). 3. `GROUP BY` (partitioning). 4. `HAVING` (group filtering). 5. `SELECT` (projection & aggregation). 6. `ORDER BY` (sorting). `WHERE` cannot contain aggregate functions!"
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "\\sigma_p", "meaning": "Selection operator with predicate p", "domain": "Relational Algebra"},
                    {"symbol": "\\pi_L", "meaning": "Projection operator for attribute list L", "domain": "Relational Algebra"},
                    {"symbol": "R \\bowtie S", "meaning": "Natural join operator", "domain": "Relational Algebra"},
                    {"symbol": "R \\div S", "meaning": "Relational division operator (for ALL)", "domain": "Relational Algebra"}
                ],
                "edge_cases": [
                    "Division by empty relation: If S = emptyset, R / S is undefined.",
                    "Natural join with zero shared attributes: Degenerates to Cartesian Product R x S."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Relational Division Operation",
                        "Relation R(Student, Course) has (S1, C1), (S1, C2), (S2, C1). S(Course) has (C1), (C2). Compute R / S.",
                        [
                            "Step 1: Division R / S asks: Which students are paired with ALL courses in S?",
                            "Step 2: Courses in S are {C1, C2}.",
                            "Step 3: Student S1 is enrolled in both C1 and C2 -> Included!",
                            "Step 4: Student S2 is enrolled only in C1 -> Excluded.",
                            "Step 5: Result: { S1 }."
                        ],
                        "Result is { S1 }."
                    ),
                    create_worked_ex(
                        "Example 2: Degree and Cardinality of Join Operations",
                        "R has degree 4 and 100 tuples. S has degree 3 and 50 tuples. R and S share 1 attribute. What is max and min tuples in R natural join S?",
                        [
                            "Step 1: Degree of natural join = deg(R) + deg(S) - shared = 4 + 3 - 1 = 6.",
                            "Step 2: Minimum tuples: If no shared attribute values match, tuples = 0.",
                            "Step 3: Maximum tuples: If all tuples in both relations have the identical value for the shared attribute, every tuple in R matches every tuple in S: 100 * 50 = 5000 tuples.",
                            "Step 4: Min = 0, Max = 5000."
                        ],
                        "Degree = 6; Min tuples = 0; Max tuples = 5000."
                    ),
                    create_worked_ex(
                        "Example 3: Relational Completeness Definition",
                        "What does it mean for a query language to be relationally complete?",
                        [
                            "Step 1: Codd defined relational completeness as the ability to express any query expressible in basic relational algebra.",
                            "Step 2: Basic operations: Selection, Projection, Cartesian Product, Union, Set Difference.",
                            "Step 3: Any language supporting these 5 primitives is relationally complete."
                        ],
                        "Supports selection, projection, product, union, set difference."
                    ),
                    create_worked_ex(
                        "Example 4: SQL Group By with Having",
                        "Given table Exam(Student, Subject, Marks). Find students who scored > 75 in at least 3 subjects.",
                        [
                            "Step 1: Filter marks: WHERE Marks > 75.",
                            "Step 2: Group by student: GROUP BY Student.",
                            "Step 3: Filter groups with count >= 3: HAVING COUNT(*) >= 3.",
                            "Step 4: SELECT Student."
                        ],
                        "SELECT Student FROM Exam WHERE Marks > 75 GROUP BY Student HAVING COUNT(*) >= 3;"
                    ),
                    create_worked_ex(
                        "Example 5: Safe Tuple Relational Calculus",
                        "Why is { t | NOT(R(t)) } considered an unsafe query?",
                        [
                            "Step 1: The query asks for all tuples t in the universe that are NOT in R.",
                            "Step 2: Since the universe of possible tuples is infinite, the result set is infinite.",
                            "Step 3: A DBMS cannot compute an infinite result.",
                            "Step 4: Thus, it is unsafe."
                        ],
                        "Produces infinite result set."
                    )
                ],
                "formula_cheat_sheet": [
                    "Degree(R x S) = deg(R) + deg(S)",
                    "Max tuples(R x S) = |R| * |S|",
                    "Degree(R natural join S) = deg(R) + deg(S) - shared",
                    "R / S expresses 'for ALL'"
                ],
                "problem_solving_tricks": [
                    "Look for 'all', 'every', 'each' in English query specifications to immediately identify Relational Division.",
                    "WHERE filters individual rows before grouping; HAVING filters aggregated groups."
                ],
                "common_gate_traps": [
                    "Using aggregate functions like COUNT or AVG inside the WHERE clause (illegal in SQL; must use HAVING!).",
                    "Assuming natural join degree is deg(R) + deg(S) (must subtract shared attributes!)."
                ]
            },
            {
                "chapter_id": "dbms_normalization",
                "title": "Functional Dependencies & Normalization (BCNF/3NF)",
                "core_concepts": """### Functional Dependencies & Normal Forms: BCNF & 3NF
Normalization eliminates redundancy and insertion, update, and deletion anomalies.

#### 1. Functional Dependencies & Armstrong's Axioms
A functional dependency (FD) $X \\to Y$ holds on relation $R$ if any two tuples agreeing on attribute set $X$ must agree on attribute set $Y$.
- **Armstrong's Axioms**:
  - Reflexivity: If $Y \\subseteq X$, then $X \\to Y$.
  - Augmentation: If $X \\to Y$, then $X Z \\to Y Z$.
  - Transitivity: If $X \\to Y$ and $Y \\to Z$, then $X \\to Z$.
- **Attribute Closure ($X^+$)**: Set of all attributes functionally determined by $X$ under $F$.
  - $X$ is a **Superkey** iff $X^+ = R$.
  - $X$ is a **Candidate Key** iff $X^+ = R$ and no proper subset $Y \\subset X$ has $Y^+ = R$.

#### 2. Normal Forms Hierarchy
$$\\text{1NF} \\supset \\text{2NF} \\supset \\text{3NF} \\supset \\text{BCNF}$$
- **1NF**: Attribute values must be atomic (no repeating groups or multivalued sets).
- **2NF**: In 1NF and **NO partial dependency** exists (no non-prime attribute depends on a proper subset of any candidate key).
- **3NF**: In 2NF and for every non-trivial FD $X \\to Y$:
  $$\\text{Either } X \\text{ is a Superkey } \\mathbf{OR} \\; Y \\text{ is a Prime Attribute (part of a candidate key)}$$
- **BCNF (Boyce-Codd Normal Form)**: For every non-trivial FD $X \\to Y$:
  $$X \\text{ MUST BE A SUPERKEY}$$

#### 3. Properties of Decompositions
- **Lossless Join Decomposition**:
  Decomposition of $R$ into $R_1, R_2$ is lossless iff:
  $$R_1 \\cap R_2 \\to R_1 \\quad \\mathbf{OR} \\quad R_1 \\cap R_2 \\to R_2$$
  (The shared attributes must form a superkey of at least ONE sub-relation!).
- **Dependency Preservation**:
  A decomposition preserves dependencies iff $(F_1 \\cup F_2)^+ = F^+$.
- **Fundamental Trade-off**:
  - **3NF decomposition ALWAYS guarantees both Lossless Join AND Dependency Preservation!**
  - **BCNF decomposition ALWAYS guarantees Lossless Join, but MAY NOT preserve dependencies!**""",
                "professors_insight": "In GATE normalization questions, checking if $X \\to Y$ satisfies 3NF is fast: if $X$ is not a superkey, check $Y$! If EVERY attribute in $Y$ is prime (belongs to AT LEAST ONE candidate key), the FD is 100% valid in 3NF! In BCNF, there is no exception: $X$ MUST be a superkey. Also, every binary relation (with only 2 attributes) is AUTOMATICALLY in BCNF!",
                "formal_theorems": [
                    "Heath's Theorem (Lossless Join): Decomposition (R_1, R_2) is lossless iff (R_1 cap R_2) -> R_1 or (R_1 cap R_2) -> R_2.",
                    "3NF Synthesis Theorem: Any relation schema can be decomposed into a set of 3NF relations achieving BOTH lossless join and dependency preservation in polynomial time."
                ],
                "socratic_probe": {
                    "question": "Can any relation with only 2 attributes ever violate BCNF?",
                    "answer": "NO! Consider R(A, B). Non-trivial FDs can only be A -> B or B -> A. If A -> B, then A+ = {A, B} = R, making A a superkey (satisfying BCNF). If B -> A, B is a superkey (satisfying BCNF). If no FDs exist, {A, B} is candidate key. Thus, any 2-attribute relation is unconditionally in BCNF!"
                },
                "subtopics": [
                    {
                        "title": "Canonical (Minimal) Cover Algorithm",
                        "content": "A minimal cover $F_c$ for FD set $F$ satisfies: 1. Every FD has a single attribute on the RHS ($X \\to A$). 2. No extraneous attributes on LHS: if $(X \\setminus \\{A\\})^+ \\supseteq Y$, remove $A$. 3. No redundant FDs: if $(F \\setminus \\{f\\})^+ = F^+$, remove $f$."
                    },
                    {
                        "title": "Testing for Lossless Join using Matrix Method",
                        "content": "For multi-relation decompositions $R_1, R_2, \\dots, R_k$, construct an $k \\times n$ matrix where rows are sub-relations and columns are attributes. Initialize $a_j$ for present attributes. Iteratively equate symbols based on FDs. If any row becomes entirely $a_1, a_2, \\dots, a_n$, the decomposition is LOSSLESS."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "X^+", "meaning": "Attribute closure of attribute set X under F", "domain": "Functional Dependencies"},
                    {"symbol": "F_c", "meaning": "Canonical (minimal) cover of FDs", "domain": "Normalization"},
                    {"symbol": "\\text{Prime Attribute}", "meaning": "Attribute belonging to at least one candidate key", "domain": "Normalization"}
                ],
                "edge_cases": [
                    "Multiple Candidate Keys: An attribute is prime if it belongs to ANY candidate key, even if it is not part of the primary key.",
                    "Trivial FDs: X -> Y where Y subset X are vacuously satisfied by all relations and never violate any normal form."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Candidate Key and Normal Form Determination",
                        "Relation R(A, B, C, D) with FDs: { A -> B, B -> C, C -> D, D -> A }. Find candidate keys and highest normal form.",
                        [
                            "Step 1: Compute closures:\n  A+ = {A, B, C, D} -> A is candidate key.\n  B+ = {B, C, D, A} -> B is candidate key.\n  C+ = {C, D, A, B} -> C is candidate key.\n  D+ = {D, A, B, C} -> D is candidate key.",
                            "Step 2: Candidate keys = {A}, {B}, {C}, {D}.",
                            "Step 3: Prime attributes = {A, B, C, D} (all attributes are prime!).",
                            "Step 4: Check BCNF condition on each FD:\n  A -> B: A is superkey (Valid BCNF).\n  B -> C: B is superkey (Valid BCNF).\n  C -> D: C is superkey (Valid BCNF).\n  D -> A: D is superkey (Valid BCNF).",
                            "Step 5: Every LHS is a superkey. Highest normal form is strictly BCNF."
                        ],
                        "Candidate keys: {A}, {B}, {C}, {D}; Highest normal form: BCNF."
                    ),
                    create_worked_ex(
                        "Example 2: 3NF but NOT BCNF Case",
                        "Relation R(A, B, C) with FDs: { AB -> C, C -> B }. Find candidate keys and normal form.",
                        [
                            "Step 1: Closures: (AB)+ = {A, B, C} -> AB is candidate key.",
                            "  (AC)+ = {A, C, B} -> AC is candidate key.",
                            "Step 2: Candidate keys = {AB, AC}. Prime attributes = {A, B, C}.",
                            "Step 3: Check AB -> C: AB is superkey (Valid BCNF).",
                            "Step 4: Check C -> B: C is NOT a superkey (C+ = {B, C} != R) -> FAILS BCNF!",
                            "Step 5: Check 3NF on C -> B: Is RHS attribute 'B' prime? Yes! 'B' is part of candidate key AB.",
                            "Step 6: Therefore, R is in 3NF, but NOT in BCNF."
                        ],
                        "In 3NF, but NOT in BCNF."
                    ),
                    create_worked_ex(
                        "Example 3: Lossless Join Decomposition Check",
                        "Decompose R(A, B, C) into R1(A, B) and R2(B, C) with FD: B -> C. Is it lossless?",
                        [
                            "Step 1: Shared attributes = R1 cap R2 = {B}.",
                            "Step 2: Check if B is a superkey of R1 or R2.",
                            "Step 3: In R2(B, C), given FD is B -> C. Thus B+ contains {B, C} = R2.",
                            "Step 4: B is a superkey of R2!",
                            "Step 5: By Heath's theorem, the decomposition is strictly LOSSLESS."
                        ],
                        "Lossless join (B is superkey of R2)."
                    ),
                    create_worked_ex(
                        "Example 4: Dependency Preservation Failure in BCNF",
                        "Using Example 2: R(A, B, C) with {AB -> C, C -> B}. Decompose into BCNF: R1(C, B) and R2(C, A). Does it preserve dependencies?",
                        [
                            "Step 1: FD C -> B is preserved in R1(C, B).",
                            "Step 2: FD AB -> C spans across R1 and R2 (requires attributes A, B, C together).",
                            "Step 3: Neither sub-relation contains both A and B.",
                            "Step 4: AB -> C CANNOT be verified without joining R1 and R2.",
                            "Step 5: The BCNF decomposition does NOT preserve dependency AB -> C."
                        ],
                        "Fails dependency preservation (AB -> C lost)."
                    ),
                    create_worked_ex(
                        "Example 5: Extraneous Attribute Removal in Canonical Cover",
                        "Given FD: AB -> C, and A -> B. Minimize LHS of AB -> C.",
                        [
                            "Step 1: Can attribute B be removed from LHS of AB -> C?",
                            "Step 2: Compute closure of A without B under F: A+ = {A, B, C} (since A -> B, then AB -> C gives C!).",
                            "Step 3: Since A+ already contains C, B is EXTRANEOUS in AB -> C.",
                            "Step 4: Replace AB -> C with A -> C."
                        ],
                        "AB -> C reduces to A -> C."
                    )
                ],
                "formula_cheat_sheet": [
                    "BCNF: LHS MUST be a superkey",
                    "3NF: LHS superkey OR RHS prime attribute",
                    "Lossless: R1 cap R2 -> R1 OR R1 cap R2 -> R2",
                    "Any 2-attribute relation is in BCNF",
                    "3NF guarantees Lossless AND Dependency Preservation"
                ],
                "problem_solving_tricks": [
                    "If all attributes in a relation are prime, the relation is GUARANTEED to be in 3NF!",
                    "Check if an attribute appears ONLY on the LHS of FDs: it MUST be part of every candidate key."
                ],
                "common_gate_traps": [
                    "Checking only the primary key instead of ALL candidate keys when determining prime attributes.",
                    "Assuming BCNF decomposition always preserves dependencies (it does NOT!)."
                ]
            },
            {
                "chapter_id": "dbms_indexing",
                "title": "Indexing & B+ Trees",
                "core_concepts": """### Storage Subsystems, Indexing & B+ Trees
Database indices reduce secondary storage block transfers ($I/O$ operations) from linear scans to logarithmic logarithmic search.

#### 1. Index Classifications
- **Primary Index**: Ordered data file on primary key. Dense or Sparse.
- **Clustering Index**: Ordered data file on non-key ordered attribute. Sparse (1 entry per distinct value / block).
- **Secondary Index**: Unordered data file. MUST BE **DENSE** (an entry for every record).

#### 2. B+ Tree Formal Specification
A B+ Tree of order $p$ (maximum child pointers) has the following invariants:
- **Internal Nodes**:
  - Maximum child pointers $= p$; Maximum keys $= p - 1$.
  - Minimum child pointers $= \\lceil p / 2 \\rceil$; Minimum keys $= \\lceil p / 2 \\rceil - 1$ (except root).
  - Internal nodes hold ONLY routing keys and tree pointers; ZERO data records!
- **Leaf Nodes**:
  - All data records (or record pointers) reside **EXCLUSIVELY at the leaves**.
  - All leaves reside at the **exact same depth** (perfectly balanced tree!).
  - Linked together sequentially via bidirectional pointers for ultra-fast range queries.
  - If leaf node holds at most $p_{\\text{leaf}}$ record pointers:
    - Minimum record pointers $= \\lceil p_{\\text{leaf}} / 2 \\rceil$.

#### 3. B+ Tree Node Capacity Equations
Let $B$ be block size, $K$ be key size, $P$ be tree pointer size, and $R$ be record pointer size:
- **Internal Node Order Equation**:
  $$p \\times P + (p - 1) \\times K \\le B$$
- **Leaf Node Capacity Equation**:
  $$p_{\\text{leaf}} \\times (K + R) + P \\le B$$""",
                "professors_insight": "In GATE B+ Tree questions, students often mix up the internal node order formula with the leaf node order formula! Internal nodes store keys and tree pointers ($p P + (p - 1) K \\le B$). Leaf nodes store keys and data/record pointers, plus ONE block pointer to the next leaf node ($p_{\\text{leaf}}(K + R) + P \\le B$). Calculate $p$ and $p_{\\text{leaf}}$ separately!",
                "formal_theorems": [
                    "B+ Tree Height Invariant: All leaf nodes in a B+ tree are strictly at the identical depth h.",
                    "B+ Tree Search Complexity: Point search takes O(h * log_p B) = O(log_p N) disk block I/Os."
                ],
                "socratic_probe": {
                    "question": "Why are B+ trees preferred over B-trees in relational database indexing?",
                    "answer": "In B-trees, data pointers are stored in internal nodes as well as leaves, which significantly reduces the fan-out (order p) of internal nodes and increases tree height. In B+ trees, internal nodes store only routing keys, yielding massive fan-outs (e.g. p = 100+), keeping tree height tiny (h <= 3 for millions of records). Furthermore, leaf linked lists enable linear-time range scans without tree traversals."
                },
                "subtopics": [
                    {
                        "title": "B+ Tree Node Split and Insertion Mechanics",
                        "content": "When a leaf node with $p_{\\text{leaf}}$ entries overflows upon insertion: 1. Split into two leaves. 2. First leaf keeps $\\lceil p_{\\text{leaf}} / 2 \\rceil$ entries; second leaf gets remaining. 3. The smallest key of the right leaf is **COPIED** up into the parent. (For internal node splits, the middle key is **PUSHED** up, not copied!)."
                    },
                    {
                        "title": "Dense vs Sparse Index Trade-offs",
                        "content": "Dense index: Entry for every search key value in file. Fast lookup, large storage. Sparse index: Entry for only some values (typically one per data block). Requires data file to be physically sorted on index key; much smaller memory footprint."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "p", "meaning": "Order of internal node (max tree pointers)", "domain": "B+ Trees"},
                    {"symbol": "p_{leaf}", "meaning": "Maximum records/data pointers in leaf node", "domain": "B+ Trees"},
                    {"symbol": "h", "meaning": "Height of B+ tree", "domain": "Indexing"}
                ],
                "edge_cases": [
                    "Root node exception: Root can have as few as 2 child pointers (1 key) even if min order is higher.",
                    "Deletion underflow: If node drops below $\\lceil p/2 \\rceil - 1$ keys, it borrows from neighbor or merges."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Internal Node Order of B+ Tree",
                        "Block size B = 512 bytes. Key size K = 10 bytes. Tree pointer P = 6 bytes. Find maximum order p of an internal node.",
                        [
                            "Step 1: Internal node contains p pointers and p - 1 keys.",
                            "Step 2: Inequality: p * P + (p - 1) * K <= B.",
                            "Step 3: p * 6 + (p - 1) * 10 <= 512.",
                            "Step 4: 6p + 10p - 10 <= 512 => 16p <= 522.",
                            "Step 5: p <= 522 / 16 = 32.625.",
                            "Step 6: Since p must be an integer: Maximum order p = 32."
                        ],
                        "Max order p = 32."
                    ),
                    create_worked_ex(
                        "Example 2: Leaf Node Order of B+ Tree",
                        "Using parameters from Example 1 (B=512, K=10, P=6), let record pointer R = 8 bytes. Find maximum entries in a leaf node.",
                        [
                            "Step 1: Leaf node holds record pairs (Key, Record Pointer) and 1 pointer to next leaf.",
                            "Step 2: Inequality: p_leaf * (K + R) + P <= B.",
                            "Step 3: p_leaf * (10 + 8) + 6 <= 512.",
                            "Step 4: 18 * p_leaf + 6 <= 512 => 18 * p_leaf <= 506.",
                            "Step 5: p_leaf <= 506 / 18 = 28.11.",
                            "Step 6: Maximum leaf entries p_leaf = 28."
                        ],
                        "Max leaf entries p_leaf = 28."
                    ),
                    create_worked_ex(
                        "Example 3: Minimum Keys in Internal Node",
                        "For a B+ tree of order p = 11, what is the minimum number of keys in a non-root internal node?",
                        [
                            "Step 1: Minimum child pointers in non-root internal node = ceil(p / 2).",
                            "  ceil(11 / 2) = 6 pointers.",
                            "Step 2: Minimum keys = Minimum pointers - 1 = 6 - 1 = 5 keys.",
                            "Step 3: Minimum keys = 5."
                        ],
                        "Minimum 5 keys."
                    ),
                    create_worked_ex(
                        "Example 4: Height of B+ Tree for Record Capacity",
                        "B+ tree has leaf capacity 10 records and internal node order 10. Find minimum height to index 1000 records.",
                        [
                            "Step 1: To minimize height, maximize branching factor (order 10).",
                            "Step 2: At height 1 (root is leaf): holds at most 10 records.",
                            "Step 3: At height 2: root has 10 leaf children. Records = 10 * 10 = 100.",
                            "Step 4: At height 3: root has 10 internal nodes, each with 10 leaves = 100 leaves. Records = 100 * 10 = 1000 records!",
                            "Step 5: Minimum height = 3 (levels = 3)."
                        ],
                        "Height = 3."
                    ),
                    create_worked_ex(
                        "Example 5: Disk Block Accesses for Secondary Index Search",
                        "A B+ tree of height h = 4 indexes a secondary file on non-key attribute. How many block accesses to fetch record?",
                        [
                            "Step 1: Traverse B+ tree from root to leaf: h = 4 block accesses.",
                            "Step 2: Leaf yields record pointer.",
                            "Step 3: Since it is a secondary index (data file is unordered), fetching the actual data record requires 1 additional disk block access.",
                            "Step 4: Total block accesses = 4 + 1 = 5."
                        ],
                        "Total = 5 block accesses (4 index + 1 data)."
                    )
                ],
                "formula_cheat_sheet": [
                    "Internal node: p*P + (p-1)*K <= B",
                    "Leaf node: p_leaf*(K + R) + P <= B",
                    "Min pointers internal: ceil(p / 2)",
                    "Min keys internal: ceil(p / 2) - 1"
                ],
                "problem_solving_tricks": [
                    "Do NOT include record pointers in internal node calculations (internal nodes store only keys and tree pointers!).",
                    "Secondary index searches always require 1 additional I/O pass to read the data block."
                ],
                "common_gate_traps": [
                    "Using p P + p K <= B (must be (p - 1) keys for p pointers!).",
                    "Forgetting the leaf-to-leaf next pointer P in leaf node calculations."
                ]
            },
            {
                "chapter_id": "dbms_transactions",
                "title": "Transactions, Concurrency & Serializability",
                "core_concepts": """### Transactions, Concurrency & Conflict Serializability
A transaction is a logical unit of database processing satisfying the **ACID** properties: Atomicity, Consistency, Isolation, Durability.

#### 1. Anomalies in Uncontrolled Concurrent Execution
- **Dirty Read (Write-Read Conflict)**: $T_2$ reads uncommitted value written by $T_1$. If $T_1$ aborts, $T_2$'s read is invalid!
- **Unrepeatable Read (Read-Write Conflict)**: $T_1$ reads data item, $T_2$ modifies/deletes it, $T_1$ reads again and sees different value.
- **Lost Update (Write-Write Conflict)**: $T_1$ and $T_2$ overwrite each other's updates without reading intermediate changes.

#### 2. Conflict Serializability & Precedence Graphs
Two operations $I_i, I_j$ in a schedule are in **Conflict** if and only if:
1. They belong to different transactions ($T_i \\ne T_j$).
2. They operate on the **exact same data item** $Q$.
3. **At least one operation is a WRITE** ($W(Q)$).
- **Conflict Serializability**: A schedule $S$ is conflict serializable if it can be transformed into a serial schedule by swapping non-conflicting adjacent operations.
- **Precedence (Serialization) Graph**: Directed graph where vertices are transactions. Directed edge $T_i \\to T_j$ exists if an operation of $T_i$ precedes and conflicts with an operation of $T_j$.
- **Conflict Serializability Theorem**: **Schedule $S$ is conflict serializable if and only if its Precedence Graph has NO DIRECTED CYCLES!**
  The equivalent serial schedule order is obtained by a **Topological Sort** of the precedence graph.

#### 3. View Serializability
- Every conflict serializable schedule is view serializable:
  $$\\text{Conflict Serializable} \\subset \\text{View Serializable}$$
- Testing View Serializability is NP-Complete (uses blind writes: $W(Q)$ without prior $R(Q)$).

#### 4. Recoverability and Cascading Aborts
- **Recoverable Schedule**: If $T_j$ reads data written by $T_i$, then $T_i$ MUST commit BEFORE $T_j$ commits!
- **Cascadeless Schedule**: If $T_j$ reads data written by $T_i$, $T_i$ MUST commit BEFORE $T_j$ reads that data!
  $$\\text{Strict} \\subset \\text{Cascadeless} \\subset \\text{Recoverable}$$""",
                "professors_insight": "In GATE serializability questions, draw the Precedence Graph immediately. For every data item $X$: find pairs where at least one is a Write. If $T_1$ acts first, draw edge $T_1 \\to T_2$. If you find ANY cycle (e.g. $T_1 \\to T_2 \\to T_1$), the schedule is strictly NOT conflict serializable! Check recoverability by checking whether reading transactions commit only AFTER the writing transaction commits.",
                "formal_theorems": [
                    "Conflict Serializability Theorem: Schedule S is conflict serializable iff PrecedenceGraph(S) is a Directed Acyclic Graph (DAG).",
                    "Recoverability Invariant: If T_j reads from T_i, commit(T_i) < commit(T_j) in schedule S."
                ],
                "socratic_probe": {
                    "question": "Can a schedule with a cycle in its precedence graph ever be View Serializable?",
                    "answer": "YES! If the schedule contains 'blind writes' (transactions writing a value without reading it first), the schedule can be View Serializable even if its precedence graph contains a cycle. However, if there are no blind writes, Conflict Serializability and View Serializability are identical."
                },
                "subtopics": [
                    {
                        "title": "Two-Phase Locking (2PL) Protocol",
                        "content": "2PL mandates: 1. Growing Phase: Transaction acquires locks; cannot release any. 2. Shrinking Phase: Transaction releases locks; cannot acquire new ones. **2PL guarantees Conflict Serializability, but does NOT prevent Deadlocks!** Strict 2PL holds exclusive locks until commit (prevents cascading aborts). Rigorous 2PL holds all locks until commit."
                    },
                    {
                        "title": "Timestamp Ordering Protocol (Thomas' Write Rule)",
                        "content": "Assigns unique timestamp $TS(T_i)$ to transactions. If $T_i$ attempts $R(Q)$ but $TS(T_i) < W\\text{-timestamp}(Q)$, abort and restart. Thomas' Write Rule allows obsolete writes: if $TS(T_i) < W\\text{-timestamp}(Q)$, simply ignore the write without aborting (generates view serializable schedules!)."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "R_i(A), W_i(A)", "meaning": "Read and Write operation by transaction i on item A", "domain": "Concurrency"},
                    {"symbol": "T_i \\to T_j", "meaning": "Directed serialization edge (T_i must precede T_j)", "domain": "Precedence Graph"},
                    {"symbol": "TS(T)", "meaning": "Timestamp of transaction T", "domain": "Timestamp Ordering"}
                ],
                "edge_cases": [
                    "Blind Write: $W_i(X)$ without prior $R_i(X)$. Enables non-conflict view serializability.",
                    "Irrecoverable schedule: $T_2$ reads uncommitted value from $T_1$, then $T_2$ commits, then $T_1$ aborts. Database cannot undo committed $T_2$ (violates Atomicity/Durability!)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Testing Conflict Serializability via Precedence Graph",
                        "Schedule S: R1(A); R2(A); W1(A); R2(B); W2(B); R1(B); W1(B). Is S conflict serializable?",
                        [
                            "Step 1: Conflicting operations on A:\n  R2(A) followed by W1(A) -> Edge T2 -> T1.\n  W1(A) has no subsequent conflicting operations on A from T2.",
                            "Step 2: Conflicting operations on B:\n  R2(B) followed by W1(B) -> Edge T2 -> T1.\n  W2(B) followed by R1(B) -> Edge T2 -> T1.\n  W2(B) followed by W1(B) -> Edge T2 -> T1.",
                            "Step 3: Edges in Precedence Graph: only { T2 -> T1 }.",
                            "Step 4: The precedence graph has NO cycles! It is a DAG.",
                            "Step 5: Schedule S is CONFLICT SERIALIZABLE. Equivalent serial schedule order: T2 -> T1."
                        ],
                        "Conflict serializable with equivalent serial order T2 -> T1."
                    ),
                    create_worked_ex(
                        "Example 2: Detecting Irrecoverable Schedule",
                        "Schedule S: W1(A); R2(A); W2(B); Commit(T2); Abort(T1). Is S recoverable?",
                        [
                            "Step 1: T2 reads uncommitted value of A from T1 (dirty read).",
                            "Step 2: T2 commits BEFORE T1 commits.",
                            "Step 3: T1 subsequently aborts, meaning the write W1(A) never legally existed!",
                            "Step 4: Since T2 has already committed, the database cannot undo T2 (violates Durability).",
                            "Step 5: Schedule S is strictly IRRECOVERABLE."
                        ],
                        "Irrecoverable (T2 committed before T1)."
                    ),
                    create_worked_ex(
                        "Example 3: 2-Phase Locking (2PL) Lock Point",
                        "What is the Lock Point of a transaction in 2PL?",
                        [
                            "Step 1: A transaction in 2PL grows by acquiring locks until its final lock is acquired.",
                            "Step 2: The point in time when a transaction acquires its final lock is its Lock Point.",
                            "Step 3: The serialization order of transactions in 2PL is strictly determined by their Lock Points."
                        ],
                        "Lock Point is the instant the final lock is acquired."
                    ),
                    create_worked_ex(
                        "Example 4: Cascadeless Schedule Verification",
                        "Schedule: W1(A); Commit(T1); R2(A); Commit(T2). Is S cascadeless?",
                        [
                            "Step 1: A schedule is cascadeless if a transaction reads ONLY committed data.",
                            "Step 2: Here T2 reads A ONLY AFTER T1 has executed Commit(T1).",
                            "Step 3: T2 never reads uncommitted dirty data.",
                            "Step 4: Therefore, schedule is CASCADELESS (and automatically recoverable)."
                        ],
                        "Cascadeless."
                    ),
                    create_worked_ex(
                        "Example 5: View Serializability with Blind Writes",
                        "S: R1(A); W2(A); W1(A); W3(A). Test view serializability.",
                        [
                            "Step 1: Precedence graph: R1(A) before W2(A) => T1 -> T2. W2(A) before W1(A) => T2 -> T1. Cycle exists! Not conflict serializable.",
                            "Step 2: Check View Equivalence with serial schedule T1, T2, T3:",
                            "  Initial read of A: T1 reads A in both.",
                            "  Final write on A: T3 writes A in both.",
                            "  Write W2(A) is a blind write overwritten by W1(A).",
                            "Step 3: S is VIEW SERIALIZABLE with equivalent serial order T1, T2, T3."
                        ],
                        "View serializable (equivalent to T1, T2, T3) despite cycle."
                    )
                ],
                "formula_cheat_sheet": [
                    "Conflict serializable <=> Precedence graph is DAG",
                    "Conflict serializable subset View serializable",
                    "Strict subset Cascadeless subset Recoverable",
                    "Recoverable: Commit(writer) < Commit(reader)",
                    "Cascadeless: Commit(writer) < Read(reader)"
                ],
                "problem_solving_tricks": [
                    "To test conflict serializability, immediately build the directed graph of conflicting pairs (R-W, W-R, W-W). If acyclic, it is conflict serializable.",
                    "If a schedule has no blind writes, View Serializability is 100% equivalent to Conflict Serializability."
                ],
                "common_gate_traps": [
                    "Checking conflicting operations on DIFFERENT data items (conflicts MUST be on the SAME item!).",
                    "Believing 2PL prevents deadlocks (2PL guarantees serializability, but CAN still deadlock!)."
                ]
            }
        ]
    }

def get_networks_notes():
    return {
        "subject_id": "computer_networks",
        "subject_name": "Computer Networks",
        "code": "CN",
        "weightage": "8-10 Marks",
        "overview": "Computer Networks explores multi-tier protocol stacks: physical transmission metrics, data-link sliding windows and framing, MAC layer CSMA/CD, IPv4 CIDR routing, transport layer TCP congestion control, and application-layer protocols including the Domain Name System (DNS).",
        "textbook_sources": [
            "Andrew S. Tanenbaum & David J. Wetherall - Computer Networks (6th Ed)",
            "James F. Kurose & Keith W. Ross - Computer Networking: A Top-Down Approach (8th Ed)"
        ],
        "chapters": [
            {
                "chapter_id": "cn_layers",
                "title": "Protocol Layering & Packet Switching Metrics",
                "core_concepts": """### Network Layering Architectures & Latency Metrics
Data transmission across the Internet relies on modular protocol encapsulation.

#### 1. Layering Models: OSI vs TCP/IP
- **OSI 7-Layer Architecture**:
  1. Physical (bits, voltages, PHY)
  2. Data Link (frames, MAC, error control, CRC)
  3. Network (packets, routing, IPv4/IPv6, CIDR)
  4. Transport (segments, end-to-end reliability, TCP/UDP port multiplexing)
  5. Session (dialog control, synchronization tokens)
  6. Presentation (data formatting, encryption, ASN.1)
  7. Application (network services: DNS, HTTP, SMTP)
- **TCP/IP 4-Layer Architecture**: Application, Transport, Internet, Link.

#### 2. End-to-End Packet Switching Latency
The total latency for a packet to traverse a packet-switched link is the sum of four distinct delays:
$$T_{\\text{total}} = d_{\\text{proc}} + d_{\\text{queue}} + d_{\\text{trans}} + d_{\\text{prop}}$$
1. **Nodal Processing Delay ($d_{\\text{proc}}$)**: Header inspection, checksum verification, routing table lookup. Typically microseconds.
2. **Queuing Delay ($d_{\\text{queue}}$)**: Time packet waits in router output buffer. Governed by traffic intensity $I = \\frac{\\lambda L}{R}$. If $I \\to 1$, queuing delay explodes to infinity!
3. **Transmission Delay ($d_{\\text{trans}} = T_t$)**: Time to push packet bits onto physical wire:
   $$T_t = \\frac{L}{B} = \\frac{\\text{Packet Length in bits}}{\\text{Bandwidth / Link Rate in bps}}$$
4. **Propagation Delay ($d_{\\text{prop}} = T_p$)**: Time for a bit to travel physically across medium:
   $$T_p = \\frac{d}{v} = \\frac{\\text{Physical Distance in meters}}{\\text{Propagation Speed in medium (typically } 2 \\times 10^8 \\text{ m/s in copper/fiber)}}$$

#### 3. Bandwidth-Delay Product (BDP)
$$\\text{BDP} = \\text{Bandwidth } (B) \\times T_p$$
Represents the 'volume of the pipe': the maximum number of unacknowledged bits in flight needed to fully saturate the transmission link.""",
                "professors_insight": "In delay calculation problems, students routinely confuse Transmission Delay with Propagation Delay. Transmission delay ($L/B$) depends ONLY on packet size and link bandwidth (how fast the network interface card can push bits onto the wire). Propagation delay ($d/v$) depends ONLY on physical distance and physical light speed in the medium (how fast bits travel over the wire). If distance doubles, $T_p$ doubles, but $T_t$ is completely unchanged!",
                "formal_theorems": [
                    "Pipelined Packet Switching Theorem: A message of M bits divided into p packets over k identical hops takes (k + p - 1) * T_t total time.",
                    "Little's Law in Queuing: Mean queue length N = lambda * W (arrival rate times average wait time)."
                ],
                "socratic_probe": {
                    "question": "If a link has infinite bandwidth, does packet delivery time become zero?",
                    "answer": "NO! While infinite bandwidth reduces Transmission Delay L/B to zero, Propagation Delay d/v is bounded by the speed of light. Transmitting across 10,000 km of optical fiber will still take at least 50 ms regardless of bandwidth."
                },
                "subtopics": [
                    {
                        "title": "Store-and-Forward Pipelined Packet Switching",
                        "content": "Routers must receive an entire packet before transmitting the first bit onto the outbound link (Store-and-Forward). For a message partitioned into $n$ packets over a path of $h$ hops (each with transmission time $T_t$), the first packet takes $h \\times T_t$ to reach the destination; each remaining packet arrives $T_t$ time later: $\\text{Total Time} = (h + n - 1) T_t$."
                    },
                    {
                        "title": "Statistical Multiplexing vs TDM/FDM",
                        "content": "Circuit switching uses TDM (time slots) or FDM (frequency bands), reserving fixed capacity and causing link underutilization when users are idle. Packet switching uses statistical multiplexing: resources are allocated on demand, supporting vastly more concurrent active users for bursty Internet traffic."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "T_t", "meaning": "Transmission delay = L / B", "domain": "Time (ms)"},
                    {"symbol": "T_p", "meaning": "Propagation delay = d / v", "domain": "Time (ms)"},
                    {"symbol": "BDP", "meaning": "Bandwidth-Delay Product = Bandwidth * T_p", "domain": "Bits"}
                ],
                "edge_cases": [
                    "Bit vs Byte conversion: Bandwidth is ALWAYS given in bits/second (bps, Mbps); packet size is typically given in Bytes (B). Must multiply bytes by 8!",
                    "Cut-Through Switching: Some enterprise switches begin forwarding as soon as the 6-byte destination MAC address is read, bypassing full store-and-forward delay."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: End-to-End Link Delay Calculation",
                        "Packet size L = 1500 bytes. Bandwidth B = 100 Mbps. Distance d = 10,000 km. Speed v = 2 * 10^8 m/s. Compute T_t, T_p, and total latency.",
                        [
                            "Step 1: Convert L to bits: L = 1500 * 8 = 12,000 bits.",
                            "Step 2: Transmission delay T_t = 12,000 / (100 * 10^6 bps) = 1.2 * 10^{-4} s = 0.12 ms.",
                            "Step 3: Propagation delay T_p = (10,000 * 10^3 m) / (2 * 10^8 m/s) = 10^7 / (2 * 10^8) = 0.05 s = 50 ms.",
                            "Step 4: Total delay = T_t + T_p = 0.12 + 50 = 50.12 ms."
                        ],
                        "T_t = 0.12 ms, T_p = 50 ms, Total = 50.12 ms."
                    ),
                    create_worked_ex(
                        "Example 2: Bandwidth-Delay Product Sizing",
                        "Link has bandwidth 10 Gbps and round-trip propagation time 40 ms. Find Bandwidth-Delay Product in MegaBytes.",
                        [
                            "Step 1: One-way T_p = RTT / 2 = 20 ms = 0.020 s.",
                            "Step 2: BDP in bits = Bandwidth * T_p = (10 * 10^9 bps) * 0.020 s = 2 * 10^8 bits.",
                            "Step 3: Convert to bytes: (2 * 10^8) / 8 = 25 * 10^6 bytes = 25 MB.",
                            "Step 4: The sender window must be at least 25 MB to avoid stalling."
                        ],
                        "BDP = 25 MB."
                    ),
                    create_worked_ex(
                        "Example 3: Pipelined Message Packetization",
                        "Message of size M = 1 MB broken into packets of size P = 1 KB (including 40 bytes header). Link speed = 10 Mbps. Number of hops = 4. Total transmission time.",
                        [
                            "Step 1: Payload per packet = 1024 - 40 = 984 bytes.",
                            "Step 2: Packets n = ceil(10^6 / 984) = 1017 packets.",
                            "Step 3: Packet transmission time T_t = (1024 * 8) / 10^7 = 8192 / 10^7 = 0.8192 ms.",
                            "Step 4: Total time = (hops + n - 1) * T_t = (4 + 1017 - 1) * 0.8192 ms = 1020 * 0.8192 ms = 835.58 ms."
                        ],
                        "Total time approx 835.6 ms."
                    ),
                    create_worked_ex(
                        "Example 4: Traffic Intensity and Queuing Delay",
                        "Packets of length 1000 bits arrive at rate lambda = 800 packets/sec. Link bandwidth is 1 Mbps. Compute traffic intensity.",
                        [
                            "Step 1: Traffic intensity I = (lambda * L) / R.",
                            "Step 2: lambda * L = 800 * 1000 = 800,000 bps.",
                            "Step 3: R = 1,000,000 bps.",
                            "Step 4: I = 800,000 / 1,000,000 = 0.80.",
                            "Step 5: Since I < 1, queue remains stable."
                        ],
                        "Traffic intensity I = 0.80."
                    ),
                    create_worked_ex(
                        "Example 5: Impact of Doubling Packet Size",
                        "If packet size is doubled, how do T_t and T_p change?",
                        [
                            "Step 1: T_t = L / B. Since L doubles, Transmission Delay DOUBLES.",
                            "Step 2: T_p = d / v. Neither distance nor wave speed changes. Propagation Delay is UNCHANGED."
                        ],
                        "T_t doubles; T_p remains unchanged."
                    )
                ],
                "formula_cheat_sheet": [
                    "T_trans = L / B",
                    "T_prop = d / v",
                    "BDP = B * T_p",
                    "Pipelined store-and-forward: (hops + packets - 1) * T_t"
                ],
                "problem_solving_tricks": [
                    "Multiply bytes by 8 before dividing by bits per second.",
                    "Light speed in fiber/copper is 2 * 10^8 m/s (two-thirds the speed of light in vacuum)."
                ],
                "common_gate_traps": [
                    "Confusing Mbps (10^6 bits/sec) with MBps (10^6 bytes/sec).",
                    "Assuming propagation delay depends on packet length (it depends ONLY on distance and medium speed!)."
                ]
            },
            {
                "chapter_id": "cn_datalink",
                "title": "Data Link Protocols, Framing & Sliding Windows",
                "core_concepts": """### Data Link Layer, Error Detection & Sliding Window Flow Control
The Data Link layer transforms an unreliable physical bit stream into a reliable point-to-point frame channel.

#### 1. Framing & Bit Stuffing
- **Bit-Oriented Framing (HDLC)**: Delimiter flag is `01111110` (`0x7E`).
  - **Bit Stuffing**: To prevent data from accidentally mimicking the flag, the sender automatically inserts a `0` after any sequence of five consecutive `1`s. The receiver strips the stuffed `0`.

#### 2. Error Detection: CRC (Cyclic Redundancy Check)
- Sender and receiver agree on a generator polynomial $G(x)$ of degree $r$ ($r + 1$ bits).
- Append $r$ zeros to data bit stream $D$. Perform modulo-2 division (XOR) by $G(x)$.
- The $r$-bit remainder $R$ is appended to $D$ to form transmitted codeword $T = D \\cdot 2^r \\oplus R$.
- **Error Detection Guarantees**:
  1. Detects all single-bit errors if $G(x)$ has at least two terms.
  2. Detects all double-bit errors if $G(x)$ does not divide $x^k + 1$.
  3. Detects all odd-number of errors if $(x + 1)$ is a factor of $G(x)$.
  4. Detects all burst errors of length $\\le r$.

#### 3. Sliding Window Protocols: Efficiency & Sequence Numbers
Let $a = \\frac{T_p}{T_t} = \\frac{\\text{Propagation Delay}}{\\text{Transmission Delay}}$.
- **Stop-and-Wait**:
  - Window: $W_S = 1, W_R = 1$. Minimum sequence numbers $= 2$ (1 bit).
  - Efficiency: $\\eta = \\frac{1}{1 + 2a}$. Throughput $= \\eta \\times B$.
- **Go-Back-N (GBN)**:
  - Sender Window: $W_S = 2^k - 1$; Receiver Window: $W_R = 1$. Minimum sequence bits $= k$.
  - Uses Cumulative Acknowledgments. Out-of-order frames are discarded.
  - Efficiency: $\\eta = \\min\\left(1, \\; \\frac{W_S}{1 + 2a}\\right)$.
- **Selective Repeat (SR)**:
  - Sender Window: $W_S = 2^{k-1}$; Receiver Window: $W_R = 2^{k-1}$.
  - Invariant: $W_S + W_R \\le 2^k$.
  - Uses Individual / Selective Acknowledgments. Receiver buffers out-of-order frames.
  - Efficiency: $\\eta = \\min\\left(1, \\; \\frac{W_S}{1 + 2a}\\right)$.""",
                "professors_insight": "In Selective Repeat questions: Why must $W_S + W_R \\le 2^k$? Because if $W_S + W_R > 2^k$, a scenario arises where ALL ACKs sent by the receiver are lost in transit. The sender times out and retransmits window 1. The receiver (having already advanced its window) accepts the retransmitted frames as NEW frames, causing undetected duplicate packet corruption!",
                "formal_theorems": [
                    "Sliding Window Wrap-Around Theorem: To avoid duplicate acceptance under ACK loss, sender and receiver windows must satisfy W_S + W_R <= 2^k.",
                    "CRC Divisibility Theorem: An error pattern E(x) is detected by CRC generator G(x) iff G(x) does not divide E(x) in GF(2)."
                ],
                "socratic_probe": {
                    "question": "If Go-Back-N achieves 100% efficiency with window W_S = 1 + 2a, why do we need Selective Repeat?",
                    "answer": "In high-loss environments (or high BDP satellite links), a single dropped packet in GBN forces the sender to retransmit the ENTIRE window of W_S frames, wasting vast bandwidth. Selective Repeat retransmits ONLY the single dropped frame, maintaining high throughput under packet loss."
                },
                "subtopics": [
                    {
                        "title": "Bit Stuffing Output Decoding",
                        "content": "When scanning stuffed input at receiver: whenever five consecutive `1`s are encountered: 1. If next bit is `0`, it is a stuffed bit (discard it!). 2. If next bits are `10`, it is the end-of-frame flag `01111110`. 3. If next bits are `11`, it is a transmission error."
                    },
                    {
                        "title": "Optimal Window Sizing for 100% Utilization",
                        "content": "To achieve $\\eta = 100\\%$ in pipelined protocols: $W_S \\ge 1 + 2a$. Sequence number field bits $k = \\lceil \\log_2(1 + 2a + 1) \\rceil = \\lceil \\log_2(2 + 2a) \\rceil$ for GBN."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "a", "meaning": "T_p / T_t ratio", "domain": "Sliding Window"},
                    {"symbol": "\\eta", "meaning": "Channel efficiency / utilization", "domain": "[0, 1]"},
                    {"symbol": "W_S, W_R", "meaning": "Sender and receiver window sizes", "domain": "\\mathbb{N}"}
                ],
                "edge_cases": [
                    "Stop-and-Wait with ACK transmission delay: Efficiency becomes $\\eta = \\frac{T_t}{T_t + 2 T_p + T_{\\text{ack}}}$.",
                    "GBN Sequence Number Wrap-around: Max $W_S = 2^k - 1$. If $W_S = 2^k$, sender cannot distinguish ACK for old vs new window."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Stop-and-Wait Link Efficiency",
                        "Packet size = 1000 bytes. Bandwidth = 1 Mbps. T_p = 20 ms. Find efficiency and throughput.",
                        [
                            "Step 1: T_t = (1000 * 8) / 10^6 = 8 * 10^{-3} s = 8 ms.",
                            "Step 2: a = T_p / T_t = 20 ms / 8 ms = 2.5.",
                            "Step 3: Efficiency eta = 1 / (1 + 2a) = 1 / (1 + 2(2.5)) = 1 / 6 = 16.67%.",
                            "Step 4: Throughput = eta * Bandwidth = 0.1667 * 1 Mbps = 166.7 kbps."
                        ],
                        "Efficiency = 16.67%, Throughput = 166.7 kbps."
                    ),
                    create_worked_ex(
                        "Example 2: Minimum Sequence Bits in Go-Back-N",
                        "In a network with a = 10, find minimum sequence number bits for 100% efficiency in GBN.",
                        [
                            "Step 1: Optimal window size W_S = 1 + 2a = 1 + 2(10) = 21 frames.",
                            "Step 2: In GBN: W_S <= 2^k - 1.",
                            "Step 3: 2^k - 1 >= 21 => 2^k >= 22.",
                            "Step 4: k = ceil(log2 22) = 5 bits."
                        ],
                        "Minimum 5 bits."
                    ),
                    create_worked_ex(
                        "Example 3: Minimum Sequence Bits in Selective Repeat",
                        "For optimal utilization with a = 10 in Selective Repeat, find sequence number bits k.",
                        [
                            "Step 1: Optimal window W_S = 1 + 2a = 21.",
                            "Step 2: In SR: W_S <= 2^{k-1}.",
                            "Step 3: 2^{k-1} >= 21 => k - 1 >= ceil(log2 21) = 5 => k >= 6 bits.",
                            "Step 4: Selective Repeat requires 6 bits."
                        ],
                        "Minimum 6 bits."
                    ),
                    create_worked_ex(
                        "Example 4: Bit Stuffing Output Bit Stream",
                        "Data stream: 011111101111110. Perform bit stuffing.",
                        [
                            "Step 1: Scan 0 1 1 1 1 1: five 1s encountered -> stuff '0' -> 0111110.",
                            "Step 2: Next is '10' -> 011111010.",
                            "Step 3: Scan next: 1 1 1 1 1: five 1s encountered -> stuff '0' -> 011111010111110.",
                            "Step 4: Next is '10' -> 01111101011111010."
                        ],
                        "01111101011111010."
                    ),
                    create_worked_ex(
                        "Example 5: CRC Remainder Calculation",
                        "Data: 1101011011. Generator G(x) = x^4 + x + 1 (10011). Compute CRC remainder.",
                        [
                            "Step 1: Degree of G(x) is r = 4. Append 4 zeros to data: 1101011011 0000.",
                            "Step 2: Divide by 10011 using XOR modulo-2 division.",
                            "Step 3: Quotient steps cancel leading 1s.",
                            "Step 4: Final 4-bit remainder = 1110.",
                            "Step 5: Transmitted codeword = 1101011011 1110."
                        ],
                        "CRC remainder = 1110."
                    )
                ],
                "formula_cheat_sheet": [
                    "Stop-and-Wait: eta = 1 / (1 + 2a)",
                    "GBN max window: 2^k - 1",
                    "SR max window: 2^{k-1}",
                    "SR window invariant: W_S + W_R <= 2^k"
                ],
                "problem_solving_tricks": [
                    "Always calculate a = T_p / T_t first; all sliding window formulas depend directly on a.",
                    "If W_S >= 1 + 2a, the efficiency is 100% (1.0)."
                ],
                "common_gate_traps": [
                    "Forgetting that GBN uses 2^k - 1 while SR uses 2^{k-1} for max sender window.",
                    "Failing to convert T_t and T_p to the same time units before computing ratio a."
                ]
            },
            {
                "chapter_id": "cn_mac",
                "title": "MAC Layer, CSMA/CD & Collision Handling",
                "core_concepts": """### Media Access Control (MAC), CSMA/CD & Ethernet
Multiple Access Protocols coordinate shared broadcast channels (Ethernet, Wi-Fi) to resolve collisions.

#### 1. CSMA/CD (Carrier Sense Multiple Access with Collision Detection)
- **Carrier Sense**: Listen before transmit.
- **Collision Detection**: Listen while transmitting. If collision detected, abort and broadcast **32-bit Jamming Signal**.
- **Minimum Frame Size Condition**:
  To guarantee that a sender detects a collision before finishing transmission of its frame:
  $$T_t \\ge 2 T_p \\implies \\frac{L_{\\text{min}}}{B} \\ge 2 T_p \\implies L_{\\text{min}} = 2 \\times T_p \\times B = 2 \\times \\frac{d}{v} \\times B$$
  The factor of $2$ accounts for the worst-case round-trip propagation time to the furthest collision point and back!
- **Binary Exponential Backoff Algorithm**:
  After $k$-th collision, wait random $r \\in [0, 2^k - 1]$ slot times ($2 T_p$).
  - Max backoff range capped at $k = 10$ ($r \\in [0, 1023]$).
  - Maximum collision attempts $= 16$; aborts connection on 16th collision.

#### 2. ALOHA Protocols & Throughput
- **Pure ALOHA**: Transmit immediately whenever data is ready.
  - Vulnerable Period $= 2 T_t$.
  - Maximum Throughput: $S_{\\text{max}} = \\frac{1}{2e} \\approx 18.4\\%$ (at traffic $G = 0.5$).
- **Slotted ALOHA**: Time divided into discrete slots of length $T_t$. Transmit only at slot boundary.
  - Vulnerable Period $= T_t$.
  - Maximum Throughput: $S_{\\text{max}} = \\frac{1}{e} \\approx 36.8\\%$ (at traffic $G = 1.0$).""",
                "professors_insight": "In CSMA/CD minimum frame size problems: What happens if network bandwidth is upgraded from 10 Mbps to 1 Gbps (100x speedup)? By $L_{\\text{min}} = 2 (d/v) B$, either minimum frame size must increase by 100x (64 bytes to 6400 bytes!), OR maximum network cable length $d$ must shrink by 100x (2500 m to 25 m). This is why Gigabit Ethernet introduced Carrier Extension to pad frames without shrinking cable length.",
                "formal_theorems": [
                    "CSMA/CD Collision Detection Condition: T_trans >= 2 * T_prop (L_min = 2 * T_p * B).",
                    "Slotted ALOHA Poisson Throughput: S = G * e^{-G} (Max at G=1, S = 1/e approx 0.368)."
                ],
                "socratic_probe": {
                    "question": "Why does Wi-Fi (802.11) use CSMA/CA (Collision Avoidance) rather than CSMA/CD?",
                    "answer": "In wireless communications, a transmitting antenna radiates immense power that overwhelms any faint incoming signal from a colliding distant transmitter (near-far problem). A wireless radio cannot detect collisions while transmitting. Hence, Wi-Fi avoids collisions beforehand using CSMA/CA with RTS/CTS virtual carrier sensing."
                },
                "subtopics": [
                    {
                        "title": "Ethernet Frame Structure (IEEE 802.3)",
                        "content": "Preamble (7 bytes) + SFD (1 byte) + Dest MAC (6 bytes) + Src MAC (6 bytes) + Length/Type (2 bytes) + Payload (46 to 1500 bytes) + CRC Checksum (4 bytes). Minimum frame size is $6 + 6 + 2 + 46 + 4 = 64$ bytes."
                    },
                    {
                        "title": "Hubs vs Switches vs Routers",
                        "content": "Hub: Physical layer repeater (1 collision domain, 1 broadcast domain). Switch: Data Link layer bridge (each port is an independent collision domain; 1 broadcast domain). Router: Network layer (isolates both collision domains AND broadcast domains)."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "L_{min}", "meaning": "Minimum frame size in CSMA/CD", "domain": "Bits / Bytes"},
                    {"symbol": "2 T_p", "meaning": "Round-trip collision detection slot time", "domain": "Time (ms)"},
                    {"symbol": "G", "meaning": "Offered channel traffic in ALOHA", "domain": "Traffic Theory"}
                ],
                "edge_cases": [
                    "CSMA/CD on wireless: Physically impossible due to dynamic range limitations.",
                    "Minimum Ethernet payload: If data is less than 46 bytes, it MUST be padded with zeros to reach the 64-byte minimum frame size."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Minimum Frame Size in 1 Gbps Ethernet",
                        "Cable length d = 1 km, speed v = 2 * 10^8 m/s. Bandwidth B = 1 Gbps. Find minimum frame size in bytes.",
                        [
                            "Step 1: Compute T_p = d / v = 1000 / (2 * 10^8) = 5 microseconds.",
                            "Step 2: Round-trip slot time = 2 * T_p = 10 microseconds = 10^{-5} s.",
                            "Step 3: Minimum frame size L_min = 2 * T_p * B = 10^{-5} * 10^9 bps = 10,000 bits.",
                            "Step 4: Convert to bytes: 10,000 / 8 = 1250 bytes."
                        ],
                        "L_min = 1250 bytes."
                    ),
                    create_worked_ex(
                        "Example 2: Maximum Cable Length in Traditional Ethernet",
                        "Traditional Ethernet: B = 10 Mbps, L_min = 64 bytes (512 bits), v = 2 * 10^8 m/s. Find maximum allowable cable distance.",
                        [
                            "Step 1: Formula: L_min = 2 * (d / v) * B.",
                            "Step 2: 512 = 2 * (d / (2 * 10^8)) * 10^7.",
                            "Step 3: 512 = d * 10^{-1} => d = 5120 meters = 5.12 km."
                        ],
                        "Max distance = 5.12 km."
                    ),
                    create_worked_ex(
                        "Example 3: Exponential Backoff Collision Probability",
                        "Two stations collide twice. What is the probability they collide on their third attempt?",
                        [
                            "Step 1: After 2 collisions, backoff range = [0, 2^2 - 1] = [0, 3] (4 slot choices: 0, 1, 2, 3).",
                            "Step 2: Station A chooses r_A from {0, 1, 2, 3}; Station B chooses r_B from {0, 1, 2, 3}.",
                            "Step 3: Total combinations = 4 * 4 = 16.",
                            "Step 4: Collision occurs if r_A == r_B (4 outcomes: (0,0), (1,1), (2,2), (3,3)).",
                            "Step 5: Probability = 4 / 16 = 1/4 = 25%."
                        ],
                        "P(collision) = 25%."
                    ),
                    create_worked_ex(
                        "Example 4: Slotted ALOHA Maximum Throughput",
                        "A Slotted ALOHA channel has 56 kbps bandwidth. What is maximum throughput?",
                        [
                            "Step 1: Maximum efficiency of Slotted ALOHA = 1 / e approx 0.368.",
                            "Step 2: Max throughput = 0.368 * 56 kbps = 20.6 kbps."
                        ],
                        "Throughput = 20.6 kbps."
                    ),
                    create_worked_ex(
                        "Example 5: Collision Domains in Network Topology",
                        "A network has 3 switches and 1 router. Each switch has 8 connected PCs. How many collision domains and broadcast domains?",
                        [
                            "Step 1: Each switch port isolates a collision domain: 3 * 8 = 24 PC links.",
                            "Step 2: Switch-to-switch and switch-to-router links add further collision domains.",
                            "Step 3: Router isolates broadcast domains: Exactly 1 broadcast domain per router interface."
                        ],
                        "Switches isolate collision domains; routers isolate broadcast domains."
                    )
                ],
                "formula_cheat_sheet": [
                    "L_min = 2 * T_p * B",
                    "Slotted ALOHA max S = 1/e = 36.8%",
                    "Pure ALOHA max S = 1/(2e) = 18.4%",
                    "Backoff range: [0, 2^k - 1]"
                ],
                "problem_solving_tricks": [
                    "Always multiply T_p by 2 in CSMA/CD minimum frame size calculations (signal must travel there and back!).",
                    "Switches divide collision domains; routers divide broadcast domains."
                ],
                "common_gate_traps": [
                    "Forgetting factor of 2 in L_min = 2 * T_p * B.",
                    "Confusing bit rate with byte rate when checking minimum Ethernet 64-byte frame size."
                ]
            },
            {
                "chapter_id": "cn_routing",
                "title": "Network Routing: Distance Vector & Link State",
                "core_concepts": """### Network Layer Routing: Distance Vector vs Link State
Routing algorithms determine the optimal path for packets from source to destination across autonomous networks.

#### 1. Distance Vector Routing (Bellman-Ford)
- Decentralized, asynchronous, iterative algorithm.
- Each router maintains a vector of shortest distances to all destinations, sharing its vector **only with directly connected neighbors**:
  $$D_x(y) = \\min_{v} \\left\\{ c(x, v) + D_v(y) \\right\\}$$
- **Count-to-Infinity Problem**: Good news travels fast; bad news travels agonizingly slow!
  - When a link fails, neighbors form a routing loop, incrementally counting up to infinity ($16$ in RIP).
  - Mitigated by **Split Horizon** (do not advertise route back to neighbor used to reach destination) and **Poison Reverse** (advertise distance as $\\infty$ back to route source).

#### 2. Link State Routing (Dijkstra)
- Global topology knowledge.
- Each node creates a **Link State Packet (LSP)** listing direct neighbors and costs, and **floods** the LSP throughout the entire network via reliable flooding.
- Every node reconstructs the IDENTICAL global network graph and runs **Dijkstra's Algorithm** locally to compute its shortest path tree.
- Protocol: OSPF (Open Shortest Path First). Immune to Count-to-Infinity!

#### 3. Inter-Domain Routing: BGP (Border Gateway Protocol)
- BGP-4 is a **Path-Vector** protocol used between Autonomous Systems (AS).
- Advertisements include the entire sequence of Autonomous Systems: `AS-Path = [AS100, AS200, AS300]`.
- **Loop Prevention**: If a border router sees its OWN AS number in the `AS-Path`, it instantly rejects the advertisement in $O(1)$ time!""",
                "professors_insight": "In GATE routing protocol comparisons: Memorize that RIP uses Distance Vector (hop count metric, max 15 hops, 16 is infinity, UDP port 520). OSPF uses Link State (cost metric based on bandwidth, Dijkstra shortest path, IP protocol 89). BGP uses Path Vector (policy metric, AS-Path attribute, TCP port 179).",
                "formal_theorems": [
                    "Bellman-Ford Optimality Equation: D_x(y) = min_v (c(x, v) + D_v(y)).",
                    "BGP Loop Freedom Theorem: Inspecting the AS-Path sequence guarantees O(1) detection and prevention of routing loops across autonomous domains."
                ],
                "socratic_probe": {
                    "question": "Can Split Horizon with Poison Reverse completely eliminate the Count-to-Infinity problem in all network topologies?",
                    "answer": "NO! Split Horizon with Poison Reverse completely eliminates 2-node routing loops. However, in networks with loops involving 3 or more nodes (e.g. triangle loops), Count-to-Infinity can still occur because the poison reverse signal is not propagated across the full multi-node cycle."
                },
                "subtopics": [
                    {
                        "title": "Hierarchical Routing in OSPF",
                        "content": "OSPF partitions an Autonomous System into Areas to limit LSP flooding overhead. Area 0 (Backbone Area) connects all non-backbone areas via Area Border Routers (ABR). Intra-area routing is contained locally, scaling to millions of nodes."
                    },
                    {
                        "title": "Distance Vector Table Convergence Trace",
                        "content": "Given a network graph, trace the Bellman-Ford step matrix until no entries change. Number of iterations to converge equals the diameter of the network."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "D_x(y)", "meaning": "Shortest distance from node x to destination y", "domain": "Distance Vector"},
                    {"symbol": "LSP", "meaning": "Link State Packet flooded across network", "domain": "OSPF"},
                    {"symbol": "AS-Path", "meaning": "Path vector attribute listing AS numbers", "domain": "BGP"}
                ],
                "edge_cases": [
                    "RIP infinity definition: In RIP, 16 is defined as unreachable infinity to cap Count-to-Infinity iterations.",
                    "OSPF Flooding: Handled with sequence numbers and age fields to prevent old LSPs from circulating."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Bellman-Ford Distance Vector Update",
                        "Router A has direct links to B (cost 2) and C (cost 5). Neighbor vectors: D_B = {D: 4}, D_C = {D: 1}. Find A's shortest distance to D.",
                        [
                            "Step 1: Via B: c(A, B) + D_B(D) = 2 + 4 = 6.",
                            "Step 2: Via C: c(A, C) + D_C(D) = 5 + 1 = 6.",
                            "Step 3: Minimum distance to D = min(6, 6) = 6."
                        ],
                        "Distance = 6."
                    ),
                    create_worked_ex(
                        "Example 2: Poison Reverse Advertising Rule",
                        "Router B routes to destination D via router C with cost 5. What cost does B advertise to C for destination D?",
                        [
                            "Step 1: Poison Reverse rule: If B routes through C to reach D, B tells C that its distance to D is INFINITY.",
                            "Step 2: Prevents C from routing through B if C's direct link to D fails."
                        ],
                        "Advertises INFINITY (16 in RIP)."
                    ),
                    create_worked_ex(
                        "Example 3: BGP Loop Detection via AS-Path",
                        "AS 200 receives BGP update with AS-Path: [100, 200, 300, 400]. Does it accept the route?",
                        [
                            "Step 1: AS 200 inspects the AS-Path attribute.",
                            "Step 2: Its own AS number (200) appears in the path!",
                            "Step 3: Accepting this update would create an inter-domain routing loop.",
                            "Step 4: The route is IMMEDIATELY REJECTED."
                        ],
                        "Rejected (contains own AS number)."
                    ),
                    create_worked_ex(
                        "Example 4: Dijkstra Tree Complexity in OSPF",
                        "Network has 100 routers and 500 links running OSPF. Find local shortest path calculation complexity using min-heap.",
                        [
                            "Step 1: Dijkstra complexity with min-heap = O((V + E) log V).",
                            "Step 2: V = 100, E = 500.",
                            "Step 3: O((100 + 500) log 100) = O(600 * 6.64) approx 4000 operations."
                        ],
                        "O((V + E) log V)."
                    ),
                    create_worked_ex(
                        "Example 5: Protocol Port and Layer Identification",
                        "Match protocols with transport layers: RIP, OSPF, BGP.",
                        [
                            "Step 1: RIP runs over UDP port 520.",
                            "Step 2: OSPF runs directly over IP (protocol number 89).",
                            "Step 3: BGP runs over TCP port 179."
                        ],
                        "RIP: UDP 520; OSPF: IP 89; BGP: TCP 179."
                    )
                ],
                "formula_cheat_sheet": [
                    "Bellman-Ford: D_x(y) = min_v(c(x, v) + D_v(y))",
                    "RIP: Distance Vector, UDP 520, max 15 hops",
                    "OSPF: Link State, IP 89, Dijkstra",
                    "BGP: Path Vector, TCP 179, AS-Path"
                ],
                "problem_solving_tricks": [
                    "BGP uses TCP because reliable, stateful connection is mandatory across wide area domains.",
                    "Split horizon prevents a router from advertising a route back on the interface from which it was learned."
                ],
                "common_gate_traps": [
                    "Assuming OSPF runs on top of TCP/UDP (OSPF runs directly over raw IP!).",
                    "Thinking Split Horizon prevents ALL count-to-infinity loops (only eliminates 2-node loops!)."
                ]
            },
            {
                "chapter_id": "cn_ipv4",
                "title": "IPv4 Addressing, Subnetting & CIDR",
                "core_concepts": """### IPv4 Addressing, Classless Inter-Domain Routing (CIDR) & NAT
IPv4 uses 32-bit hierarchical addresses structured into Network ID and Host ID.

#### 1. CIDR (Classless Inter-Domain Routing)
- Replaces legacy Class A, B, C architectures with prefix notation `/n`:
  - Network bits $= n$; Host bits $= 32 - n$.
  - Subnet Mask: $n$ consecutive 1s followed by $32 - n$ zeros.
  - Total IP addresses $= 2^{32 - n}$.
  - **Usable Host Addresses**:
    $$\\text{Usable Hosts} = 2^{32 - n} - 2$$
    (Subtract 2: Network Address [all host bits 0] and Directed Broadcast Address [all host bits 1]!).

#### 2. Longest Prefix Match Routing
When an IP router receives a packet with destination IP $D$:
1. For every routing table entry `(Prefix/n, NextHop)`:
   $$\\text{If } (D \\; \\& \\; \\text{SubnetMask}_n) == \\text{Prefix}$$
2. If multiple entries match, the router forwards to the interface with the **LONGEST PREFIX LENGTH** (largest $n$, representing the most specific subnetwork!).

#### 3. IPv4 Header Fields & Fragmentation
- **Header Length (IHL)**: 4 bits, specified in units of **4-byte words** (min 5 words $= 20$ bytes, max 15 words $= 60$ bytes).
- **Time-to-Live (TTL)**: Decremented by 1 at every router hop; packet discarded with ICMP Time Exceeded when TTL reaches 0 (prevents infinite routing loops).
- **Fragmentation**:
  - `Identification`: Identifies datagram fragments.
  - `Flags`: DF (Don't Fragment), MF (More Fragments: 1 if intermediate fragment, 0 if last fragment).
  - **Fragment Offset**: 13 bits, specified in units of **8-byte blocks**!
    $$\\text{Offset} = \\frac{\\text{Payload Bytes Transmitted Prior to this Fragment}}{8}$$
    Non-terminal fragments MUST have payloads that are multiples of 8 bytes!""",
                "professors_insight": "In IPv4 Fragmentation questions, the universal trap is: Fragment Offset is measured in units of EIGHT (8) bytes, while Header Length (IHL) is measured in units of FOUR (4) bytes! If an MTU is 1500 bytes with 20 bytes IP header, max payload is 1480 bytes (which is divisible by 8: $1480 / 8 = 185$). Offset of fragment 2 is 185!",
                "formal_theorems": [
                    "Longest Prefix Match Invariant: A router always selects the most specific routing entry (highest prefix length n) matching destination IP.",
                    "IPv4 Fragmentation Offset Theorem: Offset = (Prior payload bytes) / 8, where each non-last fragment payload must be a multiple of 8 bytes."
                ],
                "socratic_probe": {
                    "question": "Why is the Fragment Offset specified in 8-byte units rather than 1-byte units?",
                    "answer": "The Fragment Offset field in the IPv4 header is only 13 bits wide. 13 bits can represent at most 2^{13} = 8192 values. Since the maximum IPv4 datagram size is 65,535 bytes (16-bit Total Length), 1-byte units could not address offsets beyond 8192! Scaling by 8 bytes allows 13 bits to address 8192 * 8 = 65,536 bytes, covering the entire datagram range."
                },
                "subtopics": [
                    {
                        "title": "Subnetting and Supernetting (Route Aggregation)",
                        "content": "Subnetting borrows bits from Host ID to create internal subnets. Supernetting (CIDR aggregation) combines multiple contiguous power-of-2 subnet prefixes into a single smaller prefix (e.g. four `/24` subnets aggregate into a single `/22` route), shrinking global routing tables."
                    },
                    {
                        "title": "NAT (Network Address Translation) and Private IP Ranges",
                        "content": "RFC 1918 Private Ranges: 1. `10.0.0.0/8`. 2. `172.16.0.0/12` (up to `172.31.255.255`). 3. `192.168.0.0/16`. NAT routers map internal private IP:port tuples to external public IP:port tuples using translation tables."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "/n", "meaning": "CIDR prefix length (network bits)", "domain": "IPv4"},
                    {"symbol": "MF", "meaning": "More Fragments flag (1 = more, 0 = last)", "domain": "IPv4 Header"},
                    {"symbol": "IHL", "meaning": "Internet Header Length in 4-byte units", "domain": "IPv4 Header"}
                ],
                "edge_cases": [
                    "Usable hosts in /31 and /32: /31 (point-to-point links RFC 3021) has 2 usable IPs without broadcast; /32 represents a single host route.",
                    "DF bit set with MTU exceeded: Router drops datagram and returns ICMP 'Fragmentation Needed and DF Set' (basis of Path MTU Discovery)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Longest Prefix Match Routing Decision",
                        "Routing table:\n  1. 128.96.39.0/24 -> Interface 0\n  2. 128.96.39.128/25 -> Interface 1\n  3. 128.96.40.0/25 -> Interface 2\n  4. default -> Interface 3\nPacket arrives with destination 128.96.39.140. Which interface?",
                        [
                            "Step 1: Check entry 1 (/24): 128.96.39.140 & 255.255.255.0 = 128.96.39.0 (MATCH!).",
                            "Step 2: Check entry 2 (/25): 140 in binary = 10001100. Subnet mask /25 has 128 in last octet.\n  140 & 128 = 128. Result = 128.96.39.128 (MATCH!).",
                            "Step 3: Check entry 3 (/25): 128.96.40.0 does not match 128.96.39.",
                            "Step 4: Both /24 and /25 match.",
                            "Step 5: Longest Prefix Match rule picks the longer prefix: /25 > /24.",
                            "Step 6: Packet is forwarded to Interface 1."
                        ],
                        "Interface 1 (/25 is longest prefix match)."
                    ),
                    create_worked_ex(
                        "Example 2: IPv4 Fragmentation Calculation",
                        "Datagram has 4000 bytes (20 bytes header + 3980 bytes payload). MTU = 1500 bytes. Determine number of fragments, payload sizes, and offsets.",
                        [
                            "Step 1: Max fragment size = 1500 bytes. Max payload = floor((1500 - 20) / 8) * 8 = 1480 bytes.",
                            "Step 2: Fragment 1: Payload = 1480 bytes. Offset = 0 / 8 = 0. MF = 1.",
                            "Step 3: Fragment 2: Payload = 1480 bytes. Offset = 1480 / 8 = 185. MF = 1.",
                            "Step 4: Remaining payload = 3980 - (1480 + 1480) = 1020 bytes.",
                            "  Fragment 3: Payload = 1020 bytes. Offset = (1480 + 1480) / 8 = 2960 / 8 = 370. MF = 0.",
                            "Step 5: Total 3 fragments with offsets 0, 185, 370."
                        ],
                        "3 fragments: Offsets = 0, 185, 370."
                    ),
                    create_worked_ex(
                        "Example 3: Usable Hosts in /27 Subnet",
                        "How many usable hosts in 200.10.10.0/27?",
                        [
                            "Step 1: Host bits = 32 - 27 = 5 bits.",
                            "Step 2: Total IP addresses = 2^5 = 32.",
                            "Step 3: Usable hosts = 2^5 - 2 = 32 - 2 = 30."
                        ],
                        "30 usable hosts."
                    ),
                    create_worked_ex(
                        "Example 4: CIDR Route Aggregation (Supernetting)",
                        "Aggregate four /24 routes: 192.168.0.0/24, 192.168.1.0/24, 192.168.2.0/24, 192.168.3.0/24.",
                        [
                            "Step 1: Third octets: 0 (00_2), 1 (01_2), 2 (10_2), 3 (11_2).",
                            "Step 2: They share the top 6 bits (000000xx_2).",
                            "Step 3: Aggregated prefix = 24 - 2 = 22 bits.",
                            "Step 4: Aggregated route = 192.168.0.0/22."
                        ],
                        "192.168.0.0/22."
                    ),
                    create_worked_ex(
                        "Example 5: Header Length (IHL) Decoded Value",
                        "If IHL field of an IPv4 packet contains binary 1000 (8), what is the total header length in bytes, and how many option bytes are present?",
                        [
                            "Step 1: IHL is scaled by 4 bytes.",
                            "Step 2: Total header length = 8 * 4 = 32 bytes.",
                            "Step 3: Base header = 20 bytes.",
                            "Step 4: Options length = 32 - 20 = 12 bytes."
                        ],
                        "Total header = 32 bytes (12 bytes of options)."
                    )
                ],
                "formula_cheat_sheet": [
                    "Usable hosts = 2^{32 - n} - 2",
                    "Header length in bytes = IHL * 4",
                    "Fragment offset = (Prior payload bytes) / 8",
                    "Longest prefix match: Most specific /n wins"
                ],
                "problem_solving_tricks": [
                    "Always verify that fragment payload is a multiple of 8 bytes before computing next offset.",
                    "Subtract 2 for network address (all 0s) and broadcast address (all 1s) when calculating usable hosts."
                ],
                "common_gate_traps": [
                    "Dividing by 4 instead of 8 when calculating fragment offset.",
                    "Forgetting that 0 and 255 in the host part are reserved for network ID and broadcast address."
                ]
            },
            {
                "chapter_id": "cn_transport",
                "title": "TCP Flow Control, Congestion Control & Sockets",
                "core_concepts": """### Transport Layer: TCP Reliability, Congestion Control & Sockets
The Transport Layer provides process-to-process communication via port multiplexing.

#### 1. TCP vs UDP Protocol Primitives
- **UDP (User Datagram Protocol)**: Connectionless, unreliable, message-oriented. 8-byte header (Src Port, Dest Port, Length, Checksum). Low overhead (ideal for DNS, VoIP).
- **TCP (Transmission Control Protocol)**: Connection-oriented, reliable, byte-stream oriented, full-duplex. 20-byte base header.
  - **3-Way Handshake**:
    1. Client -> Server: `SYN=1, seq=x`
    2. Server -> Client: `SYN=1, ACK=1, seq=y, ack=x+1`
    3. Client -> Server: `ACK=1, ack=y+1`

#### 2. TCP Flow Control (Receiver Window)
- Controlled via **Advertised Window ($rwnd$)** in TCP header.
- Prevents sender from overflowing the receiver's socket buffer:
  $$\\text{Effective Send Window} = \\min(cwnd, \\; rwnd)$$

#### 3. TCP Congestion Control (Tahoe vs Reno)
Maintains Congestion Window ($cwnd$) based on network capacity:
1. **Slow Start**: $cwnd$ starts at $1 \\text{ MSS}$. Doubles every RTT ($cwnd \\leftarrow 2 \\times cwnd$, exponential growth).
2. **Congestion Avoidance**: When $cwnd \\ge ssthresh$, growth switches to linear: $cwnd \\leftarrow cwnd + 1 \\text{ MSS}$ per RTT.
3. **Loss Event Handling**:
   - **Timeout (Catastrophic Loss)**:
     - $ssthresh = \\lfloor cwnd / 2 \\rfloor$.
     - $cwnd$ resets to $1 \\text{ MSS}$ (Slow Start restarts!).
   - **3 Duplicate ACKs (Mild Loss - Fast Retransmit & Fast Recovery)**:
     - **TCP Tahoe**: $ssthresh = cwnd / 2$, $cwnd = 1$ (restarts slow start).
     - **TCP Reno**: $ssthresh = cwnd / 2$, $cwnd = ssthresh + 3$ (bypasses slow start, enters congestion avoidance!).""",
                "professors_insight": "In GATE TCP congestion control questions, pay sharp attention to whether the system runs **TCP Tahoe** or **TCP Reno**! On 3 duplicate ACKs: Tahoe resets $cwnd$ to 1 MSS, while Reno sets $cwnd = ssthresh = cwnd / 2$. On a Timeout, BOTH Tahoe and Reno reset $cwnd$ back to 1 MSS.",
                "formal_theorems": [
                    "AIMD Convergence Theorem: Additive-Increase Multiplicative-Decrease (AIMD) congestion control converges to optimal efficiency and fairness across competing TCP flows.",
                    "TCP Square Root Formula (Mathis): Throughput <= (MSS / RTT) * (1.22 / sqrt(p)) where p is packet loss rate."
                ],
                "socratic_probe": {
                    "question": "Why does TCP Reno add 3 MSS to cwnd upon receiving 3 duplicate ACKs during Fast Recovery?",
                    "answer": "Each duplicate ACK indicates that a packet has successfully left the network pipeline and arrived at the receiver (triggering an ACK). The 3 duplicate ACKs prove that 3 packets have cleared the network buffers, allowing the sender to artificially inflate cwnd by 3 MSS."
                },
                "subtopics": [
                    {
                        "title": "TCP Connection Termination (4-Way Handshake)",
                        "content": "Active closer sends `FIN`. Passive closer sends `ACK`. Passive closer sends `FIN`. Active closer sends final `ACK` and enters **TIME_WAIT state** for $2 \\times \\text{MSL}$ (Maximum Segment Lifetime, typically 120s) to guarantee the final ACK was received and drain stray duplicate packets."
                    },
                    {
                        "title": "Socket API System Call Sequence",
                        "content": "Server: `socket()` -> `bind(IP:Port)` -> `listen()` -> `accept()` (blocks until client connects) -> `read()/write()` -> `close()`. Client: `socket()` -> `connect()` -> `write()/read()` -> `close()`."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "cwnd", "meaning": "Congestion Window maintained by sender", "domain": "TCP Congestion"},
                    {"symbol": "rwnd", "meaning": "Receiver Window advertised in header", "domain": "TCP Flow Control"},
                    {"symbol": "ssthresh", "meaning": "Slow Start Threshold", "domain": "TCP Congestion"}
                ],
                "edge_cases": [
                    "Silly Window Syndrome: Receiver advertises tiny window (e.g. 1 byte). Prevented via Clark's algorithm (receiver delays advertising) and Nagle's algorithm (sender aggregates small data).",
                    "SYN Flood Attack: Attacker sends SYN without completing handshake, exhausting server backlog queue. Defended via SYN Cookies."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: TCP Reno cwnd Evolution",
                        "TCP Reno connection: cwnd = 32 MSS, ssthresh = 16 MSS. 3 duplicate ACKs arrive. What is new cwnd and ssthresh?",
                        [
                            "Step 1: Under TCP Reno, 3 duplicate ACKs triggers Fast Retransmit and Fast Recovery.",
                            "Step 2: New ssthresh = cwnd / 2 = 32 / 2 = 16 MSS.",
                            "Step 3: New cwnd = ssthresh = 16 MSS (or 16 + 3 = 19 MSS).",
                            "Step 4: Avoids dropping to 1 MSS."
                        ],
                        "ssthresh = 16 MSS, cwnd = 16 MSS."
                    ),
                    create_worked_ex(
                        "Example 2: TCP Tahoe cwnd Trace",
                        "TCP Tahoe connection: ssthresh = 8 MSS. Starts at cwnd = 1. What is cwnd after 5 RTTs with no loss?",
                        [
                            "Step 1: RTT 0: cwnd = 1 (Slow start).",
                            "Step 2: RTT 1: cwnd doubles -> 2 MSS.",
                            "Step 3: RTT 2: cwnd doubles -> 4 MSS.",
                            "Step 4: RTT 3: cwnd doubles -> 8 MSS (Reached ssthresh = 8!).",
                            "Step 5: RTT 4: Switches to Congestion Avoidance: cwnd increments by 1 -> 9 MSS.",
                            "Step 6: RTT 5: cwnd increments by 1 -> 10 MSS."
                        ],
                        "cwnd = 10 MSS."
                    ),
                    create_worked_ex(
                        "Example 3: Effective Window Size",
                        "Sender cwnd = 64 KB. Receiver advertises rwnd = 24 KB. How much data can sender transmit without ACK?",
                        [
                            "Step 1: Effective Window = min(cwnd, rwnd).",
                            "Step 2: min(64 KB, 24 KB) = 24 KB."
                        ],
                        "Effective window = 24 KB."
                    ),
                    create_worked_ex(
                        "Example 4: Timeout Loss vs 3 Duplicate ACKs",
                        "Compare the impact of Timeout vs 3 Duplicate ACKs in TCP Tahoe.",
                        [
                            "Step 1: In TCP Tahoe, BOTH Timeout and 3 Duplicate ACKs cause cwnd to drop to 1 MSS and ssthresh = cwnd / 2.",
                            "Step 2: Tahoe does NOT implement Fast Recovery (only Reno does)."
                        ],
                        "Tahoe resets cwnd to 1 in both cases."
                    ),
                    create_worked_ex(
                        "Example 5: Maximum TCP Throughput",
                        "MSS = 1 KB. RTT = 10 ms. Max cwnd = 50 KB. What is max throughput?",
                        [
                            "Step 1: Data sent per RTT = 50 KB = 50 * 1024 * 8 bits = 409,600 bits.",
                            "Step 2: Throughput = 409,600 bits / 0.010 s = 40.96 Mbps."
                        ],
                        "Throughput = 40.96 Mbps."
                    )
                ],
                "formula_cheat_sheet": [
                    "Effective window = min(cwnd, rwnd)",
                    "Slow start: cwnd doubles every RTT",
                    "Congestion avoidance: cwnd += 1 MSS per RTT",
                    "Timeout: ssthresh = cwnd/2, cwnd = 1",
                    "Reno 3 Dup ACKs: ssthresh = cwnd/2, cwnd = ssthresh"
                ],
                "problem_solving_tricks": [
                    "Slow start doubles until ssthresh; once at or above ssthresh, increment linearly by 1 MSS.",
                    "Timeout ALWAYS forces cwnd back to 1 MSS in both Tahoe and Reno."
                ],
                "common_gate_traps": [
                    "Assuming Reno resets cwnd to 1 on 3 duplicate ACKs (Reno sets cwnd to ssthresh!).",
                    "Forgetting that effective send window is bounded by receiver window rwnd."
                ]
            },
            {
                "chapter_id": "cn_application_dns",
                "title": "Application Layer Protocols: DNS, HTTP & Email",
                "core_concepts": """### Application Layer Protocols: DNS, HTTP & Architecture
The Application Layer delivers end-user services across the Internet infrastructure.

#### 1. Domain Name System (DNS)
DNS is a distributed, hierarchical database that resolves human-readable hostnames (e.g. `gate.iitm.ac.in`) into 32-bit IP addresses.
- **Hierarchical Namespace**:
  1. **Root DNS Servers**: 13 logical root server clusters worldwide (labeled `a.root-servers.net` to `m.root-servers.net`).
  2. **Top-Level Domain (TLD) Servers**: Responsible for generic TLDs (`.com`, `.edu`, `.org`) and country-code TLDs (`.in`, `.uk`).
  3. **Authoritative DNS Servers**: Maintained by organizations/institutions; holds the definitive master hostname-to-IP records.
  4. **Local Recursive Resolvers**: Maintained by ISPs/campuses; caches recent lookups.

#### 2. Recursive vs Iterative DNS Queries
- **Recursive Query**: The querying host demands that the queried server resolve the name completely (putting the entire resolution burden on that server).
- **Iterative Query**: If the queried server does not know the answer, it responds with a referral: 'I do not know, but ask this specific TLD/authoritative server next'.
- Standard resolution flow: Client -> Local DNS (Recursive) -> Root DNS (Iterative referral to TLD) -> TLD DNS (Iterative referral to Authoritative) -> Authoritative DNS (Final answer).

#### 3. DNS Resource Records (RR) & Transport Protocol
An RR is a 4-tuple: `(Name, Value, Type, TTL)`:
- `Type A`: Hostname -> IPv4 address.
- `Type AAAA`: Hostname -> IPv6 address.
- `Type CNAME`: Canonical alias name (e.g. `www.example.com` -> `server1.example.com`).
- `Type MX`: Mail exchange server for domain, paired with integer preference priority.
- `Type NS`: Authoritative name server for domain.
- `Type PTR`: Pointer record for Reverse DNS (IP -> Hostname).
- **Transport**: DNS uses **UDP port 53** for queries (low overhead, single packet). It falls back to **TCP port 53** for zone transfers or responses exceeding 512 bytes.""",
                "professors_insight": "A classic GATE question tests DNS resolution delay. If client queries Local DNS, which performs ITERATIVE resolution across Root, TLD, and Authoritative servers: Assuming each round trip takes $RTT_i$, total DNS lookup latency is $RTT_1 + RTT_2 + RTT_3$. If the subsequent HTTP request requires a TCP 3-way handshake before requesting the object, total delay is $T_{\\text{DNS}} + 2 \\times RTT_{\\text{HTTP}}$!",
                "formal_theorems": [
                    "DNS Hierarchy Invariant: Every valid domain name delegates authority from right to left (Root -> TLD -> Domain -> Subdomain).",
                    "TTL Caching Invariant: A DNS response may be cached by intermediate resolvers for at most TTL seconds."
                ],
                "socratic_probe": {
                    "question": "Why does DNS use UDP for name lookups but TCP for zone transfers?",
                    "answer": "Name resolution is a quick, single-packet query and response where establishing a 3-way TCP handshake would double latency. If a UDP packet is lost, the client application simply retransmits. Zone transfers (synchronizing databases between primary and secondary name servers) involve large, critical datasets that require guaranteed, byte-stream reliability provided by TCP."
                },
                "subtopics": [
                    {
                        "title": "HTTP/1.0 vs HTTP/1.1 vs HTTP/2",
                        "content": "HTTP/1.0 uses Non-Persistent connections: each embedded object requires a separate TCP connection ($2 \\times RTT$ per object). HTTP/1.1 introduced Persistent connections: multiple objects fetched over a single TCP connection. HTTP/2 introduces binary framing and stream multiplexing over a single connection, eliminating head-of-line blocking."
                    },
                    {
                        "title": "Electronic Mail Protocols (SMTP, POP3, IMAP)",
                        "content": "SMTP (Simple Mail Transfer Protocol): Push protocol over TCP port 25, transfers mail from sender to mail servers. POP3 (Post Office Protocol): Pull protocol over TCP port 110, downloads and deletes messages from server. IMAP: Maintains messages on server across folders."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "DNS", "meaning": "Domain Name System (Hierarchical name resolution)", "domain": "Application Layer"},
                    {"symbol": "TTL", "meaning": "Time-To-Live in seconds for DNS cache", "domain": "DNS Cache"},
                    {"symbol": "UDP 53", "meaning": "Standard DNS query port", "domain": "Transport Ports"}
                ],
                "edge_cases": [
                    "DNS Amplification Attack: Attackers spoof victim's IP and send small ANY queries to open resolvers, flooding victim with 50x amplified UDP responses.",
                    "Root server count: Exactly 13 named root server authorities due to original 512-byte UDP packet limit, but deployed via Anycast across thousands of physical servers."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Total Latency for Web Page Fetch with DNS Lookup",
                        "Client has no cached DNS records. Local DNS resolves iteratively with RTT_dns = 20 ms to each server (Root, TLD, Auth). Client connects to Web Server with RTT_http = 40 ms. Web page has 1 HTML file and 2 embedded images. HTTP/1.1 persistent connection is used. Find total time.",
                        [
                            "Step 1: DNS Iterative Lookup: Local DNS queries Root, TLD, Authoritative = 3 round trips.",
                            "  T_dns = 3 * 20 ms = 60 ms. Client to local DNS = 20 ms. Total DNS = 80 ms.",
                            "Step 2: TCP 3-way handshake with web server = 1 RTT_http = 40 ms.",
                            "Step 3: Fetch base HTML object = 1 RTT_http = 40 ms.",
                            "Step 4: Persistent connection: 2 embedded images requested together over existing connection = 1 RTT_http = 40 ms.",
                            "Step 5: Total time = 80 (DNS) + 40 (TCP) + 40 (HTML) + 40 (Images) = 200 ms."
                        ],
                        "Total latency = 200 ms."
                    ),
                    create_worked_ex(
                        "Example 2: Matching DNS Record Types",
                        "Match DNS record types with definitions: 1. A, 2. MX, 3. CNAME, 4. PTR.",
                        [
                            "Step 1: A: Maps hostname to IPv4 address.",
                            "Step 2: MX: Identifies mail exchanger server with priority.",
                            "Step 3: CNAME: Canonical alias for a hostname.",
                            "Step 4: PTR: Reverse lookup mapping IP to hostname."
                        ],
                        "A: IPv4, MX: Mail, CNAME: Alias, PTR: Reverse lookup."
                    ),
                    create_worked_ex(
                        "Example 3: Iterative vs Recursive Query Messages Count",
                        "How many DNS query and reply messages are exchanged across network for an iterative lookup of 3 levels?",
                        [
                            "Step 1: Client to Local DNS: 1 query, 1 reply (2 messages).",
                            "Step 2: Local DNS to Root: 1 query, 1 referral reply (2 messages).",
                            "Step 3: Local DNS to TLD: 1 query, 1 referral reply (2 messages).",
                            "Step 4: Local DNS to Authoritative: 1 query, 1 answer reply (2 messages).",
                            "Step 5: Total messages = 2 * 4 = 8 messages."
                        ],
                        "8 total messages."
                    ),
                    create_worked_ex(
                        "Example 4: DNS Transport Protocol Port Usage",
                        "Under what condition does DNS switch from UDP to TCP port 53?",
                        [
                            "Step 1: Standard DNS query and response fits within 512 bytes (UDP).",
                            "Step 2: If the response data exceeds 512 bytes (TC truncate bit set), or during zone transfer (AXFR) between DNS servers, DNS switches to TCP port 53."
                        ],
                        "When response exceeds 512 bytes or during zone transfer."
                    ),
                    create_worked_ex(
                        "Example 5: HTTP Non-Persistent vs Persistent Connection",
                        "A webpage has 10 embedded images. How many TCP connections are opened in HTTP/1.0 vs HTTP/1.1?",
                        [
                            "Step 1: HTTP/1.0 (Non-persistent): 1 connection for HTML + 10 connections for images = 11 separate TCP connections.",
                            "Step 2: HTTP/1.1 (Persistent): All objects downloaded through 1 single TCP connection."
                        ],
                        "HTTP/1.0: 11 connections; HTTP/1.1: 1 connection."
                    )
                ],
                "formula_cheat_sheet": [
                    "DNS uses UDP 53 for queries, TCP 53 for zone transfers",
                    "Type A: IPv4; Type AAAA: IPv6",
                    "Type MX: Mail server; Type CNAME: Alias",
                    "HTTP/1.0: 2 RTT per object; HTTP/1.1: 1 RTT persistent"
                ],
                "problem_solving_tricks": [
                    "DNS resolution time is added to the HTTP connection time when calculating total page download latency.",
                    "Root servers return iterative referrals, not the final IP."
                ],
                "common_gate_traps": [
                    "Assuming DNS uses only UDP (zone transfers use TCP!).",
                    "Forgetting the TCP 3-way handshake round trip before the HTTP GET request."
                ]
            }
        ]
    }

def get_aptitude_notes():
    return {
        "subject_id": "general_aptitude",
        "subject_name": "General Aptitude",
        "code": "GA",
        "weightage": "15 Marks",
        "overview": "General Aptitude carries 15 marks in GATE CS, covering Quantitative Aptitude, Analytical Syllogisms, Verbal Ability, and Spatial Reasoning.",
        "textbook_sources": [
            "R.S. Aggarwal - Quantitative Aptitude for Competitive Examinations",
            "Wren & Martin - High School English Grammar and Composition"
        ],
        "chapters": [
            {
                "chapter_id": "ga_quant",
                "title": "Percentages, Profit & Loss & Number Theory",
                "core_concepts": """### Quantitative Foundations: Percentages & Arithmetic
Quantitative reasoning tests mathematical modeling and rapid calculation shortcuts.

#### 1. Successive Percentage Changes & Multipliers
- Increase by $x\\%$: Multiplier $= (1 + x/100)$.
- Decrease by $x\\%$: Multiplier $= (1 - x/100)$.
- **Successive Change Formula**: Net percentage change for successive changes of $a\\%$ and $b\\%$:
  $$\\text{Net Change} = a + b + \\frac{a b}{100} \\%$$
- If price of a commodity increases by $R\\%$, reduction in consumption to keep expenditure constant:
  $$\\text{Reduction} = \\left( \\frac{R}{100 + R} \\right) \\times 100 \\%$$

#### 2. Profit, Loss & Discount
- $\\text{Profit\\%} = \\frac{SP - CP}{CP} \\times 100$.
- Marked Price ($MP$) and Discount ($D\\%$): $SP = MP \\times (1 - D/100)$.
- Faulty Weights: If merchant claims to sell at cost price but uses a weight of $w_{\\text{false}}$ instead of $w_{\\text{true}}$:
  $$\\text{Gain\\%} = \\left( \\frac{\\text{Error}}{\\text{True Value} - \\text{Error}} \\right) \\times 100$$""",
                "professors_insight": "In successive percentage questions, always use fraction multipliers rather than repeated percentage calculations. An increase of 20% is 6/5; a decrease of 25% is 3/4. Net change = (6/5) * (3/4) = 18/20 = 9/10 (a 10% decrease!).",
                "formal_theorems": [
                    "Successive Change Theorem: Net multiplier M = (1 + a/100)(1 + b/100).",
                    "Euler's Totient Theorem: If gcd(a, m) = 1, then a^{phi(m)} = 1 (mod m)."
                ],
                "socratic_probe": {
                    "question": "If price increases by 25%, by what percentage must consumption decrease to maintain the same expenditure?",
                    "answer": "Multiplier is 1.25 = 5/4. To restore expenditure to 1, consumption multiplier must be 4/5 = 0.80, which represents a 20% decrease! Formula: R / (100 + R) * 100 = 25 / 125 * 100 = 20%."
                },
                "subtopics": [
                    {
                        "title": "Remainders & Modular Arithmetic",
                        "content": "Fermat's Little Theorem: If $p$ is prime and $\\gcd(a, p) = 1$, then $a^{p-1} \\equiv 1 \\pmod p$. Enables finding remainders of massive powers like $3^{100} \\pmod 7$ in seconds."
                    },
                    {
                        "title": "Ratio and Mixtures Alligation",
                        "content": "Alligation rule: $\\frac{\\text{Quantity of Cheaper}}{\\text{Quantity of Dearer}} = \\frac{\\text{Cost of Dearer} - \\text{Mean Cost}}{\\text{Mean Cost} - \\text{Cost of Cheaper}}$."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "SP, CP, MP", "meaning": "Selling Price, Cost Price, Marked Price", "domain": "Commercial Math"},
                    {"symbol": "a \\equiv b \\pmod m", "meaning": "Modular congruence (m divides a - b)", "domain": "Number Theory"}
                ],
                "edge_cases": [
                    "Zero Profit/Loss: SP = CP.",
                    "Negative successive change: Remember to use negative signs for decreases in a + b + ab/100."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Successive Discount Calculation",
                        "Find single equivalent discount for successive discounts of 20% and 10%.",
                        [
                            "Step 1: Formula: Net = -20 + (-10) + (-20 * -10) / 100.",
                            "Step 2: Net = -30 + 200 / 100 = -30 + 2 = -28%.",
                            "Step 3: Equivalent single discount = 28%."
                        ],
                        "Single equivalent discount = 28%."
                    ),
                    create_worked_ex(
                        "Example 2: Remainder via Fermat's Little Theorem",
                        "Find remainder when 2^{100} is divided by 13.",
                        [
                            "Step 1: 13 is prime, gcd(2, 13) = 1. By Fermat's Little Theorem: 2^{12} = 1 (mod 13).",
                            "Step 2: Divide exponent 100 by 12: 100 = 12 * 8 + 4.",
                            "Step 3: 2^{100} = (2^{12})^8 * 2^4 = (1)^8 * 16 = 16 = 3 (mod 13).",
                            "Step 4: Remainder is 3."
                        ],
                        "Remainder = 3."
                    ),
                    create_worked_ex(
                        "Example 3: Faulty Balance Gain Percentage",
                        "Trader sells sugar at cost price but uses an 800g weight instead of 1 kg. Find gain %.",
                        [
                            "Step 1: True value = 1000g, False value = 800g. Error = 200g.",
                            "Step 2: Gain% = (Error / False Value) * 100% = (200 / 800) * 100% = 25%."
                        ],
                        "Gain = 25%."
                    ),
                    create_worked_ex(
                        "Example 4: Price Increase and Consumption Reduction",
                        "Price of petrol increases by 20%. By how much must consumption decrease to keep budget unchanged?",
                        [
                            "Step 1: Formula: R / (100 + R) * 100 = 20 / 120 * 100 = 100 / 6 = 16.67%."
                        ],
                        "Reduction = 16.67%."
                    ),
                    create_worked_ex(
                        "Example 5: Mixture Alligation Ratio",
                        "In what ratio must rice at Rs 30/kg be mixed with rice at Rs 40/kg to produce a mixture worth Rs 33/kg?",
                        [
                            "Step 1: Cheaper = 30, Dearer = 40, Mean = 33.",
                            "Step 2: Ratio = (40 - 33) / (33 - 30) = 7 / 3."
                        ],
                        "Ratio = 7 : 3."
                    )
                ],
                "formula_cheat_sheet": [
                    "Net change: a + b + ab/100",
                    "Consumption reduction: R / (100 + R) * 100",
                    "Fermat's Theorem: a^{p-1} = 1 (mod p)",
                    "Gain% on false weight: (Error / Sold_Weight) * 100"
                ],
                "problem_solving_tricks": [
                    "Use multipliers for percentage changes (1.20 for +20%, 0.90 for -10%).",
                    "Fermat's theorem reduces massive exponents modulo prime p to remainder modulo (p-1)."
                ],
                "common_gate_traps": [
                    "Computing gain on false weight relative to 1000g instead of the actual 800g given out.",
                    "Adding successive percentages directly (20% + 10% is NOT 30%!)."
                ]
            },
            {
                "chapter_id": "ga_work_time",
                "title": "Work, Time, Speed & Distance",
                "core_concepts": """### Rates, Work-Time & Motion Dynamics
Problems involving rates, pipes, relative speed, and kinematic motion.

#### 1. Work and Time Relationships
- If person $A$ completes a job in $T_A$ days, $A$'s 1-day rate is $\\frac{1}{T_A}$.
- Combined rate of $A$ and $B$: $\\frac{1}{T_{AB}} = \\frac{1}{T_A} + \\frac{1}{T_B} = \\frac{T_A + T_B}{T_A T_B}$.
  $$T_{AB} = \\frac{T_A T_B}{T_A + T_B}$$
- **LCM Method**: Assume total work is $\\text{LCM}(T_A, T_B, \\dots)$. Efficiency $=$ Work / Time.

#### 2. Relative Speed & Motion
- **Opposite Directions**: Relative Speed $= S_1 + S_2$.
- **Same Direction**: Relative Speed $= |S_1 - S_2|$.
- **Boats and Streams**:
  - Downstream Speed $= u + v$; Upstream Speed $= u - v$.
  - Speed in Still Water: $u = \\frac{\\text{Down} + \\text{Up}}{2}$; Stream Speed: $v = \\frac{\\text{Down} - \\text{Up}}{2}$.""",
                "professors_insight": "Never work with fractions in work-time problems! Always find the LCM of the days to represent total units of work. For example, if A takes 12 days and B takes 15 days, let total work = 60 units. A does 5 units/day; B does 4 units/day. Together they do 9 units/day -> Time = 60/9 = 6.67 days. Solved in 5 seconds without fractions!",
                "formal_theorems": [
                    "Work Rate Principle: Total Work = sum (Rate_i * Time_i).",
                    "Harmonic Mean Average Speed: Average speed for equal distance legs = 2 S_1 S_2 / (S_1 + S_2)."
                ],
                "socratic_probe": {
                    "question": "A car travels from A to B at 60 km/h and returns at 40 km/h. Why is average speed not 50 km/h?",
                    "answer": "Average speed is Total Distance / Total Time. Since the car spends MORE TIME traveling at the slower speed (40 km/h), the time-weighted average is pulled toward 40. Average speed is the Harmonic Mean: 2(60)(40) / (60 + 40) = 4800 / 100 = 48 km/h!"
                },
                "subtopics": [
                    {
                        "title": "Pipes and Cisterns Negative Work",
                        "content": "Inlet pipes perform positive work (+ rate); outlet drain pipes perform negative work (- rate). Total net rate $= \\sum R_{\\text{inlet}} - \\sum R_{\\text{outlet}}$."
                    },
                    {
                        "title": "Circular Track Meeting Points",
                        "content": "Two runners with speeds $a, b$ on track of circumference $L$: 1. First meet time $= \\frac{L}{\\text{Relative Speed}}$. 2. First meet at starting point $= \\text{LCM}\\left(\\frac{L}{a}, \\frac{L}{b}\\right)$."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "T_{AB}", "meaning": "Combined completion time", "domain": "Work-Time"},
                    {"symbol": "S_{rel}", "meaning": "Relative speed", "domain": "Kinematics"}
                ],
                "edge_cases": [
                    "Negative net rate in cistern: Water level never rises; cistern drains.",
                    "Equal distance average speed: Always harmonic mean, NOT arithmetic mean."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Work-Time using LCM Method",
                        "A completes work in 10 days, B in 15 days. They work together for 2 days, then A leaves. In how many days does B finish remaining work?",
                        [
                            "Step 1: Total work = LCM(10, 15) = 30 units.",
                            "Step 2: A's efficiency = 30 / 10 = 3 units/day. B's efficiency = 30 / 15 = 2 units/day.",
                            "Step 3: Combined efficiency = 3 + 2 = 5 units/day.",
                            "Step 4: Work done in 2 days = 2 * 5 = 10 units. Remaining = 30 - 10 = 20 units.",
                            "Step 5: B finishes remaining 20 units at 2 units/day: Time = 20 / 2 = 10 days."
                        ],
                        "B finishes remaining work in 10 days."
                    ),
                    create_worked_ex(
                        "Example 2: Average Speed Harmonic Mean",
                        "A car travels 100 km at 60 km/h and returns at 40 km/h. Find average speed.",
                        [
                            "Step 1: Distances are equal.",
                            "Step 2: Average speed = 2 * S1 * S2 / (S1 + S2) = 2 * 60 * 40 / (60 + 40) = 4800 / 100 = 48 km/h."
                        ],
                        "Average speed = 48 km/h."
                    ),
                    create_worked_ex(
                        "Example 3: Trains Crossing in Opposite Directions",
                        "Train A (120m long, 60 km/h) and Train B (180m long, 48 km/h) move in opposite directions. Time to cross each other.",
                        [
                            "Step 1: Total distance = Length A + Length B = 120 + 180 = 300 m.",
                            "Step 2: Relative speed = 60 + 48 = 108 km/h.",
                            "Step 3: Convert to m/s: 108 * (5/18) = 6 * 5 = 30 m/s.",
                            "Step 4: Crossing time = 300 / 30 = 10 seconds."
                        ],
                        "Time = 10 seconds."
                    ),
                    create_worked_ex(
                        "Example 4: Pipes and Cisterns Drainage",
                        "Pipe A fills tank in 6 hours; Pipe B empties in 8 hours. Time to fill empty tank together.",
                        [
                            "Step 1: Total capacity = LCM(6, 8) = 24 units.",
                            "Step 2: Rate A = +4 units/hr; Rate B = -3 units/hr.",
                            "Step 3: Net rate = 4 - 3 = +1 unit/hr.",
                            "Step 4: Time to fill = 24 / 1 = 24 hours."
                        ],
                        "Time = 24 hours."
                    ),
                    create_worked_ex(
                        "Example 5: Boat Speed in Still Water",
                        "A boat travels 24 km downstream in 2 hours and upstream in 4 hours. Find speed of stream.",
                        [
                            "Step 1: Downstream speed = 24 / 2 = 12 km/h.",
                            "Step 2: Upstream speed = 24 / 4 = 6 km/h.",
                            "Step 3: Stream speed v = (Down - Up) / 2 = (12 - 6) / 2 = 3 km/h."
                        ],
                        "Stream speed = 3 km/h."
                    )
                ],
                "formula_cheat_sheet": [
                    "Combined time: T_A * T_B / (T_A + T_B)",
                    "Harmonic mean speed: 2 S_1 S_2 / (S_1 + S_2)",
                    "km/h to m/s: Multiply by 5/18",
                    "Stream speed: (Down - Up) / 2"
                ],
                "problem_solving_tricks": [
                    "Convert km/h to m/s instantly by multiplying by 5/18.",
                    "Use LCM of time values to convert work problems into integer units."
                ],
                "common_gate_traps": [
                    "Averaging speeds directly as (S1 + S2)/2 (must use harmonic mean for equal distances!).",
                    "Forgetting to add train lengths together when calculating crossing distance."
                ]
            },
            {
                "chapter_id": "ga_reasoning",
                "title": "Logical Reasoning & Syllogisms",
                "core_concepts": """### Logical Reasoning, Deductive Logic & Syllogisms
Syllogisms evaluate categorical statements using formal Venn logic.

#### 1. Categorical Propositions
- **A-Type (Universal Affirmative)**: 'All A are B' ($A \\subseteq B$).
- **E-Type (Universal Negative)**: 'No A is B' ($A \\cap B = \\emptyset$).
- **I-Type (Particular Affirmative)**: 'Some A are B' ($A \\cap B \\ne \\emptyset$).
- **O-Type (Particular Negative)**: 'Some A are not B' ($A \\setminus B \\ne \\emptyset$).

#### 2. Rules of Immediate Inference
- **Contradictory Pairs**: A and O (one is true iff the other is false). E and I.
- **Conversion**:
  - 'No A is B' converts to 'No B is A' (Valid).
  - 'Some A are B' converts to 'Some B are A' (Valid).
  - 'All A are B' converts ONLY to 'Some B are A' (Conversion by limitation).
- **Either-Or Complementary Pairs**:
  Two conclusions form an 'Either-Or' pair if: 1. Both conclusions are individually uncertain. 2. They share the same subject and predicate. 3. One is Affirmative, one is Negative (I and O, or A and O, or I and E).""",
                "professors_insight": "In GATE syllogism questions, a conclusion is valid IF AND ONLY IF it holds in ALL possible Venn diagram representations! If you can draw a single valid Venn diagram where the conclusion is false, that conclusion is strictly INVALID. For possibility questions ('Some A being B is a possibility'), it is valid if it holds in AT LEAST ONE valid Venn diagram.",
                "formal_theorems": [
                    "Square of Opposition Theorem: A and O are strictly contradictory; E and I are strictly contradictory.",
                    "Syllogistic Validity Criterion: A conclusion is formally valid iff it is true in every model satisfying all premises."
                ],
                "socratic_probe": {
                    "question": "If 'Some cats are black' is true, does it logically imply that 'Some cats are not black'?",
                    "answer": "NO! In formal logic, 'Some' means 'at least one' (and possibly all!). It is logically consistent that ALL cats are black. 'Some cats are not black' is an empirical assumption, not a logical entailment."
                },
                "subtopics": [
                    {
                        "title": "Blood Relations Family Tree Modeling",
                        "content": "Use standardized family tree notation: Horizontal double line for married couple ($A = B$), single horizontal for siblings ($A - B$), vertical line for parent-child ($A \\downarrow B$), '+' for male, '-' for female."
                    },
                    {
                        "title": "Seating Arrangement Constraints",
                        "content": "Linear vs Circular arrangements. In circular seating facing center: clockwise is to the left, counter-clockwise is to the right. Fix the position of the most constrained person first."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "A \\cap B", "meaning": "Intersection of categories in Venn diagram", "domain": "Syllogisms"},
                    {"symbol": "A \\subseteq B", "meaning": "All A are B subset relation", "domain": "Syllogisms"}
                ],
                "edge_cases": [
                    "Possibility Conclusions: 'Some A being B is a possibility' is true unless 'No A is B' is definitely true.",
                    "Only A are B: Formally means 'All B are A'!"
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Syllogism Validity Test",
                        "Premises: 1. All apples are fruits. 2. Some fruits are sweet. Conclusions: I. Some apples are sweet. II. Some sweet things are fruits.",
                        [
                            "Step 1: Check Conclusion II: 'Some fruits are sweet' converts directly to 'Some sweet things are fruits' (Valid immediate conversion!). Conclusion II is TRUE.",
                            "Step 2: Check Conclusion I: Apples are a subset of fruits. Sweet overlaps with fruits, but does not necessarily touch apples.",
                            "Step 3: We can draw sweet disjoint from apples. Conclusion I is FALSE.",
                            "Step 4: Only Conclusion II follows."
                        ],
                        "Only Conclusion II follows."
                    ),
                    create_worked_ex(
                        "Example 2: Either-Or Complementary Pair",
                        "Premises: Some pens are books. Some books are pencils. Conclusions: I. Some pens are pencils. II. No pen is a pencil.",
                        [
                            "Step 1: Neither conclusion follows with certainty.",
                            "Step 2: Both conclusions share subject 'pens' and predicate 'pencils'.",
                            "Step 3: Pair is I-type ('Some') and E-type ('No') -> Complementary contradictory pair.",
                            "Step 4: Either Conclusion I or Conclusion II follows."
                        ],
                        "Either I or II follows."
                    ),
                    create_worked_ex(
                        "Example 3: Blood Relation Puzzle",
                        "Pointing to a man, a woman said: 'His mother is the only daughter of my mother.' How is woman related to man?",
                        [
                            "Step 1: 'The only daughter of my mother' = The woman herself!",
                            "Step 2: Therefore, 'His mother is the woman herself.'",
                            "Step 3: The woman is the man's MOTHER."
                        ],
                        "The woman is his Mother."
                    ),
                    create_worked_ex(
                        "Example 4: Circular Seating Arrangement",
                        "6 persons A-F sit in a circle facing center. A is opposite B. C is immediately right of A. Where does C sit relative to B?",
                        [
                            "Step 1: Place A at bottom (6 o'clock), B opposite at top (12 o'clock).",
                            "Step 2: Facing center, right of A is counter-clockwise (5 o'clock) -> C is at 5 o'clock.",
                            "Step 3: Relative to B at 12 o'clock: C is two positions to the left (clockwise) of B."
                        ],
                        "Two positions to the left of B."
                    ),
                    create_worked_ex(
                        "Example 5: 'Only' Syllogism Statement",
                        "Statement: 'Only graduates are eligible.' Translate to formal logic.",
                        [
                            "Step 1: 'Only A are B' means: if someone is B (eligible), they MUST be A (graduate).",
                            "Step 2: Formal translation: 'All eligible candidates are graduates' (All B are A)."
                        ],
                        "All eligible candidates are graduates."
                    )
                ],
                "formula_cheat_sheet": [
                    "'Only A are B' <=> 'All B are A'",
                    "Complementary pairs: (Some, No) and (All, Some not)",
                    "Valid in Venn logic: Must hold in ALL possible diagrams",
                    "Possibility: Holds in AT LEAST ONE valid diagram"
                ],
                "problem_solving_tricks": [
                    "To disprove a conclusion in syllogisms, try actively to draw a Venn diagram where premises are satisfied but conclusion is false.",
                    "In blood relations, decode from the end of the sentence backwards ('my mother's daughter' -> 'me')."
                ],
                "common_gate_traps": [
                    "Assuming 'Some' implies 'Some not' (in formal logic, 'Some' can mean 'All'!).",
                    "Treating 'Only A are B' as 'All A are B' (it means 'All B are A'!)."
                ]
            },
            {
                "chapter_id": "ga_verbal",
                "title": "Verbal Ability & Grammar Mechanics",
                "core_concepts": """### Verbal Ability, Lexical Precision & Grammar Rules
Verbal ability evaluates structural grammar accuracy, sentence completion, and logical paragraph coherence.

#### 1. Core Grammar Mechanics
- **Subject-Verb Agreement**:
  - Singular subjects take singular verbs; plural subjects take plural verbs.
  - Phrases like *together with, as well as, along with* do NOT compound the subject: *The professor, along with his students, is (not are) attending.*
  - *Neither...nor / Either...or*: Verb agrees with the **closer subject**: *Neither the teacher nor the students were present.*
- **Modifiers**:
  - **Dangling Modifier**: A modifying phrase that does not logically attach to the subject: *Walking down the street, the trees looked beautiful* (Trees cannot walk!). Correct: *Walking down the street, I noticed the trees looked beautiful.*

#### 2. Critical Reasoning & Paragraph Completion
- Identify the **Core Argument**: Premise -> Assumption -> Conclusion.
- **Assumption**: An unstated premise required for the conclusion to be valid.
- **Weakener**: New evidence that attacks the validity of the central assumption.""",
                "professors_insight": "In GATE verbal questions, watch out for dangling modifiers and parallel structure. In lists separated by commas or conjunctions, all items must share identical grammatical form (e.g. *He likes swimming, running, and to cycle* is FALSE; must be *swimming, running, and cycling*).",
                "formal_theorems": [
                    "Parallelism Principle: Coordinate elements in a sentence must be expressed in identical grammatical structures.",
                    "Proximity Agreement Rule: For correlative conjunctions (neither/nor, either/or), verb agrees in number with the immediately adjacent subject."
                ],
                "socratic_probe": {
                    "question": "Why is 'The committee has decided' correct in American/formal English while 'The committee have decided' is also heard?",
                    "answer": "Collective nouns (committee, team, jury) take a singular verb when acting as a single unified entity ('The committee has decided'). They take a plural verb when members act individually in disagreement ('The committee were divided in their opinions'). In GATE, treat collective nouns as singular unless individual disagreement is explicitly indicated."
                },
                "subtopics": [
                    {
                        "title": "Commonly Confused Words & Homophones",
                        "content": "1. *Affect* (verb: to influence) vs *Effect* (noun: result). 2. *Complement* (enhances/completes) vs *Compliment* (praise). 3. *Principal* (chief/capital) vs *Principle* (fundamental rule). 4. *Disinterested* (impartial/unbiased) vs *Uninterested* (bored/apathetic)."
                    },
                    {
                        "title": "Logical Fallacies in Reading Comprehension",
                        "content": "Ad Hominem (attacking person rather than argument), Post Hoc Ergo Propter Hoc (assuming correlation implies causation), Strawman (distorting argument to make it easier to refute)."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "S-V", "meaning": "Subject-Verb concord agreement", "domain": "Grammar"},
                    {"symbol": "Parallelism", "meaning": "Identical grammatical structure in compound lists", "domain": "Grammar"}
                ],
                "edge_cases": [
                    "One of the [plural noun] who [plural verb]: 'He is one of those students who *work* hard' (antecedent is students, so verb is plural!).",
                    "The only one of [plural noun] who [singular verb]: 'He is the only one of those students who *works* hard' (subject is 'the only one')."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Subject-Verb Proximity Agreement",
                        "Choose correct verb: 'Neither the manager nor the engineers (was / were) informed.'",
                        [
                            "Step 1: Rule: In neither...nor constructions, verb agrees with the closer subject.",
                            "Step 2: The closer subject is 'the engineers' (plural).",
                            "Step 3: Correct verb is 'were informed'."
                        ],
                        "were informed."
                    ),
                    create_worked_ex(
                        "Example 2: Fixing Dangling Modifier",
                        "Correct the sentence: 'Having finished the assignment, the TV was turned on.'",
                        [
                            "Step 1: The introductory participial phrase 'Having finished the assignment' modifies the subject of the main clause.",
                            "Step 2: Currently, the subject is 'the TV'. The TV cannot finish an assignment!",
                            "Step 3: Introduce the logical human actor as subject: 'Having finished the assignment, John turned on the TV.'"
                        ],
                        "Having finished the assignment, John turned on the TV."
                    ),
                    create_worked_ex(
                        "Example 3: Affect vs Effect Usage",
                        "Fill in blanks: 'The new policy will ______ performance, and the ______ will be noticeable.'",
                        [
                            "Step 1: First blank needs a verb meaning 'to influence' -> affect.",
                            "Step 2: Second blank needs a noun meaning 'result' -> effect.",
                            "Step 3: 'The new policy will affect performance, and the effect will be noticeable.'"
                        ],
                        "affect; effect."
                    ),
                    create_worked_ex(
                        "Example 4: Parallelism in Series",
                        "Identify the error: 'She enjoys hiking, to read novels, and baking.'",
                        [
                            "Step 1: In a coordinate series, all elements must share identical grammatical form.",
                            "Step 2: 'hiking' (gerund), 'baking' (gerund), but 'to read' is an infinitive!",
                            "Step 3: Correct to gerund: 'reading novels'.",
                            "Step 4: 'She enjoys hiking, reading novels, and baking.'"
                        ],
                        "reading novels (parallel gerunds)."
                    ),
                    create_worked_ex(
                        "Example 5: Critical Reasoning Assumption Finding",
                        "Statement: 'Company sales grew by 40% after launching advertisement campaign. Therefore, the advertisement caused the growth.' What is the unstated assumption?",
                        [
                            "Step 1: Argument assumes a causal link between advertisement and sales growth.",
                            "Step 2: Unstated assumption: No other external factors (e.g. competitor bankruptcy, holiday season, product price cuts) were responsible for the sales surge."
                        ],
                        "No other external factor caused the growth."
                    )
                ],
                "formula_cheat_sheet": [
                    "Neither...nor: Verb agrees with closer subject",
                    "Subject with 'as well as': Verb agrees with first subject",
                    "Parallelism: Same grammatical form in lists",
                    "Disinterested = Impartial; Uninterested = Not interested"
                ],
                "problem_solving_tricks": [
                    "Cross out parenthetical phrases ('along with his friends') to find the true singular subject.",
                    "Check modifiers to make sure the noun doing the action immediately follows the comma."
                ],
                "common_gate_traps": [
                    "Confusing affect (verb) with effect (noun).",
                    "Pluralizing verb when subject is preceded by 'together with' or 'as well as'."
                ]
            },
            {
                "chapter_id": "ga_spatial",
                "title": "Spatial Aptitude & Pattern Folding",
                "core_concepts": """### Spatial Reasoning & Visual Cognition
Spatial aptitude tests 2D and 3D mental manipulation, cube unfolding, mirroring, and rotational symmetry.

#### 1. Paper Folding & Unfolding Rules
- Every fold creates a line of symmetry.
- When unfolding, punch holes reflect across the fold line (mirror image).
- If paper is folded $k$ times in half, a single punch hole creates $2^k$ holes in the unfolded sheet.

#### 2. Cube Construction from 2D Nets
- An unfolded cube net has 6 square faces.
- **Opposite Faces Invariant**:
  - In any straight column or row of 3 or more squares, **alternate squares are opposite each other** (separated by exactly 1 square).
  - Two opposite faces can **NEVER be adjacent** in the folded 3D cube!
- Standard T-net: Face 1 and 3 are opposite; Face 2 and 4 are opposite; The two wing flaps are opposite each other.""",
                "professors_insight": "In cube net folding problems, find the 3 pairs of opposite faces immediately using the alternate-square rule! Then inspect the four multiple-choice options. Any option showing two opposite faces adjacent to each other on the 3D cube is IMMEDIATELY eliminated!",
                "formal_theorems": [
                    "Cube Net Opposite Face Theorem: Faces separated by exactly one intervening face in a straight net sequence are opposite in the folded cube.",
                    "Unfolding Reflection Theorem: Unfolding across fold line L produces reflection symmetry with axis L."
                ],
                "socratic_probe": {
                    "question": "Can two opposite faces of a cube ever share an edge in 3D?",
                    "answer": "NO! Opposite faces are parallel in 3D Euclidean space and share ZERO edges and ZERO vertices. If a multiple-choice option shows two opposite faces touching along an edge, it is 100% physically impossible."
                },
                "subtopics": [
                    {
                        "title": "Mirror Images and Water Inversions",
                        "content": "Mirror image: Horizontal reflection (left becomes right, right becomes left; top and bottom remain unchanged). Water image: Vertical reflection across bottom axis (top becomes bottom, bottom becomes top; left and right remain unchanged)."
                    },
                    {
                        "title": "Rotational Symmetry and Mental Rotation",
                        "content": "A 2D shape rotated in plane preserves chirality (handedness). A reflection inverts chirality and cannot be obtained by pure planar rotation without flipping through the third dimension."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "2^k", "meaning": "Holes in unfolded paper after k folds", "domain": "Spatial Folding"},
                    {"symbol": "\\text{Opposite}(A, B)", "meaning": "Faces are parallel on opposite sides of 3D cube", "domain": "Cube Nets"}
                ],
                "edge_cases": [
                    "Asymmetric punch holes: Directional cuts (like triangles or L-shapes) invert orientation when unfolded across an axis.",
                    "Opposite faces in corner wings: In an offset net, the two protruding lateral wings wrap around to form opposite faces."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Cube Net Opposite Face Identification",
                        "Net has vertical strip with squares 1, 2, 3, 4. Square 5 is attached left of 2; square 6 is attached right of 3. Find opposite pairs.",
                        [
                            "Step 1: In vertical strip: alternate faces are opposite.",
                            "  Square 1 is opposite Square 3.",
                            "  Square 2 is opposite Square 4.",
                            "Step 2: The remaining two lateral wings must be opposite each other:",
                            "  Square 5 is opposite Square 6.",
                            "Step 3: Opposite pairs: (1, 3), (2, 4), (5, 6)."
                        ],
                        "Opposite pairs: (1, 3), (2, 4), (5, 6)."
                    ),
                    create_worked_ex(
                        "Example 2: Paper Folding Hole Count",
                        "A square paper is folded in half horizontally, then folded in half vertically. Two circular holes are punched through all layers. How many holes in unfolded sheet?",
                        [
                            "Step 1: Paper was folded k = 2 times.",
                            "Step 2: Each fold doubles the layers: 2^2 = 4 layers.",
                            "Step 3: 2 holes punched through 4 layers = 2 * 4 = 8 holes in unfolded sheet."
                        ],
                        "8 holes."
                    ),
                    create_worked_ex(
                        "Example 3: Disqualifying Cube Options",
                        "Faces A and B are opposite in the net. Option 1 shows a cube with A on top and B on front. Is Option 1 valid?",
                        [
                            "Step 1: In Option 1, A (top) and B (front) share a front-top edge.",
                            "Step 2: But A and B are opposite faces, which must be parallel and cannot share an edge!",
                            "Step 3: Option 1 is physically IMPOSSIBLE."
                        ],
                        "Option 1 is impossible (opposite faces cannot be adjacent)."
                    ),
                    create_worked_ex(
                        "Example 4: Water Image Reflection",
                        "Find water image of word 'MOM'.",
                        [
                            "Step 1: Water image reflects across horizontal bottom axis.",
                            "Step 2: 'M' flips vertically to become 'W'.",
                            "Step 3: 'O' flips vertically to remain 'O'.",
                            "Step 4: 'M' flips vertically to become 'W'.",
                            "Step 5: Water image is 'WOW'."
                        ],
                        "WOW."
                    ),
                    create_worked_ex(
                        "Example 5: 2D Shape Mental Rotation",
                        "Can a right-handed glove be rotated in 3D space to become a left-handed glove?",
                        [
                            "Step 1: A right-handed glove and left-handed glove are non-superimposable mirror images (chiral opposites).",
                            "Step 2: Pure 3D rigid body rotation preserves chirality.",
                            "Step 3: A right-handed glove can NEVER be rotated to become left-handed (requires reflection)."
                        ],
                        "No (chiral opposites cannot be rotated into one another)."
                    )
                ],
                "formula_cheat_sheet": [
                    "Opposite faces in net: Alternate squares in line",
                    "Opposite faces CAN NEVER be adjacent in 3D cube",
                    "Paper folding: Holes = (punches) * 2^k",
                    "Water image: Vertical reflection; Mirror image: Horizontal reflection"
                ],
                "problem_solving_tricks": [
                    "Immediately find the 3 opposite face pairs in a cube net to eliminate wrong multiple choice options in under 10 seconds.",
                    "Look for asymmetric details (like arrow directions) when tracking rotations."
                ],
                "common_gate_traps": [
                    "Selecting an option where opposite faces appear on adjacent visible sides of the cube.",
                    "Confusing mirror reflection (left-right flip) with water reflection (top-bottom flip)."
                ]
            }
        ]
    }
