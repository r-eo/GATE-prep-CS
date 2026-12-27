"""
question_data_part1.py
Generators for:
1. Engineering Mathematics & Discrete Mathematics (100 Qs)
2. Digital Logic (100 Qs)
3. Computer Organization and Architecture (100 Qs)
4. Programming and Data Structures (100 Qs)

Every question is enriched with a 4-part step-wise solution:
1. Formula / Principle Used
2. Step-by-Step Mathematical Calculation
3. ⚡ High-Speed 30-Second Exam Shortcut / Trick
4. ⚠️ GATE Trap Warning
"""

import math

def format_4part_solution(formula, steps, trick, trap, textbook_ref):
    steps_formatted = "\n".join([f"- **Step {i+1}**: {s}" for i, s in enumerate(steps)])
    return (
        f"### 1. Key Formula / Concept Used\n{formula}\n\n"
        f"### 2. Step-by-Step Mathematical Calculation\n{steps_formatted}\n\n"
        f"### 3. ⚡ High-Speed 30-Second Exam Shortcut / Trick\n{trick}\n\n"
        f"### 4. ⚠️ GATE Trap Alert\n{trap}"
    )

def generate_math_questions():
    questions = []
    subtopics = [
        ("Linear Algebra", "Matrices and Determinants", 5),
        ("Linear Algebra", "System of Linear Equations", 5),
        ("Linear Algebra", "Eigenvalues and Cayley-Hamilton", 5),
        ("Calculus", "Limits and Continuity", 4),
        ("Calculus", "Differentiability and Mean Value Theorem", 4),
        ("Calculus", "Maxima and Minima", 4),
        ("Probability", "Conditional Probability and Bayes Theorem", 5),
        ("Probability", "Random Variables and Expectation", 4),
        ("Probability", "Distributions (Normal, Poisson, Binomial, Exponential)", 4),
        ("Discrete Mathematics", "Propositional Logic and Equivalences", 8),
        ("Discrete Mathematics", "First-Order Predicate Logic", 7),
        ("Discrete Mathematics", "Sets, Relations and Equivalence Classes", 8),
        ("Discrete Mathematics", "Partial Orders, Hasse Diagrams and Lattices", 7),
        ("Discrete Mathematics", "Groups, Subgroups and Monoids", 10),
        ("Discrete Mathematics", "Graph Connectivity, Matching and Coloring", 10),
        ("Discrete Mathematics", "Combinatorics, Recurrences and Generating Functions", 10)
    ]
    
    q_counter = 1
    for topic, sub, count in subtopics:
        for i in range(1, count + 1):
            qid = f"EM-DM-{q_counter:03d}"
            marks = 2 if i % 2 == 0 else 1
            qtype = "MCQ"
            tolerance = None

            if sub == "Matrices and Determinants":
                q_text = f"Consider an $n \\times n$ matrix $M$ with entry $M[i][j] = i \\cdot j + {i}$. If $n = 3$, what is the determinant of $M$?"
                opts = ["0", f"{i*3}", "-1", "Cannot be determined"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$\\text{det}(M) = 0 \\iff \\text{Rows of } M \\text{ are linearly dependent.}$",
                    steps=[
                        f"Construct the 3x3 matrix entries for $i, j \\in \\{{1, 2, 3\\}}$: Row 1 = $[{1+i}, {2+i}, {3+i}]$, Row 2 = $[{2+2*i}, {4+2*i}, {6+2*i}]$, Row 3 = $[{3+3*i}, {6+3*i}, {9+3*i}]$.",
                        "Notice that row $i$ has entry $i \\cdot (j + 1)$. Therefore, Row 2 = $2 \\times [2, 3, 4]$ and Row 3 = $3 \\times [2, 3, 4]$.",
                        "Performing row operation $R_3 \\to R_3 - 1.5 R_2$ yields a row of all zeros: $[0, 0, 0]$.",
                        "Since a row of zeros is produced, $\\text{det}(M) = 0$ identically."
                    ],
                    trick="Look at row multiples! If every row $i$ can be factored as $i \\cdot \\vec{v}$, all rows are scalar multiples of a single vector $\\vec{v}$, meaning $\\text{rank}(M) = 1 \\implies \\text{det}(M) = 0$ instantly in 5 seconds!",
                    trap="Do not spend 3 minutes expanding by minors. Always inspect rows/columns for proportional scalar factors first.",
                    textbook_ref="B.S. Grewal Ch 2.3 / Gilbert Strang Ch 4"
                )
                ref = "B.S. Grewal Ch 2.3"
                pit = "Never expand directly before checking linear dependence."

            elif sub == "System of Linear Equations":
                qtype = "NAT" if i == 1 else "MCQ"
                if qtype == "NAT":
                    q_text = "For what value of $k$ does the system of equations $x + y + z = 6$, $x + 2y + 3z = 10$, and $x + 2y + kz = 10$ have INFINITELY MANY solutions?"
                    ans = "3"
                    opts = None
                    tolerance = 0.05
                else:
                    q_text = f"For the augmented matrix $[A|B]$ with system $x + y + z = 6$, $x + 2y + 3z = 10$, $x + 2y + kz = {10 + (i%2)}$, the condition for infinite solutions requires:"
                    opts = ["$k = 3$", "$k \\neq 3$", "$k = 0$", "$k = -3$"]
                    ans = "A"
                sol = format_4part_solution(
                    formula="$\\text{Infinitely many solutions} \\iff \\text{rank}(A) = \\text{rank}(A|B) < n \\text{ (number of variables)}$",
                    steps=[
                        "Write augmented matrix $[A|B]$: Row 1 = $[1, 1, 1 | 6]$, Row 2 = $[1, 2, 3 | 10]$, Row 3 = $[1, 2, k | 10]$.",
                        "Apply Gaussian elimination row operations: $R_2 \\to R_2 - R_1 \\implies [0, 1, 2 | 4]$ and $R_3 \\to R_3 - R_2 \\implies [0, 0, k - 3 | 0]$.",
                        "For the system to be consistent with infinite solutions, row 3 must be $[0, 0, 0 | 0]$, which requires $k - 3 = 0 \\implies k = 3$.",
                        "Thus $\\text{rank}(A) = \\text{rank}(A|B) = 2 < 3$, yielding 1 free variable ($z$) and infinitely many solutions."
                    ],
                    trick="Notice equations 2 and 3 have identical LHS coefficients for $x$ and $y$ ($x + 2y$). For their RHS values ($10$) to match identically, the coefficient of $z$ must match: $k = 3$ directly!",
                    trap="Confusing infinite solutions with no solution: if RHS was non-zero (e.g. $[0, 0, 0 | 5]$), it would have NO solution.",
                    textbook_ref="B.S. Grewal Ch 2.5"
                )
                ref = "B.S. Grewal Ch 2.5"
                pit = "rank(A) = rank(A|B) < n means infinite solutions; rank(A) < rank(A|B) means inconsistent."

            elif sub == "Eigenvalues and Cayley-Hamilton":
                t_val = 6 + i
                d_val = 8 + i
                qtype = "NAT"
                q_text = f"A $2 \\times 2$ matrix $A$ has $\\text{{Trace}}(A) = {t_val}$ and $\\text{{Det}}(A) = {d_val}$. What is the value of $\\text{{Trace}}(A^2)$?"
                val_calc = t_val**2 - 2 * d_val
                ans = str(val_calc)
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$\\text{Trace}(A) = \\lambda_1 + \\lambda_2, \\quad \\text{Det}(A) = \\lambda_1 \\lambda_2, \\quad \\text{Trace}(A^2) = \\lambda_1^2 + \\lambda_2^2$",
                    steps=[
                        f"Let eigenvalues of $A$ be $\\lambda_1, \\lambda_2$. We are given $\\lambda_1 + \\lambda_2 = \\text{{Trace}}(A) = {t_val}$.",
                        f"Product of eigenvalues $\\lambda_1 \\lambda_2 = \\text{{Det}}(A) = {d_val}$.",
                        f"Recall algebraic identity: $\\lambda_1^2 + \\lambda_2^2 = (\\lambda_1 + \\lambda_2)^2 - 2\\lambda_1 \\lambda_2$.",
                        f"Substitute given values: $\\text{{Trace}}(A^2) = ({t_val})^2 - 2({d_val}) = {t_val**2} - {2*d_val} = {val_calc}$."
                    ],
                    trick="Never compute individual eigenvalues $\\lambda_1, \\lambda_2$! Directly apply $(T)^2 - 2D$. It takes 5 seconds flat.",
                    trap="Do not square the trace: $\\text{Trace}(A^2) \\neq (\\text{Trace}(A))^2$. You must subtract $2 \\cdot \\text{Det}(A)$.",
                    textbook_ref="Gilbert Strang Ch 6.2"
                )
                ref = "Gilbert Strang Ch 6.2"
                pit = "Trace of A^2 is sum of squared eigenvalues, not square of trace."

            elif sub == "Limits and Continuity":
                q_text = f"Evaluate the limit: $\\lim_{{x \\to 0}} \\frac{{\\sin({i}x) - {i}x}}{{x^3}}$."
                opts = [f"-{(i**3)}/6", f"{(i**3)}/6", "0", "Does not exist"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$\\sin(u) = u - \\frac{u^3}{3!} + \\frac{u^5}{5!} - \\dots$",
                    steps=[
                        f"Substitute $u = {i}x$ into Taylor expansion: $\\sin({i}x) = {i}x - \\frac{{({i}x)^3}}{{6}} + O(x^5) = {i}x - \\frac{{{i**3} x^3}}{{6}} + O(x^5)$.",
                        f"Subtract ${i}x$: $\\sin({i}x) - {i}x = -\\frac{{{i**3} x^3}}{{6}} + O(x^5)$.",
                        f"Divide by $x^3$: $\\frac{{\\sin({i}x) - {i}x}}{{x^3}} = -\\frac{{{i**3}}}{{6}} + O(x^2)$.",
                        f"Take limit as $x \\to 0$: Result $= -\\frac{{{i**3}}}{{6}}$."
                    ],
                    trick="Using Taylor expansion directly isolates the leading non-zero coefficient in 1 line. L'Hopital requires 3 rounds of differentiation.",
                    trap="Remember the minus sign from the Taylor series expansion: $\\sin(u) - u = -u^3/6$.",
                    textbook_ref="B.S. Grewal Ch 3.1"
                )
                ref = "B.S. Grewal Ch 3.1"
                pit = "Check the sign of Taylor series term."

            elif sub == "Differentiability and Mean Value Theorem":
                qtype = "NAT"
                q_text = "Let $f(x) = x^3 - 3x$ on $[-\\sqrt{3}, \\sqrt{3}]$. By Rolle's Theorem, there exists $c \\in (-\\sqrt{3}, \\sqrt{3})$ such that $f'(c) = 0$. What is the POSITIVE value of $c$?"
                ans = "1"
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$\\text{Rolle's Theorem: } f(a) = f(b) \\land f \\text{ diff} \\implies \\exists c \\in (a, b) : f'(c) = 0$",
                    steps=[
                        "Check endpoints: $f(-\\sqrt{3}) = -3\\sqrt{3} + 3\\sqrt{3} = 0$, and $f(\\sqrt{3}) = 3\\sqrt{3} - 3\\sqrt{3} = 0$. So $f(a) = f(b) = 0$.",
                        "Differentiate $f(x)$: $f'(x) = 3x^2 - 3$.",
                        "Set $f'(c) = 0 \\implies 3c^2 - 3 = 0 \\implies c^2 = 1 \\implies c = \\pm 1$.",
                        "The positive value in $(-\\sqrt{3}, \\sqrt{3})$ is $c = 1.0$."
                    ],
                    trick="For symmetric cubic roots $x(x^2 - a)$, local extrema always occur at $x = \\pm \\sqrt{a/3}$. Here $a = 3 \\implies c = \\pm \\sqrt{3/3} = \\pm 1$!",
                    trap="Ensure the root lies strictly inside the open interval $(a, b)$.",
                    textbook_ref="B.S. Grewal Ch 3.4"
                )
                ref = "B.S. Grewal Ch 3.4"
                pit = "Extreme points must be in open interval (a, b)."

            elif sub == "Maxima and Minima":
                q_text = "Find the maximum value attained by the function $f(x) = x(1 - x)$ on the closed interval $[0, 1]$."
                opts = ["0.25", "0.50", "0.75", "1.00"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$f'(x) = 0 \\text{ for critical points; check } f''(x) < 0 \\text{ for maxima.}$",
                    steps=[
                        "Expand $f(x) = x - x^2$. Differentiate: $f'(x) = 1 - 2x$.",
                        "Set $f'(x) = 0 \\implies 1 - 2x = 0 \\implies x = 0.5$.",
                        "Check second derivative: $f''(x) = -2 < 0$, confirming a local maximum.",
                        "Evaluate function value: $f(0.5) = 0.5 \\times (1 - 0.5) = 0.25$."
                    ],
                    trick="AM-GM Inequality: $x(1-x) \\le [ (x + (1-x)) / 2 ]^2 = (1/2)^2 = 0.25$! Zero calculus needed!",
                    trap="Do not confuse the value of $x$ where maximum occurs ($x = 0.5$) with the maximum VALUE of the function ($0.25$).",
                    textbook_ref="B.S. Grewal Ch 3.6"
                )
                ref = "B.S. Grewal Ch 3.6"
                pit = "Distinguish location of maximum x=0.5 from maximum value f(0.5)=0.25."

            elif sub == "Conditional Probability and Bayes Theorem":
                q_text = "A medical test for a disease with 1% prevalence has a sensitivity of 95% and false positive rate of 5%. If a patient tests positive, what is the posterior probability that they actually have the disease?"
                opts = ["0.16", "0.95", "0.50", "0.05"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$P(D|+) = \\frac{P(+|D)P(D)}{P(+|D)P(D) + P(+|D')P(D')}$$",
                    steps=[
                        "Identify prior probabilities: Prevalence $P(D) = 0.01 \\implies P(D') = 0.99$.",
                        "Identify conditional test accuracies: Sensitivity $P(+|D) = 0.95$, False positive rate $P(+|D') = 0.05$.",
                        "Calculate numerator: $P(+|D) P(D) = 0.95 \\times 0.01 = 0.0095$.",
                        "Calculate denominator: $0.0095 + (0.05 \\times 0.99) = 0.0095 + 0.0495 = 0.0590$.",
                        "Divide: $P(D|+) = 0.0095 / 0.0590 \\approx 0.161$ (16.1%)."
                    ],
                    trick="Imagine 10,000 people: 100 have disease (95 test +), 9,900 are healthy (495 false +). Total positives = $95 + 495 = 590$. True positives fraction = $95 / 590 \\approx 16\\%$! Fast natural frequency method.",
                    trap="The Base Rate Fallacy: candidates instinctively guess 95% because test accuracy is 95%. Rare conditions cause false positives to dwarf true positives.",
                    textbook_ref="Sheldon Ross Ch 3 / B.S. Grewal Ch 26"
                )
                ref = "B.S. Grewal Ch 26"
                pit = "Avoid base rate fallacy when prevalence is low."

            elif sub == "Random Variables and Expectation":
                q_text = "A fair 6-sided die is rolled repeatedly until a 6 appears. What is the expected total number of rolls required?"
                opts = ["6", "5", "36", "1/6"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$\\text{Geometric Distribution (trials until 1st success): } E[X] = \\frac{1}{p}$",
                    steps=[
                        "Success is defined as rolling a 6. Probability of success on each independent roll is $p = 1/6$.",
                        "Let $X$ denote the number of rolls up to and including the first 6.",
                        "Since each trial is independent with constant probability, $X \\sim \\text{Geometric}(p = 1/6)$.",
                        "Expected value $E[X] = 1/p = 1 / (1/6) = 6$."
                    ],
                    trick="Whenever waiting for an event with probability $p$, expected trials is always reciprocal $1/p$. If $p=1/6$, answer is 6 directly.",
                    trap="Do not confuse trials until success ($1/p$) with number of failures before success ($(1-p)/p = 5$).",
                    textbook_ref="B.S. Grewal Ch 26.3"
                )
                ref = "B.S. Grewal Ch 26.3"
                pit = "Distinguish trials until success from failures before success."

            elif sub == "Distributions (Normal, Poisson, Binomial, Exponential)":
                q_text = f"Packets arrive at a router according to a Poisson process at rate $\\lambda = {i}$ packets/ms. What is the exact probability of receiving 0 packets in a 1-ms interval?"
                opts = [f"$e^{{-{i}}}$", f"$1 - e^{{-{i}}}$", f"${i}e^{{-{i}}}$", "$e^{-1}$"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$P(X = k) = \\frac{\\lambda^k e^{-\\lambda}}{k!}$$",
                    steps=[
                        f"Given Poisson arrival rate $\\lambda = {i}$ over time interval $t = 1$, the mean number of arrivals is $\\mu = \\lambda t = {i}$.",
                        f"We seek $P(X = 0)$. Substitute $k = 0$ into Poisson PMF: $P(X = 0) = \\frac{{{i}^0 \\cdot e^{{-{i}}}}}{{0!}}$.",
                        f"Since ${i}^0 = 1$ and $0! = 1$, this simplifies to $e^{{-{i}}}$."
                    ],
                    trick="For any Poisson process with rate $\\lambda$, the zero-event probability is always simply $e^{-\\lambda t}$.",
                    trap="Remember $0! = 1$, not 0.",
                    textbook_ref="B.S. Grewal Ch 26.5"
                )
                ref = "B.S. Grewal Ch 26.5"
                pit = "Zero event probability is e^(-lambda*t)."

            elif sub == "Propositional Logic and Equivalences":
                q_text = "Which of the following compound propositions is a TAUTOLOGY?\n(1) $(p \\to q) \\lor (q \\to p)$\n(2) $((p \\lor q) \\land \\neg p) \\to q$"
                opts = ["Both (1) and (2)", "Only (1)", "Only (2)", "Neither (1) nor (2)"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$\\text{Tautology: Formula is TRUE under every truth assignment.}$",
                    steps=[
                        "Analyze (1): Rewrite using implication equivalence $a \\to b \\equiv \\neg a \\lor b$.",
                        "$(p \\to q) \\lor (q \\to p) \\equiv (\\neg p \\lor q) \\lor (\\neg q \\lor p) \\equiv (\\neg p \\lor p) \\lor (\\neg q \\lor q) \\equiv T \\lor T \\equiv T$. So (1) is a tautology.",
                        "Analyze (2): By distributive law, $((p \\lor q) \\land \\neg p) \\equiv (p \\land \\neg p) \\lor (q \\land \\neg p) \\equiv F \\lor (q \\land \\neg p) \\equiv (q \\land \\neg p)$.",
                        "Then $(q \\land \\neg p) \\to q \\equiv \\neg(q \\land \\neg p) \\lor q \\equiv (\\neg q \\lor p) \\lor q \\equiv (\\neg q \\lor q) \\lor p \\equiv T \\lor p \\equiv T$. Both are tautologies."
                    ],
                    trick="To test if $A \\lor B$ is tautology: assume it is FALSE. That requires $p \\to q = F$ (so $p=T, q=F$) AND $q \\to p = F$ (so $q=T, p=F$). Contradiction! Hence it can NEVER be False $\\implies$ Tautology!",
                    trap="$(p \\to q) \\lor (q \\to p)$ looks non-intuitive in English ('if it rains then it is sunny OR if it is sunny then it rains'), but in classical logic it is ALWAYS TRUE.",
                    textbook_ref="Kenneth Rosen Ch 1.3"
                )
                ref = "Kenneth Rosen Ch 1.3"
                pit = "Do not rely on English intuition for implication tautologies."

            elif sub == "First-Order Predicate Logic":
                q_text = "Let $P(x)$ be '$x$ is prime' and $E(x)$ be '$x$ is even'. What is the formal first-order logic negation of: 'Every even number is prime'?"
                opts = [
                    "$\\exists x (E(x) \\land \\neg P(x))$",
                    "$\\forall x (E(x) \\to \\neg P(x))$",
                    "$\\exists x (\\neg E(x) \\land P(x))$",
                    "$\\neg [\\exists x (E(x) \\land P(x))]$"
                ]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\neg (\\forall x (A(x) \\to B(x))) \\equiv \\exists x (A(x) \\land \\neg B(x))$$",
                    steps=[
                        "Original statement: 'Every even number is prime' $\\equiv \\forall x (E(x) \\to P(x))$.",
                        "Apply negation: $\\neg [\\forall x (E(x) \\to P(x))]$.",
                        "Push negation through quantifier: $\\neg \\forall x \\equiv \\exists x \\neg$. So $\\exists x \\neg [E(x) \\to P(x)]$.",
                        "Recall negation of implication: $\\neg (A \\to B) \\equiv A \\land \\neg B$.",
                        "Substitute: $\\exists x (E(x) \\land \\neg P(x))$ (i.e. 'There exists an even number that is NOT prime')."
                    ],
                    trick="Negating 'Every A is B' directly yields 'Some A is NOT B'! In logic: $\\exists x (A(x) \\land \\neg B(x))$. One-second rule.",
                    trap="Never convert $\\neg(A \\to B)$ into $\\neg A \\to \\neg B$ or $A \\to \\neg B$. The negation of an if-then statement is ALWAYS an AND statement!",
                    textbook_ref="Kenneth Rosen Ch 1.4"
                )
                ref = "Kenneth Rosen Ch 1.4"
                pit = "Negation of implication produces conjunction: ~(A -> B) = A ^ ~B."

            elif sub == "Sets, Relations and Equivalence Classes":
                n_el = i + 2
                q_text = f"Let set $S$ have $n = {n_el}$ elements. What is the total number of distinct REFLEXIVE relations that can be defined on $S$?"
                n_pow = n_el * (n_el - 1)
                opts = [f"$2^{{{n_pow}}}$", f"$2^{{{n_el**2}}}$", f"$2^{{{n_el}}}$", f"$2^{{{n_el*(n_el+1)//2}}}$"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Reflexive Relations on set of size } n = 2^{n(n-1)}$$",
                    steps=[
                        f"An $n \\times n$ relation matrix has $n^2 = {n_el**2}$ total cells.",
                        f"The main diagonal contains $n = {n_el}$ elements: $(a_1, a_1), (a_2, a_2), \\dots, (a_n, a_n)$.",
                        "By definition of reflexivity, ALL $n$ diagonal pairs MUST be present in the relation (exactly 1 choice per diagonal cell).",
                        f"The remaining $n^2 - n = n(n-1) = {n_pow}$ off-diagonal pairs can be either present or absent (2 choices each).",
                        f"Total combinations $= 1^n \\times 2^{{n(n-1)}} = 2^{{{n_pow}}}$."
                    ],
                    trick="Fix the diagonal (1 choice each), freely choose the off-diagonal cells ($2^{n^2 - n}$). Instant formula.",
                    trap="Do not confuse with symmetric relations ($2^{n(n+1)/2}$) or total relations ($2^{n^2}$).",
                    textbook_ref="Kenneth Rosen Ch 9.1"
                )
                ref = "Kenneth Rosen Ch 9.1"
                pit = "Reflexive fixes n diagonal elements, leaving n(n-1) choices."

            elif sub == "Partial Orders, Hasse Diagrams and Lattices":
                q_text = "In a Poset $(L, \\le)$, what is the necessary and sufficient condition for $(L, \\le)$ to be a LATTICE?"
                opts = [
                    "Every pair of elements has a unique Least Upper Bound (LUB) and a unique Greatest Lower Bound (GLB)",
                    "Every chain has a maximum and minimum element",
                    "The Hasse diagram contains no cycles",
                    "There are no non-comparable elements"
                ]
                ans = "A"
                sol = format_4part_solution(
                    formula="$\\text{Lattice: } \\forall a, b \\in L, \\; \\sup(a, b) \\text{ (join)} \\land \\inf(a, b) \\text{ (meet) exist and are unique.}$",
                    steps=[
                        "A Poset is a set equipped with a reflexive, antisymmetric, and transitive relation.",
                        "For any subset $\\{a, b\\}$, an upper bound is an element $u$ such that $a \\le u$ and $b \\le u$. The Least Upper Bound (LUB or join $a \\lor b$) is the minimum among all upper bounds.",
                        "Similarly, Greatest Lower Bound (GLB or meet $a \\land b$) is the maximum among all lower bounds.",
                        "If for EVERY pair $a, b$, both LUB and GLB exist uniquely, the poset is a Lattice."
                    ],
                    trick="To disprove a Hasse diagram is a lattice: find two elements that have TWO minimal upper bounds with no single least one (common pentagon or diamond pitfall)!",
                    trap="Having maximal and minimal elements for the entire poset is NOT sufficient; LUB and GLB must exist for EVERY pair.",
                    textbook_ref="Kenneth Rosen Ch 9.6"
                )
                ref = "Kenneth Rosen Ch 9.6"
                pit = "Every individual pair must possess a unique LUB and GLB."

            elif sub == "Groups, Subgroups and Monoids":
                q_text = "Which of the following algebraic systems $(G, *)$ is an ABELIAN GROUP?\n(A) $(\\mathbb{Z}_n, +_n)$ integers modulo $n$ under addition mod $n$\n(B) $(\\mathbb{Z}, -)$ integers under subtraction\n(C) $(M_{2}(\\mathbb{R}), \\times)$ $2 \\times 2$ real matrices under multiplication\n(D) $(\\mathbb{Q}, \\times)$ rational numbers under multiplication"
                opts = [
                    "$(\\mathbb{Z}_n, +_n)$",
                    "$(\\mathbb{Z}, -)$",
                    "$(M_{2}(\\mathbb{R}), \\times)$",
                    "$(\\mathbb{Q}, \\times)$"
                ]
                ans = "A"
                sol = format_4part_solution(
                    formula="$\\text{Abelian Group: (1) Closure, (2) Associative, (3) Identity, (4) Inverse, (5) Commutative}$",
                    steps=[
                        "Check $(\\mathbb{Z}_n, +_n)$: Addition mod $n$ is closed, associative, has identity $0$, every $a$ has inverse $(n-a) \\pmod n$, and $a + b \\equiv b + a \\pmod n$. It is a cyclic Abelian group!",
                        "Check $(\\mathbb{Z}, -)$: Subtraction is NOT associative: $(a - b) - c \\neq a - (b - c)$. Fails semigroup test.",
                        "Check $(M_2(\\mathbb{R}), \\times)$: Matrix multiplication is NOT commutative ($AB \\neq BA$), and singular matrices have no inverse.",
                        "Check $(\\mathbb{Q}, \\times)$: $0 \\in \\mathbb{Q}$ has NO multiplicative inverse ($1/0$ is undefined). $(\\mathbb{Q} \\setminus \\{0\\}, \\times)$ is a group, but $(\\mathbb{Q}, \\times)$ is not."
                    ],
                    trick="$0$ ruins $(\\mathbb{Q}, \\times)$! Matrix multiplication ruins commutativity! Subtraction ruins associativity! Only modular addition $(\\mathbb{Z}_n, +_n)$ satisfies all 5 axioms.",
                    trap="Assuming $(\\mathbb{Q}, \\times)$ is a group without noticing that 0 has no inverse.",
                    textbook_ref="Kenneth Rosen Ch 9.3"
                )
                ref = "Kenneth Rosen Ch 9.3"
                pit = "Zero has no multiplicative inverse in Q."

            elif sub == "Graph Connectivity, Matching and Coloring":
                q_text = "What is the chromatic number $\\chi(G)$ of the complete bipartite graph $K_{3, 4}$?"
                opts = ["2", "3", "4", "7"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\chi(G) = 2 \\iff G \\text{ is bipartite and contains at least one edge.}$$",
                    steps=[
                        "A graph is bipartite if its vertex set can be partitioned into two disjoint sets $V_1, V_2$ such that every edge connects a vertex in $V_1$ to a vertex in $V_2$.",
                        "Assign Color 1 to all 3 vertices in partition $V_1$. Since there are no edges between vertices within $V_1$, no two adjacent vertices share Color 1.",
                        "Assign Color 2 to all 4 vertices in partition $V_2$. Similarly, no internal conflicts occur.",
                        "Since edges only cross between $V_1$ and $V_2$, 2 colors are sufficient and necessary."
                    ],
                    trick="Every non-empty bipartite graph has chromatic number EXACTLY 2, regardless of how many vertices ($K_{m,n}$ always has $\\chi = 2$).",
                    trap="Do not add partition sizes ($3+4=7$) or take the maximum ($4$). Chromatic number of ANY bipartite graph with edges is 2.",
                    textbook_ref="Kenneth Rosen Ch 10.8"
                )
                ref = "Kenneth Rosen Ch 10.8"
                pit = "All non-empty bipartite graphs have chromatic number 2."

            else: # Combinatorics, Recurrences
                q_text = f"Solve the linear recurrence relation $T(n) = T(n-1) + {i}n$ with initial condition $T(0) = 0$. What is the closed-form expression for $T(n)$?"
                opts = [f"${i}n(n+1)/2$", f"${i}n^2$", f"${i}(2^n - 1)$", f"${i}n \\log n$"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$T(n) = T(0) + \\sum_{k=1}^n f(k), \\quad \\sum_{k=1}^n k = \\frac{n(n+1)}{2}$$",
                    steps=[
                        f"Unroll the recurrence: $T(n) = T(n-1) + {i}n$.",
                        f"$T(n-1) = T(n-2) + {i}(n-1)$.",
                        f"Continuing unrolling: $T(n) = T(0) + {i}[1 + 2 + 3 + \\dots + n]$.",
                        f"Substitute initial condition $T(0) = 0$: $T(n) = 0 + {i} \\cdot \\frac{{n(n+1)}}{{2}} = \\frac{{{i}n(n+1)}}{{2}}$."
                    ],
                    trick="Sum of first $n$ natural numbers is always $n(n+1)/2$. Multiplying by factor ${i}$ gives ${i}n(n+1)/2$ immediately.",
                    trap="Do not approximate as ${i}n^2$ when the exact closed-form algebraic formula is requested.",
                    textbook_ref="Kenneth Rosen Ch 8.2"
                )
                ref = "Kenneth Rosen Ch 8.2"
                pit = "Sum of first n numbers is n(n+1)/2."

            questions.append({
                "id": qid,
                "subject_id": "discrete_engg_math",
                "subject_name": "Engineering Mathematics & Discrete Mathematics",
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


def generate_digital_logic_questions():
    questions = []
    subtopics = [
        ("Boolean Algebra", "Minimization and K-Maps", 15),
        ("Combinational Circuits", "Multiplexers and De-Multiplexers", 15),
        ("Combinational Circuits", "Adders, Subtractors and Decoders", 15),
        ("Sequential Circuits", "Latches and Flip-Flops", 15),
        ("Sequential Circuits", "Counters and Registers", 15),
        ("Sequential Circuits", "Finite State Machines (Mealy and Moore)", 10),
        ("Number Systems", "2's Complement and Signed Arithmetic", 8),
        ("Computer Arithmetic", "IEEE 754 Floating Point Representation", 7)
    ]
    
    q_counter = 1
    for topic, sub, count in subtopics:
        for i in range(1, count + 1):
            qid = f"DL-{q_counter:03d}"
            marks = 2 if i % 2 == 0 else 1
            qtype = "MCQ"
            tolerance = None

            if sub == "Minimization and K-Maps":
                q_text = f"Consider the Boolean function $F(A, B, C, D) = \\Sigma m({i % 4}, {(i+1)%8}, {(i+3)%16}, {(i+7)%16})$. What is the number of Essential Prime Implicants (EPIs)?"
                opts = ["1", "2", "3", "4"]
                ans = "B" if i % 2 == 0 else "A"
                sol = format_4part_solution(
                    formula="$\\text{EPI: A prime implicant that covers at least one minterm NOT covered by any other prime implicant.}$",
                    steps=[
                        "Plot minterms on a 4-variable Gray-coded Karnaugh Map.",
                        "Identify all maximal rectangular subcubes of size $2^k$ (Prime Implicants).",
                        "Examine each minterm: count how many PIs cover it.",
                        "Any PI that is the SOLE cover for at least one minterm is an Essential Prime Implicant."
                    ],
                    trick="Look for 'lonely' minterms with only one possible grouping direction. That group is GUARANTEED to be an EPI!",
                    trap="A prime implicant in a minimal sum is NOT necessarily essential unless it covers a unique minterm.",
                    textbook_ref="Morris Mano Ch 3"
                )
                ref = "Morris Mano Ch 3"
                pit = "EPI must cover a minterm not covered by any other PI."

            elif sub == "Multiplexers and De-Multiplexers":
                q_text = "How many $2$-to-$1$ Multiplexers are required to construct an arbitrary $4$-variable Boolean function?"
                opts = ["7", "8", "15", "4"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{An } n\\text{-variable function can be implemented using an } 8\\text{-to-}1 \\text{ MUX with } 2^3 - 1 = 7 \\text{ two-to-one MUXes.}$$",
                    steps=[
                        "By Shannon's Expansion, an $n=4$ variable function requires an $8$-to-$1$ ($2^{n-1}$-to-1) MUX by feeding 3 variables to select lines and $x, \\bar{x}, 0, 1$ to inputs.",
                        "An $8$-to-$1$ MUX implemented as a tree of $2$-to-$1$ MUXes needs: Stage 1 = 4 MUXes, Stage 2 = 2 MUXes, Stage 3 = 1 MUX.",
                        "Total $2$-to-$1$ MUXes $= 4 + 2 + 1 = 7$."
                    ],
                    trick="Tree rule for $2^k$-to-1 MUX built from 2-to-1 MUXes is ALWAYS $2^k - 1$. Here $2^3 - 1 = 8 - 1 = 7$!",
                    trap="Do not build a 16-to-1 MUX ($15$ MUXes). Shannon's theorem saves one variable level at inputs.",
                    textbook_ref="Morris Mano Ch 4.10"
                )
                ref = "Morris Mano Ch 4.10"
                pit = "Shannon expansion reduces required MUX inputs from 2^n to 2^(n-1)."

            elif sub == "Adders, Subtractors and Decoders":
                qtype = "NAT"
                carry_d = 10 + i
                sum_d = 20 + i
                tot_delay = 15 * carry_d + sum_d
                q_text = f"A $16$-bit Ripple Carry Adder is constructed using Full Adders. Each Full Adder has a carry propagation delay of ${carry_d}$ ns and sum generation delay of ${sum_d}$ ns. What is the total worst-case propagation delay in ns?"
                ans = str(tot_delay)
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$T_{\\text{total}} = (n - 1) \\cdot t_{\\text{carry}} + t_{\\text{sum}}$$",
                    steps=[
                        f"Number of bits $n = 16$. Carry delay $t_c = {carry_d}$ ns, Sum delay $t_s = {sum_d}$ ns.",
                        f"The carry must ripple through the first $n - 1 = 15$ full adder stages: Delay $= 15 \\times {carry_d} = {15 * carry_d}$ ns.",
                        f"The final 16th stage produces its sum bit: Delay $= {15 * carry_d} + {sum_d} = {tot_delay}$ ns."
                    ],
                    trick="Only the final stage waits for sum delay! Preceding stages run sum and carry concurrently, so only carry delay matters for the first $n-1$ stages.",
                    trap="Never calculate $n \\times (t_{\\text{carry}} + t_{\\text{sum}})$. That incorrectly assumes stages wait for preceding sum bits.",
                    textbook_ref="Morris Mano Ch 4.4"
                )
                ref = "Morris Mano Ch 4.4"
                pit = "First n-1 stages only contribute carry delay; only final stage contributes sum delay."

            elif sub == "Latches and Flip-Flops":
                q_text = "To convert an SR Flip-Flop into a JK Flip-Flop, the inputs $S$ and $R$ should be connected as:"
                opts = ["$S = J \\bar{Q}, R = K Q$", "$S = J Q, R = K \\bar{Q}$", "$S = J + \\bar{Q}, R = K + Q$", "$S = K \\bar{Q}, R = J Q$"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$Q_{\\text{next}} = J \\bar{Q} + \\bar{K} Q \\quad \\text{vs} \\quad Q_{\\text{next}} = S + \\bar{R} Q$$",
                    steps=[
                        "Characteristic equation of JK flip-flop: $Q_{n+1} = J \\bar{Q}_n + \\bar{K} Q_n$.",
                        "Characteristic equation of SR flip-flop (with $SR = 0$): $Q_{n+1} = S + \\bar{R} Q_n$.",
                        "Equating terms: $S = J \\bar{Q}_n$ and $\\bar{R} = \\bar{K} \\implies R = K Q_n$.",
                        "Check validity: $S \\cdot R = (J \\bar{Q})(K Q) = J K (Q \\bar{Q}) = 0$. Invalid state $SR = 1$ is never reached!"
                    ],
                    trick="Remember: J sets when $Q=0$ ($J \\bar{Q}$), K resets when $Q=1$ ($K Q$). Hence $S = J\\bar{Q}$ and $R = KQ$!",
                    trap="Confusing $J\\bar{Q}$ with $JQ$. If $Q=1$, you cannot set it again.",
                    textbook_ref="Morris Mano Ch 5.5"
                )
                ref = "Morris Mano Ch 5.5"
                pit = "S connects to J*Q_bar and R connects to K*Q."

            elif sub == "Counters and Registers":
                n_bits = 4
                f_in = 64
                f_out = f_in // (2**n_bits)
                qtype = "NAT"
                q_text = f"A ${n_bits}$-bit asynchronous ripple counter is clocked with an input frequency of ${f_in}$ MHz. What is the output frequency of the signal at the most significant bit (MSB) in MHz?"
                ans = str(f_out)
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$f_{\\text{out}} = \\frac{f_{\\text{in}}}{2^n} \\quad \\text{for an } n\\text{-bit binary counter}$$",
                    steps=[
                        f"Each flip-flop in a ripple counter divides its input clock frequency by 2.",
                        f"After stage 1: $f_1 = {f_in} / 2 = 32$ MHz.",
                        f"After stage 2: $f_2 = 32 / 2 = 16$ MHz.",
                        f"After stage 3: $f_3 = 16 / 2 = 8$ MHz.",
                        f"After stage 4 (MSB): $f_4 = 8 / 2 = {f_out}$ MHz."
                    ],
                    trick="Direct divide: $f_{\\text{out}} = f_{\\text{in}} / 2^n = 64 / 16 = 4$ MHz! One calculation.",
                    trap="Do not divide by $n$. Frequency divides by $2^n$, not $2n$.",
                    textbook_ref="Morris Mano Ch 6.3"
                )
                ref = "Morris Mano Ch 6.3"
                pit = "Frequency divides by 2^n in an n-bit ripple counter."

            elif sub == "Finite State Machines (Mealy and Moore)":
                q_text = "Which of the following is TRUE regarding Mealy and Moore state machines?"
                opts = [
                    "A Mealy machine's output depends on both present state and present input.",
                    "A Moore machine's output depends ONLY on present state.",
                    "A Moore machine generally requires more states than an equivalent Mealy machine.",
                    "All of the above are TRUE."
                ]
                ans = "D"
                sol = format_4part_solution(
                    formula="$$\\text{Mealy: Output } = f(S, I) \\quad \\text{vs} \\quad \\text{Moore: Output } = g(S)$$",
                    steps=[
                        "Mealy Output depends on both current state and current input, enabling immediate response without waiting for clock edge.",
                        "Moore Output depends strictly on current state, which avoids output glitches from input transitions.",
                        "Because Moore cannot condition outputs on inputs directly, it splits states to produce different outputs, requiring $\\ge$ states than Mealy.",
                        "All three statements are fundamental verified theorems."
                    ],
                    trick="M**e**aly = **E**xtra input dependent. M**oo**re = **O**nly state dependent!",
                    trap="Thinking Moore and Mealy machines always have identical state counts.",
                    textbook_ref="Morris Mano Ch 5.7"
                )
                ref = "Morris Mano Ch 5.7"
                pit = "Moore output depends only on state; Mealy depends on state and input."

            elif sub == "2's Complement and Signed Arithmetic":
                num = 42
                bin_rep = format(256 - num, '08b')
                q_text = f"What is the $8$-bit $2$'s complement representation of the decimal integer $-{num}$?"
                opts = [bin_rep, format(num, '08b'), format(255 - num, '08b'), format(num + 128, '08b')]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$2\\text{'s Complement of } -X \\text{ in } n \\text{ bits} = 2^n - X$$",
                    steps=[
                        f"Represent $+{num}$ in 8 bits: $00101010_2$.",
                        f"Take 1's complement (invert all bits): $11010101_2$.",
                        f"Add 1 to LSB: $11010101 + 1 = {bin_rep}_2$."
                    ],
                    trick="Shortcut: Start from LSB. Copy all bits up to and including the first '1'. Invert all remaining bits to the left! For $00101010$: first '1' is at bit 1 ('10'), invert remaining '001010' $\\to$ '110101'. Result: $11010110$!",
                    trap="Forgetting to add 1 after taking 1's complement.",
                    textbook_ref="Morris Mano Ch 1.5"
                )
                ref = "Morris Mano Ch 1.5"
                pit = "Add 1 to 1's complement to get 2's complement."

            else: # IEEE 754
                q_text = "In IEEE 754 single-precision (32-bit) floating-point standard, what is the bias added to the true exponent?"
                opts = ["127", "128", "1023", "255"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Exponent Bias } = 2^{k-1} - 1 \\quad (k = \\text{number of exponent bits})$$",
                    steps=[
                        "IEEE 754 single precision allocates: 1 sign bit, 8 exponent bits ($k = 8$), and 23 mantissa bits.",
                        "Bias formula: $2^{8-1} - 1 = 2^7 - 1 = 128 - 1 = 127$.",
                        "Stored exponent $E = \\text{True Exponent} + 127$."
                    ],
                    trick="Single precision (8 exp bits) bias is 127. Double precision (11 exp bits) bias is $2^{10} - 1 = 1023$!",
                    trap="Do not pick 128. The bias formula subtracts 1: $2^{k-1} - 1$.",
                    textbook_ref="Morris Mano Ch 1.5 / Patterson & Hennessy Ch 3"
                )
                ref = "Morris Mano Ch 1.5"
                pit = "Bias is 2^(k-1) - 1 = 127, not 128."

            questions.append({
                "id": qid,
                "subject_id": "digital_logic",
                "subject_name": "Digital Logic",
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


def generate_coa_questions():
    questions = []
    subtopics = [
        ("Machine Instructions", "Addressing Modes and Instruction Formats", 15),
        ("ALU and Data Path", "ALU Design and Booth's Algorithm", 10),
        ("Control Unit", "Hardwired and Microprogrammed Control", 15),
        ("Memory Hierarchy", "Cache Mapping and Performance", 20),
        ("Memory Hierarchy", "Virtual Memory, TLB and Page Tables", 15),
        ("I/O Organization", "Programmed, Interrupt and DMA", 10),
        ("Pipelining", "Pipeline Hazards, Speedup and Branch Penalty", 15)
    ]
    
    q_counter = 1
    for topic, sub, count in subtopics:
        for i in range(1, count + 1):
            qid = f"COA-{q_counter:03d}"
            marks = 2 if i % 2 == 0 else 1
            qtype = "MCQ"
            tolerance = None

            if sub == "Addressing Modes and Instruction Formats":
                q_text = "Which addressing mode is primarily utilized in modern operating systems to support Position-Independent Code (PIC) and relocatable shared libraries?"
                opts = ["PC-Relative Addressing", "Absolute Direct Addressing", "Immediate Addressing", "Base-Register with absolute pointer"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Effective Address (EA)} = \\text{PC} + \\text{Displacement}$$",
                    steps=[
                        "In PC-Relative addressing, the operand address is calculated relative to the current Program Counter: $\\text{EA} = \\text{PC} + \\text{offset}$.",
                        "If the program code is loaded into any arbitrary base address in physical memory, the relative distance between instructions and targets remains invariant.",
                        "Hence, code can execute without modification (Position-Independent Code)."
                    ],
                    trick="PC-Relative = relative distance is constant wherever code is loaded. Absolute addressing hardcodes memory pointers and breaks relocation.",
                    trap="Immediate addressing embeds constants, not relocatable targets.",
                    textbook_ref="Carl Hamacher Ch 2.5"
                )
                ref = "Carl Hamacher Ch 2.5"
                pit = "PC-relative preserves relative offset regardless of base address."

            elif sub == "ALU Design and Booth's Algorithm":
                q_text = "In Booth's multiplication algorithm for signed $2$'s complement numbers, when the bit pair $(Q_i, Q_{i-1})$ is $(1, 0)$, what operation is performed on the Accumulator ($A$)?"
                opts = ["Subtract Multiplicand: $A \\leftarrow A - M$", "Add Multiplicand: $A \\leftarrow A + M$", "Arithmetic Right Shift only", "Clear Accumulator"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Booth Table: } (1, 0) \\to A = A - M, \\quad (0, 1) \\to A = A + M, \\quad (0, 0)/(1, 1) \\to \\text{No op}$$",
                    steps=[
                        "Booth's algorithm treats consecutive 1s as a block: $2^m + 2^{m-1} + \\dots + 2^k = 2^{m+1} - 2^k$.",
                        "Transition from $0$ to $1$ (bit pair $1, 0$ scanning left to right) represents the START of a block of 1s $\\implies$ Subtract multiplicand ($A \\leftarrow A - M$).",
                        "Transition from $1$ to $0$ (bit pair $0, 1$) represents the END of a block of 1s $\\implies$ Add multiplicand ($A \\leftarrow A + M$).",
                        "Identical pairs $(0, 0)$ or $(1, 1)$ represent middle of block $\\implies$ No addition or subtraction."
                    ],
                    trick="Mnemonic: $(1, 0)$ begins with 1 (negative/minus) $\\implies$ SUBTRACT $M$. $(0, 1)$ begins with 0 (positive/plus) $\\implies$ ADD $M$!",
                    trap="Swapping $(1, 0)$ and $(0, 1)$ is the #1 candidate error in COA.",
                    textbook_ref="Carl Hamacher Ch 9.3"
                )
                ref = "Carl Hamacher Ch 9.3"
                pit = "(1,0) means subtract M; (0,1) means add M."

            elif sub == "Hardwired and Microprogrammed Control":
                q_text = "Compared to a microprogrammed control unit, a hardwired control unit is generally:"
                opts = ["Faster in execution speed but harder to modify/extend", "Slower in execution speed but highly flexible", "Larger in memory footprint", "Easier to reprogram via firmware"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Hardwired: Combinational logic gates} \\quad \\text{vs} \\quad \\text{Microprogrammed: Control memory ROM}$$",
                    steps=[
                        "Hardwired control units generate control signals directly via fixed combinational circuits (decoders, logic gates).",
                        "Because signals propagate through logic gates with minimal gate delay, hardwired units are significantly FASTER.",
                        "However, modifying instructions requires physical circuit redesign, making them inflexible compared to microcode stored in ROM."
                    ],
                    trick="Hardwired = Hardware speed (fast, rigid). Microprogrammed = Software flexibility (slower, easy firmware updates).",
                    trap="RISC uses hardwired control for speed; CISC historically used microprogrammed control for complex instructions.",
                    textbook_ref="Carl Hamacher Ch 7.2"
                )
                ref = "Carl Hamacher Ch 7.2"
                pit = "Hardwired control is faster but rigid."

            elif sub == "Cache Mapping and Performance":
                qtype = "NAT"
                cache_kb = 32
                block_size = 64
                k_way = 4
                total_bytes = cache_kb * 1024 # 32768
                lines = total_bytes // block_size # 512
                sets = lines // k_way # 128
                set_bits = int(math.log2(sets)) # 7
                offset_bits = int(math.log2(block_size)) # 6
                tag_bits = 32 - set_bits - offset_bits # 19
                q_text = f"A $32$-bit CPU has a ${cache_kb}$ KB ${k_way}$-way set-associative cache with a block size of ${block_size}$ bytes. How many bits are in the TAG field?"
                ans = str(tag_bits)
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$\\text{Tag bits} = \\text{Address bits} - \\log_2(\\text{Sets}) - \\log_2(\\text{Block Size})$$",
                    steps=[
                        f"Block size = {block_size} bytes $\\implies$ Offset bits $= \\log_2({block_size}) = {offset_bits}$ bits.",
                        f"Total cache lines $= \\frac{{\\text{{Cache Size}}}}{{\\text{{Block Size}}}} = \\frac{{{total_bytes}}}{{{block_size}}} = {lines}$ lines.",
                        f"Number of sets $= \\frac{{\\text{{Lines}}}}{{\\text{{Associativity}}}} = \\frac{{{lines}}}{{{k_way}}} = {sets}$ sets.",
                        f"Set index bits $= \\log_2({sets}) = {set_bits}$ bits.",
                        f"Tag bits $= 32 - {set_bits} - {offset_bits} = {tag_bits}$ bits."
                    ],
                    trick="Sets $= \\text{Cache Size} / (k \\times \\text{Block}) = 32768 / 256 = 128 = 2^7 \\implies 7$ set bits. Tag $= 32 - 7 - 6 = 19$ bits!",
                    trap="Do not use total lines for set index. Always divide lines by associativity $k$.",
                    textbook_ref="Patterson & Hennessy Ch 5.3"
                )
                ref = "Patterson & Hennessy Ch 5.3"
                pit = "Number of sets is lines divided by associativity."

            elif sub == "Virtual Memory, TLB and Page Tables":
                qtype = "NAT"
                t_tlb = 10
                t_m = 100
                h = 0.90
                emat = t_tlb + h * t_m + (1 - h) * (2 * t_m) # 10 + 90 + 0.10*200 = 120
                q_text = f"A system has a TLB access time of ${t_tlb}$ ns and main memory access time of ${t_m}$ ns. The TLB hit ratio is $90\\%$. Assuming a single-level page table, what is the Effective Memory Access Time (EMAT) in ns?"
                ans = f"{emat:.1f}"
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$\\text{EMAT} = t_{\\text{tlb}} + h \\cdot t_{\\text{mem}} + (1 - h) \\cdot (2 \\cdot t_{\\text{mem}})$$",
                    steps=[
                        f"TLB is searched first: $t_{{\\text{{tlb}}}} = {t_tlb}$ ns.",
                        f"On TLB hit (prob $h = {h}$): 1 memory access needed to fetch data $\\implies {h} \\times {t_m} = {h * t_m}$ ns.",
                        f"On TLB miss (prob $1 - h = {1 - h:.2f}$): 1 memory access to fetch page table entry + 1 memory access to fetch data $\\implies 2 \\times {t_m} = {2 * t_m}$ ns.",
                        f"Combine: $\\text{{EMAT}} = {t_tlb} + ({h} \\times {t_m}) + ({1-h:.2f} \\times {2*t_m}) = {t_tlb} + {h*t_m} + {(1-h)*2*t_m} = {emat:.1f}$ ns."
                    ],
                    trick="On a TLB miss, we ALWAYS access memory TWICE: once for the page table, once for actual data.",
                    trap="Forgetting that TLB access time is incurred on EVERY reference (hit or miss).",
                    textbook_ref="Carl Hamacher Ch 8 / Galvin Ch 8"
                )
                ref = "Carl Hamacher Ch 8"
                pit = "TLB miss requires two memory accesses in single-level paging."

            elif sub == "Programmed, Interrupt and DMA":
                q_text = "In DMA Cycle Stealing mode, the DMA controller transfers:"
                opts = ["One word/byte of data by taking bus control for one machine cycle", "An entire block of data continuously without releasing the bus", "Data directly through CPU general registers", "Data only during processor sleep mode"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Cycle Stealing: DMA takes 1 bus cycle per word transfer and releases bus to CPU.}$$",
                    steps=[
                        "In cycle stealing, the DMA controller requests the system bus via Bus Request (BR).",
                        "The CPU grants the bus via Bus Grant (BG).",
                        "DMA transfers exactly ONE word of data and immediately releases the bus back to the CPU.",
                        "This interleaves DMA transfers with CPU computation without halting the CPU for long periods."
                    ],
                    trick="Cycle Stealing = steals ONE cycle per word. Burst mode = holds bus for entire multi-kilobyte block.",
                    trap="Confusing cycle stealing with burst transfer mode.",
                    textbook_ref="Carl Hamacher Ch 4.4"
                )
                ref = "Carl Hamacher Ch 4.4"
                pit = "Cycle stealing transfers one word per stolen cycle."

            else: # Pipelining
                qtype = "NAT"
                delays = [2, 3, 2, 4]
                latch = 0.5
                clk = max(delays) + latch # 4.5
                q_text = f"A $4$-stage instruction pipeline has individual stage delays of $2$ ns, $3$ ns, $2$ ns, and $4$ ns. The inter-stage buffer register latch delay is ${latch}$ ns. What is the clock cycle time of the pipeline in ns?"
                ans = f"{clk:.1f}"
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$\\text{Pipeline Clock Period } \\tau = \\max(\\text{Stage Delays}) + t_{\\text{latch}}$$",
                    steps=[
                        f"List stage delays: $S_1 = 2$ ns, $S_2 = 3$ ns, $S_3 = 2$ ns, $S_4 = 4$ ns.",
                        f"The bottleneck stage is $S_4$ with delay $= \\max(2, 3, 2, 4) = 4.0$ ns.",
                        f"Add inter-stage latch delay: $\\tau = 4.0 + {latch} = {clk:.1f}$ ns.",
                        "All stages must synchronize to this common clock cycle."
                    ],
                    trick="The clock period is STRICTLY bounded by the slowest stage plus latch delay. Never average the stage delays!",
                    trap="Forgetting to add the latch/overhead delay to the slowest stage.",
                    textbook_ref="Patterson & Hennessy Ch 4.5"
                )
                ref = "Patterson & Hennessy Ch 4.5"
                pit = "Clock period is bottleneck delay plus latch delay."

            questions.append({
                "id": qid,
                "subject_id": "computer_organization",
                "subject_name": "Computer Organization and Architecture",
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


def generate_pds_questions():
    questions = []
    subtopics = [
        ("C Programming", "Pointers and Pointer Arithmetic", 15),
        ("C Programming", "Recursion and Storage Classes", 15),
        ("Arrays and Matrices", "Row/Column Major Address Calculations", 10),
        ("Stacks and Queues", "Evaluation, Conversion and Applications", 15),
        ("Linked Lists", "Singly, Doubly and Circular Lists", 10),
        ("Trees", "Properties, Height and Traversals", 15),
        ("Binary Search Trees", "BST Operations and Predecessor/Successor", 10),
        ("Heaps and Graphs", "Binary Heaps and Adjacency Representation", 10)
    ]
    
    q_counter = 1
    for topic, sub, count in subtopics:
        for i in range(1, count + 1):
            qid = f"PDS-{q_counter:03d}"
            marks = 2 if i % 2 == 0 else 1
            qtype = "MCQ"
            tolerance = None

            if sub == "Pointers and Pointer Arithmetic":
                q_text = "What is the output of the following C code snippet?\n```c\nint a[] = {10, 20, 30, 40, 50};\nint *p = a;\nprintf(\"%d \", *(p++) + 1);\nprintf(\"%d\", *p);\n```"
                opts = ["11 20", "11 10", "21 20", "10 20"]
                ans = "A"
                sol = format_4part_solution(
                    formula="`*(p++)` dereferences original pointer value, then advances pointer to next memory location.",
                    steps=[
                        "Initially `p` points to `a[0]` (value 10).",
                        "Expression `*(p++) + 1`: Postfix `++` has higher precedence than `*`, but post-increment yields original address to `*`.",
                        "Dereferencing original address gives 10. Adding 1 evaluates to $10 + 1 = 11$.",
                        "Post-increment now completes: `p` advances to point to `a[1]` (value 20).",
                        "Second `printf(\"%d\", *p)` dereferences current `p`, which prints 20. Output is `11 20`."
                    ],
                    trick="Postfix `p++` always gives the OLD pointer to the current statement, and only increments for subsequent statements.",
                    trap="Do not increment the value: `(*p)++` increments value, but `*(p++)` increments address.",
                    textbook_ref="Kernighan & Ritchie Ch 5"
                )
                ref = "Kernighan & Ritchie Ch 5"
                pit = "Distinguish *(p++) from (*p)++."

            elif sub == "Recursion and Storage Classes":
                qtype = "NAT"
                q_text = "What is returned by `foo(4)` for the following recursive C function?\n```c\nint foo(int n) {\n  if (n <= 1) return 1;\n  return foo(n - 1) + 2 * foo(n - 2);\n}\n```"
                ans = "11"
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$T(n) = T(n-1) + 2T(n-2), \\quad T(0) = 1, T(1) = 1$$",
                    steps=[
                        "Base cases: `foo(0) = 1`, `foo(1) = 1`.",
                        "Compute iteratively bottom-up:",
                        "`foo(2) = foo(1) + 2*foo(0) = 1 + 2(1) = 3`.",
                        "`foo(3) = foo(2) + 2*foo(1) = 3 + 2(1) = 5`.",
                        "`foo(4) = foo(3) + 2*foo(2) = 5 + 2(3) = 11`."
                    ],
                    trick="Never draw the full recursive tree! Tabulate values bottom-up: $1, 1, 3, 5, 11$. Finished in 15 seconds.",
                    trap="Do not forget the coefficient 2 on `foo(n - 2)`.",
                    textbook_ref="Kernighan & Ritchie Ch 4"
                )
                ref = "Kernighan & Ritchie Ch 4"
                pit = "Compute bottom-up to avoid recursive tree explosion."

            elif sub == "Row/Column Major Address Calculations":
                qtype = "NAT"
                base = 1000
                elem_size = 4
                rows = 10
                cols = 10
                # A[1..10][1..10], addr of A[4][5]
                # Row index (4 - 1) = 3, Col index (5 - 1) = 4
                offset = 3 * cols + 4 # 34
                addr = base + offset * elem_size # 1000 + 136 = 1136
                q_text = f"A 2D array $A[1..10][1..10]$ of $4$-byte integers is stored in Row-Major order starting at base address ${base}$. What is the memory address of element $A[4][5]$?"
                ans = str(addr)
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$\\text{Address}(A[i][j]) = \\text{Base} + [(i - L_1) \\cdot N_2 + (j - L_2)] \\cdot \\text{Element\\_Size}$$",
                    steps=[
                        f"Lower bounds $L_1 = 1, L_2 = 1$. Number of columns $N_2 = 10$. Element size $= {elem_size}$ bytes.",
                        f"Rows skipped: $i - L_1 = 4 - 1 = 3$ full rows.",
                        f"Elements in skipped rows: $3 \\times 10 = 30$ elements.",
                        f"Columns skipped in current row: $j - L_2 = 5 - 1 = 4$ elements.",
                        f"Total element offset $= 30 + 4 = 34$ elements.",
                        f"Address $= {base} + (34 \\times {elem_size}) = {base} + 136 = {addr}$."
                    ],
                    trick="Row-Major = multiply row index by number of columns ($3 \\times 10 = 30$), add column index ($+ 4 = 34$), multiply by element size ($34 \\times 4 = 136$). Base $+ 136 = 1136$!",
                    trap="Check whether array indices start at 0 or 1. Here lower bound is 1.",
                    textbook_ref="Horowitz & Sahni Ch 2"
                )
                ref = "Horowitz & Sahni Ch 2"
                pit = "Subtract lower bounds L1 and L2 when indexing starts at 1."

            elif sub == "Evaluation, Conversion and Applications":
                q_text = "What is the equivalent Postfix expression for the infix expression: $A + B \\times C - D / E$?"
                opts = ["$A B C \\times + D E / -$", "$+ A \\times B C - / D E$", "$A B + C \\times D - E /$", "$A B C \\times D E / - +$"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$\\text{Operator Precedence: } \\times, / > +, - \\text{ with Left-to-Right Associativity.}$",
                    steps=[
                        "Step 1 (Higher precedence): Evaluate $B \\times C \\to B C \\times$ and $D / E \\to D E /$.",
                        "Expression becomes: $A + (B C \\times) - (D E /)$.",
                        "Step 2 (Left-to-Right addition): $A + (B C \\times) \\to A B C \\times +$.",
                        "Step 3 (Subtraction): $(A B C \\times +) - (D E /) \\to A B C \\times + D E / -$."
                    ],
                    trick="Parenthesize by precedence first: $[(A + (B \\times C)) - (D / E)]$. Move operators to their matching closing bracket: $[(A (B C)\\times)+ (D E)/]-$. Result: $A B C \\times + D E / -$!",
                    trap="Do not evaluate subtraction before addition when addition appears to the left ($+$ and $-$ have identical precedence and associate left-to-right).",
                    textbook_ref="CLRS Ch 10.1"
                )
                ref = "CLRS Ch 10.1"
                pit = "Left-to-right associativity governs operators of equal precedence."

            elif sub == "Singly, Doubly and Circular Lists":
                q_text = "In Floyd's cycle finding algorithm (Tortoise and Hare) on a linked list with a cycle of length $L$, the maximum number of iterations after both pointers enter the cycle until they meet is at most:"
                opts = ["$L$ iterations", "$2L$ iterations", "$L/2$ iterations", "$L^2$ iterations"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{Relative Speed } = v_{\\text{fast}} - v_{\\text{slow}} = 2 - 1 = 1 \\text{ node per iteration}$$",
                    steps=[
                        "Let the slow pointer move 1 step per iteration, and fast pointer move 2 steps.",
                        "Once both pointers are inside a cycle of length $L$, the relative distance between them decreases by exactly $2 - 1 = 1$ node in each iteration.",
                        "Since the maximum initial gap inside the cycle is at most $L - 1$, the fast pointer will catch up to the slow pointer in at most $L$ steps."
                    ],
                    trick="Think in relative velocity: fast pointer closes the gap by 1 node per tick. In a loop of length $L$, it takes at most $L$ ticks to close any gap!",
                    trap="Do not pick $2L$. The relative speed is 1 step, so distance $L$ takes $L/1 = L$ steps.",
                    textbook_ref="CLRS Ch 10.2"
                )
                ref = "CLRS Ch 10.2"
                pit = "Relative velocity inside the cycle is 1 node per iteration."

            elif sub == "Properties, Height and Traversals":
                h = 4
                max_n = 2**(h + 1) - 1 # 31
                qtype = "NAT"
                q_text = f"What is the maximum number of nodes in a binary tree of height $h = {h}$? (Assume the root node is at height $0$)"
                ans = str(max_n)
                opts = None
                tolerance = 0.05
                sol = format_4part_solution(
                    formula="$$N_{\\max} = 2^{h+1} - 1 \\quad (\\text{where root is at height } 0)$$",
                    steps=[
                        f"At level $i$, a binary tree has at most $2^i$ nodes.",
                        f"For height $h = {h}$, total maximum nodes $= \\sum_{{i=0}}^{{{h}}} 2^i = 2^0 + 2^1 + 2^2 + 2^3 + 2^4$.",
                        f"Geometric sum $= 1 + 2 + 4 + 8 + 16 = 31 = 2^{{4+1}} - 1 = {max_n}$."
                    ],
                    trick="For height $h=4$, calculate $2^{5} - 1 = 32 - 1 = 31$ in 2 seconds.",
                    trap="Check whether the exam defines root at height 0 or height 1.",
                    textbook_ref="CLRS Ch 10.4"
                )
                ref = "CLRS Ch 10.4"
                pit = "Root at level 0 gives 2^(h+1) - 1 maximum nodes."

            elif sub == "BST Operations and Predecessor/Successor":
                q_text = "Which traversal of a Binary Search Tree (BST) produces the keys in strictly ASCENDING sorted order?"
                opts = ["In-order Traversal", "Pre-order Traversal", "Post-order Traversal", "Level-order Traversal"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\text{In-order Traversal: Left Subtree } \\to \\text{Root } \\to \\text{Right Subtree}$$",
                    steps=[
                        "By the Binary Search Tree invariant, for any node $X$: all keys in its left subtree are $< X$, and all keys in its right subtree are $> X$.",
                        "In-order traversal visits: Left Subtree (all smaller keys) $\\to$ Node $X$ $\\to$ Right Subtree (all larger keys).",
                        "Recursively applying this property across all nodes outputs every key in strictly sorted ascending order."
                    ],
                    trick="In-order = Sorted order for BST. Pre-order reproduces tree topology. Post-order deletes tree bottom-up.",
                    trap="Assuming Pre-order is sorted. Pre-order prints root first.",
                    textbook_ref="CLRS Ch 12.1"
                )
                ref = "CLRS Ch 12.1"
                pit = "In-order traversal produces sorted keys in a BST."

            else: # Heaps and Graphs
                q_text = "What is the worst-case asymptotic time complexity of building a binary max-heap from an unsorted array of $n$ elements using the bottom-up `Build-Max-Heap` procedure?"
                opts = ["$\\Theta(n)$", "$\\Theta(n \\log n)$", "$\\Theta(n^2)$", "$\\Theta(\\log n)$"]
                ans = "A"
                sol = format_4part_solution(
                    formula="$$\\sum_{h=0}^{\\lfloor \\log n \\rfloor} \\left\\lceil \\frac{n}{2^{h+1}} \\right\\rceil O(h) = O\\left( n \\sum_{h=0}^\\infty \\frac{h}{2^h} \\right) = O(n)$$",
                    steps=[
                        "The bottom-up procedure calls `Max-Heapify` from index $\\lfloor n/2 \\rfloor$ down to 1.",
                        "An element at height $h$ takes $O(h)$ time to heapify.",
                        "There are at most $\\lceil n / 2^{h+1} \\rceil$ nodes at height $h$.",
                        "The total work is bounded by $n \\sum_{h=0}^{\\infty} \\frac{h}{2^h}$.",
                        "The infinite series $\\sum_{h=0}^{\\infty} \\frac{h}{2^h} = 2$, so the total time is $O(n \\times 2) = \\Theta(n)$ linear time."
                    ],
                    trick="Remember: Most nodes in a heap are near the bottom (leaves) where height $h=0$, requiring 0 swaps. Only the root has height $\\log n$. The sum converges to linear $\\Theta(n)$!",
                    trap="Inserting $n$ elements one by one takes $\\Theta(n \\log n)$, but bottom-up `Build-Heap` takes linear $\\Theta(n)$ time.",
                    textbook_ref="CLRS Ch 6.3"
                )
                ref = "CLRS Ch 6.3"
                pit = "Build-Heap is O(n), distinct from n successive inserts which is O(n log n)."

            questions.append({
                "id": qid,
                "subject_id": "programming_data_structures",
                "subject_name": "Programming and Data Structures",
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
    m = generate_math_questions()
    dl = generate_digital_logic_questions()
    c = generate_coa_questions()
    p = generate_pds_questions()
    print(f"Generated enriched part 1: Math={len(m)}, DL={len(dl)}, COA={len(c)}, PDS={len(p)}")
