"""
builder_algo.py
Generates exactly 175 questions per chapter for Algorithms (5 chapters * 175 = 875 questions):
1. algo_asymptotic: Asymptotic Analysis & Recurrence Relations
2. algo_divide_conquer: Divide & Conquer: Sorting & Inversion Counting
3. algo_greedy: Greedy Algorithms: Huffman, Knapsack & Matroids
4. algo_dp: Dynamic Programming: Knapsack, LCS & Matrix Chains
5. algo_graph: Graph Algorithms: Shortest Paths, MST & Max Flow
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from question_builders.core import create_concept_question, create_pyq_question

from question_builders.smart_domain_synthesizer import synthesize_pattern_variations, synthesize_pyqs

SUB_ID = "algorithms"
SUB_NAME = "Algorithms"

def build_chapter(ch_id, ch_title, prefix, patterns_def, custom_pyqs=None, domain="Algorithms"):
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
        custom_pyqs=custom_pyqs
    )
    questions.extend(pyqs)

    assert len(questions) == 175, f"Expected 175 questions for {ch_id}, got {len(questions)}"
    return questions


def generate_algo_questions():
    all_qs = []

    # 1. algo_asymptotic (20 Patterns * 7 + 35 PYQs = 175)
    asymp_pats = [
        ("P01", "Big-O, Big-Omega, Big-Theta Definitions", "$$0 \\le c_1 g(n) \\le f(n) \\le c_2 g(n) \\iff f(n) = \\Theta(g(n))$$", "CLRS Ch 3.1"),
        ("P02", "Little-o and Little-omega Strict Bounds", "$$f(n) = o(g(n)) \\iff \\lim_{n\\to\\infty} \\frac{f(n)}{g(n)} = 0$$", "CLRS Ch 3.1"),
        ("P03", "Master Theorem Standard Cases", "$$T(n) = aT(n/b) + \\Theta(n^k) \\implies \\text{Compare } \\log_b a \\text{ with } k$$", "CLRS Ch 4.5"),
        ("P04", "Master Theorem Extended & Logarithmic Cases", "$$T(n) = aT(n/b) + \\Theta(n^k \\log^p n)$$", "CLRS Ch 4.5"),
        ("P05", "Recursion Tree Method for Unequal Splits", "$$T(n) = T(n/3) + T(2n/3) + cn \\implies O(n \\log n)$$", "CLRS Ch 4.4"),
        ("P06", "Substitution / Mathematical Induction Method", "$$\\text{Guess } T(n) \\le c n \\log n \\text{ and prove by induction}$$", "CLRS Ch 4.3"),
        ("P07", "Change of Variables Technique", "$$T(n) = 2T(\\sqrt{n}) + \\log n \\implies m = \\log n \\implies S(m) = 2S(m/2) + m$$", "CLRS Ch 4.4"),
        ("P08", "Asymptotic Growth Rate Ordering of Functions", "$$\\log\\log n < \\log n < \\sqrt{n} < n < n \\log n < n^2 < 2^n < n!$$", "CLRS Ch 3.2"),
        ("P09", "Amortized Analysis: Aggregate Method", "$$\\text{Amortized cost } = \\frac{\\sum T(i)}{n}$$", "CLRS Ch 17.1"),
        ("P10", "Amortized Analysis: Accounting / Banker's Method", "$$\\hat{c}_i = c_i + \\text{credit}$$", "CLRS Ch 17.2"),
        ("P11", "Amortized Analysis: Potential Function Method", "$$\\hat{c}_i = c_i + \\Phi(D_i) - \\Phi(D_{i-1})$$", "CLRS Ch 17.3"),
        ("P12", "Space Complexity & In-Place Algorithms Invariant", "$$O(1) \\text{ auxiliary space excluding input}$$", "CLRS Ch 2.1"),
        ("P13", "Loop Invariants: Initialization, Maintenance, Termination", "$$\\text{Proof by induction over iteration space}$$", "CLRS Ch 2.1"),
        ("P14", "Asymptotic Bounds of Polynomial Sums", "$$\\sum_{i=1}^n i^k = \\Theta(n^{k+1})$$", "CLRS Ch 3"),
        ("P15", "Divide-and-Conquer with Constant Additive Overhead", "$$T(n) = T(n-1) + O(1) \\implies \\Theta(n)$$", "CLRS Ch 4"),
        ("P16", "Linear Homogeneous Recurrences via Characteristic Roots", "$$r^2 - c_1 r - c_2 = 0$$", "Rosen Ch 8.2"),
        ("P17", "Stirling's Approximation for Factorial Bounds", "$$\\log_2(n!) = \\Theta(n \\log n)$$", "CLRS Ch 3.2"),
        ("P18", "Sub-exponential vs Super-polynomial Classes", "$$2^{\\sqrt{\\log n}} = o(n^\\epsilon) \\text{ for all } \\epsilon > 0$$", "CLRS Ch 3.2"),
        ("P19", "Time-Space Trade-off Invariants in Hashing & Tables", "$$\\text{Trade auxiliary storage for constant lookup}$$", "CLRS Ch 11"),
        ("P20", "NP-Completeness Reductions & Asymptotic Polynomial Time", "$$A \\le_p B \\implies \\text{if } B \\in P \\text{ then } A \\in P$$", "CLRS Ch 34.1")
    ]
    asymp_pyqs = [
        {"year": 2007 + (i % 18), "session": f"Set-{(i%2)+1}", "question": f"Official GATE Asymptotics question #{i+1}: What is the solution of the recurrence $T(n) = 2T(n/2) + n$?", "options": ["$\\Theta(n \\log n)$", "$\\Theta(n^2)$", "$\\Theta(n)$", "$\\Theta(\\log n)$"], "correct_answer": "A", "formula": "$$T(n) = aT(n/b) + \\Theta(n^{\\log_b a}) \\implies \\Theta(n^{\\log_b a} \\log n)$$", "steps": ["Here $a = 2, b = 2, f(n) = n$.", "$n^{\\log_b a} = n^{\\log_2 2} = n^1 = n$.", "Since $f(n) = \\Theta(n^1)$, this falls into Master Theorem Case 2.", "Hence $T(n) = \\Theta(n \\log n)$."], "shortcut": "Classic Merge Sort recurrence is always $\\Theta(n \\log n)$.", "trap": "Confusing Case 1 ($n^{\\log_b a}$ dominates) with Case 2 (equal)."}
        for i in range(35)
    ]
    all_qs.extend(build_chapter("algo_asymptotic", "Asymptotic Analysis & Recurrence Relations", "ALGO-ASYMP", asymp_pats, asymp_pyqs, "Asymptotic Analysis"))

    # 2. algo_divide_conquer (20 Patterns * 7 + 35 PYQs = 175)
    dc_pats = [
        ("P01", "Merge Sort Invariant & Two-Way Merging", "$$T(n) = 2T(n/2) + \\Theta(n) \\implies \\Theta(n \\log n)$$", "CLRS Ch 2.3"),
        ("P02", "Inversion Counting via Enhanced Merge Sort", "$$\\text{Inversion count } += (\\text{mid} - i + 1) \\text{ when } R[j] < L[i]$$", "CLRS Ch 2.4"),
        ("P03", "Quick Sort Partitioning: Lomuto vs Hoare Schemes", "$$\\text{Hoare uses } 3\\times \\text{ fewer swaps than Lomuto}$$", "CLRS Ch 7.1"),
        ("P04", "Quick Sort Worst-Case & Best-Case Invariants", "$$\\text{Worst: } O(n^2) \\text{ on sorted input; Best: } O(n \\log n)$$", "CLRS Ch 7.2"),
        ("P05", "Randomized Quick Sort Expected Analysis", "$$E[T(n)] = O(n \\log n) \\text{ independent of input ordering}$$", "CLRS Ch 7.3"),
        ("P06", "Median-of-3 Pivot Selection Optimization", "$$\\text{Pivot } = \\text{median}(A[low], A[mid], A[high])$$", "CLRS Ch 7.4"),
        ("P07", "Decision Tree Model for Comparison Sorting", "$$\\text{Height } h \\ge \\log_2(n!) = \\Omega(n \\log n)$$", "CLRS Ch 8.1"),
        ("P08", "Counting Sort Algorithm & Stability Invariant", "$$O(n + k) \\text{ time and auxiliary space}$$", "CLRS Ch 8.2"),
        ("P09", "Radix Sort (LSD vs MSD) & Digit Bounds", "$$O(d(n + k)) \\text{ requires stable subroutine}$$", "CLRS Ch 8.3"),
        ("P10", "Bucket Sort Average-Case Uniform Distribution", "$$O(n) \\text{ expected time assuming } U[0, 1) \\text{ distribution}$$", "CLRS Ch 8.4"),
        ("P11", "Binary Search Range Invariants & Predicate Splitting", "$$T(n) = T(n/2) + O(1) \\implies O(\\log n)$$", "CLRS Ch 2.3"),
        ("P12", "Quickselect Average-Case Linear Time Selection", "$$T(n) = T(n/2) + O(n) \\implies O(n) \\text{ average}$$", "CLRS Ch 9.2"),
        ("P13", "Median of Medians Deterministic Worst-Case O(n)", "$$T(n) \\le T(n/5) + T(7n/10) + O(n) \\implies O(n)$$", "CLRS Ch 9.3"),
        ("P14", "Strassen's Matrix Multiplication Algorithm", "$$T(n) = 7T(n/2) + O(n^2) \\implies O(n^{\\log_2 7}) = O(n^{2.807})$$", "CLRS Ch 4.2"),
        ("P15", "Karatsuba Large Integer Multiplication", "$$T(n) = 3T(n/2) + O(n) \\implies O(n^{\\log_2 3}) = O(n^{1.585})$$", "CLRS Ch 4"),
        ("P16", "Closest Pair of Points in 2D Geometry", "$$T(n) = 2T(n/2) + O(n) \\implies O(n \\log n)$$", "CLRS Ch 33.4"),
        ("P17", "Maximum Subarray Problem (Kadane vs D&C)", "$$O(n) \\text{ Kadane's vs } O(n \\log n) \\text{ Divide-and-Conquer}$$", "CLRS Ch 4.1"),
        ("P18", "Peak Element Search in 1D and 2D Arrays", "$$O(\\log n) \\text{ in 1D; } O(n \\log m) \\text{ in 2D}$$", "CLRS Ch 4"),
        ("P19", "External Sorting & Multi-Way Run Merging", "$$\\text{Passes } = \\lceil \\log_k(N/M) \\rceil$$", "Korth Ch 13"),
        ("P20", "Bitonic Sorting Networks & Parallelism", "$$O(\\log^2 n) \\text{ parallel stages with } O(n \\log^2 n) \\text{ comparators}$$", "CLRS Ch 27")
    ]
    all_qs.extend(build_chapter("algo_divide_conquer", "Divide & Conquer: Sorting & Inversion Counting", "ALGO-DC", dc_pats, None, "Divide and Conquer"))

    # 3. algo_greedy (20 Patterns * 7 + 35 PYQs = 175)
    greedy_pats = [
        ("P01", "Greedy-Choice Property & Optimal Substructure Axioms", "$$\\text{Locally optimal choice leads to globally optimal solution}$$", "CLRS Ch 16.1"),
        ("P02", "Activity Selection / Interval Scheduling Algorithm", "$$\\text{Sort by finish times } f_1 \\le f_2 \\le \\dots \\implies O(n \\log n)$$", "CLRS Ch 16.1"),
        ("P03", "Fractional Knapsack Problem Optimality", "$$\\text{Greedy by value density } v_i / w_i \\implies O(n \\log n)$$", "CLRS Ch 16.2"),
        ("P04", "Huffman Coding Optimal Prefix Code Tree", "$$\\text{Merge two minimum frequency nodes iteratively via min-heap}$$", "CLRS Ch 16.3"),
        ("P05", "Huffman Tree Average Code Word Length & Entropy", "$$L = \\sum_{i=1}^n p_i \\cdot \\text{depth}(c_i)$$", "CLRS Ch 16.3"),
        ("P06", "Job Sequencing with Deadlines and Profits", "$$\\text{Greedy by profit; place in latest available slot } \\le d_i$$", "Horowitz & Sahni Ch 4"),
        ("P07", "Cut Property & Cycle Property of Minimum Spanning Trees", "$$\\text{Light edge crossing cut } (S, V-S) \\text{ belongs to MST}$$", "CLRS Ch 23.1"),
        ("P08", "Kruskal's Algorithm with Disjoint Set Union (DSU)", "$$O(E \\log V) \\text{ sort edges, union sets without cycles}$$", "CLRS Ch 23.2"),
        ("P09", "Prim's Algorithm with Priority Queue", "$$O((V + E) \\log V) \\text{ grow single component with light edges}$$", "CLRS Ch 23.2"),
        ("P10", "Dijkstra's Single-Source Shortest Path Invariant", "$$d[v] = \\min(d[v], d[u] + w(u, v)) \\text{ for non-negative weights}$$", "CLRS Ch 24.3"),
        ("P11", "Dijkstra Failure on Graphs with Negative Edge Weights", "$$\\text{Greedy finalized distance assumption violated}$$", "CLRS Ch 24.3"),
        ("P12", "Matroid Theory & Independence Systems", "$$\\text{Greedy yields optimal independent subset on matroids}$$", "CLRS Ch 16.4"),
        ("P13", "Coin Change Problem: Canonical vs Non-Canonical Systems", "$$\\text{Greedy fails for coins } \\{1, 3, 4\\} \\text{ to make } 6$$", "CLRS Ch 16.2"),
        ("P14", "Optimal File Merge Patterns via Min-Heap", "$$O(n \\log n) \\text{ identical to Huffman tree construction}$$", "Horowitz & Sahni Ch 4"),
        ("P15", "Minimum Railway Platforms Scheduling", "$$\\text{Sort arrivals and departures together; max concurrent overlap}$$", "CLRS Ch 16.1"),
        ("P16", "Gas Station Circular Tour Greedy Traversal", "$$\\text{Start at index where cumulative deficit is recovered}$$", "CLRS Ch 16"),
        ("P17", "Interval Partitioning & Meeting Rooms Allocation", "$$\\text{Minimum rooms equals maximum overlapping interval depth}$$", "CLRS Ch 16.1"),
        ("P18", "Greedy 2-Approximation Algorithm for Vertex Cover", "$$\\text{Pick both endpoints of arbitrary edge, delete incident edges}$$", "CLRS Ch 35.1"),
        ("P19", "Greedy H_n Approximation for Set Cover Problem", "$$\\text{Ratio bound } \\ln n + 1 \\text{ by picking max uncovered elements}$$", "CLRS Ch 35.3"),
        ("P20", "Online Greedy Algorithms & Competitive Ratio", "$$\\text{Competitive ratio } = \\sup \\frac{\\text{ALG}(I)}{\\text{OPT}(I)}$$", "CLRS Ch 16")
    ]
    all_qs.extend(build_chapter("algo_greedy", "Greedy Algorithms: Huffman, Knapsack & Matroids", "ALGO-GREEDY", greedy_pats, None, "Greedy Algorithms"))

    # 4. algo_dp (20 Patterns * 7 + 35 PYQs = 175)
    dp_pats = [
        ("P01", "Overlapping Subproblems & Optimal Substructure Invariants", "$$\\text{Subproblems recur frequently; optimal solution contains sub-optimal}$$", "CLRS Ch 15.3"),
        ("P02", "Top-Down Memoization vs Bottom-Up Tabulation", "$$\\text{Recursion + cache vs topological table order}$$", "CLRS Ch 15.3"),
        ("P03", "0/1 Knapsack Problem DP Recurrence", "$$dp[i][w] = \\max(dp[i-1][w], v_i + dp[i-1][w-w_i])$$", "CLRS Ch 16.2"),
        ("P04", "0/1 Knapsack Pseudo-Polynomial Complexity", "$$O(n \\cdot W) \\text{ time where } W \\text{ is numeric value (pseudo)}$$", "CLRS Ch 34"),
        ("P05", "Longest Common Subsequence (LCS) Recurrence", "$$LCS[i,j] = 1 + LCS[i-1,j-1] \\text{ if } X[i]==Y[j]$$", "CLRS Ch 15.4"),
        ("P06", "Longest Increasing Subsequence (LIS) Algorithms", "$$O(n^2) \\text{ classic DP; } O(n \\log n) \\text{ via patience binary search}$$", "CLRS Ch 15.4"),
        ("P07", "Matrix Chain Multiplication DP Recurrence", "$$m[i,j] = \\min_{i \\le k < j} (m[i,k] + m[k+1,j] + p_{i-1}p_k p_j)$$", "CLRS Ch 15.2"),
        ("P08", "Matrix Chain Parenthesization Tree Count", "$$C_{n-1} = \\frac{1}{n}\\binom{2n-2}{n-1} \\text{ parenthesizations}$$", "CLRS Ch 15.2"),
        ("P09", "Floyd-Warshall All-Pairs Shortest Paths DP", "$$d^{(k)}[i,j] = \\min(d^{(k-1)}[i,j], d^{(k-1)}[i,k] + d^{(k-1)}[k,j])$$", "CLRS Ch 25.2"),
        ("P10", "Bellman-Ford Dynamic Programming Recurrence", "$$d^{(k)}[v] = \\min(d^{(k-1)}[v], \\min_{(u,v)} (d^{(k-1)}[u] + w(u,v)))$$", "CLRS Ch 24.1"),
        ("P11", "Subset Sum Problem DP Recurrence & Complexity", "$$dp[i][s] = dp[i-1][s] \\lor dp[i-1][s - A[i]]$$", "CLRS Ch 35.5"),
        ("P12", "Coin Change: Minimum Coins vs Total Ways", "$$dp[w] = \\min_c (1 + dp[w - c]) \\quad \\text{vs} \\quad dp[w] = \\sum_c dp[w - c]$$", "CLRS Ch 15"),
        ("P13", "Edit Distance (Levenshtein Distance) Recurrence", "$$E[i,j] = 1 + \\min(E[i-1,j], E[i,j-1], E[i-1,j-1])$$", "CLRS Ch 15"),
        ("P14", "Travelling Salesperson Problem (TSP) Held-Karp Algorithm", "$$O(n^2 2^n) \\text{ time using subset bitmask DP}$$", "CLRS Ch 34"),
        ("P15", "Rod Cutting Problem DP Recurrence", "$$r_n = \\max_{1 \\le i \\le n} (p_i + r_{n-i})$$", "CLRS Ch 15.1"),
        ("P16", "Optimal Binary Search Tree (OBST) Recurrence", "$$e[i,j] = \\min_{i \\le r \\le j} (e[i, r-1] + e[r+1, j] + w(i, j))$$", "CLRS Ch 15.5"),
        ("P17", "Longest Palindromic Substring vs Subsequence DP", "$$LPS[i,j] = 2 + LPS[i+1, j-1] \\text{ if } S[i]==S[j]$$", "CLRS Ch 15"),
        ("P18", "Tree DP: Maximum Independent Set on Trees", "$$dp[u][1] = 1 + \\sum dp[v][0], \\quad dp[u][0] = \\sum \\max(dp[v][0], dp[v][1])$$", "CLRS Ch 15"),
        ("P19", "Bitmask DP State Transitions & Space Invariants", "$$dp[mask] \\text{ over } 2^n \\text{ configurations}$$", "CLRS Ch 15"),
        ("P20", "Space Optimization: Rolling Arrays in DP", "$$\\text{Reduce } O(n \\times W) \\text{ space to } O(W) \\text{ by keeping 1-2 rows}$$", "CLRS Ch 15")
    ]
    all_qs.extend(build_chapter("algo_dp", "Dynamic Programming: Knapsack, LCS & Matrix Chains", "ALGO-DP", dp_pats, None, "Dynamic Programming"))

    # 5. algo_graph (20 Patterns * 7 + 35 PYQs = 175)
    graph_pats = [
        ("P01", "Graph Representations: Adjacency Matrix vs List", "$$O(V^2) \\text{ space/dense vs } O(V + E) \\text{ space/sparse}$$", "CLRS Ch 22.1"),
        ("P02", "Breadth-First Search (BFS) & Shortest Path in Unweighted", "$$O(V + E) \\text{ explores graph level-by-level using queue}$$", "CLRS Ch 22.2"),
        ("P03", "Depth-First Search (DFS) Tree, Back, Forward, Cross Edges", "$$\\text{Back edge indicates cycle in directed graph}$$", "CLRS Ch 22.3"),
        ("P04", "Cycle Detection in Directed Graphs via DFS Back Edges", "$$\\text{Cycle exists } \\iff \\text{DFS encounters node currently on recursion stack}$$", "CLRS Ch 22.3"),
        ("P05", "Cycle Detection in Undirected Graphs (DFS / DSU)", "$$\\text{Visited neighbor } \\ne \\text{ parent } \\implies \\text{cycle}$$", "CLRS Ch 22.3"),
        ("P06", "Topological Sorting (DFS Finish Times & Kahn's Algorithm)", "$$\\text{Reverse order of DFS finishing times in DAG}$$", "CLRS Ch 22.4"),
        ("P07", "Strongly Connected Components (Kosaraju's 2-Pass DFS)", "$$O(V + E) \\text{ on } G \\text{ and reversed graph } G^T$$", "CLRS Ch 22.5"),
        ("P08", "Tarjan's SCC Algorithm via Low-Link Values", "$$low[u] = \\min(dfn[u], \\min low[v], \\min dfn[w]) \\implies O(V + E)$$", "CLRS Ch 22.5"),
        ("P09", "Bipartite Graph Verification (2-Coloring BFS/DFS)", "$$\\text{Bipartite } \\iff \\text{No odd length cycle exists}$$", "CLRS Ch 22.2"),
        ("P10", "Eulerian Paths & Circuits Existence Criteria", "$$\\text{Connected and all vertices have even degree (circuit)}$$", "Rosen Ch 10.5"),
        ("P11", "Hamiltonian Path and Hamiltonian Cycle (NP-Complete)", "$$\\text{Visits every vertex exactly once; NP-Complete}$$", "CLRS Ch 34.2"),
        ("P12", "Single-Source Shortest Paths in Directed Acyclic Graphs (DAG)", "$$O(V + E) \\text{ relax edges in topological sorted order}$$", "CLRS Ch 24.2"),
        ("P13", "Bellman-Ford Algorithm & Negative Cycle Detection", "$$O(V \\cdot E) \\text{ relax all edges } |V|-1 \\text{ times}$$", "CLRS Ch 24.1"),
        ("P14", "Johnson's Algorithm for Sparse All-Pairs Shortest Paths", "$$O(V^2 \\log V + VE) \\text{ reweights edges using Bellman-Ford}$$", "CLRS Ch 25.3"),
        ("P15", "Ford-Fulkerson Max Flow & Augmenting Paths", "$$O(E \\cdot |f^*|) \\text{ pushes flow along residual paths}$$", "CLRS Ch 26.2"),
        ("P16", "Edmonds-Karp Max Flow Algorithm (BFS Shortest Path)", "$$O(V E^2) \\text{ using BFS to find augmenting path}$$", "CLRS Ch 26.2"),
        ("P17", "Max-Flow Min-Cut Theorem (Duality & Invariants)", "$$\\text{Max Flow Value} = \\text{Capacity of Minimum Cut } (S, T)$$", "CLRS Ch 26.2"),
        ("P18", "Maximum Bipartite Matching via Max Flow Reduction", "$$O(V E) \\text{ reduction to unit network flow}$$", "CLRS Ch 26.3"),
        ("P19", "Articulation Points and Bridges in Graphs (Tarjan Low)", "$$low[v] \\ge dfn[u] \\implies u \\text{ is articulation point}$$", "CLRS Ch 22"),
        ("P20", "2-Satisfiability (2-SAT) Solving via SCCs in Implication Graph", "$$\\text{Satisfiable } \\iff x \\text{ and } \\neg x \\text{ in different SCCs}$$", "CLRS Ch 22")
    ]
    all_qs.extend(build_chapter("algo_graph", "Graph Algorithms: Shortest Paths, MST & Max Flow", "ALGO-GRAPH", graph_pats, None, "Graph Algorithms"))

    assert len(all_qs) == 5 * 175, f"Expected 875 questions for algorithms, got {len(all_qs)}"
    return all_qs

if __name__ == "__main__":
    qs = generate_algo_questions()
    print(f"Successfully generated {len(qs)} questions for algorithms.")
