"""
notes_builder_part1.py
Exhaustive IIT-Professor Lecture-Grade Textbook Notes for:
1. Engineering Mathematics & Discrete Mathematics (5 chapters)
2. Digital Logic (4 chapters)
3. Computer Organization and Architecture (5 chapters)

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

def get_math_notes():
    return {
        "subject_id": "discrete_engg_math",
        "subject_name": "Engineering Mathematics & Discrete Mathematics",
        "code": "EM-DM",
        "weightage": "15 Marks",
        "overview": "Engineering Mathematics and Discrete Mathematics form the theoretical foundation of Computer Science, carrying 15 marks in GATE CS. An IIT professor approaches this discipline not through mechanical rote memorization of truth tables and matrix operations, but from foundational first principles: algebraic structures, proof invariants, formal inference, combinatorial counting techniques, and spectral graph theory.",
        "textbook_sources": [
            "Kenneth H. Rosen - Discrete Mathematics and Its Applications (8th Ed)",
            "Gilbert Strang - Linear Algebra and Its Applications (4th Ed)",
            "Erwin Kreyszig - Advanced Engineering Mathematics (10th Ed)",
            "Sheldon Ross - A First Course in Probability (10th Ed)"
        ],
        "chapters": [
            {
                "chapter_id": "em_logic",
                "title": "Propositional & First-Order Predicate Logic",
                "core_concepts": """### Propositional and First-Order Predicate Logic: First Principles
In theoretical computer science, logic is the calculus of computation. We separate mathematical syntax from semantic interpretation.

#### 1. Propositional Connectives & Boolean Algebra
A proposition is a declarative statement that evaluates strictly to either $\\text{True } (1)$ or $\\text{False } (0)$ in the Boolean domain $\\mathbb{B} = \\{0, 1\\}$.
- **Implication ($P \\to Q$)**: Formally defined as $\\neg P \\lor Q$. It represents a directional guarantee.
  - Notice the foundational principle of *Vacuous Truth*: If the antecedent $P = 0$, the compound proposition $P \\to Q$ is unconditionally **True** regardless of $Q$.
  - The implication is falsified if and only if $P = 1$ and $Q = 0$.
- **Contrapositive Equivalence**:
  $$\\neg Q \\to \\neg P \\equiv \\neg(\\neg Q) \\lor \\neg P \\equiv Q \\lor \\neg P \\equiv \\neg P \\lor Q \\equiv P \\to Q$$
  The converse ($Q \\to P$) and inverse ($\\neg P \\to \\neg Q$) are **NOT** logically equivalent to $P \\to Q$.

#### 2. Normal Forms: Conjunctive (CNF) & Disjunctive (DNF)
- **Literal**: A propositional variable $P$ or its negation $\\neg P$.
- **Conjunctive Normal Form (CNF)**: A product of sums (conjunction of clauses):
  $$\\bigwedge_{i=1}^m \\left( \\bigvee_{j=1}^{k_i} L_{i,j} \\right)$$
  A CNF formula is satisfiable iff there exists a truth assignment making at least one literal true in every clause.
- **Disjunctive Normal Form (DNF)**: A sum of products (disjunction of minterm clauses):
  $$\\bigvee_{i=1}^m \\left( \\bigwedge_{j=1}^{k_i} L_{i,j} \\right)$$
- **Principal DNF (PDNF)** and **Principal CNF (PCNF)** provide canonical representations uniquely identifying any Boolean function.

#### 3. First-Order Logic (FOL) & Quantifier Invariants
First-order logic introduces terms, relations, functions, and quantifiers over an arbitrary non-empty universe $D$:
- **Universal Quantifier ($\\forall x P(x)$)**: Evaluates to True iff $P(x)$ holds for **every** element in domain $D$.
- **Existential Quantifier ($\\exists x P(x)$)**: Evaluates to True iff there exists at least one witness $x_0 \\in D$ such that $P(x_0) = 1$.
- **Generalized De Morgan's Duality for Quantifiers**:
  $$\\neg (\\forall x P(x)) \\equiv \\exists x \\neg P(x), \\quad \\neg (\\exists x P(x)) \\equiv \\forall x \\neg P(x)$$
- **Quantifier Commutativity & Scope Rules**:
  - $\\forall x \\forall y P(x, y) \\equiv \\forall y \\forall x P(x, y)$ (Commutative)
  - $\\exists x \\exists y P(x, y) \\equiv \\exists y \\exists x P(x, y)$ (Commutative)
  - $\\exists x \\forall y P(x, y) \\implies \\forall y \\exists x P(x, y)$ (Directional entailment; the converse is **categorically false**!)""",
                "professors_insight": "In GATE, professors deliberately craft questions where students confuse the distributive properties of quantifiers across connectives. Quantifier distribution preserves equivalence strictly when the quantifier and the connective match: $\\forall$ distributes over $\\land$, while $\\exists$ distributes over $\\lor$. If you attempt to distribute $\\forall$ over $\\lor$, you create an entailment, not an equivalence: $(\\forall x P(x)) \\lor (\\forall x Q(x)) \\models \\forall x (P(x) \\lor Q(x))$.",
                "formal_theorems": [
                    "Soundness & Completeness of Resolution: A set of propositional clauses S is unsatisfiable if and only if the empty clause Box is derivable from S via Robinson's resolution rule.",
                    "Löwenheim-Skolem Theorem: If a countable first-order theory has an infinite model, it has a model of every infinite cardinality.",
                    "Compactness Theorem: A set of first-order sentences has a model if and only if every finite subset has a model."
                ],
                "socratic_probe": {
                    "question": "Suppose domain D is the empty set. Does forall x P(x) evaluate to True or False?",
                    "answer": "Vacuously TRUE. By definition, forall x P(x) is false iff there exists an element c in D such that P(c) is false. Since no element exists in an empty domain, no counterexample can exist. Hence, it is vacuously true. Standard First-Order Logic, however, axiomatically mandates domains to be non-empty to avoid degeneracies."
                },
                "subtopics": [
                    {
                        "title": "Robinson's Resolution Refutation Algorithm",
                        "content": "Automated theorem proving in modern SAT solvers relies on Resolution. Given two clauses containing complementary literals $(A \\lor B)$ and $(\\neg A \\lor C)$, the resolution rule generates the resolvent $(B \\lor C)$. To prove that a set of premises $\\Gamma$ entails conclusion $\\psi$ (i.e. $\\Gamma \\models \\psi$), we negate the conclusion ($\\neg \\psi$), convert all formulas into CNF clauses, and apply resolution iteratively until the empty clause $\\Box$ (a contradiction) is derived. Resolution is sound and refutationally complete."
                    },
                    {
                        "title": "Rules of Valid Inference & Deduction Theorem",
                        "content": "A deductive inference is valid iff the conclusion is true in every model where all premises are true: $P_1 \\land P_2 \\land \\dots \\land P_k \\models Q$.\n1. **Modus Ponens**: $P, P \\to Q \\vdash Q$\n2. **Modus Tollens**: $\\neg Q, P \\to Q \\vdash \\neg P$\n3. **Hypothetical Syllogism**: $P \\to Q, Q \\to R \\vdash P \\to R$\n4. **Disjunctive Syllogism**: $P \\lor Q, \\neg P \\vdash Q$\n5. **Resolution**: $P \\lor Q, \\neg P \\lor R \\vdash Q \\lor R$"
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "P \\to Q", "meaning": "Material Implication (\\neg P \\lor Q)", "domain": "Propositional Calculus"},
                    {"symbol": "\\equiv", "meaning": "Semantic logical equivalence", "domain": "Metalogic"},
                    {"symbol": "\\vdash", "meaning": "Syntactic derivability in proof system", "domain": "Proof Theory"},
                    {"symbol": "\\models", "meaning": "Semantic entailment across all models", "domain": "Model Theory"},
                    {"symbol": "\\forall, \\exists", "meaning": "Universal and Existential quantifiers", "domain": "Domain D"}
                ],
                "edge_cases": [
                    "Vacuous Truth: The conditional statement 'If 0=1, then the moon is made of green cheese' is 100% logically TRUE because the antecedent is false.",
                    "Quantifier Scope Trap: In exists x (P(x) -> Q(x)), this is equivalent to (forall x P(x)) -> exists x Q(x), NOT exists x P(x) -> exists x Q(x)!"
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Rigorous Tautology Verification via False-Value Assignment",
                        "Determine whether the proposition [((P -> Q) ^ (Q -> R)) -> (P -> R)] is a tautology without constructing the 8-row truth table.",
                        [
                            "Step 1 (First Principles Assumption): Assume the entire formula is FALSE. An implication A -> B is False if and only if A = True and B = False.",
                            "Step 2 (Evaluate Consequent): Consequent (P -> R) = False requires P = 1 and R = 0.",
                            "Step 3 (Evaluate Antecedent): Antecedent ((P -> Q) ^ (Q -> R)) must be True, which demands both sub-clauses to be True:",
                            "  Sub-clause 1: P -> Q = 1. Since P = 1, this forces Q = 1.",
                            "  Sub-clause 2: Q -> R = 1. Substituting Q = 1 and R = 0 gives 1 -> 0 = 0. Contradiction!",
                            "Step 4 (Conclusion): The assumption that the proposition can be False leads to an inescapable logical contradiction. Therefore, the formula can never evaluate to False; it is universally a TAUTOLOGY."
                        ],
                        "Hypothetical Syllogism is a standard valid inference rule. Any valid inference rule structured as an implication is always a tautology in under 5 seconds."
                    ),
                    create_worked_ex(
                        "Example 2: Model Counting in Boolean Satisfiability",
                        "Compute the exact number of satisfying truth assignments (models) for the formula: (P v Q) -> (Q ^ R) over the three variables {P, Q, R}.",
                        [
                            "Step 1: Total possible interpretations in {P, Q, R} = 2^3 = 8.",
                            "Step 2: Falsification condition: Implication is False iff Antecedent (P v Q) = 1 AND Consequent (Q ^ R) = 0.",
                            "Step 3: Antecedent (P v Q) is True in 6 assignments (all except P=0, Q=0).",
                            "Step 4: Within these 6 assignments, Consequent (Q ^ R) is True iff Q=1 and R=1, which occurs for {P=0, Q=1, R=1} and {P=1, Q=1, R=1} (2 assignments).",
                            "Step 5: Therefore, the formula is FALSIFIED in 6 - 2 = 4 assignments.",
                            "Step 6: Satisfying models = Total - Falsified = 8 - 4 = 4 assignments."
                        ],
                        "Count the falsifying rows first whenever analyzing implications; it requires evaluating significantly fewer cases."
                    ),
                    create_worked_ex(
                        "Example 3: Quantifier Negation & Prenex Form",
                        "Find the negated and simplified form of the statement: forall x exists y ((P(x,y) ^ Q(x,y)) -> R(x,y)).",
                        [
                            "Step 1: Apply negation operator to outer scope: ~[forall x exists y ((P(x,y) ^ Q(x,y)) -> R(x,y))].",
                            "Step 2: Push negation through quantifiers using Generalized De Morgan: exists x forall y ~[ (P(x,y) ^ Q(x,y)) -> R(x,y) ].",
                            "Step 3: Apply the negation of an implication: ~(A -> B) == A ^ ~B.",
                            "Step 4: Here A = (P(x,y) ^ Q(x,y)) and B = R(x,y). Thus: ~(A -> B) == P(x,y) ^ Q(x,y) ^ ~R(x,y).",
                            "Step 5: Final prenex formula: exists x forall y (P(x,y) ^ Q(x,y) ^ ~R(x,y))."
                        ],
                        "Flip quantifiers (forall <-> exists) and apply ~(A -> B) == A ^ ~B directly to the matrix."
                    ),
                    create_worked_ex(
                        "Example 4: Resolution Refutation Proof",
                        "Given clause set S = {(P v Q), (~P v R), (~Q), (~R)}. Prove unsatisfiability using Robinson's resolution.",
                        [
                            "Step 1: Resolve (P v Q) with unit clause (~Q). Complementary literal Q eliminates, yielding resolvent: C1 = P.",
                            "Step 2: Resolve C1 = P with (~P v R). Complementary literal P eliminates, yielding resolvent: C2 = R.",
                            "Step 3: Resolve C2 = R with unit clause (~R). Complementary literal R eliminates, yielding the empty clause: Box.",
                            "Step 4: Derivation of Box strictly proves that clause set S is logically UNSATISFIABLE."
                        ],
                        "Always prioritize resolving unit clauses first (Unit Resolution Strategy); it shrinks clause length immediately."
                    ),
                    create_worked_ex(
                        "Example 5: Demonstrating Invalidity via Countermodel Construction",
                        "Show that the argument (exists x P(x) ^ exists x Q(x)) -> exists x (P(x) ^ Q(x)) is INVALID by constructing an explicit countermodel.",
                        [
                            "Step 1 (First Principles): An argument is invalid if we can construct a domain D and predicates P, Q where Antecedent is True but Consequent is False.",
                            "Step 2: Define domain D = {1, 2}.",
                            "Step 3: Define predicate P such that P(1) = 1, P(2) = 0. Then exists x P(x) is True (witness x=1).",
                            "Step 4: Define predicate Q such that Q(1) = 0, Q(2) = 1. Then exists x Q(x) is True (witness x=2).",
                            "Step 5: Antecedent evaluates to True ^ True = True.",
                            "Step 6: For Consequent exists x (P(x) ^ Q(x)): Check x=1 (1 ^ 0 = 0), check x=2 (0 ^ 1 = 0). Consequent is FALSE.",
                            "Step 7: Implication True -> False = False. The argument is conclusively INVALID."
                        ],
                        "Two independent existential claims do not guarantee a shared witness. Distinct existential quantifiers bind independent variables."
                    )
                ],
                "formula_cheat_sheet": [
                    "P -> Q == ~P v Q",
                    "~(P -> Q) == P ^ ~Q",
                    "Contrapositive: ~Q -> ~P == P -> Q",
                    "forall x (P(x) ^ Q(x)) == (forall x P(x)) ^ (forall x Q(x))",
                    "exists x (P(x) v Q(x)) == (exists x P(x)) v (exists x Q(x))",
                    "exists x forall y P(x, y) |= forall y exists x P(x, y) (Converse is FALSE)"
                ],
                "problem_solving_tricks": [
                    "To check if an implication is a tautology in GATE, always set the antecedent to True and consequent to False. If this forces an impossible contradiction, it is a tautology.",
                    "When negating statements with quantifiers, remember that implication turns into conjunction: ~(P -> Q) is P AND NOT Q."
                ],
                "common_gate_traps": [
                    "Assuming forall x (P(x) v Q(x)) is equivalent to (forall x P(x)) v (forall x Q(x)). It is NOT. For example, every integer is either even or odd, but not all integers are even and not all are odd.",
                    "Treating P -> Q as symmetric. P -> Q does NOT imply Q -> P."
                ]
            },
            {
                "chapter_id": "em_sets_relations",
                "title": "Sets, Relations, Functions, Posets & Lattices",
                "core_concepts": """### Sets, Relations, Functions & Lattice Theory
In Computer Science, algebraic structures provide the mathematical framework for relational databases, type systems, program analysis, and formal verification.

#### 1. Binary Relations & Properties on a Set $A$ ($|A| = n$)
A binary relation $R$ is a subset of the Cartesian product $A \\times A$ ($|A \\times A| = n^2$). Total relations = $2^{n^2}$.
- **Reflexive**: $\\forall x \\in A, (x, x) \\in R$. Count $= 2^{n(n-1)}$.
- **Irreflexive**: $\\forall x \\in A, (x, x) \\notin R$. Count $= 2^{n(n-1)}$.
- **Symmetric**: $(a, b) \\in R \\implies (b, a) \\in R$. Count $= 2^{n(n+1)/2}$.
- **Antisymmetric**: $(a, b) \\in R \\land (b, a) \\in R \\implies a = b$. Count $= 2^n \\cdot 3^{n(n-1)/2}$.
- **Asymmetric**: Irreflexive and Antisymmetric. $(a, b) \\in R \\implies (b, a) \\notin R$. Count $= 3^{n(n-1)/2}$.
- **Equivalence Relation**: Reflexive, Symmetric, and Transitive. The number of equivalence relations on a set of size $n$ is given by the **Bell Number** $B_n$.
  $$B_{n+1} = \\sum_{k=0}^n \\binom{n}{k} B_k, \\quad B_0 = 1, B_1 = 1, B_2 = 2, B_3 = 5, B_4 = 15, B_5 = 52$$

#### 2. Functions, Cardinality & Pigeonhole Principle
- **Injective (One-to-One)**: $f(a) = f(b) \\implies a = b$. Requires $|A| \\le |B|$. Count $= \\frac{m!}{(m-n)!}$ where $|A|=n, |B|=m$.
- **Surjective (Onto)**: $\\forall y \\in B, \\exists x \\in A$ such that $f(x) = y$. Requires $|A| \\ge |B|$.
  $$\\text{Count} = \\sum_{k=0}^m (-1)^k \\binom{m}{k} (m - k)^n = m! \\cdot S(n, m)$$
  where $S(n, m)$ is the Stirling Number of the Second Kind.
- **Bijective**: Both injective and surjective. $|A| = |B| = n$. Count $= n!$.

#### 3. Posets & Lattice Theory
- **Partially Ordered Set (Poset)**: A pair $(P, \\le)$ where $\\le$ is Reflexive, Antisymmetric, and Transitive.
- **Lattice**: A poset in which every pair of elements $\\{a, b\\}$ has a unique:
  - **Least Upper Bound (LUB)**, denoted $a \\lor b$ (Join / Supremum).
  - **Greatest Lower Bound (GLB)**, denoted $a \\land b$ (Meet / Infimum).
- **Distributive Lattice**: Satisfies $a \\land (b \\lor c) = (a \\land b) \\lor (a \\land c)$.
  - **Birkhoff's Theorem**: A lattice is distributive if and only if it does NOT contain the pentagon lattice $N_5$ or the diamond lattice $M_3$ as a sublattice.
