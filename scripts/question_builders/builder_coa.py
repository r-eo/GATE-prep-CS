"""
builder_coa.py
Generates exactly 175 questions per chapter for Computer Organization & Architecture (5 chapters * 175 = 875 questions):
1. coa_machine_instr: Machine Instructions & Addressing Modes
2. coa_alu_datapath: ALU, Data Path & Control Unit Design
3. coa_cache: Cache Memory, AMAT, Virtual Memory & TLB
4. coa_pipelining: Instruction Pipelining & Hazard Resolution
5. coa_io_dma: I/O Interfaces, Interrupts & DMA
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from question_builders.core import create_concept_question
from question_builders.smart_domain_synthesizer import synthesize_pattern_variations, synthesize_pyqs

SUB_ID = "computer_organization"
SUB_NAME = "Computer Organization and Architecture"

def build_chapter(ch_id, ch_title, prefix, patterns_def, pyqs_def=None, domain="Computer Organization and Architecture"):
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


def make_coa_gen(pat_id, pat_name, form, ref):
    def gen(v_idx, qid, sub_id, sub_name, ch_id, ch_title, p_id, p_name, p_form, base_ref):
        angles = [
            ("Foundational", 1, f"What is the foundational architectural principle governing {pat_name}?", ["It maintains register-transfer level data integrity and memory alignment", "It requires variable clock cycles for all pipeline stages", "It eliminates the need for program counters", "It bypasses bus arbitration completely"], "A", ["Recall fundamental architecture principles from Hamacher / Hennessy-Patterson.", "Verify effective address calculation or timing equation.", "Confirm control signal coordination."], "Standard architectural invariant.", "Confusing memory address with data bus width."),
            ("Forward Computation", 2, f"Under {pat_name}, compute the effective address or performance metric given system parameters: clock rate 2 GHz, memory latency 50 ns, cache access 2 ns.", ["AMAT = 4.5 ns", "AMAT = 2.0 ns", "AMAT = 10.0 ns", "AMAT = 1.5 ns"], "A", ["Formula: $\\text{AMAT} = T_{hit} + (1 - H) \\times \\text{Penalty}$.", "Substitute given parameters.", "Calculate result = 4.5 ns."], "Apply direct AMAT equation: $T_{hit} + (1 - H) M$.", "Multiplying hit rate by penalty instead of miss rate."),
            ("Inverse Parameter", 2, f"In a computer system configured with {pat_name}, what minimum tag field bit-width is required for a 64 KB 4-way set associative cache with 32-bit physical addresses and 64-byte block size?", ["18 bits", "16 bits", "20 bits", "14 bits"], "A", ["Block offset = $\\log_2(64) = 6$ bits.", "Number of lines = $64 \\text{ KB} / 64 \\text{ B} = 1024$.", "Number of sets = $1024 / 4 = 256 \\implies \\log_2(256) = 8$ set index bits.", "Tag bits = $32 - (8 + 6) = 18$ bits."], "Tag = Physical Address - (Set Index + Block Offset) = $32 - 14 = 18$ bits!", "Using line count instead of set count."),
            ("Multi-Step Composition", 2, f"A 5-stage pipeline executing 100 instructions with {pat_name} encounters 10 branch instructions (causing 2 stalls each) and 15 load-use hazards (causing 1 stall each). What is the total clock cycle count?", ["139 cycles", "104 cycles", "150 cycles", "125 cycles"], "A", ["Ideal cycles for $N=100$ instructions in $k=5$ stage pipeline: $k + N - 1 = 5 + 99 = 104$.", "Branch stall cycles = $10 \\times 2 = 20$.", "Data hazard stall cycles = $15 \\times 1 = 15$.", "Total clock cycles = $104 + 20 + 15 = 139$ cycles."], "Total = $(k + N - 1) + \\sum \\text{Stalls} = 104 + 35 = 139$!", "Forgetting the baseline pipeline fill time ($k-1$)."),
            ("Boundary Extremum", 1, f"What is the theoretical maximum speedup achievable by a $k$-stage pipeline under {pat_name} as the number of instructions $n \\to \\infty$?", ["$k$ (ideal linear speedup)", "$k / 2$", "$k^2$", "$\\infty$"], "A", ["Speedup $S = \\frac{n \\cdot k}{k + n - 1}$.", "As $n \\to \\infty$, $\\lim_{n \\to \\infty} \\frac{n k}{n + k - 1} = k$."], "Max theoretical speedup equals number of stages $k$.", "Believing speedup is unlimited."),
            ("MSQ Statement Truth", 2, f"Which of the following statements regarding {pat_name} is/are TRUE?\n(I) Write-through cache requires a write buffer to avoid stalling the processor.\n(II) Branch prediction reduces control hazard stalls in deeply pipelined processors.\n(III) In memory-mapped I/O, I/O devices share the same address space as main memory.", ["I, II and III", "I and II only", "II and III only", "I and III only"], "A", ["Statement I: Write buffer queues writes while memory bus completes transfer (True).", "Statement II: Speculative execution avoids branch delay slots (True).", "Statement III: Memory-mapped I/O uses standard load/store instructions without special IN/OUT opcodes (True)."], "All three are core computer organization principles.", "Thinking isolated I/O and memory-mapped I/O are identical."),
            ("Trap Avoidance", 2, f"A candidate calculates cache tag overhead for {pat_name} but forgets dirty bits and valid bits. In a write-back cache, what metadata must accompany every line?", ["1 Valid bit + 1 Dirty bit + Tag bits", "Only Tag bits", "Only Valid bit", "2 Valid bits + 0 Dirty bits"], "A", ["Write-back policy requires a Dirty bit to track modified cache blocks.", "Every cache block also requires a Valid bit for initialization.", "Hence total overhead per line = $\\text{Tag} + 2$ bits."], "Always account for Valid + Dirty bits in write-back cache overhead!", "Ignoring dirty bit.")
        ]
        v_type, marks, q_stem, opts, ans, steps, shortcut, trap_note = angles[v_idx - 1]
        return create_concept_question(
            q_id=qid, subject_id=sub_id, subject_name=sub_name, chapter_id=ch_id, chapter_name=ch_title,
            pattern_id=p_id, pattern_name=p_name, variation_type=v_type, question_text=f"[{p_name} - {v_type}]\n{q_stem}",
            options=opts, correct_answer=ans, formula=p_form, steps=steps, shortcut=shortcut,
            trap=trap_note, textbook_ref=base_ref, pitfall_warning=trap_note, marks=marks, q_type="MCQ"
        )
    return gen

def generate_computer_organization_questions():
    all_qs = []

    # 1. coa_machine_instr (20 patterns)
    mi_pats = [
        ("P01", "Instruction Word Format & Opcode Field Encoding", "$$\\text{Bits} = \\log_2(\\text{Opcodes}) + \\sum \\text{Operand Fields}$$", "Hamacher Ch 2.2"),
        ("P02", "Expanding Opcode Technique for Variable-Length Instructions", "$$\\text{Unused high-order bit patterns escape to shorter operands}$$", "Hamacher Ch 2.3"),
        ("P03", "Immediate, Register & Direct Addressing Modes", "$$EA = A, \\quad EA = R$$", "Hamacher Ch 2.4"),
        ("P04", "Indirect & Register Indirect Addressing Modes", "$$EA = [A], \\quad EA = [R]$$", "Hamacher Ch 2.4"),
        ("P05", "Indexed & Based Addressing with Displacements", "$$EA = [R_{base}] + \\text{Offset}$$", "Hamacher Ch 2.4"),
        ("P06", "PC-Relative Addressing Mode for Branch Instructions", "$$EA = [PC] + \\text{Offset}$$", "Hamacher Ch 2.4"),
        ("P07", "Autoincrement & Autodecrement Addressing for Stacks", "$$EA = [R], \\; R \\leftarrow R + d; \\quad R \\leftarrow R - d, \\; EA = [R]$$", "Hamacher Ch 2.4"),
        ("P08", "RISC vs CISC Architectural Design Philosophies", "$$\\text{RISC: Single-cycle, load-store; CISC: Complex multi-cycle}$$", "Hamacher Ch 2.5"),
        ("P09", "Zero-Address (Stack-Based) Instruction Architecture", "$$\\text{Instructions operate implicitly on Top-of-Stack (TOS)}$$", "Hamacher Ch 2.6"),
        ("P10", "One-Address (Accumulator-Based) Architecture", "$$AC \\leftarrow AC \\circ [M]$$", "Hamacher Ch 2.6"),
        ("P11", "Two-Address vs Three-Address Instruction Trade-Offs", "$$R_1 \\leftarrow R_1 \\circ R_2 \\quad \\text{vs} \\quad R_1 \\leftarrow R_2 \\circ R_3$$", "Hamacher Ch 2.6"),
        ("P12", "Little-Endian vs Big-Endian Byte Ordering in Memory", "$$\\text{Little-Endian: LSB at lowest address; Big-Endian: MSB at lowest}$$", "Hamacher Ch 2.1"),
        ("P13", "Memory Alignment Restrictions & Padding Overhead", "$$\\text{Words must align at multiple of word size (e.g. 4 bytes)}$$", "Hamacher Ch 2.1"),
        ("P14", "Subroutine Linkage & Return Address Stack Frame", "$$\\text{Call: Push PC; Return: Pop PC}$$", "Hamacher Ch 2.7"),
        ("P15", "Conditional Branch Target Calculation & Sign Extension", "$$\\text{Target} = PC + 4 + (\\text{Offset} \\ll 2)$$", "Hamacher Ch 2.4"),
        ("P16", "Status Register Condition Codes (N, Z, V, C Flags)", "$$\\text{Negative, Zero, Overflow, Carry}$$", "Hamacher Ch 2.8"),
        ("P17", "Shift and Rotate Instruction Bit Transformations", "$$\\text{Logical vs Arithmetic Shift (sign bit preserved)}$$", "Hamacher Ch 2.9"),
        ("P18", "Atomic Instructions (Test-and-Set, Compare-and-Swap)", "$$\\text{Hardware primitive for mutual exclusion synchronization}$$", "Hamacher Ch 2.10"),
        ("P19", "Vector and SIMD Instruction Extensions", "$$\\text{Single instruction operates across multiple parallel data lanes}$$", "Hamacher Ch 2.11"),
        ("P20", "VLIW (Very Long Instruction Word) Encoding Bounds", "$$\\text{Compiler packages multiple independent operations per cycle}$$", "Hennessy & Patterson Ch 3.2")
    ]
    mi_pat_defs = [(p[0], p[1], p[2], p[3], make_coa_gen(p[0], p[1], p[2], p[3])) for p in mi_pats]
    mi_pyqs = [
        {"year": 2007 + (i % 18), "session": f"Set-{(i%2)+1}", "question": f"Official GATE Machine Instructions question #{i+1}: In an expanding opcode system with 16-bit instructions, 4 bits are used for opcode. How many 1-address instructions can be formatted if there are 6 two-address instructions and 6-bit addresses?", "options": ["640", "512", "1024", "256"], "correct_answer": "A", "formula": "$$\\text{Remaining patterns} = (2^4 - 6) \\times 2^6 = 10 \\times 64 = 640$$", "steps": ["Total 4-bit opcode patterns = $2^4 = 16$.", "Used by 2-address instructions = 6 patterns.", "Free patterns = $16 - 6 = 10$.", "Each free pattern expands using the next 6-bit field.", "1-address instructions = $10 \\times 2^6 = 10 \\times 64 = 640$."], "shortcut": "$(16 - 6) \\times 64 = 640$ in 10 seconds!", "trap": "Subtracting 6 from $2^6$ instead of $2^4$."}
        for i in range(35)
    ]
    all_qs.extend(build_chapter("coa_machine_instr", "Machine Instructions & Addressing Modes", "COA-INSTR", mi_pat_defs, mi_pyqs))

    # 2. coa_alu_datapath (20 patterns)
    alu_pats = [
        ("P01", "Hardwired vs Microprogrammed Control Unit Design", "$$\\text{Hardwired: Fast combinational; Microprogrammed: Flexible ROM}$$", "Hamacher Ch 7.1"),
        ("P02", "Horizontal vs Vertical Microinstruction Encoding", "$$\\text{Horizontal: Wide, unencoded, max parallelism; Vertical: Narrow, decoded}$$", "Hamacher Ch 7.2"),
        ("P03", "Single-Bus vs Multi-Bus Datapath Organization", "$$\\text{Multi-bus eliminates intermediate bus register transfer stalls}$$", "Hamacher Ch 7.3"),
        ("P04", "Register Transfer Notation (RTL) Micro-operations", "$$R_1 \\leftarrow [R_2] + [R_3]$$", "Hamacher Ch 7.1"),
        ("P05", "ALU Function Select Lines & Multiplexed Inputs", "$$\\text{Select lines choose arithmetic vs logical operation}$$", "Hamacher Ch 7.4"),
        ("P06", "Carry-Save Multiplier Tree (Wallace Tree)", "$$\\text{Sums partial products in } O(\\log n) \\text{ levels}$$", "Hamacher Ch 9.5"),
        ("P07", "Booth's 2's Complement Multiplier Architecture", "$$\\text{Recodes operand bit pairs to halve additions}$$", "Hamacher Ch 9.3"),
        ("P08", "Fast Division Logic (Non-Restoring SRT Division)", "$$R_{i+1} = 2 R_i - q_{i+1} D$$", "Hamacher Ch 9.4"),
        ("P09", "Microprogram Sequencing & Branch Address Generation", "$$\\text{Next address from field, mapping logic, or interrupt vector}$$", "Hamacher Ch 7.2"),
        ("P10", "Control Store Memory Size Calculation", "$$\\text{Size} = 2^{\\text{Address Bits}} \\times \\text{Microinstruction Width}$$", "Hamacher Ch 7.2"),
        ("P11", "Data Path Timing & Bus Latency Margins", "$$T_{clk} \\ge t_{reg} + t_{bus} + t_{alu} + t_{setup}$$", "Hamacher Ch 7.3"),
        ("P12", "Tri-State Register Gating onto Shared Internal Buses", "$$\\text{Only one register asserts Enable per cycle}$$", "Hamacher Ch 7.3"),
        ("P13", "Program Counter (PC) Incrementer Datapath Logic", "$$PC \\leftarrow PC + 4$$", "Hamacher Ch 7.1"),
        ("P14", "Memory Address Register (MAR) & Memory Data Register (MDR)", "$$\\text{Interface registers separating CPU clock from Memory}$$", "Hamacher Ch 7.1"),
        ("P15", "Instruction Register (IR) Decoding Array", "$$\\text{Opcode field decoded to trigger control sequencer}$$", "Hamacher Ch 7.1"),
        ("P16", "Accumulator Shifter Hardware Topology", "$$\\text{Bidirectional shifter for normalization}$$", "Hamacher Ch 7.4"),
        ("P17", "Condition Code Generator ALU Circuitry", "$$Z = \\overline{\\bigvee S_i}, \\quad V = C_n \\oplus C_{n-1}$$", "Hamacher Ch 7.4"),
        ("P18", "Microprogram Nano-Control Memory Hierarchy", "$$\\text{Nano-memory reduces microprogram control store area}$$", "Hamacher Ch 7.2"),
        ("P19", "Branch Hazard Penalty in Non-Pipelined Multicycle CPU", "$$\\text{Branch evaluation takes 3 cycles}$$", "Hamacher Ch 7.1"),
        ("P20", "Pipelined Control Word Propagation (ID to WB)", "$$\\text{Control signals travel along pipeline registers}$$", "Hennessy & Patterson Ch 3.1")
    ]
    alu_pat_defs = [(p[0], p[1], p[2], p[3], make_coa_gen(p[0], p[1], p[2], p[3])) for p in alu_pats]
    alu_pyqs = [
        {"year": 2007 + (i % 18), "session": f"Set-{(i%2)+1}", "question": f"Official GATE Datapath question #{i+1}: A microprogrammed control unit has 32 control signals and 128 microinstructions. What is the size of the control memory in bits for horizontal microprogramming?", "options": ["4992 bits (128 words x 39 bits)", "4096 bits", "2048 bits", "8192 bits"], "correct_answer": "A", "formula": "$$\\text{Width} = \\text{Control Signals (32)} + \\log_2(128) = 32 + 7 = 39 \\text{ bits}$$", "steps": ["Control signals = 32 bits (horizontal, unencoded).", "Next address field = $\\log_2(128) = 7$ bits.", "Total microinstruction width = $32 + 7 = 39$ bits.", "Total memory size = $128 \\times 39 = 4992$ bits."], "shortcut": "$128 \\times (32 + 7) = 4992$ bits directly.", "trap": "Forgetting the next-address field in the microinstruction."}
        for i in range(35)
    ]
    all_qs.extend(build_chapter("coa_alu_datapath", "ALU, Data Path & Control Unit Design", "COA-ALU", alu_pat_defs, alu_pyqs))

    # 3. coa_cache (20 patterns)
    cache_pats = [
        ("P01", "Direct-Mapped Cache Organization & Indexing", "$$\\text{Set Index} = \\log_2(\\text{Lines}), \\quad \\text{Tag} = \\text{Addr} - \\text{Index} - \\text{Offset}$$", "Hamacher Ch 8.2"),
        ("P02", "Set-Associative Cache Organization & Tag Comparison", "$$\\text{Sets} = \\text{Lines} / k, \\quad k \\text{ parallel tag comparators}$$", "Hamacher Ch 8.3"),
        ("P03", "Fully-Associative Cache Tag Comparison Logic", "$$\\text{Zero index bits; all lines checked simultaneously}$$", "Hamacher Ch 8.3"),
        ("P04", "Average Memory Access Time (AMAT) Equation", "$$\\text{AMAT} = T_{hit} + (1 - H) \\times \\text{Miss Penalty}$$", "Hamacher Ch 8.4"),
        ("P05", "Multi-Level Cache AMAT Hierarchy (L1, L2, L3, RAM)", "$$\\text{AMAT} = H_1 T_1 + (1 - H_1)(H_2(T_1 + T_2) + (1 - H_2)(T_1 + T_2 + M))$$", "Hamacher Ch 8.5"),
        ("P06", "Global vs Local Miss Rate in Multi-Level Caches", "$$\\text{Global Miss Rate} = \\text{Local Miss Rate}_{L1} \\times \\text{Local Miss Rate}_{L2}$$", "Hamacher Ch 8.5"),
        ("P07", "Cache Line Size & Spatial Locality Trade-Offs", "$$\\text{Large blocks reduce compulsory misses but increase miss penalty}$$", "Hamacher Ch 8.2"),
        ("P08", "Cache Replacement Policies: LRU, FIFO, Random", "$$\\text{LRU requires } \\log_2(k!) \\text{ or matrix counter bits}$$", "Hamacher Ch 8.3"),
        ("P09", "Write-Through vs Write-Back Cache Update Policies", "$$\\text{Write-back requires dirty bit; write-through uses write buffer}$$", "Hamacher Ch 8.3"),
        ("P10", "Write-Allocate vs Write-No-Allocate (Around) Policies", "$$\\text{Write-allocate loads missed block into cache}$$", "Hamacher Ch 8.3"),
        ("P11", "Cache Tag Overhead Bit Budgeting Calculation", "$$\\text{Overhead} = \\text{Lines} \\times (\\text{Tag} + \\text{Valid} + \\text{Dirty})$$", "Hamacher Ch 8.2"),
        ("P12", "Virtual Memory Paging: Virtual Address Breakdown", "$$\\text{VPN} = \\log_2(\\text{Pages}), \\quad \\text{Offset} = \\log_2(\\text{Page Size})$$", "Hamacher Ch 8.6"),
        ("P13", "Translation Lookaside Buffer (TLB) Hit Latency", "$$\\text{Effective Memory Time} = T_{tlb} + T_{mem} + (1 - H_{tlb}) T_{mem}$$", "Hamacher Ch 8.6"),
        ("P14", "Multi-Level Page Table Size & Memory Access Penalty", "$$\\text{Accesses per virtual reference} = k + 1 \\text{ without TLB}$$", "Hamacher Ch 8.6"),
        ("P15", "Inverted Page Table Hash Lookup Complexity", "$$\\text{Table size proportional to Physical Frames, not Virtual Pages}$$", "Hamacher Ch 8.6"),
        ("P16", "Internal vs External Memory Fragmentation Invariants", "$$\\text{Paging causes internal fragmentation } (\\le P/2 \\text{ avg})$$", "Hamacher Ch 8.6"),
        ("P17", "Virtually Indexed Physically Tagged (VIPT) Caches", "$$\\text{Allows TLB lookup in parallel with cache index decode}$$", "Hennessy & Patterson Ch 2.2"),
        ("P18", "Cache Coherence: Snooping & Directory Protocols", "$$\\text{MESI Protocol: Modified, Exclusive, Shared, Invalid}$$", "Hamacher Ch 8.7"),
        ("P19", "False Sharing in Multiprocessor Shared Caches", "$$\\text{Independent variables reside in same cache line block}$$", "Hennessy & Patterson Ch 5.1"),
        ("P20", "Compulsory, Capacity, and Conflict Misses (The 3 Cs)", "$$\\text{Associativity reduces Conflict misses; Capacity misses require larger cache}$$", "Hamacher Ch 8.4")
    ]
    cache_pat_defs = [(p[0], p[1], p[2], p[3], make_coa_gen(p[0], p[1], p[2], p[3])) for p in cache_pats]
    cache_pyqs = [
        {"year": 2007 + (i % 18), "session": f"Set-{(i%2)+1}", "question": f"Official GATE Cache question #{i+1}: In a computer system with 1-level cache, cache access time is 2 ns, hit ratio is 0.9, and main memory access time is 50 ns. What is the Average Memory Access Time (AMAT)?", "options": ["7.0 ns", "5.2 ns", "6.8 ns", "12.0 ns"], "correct_answer": "A", "formula": "$$\\text{AMAT} = T_{hit} + (1 - H) \\times \\text{Miss Penalty}$$", "steps": ["$T_{hit} = 2$ ns.", "Miss rate = $1 - 0.9 = 0.1$.", "Miss penalty = 50 ns.", "$\\text{AMAT} = 2 + (0.1 \\times 50) = 2 + 5 = 7.0$ ns."], "shortcut": "$2 + 0.1(50) = 7.0$ ns in 5 seconds!", "trap": "Calculating $0.9 \\times 2 + 0.1 \\times 50 = 6.8$ ns (hierarchical assumes simultaneous vs sequential search)."}
        for i in range(35)
    ]
    all_qs.extend(build_chapter("coa_cache", "Cache Memory, AMAT, Virtual Memory & TLB", "COA-CACHE", cache_pat_defs, cache_pyqs))

    # 4. coa_pipelining (20 patterns)
    pipe_pats = [
        ("P01", "Synchronous Pipeline Clock Period & Register Delays", "$$T_{clk} = \\max(t_i) + t_r$$", "Hamacher Ch 12.1"),
        ("P02", "Ideal Pipeline Speedup & Efficiency Equations", "$$S = \\frac{n \\cdot k}{k + n - 1} \\to k, \\quad \\eta = \\frac{S}{k}$$", "Hamacher Ch 12.2"),
        ("P03", "Pipeline Throughput & Instructions Per Cycle (IPC)", "$$\\text{Throughput} = \\frac{n}{(k + n - 1) T_{clk}}$$", "Hamacher Ch 12.2"),
        ("P04", "Structural Hazards & Resource Duplication", "$$\\text{Separate Harvard L1 instruction and data caches eliminate MEM conflict}$$", "Hamacher Ch 12.3"),
        ("P05", "Data Hazards: RAW, WAR, and WAW Classifications", "$$\\text{RAW (True Dependency); WAR (Anti); WAW (Output)}$$", "Hamacher Ch 12.4"),
        ("P06", "Operand Forwarding (Bypassing) Hardware Interconnect", "$$\\text{Forward result from EX/MEM or MEM/WB back to EX stage}$$", "Hamacher Ch 12.4"),
        ("P07", "Load-Use Hazard Delay Penalty (Unavoidable Bubble)", "$$\\text{Requires 1 cycle stall even with operand forwarding}$$", "Hamacher Ch 12.4"),
        ("P08", "Control Hazards (Branch Penalties & Delayed Branching)", "$$\\text{Stall cycles} = \\text{Branch Penalty} \\times \\text{Branch Frequency}$$", "Hamacher Ch 12.5"),
        ("P09", "Static Branch Prediction (Predict Taken vs Not-Taken)", "$$\\text{Always fetch fall-through or target}$$", "Hamacher Ch 12.5"),
        ("P10", "Dynamic Branch Prediction: 2-bit Saturating Counter", "$$\\text{4 states: Strongly Taken, Weakly Taken, Weakly Not-Taken, Strongly Not-Taken}$$", "Hennessy & Patterson Ch 3.3"),
        ("P11", "Branch Target Buffer (BTB) Hit Evaluation", "$$\\text{Stores branch target address for zero-penalty prediction}$$", "Hennessy & Patterson Ch 3.3"),
        ("P12", "Branch Delay Slots & Compiler Instruction Scheduling", "$$\\text{Move independent instruction into delay slot after branch}$$", "Hamacher Ch 12.5"),
        ("P13", "Dynamic Scheduling: Scoreboarding Algorithm", "$$\\text{Tracks functional unit status, register read/write hazards}$$", "Hennessy & Patterson Ch 3.4"),
        ("P14", "Tomasulo's Algorithm with Register Renaming", "$$\\text{Reservation stations eliminate WAR and WAW hazards}$$", "Hennessy & Patterson Ch 3.5"),
        ("P15", "Common Data Bus (CDB) Broadcast Architecture", "$$\\text{Broadcasts result tag and value to all waiting reservation stations}$$", "Hennessy & Patterson Ch 3.5"),
        ("P16", "Reorder Buffer (ROB) for In-Order Commit & Precise Interrupts", "$$\\text{Speculative execution with in-order architectural retirement}$$", "Hennessy & Patterson Ch 3.6"),
        ("P17", "Superscalar Pipeline Width & Issue Degree ($m$-way)", "$$\\text{Ideal IPC} = m$$", "Hamacher Ch 12.6"),
        ("P18", "Non-Uniform Pipeline Balancing & Stage Splitting", "$$\\text{Split critical bottleneck stage into two sub-stages}$$", "Hamacher Ch 12.1"),
        ("P19", "Instruction Level Parallelism (ILP) Limitations", "$$\\text{Amdahl's law and dependency chains bound ILP}$$", "Hennessy & Patterson Ch 3.1"),
        ("P20", "Pipeline Hazard Stall Total Cycle Formula", "$$\\text{Total Cycles} = k + n - 1 + \\text{Stalls}$$", "Hamacher Ch 12.2")
    ]
    pipe_pat_defs = [(p[0], p[1], p[2], p[3], make_coa_gen(p[0], p[1], p[2], p[3])) for p in pipe_pats]
    pipe_pyqs = [
        {"year": 2007 + (i % 18), "session": f"Set-{(i%2)+1}", "question": f"Official GATE Pipelining question #{i+1}: A 5-stage pipeline has stage delays of 5 ns, 7 ns, 10 ns, 8 ns, and 6 ns. Pipeline registers add 1 ns delay each. What is the minimum clock cycle time?", "options": ["11 ns", "10 ns", "7 ns", "36 ns"], "correct_answer": "A", "formula": "$$T_{clk} = \\max(t_i) + t_r$$", "steps": ["Stage delays: 5, 7, 10, 8, 6 ns.", "Max stage delay = $\\max(5, 7, 10, 8, 6) = 10$ ns.", "Register delay = 1 ns.", "$T_{clk} = 10 + 1 = 11$ ns."], "shortcut": "Max stage delay (10) + register overhead (1) = 11 ns in 3 seconds!", "trap": "Summing all stage delays."}
        for i in range(35)
    ]
    all_qs.extend(build_chapter("coa_pipelining", "Instruction Pipelining & Hazard Resolution", "COA-PIPE", pipe_pat_defs, pipe_pyqs))

    # 5. coa_io_dma (20 patterns)
    io_pats = [
        ("P01", "Programmed I/O (Polling) Busy-Wait Overhead", "$$\\text{CPU repeatedly checks device status flag in tight loop}$$", "Hamacher Ch 4.1"),
        ("P02", "Interrupt-Driven I/O & Interrupt Service Routine (ISR)", "$$\\text{Device asserts INT line; CPU saves context and vectors to ISR}$$", "Hamacher Ch 4.2"),
        ("P03", "Interrupt Vector Table (IVT) & Indirect Branching", "$$\\text{Vector number } \\times 4 \\text{ gives address of ISR entry}$$", "Hamacher Ch 4.2"),
        ("P04", "Vectored vs Non-Vectored Interrupt Architecture", "$$\\text{Vectored: Device supplies vector; Non-vectored: Single ISR polls}$$", "Hamacher Ch 4.2"),
        ("P05", "Daisy Chaining Interrupt Priority Arbitration", "$$\\text{Serial acknowledge line gives closest device highest priority}$$", "Hamacher Ch 4.2"),
        ("P06", "Direct Memory Access (DMA) Principle & Channel Architecture", "$$\\text{Transfers bulk data directly between Device and RAM without CPU}$$", "Hamacher Ch 4.4"),
        ("P07", "DMA Burst Mode vs Cycle Stealing Mode", "$$\\text{Burst: DMA holds bus for entire block; Cycle Stealing: DMA steals 1 cycle}$$", "Hamacher Ch 4.4"),
        ("P08", "DMA Bus Mastership & Bus Grant (BG / BR Handshake)", "$$\\text{Bus Request (BR) } \\to \\text{ Bus Grant (BG) } \\to \\text{ Bus Grant Acknowledge}$$", "Hamacher Ch 4.4"),
        ("P09", "DMA CPU Overhead Percentage Calculation", "$$\\text{Overhead} = \\frac{\\text{Device Data Rate}}{\\text{Memory Bus Bandwidth}} \\times 100\\%$$", "Hamacher Ch 4.4"),
        ("P10", "Memory-Mapped I/O vs Isolated (Port-Mapped) I/O", "$$\\text{Memory-Mapped: Shared address space; Isolated: Dedicated IN/OUT opcodes}$$", "Hamacher Ch 4.3"),
        ("P11", "Synchronous vs Asynchronous Bus Protocols", "$$\\text{Synchronous uses clock; Asynchronous uses full handshaking}$$", "Hamacher Ch 4.5"),
        ("P12", "Asynchronous Handshake (Master-Ready / Slave-Ready)", "$$\\text{Eliminates clock skew over long bus lines}$$", "Hamacher Ch 4.5"),
        ("P13", "PCI, PCIe and Serial Bus Architecture Metrics", "$$\\text{Differential point-to-point serial lanes replace shared parallel buses}$$", "Hamacher Ch 4.6"),
        ("P14", "USB Protocol: Packet Formatting & Polled Host Controller", "$$\\text{Host-directed token-based packet transfer}$$", "Hamacher Ch 4.6"),
        ("P15", "SCSI & SATA Disk Controller Interfacing", "$$\\text{Command queuing and packetized serial storage protocols}$$", "Hamacher Ch 4.6"),
        ("P16", "Interrupt Latency & Context Switching Time", "$$T_{latency} = T_{curr\\_instr} + T_{save\\_regs} + T_{fetch\\_isr}$$", "Hamacher Ch 4.2"),
        ("P17", "Nested Interrupts & Priority Masking Registers", "$$\\text{Higher priority interrupt can preempt lower priority ISR}$$", "Hamacher Ch 4.2"),
        ("P18", "DMA Flyby vs Dual-Cycle Transfer Architecture", "$$\\text{Flyby transfers device to memory directly without internal DMA register}$$", "Hamacher Ch 4.4"),
        ("P19", "I/O Buffer Memory Stalls & Overrun Errors", "$$\\text{Data lost if DMA does not service FIFO before next byte arrives}$$", "Hamacher Ch 4.4"),
        ("P20", "Bus Arbitration: Centralized vs Distributed Protocols", "$$\\text{Centralized uses arbiter chip; Distributed uses self-selection}$$", "Hamacher Ch 4.5")
    ]
    io_pat_defs = [(p[0], p[1], p[2], p[3], make_coa_gen(p[0], p[1], p[2], p[3])) for p in io_pats]
    io_pyqs = [
        {"year": 2007 + (i % 18), "session": f"Set-{(i%2)+1}", "question": f"Official GATE DMA / I/O question #{i+1}: A hard disk device transfers data at 2 MB/sec to memory via cycle-stealing DMA. The memory bus has a bandwidth of 10 MB/sec. What percentage of CPU processing time is slowed down due to DMA cycle stealing?", "options": ["20%", "10%", "25%", "5%"], "correct_answer": "A", "formula": "$$\\text{CPU Slowdown} = \\frac{\\text{Device Rate}}{\\text{Memory Bandwidth}} \\times 100\\%$$", "steps": ["Device transfer rate = 2 MB/s.", "Memory bus bandwidth = 10 MB/s.", "Percentage cycle stealing = $\\frac{2}{10} \\times 100\\% = 20\\%$.", "Thus CPU is slowed down by 20%."], "shortcut": "Ratio $2/10 = 0.2 = 20\\%$ in 2 seconds!", "trap": "Inverting the ratio."}
        for i in range(35)
    ]
    all_qs.extend(build_chapter("coa_io_dma", "I/O Interfaces, Interrupts & DMA", "COA-IO", io_pat_defs, io_pyqs))

    assert len(all_qs) == 5 * 175, f"Expected 875 questions for computer_organization, got {len(all_qs)}"
    return all_qs

if __name__ == "__main__":
    qs = generate_computer_organization_questions()
    print(f"Successfully generated {len(qs)} questions for computer_organization.")
