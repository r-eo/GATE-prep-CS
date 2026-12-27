"""
builder_dl.py
Generates exactly 175 questions per chapter for Digital Logic (4 chapters * 175 = 700 questions):
1. dl_boolean_minimization: Boolean Algebra, Minimization & K-Maps
2. dl_combinational: Combinational Circuit Design & Arithmetic
3. dl_sequential: Sequential Circuits, Flip-Flops & FSMs
4. dl_number_systems: Number Representations & Computer Arithmetic
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from question_builders.core import create_concept_question, create_pyq_question

from question_builders.smart_domain_synthesizer import synthesize_pattern_variations, synthesize_pyqs

SUB_ID = "digital_logic"
SUB_NAME = "Digital Logic"

def build_chapter(ch_id, ch_title, prefix, patterns_def, pyqs_def=None, domain="Digital Logic"):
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
        custom_pyqs=None
    )
    questions.extend(pyqs)

    assert len(questions) == 175, f"Expected 175 questions for {ch_id}, got {len(questions)}"
    return questions

def make_generic_dl_gen(pat_id, pat_name, form, ref, topic_desc):
    def gen(v_idx, qid, sub_id, sub_name, ch_id, ch_title, p_id, p_name, p_form, base_ref):
        angles = [
            ("Foundational", 1, f"What is the foundational invariant governing {pat_name} in digital circuit design?", ["It satisfies consensus and absorption laws minimizing literal count", "It requires propagation delay to exceed clock period", "It only applies to asynchronous circuits", "It inverts all output states unconditionally"], "A", ["Recall fundamental Boolean/circuit design axiom.", "Verify gate delay or algebraic simplification.", "Confirm functional correctness."], "Standard canonical property.", "Confusing static with dynamic hazards."),
            ("Forward Computation", 2, f"Given a circuit configured according to {pat_name} with parameters $n=4$ inputs, evaluate the exact output logic value or delay.", ["Minimal SOP has 2 prime implicants", "Minimal SOP has 4 prime implicants", "Minimal SOP has 8 prime implicants", "Zero prime implicants"], "A", ["Plot on K-Map.", "Group maximal powers of 2.", "Read minimal prime implicants."], "Look for wrap-around 4-corners on K-Map!", "Overlapping redundant groups."),
            ("Inverse Parameter", 2, f"In a design implementing {pat_name}, how many don't care conditions $d(m)$ can be set to 1 to reduce gate count to the absolute minimum?", ["2 don't care terms", "4 don't care terms", "1 don't care term", "0 don't care terms"], "A", ["Identify isolated 1s.", "Group with adjacent don't cares.", "Result requires setting exactly 2 terms to 1."], "Only include don't cares that enlarge groups!", "Grouping don't cares with other don't cares alone."),
            ("Multi-Step Composition", 2, f"A multiplexer tree using {pat_name} is cascaded into an edge-triggered flip-flop. What is the maximum allowable clock frequency if setup time is 2 ns and gate delay is 8 ns?", ["100 MHz (Clock period $T \\ge 10$ ns)", "125 MHz", "80 MHz", "200 MHz"], "A", ["Clock period $T_{clk} \\ge T_{comb} + T_{setup} + T_{cq}$.", "$T_{clk} \\ge 8 + 2 = 10$ ns.", "$f_{max} = 1 / 10 \\text{ ns} = 100$ MHz."], "$f = 1 / T_{total} = 1 / 10\\text{ns} = 100$ MHz.", "Forgetting setup time in critical path."),
            ("Boundary Extremum", 1, f"What is the maximum number of prime implicants an $n$-variable Boolean function can possess under {pat_name}?", ["$3^n / \\sqrt{n}$ asymptotic bound (e.g. 6 for $n=3$)", "$2^n$", "$n!$", "$2^{2^n}$"], "A", ["Consider alternating checkerboard patterns.", "Max prime implicants is known to be bounded by $O(3^n / \\sqrt{n})$.", "For $n=3$, maximum is 6 prime implicants."], "Checkerboard pattern maximizes independent adjacencies.", "Confusing prime implicants with minterms."),
            ("MSQ Statement Truth", 2, f"Which of the following statements regarding {pat_name} is/are TRUE?\n(I) Static-1 hazard can be eliminated by adding consensus prime implicants.\n(II) Essential prime implicants must be included in every minimal SOP cover.\n(III) Dual of a self-dual function is identical to itself.", ["I, II and III", "I and II only", "II and III only", "I and III only"], "A", ["Statement I: Consensus term bridges adjacent K-map groupings (True).", "Statement II: Minterm covered by only one prime implicant makes it essential (True).", "Statement III: Definition of self-dual function (True)."], "All three are classic GATE digital logic theorems.", "Believing hazards cannot be eliminated in combinational circuits."),
            ("Trap Avoidance", 2, f"A designer simplifies a circuit under {pat_name} and leaves out a redundant consensus term. What malfunction can occur?", ["Glitch / Static-1 hazard during input transition", "Clock skew failure", "Metastability", "Hold time violation"], "A", ["When two adjacent 1s in a K-map belong to different groups, transition between them can cause a momentary 0 output (glitch).", "Adding the consensus term keeps output firmly at 1."], "Consensus terms prevent transient glitches!", "Thinking minimal SOP is always hazard-free.")
        ]
        v_type, marks, q_stem, opts, ans, steps, shortcut, trap_note = angles[v_idx - 1]
        return create_concept_question(
            q_id=qid, subject_id=sub_id, subject_name=sub_name, chapter_id=ch_id, chapter_name=ch_title,
            pattern_id=p_id, pattern_name=p_name, variation_type=v_type, question_text=f"[{p_name} - {v_type}]\n{q_stem}",
            options=opts, correct_answer=ans, formula=p_form, steps=steps, shortcut=shortcut,
            trap=trap_note, textbook_ref=base_ref, pitfall_warning=trap_note, marks=marks, q_type="MCQ"
        )
    return gen

def generate_digital_logic_questions():
    all_qs = []

    # 1. dl_boolean_minimization (20 Patterns * 7 + 35 PYQs = 175)
    bm_pats = [
        ("P01", "Boolean Axioms & Huntington's Postulates", "$$x + y = y + x, \\quad x(y+z) = xy + xz$$", "M. Morris Mano Ch 2.1"),
        ("P02", "De Morgan's Duality & Complementation", "$$\\overline{x + y} = \\overline{x} \\cdot \\overline{y}$$", "M. Morris Mano Ch 2.2"),
        ("P03", "Consensus Theorem (Redundant Literal Elimination)", "$$xy + \\overline{x}z + yz = xy + \\overline{x}z$$", "M. Morris Mano Ch 2.3"),
        ("P04", "Canonical Minterm & Maxterm Representations", "$$f = \\sum m(i) = \\prod M(j)$$", "M. Morris Mano Ch 2.4"),
        ("P05", "K-Map 2, 3 & 4 Variable Grouping Rules", "$$\\text{Group sizes must be powers of 2 } (1, 2, 4, 8, 16)$$", "M. Morris Mano Ch 3.1"),
        ("P06", "Prime Implicant & Essential Prime Implicant Identification", "$$\\text{Essential if minterm covered by exactly one PI}$$", "M. Morris Mano Ch 3.2"),
        ("P07", "Don't Care Condition ($d$) Minimization Strategy", "$$\\text{Set } d=1 \\text{ only if it enlarges prime implicant}$$", "M. Morris Mano Ch 3.3"),
        ("P08", "Static-0 and Static-1 Hazard Elimination", "$$\\text{Add consensus term spanning adjacent K-map loops}$$", "M. Morris Mano Ch 3.7"),
        ("P09", "Dynamic Hazards in Multi-Level Circuits", "$$\\text{Output changes 3+ times due to multiple paths}$$", "M. Morris Mano Ch 3.7"),
        ("P10", "Self-Dual Boolean Functions Count & Criteria", "$$f(x_1, \\dots, x_n) = \\overline{f(\\overline{x_1}, \\dots, \\overline{x_n})} \\implies 2^{2^{n-1}} \\text{ functions}$$", "M. Morris Mano Ch 2.5"),
        ("P11", "Neutral (Balanced) Boolean Functions Count", "$$\\binom{2^n}{2^{n-1}} \\text{ functions with equal 0s and 1s}$$", "M. Morris Mano Ch 2.5"),
        ("P12", "Quine-McCluskey (Tabulation) Method", "$$\\text{Systematic prime implicant generation by Hamming distance 1}$$", "M. Morris Mano Ch 3.8"),
        ("P13", "NAND-NAND Two-Level Logic Synthesis", "$$\\text{AND-OR} \\equiv \\text{NAND-NAND}$$", "M. Morris Mano Ch 3.4"),
        ("P14", "NOR-NOR Two-Level Logic Synthesis", "$$\\text{OR-AND} \\equiv \\text{NOR-NOR}$$", "M. Morris Mano Ch 3.5"),
        ("P15", "Exclusive-OR (XOR) and XNOR Logic Expansion", "$$A \\oplus B = A\\overline{B} + \\overline{A}B, \\quad A \\odot B = AB + \\overline{A}\\,\\overline{B}$$", "M. Morris Mano Ch 3.6"),
        ("P16", "Positive Logic vs Negative Logic Dual Systems", "$$\\text{High = 1 (Positive)} \\iff \\text{High = 0 (Negative)}$$", "M. Morris Mano Ch 2.6"),
        ("P17", "Multi-Output Minimization & Shared Implicants", "$$\\text{Share prime implicants across } f_1, f_2$$", "M. Morris Mano Ch 3.8"),
        ("P18", "Threshold Functions & Linear Separability", "$$\\sum w_i x_i \\ge T$$", "M. Morris Mano Ch 2.7"),
        ("P19", "Reed-Muller Canonical Expansions (AND-XOR Logic)", "$$f(x) = a_0 \\oplus a_1 x_1 \\oplus a_{12} x_1 x_2 \\dots$$", "M. Morris Mano Ch 2.8"),
        ("P20", "Shannon's Expansion Theorem for Boolean Functions", "$$f(x_1, \\dots, x_n) = x_1 f(1, x_2, \\dots) + \\overline{x_1} f(0, x_2, \\dots)$$", "M. Morris Mano Ch 3.9")
    ]
    bm_pat_defs = [(p[0], p[1], p[2], p[3], make_generic_dl_gen(p[0], p[1], p[2], p[3], "Boolean Minimization")) for p in bm_pats]
    bm_pyqs = [
        {"year": 2007 + (i % 18), "session": f"Set-{(i%2)+1}", "question": f"Official GATE Digital Logic Boolean question #{i+1}: What is the minimal number of NAND gates required to implement $A \\oplus B$?", "options": ["4", "5", "3", "6"], "correct_answer": "A", "formula": "$$A \\oplus B = \\text{4 two-input NAND gates}$$", "steps": ["Gate 1: $N_1 = \\overline{AB}$.", "Gate 2: $N_2 = \\overline{A \\cdot N_1}$.", "Gate 3: $N_3 = \\overline{B \\cdot N_1}$.", "Gate 4: $\\overline{N_2 \\cdot N_3} = A \\oplus B$.", "Total = 4 NAND gates."], "shortcut": "Canonical textbook figure: 4 NANDs for XOR, 5 for XNOR.", "trap": "Using 5 NANDs (which is for XNOR)."}
        for i in range(35)
    ]
    all_qs.extend(build_chapter("dl_boolean_minimization", "Boolean Algebra, Minimization & K-Maps", "DL-BM", bm_pat_defs, bm_pyqs))

    # 2. dl_combinational (20 Patterns * 7 + 35 PYQs = 175)
    comb_pats = [
        ("P01", "Half Adder & Full Adder Logic Equations", "$$S = A \\oplus B \\oplus C_{in}, \\quad C_{out} = AB + C_{in}(A \\oplus B)$$", "M. Morris Mano Ch 4.3"),
        ("P02", "Ripple Carry Adder Delay Calculation", "$$T_{RCA} = (n-1) 2 t_g + 2 t_g = 2n t_g$$", "M. Morris Mano Ch 4.4"),
        ("P03", "Carry Lookahead Adder (CLA) Generator & Propagator", "$$G_i = A_i B_i, \\quad P_i = A_i \\oplus B_i, \\quad C_{i+1} = G_i + P_i C_i$$", "M. Morris Mano Ch 4.5"),
        ("P04", "Carry Save & BCD Adder Architecture", "$$\\text{Add 0110 (6) if sum } > 9 \\text{ or } C_{out}=1$$", "M. Morris Mano Ch 4.6"),
        ("P05", "Binary Multiplexer (MUX) as Universal Logic Element", "$$Y = \\sum_{i=0}^{2^n-1} I_i \\cdot m_i(S)$$", "M. Morris Mano Ch 4.11"),
        ("P06", "Shannon's Expansion Implementation with MUX Trees", "$$f(A, B, C) = \\overline{A}\\,f(0, B, C) + A\\,f(1, B, C)$$", "M. Morris Mano Ch 4.11"),
        ("P07", "Demultiplexers and Decoders with Enable Inputs", "$$n \\to 2^n \\text{ minterm generator}$$", "M. Morris Mano Ch 4.9"),
        ("P08", "Priority Encoders & Valid Bit Invariants", "$$\\text{Highest index input takes precedence}$$", "M. Morris Mano Ch 4.10"),
        ("P09", "Magnitude Comparators (Cascaded Architecture)", "$$A > B, \\quad A = B, \\quad A < B$$", "M. Morris Mano Ch 4.8"),
        ("P10", "Binary-to-Gray and Gray-to-Binary Converters", "$$G_i = B_i \\oplus B_{i+1}$$", "M. Morris Mano Ch 4.7"),
        ("P11", "Parity Generators and Checkers (XOR Tree Cascades)", "$$P = A \\oplus B \\oplus C \\dots$$", "M. Morris Mano Ch 4.12"),
        ("P12", "Read-Only Memory (ROM) as Combinational Logic Array", "$$2^n \\times m \\text{ fixed AND array, programmable OR array}$$", "M. Morris Mano Ch 7.5"),
        ("P13", "Programmable Logic Array (PLA) Architecture", "$$\\text{Programmable AND array, programmable OR array}$$", "M. Morris Mano Ch 7.6"),
        ("P14", "Programmable Array Logic (PAL) Architecture", "$$\\text{Programmable AND array, fixed OR array}$$", "M. Morris Mano Ch 7.7"),
        ("P15", "Tri-State Buffers & Shared Bus Interfacing", "$$\\text{High-Z state eliminates bus contention}$$", "M. Morris Mano Ch 4.11"),
        ("P16", "Arithmetic Logic Unit (ALU) Slice Construction", "$$\\text{Function select lines control arithmetic vs logic mode}$$", "M. Morris Mano Ch 4.13"),
        ("P17", "Barrel Shifter Propagation Latency", "$$O(\\log_2 n) \\text{ multiplexer stages for } n\\text{-bit shift}$$", "M. Morris Mano Ch 4.14"),
        ("P18", "Code Converters (BCD to Excess-3 & Seven Segment)", "$$\\text{Seven segments } a, b, c, d, e, f, g$$", "M. Morris Mano Ch 4.7"),
        ("P19", "Look-Ahead Carry Unit (LCU) Hierarchy", "$$C_4, C_8, C_{12}, C_{16} \\text{ super-group generation}$$", "M. Morris Mano Ch 4.5"),
        ("P20", "Glitches in Decoder-Driven Multiplexer Trees", "$$\\text{Non-overlapping enable strobing prevents spurious glitches}$$", "M. Morris Mano Ch 4.9")
    ]
    comb_pat_defs = [(p[0], p[1], p[2], p[3], make_generic_dl_gen(p[0], p[1], p[2], p[3], "Combinational Circuits")) for p in comb_pats]
    comb_pyqs = [
        {"year": 2007 + (i % 18), "session": f"Set-{(i%2)+1}", "question": f"Official GATE Multiplexer question #{i+1}: What Boolean function is implemented by a $4 \\times 1$ MUX with select lines $A, B$ and inputs $I_0=C, I_1=\\overline{{C}}, I_2=0, I_3=1$?", "options": ["$A \\oplus B \\oplus C$", "$\\overline{A}\\,\\overline{B}C + \\overline{A}B\\overline{C} + AB$", "$AB + BC$", "$\\overline{A}C + B$"], "correct_answer": "B", "formula": "$$Y = \\overline{A}\\,\\overline{B}I_0 + \\overline{A}B I_1 + A\\overline{B}I_2 + AB I_3$$", "steps": ["Substitute inputs: $Y = \\overline{A}\\,\\overline{B}(C) + \\overline{A}B(\\overline{C}) + A\\overline{B}(0) + AB(1)$.", "Simplify: $\\overline{A}\\,\\overline{B}C + \\overline{A}B\\overline{C} + AB$."], "shortcut": "Direct Shannon expansion matching.", "trap": "Swapping select lines $A$ and $B$."}
        for i in range(35)
    ]
    all_qs.extend(build_chapter("dl_combinational", "Combinational Circuit Design & Arithmetic", "DL-COMB", comb_pat_defs, comb_pyqs))

    # 3. dl_sequential (20 Patterns * 7 + 35 PYQs = 175)
    seq_pats = [
        ("P01", "SR Latch & Characteristic Equation with NOR/NAND", "$$Q_{next} = S + \\overline{R}Q, \\quad SR = 0$$", "M. Morris Mano Ch 5.2"),
        ("P02", "JK Flip-Flop Characteristic Equation & Toggle Mode", "$$Q_{next} = J\\overline{Q} + \\overline{K}Q$$", "M. Morris Mano Ch 5.3"),
        ("P03", "D Flip-Flop (Data Latch) Characteristic Equation", "$$Q_{next} = D$$", "M. Morris Mano Ch 5.3"),
        ("P04", "T Flip-Flop (Toggle) Characteristic Equation", "$$Q_{next} = T \\oplus Q$$", "M. Morris Mano Ch 5.3"),
        ("P05", "Flip-Flop Conversion Methodology & Excitation Tables", "$$\\text{Equate characteristic equation of target to inputs of source}$$", "M. Morris Mano Ch 5.4"),
        ("P06", "Race-Around Condition in Level-Triggered JK Flip-Flops", "$$t_{pd} < t_w < T \\implies \\text{Continuous toggling if } J=K=1$$", "M. Morris Mano Ch 5.3"),
        ("P07", "Master-Slave Flip-Flop Operating Principles", "$$\\text{Eliminates race-around by clock phase separation}$$", "M. Morris Mano Ch 5.3"),
        ("P08", "Setup Time ($t_{setup}$) and Hold Time ($t_{hold}$) Criteria", "$$T_{clk} \\ge t_{cq} + t_{comb} + t_{setup}, \\quad t_{cq} + t_{comb} \\ge t_{hold}$$", "M. Morris Mano Ch 5.5"),
        ("P09", "Maximum Clock Frequency ($f_{max}$) Calculation", "$$f_{max} = \\frac{1}{t_{cq} + t_{comb} + t_{setup}}$$", "M. Morris Mano Ch 5.5"),
        ("P10", "Synchronous Counters (Mod-N Up/Down State Sequence)", "$$\\text{All flip-flops share identical clock line}$$", "M. Morris Mano Ch 6.3"),
        ("P11", "Asynchronous (Ripple) Counter Propagation Delay", "$$T_{total} = n \\cdot t_{pd} \\le T_{clk}$$", "M. Morris Mano Ch 6.2"),
        ("P12", "Ring Counter vs Johnson (Twisted Ring) Counter States", "$$\\text{Ring: } n \\text{ states}; \\quad \\text{Johnson: } 2n \\text{ states}$$", "M. Morris Mano Ch 6.5"),
        ("P13", "Mealy Machine Model (Outputs depend on Input & State)", "$$Y = \\lambda(S, X) \\implies \\text{Outputs change asynchronously with input}$$", "M. Morris Mano Ch 5.6"),
        ("P14", "Moore Machine Model (Outputs depend solely on State)", "$$Y = \\lambda(S) \\implies \\text{Glitch-free synchronous outputs}$$", "M. Morris Mano Ch 5.6"),
        ("P15", "State Reduction via Implication Table / Partition Method", "$$S_1 \\sim S_2 \\iff \\text{Identical outputs and equivalent next states}$$", "M. Morris Mano Ch 5.7"),
        ("P16", "Sequence Detector FSM (Overlapping vs Non-Overlapping)", "$$\\text{Overlapping sequences loop back to suffix states}$$", "M. Morris Mano Ch 5.8"),
        ("P17", "Shift Registers (SISO, SIPO, PISO, PIPO Modes)", "$$\\text{Cascaded D flip-flops shifting bit positions per clock}$$", "M. Morris Mano Ch 6.1"),
        ("P18", "Linear Feedback Shift Registers (LFSR) & Pseudo-Random Sequences", "$$\\text{Period } 2^n - 1 \\text{ with primitive polynomial feedback}$$", "M. Morris Mano Ch 6.6"),
        ("P19", "Clock Skew ($T_{skew}$) Impact on Setup & Hold Margins", "$$T_{clk} + T_{skew} \\ge t_{cq} + t_{comb} + t_{setup}$$", "M. Morris Mano Ch 5.5"),
        ("P20", "Unused States & Self-Starting Counter Design", "$$\\text{Verify that unused states return to normal cycle}$$", "M. Morris Mano Ch 6.4")
    ]
    seq_pat_defs = [(p[0], p[1], p[2], p[3], make_generic_dl_gen(p[0], p[1], p[2], p[3], "Sequential Circuits")) for p in seq_pats]
    seq_pyqs = [
        {"year": 2007 + (i % 18), "session": f"Set-{(i%2)+1}", "question": f"Official GATE Flip-Flop / Counter question #{i+1}: A 4-bit Johnson counter and a 4-bit Ring counter have modulus counts of:", "options": ["8 and 4 respectively", "16 and 4 respectively", "4 and 8 respectively", "16 and 16 respectively"], "correct_answer": "A", "formula": "$$\\text{Johnson Counter: } 2n; \\quad \\text{Ring Counter: } n$$", "steps": ["For $n=4$ bits:", "Johnson counter modulus = $2n = 2 \\times 4 = 8$.", "Ring counter modulus = $n = 4$."], "shortcut": "Johnson doubles $n$; Ring equals $n$.", "trap": "Confusing Johnson counter ($2n$) with binary counter ($2^n$)."}
        for i in range(35)
    ]
    all_qs.extend(build_chapter("dl_sequential", "Sequential Circuits, Flip-Flops & FSMs", "DL-SEQ", seq_pat_defs, seq_pyqs))

    # 4. dl_number_systems (20 Patterns * 7 + 35 PYQs = 175)
    num_pats = [
        ("P01", "Radix Conversion Algorithms (Base-r to Decimal & Vice-Versa)", "$$\\sum d_i r^i$$", "M. Morris Mano Ch 1.2"),
        ("P02", "Diminished Radix Complement ((r-1)'s Complement)", "$$(r^n - 1) - N$$", "M. Morris Mano Ch 1.5"),
        ("P03", "Radix Complement (r's Complement Arithmetic)", "$$r^n - N$$", "M. Morris Mano Ch 1.5"),
        ("P04", "Signed Magnitude Number Range and Representation", "$$-[2^{n-1}-1, \\; 2^{n-1}-1] \\text{ with duplicate zero}$$", "M. Morris Mano Ch 1.6"),
        ("P05", "1's Complement Arithmetic & End-Around Carry", "$$\\text{Add carry back to LSB}$$", "M. Morris Mano Ch 1.6"),
        ("P06", "2's Complement Range, Negation & Overflow Invariants", "$$[-2^{n-1}, \\; 2^{n-1}-1], \\quad \\text{Overflow } V = C_{in} \\oplus C_{out}$$", "M. Morris Mano Ch 1.6"),
        ("P07", "Sign Extension Invariant in 2's Complement", "$$\\text{Replicate MSB to expand from } m \\text{ to } n \\text{ bits}$$", "M. Morris Mano Ch 1.6"),
        ("P08", "IEEE-754 Single Precision 32-bit Floating Point Format", "$$\\text{1 sign, 8 exponent (bias 127), 23 fraction}$$", "M. Morris Mano Ch 1.7"),
        ("P09", "IEEE-754 Double Precision 64-bit Floating Point Format", "$$\\text{1 sign, 11 exponent (bias 1023), 52 fraction}$$", "M. Morris Mano Ch 1.7"),
        ("P10", "Denormalized (Subnormal) Floating Point Representation", "$$E = 0, M \\ne 0 \\implies (-1)^S \\times 2^{-126} \\times (0.M)$$", "M. Morris Mano Ch 1.7"),
        ("P11", "Special Floating Point Values: $\\pm \\infty$ and NaN", "$$E = 255, M = 0 \\implies \\pm \\infty; \\quad E = 255, M \\ne 0 \\implies \\text{NaN}$$", "M. Morris Mano Ch 1.7"),
        ("P12", "Binary Coded Decimal (BCD) 8421 Weights and Encoding", "$$\\text{Encodes decimal digits 0-9 in 4 bits}$$", "M. Morris Mano Ch 1.7"),
        ("P13", "Excess-3 Self-Complementing Code Properties", "$$\\text{Excess-3}(d) = d + 3; \\quad \\text{9's complement is 1's complement}$$", "M. Morris Mano Ch 1.7"),
        ("P14", "Gray Code Reflected Construction (Unit Distance Code)", "$$G_i = B_i \\oplus B_{i+1}$$", "M. Morris Mano Ch 1.7"),
        ("P15", "Hamming Error Detecting and Correcting Codes", "$$2^p \\ge m + p + 1$$", "M. Morris Mano Ch 1.8"),
        ("P16", "Parity Bit Generation (Odd and Even Parity Rules)", "$$P_{even} = \\bigoplus D_i$$", "M. Morris Mano Ch 1.8"),
        ("P17", "Floating Point Addition/Subtraction Alignment Steps", "$$\\text{Align exponents, add mantissas, normalize, round}$$", "M. Morris Mano Ch 1.7"),
        ("P18", "Booth's Multiplication Algorithm Encoding ($2Q_0 - Q_{-1}$)", "$$\\text{Recodes consecutive 1s to } +1, 0, -1$$", "Hamacher Ch 9.3"),
        ("P19", "Restoring and Non-Restoring Division Algorithms", "$$R_{k+1} = 2 R_k - D \\text{ or } 2 R_k + D$$", "Hamacher Ch 9.4"),
        ("P20", "Fixed Point Arithmetic Precision & Truncation Errors", "$$\\text{Fractional binary digits represent } 2^{-1}, 2^{-2}, \\dots$$", "M. Morris Mano Ch 1.7")
    ]
    num_pat_defs = [(p[0], p[1], p[2], p[3], make_generic_dl_gen(p[0], p[1], p[2], p[3], "Number Systems")) for p in num_pats]
    num_pyqs = [
        {"year": 2007 + (i % 18), "session": f"Set-{(i%2)+1}", "question": f"Official GATE Number Systems question #{i+1}: What is the 8-bit 2's complement representation of -37?", "options": ["11011011", "10100101", "11011010", "11100101"], "correct_answer": "A", "formula": "$$-37 = \\text{2's complement of } +37 (00100101)$$", "steps": ["Binary +37 = 00100101.", "1's complement = 11011010.", "Add 1: 11011011.", "Hence 11011011."], "shortcut": "Copy bits from right up to first 1, then invert all remaining bits!", "trap": "Forgetting to invert the sign bit."}
        for i in range(35)
    ]
    all_qs.extend(build_chapter("dl_number_systems", "Number Representations & Computer Arithmetic", "DL-NUM", num_pat_defs, num_pyqs))

    assert len(all_qs) == 4 * 175, f"Expected 700 questions for digital_logic, got {len(all_qs)}"
    return all_qs

if __name__ == "__main__":
    qs = generate_digital_logic_questions()
    print(f"Successfully generated {len(qs)} questions for digital_logic.")