- **Boolean Algebra / Complemented Distributed Lattice**: Every element has a unique complement $a'$ such that $a \\lor a' = 1$ and $a \\land a' = 0$. Every finite Boolean algebra is isomorphic to the power set lattice $(\\mathcal{P}(S), \\subseteq)$, and its element count is strictly a power of 2 ($2^k$).""",
                "professors_insight": "A classic trap IIT test setters love is asking whether a given poset is a lattice. Students often only check if the top and bottom elements exist. That is necessary for a bounded lattice, but NOT sufficient! A poset is a lattice ONLY IF *every* arbitrary pair has a unique LUB and unique GLB. If two elements have two minimal upper bounds (neither less than the other), it is NOT a lattice.",
                "formal_theorems": [
                    "Fundamental Theorem of Equivalence Relations: Every equivalence relation R on a set A induces a unique partition of A into pairwise disjoint equivalence classes whose union is A.",
                    "Birkhoff's Representation Theorem: Every finite distributive lattice is isomorphic to the lattice of lower sets of its poset of join-irreducible elements.",
                    "Dedekind's Modular Lattice Criterion: A lattice is modular if and only if it does not contain the pentagon lattice N_5 as a sublattice."
                ],
                "socratic_probe": {
                    "question": "Can a finite Boolean algebra contain 6 elements?",
                    "answer": "No! By Stone's representation theorem for Boolean algebras, any finite Boolean algebra is isomorphic to the power set of some finite set of size k. Consequently, the cardinality must be strictly 2^k (1, 2, 4, 8, 16, ...). Since 6 is not a power of 2, no 6-element Boolean algebra can ever exist."
                },
                "subtopics": [
                    {
                        "title": "Hasse Diagrams & Topological Sorts of Posets",
                        "content": "A Hasse diagram is a transitively reduced directed acyclic graph drawn with transitive and reflexive edges omitted, oriented bottom-to-top. A topological sort of a finite poset $(P, \\le)$ is a linear extension: a total ordering that respects the partial order. The number of linear extensions is a fundamental measure of poset complexity and correlates with comparison-based sorting lower bounds."
                    },
                    {
                        "title": "Group Theory & Lagrange's Theorem",
                        "content": "A group $(G, \\ast)$ satisfies Closure, Associativity, Identity, and Inverses. If commutative, it is an Abelian group. Lagrange's Theorem states that for any finite group $G$ and subgroup $H$, the order of $H$ divides the order of $G$: $|H| \\mid |G|$. Consequently, the order of any element $g \\in G$ divides $|G|$, which proves Fermat's Little Theorem and Euler's Totient Theorem as direct corollaries."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "B_n", "meaning": "n-th Bell number (number of equivalence relations)", "domain": "\\mathbb{N}"},
                    {"symbol": "S(n, k)", "meaning": "Stirling number of the second kind", "domain": "\\mathbb{N}"},
                    {"symbol": "a \\lor b", "meaning": "Join (Least Upper Bound / LUB)", "domain": "Lattice Theory"},
                    {"symbol": "a \\land b", "meaning": "Meet (Greatest Lower Bound / GLB)", "domain": "Lattice Theory"},
                    {"symbol": "|H| \\mid |G|", "meaning": "Subgroup order divides group order", "domain": "Abstract Algebra"}
                ],
                "edge_cases": [
                    "Empty Relation on empty set: Empty relation is reflexive, symmetric, antisymmetric, transitive, and equivalence on emptyset.",
                    "Divisibility Poset: (D_n, |) where D_n is set of divisors of n ordered by divisibility. It is a Boolean algebra iff n is square-free (product of distinct primes)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Counting Equivalence Relations via Bell Numbers",
                        "Calculate the exact number of equivalence relations on a set with 5 elements: A = {1, 2, 3, 4, 5}.",
                        [
                            "Step 1: The number of equivalence relations on an n-element set equals the Bell number B_n.",
                            "Step 2: Use the Bell triangle recurrence: B_0 = 1, B_1 = 1.",
                            "Step 3: B_2 = C(1,0)B_0 + C(1,1)B_1 = 1(1) + 1(1) = 2.",
                            "Step 4: B_3 = C(2,0)B_0 + C(2,1)B_1 + C(2,2)B_2 = 1(1) + 2(1) + 1(2) = 5.",
                            "Step 5: B_4 = C(3,0)B_0 + C(3,1)B_1 + C(3,2)B_2 + C(3,3)B_3 = 1(1) + 3(1) + 3(2) + 1(5) = 1 + 3 + 6 + 5 = 15.",
                            "Step 6: B_5 = C(4,0)B_0 + C(4,1)B_1 + C(4,2)B_2 + C(4,3)B_3 + C(4,4)B_4 = 1(1) + 4(1) + 6(2) + 4(5) + 1(15) = 1 + 4 + 12 + 20 + 15 = 52.",
                            "Step 7: Total equivalence relations = 52."
                        ],
                        "Memorize the first six Bell numbers for GATE: 1, 1, 2, 5, 15, 52."
                    ),
                    create_worked_ex(
                        "Example 2: Counting Relations with Specific Properties",
                        "For a set A with n = 4 elements, how many relations are Symmetric AND Antisymmetric?",
                        [
                            "Step 1 (First Principles): Relation R on A x A (16 pairs).",
                            "Step 2: Diagonal pairs (a, a): 4 pairs. Can each pair be in R? Yes, for symmetric (a=a) and antisymmetric (a=a). Choice = 2 per diagonal element. Total diagonal choices = 2^4 = 16.",
                            "Step 3: Off-diagonal pairs { (a, b), (b, a) }: C(4, 2) = 6 pairs. If (a, b) in R, symmetric demands (b, a) in R. But antisymmetric demands that if both are in R, a=b (impossible since a != b).",
                            "Step 4: Therefore, NO off-diagonal pair can be in R. The only valid assignment is that neither is chosen (1 choice per off-diagonal pair).",
                            "Step 5: Total relations = 2^4 * 1^6 = 16."
                        ],
                        "A relation that is both symmetric and antisymmetric can ONLY contain diagonal pairs: Count = 2^n."
                    ),
                    create_worked_ex(
                        "Example 3: Surjective (Onto) Functions via Inclusion-Exclusion",
                        "Find the number of onto functions from set A (|A| = 5) to set B (|B| = 3).",
                        [
                            "Step 1: Total functions from A to B = m^n = 3^5 = 243.",
                            "Step 2: Apply Stirling number of 2nd kind formula: Onto count = m! * S(n, m) or via Principle of Inclusion-Exclusion (PIE):",
                            "  Count = 3^5 - C(3,1)*(3-1)^5 + C(3,2)*(3-2)^5 - C(3,3)*(3-3)^5",
                            "Step 3: 3^5 = 243.",
                            "Step 4: - 3 * (2^5) = - 3 * 32 = - 96.",
                            "Step 5: + 3 * (1^5) = + 3 * 1 = + 3.",
                            "Step 6: Onto Count = 243 - 96 + 3 = 150."
                        ],
                        "Onto functions formula: m^n - C(m,1)(m-1)^n + C(m,2)(m-2)^n - ... For 5 to 3: 243 - 96 + 3 = 150."
                    ),
                    create_worked_ex(
                        "Example 4: Testing Lattice and Distributivity in Divisibility Poset",
                        "Consider the poset (D_30, |) where D_30 is the set of positive divisors of 30 ordered by divisibility. Is it a Boolean algebra?",
                        [
                            "Step 1: Prime factorization of 30 = 2 * 3 * 5. Notice 30 is square-free (all prime exponents are 1).",
                            "Step 2: Divisors count = (1+1)(1+1)(1+1) = 8 elements: {1, 2, 3, 5, 6, 10, 15, 30}.",
                            "Step 3: Join a v b = LCM(a, b), Meet a ^ b = GCD(a, b).",
                            "Step 4: Every square-free integer n = p_1 * p_2 * ... * p_k induces a divisibility lattice isomorphic to the power set P({p_1, ..., p_k}).",
                            "Step 5: Since it is isomorphic to P({2, 3, 5}), it is distributive and every element has a unique complement (x' = 30 / x).",
                            "Step 6: Thus, (D_30, |) is unconditionally a BOOLEAN ALGEBRA."
                        ],
                        "(D_n, |) is a Boolean algebra if and only if n is square-free. Divisor count must be 2^k."
                    ),
                    create_worked_ex(
                        "Example 5: Detecting Non-Lattice Structures",
                        "Poset has elements {a, b, c, d, e, f}. Relations: a < c, a < d, b < c, b < d, c < e, d < e, c < f, d < f. Determine if this poset is a lattice.",
                        [
                            "Step 1: Check LUB for pair {a, b}. Upper bounds of {a, b} are {c, d, e, f}.",
                            "Step 2: Minimal upper bounds among {c, d, e, f} are both 'c' and 'd'.",
                            "Step 3: For LUB to exist, there must be a UNIQUE least element among all upper bounds. Here, neither c <= d nor d <= c.",
                            "Step 4: Thus, LUB(a, b) does NOT exist.",
                            "Step 5: The poset FAILS the lattice condition."
                        ],
                        "If two elements share multiple minimal upper bounds with no single least upper bound, the poset is never a lattice."
                    )
                ],
                "formula_cheat_sheet": [
                    "Total relations on set of size n: 2^{n^2}",
                    "Reflexive relations: 2^{n(n-1)}",
                    "Symmetric relations: 2^{n(n+1)/2}",
                    "Antisymmetric relations: 2^n * 3^{n(n-1)/2}",
                    "Symmetric & Antisymmetric: 2^n",
                    "Equivalence relations on size n: Bell number B_n",
                    "Surjective functions (n to m): sum_{k=0}^m (-1)^k C(m, k) (m-k)^n"
                ],
                "problem_solving_tricks": [
                    "An equivalence relation partition of size n into k non-empty subsets equals Stirling number S(n, k). Total equivalence relations equals sum of S(n, k) for k=1..n = Bell number B_n.",
                    "If n is not a power of 2, it can NEVER be a Boolean algebra."
                ],
                "common_gate_traps": [
                    "Confusing asymmetric with antisymmetric: Asymmetric relations are strictly irreflexive (no diagonal elements allowed), while antisymmetric relations allow diagonal elements.",
                    "Assuming every bounded poset is a lattice. Boundedness just means top and bottom elements exist; internal elements can still lack unique LUB/GLB."
                ]
            },
            {
                "chapter_id": "em_combinatorics",
                "title": "Combinatorics, Recurrences & Generating Functions",
                "core_concepts": """### Advanced Combinatorics & Generating Functions
An IIT-level foundation in combinatorics is grounded in algebraic generating functions and combinatorial proof identities rather than blind formula memorization.

#### 1. Fundamental Principles of Counting
- **Rule of Sum (Disjoint Unions)**: $|A \\cup B| = |A| + |B|$ when $A \\cap B = \\emptyset$.
- **Rule of Product (Cartesian Product)**: $|A \\times B| = |A| \\times |B|$.
- **Pigeonhole Principle (Generalized Dirichlet Principle)**:
  If $N$ objects are placed into $k$ boxes, at least one box must contain at least:
  $$\\left\\lceil \\frac{N}{k} \\right\\rceil \\text{ objects}$$
  To guarantee that at least one box contains $m$ objects, minimum objects required $= k(m - 1) + 1$.

#### 2. Permutations, Combinations & Multiset Partitions
- **Permutations with Repetition**: Distributing $n$ objects with multiplicities $n_1, n_2, \\dots, n_k$:
  $$\\frac{n!}{n_1! \\, n_2! \\, \\dots \\, n_k!}$$
- **Stars and Bars Theorem (Non-Negative Integer Solutions)**:
  Number of solutions to $x_1 + x_2 + \\dots + x_k = n$ where $x_i \\ge 0$:
  $$\\binom{n + k - 1}{k - 1} = \\binom{n + k - 1}{n}$$
  For strictly positive integer solutions ($x_i \\ge 1$):
  $$\\binom{n - 1}{k - 1}$$

#### 3. Recurrence Relations & Generating Functions
- **Linear Homogeneous Recurrence Relations with Constant Coefficients (LHRRWCC)**:
  $$a_n = c_1 a_{n-1} + c_2 a_{n-2} + \\dots + c_k a_{n-k}$$
  Characteristic Equation: $r^k - c_1 r^{k-1} - \\dots - c_k = 0$.
  - Distinct roots $r_1, r_2$: $a_n = A r_1^n + B r_2^n$.
  - Repeated root $r$ of multiplicity $m$: $a_n = (A_0 + A_1 n + \\dots + A_{m-1} n^{m-1}) r^n$.
- **Ordinary Generating Functions (OGF)**:
  $$G(x) = \\sum_{n=0}^\\infty a_n x^n$$
  - Geometric series: $\\frac{1}{1 - x} = \\sum_{n=0}^\\infty x^n$.
  - Binomial series: $\\frac{1}{(1 - x)^k} = \\sum_{n=0}^\\infty \\binom{n + k - 1}{n} x^n$.""",
                "professors_insight": "When solving non-homogeneous recurrences $a_n = c a_{n-1} + f(n)$, students frequently make algebraic errors in finding particular solutions. If $f(n)$ contains a term that matches a characteristic root $r^n$, your trial solution MUST be multiplied by $n^s$, where $s$ is the multiplicity of $r$.",
                "formal_theorems": [
                    "Principle of Inclusion-Exclusion (PIE): |A_1 U A_2 U ... U A_n| = sum |A_i| - sum |A_i ^ A_j| + ... + (-1)^{n-1} |A_1 ^ ... ^ A_n|.",
                    "Derangement Theorem: The number of permutations of n elements with zero fixed points is D_n = n! sum_{k=0}^n (-1)^k / k! approx floor(n! / e + 0.5).",
                    "Catalan Number Theorem: The n-th Catalan number C_n = (1/(n+1)) * binom(2n, n) counts valid parenthesis sequences, BSTs with n keys, and triangulations of convex (n+2)-gons."
                ],
                "socratic_probe": {
                    "question": "Why does the number of structurally unique Binary Search Trees with n keys exactly equal the n-th Catalan number C_n?",
                    "answer": "Let root be the i-th key (1 <= i <= n). By the BST property, all keys less than i must go to the left subtree (i - 1 keys), and all keys greater must go to the right subtree (n - i keys). This gives the exact convolution recurrence: C_n = sum_{i=1}^n C_{i-1} * C_{n-i}, with C_0 = 1. This recurrence uniquely characterizes the Catalan numbers."
                },
                "subtopics": [
                    {
                        "title": "Derangements and Fixed Point Theory",
                        "content": "A derangement is a permutation of $n$ elements where no element appears in its original position ($\\forall i, \\sigma(i) \\ne i$). The derangement recurrence is $D_n = (n - 1)(D_{n-1} + D_{n-2})$ with base cases $D_1 = 0, D_2 = 1$. The ratio $D_n / n! \\to 1/e \\approx 0.367879$ as $n \\to \\infty$."
                    },
                    {
                        "title": "Catalan Numbers and Dyck Paths",
                        "content": "Catalan numbers $C_n = \\frac{1}{n+1} \\binom{2n}{n}$ sequence: $1, 1, 2, 5, 14, 42, 132, 429$. They enumerate: 1. Structurally unique BSTs with $n$ keys. 2. Well-formed parenthesis expressions with $n$ pairs. 3. Full binary trees with $n$ internal nodes ($n+1$ leaves). 4. Non-crossing monotonic paths across an $n \\times n$ grid."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "C_n", "meaning": "n-th Catalan Number: (1/(n+1)) * binom(2n, n)", "domain": "\\mathbb{N}"},
                    {"symbol": "D_n", "meaning": "Number of derangements of n elements", "domain": "\\mathbb{N}"},
                    {"symbol": "binom(n, k)", "meaning": "Binomial coefficient: n! / (k! * (n-k)!)", "domain": "\\mathbb{N}"}
                ],
                "edge_cases": [
                    "Zero Stars and Bars: When n < 0, solutions count is strictly 0.",
                    "Derangements Base: D_0 = 1 (empty set permutation is vacuously a derangement), D_1 = 0, D_2 = 1, D_3 = 2, D_4 = 9, D_5 = 44."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Stars and Bars with Upper Bound Constraints",
                        "Find the number of non-negative integer solutions to x1 + x2 + x3 = 15 subject to x1 <= 5, x2 >= 0, x3 >= 0.",
                        [
                            "Step 1: Total unconstrained non-negative integer solutions: n = 15, k = 3.",
                            "  Total = C(15 + 3 - 1, 3 - 1) = C(17, 2) = (17 * 16) / 2 = 136.",
                            "Step 2: Define condition violating constraint: x1 >= 6.",
                            "Step 3: Let x1' = x1 - 6 >= 0. Equation becomes: (x1' + 6) + x2 + x3 = 15 => x1' + x2 + x3 = 9.",
                            "Step 4: Number of violating solutions = C(9 + 3 - 1, 3 - 1) = C(11, 2) = (11 * 10) / 2 = 55.",
                            "Step 5: Valid solutions = Total - Violating = 136 - 55 = 81."
                        ],
                        "Total - Violating: C(17, 2) - C(11, 2) = 136 - 55 = 81."
                    ),
                    create_worked_ex(
                        "Example 2: Pigeonhole Principle Minimum Object Guarantee",
                        "A box contains 10 red, 15 blue, and 20 green balls. What is the minimum number of balls chosen blindly to guarantee at least 8 balls of the same color?",
                        [
                            "Step 1 (Pigeonhole formulation): Boxes (pigeonholes) k = 3 colors {Red, Blue, Green}. Target m = 8 balls.",
                            "Step 2 (Worst-Case Analysis): Pick the maximum possible balls without satisfying the condition (i.e. pick m - 1 = 7 balls of each color).",
                            "  Red: min(10, 7) = 7 balls.",
                            "  Blue: min(15, 7) = 7 balls.",
                            "  Green: min(20, 7) = 7 balls.",
                            "Step 3: Total balls collected in worst-case state = 7 + 7 + 7 = 21 balls.",
                            "Step 4: The next ball selected MUST be the 8th ball of one of the three colors.",
                            "Step 5: Minimum required = 21 + 1 = 22 balls."
                        ],
                        "Sum of (m - 1) for all categories + 1 = 3*(7) + 1 = 22."
                    ),
                    create_worked_ex(
                        "Example 3: Solving Second-Order Recurrence Relations",
                        "Solve the recurrence a_n = 5 a_{n-1} - 6 a_{n-2} with initial conditions a_0 = 1, a_1 = 4.",
                        [
                            "Step 1: Characteristic equation: r^2 - 5r + 6 = 0.",
                            "Step 2: Factor: (r - 2)(r - 3) = 0 => Roots r1 = 2, r2 = 3.",
                            "Step 3: General solution: a_n = A * 2^n + B * 3^n.",
                            "Step 4: Apply base condition a_0 = 1: A * 2^0 + B * 3^0 = A + B = 1.",
                            "Step 5: Apply base condition a_1 = 4: A * 2^1 + B * 3^1 = 2A + 3B = 4.",
                            "Step 6: Multiply (4) by 2: 2A + 2B = 2. Subtract from (5): B = 2. Then A = 1 - 2 = -1.",
                            "Step 7: Exact closed-form solution: a_n = 2 * 3^n - 2^n."
                        ],
                        "Roots 2 and 3: a_n = 2 * 3^n - 2^n. Verify n=2: 5(4) - 6(1) = 14; formula: 2(9) - 4 = 14. Perfect!"
                    ),
                    create_worked_ex(
                        "Example 4: Derangement Calculation",
                        "Five letters are placed randomly into five addressed envelopes. Find the probability that NO letter goes into its correct envelope.",
                        [
                            "Step 1: Total possible random assignments = 5! = 120.",
                            "Step 2: Number of zero-match assignments = Derangements D_5.",
                            "Step 3: Calculate D_5: D_1 = 0, D_2 = 1, D_3 = 2, D_4 = 9.",
                            "  D_5 = (5 - 1) * (D_4 + D_3) = 4 * (9 + 2) = 4 * 11 = 44.",
                            "Step 4: Probability = D_5 / 5! = 44 / 120 = 11 / 30 approx 0.3667."
                        ],
                        "D_5 = 44. Probability = 44 / 120 = 11/30."
                    ),
                    create_worked_ex(
                        "Example 5: Counting Unique Binary Search Trees (Catalan Numbers)",
                        "How many structurally unique Binary Search Trees can be formed using 4 distinct keys?",
                        [
                            "Step 1: The number of structurally unique BSTs with n keys equals the n-th Catalan number C_n.",
                            "Step 2: Formula: C_n = (1 / (n + 1)) * binom(2n, n).",
                            "Step 3: For n = 4: C_4 = (1 / 5) * binom(8, 4).",
                            "Step 4: Calculate binom(8, 4) = (8 * 7 * 6 * 5) / (4 * 3 * 2 * 1) = 70.",
                            "Step 5: C_4 = 70 / 5 = 14.",
                            "Step 6: Total unique BSTs = 14."
                        ],
                        "Catalan sequence: 1, 1, 2, 5, 14, 42. For n=4, answer is 14."
                    )
                ],
                "formula_cheat_sheet": [
                    "Non-negative solutions x_1+...+x_k = n: C(n + k - 1, k - 1)",
                    "Positive solutions x_1+...+x_k = n: C(n - 1, k - 1)",
                    "Pigeonhole principle: ceil(N / k)",
                    "Derangements D_n = (n - 1)(D_{n-1} + D_{n-2})",
                    "Catalan C_n = (1 / (n + 1)) * C(2n, n)"
                ],
                "problem_solving_tricks": [
                    "For Stars and Bars with constraints x_i >= c, substitute y_i = x_i - c >= 0 and subtract k*c from the right-hand sum.",
                    "If a problem asks for BSTs with n unlabeled nodes, it's Catalan C_n. If the nodes are labeled with distinct keys, the answer is still C_n (because for any binary tree shape, there is a UNIQUE BST labeling!). If it asks for arbitrary binary trees with labeled nodes, it is C_n * n!."
                ],
                "common_gate_traps": [
                    "Confusing unlabeled binary trees with labeled binary trees: Unlabeled binary trees = C_n; Distinct key BSTs = C_n; Arbitrary labeled binary trees = C_n * n!.",
                    "Applying stars and bars to positive integer solutions without reducing sum by k."
                ]
            },
            {
                "chapter_id": "em_graph_theory",
                "title": "Graph Theory, Planarity & Coloring",
                "core_concepts": """### Graph Theory: Structural Invariants & Planarity
Graphs model relational connectivity, networks, scheduling dependencies, and distributed systems.

#### 1. Fundamental Graph Invariants
- **Handshaking Lemma**: For any undirected graph $G = (V, E)$:
  $$\\sum_{v \\in V} \\deg(v) = 2 |E|$$
  *Corollary*: The number of vertices of odd degree is ALWAYS even.
- **Dirac's & Ore's Hamiltonian Theorems**:
  - **Dirac's Theorem**: If $|V| \\ge 3$ and $\\deg(v) \\ge |V| / 2$ for all $v$, $G$ is Hamiltonian.
  - **Ore's Theorem**: If $\\deg(u) + \\deg(v) \\ge |V|$ for every non-adjacent pair $(u, v)$, $G$ is Hamiltonian.
- **Eulerian Circuit & Path Criterion**:
  - Circuit: Connected graph with **every** vertex having an even degree.
  - Path: Connected graph with **exactly zero or two** vertices of odd degree.

#### 2. Trees, Connectivity & Spanning Forests
- A tree on $n$ vertices has strictly $n - 1$ edges and no simple cycles.
- **Cayley's Formula**: The number of labeled spanning trees on a complete graph $K_n$ is:
  $$\\tau(K_n) = n^{n - 2}$$

#### 3. Planar Graphs & Kuratowski's Theorem
- A graph is planar iff it can be drawn in the plane without crossing edges.
- **Euler's Formula for Planar Graphs**: For any connected planar graph with $V$ vertices, $E$ edges, and $R$ faces (regions):
  $$V - E + R = 2$$
- **Edge Bounds for Simple Planar Graphs**:
  - Since every region is bounded by at least 3 edges ($2E \\ge 3R$):
    $$E \\le 3V - 6 \\quad (\\text{for } V \\ge 3)$$
  - For bipartite / triangle-free planar graphs ($2E \\ge 4R$):
    $$E \\le 2V - 4 \\quad (\\text{for } V \\ge 3)$$
- **Kuratowski's & Wagner's Theorems**: A graph is planar if and only if it does NOT contain a subgraph that is homeomorphic to (or has a minor isomorphic to) $K_5$ (complete graph on 5 vertices) or $K_{3,3}$ (complete bipartite utility graph).

#### 4. Vertex Coloring & Chromatic Number $\\chi(G)$
- $\\chi(G)$ is the minimum colors needed such that no adjacent vertices share a color.
- Bipartite graphs $\\iff \\chi(G) \\le 2 \\iff$ Contains NO odd-length cycles.
- **Four Color Theorem (Appel-Haken)**: For every planar graph, $\\chi(G) \\le 4$.""",
                "professors_insight": "In GATE, professors often ask if $E \\le 3V - 6$ guarantees planarity. No! $E \\le 3V - 6$ is a NECESSARY condition for planarity, but NOT a sufficient one. For instance, the Petersen graph has $V = 10, E = 15$. Here $15 \\le 3(10) - 6 = 24$ holds, yet the Petersen graph is famously non-planar because it contains a $K_{3,3}$ minor!",
                "formal_theorems": [
                    "Euler's Planar Polyhedral Formula: In any connected planar graph embedded in the plane, V - E + R = 2.",
                    "Kuratowski's Theorem: A finite graph is planar if and only if it contains no subgraph homeomorphic to K_5 or K_{3,3}.",
                    "Brook's Theorem: For any connected graph G that is neither an odd cycle nor a complete graph, chi(G) <= Delta(G), where Delta(G) is the maximum vertex degree."
                ],
                "socratic_probe": {
                    "question": "Can a self-complementary graph exist on 8 vertices?",
                    "answer": "A self-complementary graph is isomorphic to its complement G'. Total edges in complete graph K_n is n(n-1)/2. For G and G' to be isomorphic, they must share edges equally: |E(G)| = n(n-1)/4. For |E| to be an integer, n(n-1) must be divisible by 4, which holds iff n equiv 0 or 1 (mod 4). For n=8, 8(7)/4 = 14 (an integer!). Thus, yes, self-complementary graphs exist for n=8."
                },
                "subtopics": [
                    {
                        "title": "Bipartite Graphs and 2-Colorability",
                        "content": "A graph $G$ is bipartite if its vertex set can be partitioned into two disjoint sets $V_1, V_2$ such that every edge connects a vertex in $V_1$ to $V_2$. Kőnig's Theorem establishes that a graph is bipartite if and only if it contains NO odd-length cycles. Testing bipartiteness is performed in $O(V + E)$ time using BFS or DFS 2-coloring."
                    },
                    {
                        "title": "Vertex Cut, Edge Cut & Menger's Theorem",
                        "content": "A vertex cut (or edge cut) is a set of vertices (or edges) whose removal disconnects the graph or leaves a trivial single vertex. Vertex connectivity $\\kappa(G)$ and edge connectivity $\\lambda(G)$ satisfy Whitney's inequality: $\\kappa(G) \\le \\lambda(G) \\le \\delta(G)$, where $\\delta(G)$ is the minimum vertex degree. Menger's Theorem proves that the minimum size of an $s-t$ cut equals the maximum number of pairwise internally disjoint paths between $s$ and $t$."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "\\chi(G)", "meaning": "Chromatic number (minimum vertex colors)", "domain": "\\mathbb{N}"},
                    {"symbol": "\\tau(G)", "meaning": "Number of spanning trees of graph G", "domain": "\\mathbb{N}"},
                    {"symbol": "\\kappa(G), \\lambda(G)", "meaning": "Vertex and Edge connectivity", "domain": "\\mathbb{N}"},
                    {"symbol": "K_n, K_{m,n}", "meaning": "Complete graph and Complete bipartite graph", "domain": "Graph Families"}
                ],
                "edge_cases": [
                    "Disconnected Planar Graph: If a planar graph has k connected components, Euler's formula becomes: V - E + R = k + 1.",
                    "Triangle-Free Planar Graph: For girth >= 4, edge bound tightens to: E <= 2V - 4."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Connected Components from Handshaking Lemma",
                        "A simple graph has 20 vertices. 10 vertices have degree 4, and 10 vertices have degree 2. How many edges does the graph have?",
                        [
                            "Step 1: Apply the Handshaking Lemma: sum_{v in V} deg(v) = 2 |E|.",
                            "Step 2: Sum of degrees = (10 * 4) + (10 * 2) = 40 + 20 = 60.",
                            "Step 3: 2 |E| = 60 => |E| = 30 edges."
                        ],
                        "Sum of degrees / 2 = (40 + 20) / 2 = 30 edges."
                    ),
                    create_worked_ex(
                        "Example 2: Planar Graph Region Count via Euler's Formula",
                        "A connected planar simple graph has 12 vertices and divides the plane into 8 regions. Find the number of edges.",
                        [
                            "Step 1: State Euler's planar formula: V - E + R = 2.",
                            "Step 2: Substitute given values: V = 12, R = 8.",
                            "Step 3: 12 - E + 8 = 2.",
                            "Step 4: 20 - E = 2 => E = 18 edges."
                        ],
                        "E = V + R - 2 = 12 + 8 - 2 = 18."
                    ),
                    create_worked_ex(
                        "Example 3: Disproving Planarity via Edge Inequality",
                        "Show that the complete bipartite graph K_{3,3} is non-planar using first principles.",
                        [
                            "Step 1: K_{3,3} has V = 3 + 3 = 6 vertices and E = 3 * 3 = 9 edges.",
                            "Step 2: K_{3,3} is bipartite, which means it contains NO odd cycles. Therefore, its shortest cycle (girth) is at least 4.",
                            "Step 3: Every region must be bounded by at least 4 edges: 2E >= 4R => R <= E / 2.",
                            "Step 4: Substitute into Euler's formula V - E + R = 2 => V - E + E/2 >= 2 => E <= 2V - 4.",
                            "Step 5: Compute upper bound for V = 6: 2(6) - 4 = 12 - 4 = 8 edges.",
                            "Step 6: But K_{3,3} has E = 9 edges! Since 9 > 8, K_{3,3} violates the planarity bound. It is strictly NON-PLANAR."
                        ],
                        "For triangle-free planar graphs: E <= 2V - 4. For V=6, max E = 8. Since K_{3,3} has 9 edges, it is non-planar."
                    ),
                    create_worked_ex(
                        "Example 4: Cayley's Formula for Spanning Trees",
                        "How many labeled spanning trees exist for a complete graph with 5 vertices K_5?",
                        [
                            "Step 1: Apply Cayley's Theorem: tau(K_n) = n^{n - 2}.",
                            "Step 2: Substitute n = 5: tau(K_5) = 5^{5 - 2} = 5^3 = 125.",
                            "Step 3: Exactly 125 unique labeled spanning trees exist."
                        ],
                        "tau(K_n) = n^{n-2}. For n=5: 5^3 = 125."
                    ),
                    create_worked_ex(
                        "Example 5: Chromatic Number of Special Graph",
                        "Find the chromatic number of the wheel graph W_6 (a 5-vertex cycle connected to a central hub vertex).",
                        [
                            "Step 1: Outer cycle is C_5 (odd cycle of length 5).",
                            "Step 2: An odd cycle requires exactly 3 colors: chi(C_5) = 3.",
                            "Step 3: The central hub vertex is adjacent to every vertex on the outer cycle.",
                            "Step 4: Therefore, the hub cannot share any color used on C_5.",
                            "Step 5: chi(W_6) = chi(C_5) + 1 = 3 + 1 = 4 colors."
                        ],
                        "Wheel graph W_n with odd cycle base requires 4 colors; with even cycle base requires 3 colors."
                    )
                ],
                "formula_cheat_sheet": [
                    "Handshaking lemma: sum deg(v) = 2E",
                    "Euler's formula: V - E + R = 2 (connected planar)",
                    "Simple planar edge bound: E <= 3V - 6",
                    "Bipartite planar edge bound: E <= 2V - 4",
                    "Spanning trees on K_n: n^{n - 2}",
                    "Complete graph edges: n(n - 1) / 2"
                ],
                "problem_solving_tricks": [
                    "If a graph contains an odd cycle, it cannot be 2-colorable and cannot be bipartite.",
                    "To prove non-planarity, look for K_5 or K_{3,3} subgraphs / minors."
                ],
                "common_gate_traps": [
                    "Applying E <= 3V - 6 to bipartite graphs (must use E <= 2V - 4!).",
                    "Assuming every graph with E <= 3V - 6 is planar (Petersen graph has E <= 3V - 6 but is NOT planar)."
                ]
            },
            {
                "chapter_id": "em_linear_algebra",
                "title": "Linear Algebra, Calculus & Probability",
                "core_concepts": """### Linear Algebra, Vector Spaces & Probability
This chapter ties together matrix transformations, spectral decomposition, calculus optimization, and probabilistic foundations for GATE CS.

#### 1. Matrices, Rank & Systems of Linear Equations
- **Rank of a Matrix ($\\rho(A)$)**: Maximum number of linearly independent row or column vectors.
- **System of Equations $Ax = b$**:
  - Let $[A | b]$ be the augmented matrix.
  - Consistent iff $\\rho(A) = \\rho([A | b])$.
    - Unique Solution: $\\rho(A) = \\rho([A | b]) = n$ (number of unknowns).
    - Infinite Solutions: $\\rho(A) = \\rho([A | b]) < n$. Degrees of freedom $= n - \\rho(A)$.
  - Inconsistent (No Solution): $\\rho(A) < \\rho([A | b])$.

#### 2. Eigenvalues, Eigenvectors & Cayley-Hamilton Theorem
- Characteristic equation: $\\det(A - \\lambda I) = 0$.
- **Fundamental Spectral Properties**:
  - $\\sum \\lambda_i = \\text{Trace}(A)$ (sum of principal diagonal elements).
  - $\\prod \\lambda_i = \\det(A)$.
  - Eigenvalues of triangular and diagonal matrices are simply the diagonal entries.
  - Symmetric matrices ($A = A^T$) have strictly **real eigenvalues** and orthogonal eigenvectors.
- **Cayley-Hamilton Theorem**: Every square matrix satisfies its own characteristic equation:
  $$p(\\lambda) = 0 \\implies p(A) = 0$$
  Enables reducing high matrix powers $A^k$ and computing $A^{-1}$ systematically.

#### 3. Calculus: Mean Value Theorems & Maxima/Minima
- **Rolle's Theorem**: If $f(x)$ is continuous on $[a, b]$, differentiable on $(a, b)$, and $f(a) = f(b)$, then $\\exists c \\in (a, b)$ such that $f'(c) = 0$.
- **Lagrange's Mean Value Theorem (LMVT)**:
  $$f'(c) = \\frac{f(b) - f(a)}{b - a} \\quad \\text{for some } c \\in (a, b)$$
- **Local Extrema**: For $f(x)$, $f'(c) = 0$. If $f''(c) > 0 \\implies$ Local Minimum; if $f''(c) < 0 \\implies$ Local Maximum.

#### 4. Probability: Bayes' Theorem & Distributions
- **Conditional Probability**: $P(A \\mid B) = \\frac{P(A \\cap B)}{P(B)}$.
- **Bayes' Theorem**:
  $$P(B_i \\mid A) = \\frac{P(A \\mid B_i) P(B_i)}{\\sum_{j=1}^k P(A \\mid B_j) P(B_j)}$$
- **Distributions**:
  - Binomial: $P(X = k) = \\binom{n}{k} p^k (1-p)^{n-k}$. Mean $= np$, Var $= np(1-p)$.
  - Poisson: $P(X = k) = \\frac{e^{-\\lambda} \\lambda^k}{k!}$. Mean $= \\lambda$, Var $= \\lambda$.
  - Exponential (Memoryless): $P(X > s + t \\mid X > s) = P(X > t)$.""",
                "professors_insight": "In GATE Linear Algebra, calculating $A^{50}$ directly is impossible. The IIT professor expects you to use the Cayley-Hamilton theorem to express $A^2$ as a linear combination of $A$ and $I$, or diagonalize $A = P D P^{-1}$ so that $A^k = P D^k P^{-1}$. Always check the trace and determinant first!",
                "formal_theorems": [
                    "Cayley-Hamilton Theorem: Every square matrix A in M_n(F) satisfies its characteristic polynomial: det(A - lambda I) = 0 => p(A) = O.",
                    "Rank-Nullity Theorem: For linear transformation T: V -> W, dim(V) = rank(T) + nullity(T).",
                    "Law of Total Expectation (Adam's Law): E[X] = E[E[X | Y]]."
                ],
                "socratic_probe": {
                    "question": "If a 3x3 matrix has eigenvalues 1, 2, 3, what is the determinant of A^2 - 2A + I?",
                    "answer": "By the Spectral Mapping Theorem, if lambda is an eigenvalue of A, then f(lambda) is an eigenvalue of f(A). Here f(lambda) = lambda^2 - 2lambda + 1 = (lambda - 1)^2. For lambda in {1, 2, 3}, the eigenvalues of f(A) are: (1-1)^2 = 0, (2-1)^2 = 1, (3-1)^2 = 4. The determinant is the product of eigenvalues: 0 * 1 * 4 = 0."
                },
                "subtopics": [
                    {
                        "title": "Matrix Inversion and Powers via Cayley-Hamilton",
                        "content": "For a $2 \\times 2$ matrix $A$ with characteristic equation $\\lambda^2 - \\text{Tr}(A)\\lambda + \\det(A) = 0$, the matrix satisfies $A^2 - \\text{Tr}(A)A + \\det(A)I = 0$. Multiplying by $A^{-1}$ yields: $A^{-1} = \\frac{1}{\\det(A)} (\\text{Tr}(A)I - A)$. Higher powers are computed by finding the remainder polynomial $A^k = q(A)p(A) + r(A) = r(A)$."
                    },
                    {
                        "title": "Poisson Approximation to Binomial Distribution",
                        "content": "When the number of Bernoulli trials $n \\to \\infty$ and success probability $p \\to 0$ such that $np = \\lambda$ remains constant, the Binomial distribution $\\text{Bin}(n, p)$ converges in distribution to the Poisson distribution $\\text{Poisson}(\\lambda)$. The Poisson distribution is uniquely characterized by having its mean equal to its variance ($\\mu = \\sigma^2 = \\lambda$)."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "\\rho(A)", "meaning": "Rank of matrix A", "domain": "\\mathbb{N}"},
                    {"symbol": "\\lambda_i", "meaning": "Eigenvalue of square matrix", "domain": "\\mathbb{C}"},
                    {"symbol": "\\text{Tr}(A)", "meaning": "Trace of matrix (sum of diagonal entries)", "domain": "\\mathbb{R}"},
                    {"symbol": "E[X], \\text{Var}(X)", "meaning": "Expected value and Variance of random variable", "domain": "\\mathbb{R}"}
                ],
                "edge_cases": [
                    "Degenerate Matrix: If det(A) = 0, at least one eigenvalue is 0, and A is singular (no inverse).",
                    "Poisson Distribution: Mean equals Variance = lambda. If mean != variance in empirical data, it is not Poisson."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Cayley-Hamilton Matrix Power Computation",
                        "Given matrix A = [[1, 2], [0, 2]]. Compute A^4.",
                        [
                            "Step 1: Characteristic equation: det(A - lambda I) = (1 - lambda)(2 - lambda) - 0 = lambda^2 - 3 lambda + 2 = 0.",
                            "Step 2: By Cayley-Hamilton theorem: A^2 = 3A - 2I.",
                            "Step 3: Compute A^3: A^3 = 3A^2 - 2A = 3(3A - 2I) - 2A = 7A - 6I.",
                            "Step 4: Compute A^4: A^4 = 7A^2 - 6A = 7(3A - 2I) - 6A = 15A - 14I.",
                            "Step 5: Substitute A and I:",
                            "  15A = [[15, 30], [0, 30]].",
                            "  14I = [[14, 0], [0, 14]].",
                            "  A^4 = 15A - 14I = [[1, 30], [0, 16]]."
                        ],
                        "Eigenvalues are 1 and 2. Diagonal entries of upper triangular A^4 are 1^4=1 and 2^4=16. Result: [[1, 30], [0, 16]]."
                    ),
                    create_worked_ex(
                        "Example 2: System of Equations Consistency & Unique Solution",
                        "Find the value of k for which the system has infinitely many solutions: x + y + z = 6, x + 2y + 3z = 10, x + 2y + kz = 10.",
                        [
                            "Step 1: Set up augmented matrix [A | b]:",
                            "  Row 1: [1, 1, 1 | 6]",
                            "  Row 2: [1, 2, 3 | 10]",
                            "  Row 3: [1, 2, k | 10]",
                            "Step 2: Row operations R2 -> R2 - R1, R3 -> R3 - R1:",
                            "  R2: [0, 1, 2 | 4]",
                            "  R3: [0, 1, k-1 | 4]",
                            "Step 3: R3 -> R3 - R2:",
                            "  R3: [0, 0, k-3 | 0]",
                            "Step 4: For infinitely many solutions, rank(A) must equal rank([A|b]) < 3. This requires k - 3 = 0 => k = 3."
                        ],
                        "Row 3 becomes identical to Row 2 when k = 3, creating infinite solutions."
                    ),
                    create_worked_ex(
                        "Example 3: Bayes' Theorem Disease Testing",
                        "A rare disease affects 0.1% of population. A test is 99% accurate (true positive = 0.99, false positive = 0.02). If a person tests positive, find probability they actually have disease.",
                        [
                            "Step 1: Prior probabilities: P(D) = 0.001, P(~D) = 0.999.",
                            "Step 2: Test sensitivities: P(+ | D) = 0.99, P(+ | ~D) = 0.02.",
                            "Step 3: Total probability of testing positive:",
                            "  P(+) = P(+ | D)P(D) + P(+ | ~D)P(~D) = (0.99 * 0.001) + (0.02 * 0.999) = 0.00099 + 0.01998 = 0.02097.",
                            "Step 4: Apply Bayes' theorem:",
                            "  P(D | +) = (0.99 * 0.001) / 0.02097 = 0.00099 / 0.02097 approx 0.0472 (4.72%)."
                        ],
                        "Even with 99% accuracy, low base rate (0.1%) means only ~4.7% of positive tests actually have the disease!"
                    ),
                    create_worked_ex(
                        "Example 4: Poisson Distribution Defect Count",
                        "Flaws on a fiber optic cable occur at a rate of lambda = 2 per kilometer. Find probability of at most 1 flaw in a 2 km segment.",
                        [
                            "Step 1: In 2 km, the rate parameter scales linearly: lambda' = 2 * 2 = 4 flaws.",
                            "Step 2: P(X <= 1) = P(X = 0) + P(X = 1).",
                            "Step 3: P(X = 0) = e^{-4} * 4^0 / 0! = e^{-4}.",
                            "Step 4: P(X = 1) = e^{-4} * 4^1 / 1! = 4 e^{-4}.",
                            "Step 5: P(X <= 1) = e^{-4} + 4 e^{-4} = 5 e^{-4} approx 5 * 0.0183 = 0.0916."
                        ],
                        "P(X <= 1) = 5 e^{-4} approx 0.0916."
                    ),
                    create_worked_ex(
                        "Example 5: Eigenvalues Trace and Determinant Shortcut",
                        "A 3x3 matrix A has trace = 9 and det(A) = 24. One of its eigenvalues is 2. Find the remaining two eigenvalues.",
                        [
                            "Step 1: Let eigenvalues be lambda1 = 2, lambda2, lambda3.",
                            "Step 2: Trace property: lambda1 + lambda2 + lambda3 = 9 => 2 + lambda2 + lambda3 = 9 => lambda2 + lambda3 = 7.",
                            "Step 3: Determinant property: lambda1 * lambda2 * lambda3 = 24 => 2 * lambda2 * lambda3 = 24 => lambda2 * lambda3 = 12.",
                            "Step 4: Two numbers with sum 7 and product 12 are 3 and 4.",
                            "Step 5: The remaining eigenvalues are strictly 3 and 4."
                        ],
                        "Sum = 7, Product = 12 => Eigenvalues are 3 and 4."
                    )
                ],
                "formula_cheat_sheet": [
                    "Trace(A) = sum lambda_i",
                    "Det(A) = prod lambda_i",
                    "Cayley-Hamilton: p(A) = O",
                    "Bayes: P(A | B) = P(B | A)P(A) / P(B)",
                    "Poisson: P(X = k) = e^{-lambda} lambda^k / k!",
                    "Rank-Nullity: Rank + Nullity = n"
                ],
                "problem_solving_tricks": [
                    "Always use Trace and Determinant to find eigenvalues instead of expanding 3x3 characteristic determinants.",
                    "Poisson rate lambda scales proportionally with interval length (time or distance)."
                ],
                "common_gate_traps": [
                    "Forgetting to scale the Poisson lambda when the problem changes the interval size (e.g. 1 km to 2 km).",
                    "Confusing rank of A with rank of augmented matrix [A|b] when checking consistency."
                ]
            }
        ]
    }

def get_digital_logic_notes():
    return {
        "subject_id": "digital_logic",
        "subject_name": "Digital Logic",
        "code": "DL",
        "weightage": "5-7 Marks",
        "overview": "Digital Logic deals with Boolean minimization, circuit hazard elimination, sequential state machines, and binary arithmetic.",
        "textbook_sources": [
            "M. Morris Mano & Michael D. Ciletti - Digital Design (6th Ed)",
            "Ronald J. Tocci - Digital Systems: Principles and Applications"
        ],
        "chapters": [
            {
                "chapter_id": "dl_boolean_minimization",
                "title": "Boolean Algebra, Minimization & K-Maps",
                "core_concepts": """### Boolean Algebra & K-Map Minimization
Digital circuit efficiency is governed by the minimal algebraic representation of Boolean switching functions.

#### 1. Axiomatic Boolean Algebra & Duality
- **Huntington's Postulates**: Closure, Identity ($0$ for OR, $1$ for AND), Commutativity, Distributivity (AND distributes over OR AND OR distributes over AND: $A + BC = (A+B)(A+C)$), and Complementarity ($A + A' = 1, A \\cdot A' = 0$).
- **Principle of Duality**: Any Boolean identity remains valid if AND and OR operators are interchanged, and $0$ and $1$ are interchanged.
- **De Morgan's Laws**: $(A + B)' = A' B'$, $(A B)' = A' + B'$.
- **Consensus Theorem**: $AB + A'C + BC = AB + A'C$ (redundant consensus term $BC$ eliminated).

#### 2. Karnaugh Maps (K-Maps) & Prime Implicants
K-Maps represent Boolean functions on a Gray-code ordered grid where adjacent cells differ in exactly 1 bit.
- **Implicant**: Any product term that covers one or more minterms.
- **Prime Implicant (PI)**: A product term obtained by combining the maximum possible adjacent minterms ($2^k$ cells) that cannot be combined into a larger group.
- **Essential Prime Implicant (EPI)**: A prime implicant that covers at least one minterm that is NOT covered by any other prime implicant. Every minimal SOP expression **must** include all EPIs.

#### 3. Circuit Hazards (Glitches)
- **Static-1 Hazard**: Output momentarily drops to 0 when it should remain 1. Occurs when adjacent 1s in a K-map belong to different prime implicant groups. Eliminated by adding redundant consensus terms.
- **Static-0 Hazard**: Output momentarily spikes to 1 when it should remain 0.""",
                "professors_insight": "Students often believe the minimal SOP expression is unique. It is NOT! The Essential Prime Implicants are unique and mandatory, but non-essential prime implicants can often be selected in multiple minimal combinations. However, minimal expressions without redundant consensus terms are prone to static-1 timing hazards.",
                "formal_theorems": [
                    "Consensus Theorem: AB + A'C + BC = AB + A'C.",
                    "Shannon's Expansion Theorem: f(x_1, x_2, ..., x_n) = x_1 f(1, x_2, ...) + x_1' f(0, x_2, ...).",
                    "K-Map Gray Code Adjacency Property: Hamming distance between any two adjacent K-map cells is strictly 1."
                ],
                "socratic_probe": {
                    "question": "Can an Essential Prime Implicant be redundant in a minimal SOP expression?",
                    "answer": "Never. By definition, an EPI covers at least one minterm that no other prime implicant covers. Omitting an EPI would leave that minterm uncovered, violating functional equivalence."
                },
                "subtopics": [
                    {
                        "title": "Quine-McCluskey (Tabular) Minimization",
                        "content": "For functions of more than 5 variables, visual K-maps become unwieldy. The Quine-McCluskey algorithm systematically pairs minterms differing by a single bit into size-$2^k$ implicants, generates the prime implicant table, and solves the set cover problem to select the minimal set of PIs covering all minterms."
                    },
                    {
                        "title": "Hazard-Free Two-Level Logic Design",
                        "content": "To eliminate a static-1 hazard between two adjacent K-map groups $AB$ and $A'C$, an extra redundant grouping covering the transition boundary (the consensus term $BC$) is included in the circuit: $F = AB + A'C + BC$."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "PI", "meaning": "Prime Implicant (maximal 2^k cell grouping)", "domain": "Boolean Minimization"},
                    {"symbol": "EPI", "meaning": "Essential Prime Implicant (contains unique minterm)", "domain": "Boolean Minimization"},
                    {"symbol": "\\Sigma m", "meaning": "Sum of minterms representation", "domain": "Canonical Forms"}
                ],
                "edge_cases": [
                    "Don't Care conditions (d): Can be treated as 1 to form larger PI groups, or as 0 if they don't help. Never include a group made entirely of don't cares.",
                    "All 1s K-Map: Minimal expression is simply the constant 1."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Counting Prime Implicants and EPIs",
                        "Find the number of PIs and EPIs for F(A,B,C,D) = Sigma m(0, 1, 2, 5, 8, 9, 10).",
                        [
                            "Step 1: Plot on 4-variable K-map.",
                            "Step 2: Group four corners {0, 2, 8, 10} -> B'D'.",
                            "Step 3: Group {0, 1, 8, 9} -> B'C'.",
                            "Step 4: Group {1, 5} -> A'C'D.",
                            "Step 5: Prime Implicants are: B'D', B'C', A'C'D (3 PIs).",
                            "Step 6: Minterm 2 is covered ONLY by B'D' -> B'D' is an EPI.",
                            "Step 7: Minterm 5 is covered ONLY by A'C'D -> A'C'D is an EPI.",
                            "Step 8: Minterms for B'C' {0, 1, 8, 9} are already covered by B'D' and A'C'D. Thus B'C' is NOT essential.",
                            "Step 9: Total PIs = 3, Total EPIs = 2."
                        ],
                        "PIs = 3 (B'D', B'C', A'C'D), EPIs = 2 (B'D', A'C'D)."
                    ),
                    create_worked_ex(
                        "Example 2: Static-1 Hazard Elimination",
                        "Given F = A B + A' C. Find the hazard-free circuit.",
                        [
                            "Step 1: As input A transitions from 1 to 0 while B = 1 and C = 1, inverter delay on A can cause both A and A' to momentarily evaluate to 0.",
                            "Step 2: AB drops from 1 to 0 before A'C rises from 0 to 1, creating a momentary glitch to 0.",
                            "Step 3: Apply the Consensus Theorem: AB + A'C has consensus term BC.",
                            "Step 4: Hazard-free circuit: F = AB + A'C + BC."
                        ],
                        "Add consensus term BC to eliminate static-1 hazard: F = AB + A'C + BC."
                    ),
                    create_worked_ex(
                        "Example 3: Dual of a Boolean Expression",
                        "Find the dual of F = (A + B') * (C + 0).",
                        [
                            "Step 1: Principle of duality: Replace AND with OR, OR with AND, 0 with 1, 1 with 0.",
                            "Step 2: Do NOT complement the variables!",
                            "Step 3: (A + B') becomes (A * B').",
                            "Step 4: (C + 0) becomes (C * 1).",
                            "Step 5: Outer product becomes sum: Dual = (A * B') + (C * 1) = A B' + C."
                        ],
                        "Dual of (A + B')(C + 0) is A B' + C."
                    ),
                    create_worked_ex(
                        "Example 4: Boolean Self-Dual Function Count",
                        "How many self-dual Boolean functions exist for n variables?",
                        [
                            "Step 1: A function is self-dual iff F(x1,...,xn) = F'(x1',...,xn').",
                            "Step 2: In a truth table of 2^n rows, minterms pair up with their bitwise complements (2^{n-1} complementary pairs).",
                            "Step 3: For each pair {m, m'}, choosing the output for m automatically forces the output for m'.",
                            "Step 4: Thus, we have 2 choices for each of the 2^{n-1} pairs.",
                            "Step 5: Total self-dual functions = 2^{2^{n-1}}."
                        ],
                        "Self-dual functions on n variables = 2^{2^{n-1}}."
                    ),
                    create_worked_ex(
                        "Example 5: Distributive Law Simplification",
                        "Simplify F = A + A' B using first principles.",
                        [
                            "Step 1: Use the second distributive law: X + YZ = (X + Y)(X + Z).",
                            "Step 2: Let X = A, Y = A', Z = B.",
                            "Step 3: A + A'B = (A + A')(A + B).",
                            "Step 4: Since A + A' = 1, this simplifies to 1 * (A + B) = A + B."
                        ],
                        "A + A'B = A + B."
                    )
                ],
                "formula_cheat_sheet": [
                    "A + BC = (A + B)(A + C)",
                    "AB + A'C + BC = AB + A'C (Consensus)",
                    "A + A'B = A + B",
                    "Self-dual functions of n variables: 2^{2^{n-1}}",
                    "Neutral functions: C(2^n, 2^{n-1})"
                ],
                "problem_solving_tricks": [
                    "In K-Maps, always check the 4 corners {0, 2, 8, 10} in a 4-variable map; it forms a single product term of 2 literals: B'D'.",
                    "Do NOT invert variables when computing duals; only swap operators (+ <-> *) and constants (0 <-> 1)."
                ],
                "common_gate_traps": [
                    "Confusing complement with dual: Complement inverts variables AND operators; Dual inverts ONLY operators and constants.",
                    "Selecting overlapping non-essential PIs when an essential PI already covers the minterm."
                ]
            },
            {
                "chapter_id": "dl_combinational",
                "title": "Combinational Circuit Design & Arithmetic",
                "core_concepts": """### Combinational Logic Design & Standard Modules
Combinational circuits produce outputs that depend purely on current input combinations, with zero internal memory.

#### 1. Multiplexers (Data Selectors) as Universal Modules
An $2^n$-to-$1$ multiplexer has $n$ select lines $S_{n-1}, \\dots, S_0$ and $2^n$ data inputs:
$$Y = \\sum_{i=0}^{2^n - 1} m_i D_i$$
- **Shannon's Expansion Realization**: Any $n$-variable Boolean function can be implemented using a single $2^{n-1}$-to-1 MUX without additional external gates.
- A $2^n$-to-1 MUX can implement ANY $(n+1)$-variable Boolean function.

#### 2. Decoders, Encoders & Demultiplexers
- **$n$-to-$2^n$ Decoder**: Generates all $2^n$ minterms. Active-low decoders generate maxterms.
- **Priority Encoder**: If multiple inputs are active simultaneously, the output reflects the input with the highest designated priority (e.g. 8-to-3 priority encoder uses valid bit $V$).

#### 3. Binary Arithmetic Circuits
- **Half Adder**: Sum $= A \\oplus B$, Carry $= A B$.
- **Full Adder**: Sum $= A \\oplus B \\oplus C_{in}$, Carry $= AB + BC_{in} + AC_{in} = AB + C_{in}(A \\oplus B)$.
- **Ripple Carry Adder (RCA)**: $n$-bit addition creates a carry propagation chain with delay $T = t_{\\text{carry}} \\times n$.
- **Carry Lookahead Adder (CLA)**: Eliminates carry ripple by generating all carries in parallel:
  - Generate: $G_i = A_i B_i$
  - Propagate: $P_i = A_i \\oplus B_i$
  - Carries: $C_1 = G_0 + P_0 C_0$, $C_2 = G_1 + P_1 G_0 + P_1 P_0 C_0$.""",
                "professors_insight": "When designing with multiplexers, IIT test setters test your ability to connect select lines strategically. If select lines are assigned to variables $A, B$, the data inputs become functions of the remaining variable $C$ (chosen from $\\{0, 1, C, C'\\}$).",
                "formal_theorems": [
                    "Shannon's Decomposition: Any Boolean function f(x_1, ..., x_n) can be expanded about x_1 as x_1 f(1, x_2, ...) + x_1' f(0, x_2, ...).",
                    "Carry Lookahead Equation: C_{i+1} = G_i + P_i C_i, where G_i = A_i B_i and P_i = A_i ^ B_i."
                ],
                "socratic_probe": {
                    "question": "Why is P_i defined as A_i XOR B_i rather than A_i OR B_i in Carry Lookahead Adders?",
                    "answer": "Both definitions correctly propagate carry when one input is 1. However, defining P_i = A_i XOR B_i ensures that Generate G_i = A_i B_i and Propagate P_i are mutually exclusive (P_i G_i = 0), which enables Sum S_i = P_i XOR C_i without redundant logic."
                },
                "subtopics": [
                    {
                        "title": "Tree Multiplexers (Building 16:1 from 4:1)",
                        "content": "To build a $16:1$ multiplexer using $4:1$ multiplexers: Stage 1 requires four $4:1$ MUXes to handle 16 inputs using lower select bits $S_1, S_0$. Stage 2 requires one $4:1$ MUX to select among the 4 intermediate outputs using upper select bits $S_3, S_2$. Total $= 4 + 1 = 5$ MUXes."
                    },
                    {
                        "title": "Carry Lookahead Adder Propagation Delay",
                        "content": "In an $n$-bit CLA, carry generation takes constant 2 gate delays regardless of $n$ (one level for ANDs, one for OR). Sum bits take 1 additional XOR delay. Total addition delay is $O(1)$ compared to $O(n)$ in Ripple Carry Adders."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "G_i", "meaning": "Carry Generate bit (A_i AND B_i)", "domain": "Arithmetic Logic"},
                    {"symbol": "P_i", "meaning": "Carry Propagate bit (A_i XOR B_i)", "domain": "Arithmetic Logic"},
                    {"symbol": "S_i", "meaning": "Sum bit (P_i XOR C_i)", "domain": "Arithmetic Logic"}
                ],
                "edge_cases": [
                    "Decoder Enable: If Enable = 0, all decoder outputs are forced to inactive (0 for active-high, 1 for active-low).",
                    "CLA Fan-in Limit: Beyond 4 bits, the gate fan-in for higher carry terms exceeds practical CMOS limits (requires hierarchical CLA)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Function Implementation using 4:1 MUX",
                        "Implement F(A, B, C) = Sigma m(1, 3, 5, 6) using a 4:1 MUX with A, B connected to select lines S1, S0.",
                        [
                            "Step 1: Select lines S1 = A, S0 = B.",
                            "Step 2: Form truth table partitioned by (A, B):",
                            "  AB = 00: minterms 0, 1. F(0,0,0)=0, F(0,0,1)=1 => D0 = C.",
                            "  AB = 01: minterms 2, 3. F(0,1,0)=0, F(0,1,1)=1 => D1 = C.",
                            "  AB = 10: minterms 4, 5. F(1,0,0)=0, F(1,0,1)=1 => D2 = C.",
                            "  AB = 11: minterms 6, 7. F(1,1,0)=1, F(1,1,1)=0 => D3 = C'.",
                            "Step 3: MUX data inputs: D0 = C, D1 = C, D2 = C, D3 = C'."
                        ],
                        "Data inputs: D0=C, D1=C, D2=C, D3=C'."
                    ),
                    create_worked_ex(
                        "Example 2: Constructing Large Decoders from Small Decoders",
                        "How many 3-to-8 decoders with enable are needed to construct a 5-to-32 decoder without external gates?",
                        [
                            "Step 1: Output minterms = 32. Each 3-to-8 decoder provides 8 outputs.",
                            "Step 2: First stage to drive outputs: 32 / 8 = 4 decoders (using inputs x2, x1, x0).",
                            "Step 3: Second stage to enable one of the 4 decoders: requires decoding upper 2 bits (x4, x3).",
                            "Step 4: Use a 5th 3-to-8 decoder (with 1 input tied low) to drive the enable pins of the 4 first-stage decoders.",
                            "Step 5: Total 3-to-8 decoders required = 4 + 1 = 5 decoders."
                        ],
                        "Total = 4 (output) + 1 (enable driver) = 5 decoders."
                    ),
                    create_worked_ex(
                        "Example 3: Ripple Carry Adder Total Delay",
                        "A 16-bit ripple carry adder uses full adders where Sum delay = 30 ns and Carry delay = 20 ns. Find total addition time.",
                        [
                            "Step 1: Carry ripples through 16 stages.",
                            "Step 2: Carry out of first stage: 20 ns. Propagates through remaining 15 stages: 15 * 20 = 300 ns.",
                            "Step 3: Final carry out C_16 available at: 16 * 20 = 320 ns.",
                            "Step 4: Final sum bit S_15 needs carry input C_15 (at 15 * 20 = 300 ns) plus sum delay (30 ns) = 330 ns.",
                            "Step 5: Worst-case delay = max(320, 330) = 330 ns."
                        ],
                        "Delay = (n - 1)*t_carry + t_sum = 15*20 + 30 = 330 ns."
                    ),
                    create_worked_ex(
                        "Example 4: Parity Bit Generator Circuit",
                        "Design an odd parity generator for 3-bit data D = (x, y, z).",
                        [
                            "Step 1: Odd parity bit P must make total number of 1s odd.",
                            "Step 2: Even parity generator uses XOR: P_even = x ^ y ^ z.",
                            "Step 3: Odd parity is complement of even parity: P_odd = ~(x ^ y ^ z) = x XNOR y XNOR z.",
                            "Step 4: Odd parity bit P = x XNOR y XNOR z."
                        ],
                        "P_odd = (x ^ y ^ z)'."
                    ),
                    create_worked_ex(
                        "Example 5: Full Subtractor using Multiplexers",
                        "Express Difference and Borrow of Full Subtractor using minimal logic.",
                        [
                            "Step 1: Inputs A, B, B_in.",
                            "Step 2: Difference D = A ^ B ^ B_in (identical to Full Adder Sum).",
                            "Step 3: Borrow B_out = A' B + A' B_in + B B_in.",
                            "Step 4: Realized with 4:1 MUX: select lines A, B; inputs B_in, B_in, B_in', 1."
                        ],
                        "Difference = A ^ B ^ B_in, Borrow = A'B + A'B_in + B B_in."
                    )
                ],
                "formula_cheat_sheet": [
                    "2^n : 1 MUX implements any (n+1) variable function",
                    "RCA delay: (n - 1) * t_carry + t_sum",
                    "Carry Lookahead: C_{i+1} = G_i + P_i C_i",
                    "Full Adder Carry: AB + C_{in}(A ^ B)"
                ],
                "problem_solving_tricks": [
                    "Always check if the worst-case adder delay is governed by the final sum bit (t_sum) or final carry-out bit (t_carry).",
                    "A 2:1 MUX implements an inverter (I0=1, I1=0, Sel=A => A'), AND gate (I0=0, I1=B, Sel=A => AB), and OR gate (I0=B, I1=1, Sel=A => A+B)."
                ],
                "common_gate_traps": [
                    "Assuming Ripple Carry Adder delay is simply n * t_sum. Carry propagates independently of sum logic!",
                    "Connecting inverted variables to select lines when standard true variables can yield simpler data inputs."
                ]
            },
            {
                "chapter_id": "dl_sequential",
                "title": "Sequential Circuits, Flip-Flops & FSMs",
                "core_concepts": """### Sequential Logic & Finite State Machines
Sequential circuits incorporate feedback memory elements whose current state depends on past input history.

#### 1. Latches vs Flip-Flops & Timing Parameters
- **Latch**: Level-sensitive memory element. Vulnerable to race-around in transparent state.
- **Flip-Flop**: Edge-triggered memory element (master-slave or edge-detector).
- **Setup Time ($t_{\\text{setup}}$)**: Minimum time data input must be stable BEFORE active clock edge.
- **Hold Time ($t_{\\text{hold}}$)**: Minimum time data input must remain stable AFTER active clock edge.
- **Maximum Clock Frequency Condition**:
  $$T_{\\text{clk}} \\ge t_{cq} + t_{\\text{comb}} + t_{\\text{setup}} \\implies f_{\\text{max}} = \\frac{1}{T_{\\text{clk}}}$$
- **Hold Time Violation Condition**:
  $$t_{cq} + t_{\\text{comb}} \\ge t_{\\text{hold}}$$
  Notice that hold time compliance is completely INDEPENDENT of clock frequency!

#### 2. Flip-Flop Characteristic & Excitation Equations
- **SR Flip-Flop**: $Q_{n+1} = S + R' Q_n$ (Constraint: $S R = 0$).
- **JK Flip-Flop**: $Q_{n+1} = J Q_n' + K' Q_n$. Toggles when $J = K = 1$.
- **D Flip-Flop**: $Q_{n+1} = D$.
- **T Flip-Flop**: $Q_{n+1} = T \\oplus Q_n$.

#### 3. Finite State Machines: Mealy vs Moore
- **Moore Machine**: Outputs depend **solely on current state** ($Y = \\lambda(S)$). Output is synchronized with clock. Requires more states than Mealy for same sequence detection.
- **Mealy Machine**: Outputs depend on **current state AND current inputs** ($Y = \\lambda(S, X)$). Reacts faster, but outputs can have asynchronous glitches when inputs change.""",
                "professors_insight": "In GATE, professors frequently test maximum clock frequency in pipelined or counter circuits. The most critical trap: hold time violations CANNOT be fixed by slowing down the clock! If $t_{cq} + t_{\\text{comb}} < t_{\\text{hold}}$, the circuit will fail regardless of whether the clock runs at 1 GHz or 1 Hz.",
                "formal_theorems": [
                    "Maximum Clock Frequency Theorem: T_clk >= t_{cq,max} + t_{comb,max} + t_{setup} - t_{skew}.",
                    "Hold Time Invariant: t_{cq,min} + t_{comb,min} >= t_{hold} + t_{skew} (Independent of T_clk!)."
                ],
                "socratic_probe": {
                    "question": "Can clock skew cause a hold time violation even if t_cq + t_comb >= t_hold?",
                    "answer": "Yes! If positive clock skew exists (clock arrives at destination flip-flop LATER than source flip-flop by delta), the effective hold condition becomes t_cq + t_comb >= t_hold + delta. If delta is large enough, newly launched data will arrive before destination flip-flop finishes sampling past data, causing hold violation."
                },
                "subtopics": [
                    {
                        "title": "Synchronous vs Asynchronous (Ripple) Counters",
                        "content": "In synchronous counters, all flip-flops share the identical clock line; state updates occur simultaneously. In asynchronous ripple counters, the output of flip-flop $i$ serves as the clock for flip-flop $i+1$. Total ripple delay for $n$ flip-flops is $n \\times t_{cq}$, severely limiting the maximum operating frequency."
                    },
                    {
                        "title": "State Minimization via Equivalence Partitioning",
                        "content": "Two states $S_i, S_j$ are 0-equivalent if they produce identical outputs for all inputs. They are $k$-equivalent if for every input sequence of length $k$, they yield identical outputs and transition to $(k-1)$-equivalent states. Iterative partition refinement terminates when $P_k = P_{k+1}$, yielding the minimal state machine."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "t_{setup}", "meaning": "Setup time constraint", "domain": "Timing Analysis"},
                    {"symbol": "t_{hold}", "meaning": "Hold time constraint", "domain": "Timing Analysis"},
                    {"symbol": "t_{cq}", "meaning": "Clock-to-Q propagation delay", "domain": "Flip-Flop Dynamics"}
                ],
                "edge_cases": [
                    "Race-Around Condition in JK Latches: Occurs when J=1, K=1, clock pulse width t_p > t_{pd} (propagation delay). Output oscillates wildly during single clock pulse. Solved via Master-Slave flip-flop or edge-triggering.",
                    "Lock-up in Counters: Unused states transition into an infinite loop excluding valid count states. Avoided by self-correcting state transitions."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Maximum Clock Frequency Calculation",
                        "Flip-flop parameters: t_setup = 4 ns, t_hold = 2 ns, t_cq = 6 ns. Combinational path delay = 10 ns. Clock skew = 1 ns. Find f_max.",
                        [
                            "Step 1: Clock period constraint: T_clk >= t_cq + t_comb + t_setup - t_skew.",
                            "Step 2: Worst-case: T_clk >= 6 + 10 + 4 - (-1) = 20 ns (with negative skew).",
                            "Step 3: Assuming zero or worst-case skew: T_clk >= 6 + 10 + 4 = 20 ns.",
                            "Step 4: f_max = 1 / T_clk = 1 / (20 * 10^{-9}) = 50 MHz."
                        ],
                        "T_clk >= 6 + 10 + 4 = 20 ns => f_max = 50 MHz."
                    ),
                    create_worked_ex(
                        "Example 2: Mod-N Counter State Analysis",
                        "A 4-bit binary up counter with asynchronous clear reset on state 1010 (10). What is the modulus of this counter?",
                        [
                            "Step 1: Counter counts up: 0000, 0001, ..., 1001 (9).",
                            "Step 2: On next count, counter momentarily reaches 1010 (10).",
                            "Step 3: State 1010 activates clear logic, resetting counter back to 0000 almost instantaneously.",
                            "Step 4: Stable states are 0 through 9 (10 unique stable states).",
                            "Step 5: The counter is a Mod-10 (Decade) counter."
                        ],
                        "Mod-10 counter (states 0 through 9 are stable)."
                    ),
                    create_worked_ex(
                        "Example 3: Ring Counter vs Johnson (Twisted Ring) Counter",
                        "Compare the number of states and decoding complexity for 4-bit Ring vs Johnson counters.",
                        [
                            "Step 1: Ring Counter: n flip-flops produce strictly n unique states. 4 flip-flops = 4 states. Decoding logic = 0 (each state directly read from flip-flop).",
                            "Step 2: Johnson Counter: Inverted feedback Q0' -> D3. Produces 2n unique states. 4 flip-flops = 2 * 4 = 8 states.",
                            "Step 3: Decoding logic for Johnson counter: 2-input AND gate per state."
                        ],
                        "Ring counter: n states (4). Johnson counter: 2n states (8)."
                    ),
                    create_worked_ex(
                        "Example 4: Sequence Detector State Count (Overlapping)",
                        "How many states are required in a Moore FSM to detect the sequence '101' with overlapping allowed?",
                        [
                            "Step 1: Moore machine requires (n + 1) states to detect sequence of length n.",
                            "Step 2: States: S0 (Initial / no bits), S1 ('1'), S2 ('10'), S3 ('101' detected).",
                            "Step 3: Overlapping transition from S3: on input '0' goes to S2 ('10'); on input '1' goes to S1 ('1').",
                            "Step 4: Total states in Moore machine = 4 states (Mealy would require 3 states)."
                        ],
                        "Moore machine requires 4 states; Mealy requires 3 states."
                    ),
                    create_worked_ex(
                        "Example 5: Flip-Flop Conversion (JK to D)",
                        "Convert a JK flip-flop to operate as a D flip-flop using minimal logic.",
                        [
                            "Step 1: Write excitation table: When D=0, want Q_{n+1}=0 => J=0, K=X. When D=1, want Q_{n+1}=1 => J=X, K=0.",
                            "Step 2: Connect J = D.",
                            "Step 3: Connect K = D'.",
                            "Step 4: Verification: When D=1, J=1, K=0 -> Sets Q to 1. When D=0, J=0, K=1 -> Resets Q to 0."
                        ],
                        "Connect J = D and K = D'."
                    )
                ],
                "formula_cheat_sheet": [
                    "T_clk >= t_cq + t_comb + t_setup",
                    "Hold check: t_cq + t_comb >= t_hold",
                    "Ring counter states: n",
                    "Johnson counter states: 2n",
                    "JK characteristic: Q_{n+1} = J Q' + K' Q",
                    "T characteristic: Q_{n+1} = T ^ Q"
                ],
                "problem_solving_tricks": [
                    "To find sequence detector state counts: Moore requires length + 1; Mealy requires length.",
                    "If an asynchronous counter triggers on negative edge, and Q connects to clock, it counts UP. If Q' connects to clock, it counts DOWN."
                ],
                "common_gate_traps": [
                    "Attempting to fix hold time violations by decreasing clock frequency (Hold violations are frequency-independent!).",
                    "Counting the transient clear state as a stable state in counter modulo calculations."
                ]
            },
            {
                "chapter_id": "dl_number_systems",
                "title": "Number Representations & Computer Arithmetic",
                "core_concepts": """### Computer Arithmetic & Number Representations
Modern processors represent integers and real numbers using standardized binary encodings.

#### 1. 2's Complement Representation
For an $n$-bit signed 2's complement number $A = (a_{n-1} a_{n-2} \\dots a_0)_2$:
$$\\text{Value} = -a_{n-1} 2^{n-1} + \\sum_{i=0}^{n-2} a_i 2^i$$
- **Dynamic Range**: $[-2^{n-1}, +2^{n-1} - 1]$.
- Range asymmetry: There is one extra negative number ($-2^{n-1}$) than positive numbers. Negating $-2^{n-1}$ causes an overflow!
- **Sign Extension**: To extend an $n$-bit 2's complement number to $m$ bits ($m > n$), replicate the most significant sign bit $a_{n-1}$ into all higher $(m - n)$ positions.
- **Overflow Detection in 2's Complement Addition**:
  Overflow occurs if and only if adding two numbers of the same sign produces a result of the opposite sign:
  $$V = C_{\\text{in}} \\oplus C_{\\text{out}}$$
  where $C_{\\text{in}}$ is carry into the sign bit, and $C_{\\text{out}}$ is carry out of the sign bit.

#### 2. IEEE 754 Floating-Point Standard
- **Single Precision (32-bit)**:
  - Sign bit ($S$): 1 bit.
  - Exponent ($E$): 8 bits (Excess-127 bias).
  - Fraction / Mantissa ($M$): 23 bits (Normalized with hidden bit $1.M$).
  $$\\text{Value} = (-1)^S \\times 1.M \\times 2^{E - 127}$$
- **Double Precision (64-bit)**:
  - Sign ($S$): 1 bit. Exponent ($E$): 11 bits (Excess-1023 bias). Mantissa ($M$): 52 bits.
  $$\\text{Value} = (-1)^S \\times 1.M \\times 2^{E - 1023}$$
- **Special Encodings**:
  - Zero: $E = 0, M = 0$.
  - Denormalized / Subnormal: $E = 0, M \\ne 0$. Value $= (-1)^S \\times 0.M \\times 2^{-126}$.
  - Infinity ($\\pm \\infty$): $E = 255, M = 0$.
  - NaN (Not a Number): $E = 255, M \\ne 0$.""",
                "professors_insight": "In IEEE 754 single precision, students routinely make two mistakes: 1. Forgetting the implicit leading 1 in the normalized significand. 2. Forgetting that the subnormal exponent is $1 - 127 = -126$ (NOT $-127$). Also, precision is governed by mantissa bits: single precision has 24 bits of precision ($23 + 1$), giving approximately $\\log_{10}(2^{24}) \\approx 7.2$ decimal digits.",
                "formal_theorems": [
                    "2's Complement Overflow Theorem: Overflow V = C_{in, MSB} ^ C_{out, MSB}.",
                    "IEEE 754 Representation Theorem: Real numbers x in [1, 2) are uniformly partitioned into 2^{23} intervals of width 2^{-23} (Machine Epsilon eps = 2^{-23} approx 1.19 * 10^{-7})."
                ],
                "socratic_probe": {
                    "question": "Why does 2's complement use excess-127 for exponent rather than 2's complement in IEEE 754?",
                    "answer": "Biased (excess-K) notation makes floating-point numbers directly comparable using standard unsigned integer comparison hardware. A smaller exponent naturally maps to a smaller unsigned binary bit pattern without checking sign bits."
                },
                "subtopics": [
                    {
                        "title": "Booth's Multiplication Algorithm",
                        "content": "Booth's algorithm speeds up signed multiplication by treating consecutive strings of 1s as a single subtraction and addition: $011110_2 = 2^5 - 2^1$. Inspecting bit pairs $(q_i, q_{i-1})$: 10 -> Subtract multiplicand; 01 -> Add multiplicand; 00 or 11 -> Shift only. Worst-case occurs with alternating 010101 patterns."
                    },
                    {
                        "title": "Non-Restoring Division Algorithm",
                        "content": "Restoring division restores accumulator by adding divisor back whenever subtraction yields negative result. Non-restoring division eliminates the restoring step by adding divisor in subsequent step if sign is negative, saving $50\\%$ of cycle operations."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "E", "meaning": "Biased exponent in IEEE 754", "domain": "[0, 255]"},
                    {"symbol": "V", "meaning": "Overflow flag: C_in XOR C_out", "domain": "{0, 1}"},
                    {"symbol": "\\epsilon", "meaning": "Machine epsilon (distance between 1.0 and next float)", "domain": "\\mathbb{R}^+"}
                ],
                "edge_cases": [
                    "Subnormal numbers in IEEE 754: When E=0 and M!=0, there is NO implicit leading 1 (significand is 0.M).",
                    "Negation of -128 in 8-bit 2's complement: -128 is 10000000. Inverting gives 01111111 + 1 = 10000000 (-128!). Overflow occurs because +128 cannot be represented in 8 bits."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: IEEE 754 Single Precision Hex Encoding",
                        "Convert real number -0.75 into IEEE 754 32-bit floating point hexadecimal representation.",
                        [
                            "Step 1: Sign bit S = 1 (negative).",
                            "Step 2: Convert magnitude to binary: 0.75 = 0.5 + 0.25 = 0.11_2.",
                            "Step 3: Normalize to 1.M format: 0.11_2 = 1.1_2 * 2^{-1}.",
                            "Step 4: Biased exponent: E = -1 + 127 = 126 = 01111110_2.",
                            "Step 5: Mantissa: M = 10000000000000000000000 (23 bits, drop implicit leading 1).",
                            "Step 6: Combine: Sign (1) | Exp (0111 1110) | Mantissa (1000 0000 ...)",
                            "  Bits: 1011 1111 0100 0000 0000 0000 0000 0000.",
                            "Step 7: Convert to Hexadecimal: 0xBF400000."
                        ],
                        "Result is 0xBF400000."
                    ),
                    create_worked_ex(
                        "Example 2: 2's Complement Sign-Extension and Range",
                        "8-bit 2's complement number is 0x80. Determine its decimal value and its 16-bit sign-extended hex value.",
                        [
                            "Step 1: Binary: 10000000.",
                            "Step 2: MSB is 1 (negative). Value = -1 * 2^7 = -128.",
                            "Step 3: Sign extension: MSB is 1, so replicate 1s across upper 8 bits.",
                            "Step 4: 16-bit binary: 1111 1111 1000 0000.",
                            "Step 5: Hex: 0xFF80."
                        ],
                        "Value = -128, 16-bit representation = 0xFF80."
                    ),
                    create_worked_ex(
                        "Example 3: Overflow Detection in Addition",
                        "Add 8-bit signed 2's complement numbers A = 0x50 (+80) and B = 0x40 (+64). Detect overflow.",
                        [
                            "Step 1: A = 0101 0000 (+80). B = 0100 0000 (+64).",
                            "Step 2: Sum: 01010000 + 01000000 = 1001 0000 (0x90).",
                            "Step 3: Carry into MSB (C_in) = 1; Carry out of MSB (C_out) = 0.",
                            "Step 4: V = C_in ^ C_out = 1 ^ 0 = 1 (OVERFLOW!).",
                            "Step 5: Result 10010000 represents -112, but true sum is +144 (outside range [-128, +127])."
                        ],
                        "Overflow flag V = 1. (+80) + (+64) = +144 exceeds +127."
                    ),
                    create_worked_ex(
                        "Example 4: Booth's Multiplier Cycle Operations",
                        "How many additions/subtractions are performed when multiplying by multiplier Q = 00111100 using Booth's algorithm?",
                        [
                            "Step 1: Append Q_{-1} = 0: Sequence is 0 0 1 1 1 1 0 0 [0].",
                            "Step 2: Examine adjacent pairs (q_i, q_{i-1}):",
                            "  q0, q_{-1} = 00 -> Shift only.",
                            "  q1, q0 = 00 -> Shift only.",
                            "  q2, q1 = 10 -> SUBTRACTION.",
                            "  q3, q2 = 11 -> Shift only.",
                            "  q4, q3 = 11 -> Shift only.",
                            "  q5, q4 = 11 -> Shift only.",
                            "  q6, q5 = 01 -> ADDITION.",
                            "  q7, q6 = 00 -> Shift only.",
                            "Step 3: Total operations = exactly 1 subtraction and 1 addition (2 operations total)."
                        ],
                        "Only 2 arithmetic operations (1 sub, 1 add) thanks to Booth's algorithm."
                    ),
                    create_worked_ex(
                        "Example 5: Dynamic Range Comparison of Number Systems",
                        "Find dynamic range of 8-bit unsigned, sign-magnitude, 1's complement, and 2's complement.",
                        [
                            "Step 1: Unsigned: [0, 2^8 - 1] = [0, 255].",
                            "Step 2: Sign-Magnitude: [-(2^7 - 1), +(2^7 - 1)] = [-127, +127]. (Has two zeros: +0, -0).",
                            "Step 3: 1's Complement: [-(2^7 - 1), +(2^7 - 1)] = [-127, +127]. (Has two zeros).",
                            "Step 4: 2's Complement: [-2^7, +2^7 - 1] = [-128, +127]. (Single unique zero)."
                        ],
                        "2's complement is [-128, +127]; others are [-127, +127]."
                    )
                ],
                "formula_cheat_sheet": [
                    "2's complement range: [-2^{n-1}, 2^{n-1} - 1]",
                    "IEEE 754 value: (-1)^S * (1.M) * 2^{E - 127}",
                    "Overflow: V = C_in ^ C_out",
                    "Single precision bias: 127; Double precision bias: 1023"
                ],
                "problem_solving_tricks": [
                    "In Booth's algorithm, count transitions between 0 and 1: a '10' is subtraction, a '01' is addition.",
                    "To negate a 2's complement number in binary quickly: leave all least significant zeros and the FIRST 1 unchanged, then invert all bits to the left!"
                ],
                "common_gate_traps": [
                    "Adding implicit 1 to subnormal numbers (E=0 means NO implicit 1).",
                    "Assuming C_out = 1 indicates overflow in signed addition (C_out indicates carry for unsigned; V = C_in ^ C_out indicates overflow for signed!)."
                ]
            }
        ]
    }

def get_coa_notes():
    return {
        "subject_id": "computer_organization",
        "subject_name": "Computer Organization & Architecture",
        "code": "COA",
        "weightage": "8-10 Marks",
        "overview": "Computer Organization and Architecture bridges software abstraction and hardware execution, covering machine instruction encoding, pipeline hazard analysis, cache memory hierarchies, virtual memory with TLB, and DMA I/O interfacing.",
        "textbook_sources": [
            "David A. Patterson & John L. Hennessy - Computer Organization and Design (RISC-V / ARM / MIPS Editions)",
            "William Stallings - Computer Organization and Architecture (11th Ed)",
            "Carl Hamacher, Zvonko Vranesic - Computer Organization and Embedded Systems"
        ],
        "chapters": [
            {
                "chapter_id": "coa_machine_instr",
                "title": "Machine Instructions & Addressing Modes",
                "core_concepts": """### Machine Instructions, Instruction Formats & Addressing Modes
An instruction set architecture (ISA) specifies the programmer-visible machine interface.

#### 1. Instruction Fields & Expansion of Opcodes
An instruction format partitions a fixed instruction word length into:
`[ Opcode | Addressing Mode | Register Specifiers | Displacement / Immediate ]`
- **Expanding Opcode Technique**: When instruction word size is fixed (e.g. 16 bits), trade-offs exist between the number of operations and the number of operands:
  - If 3-address instructions consume bits, remaining unused opcode encodings serve as escape codes to expand into 2-address, 1-address, and 0-address instructions.

#### 2. Comprehensive Addressing Modes & Effective Address ($EA$)
- **Immediate**: Operand is embedded directly in instruction ($EA = \\text{Instruction field}$).
- **Direct (Absolute)**: $EA = \\text{Address Field}$. Requires 1 memory access.
- **Register Direct**: Operand resides in CPU register $R_i$. $0$ memory accesses.
- **Register Indirect**: $EA = [R_i]$. $1$ memory access. Ideal for pointer dereferencing.
- **Displacement Modes**:
  - **Base-Register**: $EA = [R_{\\text{base}}] + \\text{Offset}$. Supports relocatable code.
  - **Indexed**: $EA = [R_{\\text{index}}] + \\text{Base Address}$. Supports array element traversal.
  - **PC-Relative**: $EA = [\\text{PC}] + \\text{Displacement}$. Used in branch instructions for position-independent code.
- **Auto-Increment / Auto-Decrement**: $EA = [R_i]$, then $R_i \\leftarrow R_i \\pm d$. Implements hardware stacks and linear buffer streaming.

#### 3. Endianness & Alignment
- **Big-Endian**: Most Significant Byte (MSB) stored at lowest memory address.
- **Little-Endian (x86, ARM default)**: Least Significant Byte (LSB) stored at lowest memory address.""",
                "professors_insight": "In GATE expanding opcode problems, if an instruction has $k$ operand fields of size $b$ bits, each 3-address instruction uses $3b$ bits for operands. If $m$ 3-address opcodes are used out of $2^p$, the number of available 2-address opcodes is strictly $(2^p - m) \\times 2^b$.",
                "formal_theorems": [
                    "Expanding Opcode Conservation Law: Unused higher-arity opcodes multiply by 2^b when one operand field is reclaimed.",
                    "PC-Relative Invariant: Effective target address is calculated relative to the updated PC (pointing to the NEXT instruction!)."
                ],
                "socratic_probe": {
                    "question": "Why does PC-relative addressing calculate displacement relative to (PC + 4) rather than current PC in pipelined RISC architectures?",
                    "answer": "By the time the branch instruction reaches the Execution (EX) or Decode (ID) stage where effective address calculation occurs, the Instruction Fetch (IF) unit has already incremented the Program Counter to point to the sequentially next instruction (PC + 4)."
                },
                "subtopics": [
                    {
                        "title": "Expanding Opcode Mathematical Formulations",
                        "content": "Given 16-bit instructions with 4-bit register addresses. A 3-register instruction uses $3 \\times 4 = 12$ bits for registers, leaving 4 bits for opcode ($2^4 = 16$ maximum). If $k$ 3-register instructions are allocated, $(16 - k)$ opcodes remain. Each unused opcode can expand into $2^4 = 16$ two-register instructions."
                    },
                    {
                        "title": "CISC vs RISC Architectural Principles",
                        "content": "RISC philosophy: Simple, single-cycle instructions, uniform instruction length, load-store architecture (memory accessed ONLY via LOAD/STORE), hardwired control, large register file. CISC philosophy: Variable-length instructions, complex memory addressing modes in ALU operations, microprogrammed control, dense code."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "EA", "meaning": "Effective Address in Main Memory", "domain": "Addressing Modes"},
                    {"symbol": "PC", "meaning": "Program Counter register", "domain": "CPU Architecture"},
                    {"symbol": "IR", "meaning": "Instruction Register", "domain": "CPU Architecture"}
                ],
                "edge_cases": [
                    "Auto-decrement addressing: Decrement occurs BEFORE memory access ($R \\leftarrow R - d$, then $EA = R$).",
                    "Auto-increment addressing: Access occurs BEFORE increment ($EA = R$, then $R \\leftarrow R + d$)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Expanding Opcode Calculation",
                        "16-bit instruction word, 6-bit register addresses. System supports two-address and one-address instructions. If there are 8 two-address instructions, find maximum possible one-address instructions.",
                        [
                            "Step 1: Two-address instruction uses 2 register fields: 2 * 6 = 12 bits.",
                            "Step 2: Bits remaining for opcode = 16 - 12 = 4 bits.",
                            "Step 3: Total possible 4-bit opcodes = 2^4 = 16.",
                            "Step 4: 8 opcodes are assigned to two-address instructions. Remaining unused opcodes = 16 - 8 = 8.",
                            "Step 5: For one-address instructions, we have 1 register field (6 bits). The other 6 bits become available to expand the opcode!",
                            "Step 6: Maximum one-address instructions = 8 * 2^6 = 8 * 64 = 512."
                        ],
                        "(2^4 - 8) * 2^6 = 8 * 64 = 512."
                    ),
                    create_worked_ex(
                        "Example 2: Memory Accesses Across Addressing Modes",
                        "Count memory accesses to execute 'ADD R1, (R2)' where (R2) is register indirect.",
                        [
                            "Step 1: Instruction fetch = 1 memory access (fetch instruction word).",
                            "Step 2: Operand fetch = 1 memory access (read data from address stored in R2).",
                            "Step 3: Execution occurs in ALU (0 memory accesses).",
                            "Step 4: Result stored in register R1 (0 memory accesses).",
                            "Step 5: Total memory accesses = 1 (fetch) + 1 (operand) = 2."
                        ],
                        "Total = 2 memory accesses (1 fetch + 1 data read)."
                    ),
                    create_worked_ex(
                        "Example 3: PC-Relative Branch Target Address",
                        "Instruction at address 2000 is 'BR -15' (PC-relative). Word size is 1 byte, instruction length is 4 bytes. Find branch target address.",
                        [
                            "Step 1: In pipelined architecture, during execution of instruction at 2000, PC has advanced to next instruction.",
                            "Step 2: Updated PC = 2000 + 4 = 2004.",
                            "Step 3: Target address = Updated PC + Offset = 2004 + (-15) = 1989."
                        ],
                        "Target = 2000 + 4 - 15 = 1989."
                    ),
                    create_worked_ex(
                        "Example 4: Big-Endian vs Little-Endian Memory Dump",
                        "32-bit integer 0x1A2B3C4D stored at base address 1000. Give byte value at address 1002 under Little-Endian and Big-Endian.",
                        [
                            "Step 1: Bytes in order: MSB = 1A, byte2 = 2B, byte1 = 3C, LSB = 4D.",
                            "Step 2: Big-Endian: 1000: 1A, 1001: 2B, 1002: 3C, 1003: 4D. Byte at 1002 is 0x3C.",
                            "Step 3: Little-Endian: 1000: 4D, 1001: 3C, 1002: 2B, 1003: 1A. Byte at 1002 is 0x2B."
                        ],
                        "Big-Endian at 1002 is 0x3C; Little-Endian at 1002 is 0x2B."
                    ),
                    create_worked_ex(
                        "Example 5: Addressing Mode Identification",
                        "Which addressing mode is best suited for implementing relocatable code and why?",
                        [
                            "Step 1: Relocatable code can be loaded anywhere in memory without changing internal address constants.",
                            "Step 2: Base-register addressing allows moving program by merely updating the Base Register.",
                            "Step 3: PC-relative addressing allows jumps within code to remain invariant regardless of load address.",
                            "Step 4: Thus, Base Register and PC-Relative are the fundamental relocatable modes."
                        ],
                        "Base-register and PC-relative modes support position independence."
                    )
                ],
                "formula_cheat_sheet": [
                    "Expanding opcodes: (Total - Used) * 2^b",
                    "PC-Relative target: Updated_PC + Offset",
                    "Indexed EA: Base + Index_Register",
                    "Base-Register EA: Base_Register + Offset"
                ],
                "problem_solving_tricks": [
                    "Remember to add instruction length to the PC before adding PC-relative displacement!",
                    "In Little-Endian, lowest memory address holds Least Significant Byte."
                ],
                "common_gate_traps": [
                    "Calculating PC-relative branch target from current instruction address instead of updated PC.",
                    "Forgetting that Register Indirect requires 1 memory access to fetch the data operand."
                ]
            },
            {
                "chapter_id": "coa_alu_datapath",
                "title": "ALU, Data Path & Control Unit Design",
                "core_concepts": """### ALU, Datapath Architecture & Control Unit Design
The datapath executes data manipulations; the control unit coordinates datapath control signals.

#### 1. Datapath Organization: Single-Bus vs Multi-Bus
- In a single-bus organization, all register outputs and inputs connect to a shared internal bus. Only one data word can be transferred per clock cycle, requiring multiple clock cycles for an ALU operation ($R_3 \\leftarrow R_1 + R_2$ requires 3 cycles: $R_1 \\to Y$, $R_2 + Y \\to Z$, $Z \\to R_3$).
- Multi-bus organizations allow concurrent operand routing to ALU inputs.

#### 2. Control Unit Design: Hardwired vs Microprogrammed
- **Hardwired Control**: Combinational logic circuit (using decoders, flip-flops, logic gates).
  - Faster execution ($O(1)$ gate delay).
  - Rigid: Difficult to modify; used in RISC processors.
- **Microprogrammed Control (Wilkes)**: Microinstructions stored in Control ROM / Control Memory (CS).
  - Slower: Requires control memory read latency.
  - Flexible: Easily updated via microcode; used in CISC.

#### 3. Horizontal vs Vertical Microinstructions
- **Horizontal Microprogramming**: Every control signal has a dedicated bit in the control word.
  - No decoders needed. Maximum parallelism. Very wide control word (e.g. 128 bits).
- **Vertical Microprogramming**: Mutually exclusive control signals are grouped and encoded via decoders:
  $$\\text{Bits for group of size } k = \\lceil \\log_2(k + 1) \\rceil$$
  (The $+1$ accounts for the NO-OP / inactive state!). Narrow control word.""",
                "professors_insight": "In vertical microprogramming questions, the #1 error students commit is forgetting the +1 for the inactive (idle) state. If a group has 7 mutually exclusive control signals, you need $\\lceil \\log_2(7 + 1) \\rceil = \\lceil \\log_2 8 \\rceil = 3$ bits, NOT $\\lceil \\log_2 7 \\rceil = 3$. But if the group has 8 signals, you need $\\lceil \\log_2(8 + 1) \\rceil = 4$ bits!",
                "formal_theorems": [
                    "Wilkes Microinstruction Sequencing Theorem: Microinstruction address = f(Branch Condition, Mapping Logic, Next Address Field).",
                    "Vertical Control Word Size Formula: Bits = sum_{i=1}^m ceil(log_2(k_i + 1)) + Branch_Address_Bits."
                ],
                "socratic_probe": {
                    "question": "Why is the control memory access time typically the bottleneck in microprogrammed processors?",
                    "answer": "Every clock cycle requires fetching a microinstruction from Control Memory before datapath control signals can be asserted. If Control ROM access time is t_ROM, the clock period cannot be less than t_ROM + t_datapath."
                },
                "subtopics": [
                    {
                        "title": "Control Store Capacity Calculation",
                        "content": "Control Store Capacity $= (\\text{Number of Microinstructions}) \\times (\\text{Control Word Width in bits})$. The Control Address Register (CAR) size must be at least $\\lceil \\log_2(\\text{Number of Microinstructions}) \\rceil$ bits."
                    },
                    {
                        "title": "Hardwired State Machine Control Synthesis",
                        "content": "A hardwired control unit is synthesized as a synchronous finite state machine (using One-Hot encoding, sequence counters, or PLA state controllers) where inputs are IR opcodes, condition codes, and clock pulses, and outputs are control signals."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "CAR", "meaning": "Control Address Register", "domain": "Microprogrammed Control"},
                    {"symbol": "CDR / CMAR", "meaning": "Control Data Register / Buffer", "domain": "Microprogrammed Control"},
                    {"symbol": "PLA", "meaning": "Programmable Logic Array", "domain": "Hardwired Control"}
                ],
                "edge_cases": [
                    "Branch within Microprogram: Control word must include a branch address field and condition selection bits.",
                    "No-op in Vertical Encoding: All decoder inputs 00...0 must correspond to no control signal being asserted."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Vertical Microinstruction Width Optimization",
                        "CPU has 48 control signals partitioned into mutually exclusive groups of size 7, 15, 4, 10, and 12. Microprogram contains 256 words. Find total control word size under vertical encoding with branch address field.",
                        [
                            "Step 1: Calculate bits for each mutually exclusive signal group (add 1 for inactive state!):",
                            "  Group 1 (size 7): ceil(log2(7 + 1)) = ceil(log2 8) = 3 bits.",
                            "  Group 2 (size 15): ceil(log2(15 + 1)) = ceil(log2 16) = 4 bits.",
                            "  Group 3 (size 4): ceil(log2(4 + 1)) = ceil(log2 5) = 3 bits.",
                            "  Group 4 (size 10): ceil(log2(10 + 1)) = ceil(log2 11) = 4 bits.",
                            "  Group 5 (size 12): ceil(log2(12 + 1)) = ceil(log2 13) = 4 bits.",
                            "Step 2: Total control signal bits = 3 + 4 + 3 + 4 + 4 = 18 bits.",
                            "Step 3: Branch address field for 256 words = log2(256) = 8 bits.",
                            "Step 4: Total microinstruction width = 18 + 8 = 26 bits."
                        ],
                        "18 control bits + 8 address bits = 26 bits."
                    ),
                    create_worked_ex(
                        "Example 2: Control Memory Capacity in Bytes",
                        "A microprogrammed control unit has 512 microinstructions. Each microinstruction has 24 bits of vertical control signals and a next-address field. Find Control Memory size in bytes.",
                        [
                            "Step 1: Next-address field bits = log2(512) = 9 bits.",
                            "Step 2: Total control word width = 24 + 9 = 33 bits.",
                            "Step 3: Total capacity in bits = 512 * 33 = 16,896 bits.",
                            "Step 4: Rounding up each 33-bit word to byte boundary: 33 bits requires 5 bytes (40 bits).",
                            "  Capacity = 512 * 5 bytes = 2560 bytes = 2.5 KB."
                        ],
                        "512 words of 33 bits = 16,896 bits."
                    ),
                    create_worked_ex(
                        "Example 3: Single-Bus Datapath Register Transfer Timing",
                        "In a single-bus datapath, how many clock cycles are needed to execute ADD R1, R2 (R1 <- R1 + R2)?",
                        [
                            "Step 1: Cycle 1: Route R1 to temporary ALU buffer register Y: R1_out, Y_in.",
                            "Step 2: Cycle 2: Route R2 to ALU second input, perform addition, store result in output buffer Z: R2_out, ALU_Add, Z_in.",
                            "Step 3: Cycle 3: Route Z back to destination register R1: Z_out, R1_in.",
                            "Step 4: Exactly 3 clock cycles."
                        ],
                        "Requires 3 clock cycles on a single-bus architecture."
                    ),
                    create_worked_ex(
                        "Example 4: Hardwired vs Microprogrammed Trade-offs",
                        "Under what specific circumstances is a hardwired control unit strictly preferred over a microprogrammed control unit?",
                        [
                            "Step 1: When instruction execution speed and latency are the highest priority (e.g. RISC processors with single-cycle execution).",
                            "Step 2: When the instruction set is compact and stable, requiring zero post-manufacturing microcode patching.",
                            "Step 3: Microprogrammed control is preferred when ISA is complex (CISC) and upgradability is required."
                        ],
                        "Hardwired is preferred for maximum speed and simple RISC instruction sets."
                    ),
                    create_worked_ex(
                        "Example 5: Horizontal Microinstruction Savings",
                        "How many bits are saved in the control signals field by converting 32 horizontal signals into 4 groups of 8 signals?",
                        [
                            "Step 1: Horizontal signals = 32 bits.",
                            "Step 2: Vertical: 4 groups of size 8. Each group requires ceil(log2(8 + 1)) = ceil(log2 9) = 4 bits.",
                            "Step 3: Total vertical bits = 4 * 4 = 16 bits.",
                            "Step 4: Bits saved = 32 - 16 = 16 bits."
                        ],
                        "Saves 32 - 16 = 16 bits."
                    )
                ],
                "formula_cheat_sheet": [
                    "Vertical group bits: ceil(log_2(k + 1))",
                    "Next-address bits: ceil(log_2(Number of words))",
                    "Single-bus R1 <- R1 + R2: 3 cycles"
                ],
                "problem_solving_tricks": [
                    "Always add 1 for the inactive state when calculating vertical microprogram bit widths.",
                    "If the question specifies word-aligned memory, round control word bits up to nearest byte/word boundary."
                ],
                "common_gate_traps": [
                    "Forgetting the next-address field when calculating total control word width.",
                    "Calculating ceil(log2 k) instead of ceil(log2(k + 1)) for mutually exclusive control groups."
                ]
            },
            {
                "chapter_id": "coa_cache",
                "title": "Cache Memory, AMAT, Virtual Memory & TLB",
                "core_concepts": """### Memory Hierarchy, Cache Design, Virtual Memory & TLB
The memory wall bottleneck is bridged by exploiting the Principle of Locality (Temporal & Spatial) across hierarchical memory levels.

#### 1. Cache Memory Address Partitioning
Main memory address is decomposed into:
`[ Tag (t bits) | Set / Line Index (s bits) | Block / Byte Offset (b bits) ]`
- **Offset bits**: $b = \\log_2(\\text{Block Size in bytes})$.
- **Direct-Mapped ($k=1$)**: Lines $= \\frac{\\text{Cache Size}}{\\text{Block Size}}$. $s = \\log_2(\\text{Lines})$.
- **$k$-Way Set-Associative**: Sets $= \\frac{\\text{Cache Size}}{k \\times \\text{Block Size}}$. $s = \\log_2(\\text{Sets})$.
- **Fully-Associative**: Sets $= 1, s = 0$. Entire remaining address is Tag ($t = \\text{Address Bits} - b$).
- **Tag Directory Size**: $\\text{Number of Lines} \\times (\\text{Tag Bits} + \\text{Valid Bit} + \\text{Dirty Bit})$.

#### 2. Average Memory Access Time (AMAT)
$$\\text{AMAT} = T_{\\text{L1}} + (1 - h_1) \\times T_{\\text{miss\\_penalty}}$$
For a two-level cache hierarchy (L1, L2):
$$\\text{AMAT} = T_{\\text{L1}} + (1 - h_1) \\left[ T_{\\text{L2}} + (1 - h_2) T_{\\text{RAM}} \\right]$$
where $h_2$ is the *local* hit rate of L2. Global miss rate $= (1 - h_1) \\times (1 - h_2)$.

#### 3. Virtual Memory, Paging & Translation Lookaside Buffer (TLB)
Virtual Memory decouples the CPU logical address space from physical DRAM frames.
- **Paging Address Split**: Virtual Address = `[ Virtual Page Number (VPN) | Page Offset ]`.
- **Page Offset**: $p = \\log_2(\\text{Page Size})$.
- **Multi-Level Paging**: Page table size can exceed physical memory. An $m$-level page table requires $m$ memory accesses per virtual address translation in the absence of a TLB!
- **TLB (Translation Lookaside Buffer)**:
  A high-speed associative hardware cache holding active page table entries (VPN -> PPN translation).
- **Effective Memory Access Time (EMAT) with TLB**:
  $$EMAT = h_{\\text{tlb}} \\times (t_{\\text{tlb}} + t_{\\text{cache}}) + (1 - h_{\\text{tlb}}) \\times \\left( t_{\\text{tlb}} + m \\times t_{\\text{mem}} + t_{\\text{cache}} \\right)$$
  where $m$ is the number of page table levels, $h_{\\text{tlb}}$ is the TLB hit rate, $t_{\\text{tlb}}$ is TLB lookup time, and $t_{\\text{mem}}$ is DRAM access latency.
- **TLB Reach**: Total memory mapped by TLB $= \\text{Entries in TLB} \\times \\text{Page Size}$.""",
                "professors_insight": "GATE questions on EMAT and TLB are among the highest-yield questions in Computer Organization. Carefully identify whether the memory accesses for page table lookup and data fetch are concurrent or sequential, and whether page table levels $m$ is specified (e.g. 2-level paging means $m=2$ memory accesses on a TLB miss!). Also, understand that TLB hit rate alone determines whether system performance is dominated by DRAM latency.",
                "formal_theorems": [
                    "AMAT Locality Theorem: Hierarchical access time AMAT -> T_L1 as h_1 -> 1.",
                    "EMAT Multi-Level Paging Theorem: EMAT = t_{TLB} + h_{TLB} * t_c + (1 - h_{TLB}) * (m * t_{mem} + t_c)."
                ],
                "socratic_probe": {
                    "question": "If we double the page size, what happens to the TLB Reach and Page Table Size?",
                    "answer": "TLB Reach doubles (TLB entries * Page Size), allowing the TLB to cover more memory and reducing TLB miss rates. Concurrently, the number of pages in the system halves, reducing the number of entries in the Page Table and shrinking the Page Table size by 50%!"
                },
                "subtopics": [
                    {
                        "title": "Comprehensive TLB and Virtual Memory Translation",
                        "content": "On a memory access, the CPU generates a Virtual Address. The VPN is checked in parallel in the TLB: 1. **TLB Hit**: Physical Frame Number (PFN) is concatenated with the page offset to generate Physical Address immediately ($t_{\\text{TLB}}$ delay). 2. **TLB Miss**: The hardware or OS performs a page walk traversing $m$ page table levels in DRAM, loading the translation into the TLB. 3. **Page Fault**: If the present bit is 0, the page must be fetched from disk via an interrupt service routine."
                    },
                    {
                        "title": "Write Policies: Write-Through vs Write-Back",
                        "content": "In Write-Through, writes update both cache and main memory simultaneously; a Write Buffer mitigates CPU stalls. In Write-Back, writes update ONLY the cache line, setting a Dirty Bit; the block is written back to main memory only upon eviction, saving significant bus bandwidth."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "TLB", "meaning": "Translation Lookaside Buffer (Page translation cache)", "domain": "Virtual Memory"},
                    {"symbol": "EMAT", "meaning": "Effective Memory Access Time", "domain": "Virtual Memory"},
                    {"symbol": "AMAT", "meaning": "Average Memory Access Time", "domain": "Cache Memory"},
                    {"symbol": "VPN, PPN", "meaning": "Virtual Page Number and Physical Page Number", "domain": "Paging"}
                ],
                "edge_cases": [
                    "Page fault during instruction execution: The instruction must be aborted, context saved, page brought from disk, and instruction RE-EXECUTED from scratch.",
                    "Virtually Indexed, Physically Tagged (VIPT) Cache: Allows TLB translation and cache index lookup to proceed in parallel!"
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: EMAT with Multi-Level Paging and TLB",
                        "System uses 2-level paging. TLB hit rate is 95%, TLB search time is 10 ns, main memory access time is 100 ns. L1 cache hit time is 2 ns, hit rate is 100%. Find EMAT.",
                        [
                            "Step 1: On TLB hit (prob 0.95): Time = t_TLB + t_cache = 10 + 2 = 12 ns.",
                            "Step 2: On TLB miss (prob 0.05): Requires TLB search + 2 memory accesses for page tables + 1 memory/cache access for data.",
                            "  Miss time = t_TLB + 2 * t_mem + t_cache = 10 + 2(100) + 2 = 212 ns.",
                            "Step 3: EMAT = (0.95 * 12) + (0.05 * 212).",
                            "  EMAT = 11.4 + 10.6 = 22.0 ns."
                        ],
                        "EMAT = 0.95 * 12 + 0.05 * 212 = 22.0 ns."
                    ),
                    create_worked_ex(
                        "Example 2: Cache Tag Bits in 4-Way Set-Associative Cache",
                        "48-bit virtual address, 32-bit physical address. 128 KB 4-way set-associative cache with 64-byte blocks. Find Tag, Set Index, and Offset bits.",
                        [
                            "Step 1: Cache is addressed using PHYSICAL address (32 bits).",
                            "Step 2: Block size = 64 bytes = 2^6 bytes => Offset = 6 bits.",
                            "Step 3: Number of sets = Cache Size / (k * Block Size) = 128 KB / (4 * 64 B) = 131072 / 256 = 512 sets = 2^9.",
                            "Step 4: Set Index = 9 bits.",
                            "Step 5: Tag bits = Physical Address - Set Index - Offset = 32 - 9 - 6 = 17 bits."
                        ],
                        "Tag = 17 bits, Set Index = 9 bits, Offset = 6 bits."
                    ),
                    create_worked_ex(
                        "Example 3: Tag Directory Overhead Calculation",
                        "For the cache in Example 2 (512 sets, 4-way, 17-bit tag), add 1 valid bit and 1 dirty bit per line. Compute total tag directory memory in bits.",
                        [
                            "Step 1: Total cache lines = 512 sets * 4 lines/set = 2048 lines.",
                            "Step 2: Bits per line = Tag bits (17) + Valid bit (1) + Dirty bit (1) = 19 bits.",
                            "Step 3: Total directory size = 2048 * 19 bits = 38,912 bits = 4864 bytes = 4.75 KB."
                        ],
                        "Directory size = 2048 * 19 = 38,912 bits (4.75 KB)."
                    ),
                    create_worked_ex(
                        "Example 4: TLB Reach Calculation",
                        "A CPU has a 64-entry TLB. Page size is 4 KB. Determine the TLB reach. What happens if page size is increased to 2 MB (Huge Pages)?",
                        [
                            "Step 1: TLB Reach = Entries * Page Size.",
                            "Step 2: Standard 4 KB page: Reach = 64 * 4 KB = 256 KB.",
                            "Step 3: Huge Page (2 MB): Reach = 64 * 2 MB = 128 MB.",
                            "Step 4: Increasing page size expands TLB reach by 500x, eliminating TLB misses for large database buffers!"
                        ],
                        "Standard reach = 256 KB; Huge Page reach = 128 MB."
                    ),
                    create_worked_ex(
                        "Example 5: Two-Level Cache AMAT",
                        "L1 access time = 1 ns, hit rate = 90%. L2 access time = 8 ns, local hit rate = 80%. Main memory access time = 100 ns. Compute AMAT.",
                        [
                            "Step 1: L1 miss rate = 1 - 0.90 = 0.10.",
                            "Step 2: L2 penalty on L1 miss = T_L2 + (1 - h_2) * T_mem = 8 + (0.20 * 100) = 8 + 20 = 28 ns.",
                            "Step 3: AMAT = T_L1 + (1 - h_1) * (L2 penalty) = 1 + 0.10 * 28 = 1 + 2.8 = 3.8 ns."
                        ],
                        "AMAT = 1 + 0.10 * 28 = 3.8 ns."
                    )
                ],
                "formula_cheat_sheet": [
                    "AMAT = T_{L1} + (1 - h_1) * Miss_Penalty",
                    "EMAT = h_{TLB}(t_{TLB} + t_c) + (1 - h_{TLB})(t_{TLB} + m*t_{mem} + t_c)",
                    "Sets = Cache_Size / (k * Block_Size)",
                    "Tag = Phys_Addr - Set_Bits - Offset_Bits",
                    "TLB Reach = TLB_Entries * Page_Size"
                ],
                "problem_solving_tricks": [
                    "Check whether address given is virtual or physical; cache tag calculation uses PHYSICAL address unless specified virtually indexed.",
                    "On multi-level paging with TLB miss, remember to multiply DRAM access by number of page table levels m."
                ],
                "common_gate_traps": [
                    "Forgetting the 1 memory access for the final data word in addition to the m page table memory accesses on a TLB miss.",
                    "Confusing local miss rate with global miss rate in L2 cache calculations."
                ]
            },
            {
                "chapter_id": "coa_pipelining",
                "title": "Instruction Pipelining & Hazard Resolution",
                "core_concepts": """### Instruction Pipelining & Performance Optimization
Pipelining overlaps instruction execution phases to achieve throughput approaching 1 instruction per clock cycle.

#### 1. Pipeline Performance Metrics
- In a $k$-stage pipeline with clock cycle $\\tau$, executing $N$ instructions takes:
  $$T_{\\text{pipe}} = (k + N - 1) \\times \\tau$$
- **Ideal Speedup ($S$)**:
  $$S = \\frac{N \\times k \\tau}{(k + N - 1) \\tau} \\xrightarrow{N \\to \\infty} k$$
- **Clock Period ($\\tau$)**: Determined strictly by the **slowest** pipeline stage delay plus inter-stage register delay $t_{\\text{reg}}$:
  $$\\tau = \\max(t_1, t_2, \\dots, t_k) + t_{\\text{reg}}$$
- **Cycles Per Instruction (CPI)**: $\\text{Actual CPI} = \\text{Ideal CPI} (1) + \\text{Stall Cycles per Instruction}$.

#### 2. Pipeline Hazards & Resolution
- **Structural Hazard**: Hardware resource conflict (e.g. unified memory accessed simultaneously by IF and MEM). Resolved by duplicating hardware (Harvard architecture: separate I-Cache and D-Cache).
- **Data Hazard**: Arises from data dependencies across instructions:
  - **RAW (Read-After-Write / True Dependency)**: Instruction $J$ attempts to read operand before Instruction $I$ writes it. Resolved by **Operand Forwarding** or hardware stalls (bubbles).
  - **WAR (Write-After-Read / Anti-dependency)** and **WAW (Write-After-Write / Output dependency)**: Occur in out-of-order execution; resolved via Register Renaming.
  - **Load-Use Hazard**: Data loaded from memory is only available after the MEM stage. Even with operand forwarding, a load followed immediately by an ALU consumer requires **1 mandatory stall cycle**!
- **Control Hazard (Branch Hazards)**: Caused by branch instructions.
  - Branch Penalty $= (k_{\\text{branch}} - 1)$ cycles until target address and condition are resolved.
  - Mitigated via Static Branch Prediction (Assume Taken / Not Taken), Dynamic 2-bit branch predictors, and Delayed Branching (filling branch delay slot).""",
                "professors_insight": "In GATE pipeline problems, students frequently claim operand forwarding eliminates all data hazard stalls. That is FALSE for the Load-Use hazard! In standard 5-stage MIPS (IF, ID, EX, MEM, WB), a LOAD instruction produces data at the end of MEM (stage 4), while an immediate consumer ALU instruction requires it at the start of EX (stage 3). Forwarding backward in time is physically impossible; 1 stall cycle is mathematically mandatory.",
                "formal_theorems": [
                    "Pipeline Speedup Limit: S <= k, with equality iff N -> infty and zero pipeline stalls exist.",
                    "Load-Use Stall Invariant: In in-order 5-stage pipelines, a dependent instruction following a LOAD requires at least 1 stall cycle even with forwarding."
                ],
                "socratic_probe": {
                    "question": "If a pipeline has 5 stages with delays 5ns, 7ns, 12ns, 8ns, 6ns, and register delay is 1ns, by how much does splitting the 12ns stage into two 6ns stages increase throughput?",
                    "answer": "Initially, tau = max(5, 7, 12, 8, 6) + 1 = 12 + 1 = 13 ns. After splitting stage 3, delays are 5, 7, 6, 6, 8, 6. New tau = max(delays) + 1 = 8 + 1 = 9 ns. Throughput increases by 13 / 9 approx 1.44x (44.4% throughput gain)."
                },
                "subtopics": [
                    {
                        "title": "Operand Forwarding Data Paths",
                        "content": "Forwarding multiplexers at ALU inputs take forwarded data directly from EX/MEM or MEM/WB pipeline registers. For ALU-ALU dependencies (e.g. `ADD R1, R2, R3` followed by `SUB R4, R1, R5`), forwarding routes the result from EX stage output directly into EX input of next cycle, achieving 0 stalls."
                    },
                    {
                        "title": "Branch Prediction and Delay Slots",
                        "content": "Delayed branching reorders the instruction sequence such that the instruction following the branch (in the branch delay slot) is always executed regardless of branch evaluation, neutralizing 1 cycle of branch penalty."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "CPI", "meaning": "Cycles Per Instruction", "domain": "Architecture"},
                    {"symbol": "\\tau", "meaning": "Clock period = max(stage delay) + register delay", "domain": "ns"},
                    {"symbol": "RAW", "meaning": "Read After Write (True dependency)", "domain": "Data Hazards"}
                ],
                "edge_cases": [
                    "Load followed by Store: LOAD R1, 0(R2) followed by STORE R1, 0(R3). Forwarding can feed MEM directly into MEM stage with 0 stalls!",
                    "Branch target in same cycle: Branch condition resolved in ID stage with dedicated adder reduces branch penalty to 1 cycle."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Pipeline Speedup over Non-Pipelined System",
                        "5-stage pipeline has stage delays 5 ns, 7 ns, 10 ns, 8 ns, 6 ns. Register delay = 1 ns. 1000 instructions executed. Compute speedup over non-pipelined system.",
                        [
                            "Step 1: Clock period tau = max(5, 7, 10, 8, 6) + 1 = 10 + 1 = 11 ns.",
                            "Step 2: Non-pipelined execution time per instruction = sum of stage delays = 5 + 7 + 10 + 8 + 6 = 36 ns.",
                            "  Total non-pipe time = 1000 * 36 ns = 36,000 ns.",
                            "Step 3: Pipelined time = (k + N - 1) * tau = (5 + 1000 - 1) * 11 = 1004 * 11 = 11,044 ns.",
                            "Step 4: Speedup S = 36,000 / 11,044 = 3.26x."
                        ],
                        "Speedup S = 36,000 / 11,044 approx 3.26."
                    ),
                    create_worked_ex(
                        "Example 2: CPI with Branch Stalls",
                        "Ideal CPI = 1. 25% of instructions are branch instructions. 60% of branches are taken, incurring 3 stall cycles. Untaken branches incur 0 stalls. Find actual CPI.",
                        [
                            "Step 1: Stall cycles per branch instruction = 0.60 * 3 + 0.40 * 0 = 1.8 cycles.",
                            "Step 2: Overall stall cycles per instruction = 0.25 * 1.8 = 0.45 cycles.",
                            "Step 3: Actual CPI = Ideal CPI + Stalls = 1 + 0.45 = 1.45."
                        ],
                        "CPI = 1 + 0.25 * (0.60 * 3) = 1.45."
                    ),
                    create_worked_ex(
                        "Example 3: RAW Hazard Resolution with and without Forwarding",
                        "Sequence: I1: ADD R1, R2, R3; I2: SUB R4, R1, R5; I3: OR R6, R1, R7. Count stalls with and without forwarding in 5-stage MIPS.",
                        [
                            "Step 1: Without forwarding: R1 written in WB stage (cycle 5), read in ID stage (cycle 2).",
                            "  I2 needs R1 in cycle 3 -> stalled for 2 cycles (cycles 3, 4).",
                            "  I3 needs R1 in cycle 4 -> stalled for 1 cycle.",
                            "  Total stalls = 2 stalls.",
                            "Step 2: With forwarding: I1 result forwarded from EX/MEM output to I2 EX input (cycle 4) -> 0 stalls.",
                            "  Forwarded to I3 from MEM/WB -> 0 stalls.",
                            "Step 3: Total stalls with forwarding = 0."
                        ],
                        "Without forwarding = 2 stalls; With forwarding = 0 stalls."
                    ),
                    create_worked_ex(
                        "Example 4: Load-Use Hazard Stall Identification",
                        "I1: LW R1, 0(R2); I2: ADD R3, R1, R4. Determine stall cycles with forwarding.",
                        [
                            "Step 1: LW loads data into R1 in MEM stage (cycle 4).",
                            "Step 2: ADD requires R1 at start of EX stage (cycle 3).",
                            "Step 3: Forwarding from end of MEM (cycle 4) to start of EX (cycle 3) is backward in time.",
                            "Step 4: ADD is stalled for 1 cycle, moving its EX stage to cycle 4.",
                            "Step 5: Exactly 1 stall cycle is required."
                        ],
                        "Load-Use hazard requires 1 stall cycle even with forwarding."
                    ),
                    create_worked_ex(
                        "Example 5: Pipeline Efficiency and Throughput",
                        "A 4-stage pipeline operates at 1 GHz. Find its maximum instruction throughput.",
                        [
                            "Step 1: Clock period tau = 1 / 1 GHz = 1 ns.",
                            "Step 2: Ideal steady-state throughput = 1 instruction per cycle = 1 instruction per ns.",
                            "Step 3: Maximum throughput = 10^9 instructions per second (1000 MIPS)."
                        ],
                        "Max throughput = 10^9 instructions/sec = 1000 MIPS."
                    )
                ],
                "formula_cheat_sheet": [
                    "T_{pipe} = (k + N - 1) * tau",
                    "tau = max(stage_delays) + t_{reg}",
                    "Actual CPI = 1 + Stalls_per_instruction",
                    "Speedup = (N * Non_pipe_time) / ((k + N - 1) * tau)"
                ],
                "problem_solving_tricks": [
                    "Clock period of pipeline is ALWAYS bounded by the slowest stage + register overhead.",
                    "Load-use dependency requires 1 stall cycle with forwarding; 2 stalls without."
                ],
                "common_gate_traps": [
                    "Assuming speedup equals number of stages k for small N (only true as N -> infty).",
                    "Ignoring register delay t_reg when computing clock period tau."
                ]
            },
            {
                "chapter_id": "coa_io_dma",
                "title": "I/O Interfaces, Interrupts & DMA",
                "core_concepts": """### Input/Output Interfacing, Interrupts & DMA
Efficient data exchange between CPU, RAM, and peripheral devices requires minimal processor overhead.

#### 1. I/O Data Transfer Paradigms
- **Programmed I/O (Polling)**: CPU executes a continuous polling loop checking device status register.
  - Completely ties up CPU; wastes millions of execution cycles.
- **Interrupt-Driven I/O**: Device triggers an asynchronous hardware interrupt line when ready.
  - CPU suspends current process, saves state (PC and PSW to stack), executes Interrupt Service Routine (ISR), and restores state via `IRET`.
- **Direct Memory Access (DMA)**: Hardware controller transfers data blocks directly between peripheral and main memory over the system bus without passing through CPU registers.

#### 2. DMA Operating Modes & Bus Arbitration
- **Burst Mode (Block Transfer)**: DMA seizes the system bus, transfers the entire block of data, and releases bus back to CPU.
  - CPU is halted / locked out of bus for the full transfer duration.
- **Cycle Stealing Mode**: DMA steals 1 memory bus cycle from the CPU per word transferred.
  - CPU slowdown fraction:
    $$\\text{CPU Slowdown} = \\frac{\\text{Device Transfer Rate (bytes/s)}}{\\text{Bus Transfer Bandwidth (bytes/s)}} = \\frac{R_{\\text{dev}} \\times t_{\\text{bus}}}{\\text{Word Size}}$$

#### 3. Interrupt Priorities & Daisy Chaining
- **Vectored Interrupt**: Device sends interrupt vector address directly on data bus.
- **Non-Vectored**: CPU jumps to fixed ISR address and polls all devices.
- **Daisy Chain Priority**: Hardware priority chain where Interrupt Acknowledge (INTA) signal propagates serially through devices. Devices physically closest to the CPU have the highest priority.""",
                "professors_insight": "In DMA cycle stealing questions, the standard trap is confusing device transfer rate (bytes/sec) with bus cycle time (seconds/word). Always convert the device transfer rate into words transferred per second, then multiply by the bus cycle time to determine the stolen fraction of CPU time.",
                "formal_theorems": [
                    "Cycle Stealing Slowdown Theorem: CPU Degradation Fraction = (Device Byte Rate / Word Size) * Bus Cycle Time.",
                    "Daisy Chain Priority Theorem: Device i consumes INTA iff it raised an interrupt request, blocking propagation to devices j > i."
                ],
                "socratic_probe": {
                    "question": "Can DMA transfer data if the CPU is in the middle of fetching an instruction from L1 Cache?",
                    "answer": "Yes! If the CPU is executing from on-chip L1 Cache, it does NOT need the main memory system bus during that cycle. DMA can transfer data to/from DRAM concurrently without stealing CPU cycles (Transparent DMA mode)."
                },
                "subtopics": [
                    {
                        "title": "DMA Controller Architecture",
                        "content": "A DMA controller contains: 1. Address Register (holds current memory pointer). 2. Word Count Register (decremented after each word transfer; raises interrupt when count reaches 0). 3. Control & Status Registers. DMA handshakes via Bus Request (BR) and Bus Grant (BG) lines."
                    },
                    {
                        "title": "Interrupt Latency Components",
                        "content": "Interrupt latency is the time between device raising interrupt and start of first ISR instruction: 1. Complete current instruction execution ($T_{\\text{exec}}$). 2. Save PC and Processor Status Word to stack. 3. Fetch interrupt vector from bus and load into PC."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "DMA", "meaning": "Direct Memory Access controller", "domain": "Hardware Architecture"},
                    {"symbol": "ISR", "meaning": "Interrupt Service Routine", "domain": "Firmware / OS"},
                    {"symbol": "INTA", "meaning": "Interrupt Acknowledge signal", "domain": "Bus Protocol"}
                ],
                "edge_cases": [
                    "Interrupt during non-maskable interrupt (NMI): NMI cannot be masked by software; handles hardware power failures or memory parity errors immediately.",
                    "Burst DMA bus starvation: High-speed burst DMA can cause CPU instruction starvation if burst block is excessively large."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: DMA Cycle Stealing CPU Slowdown",
                        "Hard disk transfers data at 4 MB/sec in cycle stealing mode. Word size is 4 bytes. CPU bus cycle is 100 ns. Calculate the percentage of CPU time stolen by DMA.",
                        [
                            "Step 1: Words transferred per second = (4 * 10^6 bytes/sec) / 4 bytes = 1,000,000 words/sec.",
                            "Step 2: Each word transfer steals 1 bus cycle = 100 ns = 100 * 10^{-9} sec.",
                            "Step 3: Total time stolen per second = 1,000,000 * 100 * 10^{-9} = 0.10 seconds = 100 ms.",
                            "Step 4: Percentage of CPU time stolen = (0.10 / 1.0) * 100% = 10%."
                        ],
                        "CPU slowdown = 1,000,000 words/sec * 100 ns = 10%."
                    ),
                    create_worked_ex(
                        "Example 2: Polling Overhead vs Interrupts",
                        "A keyboard device is polled every 10 ms. Polling routine takes 200 CPU cycles. CPU frequency is 100 MHz. Find polling overhead.",
                        [
                            "Step 1: Polls per second = 1 / 0.010 = 100 polls/sec.",
                            "Step 2: CPU cycles spent polling per second = 100 * 200 = 20,000 cycles/sec.",
                            "Step 3: Total CPU cycles available per second = 100 * 10^6 = 100,000,000 cycles.",
                            "Step 4: Overhead = 20,000 / 100,000,000 = 0.0002 = 0.02%."
                        ],
                        "Polling overhead is 0.02%."
                    ),
                    create_worked_ex(
                        "Example 3: Daisy Chaining Hardware Priority",
                        "In a daisy chain interrupt system with 4 devices D1, D2, D3, D4, which device is serviced if D2 and D4 interrupt simultaneously?",
                        [
                            "Step 1: In daisy chaining, INTA propagates from CPU through D1 -> D2 -> D3 -> D4.",
                            "Step 2: When INTA reaches D2, D2 has an active request, so it intercepts the grant signal and places its vector on the bus.",
                            "Step 3: D2 does not propagate INTA downstream to D3 and D4.",
                            "Step 4: Therefore, D2 is serviced first."
                        ],
                        "D2 is serviced first because it is physically closer to the CPU on the grant line."
                    ),
                    create_worked_ex(
                        "Example 4: Burst Mode DMA Transfer Duration",
                        "A network card transfers a 64 KB block using DMA burst mode at a bus bandwidth of 20 MB/sec. For how long is the CPU halted?",
                        [
                            "Step 1: Block size = 64 KB = 64 * 1024 bytes = 65,536 bytes.",
                            "Step 2: Bus bandwidth = 20 MB/sec = 20 * 10^6 bytes/sec.",
                            "Step 3: Time = 65,536 / (20 * 10^6) = 3.2768 ms.",
                            "Step 4: The CPU is halted for 3.28 ms."
                        ],
                        "Halt time = 64 KB / 20 MB/sec approx 3.28 ms."
                    ),
                    create_worked_ex(
                        "Example 5: Memory-Mapped I/O vs Isolated (I/O-Mapped) I/O",
                        "Compare address space impact and instruction set differences between Memory-Mapped and Isolated I/O.",
                        [
                            "Step 1: Memory-Mapped I/O: I/O devices share the same address space as RAM. Standard memory instructions (MOV, LOAD, STORE) access I/O. Reduces usable RAM address space.",
                            "Step 2: Isolated I/O: Separate address space for I/O. Requires special instructions (IN, OUT). Preserves full RAM address space; requires distinct control lines (IOR, IOW vs MEMR, MEMW)."
                        ],
                        "Memory-mapped uses standard memory instructions; isolated uses dedicated IN/OUT instructions."
                    )
                ],
                "formula_cheat_sheet": [
                    "Cycle Steal Overhead = (Data Rate / Word Size) * Bus Cycle Time",
                    "DMA Burst Time = Block Size / Bus Bandwidth",
                    "Polling Overhead = (Polls/sec * Cycles/poll) / CPU Frequency"
                ],
                "problem_solving_tricks": [
                    "Always divide device byte rate by word size before multiplying by bus cycle time in cycle stealing problems.",
                    "In daisy chaining, physical closeness to the CPU directly determines hardware priority."
                ],
                "common_gate_traps": [
                    "Confusing bit rate (Mbps) with byte rate (MBps) in DMA calculations.",
                    "Assuming interrupts can be serviced instantly without waiting for the current instruction to complete."
                ]
            }
        ]
    }
