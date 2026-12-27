"""
notes_builder_part2.py
Exhaustive IIT-Professor Lecture-Grade Textbook Notes for:
4. Programming and Data Structures (5 chapters)
5. Algorithms (5 chapters)
6. Theory of Computation (5 chapters)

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

def get_pds_notes():
    return {
        "subject_id": "programming_data_structures",
        "subject_name": "Programming & Data Structures",
        "code": "PDS",
        "weightage": "10-12 Marks",
        "overview": "Programming in C and Data Structures forms the operational core of Computer Science. An IIT professor approaches C not merely as syntax, but as a direct abstraction over von Neumann computer architecture: memory segment layout, pointer arithmetic scaling, activation record lifecycles, and optimal time-space trade-offs across non-linear pointer topologies.",
        "textbook_sources": [
            "Brian W. Kernighan & Dennis M. Ritchie - The C Programming Language (2nd Ed)",
            "Mark Allen Weiss - Data Structures and Algorithm Analysis in C (2nd Ed)",
            "Ellis Horowitz, Sartaj Sahni, Susan Anderson-Freed - Fundamentals of Data Structures in C"
        ],
        "chapters": [
            {
                "chapter_id": "pds_c_lang",
                "title": "C Memory Layout, Pointers & Scoping Semantics",
                "core_concepts": """### C Memory Model, Pointer Arithmetic & Scoping
In C, variables map directly to specific virtual memory segments:
1. **Text (Code) Segment**: Read-only binary instructions. String literals (e.g. `\"GATE\"`) reside here; modifying them causes a segmentation fault (`SIGSEGV`).
2. **Data Segment**: Initialized global and static variables.
3. **BSS (Block Started by Symbol)**: Uninitialized global and static variables (zero-initialized by OS before `main`).
4. **Heap**: Dynamically allocated memory via `malloc`/`calloc`; grows upwards toward higher addresses.
5. **Stack**: Automatic local variables and function activation frames; grows downwards toward lower addresses.

#### Pointer Arithmetic & Array Equivalence
- If `p` is of type `T*`, the expression `p + i` computes address:
  $$\\text{Address}(p + i) = \\text{Address}(p) + i \\times \\text{sizeof}(T)$$
- **Array-Pointer Duality**: `a[i] == *(a + i) == *(i + a) == i[a]`.
- **2D Array Address Translation**:
  For an array declared as `T A[R][C]`:
  $$\\text{Address}(A[i][j]) = \\text{Base Address}(A) + (i \\times C + j) \\times \\text{sizeof}(T)$$
  In row-major layout, row index $i$ skips $C$ elements per row.
- **Operator Precedence in C**:
  Postfix operators (`++`, `--`, `()`, `[]`) have higher precedence than prefix dereference `*`.
  - `*p++`: Evaluates to `*p`, then increments pointer `p`.
  - `(*p)++`: Increments the integer value stored at address `p`.
  - `*++p`: Increments pointer `p` first, then dereferences the new address.""",
                "professors_insight": "In GATE C programming questions, professors test subtle operator precedence traps. For example, `*p++ = *q++` copies one byte and advances both pointers (the classic `strcpy` idiom). If you see `sizeof(arr)` inside a function where `arr` was passed as a parameter, remember arrays decay to pointers! It returns pointer size (4 or 8 bytes), NOT array size.",
                "formal_theorems": [
                    "Array Decay Rule (ISO C99 6.3.2.1): Except when used as operand of sizeof or unary &, an expression of type 'array of T' is converted to pointer to initial element ('T*').",
                    "Sequence Point Invariant: Modifying a scalar object more than once between consecutive sequence points (e.g. i = i++ + 1) produces Undefined Behavior."
                ],
                "socratic_probe": {
                    "question": "Why is int *p = malloc(10 * sizeof(int)); free(p); p[0] = 5; considered an undefined behavior rather than an immediate compiler error?",
                    "answer": "free(p) deallocates heap memory back to the memory manager, but the pointer variable p itself still holds the historical memory address (a Dangling Pointer). The compiler cannot track runtime heap ownership statically. Accessing p[0] violates memory safety and might silently corrupt memory or crash with SIGSEGV."
                },
                "subtopics": [
                    {
                        "title": "Static vs Dynamic Scoping and Variable Lifecycles",
                        "content": "C uses static (lexical) scoping strictly: non-local identifiers resolve to their enclosing lexical definition block at compile time. Static local variables are allocated in the data segment once and preserve state across multiple function invocations. Automatic local variables are deallocated upon stack frame return."
                    },
                    {
                        "title": "Function Pointers and Callback Architecture",
                        "content": "Function pointer syntax: `return_type (*fp)(param_types)`. Function names decay to pointers to the entry instruction in the text segment. Used extensively in standard library routines like `qsort(void *base, size_t nel, size_t width, int (*compar)(const void *, const void *))`."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "*p", "meaning": "Dereference pointer to access value", "domain": "C Memory"},
                    {"symbol": "&x", "meaning": "Address-of operator (returns pointer to x)", "domain": "C Memory"},
                    {"symbol": "sizeof(T)", "meaning": "Size in bytes of type T", "domain": "\\mathbb{N}"}
                ],
                "edge_cases": [
                    "Array Parameter Decay: In void f(int a[100]), sizeof(a) evaluates to sizeof(int*) (4 or 8 bytes), NOT 400 bytes.",
                    "Constant String Mutation: char *s = 'GATE'; s[0] = 'D'; compiles cleanly but crashes at runtime because string literals are placed in read-only text segment."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: 2D Array Address Mapping in Memory",
                        "Array int A[4][5] has base address 2000. Each integer takes 4 bytes. Compute address of A[2][3] in row-major and column-major order.",
                        [
                            "Step 1: Row-major formula: Address = Base + (i * C + j) * sizeof(int).",
                            "  Here Base = 2000, i = 2, j = 3, C = 5 columns, size = 4.",
                            "  Offset elements = 2 * 5 + 3 = 13 elements.",
                            "  Byte offset = 13 * 4 = 52 bytes.",
                            "  Row-major Address = 2000 + 52 = 2052.",
                            "Step 2: Column-major formula: Address = Base + (j * R + i) * sizeof(int).",
                            "  Offset elements = 3 * 4 + 2 = 14 elements.",
                            "  Byte offset = 14 * 4 = 56 bytes.",
                            "  Column-major Address = 2000 + 56 = 2056."
                        ],
                        "Row-major: 2000 + (2*5 + 3)*4 = 2052; Column-major: 2000 + (3*4 + 2)*4 = 2056."
                    ),
                    create_worked_ex(
                        "Example 2: Pointer Post-Increment Evaluation",
                        "int arr[] = {10, 20, 30, 40}; int *p = arr; int x = *p++; int y = *p; Find values of x, y, and *p.",
                        [
                            "Step 1: *p++ has postfix ++ which binds tighter than *.",
                            "Step 2: Postfix ++ yields original value of p for dereference: *p gives 10. Thus x = 10.",
                            "Step 3: After evaluation, p is incremented to point to arr[1] (value 20).",
                            "Step 4: y = *p reads arr[1], so y = 20.",
                            "Step 5: *p is currently 20."
                        ],
                        "x = 10, y = 20, *p = 20."
                    ),
                    create_worked_ex(
                        "Example 3: Static Variable Accumulation Across Calls",
                        "int f() { static int count = 0; count += 3; return count; } Called 4 times in a loop. What is printed?",
                        [
                            "Step 1: static int count = 0 is executed ONCE at program load time in data segment.",
                            "Step 2: Call 1: count = 0 + 3 = 3. Returns 3.",
                            "Step 3: Call 2: count = 3 + 3 = 6. Returns 6.",
                            "Step 4: Call 3: count = 6 + 3 = 9. Returns 9.",
                            "Step 5: Call 4: count = 9 + 3 = 12. Returns 12."
                        ],
                        "Prints 3, 6, 9, 12."
                    ),
                    create_worked_ex(
                        "Example 4: Pointer Array Dereference",
                        "char *c[] = {'GATE', 'IIT', 'MADRAS'}; char **cp[] = {c+2, c+1, c}; char ***cpp = cp; What does **++cpp print?",
                        [
                            "Step 1: cpp points to cp[0] (which contains c+2).",
                            "Step 2: ++cpp advances cpp to point to cp[1] (which contains c+1).",
                            "Step 3: *cpp dereferences cp[1], yielding (c+1).",
                            "Step 4: **cpp dereferences (c+1), yielding c[1], which is the string 'IIT'.",
                            "Step 5: Output is 'IIT'."
                        ],
                        "**++cpp advances to cp[1] and prints 'IIT'."
                    ),
                    create_worked_ex(
                        "Example 5: Dynamic 2D Array Memory Overhead",
                        "Allocate an R x C integer matrix using an array of row pointers: int **M = malloc(R * sizeof(int*)); for (i=0; i<R; i++) M[i] = malloc(C * sizeof(int)); On a 64-bit system, compute total memory consumed for R=100, C=100.",
                        [
                            "Step 1: Pointer size on 64-bit system = 8 bytes. Integer size = 4 bytes.",
                            "Step 2: Row pointer array: R pointers = 100 * 8 = 800 bytes.",
                            "Step 3: Data rows: R rows of C ints = 100 * (100 * 4) = 40,000 bytes.",
                            "Step 4: Total payload memory = 800 + 40,000 = 40,800 bytes.",
                            "Step 5: Requires 101 separate malloc invocations."
                        ],
                        "Payload = 40,800 bytes over 101 malloc calls."
                    )
                ],
                "formula_cheat_sheet": [
                    "Row-major A[i][j]: Base + (i*C + j)*size",
                    "Column-major A[i][j]: Base + (j*R + i)*size",
                    "a[i] == *(a + i) == i[a]",
                    "*p++ reads then advances pointer",
                    "(*p)++ increments value at pointer"
                ],
                "problem_solving_tricks": [
                    "Remember a[i][j] is equivalent to *(*(a + i) + j).",
                    "When tracing pointers to pointers, draw an explicit memory address box diagram with arrows."
                ],
                "common_gate_traps": [
                    "Assuming sizeof(array) inside a function returns array byte length (it returns pointer size!).",
                    "Modifying string literals char *s = 'hello'; s[0] = 'H'; causing runtime segmentation fault."
                ]
            },
            {
                "chapter_id": "pds_recursion",
                "title": "Recursion, Stack Frames & Tail Call Elimination",
                "core_concepts": """### Recursion Mechanics, Activation Records & Complexity
Recursion is mathematical induction realized as computational execution.

#### 1. Anatomy of an Activation Frame
When a recursive function call occurs:
1. Actual parameters are pushed to stack.
2. Return address (instruction following the call) is saved.
3. Caller's Frame Pointer (Old Base Pointer) is saved.
4. Stack pointer is decremented to allocate space for local variables.
5. Base Case: Halts recursive unwinding; without a reachable base case, stack overflow (`SIGSEGV`) ensues.

#### 2. Tail Recursion & Optimization
- A function is **tail-recursive** if the recursive call is the ABSOLUTE FINAL operation executed in the function body (i.e. no pending computation on the returned value).
- **Tail Call Elimination (TCE)**: A modern compiler reuses the existing stack frame, converting recursion into an iterative $O(1)$ space loop:
  ```c
  // Not tail-recursive (multiplication is pending after call):
  int fact(int n) { if (n <= 1) return 1; return n * fact(n - 1); }

  // Tail-recursive (accumulator passes state forward):
  int fact_tr(int n, int acc) { if (n <= 1) return acc; return fact_tr(n - 1, n * acc); }
  ```

#### 3. Recursion Trees & Stack Space Complexity
Space complexity of recursion is strictly governed by the **Maximum Recursion Depth** in the call stack ($O(h)$ where $h$ is tree height), NOT total recursive calls.""",
                "professors_insight": "In GATE recursion tracing problems, students often evaluate calls from left to right without respecting the stack unwind order. Draw the call stack or recursion tree explicitly. Pay sharp attention to static or global variables inside recursive functions, because mutations to static variables persist across all active stack frames!",
                "formal_theorems": [
                    "Recursion Stack Space Invariant: Space complexity of recursion = O(Maximum Depth of Call Stack).",
                    "Tail Call Equivalence: Any tail-recursive function can be transformed into an equivalent while loop with O(1) auxiliary space."
                ],
                "socratic_probe": {
                    "question": "If a recursive function makes 2^n total calls, can its auxiliary stack space still be O(n)?",
                    "answer": "Yes! For example, in fib(n) = fib(n-1) + fib(n-2), the total calls are exponential (O(2^n)), but at any instant, the stack only contains calls along a single root-to-leaf path. Since maximum depth is n, the auxiliary space is strictly O(n)."
                },
                "subtopics": [
                    {
                        "title": "Static Variables Inside Recursive Calls",
                        "content": "Static variables are not stored on the call stack; they reside in the data segment. If a recursive function modifies a static variable during downward traversal, all prior and subsequent stack frames observe the updated value during unwinding."
                    },
                    {
                        "title": "Tower of Hanoi Recurrence and Move Analysis",
                        "content": "Moving $n$ disks from source to destination peg using auxiliary: $T(n) = 2T(n-1) + 1$, with $T(1) = 1$. Exact moves $= 2^n - 1$. The sequence of disk moves corresponds to the binary reflected Gray code."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "T(n)", "meaning": "Running time recurrence relation", "domain": "Complexity"},
                    {"symbol": "h", "meaning": "Maximum depth of activation stack", "domain": "\\mathbb{N}"},
                    {"symbol": "SP, FP", "meaning": "Stack Pointer and Frame Pointer", "domain": "Registers"}
                ],
                "edge_cases": [
                    "Base case missing or unreachable: Leads to infinite recursion until stack exhaustion.",
                    "Post-decrement in recursion: f(n--) passes current n, causing infinite loop; must use f(n - 1) or f(--n)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Tracing Recursive Function with Static Variable",
                        "int fun(int n) { static int x = 0; if (n <= 0) return 1; x++; return fun(n-1) + x; } What does fun(3) return?",
                        [
                            "Step 1: Trace calls top-down:",
                            "  fun(3): x becomes 1. Calls fun(2).",
                            "  fun(2): x becomes 2. Calls fun(1).",
                            "  fun(1): x becomes 3. Calls fun(0).",
                            "  fun(0): returns 1.",
                            "Step 2: Unwind stack with final static value x = 3:",
                            "  fun(1) returns: fun(0) + x = 1 + 3 = 4.",
                            "  fun(2) returns: fun(1) + x = 4 + 3 = 7.",
                            "  fun(3) returns: fun(2) + x = 7 + 3 = 10.",
                            "Step 3: Result is 10."
                        ],
                        "fun(3) returns 10 (x reaches 3 before any addition occurs!)."
                    ),
                    create_worked_ex(
                        "Example 2: Output of Tree-Recursive Function",
                        "void print_tree(int n) { if (n <= 0) return; print_tree(n-1); printf('%d ', n); print_tree(n-1); } For n=3.",
                        [
                            "Step 1: Inorder-style tree traversal on symmetric recursion.",
                            "Step 2: print_tree(1) prints: 1.",
                            "Step 3: print_tree(2) prints: print_tree(1), 2, print_tree(1) => 1 2 1.",
                            "Step 4: print_tree(3) prints: print_tree(2), 3, print_tree(2) => 1 2 1 3 1 2 1.",
                            "Step 5: Sequence is 1 2 1 3 1 2 1."
                        ],
                        "Output: 1 2 1 3 1 2 1 (Total printed numbers = 2^3 - 1 = 7)."
                    ),
                    create_worked_ex(
                        "Example 3: Stack Space in Fibonacci Recursion",
                        "Find the maximum stack frames resident in memory for naive fib(5).",
                        [
                            "Step 1: fib(n) executes depth-first.",
                            "Step 2: The deepest call chain is fib(5) -> fib(4) -> fib(3) -> fib(2) -> fib(1).",
                            "Step 3: Maximum depth = 5 frames.",
                            "Step 4: Maximum stack space = O(n) = 5 frames."
                        ],
                        "Max stack frames = n = 5 (Space complexity O(n))."
                    ),
                    create_worked_ex(
                        "Example 4: Tail Recursion Conversion",
                        "Convert sum(n) = n + sum(n-1) to tail-recursive form.",
                        [
                            "Step 1: Introduce accumulator parameter acc: sum_tr(n, acc).",
                            "Step 2: Base case: if (n == 0) return acc;",
                            "Step 3: Recursive call: return sum_tr(n - 1, acc + n);",
                            "Step 4: The return value involves no pending addition; compiler optimizes stack to O(1)."
                        ],
                        "Tail-recursive: return sum_tr(n - 1, acc + n)."
                    ),
                    create_worked_ex(
                        "Example 5: Tower of Hanoi Move Count",
                        "Calculate moves required to solve Tower of Hanoi with 6 disks.",
                        [
                            "Step 1: Recurrence: M(n) = 2 M(n-1) + 1.",
                            "Step 2: Closed-form: M(n) = 2^n - 1.",
                            "Step 3: For n = 6: M(6) = 2^6 - 1 = 64 - 1 = 63 moves."
                        ],
                        "2^6 - 1 = 63 moves."
                    )
                ],
                "formula_cheat_sheet": [
                    "Hanoi moves: 2^n - 1",
                    "Recursion stack space: O(max tree depth)",
                    "Tail recursion: pending operations = 0"
                ],
                "problem_solving_tricks": [
                    "When static variables are present in recursive code, evaluate all downward calls FIRST to determine the final static value before unwinding additions.",
                    "Symmetric recursive print calls (f(n-1); print(n); f(n-1)) produce sequences of length 2^n - 1."
                ],
                "common_gate_traps": [
                    "Passing n-- instead of n - 1 (causes infinite loop with same parameter value).",
                    "Confusing total function calls (time complexity) with maximum stack depth (space complexity)."
                ]
            },
            {
                "chapter_id": "pds_linear",
                "title": "Linear Data Structures: Stacks, Queues & Linked Lists",
                "core_concepts": """### Linear Structures: Stacks, Queues & Linked Lists
Linear data structures organize elements sequentially, with specialized insertion and deletion semantics.

#### 1. Stacks (LIFO - Last In First Out)
- Operations: `push(x)` and `pop()` in $O(1)$ time.
- **Infix to Postfix Conversion (Shunting-Yard Algorithm)**:
  - Operands emitted immediately.
  - Operators pushed to stack; higher/equal precedence operators popped first.
  - Left-associative operators pop equal precedence; right-associative (`^`) do not.
- **Parenthesis Matching & Evaluation**: Postfix expressions evaluated using operand stack in $O(n)$ time.
- Number of valid stack permutation sequences for $n$ elements equals Catalan number $C_n = \\frac{1}{n+1} \\binom{2n}{n}$.

#### 2. Queues (FIFO - First In First Out)
- Operations: `enqueue(x)` at Rear, `dequeue()` at Front in $O(1)$ time.
- **Circular Queue (Array of size $N$)**:
  - `front = (front + 1) % N`
  - `rear = (rear + 1) % N`
  - Full Condition (reserving 1 empty slot): `(rear + 1) % N == front`. Capacity is $N - 1$.

#### 3. Linked Lists & Pointer Manipulations
- Singly Linked List: Insertion/Deletion at head $O(1)$; traversal $O(n)$.
- **Floyd's Cycle-Finding Algorithm (Tortoise and Hare)**:
  - Slow pointer moves 1 step; Fast pointer moves 2 steps.
  - If they meet, a cycle exists.
  - Reset Slow to head; advance both 1 step at a time. Meeting point is the **exact cycle entry node**!""",
                "professors_insight": "In circular queue array problems, test setters frequently ask for the capacity when front and rear indices are given. If front == rear indicates empty, reserving one sentinel cell means an array of size $N$ holds strictly $N - 1$ items. Also, in linked list reversal, you need 3 pointers (prev, curr, next) to prevent losing the unreversed tail.",
                "formal_theorems": [
                    "Floyd's Cycle Theorem: If slow advances 1 step and fast advances 2 steps in linked list with loop, they meet within loop in O(n) steps.",
                    "Stack Permutation Theorem: A permutation is stack-sortable iff it contains no 231-pattern subsequence."
                ],
                "socratic_probe": {
                    "question": "Can two stacks simulate a FIFO queue with amortized O(1) enqueue and dequeue operations?",
                    "answer": "Yes! Push all enqueued elements onto Stack 1. To dequeue, pop from Stack 2. If Stack 2 is empty, pop all elements from Stack 1 and push them to Stack 2 (reversing order into FIFO). Each element is pushed and popped at most twice, yielding amortized O(1) time per operation."
                },
                "subtopics": [
                    {
                        "title": "Infix to Postfix Operator Precedence Table",
                        "content": "Operator precedence (high to low): 1. Parentheses `()`. 2. Exponentiation `^` (Right-associative). 3. Multiplication and Division `*`, `/` (Left-associative). 4. Addition and Subtraction `+`, `-` (Left-associative). When scanning infix, an incoming operator on top of equal precedence pops if left-associative."
                    },
                    {
                        "title": "Doubly Linked Lists and XOR Linked Lists",
                        "content": "XOR linked list reduces memory by storing `npx = prev XOR next` in a single pointer field per node. Traversing forward: `next = npx XOR prev`. Traversing backward: `prev = npx XOR next`."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "front, rear", "meaning": "Circular queue boundary indices", "domain": "[0, N-1]"},
                    {"symbol": "C_n", "meaning": "Catalan number (valid stack permutations)", "domain": "\\mathbb{N}"}
                ],
                "edge_cases": [
                    "Circular queue array full condition: (rear + 1) % N == front.",
                    "Deleting node without head pointer: Possible in O(1) by copying data from next node and deleting next node (fails if node is the last node!)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Infix to Postfix Conversion Trace",
                        "Convert infix expression A + B * C - D / E ^ F to postfix.",
                        [
                            "Step 1: Scan A -> Output: A.",
                            "Step 2: Scan + -> Stack: [+].",
                            "Step 3: Scan B -> Output: A B.",
                            "Step 4: Scan * -> Stack: [+, *] (* higher than +).",
                            "Step 5: Scan C -> Output: A B C.",
                            "Step 6: Scan - -> * has higher precedence (pops), + has equal precedence left-associative (pops).",
                            "  Output: A B C * +. Stack: [-].",
                            "Step 7: Scan D -> Output: A B C * + D.",
                            "Step 8: Scan / -> Stack: [-, /].",
                            "Step 9: Scan E -> Output: A B C * + D E.",
                            "Step 10: Scan ^ -> Stack: [-, /, ^] (^ higher than /).",
                            "Step 11: Scan F -> Output: A B C * + D E F.",
                            "Step 12: Pop remaining: ^ then / then -.",
                            "  Final Postfix: A B C * + D E F ^ / -"
                        ],
                        "Postfix: A B C * + D E F ^ / -"
                    ),
                    create_worked_ex(
                        "Example 2: Circular Queue Element Count",
                        "A circular queue is implemented in an array of size N = 10. front = 7, rear = 3. How many elements are in the queue?",
                        [
                            "Step 1: When rear < front, elements wrap around the array.",
                            "Step 2: Formula: Count = (rear - front + N) % N.",
                            "Step 3: Count = (3 - 7 + 10) % 10 = 6 % 10 = 6 elements.",
                            "Step 4: Elements reside at indices: 7, 8, 9, 0, 1, 2."
                        ],
                        "Count = (3 - 7 + 10) % 10 = 6 elements."
                    ),
                    create_worked_ex(
                        "Example 3: Permutation Test for Stack Sortability",
                        "Which permutation of {1, 2, 3, 4} CANNOT be obtained using a single stack: (A) 2 4 3 1 (B) 3 2 4 1 (C) 1 4 2 3 (D) 4 3 2 1?",
                        [
                            "Step 1: Check forbidden pattern: A sequence is impossible with a stack iff it contains a '231' permutation pattern (where larger element is popped before a smaller element that was pushed after it).",
                            "Step 2: Check (C) 1 4 2 3: After popping 1, elements {2, 3, 4} are pushed. To pop 4, 4 must be on top. Then next popped is 2. But 3 is above 2 on stack! 2 cannot be popped before 3.",
                            "Step 3: Therefore, 1 4 2 3 is IMPOSSIBLE."
                        ],
                        "1 4 2 3 is impossible (violates stack LIFO order)."
                    ),
                    create_worked_ex(
                        "Example 4: Finding Linked List Loop Entry Point",
                        "Linked list has head-to-loop distance L = 10 nodes, and loop circumference C = 6 nodes. How many steps until slow and fast pointers meet?",
                        [
                            "Step 1: Slow enters loop at step 10. At that time, fast has taken 20 steps (10 steps inside loop).",
                            "Step 2: Inside loop, relative speed = 2 - 1 = 1 step/round.",
                            "Step 3: Distance fast must catch up = (6 - (10 % 6)) = 6 - 4 = 2 nodes.",
                            "Step 4: They meet after 2 more steps -> Total steps = 10 + 2 = 12 steps.",
                            "Step 5: From meeting point, moving one pointer to head and advancing both by 1 step takes exactly L = 10 steps to reach loop start."
                        ],
                        "Meet at step 12; loop entry found in L = 10 steps."
                    ),
                    create_worked_ex(
                        "Example 5: Evaluation of Postfix Expression",
                        "Evaluate postfix expression: 6 2 3 + * 12 4 / -",
                        [
                            "Step 1: Push 6, push 2, push 3. Stack: [6, 2, 3].",
                            "Step 2: '+': Pop 3, pop 2 -> 2 + 3 = 5. Push 5. Stack: [6, 5].",
                            "Step 3: '*': Pop 5, pop 6 -> 6 * 5 = 30. Push 30. Stack: [30].",
                            "Step 4: Push 12, push 4. Stack: [30, 12, 4].",
                            "Step 5: '/': Pop 4, pop 12 -> 12 / 4 = 3. Push 3. Stack: [30, 3].",
                            "Step 6: '-': Pop 3, pop 30 -> 30 - 3 = 27.",
                            "Step 7: Result = 27."
                        ],
                        "Evaluates to 27."
                    )
                ],
                "formula_cheat_sheet": [
                    "Circular queue count: (rear - front + N) % N",
                    "Valid stack permutations: C_n = (1/(n+1)) * C(2n, n)",
                    "Circular queue full: (rear + 1) % N == front",
                    "Queue with 2 stacks: Amortized O(1)"
                ],
                "problem_solving_tricks": [
                    "In postfix evaluation, top operand is operand 2, next is operand 1: pop op2, pop op1 => op1 <operator> op2.",
                    "Any permutation containing the relative pattern 3...1...2 is impossible with a single stack."
                ],
                "common_gate_traps": [
                    "Reversing operand order in subtraction/division during postfix evaluation (e.g. evaluating 12 4 / as 4 / 12 instead of 12 / 4).",
                    "Off-by-one errors in circular queue capacity (capacity is N - 1, not N, if 1 slot is reserved)."
                ]
            },
            {
                "chapter_id": "pds_trees",
                "title": "Trees, Binary Search Trees & AVL Rotations",
                "core_concepts": """### Non-Linear Trees, Binary Search Trees & AVL Balancing
Trees provide logarithmic hierarchical storage.

#### 1. Binary Tree Structural Invariants
- In any binary tree where every node has degree 0 or 2 (Strict / Full Binary Tree):
  $$L = I + 1$$
  where $L$ is number of leaf nodes, and $I$ is number of internal nodes.
- In any arbitrary binary tree: $n_0 = n_2 + 1$ (leaves equal nodes with two children plus 1).
- Maximum nodes at height $h$ (root at height 0): $2^{h+1} - 1$.
- Minimum height with $n$ nodes: $\\lceil \\log_2(n + 1) \\rceil - 1$.

#### 2. Tree Traversals & Tree Reconstruction
- **Preorder**: Root, Left, Right.
- **Inorder**: Left, Root, Right (Inorder of a BST is ALWAYS strictly sorted in ascending order!).
- **Postorder**: Left, Right, Root.
- **Uniqueness Theorem**: A binary tree can be uniquely reconstructed if and only if **INORDER** traversal is provided along with either PREORDER or POSTORDER traversal.

#### 3. Binary Search Trees (BST) & AVL Self-Balancing
- **BST Invariant**: For every node $X$, all keys in $\\text{Left}(X) < \\text{Key}(X) <$ all keys in $\\text{Right}(X)$.
- **AVL Tree**: A self-balancing BST where the Balance Factor for every node satisfies:
  $$BF(X) = \\text{Height}(\\text{Left}) - \\text{Height}(\\text{Right}) \\in \\{-1, 0, +1\\}$$
- **AVL Rotations**:
  - LL Imbalance -> Single Right Rotation.
  - RR Imbalance -> Single Left Rotation.
  - LR Imbalance -> Double Rotation (Left on child, Right on parent).
  - RL Imbalance -> Double Rotation (Right on child, Left on parent).
- Minimum nodes $N_h$ in an AVL tree of height $h$:
  $$N_h = N_{h-1} + N_{h-2} + 1 \\quad (N_0 = 1, N_1 = 2, N_2 = 4, N_3 = 7, N_4 = 12)$$
  Maximum height for $n$ nodes: $h \\approx 1.44 \\log_2 n$.""",
                "professors_insight": "In GATE tree reconstruction questions, remember that PREORDER + POSTORDER cannot uniquely reconstruct a general binary tree (it only works if the tree is strictly full/binary). Also, in BST deletion: deleting a node with 2 children replaces it with either its Inorder Predecessor (max in left subtree) or Inorder Successor (min in right subtree), both of which are guaranteed to have at most 1 child!",
                "formal_theorems": [
                    "Leaf-Degree Invariant: In any binary tree, n_0 = n_2 + 1.",
                    "AVL Minimum Nodes Recurrence: N_h = N_{h-1} + N_{h-2} + 1 = F_{h+3} - 1 (Fibonacci relation).",
                    "BST Unique Reconstruction Theorem: Preorder alone uniquely reconstructs a BST (since inorder is known by sorting keys!)."
                ],
                "socratic_probe": {
                    "question": "Can Preorder traversal alone uniquely reconstruct a Binary Search Tree without Inorder?",
                    "answer": "YES! Because in a BST, sorting the preorder sequence gives the exact Inorder sequence. Having both Preorder and Inorder enables unique tree reconstruction. Alternatively, one can reconstruct the BST directly from Preorder in O(n) using value range bounds [min, max]."
                },
                "subtopics": [
                    {
                        "title": "AVL Tree Rotation Mechanics",
                        "content": "A node becomes unbalanced if $|BF| = 2$. In an LR imbalance (inserted into right subtree of left child): 1. Left rotate around left child. 2. Right rotate around unbalanced node. Height of the affected subtree after rotation is restored to its pre-insertion height, requiring at most 1 rotation per insertion."
                    },
                    {
                        "title": "Threaded Binary Trees",
                        "content": "Threaded binary trees utilize null pointers to point to inorder predecessors and successors, enabling $O(n)$ inorder traversal without using recursion or an explicit runtime stack ($O(1)$ auxiliary space)."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "BF(X)", "meaning": "Balance Factor of node X: Height(Left) - Height(Right)", "domain": "AVL Trees"},
                    {"symbol": "n_0, n_2", "meaning": "Nodes with degree 0 (leaves) and degree 2", "domain": "Binary Trees"},
                    {"symbol": "N_h", "meaning": "Minimum nodes in AVL tree of height h", "domain": "\\mathbb{N}"}
                ],
                "edge_cases": [
                    "Degenerate BST (Skewed Tree): Height becomes n - 1, degrading search/insert to O(n).",
                    "BST Deletion of Root with 2 children: Replaced by inorder successor; root pointer must be updated cleanly."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Reconstructing Binary Tree from Traversals",
                        "Inorder: D B E A F C. Preorder: A B D E C F. Reconstruct tree and find Postorder.",
                        [
                            "Step 1: Root is first element of Preorder: 'A'.",
                            "Step 2: Inorder partition around A: Left subtree = {D, B, E}; Right subtree = {F, C}.",
                            "Step 3: Left subtree preorder: B D E. Root is B. Left child = D, Right child = E.",
                            "Step 4: Right subtree preorder: C F. Root is C. Inorder has F before C, so F is left child of C.",
                            "Step 5: Postorder: Left, Right, Root -> D E B F C A."
                        ],
                        "Postorder: D E B F C A."
                    ),
                    create_worked_ex(
                        "Example 2: Minimum Nodes in AVL Tree of Height 4",
                        "Find minimum nodes in an AVL tree of height h = 4 (root at height 0).",
                        [
                            "Step 1: Recurrence N_h = N_{h-1} + N_{h-2} + 1.",
                            "Step 2: Base cases: N_0 = 1 (1 node), N_1 = 2 (2 nodes).",
                            "Step 3: N_2 = N_1 + N_0 + 1 = 2 + 1 + 1 = 4.",
                            "Step 4: N_3 = N_2 + N_1 + 1 = 4 + 2 + 1 = 7.",
                            "Step 5: N_4 = N_3 + N_2 + 1 = 7 + 4 + 1 = 12 nodes."
                        ],
                        "Minimum nodes for height 4 = 12 nodes."
                    ),
                    create_worked_ex(
                        "Example 3: Leaf Node Count from Degree Counts",
                        "A binary tree has 15 nodes of degree 2, and 8 nodes of degree 1. Find the number of leaf nodes.",
                        [
                            "Step 1: State tree degree theorem: n_0 = n_2 + 1.",
                            "Step 2: Note that nodes of degree 1 (n_1) DO NOT affect leaf count!",
                            "Step 3: n_0 = 15 + 1 = 16 leaf nodes."
                        ],
                        "Leaves n_0 = n_2 + 1 = 15 + 1 = 16."
                    ),
                    create_worked_ex(
                        "Example 4: AVL Double Rotation Identification",
                        "Keys inserted in empty AVL tree: 30, 10, 20. Identify required rotation and resulting root.",
                        [
                            "Step 1: Insert 30 (root), then 10 (left child of 30).",
                            "Step 2: Insert 20 (right child of 10).",
                            "Step 3: Node 30 has BF = Height(Left) - Height(Right) = 2 - 0 = +2 (Unbalanced!).",
                            "Step 4: Imbalance path: Left child (10), then Right child (20) -> LR Imbalance.",
                            "Step 5: Apply LR double rotation: 20 becomes new root, 10 is left child, 30 is right child."
                        ],
                        "LR rotation: 20 becomes root."
                    ),
                    create_worked_ex(
                        "Example 5: BST Key Search Comparisons",
                        "Which sequence of keys CANNOT be examined when searching for key 363 in a BST: (A) 2, 252, 401, 398, 330, 344, 397, 363 (B) 924, 220, 911, 244, 898, 258, 362, 363 (C) 925, 202, 911, 240, 912, 245, 363?",
                        [
                            "Step 1: Maintain valid search interval [min, max]. Initially (-inf, +inf).",
                            "Step 2: In (C): After 911 (search left, max becomes 911), we see 240 (search right, min becomes 240). Interval is [240, 911].",
                            "Step 3: Next examined key is 912. But 912 > 911! It lies OUTSIDE the valid interval [240, 911].",
                            "Step 4: Therefore, sequence (C) is IMPOSSIBLE in a valid BST."
                        ],
                        "Sequence (C) is impossible (912 violates upper bound 911)."
                    )
                ],
                "formula_cheat_sheet": [
                    "Leaves in binary tree: n_0 = n_2 + 1",
                    "Full binary tree: L = I + 1",
                    "AVL min nodes: N_h = N_{h-1} + N_{h-2} + 1",
                    "AVL max height: ~1.44 log_2 n"
                ],
                "problem_solving_tricks": [
                    "To test if a search sequence is possible in a BST, update the [min, max] allowable range after each key. If any key falls outside the range, the sequence is impossible.",
                    "Inorder traversal of any BST is always in strictly ascending sorted order."
                ],
                "common_gate_traps": [
                    "Assuming degree 1 nodes affect the leaf count (n_0 = n_2 + 1 regardless of n_1!).",
                    "Attempting to reconstruct a general binary tree from Preorder + Postorder (Inorder is mandatory!)."
                ]
            },
            {
                "chapter_id": "pds_heaps",
                "title": "Binary Heaps & Priority Queues",
                "core_concepts": """### Binary Heaps, Priority Queues & Linear Build Time
A Binary Heap is a complete binary tree implemented efficiently as a contiguous flat array.

#### 1. Complete Binary Tree Array Indexing
For 1-based indexing:
- Root at index $1$.
- For node at index $i$:
  - Left child at $2i$.
  - Right child at $2i + 1$.
  - Parent at $\\lfloor i / 2 \\rfloor$.
- Leaves reside strictly at indices: $\\lfloor n/2 \\rfloor + 1$ to $n$.
- Zero pointer overhead; height is strictly $\\lfloor \\log_2 n \\rfloor$.

#### 2. Heap Invariant & Operations
- **Max-Heap Property**: For every node $i$ other than root, $A[\\text{Parent}(i)] \\ge A[i]$.
- **Min-Heap Property**: $A[\\text{Parent}(i)] \\le A[i]$.
- `Insert(x)`: Append to end of array, `Heapify-Up` (Percolate Up) in $O(\\log n)$ time.
- `Extract-Max()`: Replace root with last element, decrement size, `Heapify-Down` in $O(\\log n)$ time.

#### 3. Linear-Time Heap Construction ($O(n)$ Build-Heap)
Building a heap from an unordered array of $n$ elements:
- Non-leaf nodes are processed in reverse topological order: `for i = floor(n/2) down to 1 do Max-Heapify(i)`.
- Summation of work: Nodes at height $h$ take $O(h)$ steps. Number of nodes at height $h$ is $\\le \\lceil n / 2^{h+1} \\rceil$:
  $$\\sum_{h=0}^{\\lfloor \\log n \\rfloor} \\frac{n}{2^{h+1}} O(h) = \\frac{n}{2} \\sum_{h=0}^\\infty \\frac{h}{2^h} = \\frac{n}{2} \\times 2 = O(n)$$
  Thus, building a heap takes strictly $O(n)$ time, NOT $O(n \\log n)$!""",
                "professors_insight": "A favorite GATE question asks: What is the worst-case time complexity to find the MINIMUM element in a MAX-HEAP? Since the maximum is at the root, students jump to O(log n). But the minimum can be ANY of the leaf nodes! Leaves occupy indices $\\lfloor n/2 \\rfloor + 1$ to $n$ (approx $n/2$ elements). Finding the minimum among $n/2$ unsorted leaves requires linear search: strictly $\\Theta(n)$ time!",
                "formal_theorems": [
                    "Build-Heap Linearity Theorem: Sum_{i=floor(n/2) down to 1} O(h_i) = Theta(n).",
                    "Heap Leaves Theorem: In an n-element binary heap, leaf nodes occupy array indices floor(n/2) + 1 through n."
                ],
                "socratic_probe": {
                    "question": "Why does Build-Heap take O(n) while running n successive insertions takes O(n log n)?",
                    "answer": "In successive insertions, the deepest nodes (the vast majority: n/2 leaves) are pushed up through the entire tree height (log n work each -> O(n log n)). In Build-Heap, leaves take 0 work, height 1 nodes take 1 swap, and only the single root can take log n swaps. The majority of nodes do the least work, making the sum converge to O(n)."
                },
                "subtopics": [
                    {
                        "title": "Heap Sort Algorithm and In-Place Guarantee",
                        "content": "Heap Sort builds a max-heap in $O(n)$ time, then iteratively swaps root with last element and calls `Max-Heapify(1)` on the shrinking heap ($n-1$ times $\\times O(\\log n)$). Total time $= O(n \\log n)$ in all cases (best, worst, average). It sorts in-place ($O(1)$ auxiliary space) but is NOT stable."
                    },
                    {
                        "title": "d-Ary Heaps and Cache Performance",
                        "content": "In a $d$-ary heap, each node has $d$ children. Tree height reduces to $\\log_d n$, speeding up `Insert` to $O(\\log_d n)$. However, `Extract-Min` requires finding the min among $d$ children, taking $O(d \\log_d n)$. Optimal for algorithms like Dijkstra where decrease-key operations dominate."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "A[1..n]", "meaning": "Array representation of binary heap", "domain": "Priority Queues"},
                    {"symbol": "h", "meaning": "Height of node in heap", "domain": "[0, \\lfloor \\log_2 n \\rfloor]"}
                ],
                "edge_cases": [
                    "Search in Heap: Binary heaps are not search trees; finding arbitrary key takes O(n) time.",
                    "Single Element Heap: Trivially satisfies max-heap and min-heap properties."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Array Representation of Max-Heap after Insertion",
                        "Given max-heap: [50, 30, 40, 10, 20, 35]. Insert key 45 and show array representation.",
                        [
                            "Step 1: Append 45 at end: Index 7 (child of Index 3: 40).",
                            "Step 2: Heapify-up: Compare 45 with parent A[3] = 40. Since 45 > 40, swap.",
                            "  Heap becomes: [50, 30, 45, 10, 20, 35, 40].",
                            "Step 3: Compare 45 with root A[1] = 50. Since 45 < 50, stop.",
                            "Step 4: Final array: [50, 30, 45, 10, 20, 35, 40]."
                        ],
                        "Result: [50, 30, 45, 10, 20, 35, 40]."
                    ),
                    create_worked_ex(
                        "Example 2: Time Complexity to Find Min Element in Max-Heap",
                        "What is the worst-case time complexity to find the minimum element in an n-element Max-Heap?",
                        [
                            "Step 1: In a max-heap, parent is greater than children.",
                            "Step 2: The minimum element MUST be at one of the leaf nodes.",
                            "Step 3: In an n-element heap, leaves occupy indices from floor(n/2) + 1 to n.",
                            "Step 4: Number of leaf nodes = ceil(n/2).",
                            "Step 5: The leaves are completely unsorted among themselves.",
                            "Step 6: Finding the minimum among ceil(n/2) elements requires scanning all of them: Theta(n) time."
                        ],
                        "Theta(n) time (must scan all leaf nodes)."
                    ),
                    create_worked_ex(
                        "Example 3: Extract-Max Operation Trace",
                        "Perform Extract-Max on heap: [50, 30, 45, 10, 20, 35, 40].",
                        [
                            "Step 1: Max element is root (50). Replace root with last element (40).",
                            "  Array: [40, 30, 45, 10, 20, 35]. Heap size = 6.",
                            "Step 2: Heapify-down from root (40): Children are left A[2]=30, right A[3]=45. Largest child is 45.",
                            "Step 3: Since 45 > 40, swap 40 with 45. Array: [45, 30, 40, 10, 20, 35].",
                            "Step 4: Check node at index 3 (40): Left child A[6]=35. Since 40 > 35, heap property satisfied.",
                            "Step 5: Result: [45, 30, 40, 10, 20, 35]."
                        ],
                        "Result: [45, 30, 40, 10, 20, 35]."
                    ),
                    create_worked_ex(
                        "Example 4: Counting Comparisons in Build-Heap",
                        "Show that Build-Heap on array of size 7 takes at most 11 comparisons.",
                        [
                            "Step 1: Nodes at height 1 are indices 3, 2, 1.",
                            "Step 2: Index 3 has 2 children (2 comparisons to find max child + 1 comparison with parent = at most 2 swaps/comps).",
                            "Step 3: Summing across all levels: Total comparisons bounded by 2n = 14.",
                            "Step 4: Build-Heap is strictly O(n)."
                        ],
                        "Build-Heap takes strictly O(n) comparisons."
                    ),
                    create_worked_ex(
                        "Example 5: Finding k-th Largest Element using Heap",
                        "Find optimal time complexity to find k-th largest element in stream of n numbers.",
                        [
                            "Step 1: Maintain a MIN-HEAP of size k.",
                            "Step 2: For each incoming number: If number > min-heap root, replace root and heapify.",
                            "Step 3: Cost per element = O(log k).",
                            "Step 4: Total time for n elements = O(n log k). Space = O(k)."
                        ],
                        "O(n log k) time using min-heap of size k."
                    )
                ],
                "formula_cheat_sheet": [
                    "Parent(i) = floor(i / 2)",
                    "Left(i) = 2i, Right(i) = 2i + 1",
                    "Leaves: floor(n/2) + 1 to n",
                    "Build-Heap: O(n) time",
                    "Insert / Extract: O(log n)"
                ],
                "problem_solving_tricks": [
                    "To find the k-th largest element, use a MIN-heap of size k. To find k-th smallest, use a MAX-heap of size k.",
                    "Finding minimum in max-heap is O(n), NOT O(log n)!"
                ],
                "common_gate_traps": [
                    "Believing Build-Heap takes O(n log n) time (it takes strictly linear O(n) time!).",
                    "Confusing 0-based indexing (Left = 2i + 1) with 1-based indexing (Left = 2i)."
                ]
            }
        ]
    }

def get_algo_notes():
    return {
        "subject_id": "algorithms",
        "subject_name": "Algorithms",
        "code": "ALGO",
        "weightage": "8-10 Marks",
        "overview": "Algorithms is the mathematical study of computational efficiency. An IIT professor approaches algorithm design through rigorous invariants: asymptotic asymptotic bounds, divide-and-conquer recurrences, the greedy choice property, optimal substructure in dynamic programming, and spectral graph shortest paths.",
        "textbook_sources": [
            "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein (CLRS) - Introduction to Algorithms (4th Ed)",
            "Jon Kleinberg & Éva Tardos - Algorithm Design"
        ],
        "chapters": [
            {
                "chapter_id": "algo_asymptotic",
                "title": "Asymptotic Analysis & Recurrence Relations",
                "core_concepts": """### Asymptotic Notation & Mathematical Recurrences
Asymptotic analysis characterizes algorithm growth rates independent of machine architecture or hardware constants.

#### 1. Formal Definitions of Asymptotic Notations
For non-negative functions $f(n), g(n)$:
- **Big-O (Asymptotic Upper Bound)**:
  $$f(n) = O(g(n)) \\iff \\exists c > 0, n_0 > 0 \\text{ s.t. } 0 \\le f(n) \\le c \\cdot g(n), \\; \\forall n \\ge n_0$$
- **Big-$\\Omega$ (Asymptotic Lower Bound)**:
  $$f(n) = \\Omega(g(n)) \\iff \\exists c > 0, n_0 > 0 \\text{ s.t. } 0 \\le c \\cdot g(n) \\le f(n), \\; \\forall n \\ge n_0$$
- **Big-$\\Theta$ (Asymptotically Tight Bound)**:
  $$f(n) = \\Theta(g(n)) \\iff f(n) = O(g(n)) \\land f(n) = \\Omega(g(n))$$
- **Little-$o$ (Strict Upper Bound)**: $\\lim_{n \\to \\infty} \\frac{f(n)}{g(n)} = 0$.
- **Little-$\\omega$ (Strict Lower Bound)**: $\\lim_{n \\to \\infty} \\frac{f(n)}{g(n)} = \\infty$.

#### 2. Master Theorem for Divide-and-Conquer Recurrences
For recurrences of the form $T(n) = a T(n/b) + f(n)$ where $a \\ge 1, b > 1$:
Compare $f(n)$ with the watershed function $n^{\\log_b a}$:
- **Case 1**: $f(n) = O(n^{\\log_b a - \\epsilon})$ for $\\epsilon > 0 \\implies T(n) = \\Theta(n^{\\log_b a})$.
- **Case 2**: $f(n) = \\Theta(n^{\\log_b a} \\log^k n)$ for $k \\ge 0 \\implies T(n) = \\Theta(n^{\\log_b a} \\log^{k+1} n)$.
- **Case 3**: $f(n) = \\Omega(n^{\\log_b a + \\epsilon})$ for $\\epsilon > 0$, AND regularity condition holds ($a f(n/b) \\le c f(n)$ for $c < 1$) $\\implies T(n) = \\Theta(f(n))$.
- **Akra-Bazzi Intuition**: Extends Master theorem to non-uniform splits like $T(n) = T(n/3) + T(2n/3) + O(n) \\implies \\Theta(n \\log n)$.""",
                "professors_insight": "Master Theorem FAILS if the gap between $f(n)$ and $n^{\\log_b a}$ is not polynomial. For example, in $T(n) = 2T(n/2) + n / \\log n$, $n^{\\log_2 2} = n$. The difference between $n$ and $n/\\log n$ is logarithmic, NOT polynomial ($n^\\epsilon$). Case 1 does NOT apply! You must solve this via recursion tree: $T(n) = \\Theta(n \\log \\log n)$.",
                "formal_theorems": [
                    "Master Theorem (CLRS Theorem 4.1): Formal 3-case asymptotic classification for divide-and-conquer recurrences.",
                    "Akra-Bazzi Theorem: For T(x) = sum a_i T(b_i x) + g(x), T(x) = Theta(x^p (1 + int_1^x g(u)/u^{p+1} du)) where sum a_i b_i^p = 1."
                ],
                "socratic_probe": {
                    "question": "Can f(n) = O(g(n)) and f(n) = Omega(g(n)) hold simultaneously if f(n) is not equal to g(n)?",
                    "answer": "Yes! For example, f(n) = 2n + 5 and g(n) = n. Here f(n) <= 3 g(n) (so f = O(g)) and f(n) >= 1 g(n) (so f = Omega(g)). Hence, f(n) = Theta(g(n)). Constant factor differences do not affect asymptotic equality."
                },
                "subtopics": [
                    {
                        "title": "Recursion Tree Method for Non-Uniform Recurrences",
                        "content": "When subproblems have unequal sizes, e.g. $T(n) = T(n/3) + T(2n/3) + cn$: Root work is $cn$. Level 1 work: $c(n/3) + c(2n/3) = cn$. Level 2 work: $cn$. Every full level contributes exactly $cn$. The shortest path to a leaf is $\\log_3 n$; the longest path is $\\log_{3/2} n$. Total work is bounded tightly by $\\Theta(n \\log n)$."
                    },
                    {
                        "title": "Asymptotic Hierarchy of Common Functions",
                        "content": "Standard growth hierarchy (slowest to fastest): $O(1) \\subset O(\\log \\log n) \\subset O(\\log n) \\subset O(\\sqrt{n}) \\subset O(n) \\subset O(n \\log n) \\subset O(n^2) \\subset O(2^n) \\subset O(n!) \\subset O(n^n)$. Notice $2^{\\log_2 n} = n$, while $n^{\\log \\log n}$ grows super-polynomially but sub-exponentially."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "O, \\Omega, \\Theta", "meaning": "Upper, lower, and tight asymptotic bounds", "domain": "Complexity"},
                    {"symbol": "n^{\\log_b a}", "meaning": "Watershed function in Master Theorem", "domain": "Recurrences"}
                ],
                "edge_cases": [
                    "Logarithmic gaps in Master Theorem: T(n) = 2T(n/2) + n log n is Case 2 (k=1) => Theta(n log^2 n). But T(n) = 2T(n/2) + n / log n cannot use Case 1!",
                    "Transitivity: f = O(g) and g = O(h) implies f = O(h)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Master Theorem Case 2 with Logarithmic Factor",
                        "Solve the recurrence T(n) = 4 T(n/2) + n^2 log n.",
                        [
                            "Step 1: Identify parameters: a = 4, b = 2, f(n) = n^2 log n.",
                            "Step 2: Compute watershed function: n^{log_b a} = n^{log_2 4} = n^2.",
                            "Step 3: Compare f(n) with n^{log_b a}: f(n) = n^2 log^1 n.",
                            "Step 4: Matches Case 2 with k = 1.",
                            "Step 5: T(n) = Theta(n^{log_b a} * log^{k+1} n) = Theta(n^2 log^2 n)."
                        ],
                        "T(n) = Theta(n^2 log^2 n)."
                    ),
                    create_worked_ex(
                        "Example 2: Master Theorem Inapplicable (Change of Variables)",
                        "Solve T(n) = T(sqrt(n)) + 1.",
                        [
                            "Step 1: Substitute m = log2(n), so n = 2^m. Then sqrt(n) = 2^{m/2}.",
                            "Step 2: Define S(m) = T(2^m). Recurrence becomes: S(m) = S(m/2) + 1.",
                            "Step 3: Master theorem on S(m): a = 1, b = 2, f(m) = 1. m^{log_2 1} = m^0 = 1.",
                            "  Matches Case 2 (k = 0): S(m) = Theta(log m).",
                            "Step 4: Substitute back m = log2(n): T(n) = Theta(log(log n))."
                        ],
                        "T(n) = Theta(log log n)."
                    ),
                    create_worked_ex(
                        "Example 3: Sorting Function Growth Rates",
                        "Order functions from slowest to fastest: f1 = 2^n, f2 = n^{log n}, f3 = n!, f4 = (log n)^n.",
                        [
                            "Step 1: f2 = n^{log n} = 2^{(log n)^2} (super-polynomial, sub-exponential).",
                            "Step 2: f1 = 2^n (exponential).",
                            "Step 3: f4 = (log n)^n = 2^{n log log n} (super-exponential).",
                            "Step 4: f3 = n! approx (n/e)^n = 2^{n log n} (super-exponential, faster than (log n)^n).",
                            "Step 5: Correct ordering: f2 < f1 < f4 < f3."
                        ],
                        "f2 < f1 < f4 < f3."
                    ),
                    create_worked_ex(
                        "Example 4: Recursion Tree for Non-Uniform Split",
                        "Solve T(n) = T(n/4) + T(3n/4) + cn.",
                        [
                            "Step 1: Root work = cn.",
                            "Step 2: Level 1: c(n/4) + c(3n/4) = cn.",
                            "Step 3: Level 2: c(n/16) + 2c(3n/16) + c(9n/16) = cn.",
                            "Step 4: Every level sums to cn.",
                            "Step 5: Depth of tree is bounded by longest path log_{4/3} n = Theta(log n).",
                            "Step 6: Total work = cn * Theta(log n) = Theta(n log n)."
                        ],
                        "T(n) = Theta(n log n)."
                    ),
                    create_worked_ex(
                        "Example 5: Rigorous Big-O Constant Identification",
                        "Prove 3n^2 + 5n + 2 = O(n^2) by finding explicit constants c and n0.",
                        [
                            "Step 1: For all n >= 1: 5n <= 5n^2 and 2 <= 2n^2.",
                            "Step 2: 3n^2 + 5n + 2 <= 3n^2 + 5n^2 + 2n^2 = 10 n^2.",
                            "Step 3: Thus, choose c = 10, n0 = 1.",
                            "Step 4: 0 <= 3n^2 + 5n + 2 <= 10 n^2 for all n >= 1.",
                            "Step 5: Q.E.D. By definition, 3n^2 + 5n + 2 = O(n^2)."
                        ],
                        "c = 10, n0 = 1."
                    )
                ],
                "formula_cheat_sheet": [
                    "Master Case 1: T(n) = Theta(n^{log_b a})",
                    "Master Case 2: T(n) = Theta(n^{log_b a} * log^{k+1} n)",
                    "Master Case 3: T(n) = Theta(f(n))",
                    "T(n) = T(sqrt(n)) + 1 => Theta(log log n)"
                ],
                "problem_solving_tricks": [
                    "Take logarithms when comparing complex growth rates: f < g iff log f < log g.",
                    "Use change of variables m = log n to solve recurrences with square roots T(sqrt(n))."
                ],
                "common_gate_traps": [
                    "Applying Master Theorem Case 1 when the difference is non-polynomial (e.g. n / log n).",
                    "Assuming 2^{2n} = O(2^n). (It is NOT: 2^{2n} = 4^n, which grows infinitely faster than 2^n!)."
                ]
            },
            {
                "chapter_id": "algo_divide_conquer",
                "title": "Divide & Conquer: Sorting & Inversion Counting",
                "core_concepts": """### Divide and Conquer: Merge Sort, Quick Sort & Medians
Divide and conquer partitions a problem into smaller disjoint subproblems, solves them recursively, and combines results.

#### 1. Merge Sort & Inversion Counting
- $T(n) = 2T(n/2) + \\Theta(n) \\implies \\Theta(n \\log n)$ in ALL cases (best, worst, average).
- Auxiliary space $= \\Theta(n)$ (requires merge buffer).
- **Inversion Count**: An inversion is a pair $(i, j)$ such that $i < j$ and $A[i] > A[j]$.
  - Maximum inversions in array of size $n$: $\\binom{n}{2} = \\frac{n(n-1)}{2}$ (reversed array).
  - Computed in $O(n \\log n)$ time by augmenting Merge Sort: when merging left array $L$ and right array $R$, if $R[j] < L[i]$, exactly $(\\text{mid} - i + 1)$ inversions are counted!

#### 2. Quick Sort & Partitioning Dynamics
- **Lomuto vs Hoare Partition**: Hoare partition takes fewer swaps ($O(n/6)$ on average) than Lomuto.
- **Complexity**:
  - Best / Average Case: $T(n) = 2T(n/2) + O(n) \\implies \\Theta(n \\log n)$.
  - Worst Case: Partition is unbalanced ($0$ and $n-1$ elements): $T(n) = T(n-1) + O(n) \\implies \\Theta(n^2)$.
- **Randomized Quick Sort**: Chooses pivot uniformly at random; expected running time is strictly $O(n \\log n)$ for ANY input.

#### 3. Comparison-Based Sorting Lower Bound
- Any comparison-based sorting algorithm can be modeled as a binary decision tree.
- A permutation of $n$ distinct keys has $n!$ possible sorted orders (leaves $L \\ge n!$).
- A binary tree of height $h$ has at most $2^h$ leaves:
  $$2^h \\ge n! \\implies h \\ge \\log_2(n!) = \\Omega(n \\log n) \\quad (\\text{via Stirling's approx } n! \\approx (n/e)^n)$$
  Hence, NO comparison-based sort can beat $\\Omega(n \\log n)$ in the worst case.""",
                "professors_insight": "In GATE, professors often ask about the number of comparisons in Quick Sort when the array is ALREADY sorted. If the pivot is chosen as the first or last element, sorted input produces the WORST-CASE behavior ($O(n^2)$ time with $\\frac{n(n-1)}{2}$ comparisons!). However, if the pivot is chosen as the median or randomized, sorted input runs in $O(n \\log n)$.",
                "formal_theorems": [
                    "Comparison Sorting Lower Bound Theorem: Any comparison-based sorting algorithm requires Omega(n log n) comparisons in the worst case.",
                    "Quick Sort Average Case Invariant: Expected comparisons E[C] = 2n ln n approx 1.386 n log_2 n."
                ],
                "socratic_probe": {
                    "question": "Can an array be sorted in O(n) time without violating the Omega(n log n) lower bound?",
                    "answer": "YES! Non-comparison-based sorting algorithms like Counting Sort, Radix Sort, and Bucket Sort operate in O(n) time when elements are integers within a bounded range. They do NOT violate the lower bound because they inspect bit patterns rather than comparing keys."
                },
                "subtopics": [
                    {
                        "title": "Median-of-Medians Linear Selection Algorithm",
                        "content": "Finding the $k$-th smallest element in deterministic $O(n)$ time: 1. Divide $n$ elements into groups of 5. 2. Find median of each group. 3. Recursively find median-of-medians $x$. 4. Partition around $x$. Guarantees at least $30\\%$ of elements are discarded in each round: $T(n) \\le T(n/5) + T(7n/10) + O(n) \\implies O(n)$."
                    },
                    {
                        "title": "External Merge Sort for Large Datasets",
                        "content": "When data exceeds RAM size $M$: 1. Create sorted runs of size $M$ in memory. 2. Perform multi-way merge using a min-heap of size $k$ over $k = \\lceil N / M \\rceil$ runs. Total I/O passes $= O(\\log_k(N/M))$."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "h", "meaning": "Height of decision tree", "domain": "\\mathbb{N}"},
                    {"symbol": "L", "meaning": "Number of leaves in decision tree (n!)", "domain": "\\mathbb{N}"}
                ],
                "edge_cases": [
                    "All elements identical in Quick Sort: Naive Lomuto partition degrades to O(n^2); 3-way partition (Dutch National Flag) handles identical elements in O(n).",
                    "Merge Sort Stability: Merge Sort is stable iff when L[i] == R[j], left element L[i] is chosen first."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Inversion Count in Permutation",
                        "Compute the number of inversions in array A = [4, 1, 3, 2].",
                        [
                            "Step 1: Check pairs (i, j) with i < j and A[i] > A[j]:",
                            "  Pair (4, 1): 4 > 1 (Inversion 1).",
                            "  Pair (4, 3): 4 > 3 (Inversion 2).",
                            "  Pair (4, 2): 4 > 2 (Inversion 3).",
                            "  Pair (3, 2): 3 > 2 (Inversion 4).",
                            "Step 2: Pairs (1, 3), (1, 2) are in order.",
                            "Step 3: Total inversions = 4."
                        ],
                        "Total inversions = 4."
                    ),
                    create_worked_ex(
                        "Example 2: Decision Tree Height for n = 4 Elements",
                        "Find minimum comparisons required in the worst case to sort 4 elements.",
                        [
                            "Step 1: Number of permutations L = 4! = 24.",
                            "Step 2: Binary decision tree of height h has 2^h >= 24.",
                            "Step 3: 2^4 = 16 < 24. 2^5 = 32 >= 24.",
                            "Step 4: Minimum comparisons h = ceil(log2(24)) = 5 comparisons."
                        ],
                        "ceil(log2(24)) = 5 comparisons."
                    ),
                    create_worked_ex(
                        "Example 3: Quick Sort Comparisons on Sorted Array",
                        "How many comparisons does standard Quick Sort (pivot = last element) perform on an already sorted array of size n = 5?",
                        [
                            "Step 1: Last element is chosen as pivot. Since array is sorted, it is the maximum.",
                            "Step 2: Partition compares pivot with remaining n-1 elements (4 comparisons). Unbalanced partition: [4 elements] and [0 elements].",
                            "Step 3: Recurrence: C(n) = C(n-1) + (n - 1).",
                            "Step 4: For n = 5: C(5) = 4 + 3 + 2 + 1 = 10 comparisons.",
                            "Step 5: General formula = n(n - 1) / 2 = 5(4)/2 = 10."
                        ],
                        "10 comparisons (n(n-1)/2)."
                    ),
                    create_worked_ex(
                        "Example 4: Counting Sort Auxiliary Space",
                        "Sort n elements with values in range [0, k]. What is time and auxiliary space complexity?",
                        [
                            "Step 1: Frequency array of size k + 1 takes O(k) space.",
                            "Step 2: Output array of size n takes O(n) space.",
                            "Step 3: Total auxiliary space = O(n + k).",
                            "Step 4: Running time = O(n + k). Optimal when k = O(n)."
                        ],
                        "Time: O(n + k), Space: O(n + k)."
                    ),
                    create_worked_ex(
                        "Example 5: Median-of-Medians Group Size Choice",
                        "Why does the Median-of-Medians algorithm use groups of 5 rather than groups of 3?",
                        [
                            "Step 1: With groups of 3, recurrence is T(n) <= T(n/3) + T(2n/3) + O(n).",
                            "Step 2: In groups of 3: 1/3 + 2/3 = 1. Recurrence evaluates to O(n log n), losing linearity!",
                            "Step 3: With groups of 5: T(n) <= T(n/5) + T(7n/10) + O(n).",
                            "Step 4: Since 1/5 + 7/10 = 9/10 < 1, the sum converges geometrically to O(n)."
                        ],
                        "Groups of 5 ensures sum of fractions 1/5 + 7/10 = 0.9 < 1, yielding O(n)."
                    )
                ],
                "formula_cheat_sheet": [
                    "Max inversions: n(n - 1) / 2",
                    "Decision tree height: ceil(log_2(n!)) = Omega(n log n)",
                    "Merge sort: Theta(n log n) in all cases",
                    "Quick sort worst case: Theta(n^2)"
                ],
                "problem_solving_tricks": [
                    "Number of inversions equals the number of adjacent swaps needed to sort an array via Bubble Sort.",
                    "To make Quick Sort resistant to sorted inputs, choose pivot as median-of-three or randomize pivot choice."
                ],
                "common_gate_traps": [
                    "Assuming Quick Sort is faster on sorted arrays (without randomized pivot, it runs in worst-case O(n^2)!).",
                    "Claiming non-comparison sorts violate the Omega(n log n) lower bound (they operate outside the comparison model!)."
                ]
            },
            {
                "chapter_id": "algo_greedy",
                "title": "Greedy Algorithms: Huffman, Knapsack & Matroids",
                "core_concepts": """### Greedy Strategy & Proof of Optimality
A greedy algorithm builds a solution piece-by-piece, always choosing the locally optimal choice at each step.

#### 1. Conditions for Greedy Optimality
A greedy algorithm yields a globally optimal solution if and only if the problem exhibits:
1. **Greedy Choice Property**: A globally optimal solution can be arrived at by making locally optimal (greedy) choices without retracting.
2. **Optimal Substructure**: An optimal solution to the problem contains within it optimal solutions to subproblems.
- Proof Technique: **Exchange Argument** (show that substituting any alternative choice with the greedy choice does not degrade solution quality).

#### 2. Classic Greedy Algorithms
- **Activity Selection (Interval Scheduling)**:
  - Sort activities by **Finish Time** $f_i$ ascending. Greedily pick earliest finishing compatible activity.
  - Optimal in $O(n \\log n)$ time.
- **Fractional Knapsack**:
  - Sort items by value-to-weight ratio $v_i / w_i$ descending. Fill knapsack greedily.
  - Optimal in $O(n \\log n)$ time. (Note: 0/1 Knapsack fails greedy!).
- **Huffman Coding (Optimal Prefix-Free Codes)**:
  - Full binary tree where characters reside at leaves.
  - Repeatedly merge two lowest frequency subtrees using min-heap in $O(n \\log n)$ time.
  - Average bits per character: $L_{\\text{avg}} = \\sum p_i l_i \\ge H(X)$ (Shannon's Entropy).""",
                "professors_insight": "In Huffman coding questions, GATE test setters frequently ask for the number of internal nodes in the tree, or the length of the longest codeword. A Huffman tree is a STRICT binary tree: every internal node has exactly 2 children! For $n$ characters (leaves), there are strictly $n - 1$ internal nodes, and total tree nodes $= 2n - 1$.",
                "formal_theorems": [
                    "Huffman Optimality Theorem: Huffman algorithm produces a prefix-free code with minimal expected codeword length sum p_i l_i.",
                    "Matroid Greedy Theorem: A greedy algorithm guarantees global optimality for any optimization problem over a weighted matroid (E, I)."
                ],
                "socratic_probe": {
                    "question": "Why does the Greedy choice strategy succeed for Fractional Knapsack but fail for 0/1 Knapsack?",
                    "answer": "Fractional Knapsack allows taking fractions of items, guaranteeing 100% capacity utilization with highest value-density items. In 0/1 Knapsack, taking a high value-density item can leave unused slack capacity that cannot be filled, leading to suboptimal total value (requires Dynamic Programming)."
                },
                "subtopics": [
                    {
                        "title": "Prefix-Free Codes and Kraft-McMillan Inequality",
                        "content": "A prefix-free code ensures no codeword is a prefix of another, enabling instantaneous unambiguous decoding without delimiters. Kraft's Inequality states that a prefix code with codeword lengths $l_1, \\dots, l_n$ over alphabet $D$ exists iff $\\sum D^{-l_i} \\le 1$."
                    },
                    {
                        "title": "Job Sequencing with Deadlines",
                        "content": "Each job has profit $p_i$ and integer deadline $d_i$. Sort jobs by profit descending. Assign each job to the latest available slot $\\le d_i$. Optimized via Disjoint Set Union (DSU) to $O(n \\alpha(n))$ time."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "f_i", "meaning": "Finish time of activity i", "domain": "Scheduling"},
                    {"symbol": "p_i / w_i", "meaning": "Value-to-weight density ratio", "domain": "Knapsack"},
                    {"symbol": "H(X)", "meaning": "Shannon Entropy lower bound on compression", "domain": "Information Theory"}
                ],
                "edge_cases": [
                    "Tie-breaking in Huffman: Different tie-breaking produces different tree shapes, but ALL valid Huffman trees have IDENTICAL total weighted path length!",
                    "Activity Selection sorting trap: Sorting by start time or duration fails to find optimal schedule; must sort by FINISH TIME."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Huffman Coding Tree Construction",
                        "Characters with frequencies: a: 0.40, b: 0.20, c: 0.15, d: 0.15, e: 0.10. Build Huffman tree and find average bits per character.",
                        [
                            "Step 1: Merge lowest two: e(0.10) + c(0.15) = N1(0.25) or e(0.10) + d(0.15) = N1(0.25).",
                            "  Merge e(0.10) + d(0.15) -> N1(0.25). Frequencies: {a:0.40, b:0.20, c:0.15, N1:0.25}.",
                            "Step 2: Merge lowest two: c(0.15) + b(0.20) -> N2(0.35). Frequencies: {a:0.40, N1:0.25, N2:0.35}.",
                            "Step 3: Merge lowest two: N1(0.25) + N2(0.35) -> N3(0.60). Frequencies: {a:0.40, N3:0.60}.",
                            "Step 4: Merge remaining: a(0.40) + N3(0.60) -> Root(1.00).",
                            "Step 5: Codeword lengths: a: 1 bit, b: 3 bits, c: 3 bits, d: 3 bits, e: 3 bits.",
                            "Step 6: Average bits = sum p_i * l_i = (0.40 * 1) + (0.20 * 3) + (0.15 * 3) + (0.15 * 3) + (0.10 * 3) = 0.40 + 0.60 + 0.45 + 0.45 + 0.30 = 2.20 bits/char."
                        ],
                        "Average length = 2.20 bits per character."
                    ),
                    create_worked_ex(
                        "Example 2: Fractional Knapsack Optimization",
                        "Knapsack capacity W = 50 kg. Items (Value, Weight): I1(60, 10), I2(100, 20), I3(120, 30). Compute maximum profit.",
                        [
                            "Step 1: Compute value densities v_i / w_i:",
                            "  I1: 60 / 10 = 6 Rs/kg.",
                            "  I2: 100 / 20 = 5 Rs/kg.",
                            "  I3: 120 / 30 = 4 Rs/kg.",
                            "Step 2: Pick item 1: take all 10 kg (profit = 60). Remaining capacity = 50 - 10 = 40 kg.",
                            "Step 3: Pick item 2: take all 20 kg (profit = 100). Remaining capacity = 40 - 20 = 20 kg.",
                            "Step 4: Pick item 3: take fraction (20 / 30) of item 3: profit = (20/30) * 120 = 80.",
                            "Step 5: Total profit = 60 + 100 + 80 = 240."
                        ],
                        "Max profit = 240."
                    ),
                    create_worked_ex(
                        "Example 3: Activity Selection Max Compatible Set",
                        "Activities with (Start, Finish): A1(1, 4), A2(3, 5), A3(0, 6), A4(5, 7), A5(3, 9), A6(5, 9), A7(6, 10), A8(8, 11), A9(8, 12), A10(2, 14), A11(12, 16). Find max activities.",
                        [
                            "Step 1: Sorted by finish time: A1(4), A2(5), A3(6), A4(7), A5(9), A6(9), A7(10), A8(11), A9(12), A10(14), A11(16).",
                            "Step 2: Pick A1 (finish 4).",
                            "Step 3: Compatible after 4 is A4 (start 5, finish 7).",
                            "Step 4: Compatible after 7 is A8 (start 8, finish 11).",
                            "Step 5: Compatible after 11 is A11 (start 12, finish 16).",
                            "Step 6: Maximum compatible activities = {A1, A4, A8, A11} = 4 activities."
                        ],
                        "Maximum 4 activities can be scheduled."
                    ),
                    create_worked_ex(
                        "Example 4: Internal Nodes in Huffman Tree",
                        "A text file contains 16 distinct characters. How many internal nodes are in the corresponding Huffman tree?",
                        [
                            "Step 1: Huffman tree is a strict full binary tree.",
                            "Step 2: Distinct characters are the leaves: L = 16.",
                            "Step 3: Full binary tree theorem: Internal nodes I = L - 1.",
                            "Step 4: I = 16 - 1 = 15 internal nodes."
                        ],
                        "Exactly 15 internal nodes."
                    ),
                    create_worked_ex(
                        "Example 5: Counterexample to Greedy 0/1 Knapsack",
                        "Provide an instance where greedy by value density fails for 0/1 Knapsack.",
                        [
                            "Step 1: Knapsack capacity W = 50. Items: I1(value 60, weight 10, density 6), I2(value 100, weight 30, density 3.33), I3(value 120, weight 30, density 4).",
                            "Step 2: Greedy picks I1 (weight 10, profit 60). Remaining capacity = 40. Then picks I3 (weight 30, profit 120). Total = 180 (weight 40).",
                            "Step 3: But taking I2 + I3 gives weight 30 + 30 = 60 (exceeds W).",
                            "Step 4: Better combination: I2 + I3 if W was 60. For W = 50, consider I1(60, 20, d=3), I2(100, 50, d=2). Greedy picks I1 (profit 60), but optimal is I2 (profit 100). Greedy fails!"
                        ],
                        "Greedy by density fails for 0/1 knapsack."
                    )
                ],
                "formula_cheat_sheet": [
                    "Huffman internal nodes: n - 1",
                    "Total Huffman tree nodes: 2n - 1",
                    "Average codeword length: sum p_i * l_i",
                    "Fractional knapsack: Greedy by v_i / w_i"
                ],
                "problem_solving_tricks": [
                    "In Huffman coding, the sum of frequencies of all internal nodes equals the weighted path length (average length * total frequency)!",
                    "Activity Selection must ALWAYS sort by FINISH time, never start time."
                ],
                "common_gate_traps": [
                    "Applying greedy strategy to 0/1 Knapsack (must use Dynamic Programming!).",
                    "Assuming different Huffman tie-breaks yield different average bit lengths (average length is always IDENTICAL!)."
                ]
            },
            {
                "chapter_id": "algo_dp",
                "title": "Dynamic Programming: Knapsack, LCS & Matrix Chains",
                "core_concepts": """### Dynamic Programming: Principle of Optimality
Dynamic Programming solves problems with **Overlapping Subproblems** and **Optimal Substructure** by memoizing or tabulating intermediate subproblem solutions.

#### 1. 0/1 Knapsack Problem
- Recurrence for item $i$ and remaining capacity $w$:
  $$DP[i][w] = \\begin{cases} DP[i-1][w] & \\text{if } w_i > w \\\\ \\max(DP[i-1][w], \\; v_i + DP[i-1][w - w_i]) & \\text{if } w_i \\le w \\end{cases}$$
- **Time Complexity**: $\\Theta(n W)$.
- **Pseudo-Polynomial Time**: The input size of $W$ is $\\log_2 W$ bits. Since $2^{\\log W} = W$, the algorithm is polynomial in the magnitude of $W$, but **exponential** in input bit length. 0/1 Knapsack is NP-Complete!

#### 2. Longest Common Subsequence (LCS)
- Recurrence for strings $X[1..m]$ and $Y[1..n]$:
  $$LCS[i][j] = \\begin{cases} 0 & \\text{if } i=0 \\lor j=0 \\\\ LCS[i-1][j-1] + 1 & \\text{if } X[i] == Y[j] \\\\ \\max(LCS[i-1][j], \\; LCS[i][j-1]) & \\text{if } X[i] \\ne Y[j] \\end{cases}$$
- Time: $\\Theta(m n)$; Space: $\\Theta(m n)$ (optimizable to $O(\\min(m, n))$ space).

#### 3. Matrix Chain Multiplication (MCM)
- Optimal parenthesization of $A_1 A_2 \\dots A_n$ where $A_i$ has dimension $d_{i-1} \\times d_i$:
  $$m[i, j] = \\begin{cases} 0 & \\text{if } i = j \\\\ \\min_{i \\le k < j} \\left\\{ m[i, k] + m[k+1, j] + d_{i-1} d_k d_j \\right\\} & \\text{if } i < j \\end{cases}$$
- Evaluated diagonally by chain length. Time: $\\Theta(n^3)$; Space: $\\Theta(n^2)$.""",
                "professors_insight": "A classic theoretical question in GATE: Why is 0/1 Knapsack classified as NP-Complete if the DP table takes $O(n W)$ time? Because $W$ is an integer numeric value. An algorithm whose complexity is polynomial in the numeric value of an input (rather than its bit representation length) is called Pseudo-Polynomial. If $W = 2^{64}$, $O(n W)$ requires billions of years to run!",
                "formal_theorems": [
                    "Bellman's Principle of Optimality: An optimal policy has the property that whatever the initial state and decision are, the remaining decisions must constitute an optimal policy with regard to the state resulting from the first decision.",
                    "LCS Substructure Theorem: If X_m = Y_n, then LCS(X_m, Y_n) = LCS(X_{m-1}, Y_{n-1}) + X_m."
                ],
                "socratic_probe": {
                    "question": "Can the space complexity of the LCS length problem be reduced to O(min(m, n))?",
                    "answer": "Yes! Notice that computing row i in the DP table only requires elements from row i - 1 and the current row i. We only need two rows of size n at any time. By letting n be the smaller string length, space reduces from O(mn) to O(min(m, n))."
                },
                "subtopics": [
                    {
                        "title": "Bellman-Ford Algorithm as Dynamic Programming",
                        "content": "Bellman-Ford finds single-source shortest paths in graphs with negative edge weights: $D[k][v] = \\min(D[k-1][v], \\min_u(D[k-1][u] + w(u, v)))$. Relaxes all $|E|$ edges $|V|-1$ times. Running an extra $|V|$-th iteration detects negative weight cycles in $O(V E)$ time."
                    },
                    {
                        "title": "Floyd-Warshall All-Pairs Shortest Path",
                        "content": "Computes shortest paths between all pairs using intermediate vertices $\\{1..k\\}$: $D^{(k)}[i][j] = \\min(D^{(k-1)}[i][j], D^{(k-1)}[i][k] + D^{(k-1)}[k][j])$. Time complexity $\\Theta(V^3)$ in 3 nested loops."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "DP[i][w]", "meaning": "Maximum value with first i items and capacity w", "domain": "Knapsack"},
                    {"symbol": "m[i, j]", "meaning": "Minimum scalar multiplications for chain A_i ... A_j", "domain": "MCM"}
                ],
                "edge_cases": [
                    "Negative capacity or weights: 0/1 Knapsack requires positive integer capacities.",
                    "Negative cycles in Floyd-Warshall: Detected if diagonal entry D[i][i] < 0."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Matrix Chain Multiplication Cost",
                        "Find minimum scalar multiplications to multiply matrices A1(10x20), A2(20x30), A3(30x40).",
                        [
                            "Step 1: Dimensions d = [10, 20, 30, 40]. n = 3 matrices.",
                            "Step 2: Two possible parenthesizations: (A1 A2) A3 and A1 (A2 A3).",
                            "Step 3: Option 1: (A1 A2) A3.",
                            "  Cost(A1 A2) = 10 * 20 * 30 = 6,000. Result is 10x30.",
                            "  Multiply with A3: 10 * 30 * 40 = 12,000.",
                            "  Total Option 1 = 6,000 + 12,000 = 18,000 multiplications.",
                            "Step 4: Option 2: A1 (A2 A3).",
                            "  Cost(A2 A3) = 20 * 30 * 40 = 24,000. Result is 20x40.",
                            "  Multiply A1 with result: 10 * 20 * 40 = 8,000.",
                            "  Total Option 2 = 24,000 + 8,000 = 32,000 multiplications.",
                            "Step 5: Minimum multiplications = 18,000."
                        ],
                        "Minimum multiplications = 18,000."
                    ),
                    create_worked_ex(
                        "Example 2: Longest Common Subsequence Length",
                        "Compute LCS length for X = 'ABCBDAB' and Y = 'BDCABA'.",
                        [
                            "Step 1: Common subsequences include 'BCBA', 'BDAB', 'BCAB'.",
                            "Step 2: Length of 'BCBA' = 4, 'BDAB' = 4.",
                            "Step 3: Can length be 5? Matching characters require at least 5 shared letters in sequence, which does not exist.",
                            "Step 4: Maximum LCS length = 4."
                        ],
                        "LCS length = 4 (e.g. 'BCBA', 'BDAB')."
                    ),
                    create_worked_ex(
                        "Example 3: 0/1 Knapsack DP Table Lookup",
                        "Capacity W = 4. Items: (Value, Weight): (1, 1), (4, 3), (5, 4), (7, 5). Compute max value.",
                        [
                            "Step 1: Item 1 (v=1, w=1): For cap 1..4, DP[1][w] = 1.",
                            "Step 2: Item 2 (v=4, w=3): At w=3: max(1, 4 + DP[1][0]) = 4. At w=4: max(1, 4 + DP[1][1]) = 4 + 1 = 5.",
                            "Step 3: Item 3 (v=5, w=4): At w=4: max(5, 5 + DP[2][0]) = 5.",
                            "Step 4: Item 4 (w=5 > 4): Cannot fit.",
                            "Step 5: Maximum value = 5 (using items 1 and 2)."
                        ],
                        "Max value = 5."
                    ),
                    create_worked_ex(
                        "Example 4: Subset Sum as 0/1 Knapsack",
                        "Show how Subset Sum reduces to 0/1 Knapsack.",
                        [
                            "Step 1: Subset Sum: Given set S and target sum T, does a subset sum to T?",
                            "Step 2: Set each item's weight w_i = S[i] and value v_i = S[i].",
                            "Step 3: Set knapsack capacity W = T.",
                            "Step 4: If max value obtained equals T, answer is YES; otherwise NO."
                        ],
                        "Subset Sum is a special case of 0/1 Knapsack where v_i = w_i."
                    ),
                    create_worked_ex(
                        "Example 5: Coin Change Minimum Coins Recurrence",
                        "Denominations {1, 4, 6}. Find minimum coins for amount 8.",
                        [
                            "Step 1: Greedy picks 6 + 1 + 1 = 3 coins.",
                            "Step 2: DP evaluation: dp[8] = 1 + min(dp[8-1], dp[8-4], dp[8-6]) = 1 + min(dp[7], dp[4], dp[2]).",
                            "Step 3: dp[4] = 1 (single 4-cent coin).",
                            "Step 4: dp[8] = dp[4] + dp[4] = 2 coins (two 4-cent coins!).",
                            "Step 5: Optimal = 2 coins (Greedy failed with 3 coins!)."
                        ],
                        "Optimal = 2 coins (4 + 4), disproving greedy."
                    )
                ],
                "formula_cheat_sheet": [
                    "0/1 Knapsack: DP[i][w] = max(DP[i-1][w], v_i + DP[i-1][w-w_i])",
                    "MCM: m[i, j] = min_k(m[i,k] + m[k+1,j] + d_{i-1} d_k d_j)",
                    "LCS: if equal 1 + diag, else max(up, left)",
                    "0/1 Knapsack is Pseudo-Polynomial O(nW)"
                ],
                "problem_solving_tricks": [
                    "MCM parenthesizations count equals Catalan number C_{n-1}.",
                    "For Coin Change, greedy fails for arbitrary denominations; always use DP."
                ],
                "common_gate_traps": [
                    "Calling 0/1 Knapsack polynomial time (it is pseudo-polynomial, NP-Complete!).",
                    "Forgetting the middle dimension d_k in Matrix Chain Multiplication cost d_{i-1} * d_k * d_j."
                ]
            },
            {
                "chapter_id": "algo_graph",
                "title": "Graph Algorithms: Shortest Paths, MST & Max Flow",
                "core_concepts": """### Advanced Graph Algorithms: Shortest Paths, MST & Flow
Graph algorithms analyze path existence, cost optimization, and network connectivity.

#### 1. Breadth-First Search (BFS) & Depth-First Search (DFS)
- **BFS**: Uses a Queue. Computes shortest path in unweighted graphs in $O(V + E)$ time.
- **DFS**: Uses a Stack / recursion. Classifies edges into:
  - **Tree Edge**: Discovers a new unvisited vertex.
  - **Back Edge**: Connects to an ancestor. **A directed graph contains a cycle if and only if DFS discovers a BACK EDGE!**
  - **Forward Edge**: Connects to a descendant.
  - **Cross Edge**: Connects to a vertex in a different subtree.
- **Topological Sort**: Linear ordering of DAG vertices. Computed by ordering vertices in **reverse order of DFS finishing times** in $O(V + E)$ time.

#### 2. Minimum Spanning Trees (MST)
- **Cut Property**: For any cut $(S, V \\setminus S)$, the minimum-weight crossing edge belongs to ALL minimum spanning trees.
- **Cycle Property**: For any cycle, the strictly maximum-weight edge does NOT belong to any minimum spanning tree.
- **Kruskal's Algorithm**: Greedily adds lightest edge that does not form a cycle using Disjoint Set Union (DSU) with union-by-rank and path compression. Time: $O(E \\log E) = O(E \\log V)$.
- **Prim's Algorithm**: Grows a single tree from a source vertex using a min-heap. Time: $O(E \\log V)$ (or $O(V \\log V + E)$ with Fibonacci Heap).

#### 3. Single-Source Shortest Paths (SSSP)
- **Dijkstra's Algorithm**: Greedy choice of minimum distance unvisited vertex using min-heap.
  - Time: $O((V + E) \\log V)$.
  - **FATAL LIMITATION**: Fails on graphs with negative edge weights!
- **Bellman-Ford Algorithm**: Handles arbitrary negative edge weights and detects negative cycles in $O(V E)$ time.""",
                "professors_insight": "In GATE, professors frequently ask: Does adding a constant $c > 0$ to every edge weight preserve shortest paths in Dijkstra? NO! A path with 5 edges gets $5c$ added to its weight, while an alternative path with 2 edges gets only $2c$ added. The shortest path can completely change! However, adding a constant DOES preserve the Minimum Spanning Tree (MST), because every spanning tree has strictly $|V| - 1$ edges.",
                "formal_theorems": [
                    "Cut Property of MSTs: The lightest edge crossing any cut (S, V \\ S) belongs to every MST.",
                    "Cycle Property of MSTs: The heaviest edge in any simple cycle can be safely eliminated from MST consideration.",
                    "DAG Cycle Theorem: A directed graph has a topological sort if and only if it contains zero back edges during DFS."
                ],
                "socratic_probe": {
                    "question": "Why does Dijkstra's algorithm fail with negative edge weights?",
                    "answer": "Dijkstra relies on the greedy invariant that once a vertex u is extracted from the min-heap (visited), its shortest path distance is permanently finalized and will never decrease. A negative edge later in the graph can provide a cheaper path to u, violating this invariant."
                },
                "subtopics": [
                    {
                        "title": "Disjoint Set Union (DSU) Complexity",
                        "content": "Kruskal's algorithm relies on DSU. With Union-by-Rank and Path Compression, a sequence of $m$ operations on $n$ elements takes $O(m \\alpha(n))$ time, where $\\alpha(n)$ is the Inverse Ackermann function (practically $\\alpha(n) \\le 4$ for all cosmological numbers)."
                    },
                    {
                        "title": "Network Flow & Ford-Fulkerson Method",
                        "content": "Max-Flow Min-Cut Theorem: Maximum flow through a flow network equals the minimum capacity of an $s-t$ cut. The Edmonds-Karp algorithm finds augmenting paths via BFS in $O(V E^2)$ time."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "\\alpha(n)", "meaning": "Inverse Ackermann function", "domain": "Complexity"},
                    {"symbol": "w(u, v)", "meaning": "Weight of edge between u and v", "domain": "\\mathbb{R}"},
                    {"symbol": "MST", "meaning": "Minimum Spanning Tree (V-1 edges, minimum total weight)", "domain": "Graphs"}
                ],
                "edge_cases": [
                    "Unique MST Condition: If all edge weights in a connected graph are distinct, the Minimum Spanning Tree is strictly UNIQUE.",
                    "Adding constant to edges: Alters shortest paths; does NOT alter MST."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Kruskal's Algorithm MST Weight",
                        "Edges: (A,B,1), (A,C,4), (B,C,2), (B,D,5), (C,D,1). Find weight of MST.",
                        [
                            "Step 1: Sort edges by weight: (A,B,1), (C,D,1), (B,C,2), (A,C,4), (B,D,5).",
                            "Step 2: Pick (A,B,1): No cycle. MST = {(A,B)}.",
                            "Step 3: Pick (C,D,1): No cycle. MST = {(A,B), (C,D)}.",
                            "Step 4: Pick (B,C,2): Connects components. No cycle. MST = {(A,B), (C,D), (B,C)}.",
                            "Step 5: Number of edges = 3 = V - 1 (for 4 vertices). Algorithm terminates.",
                            "Step 6: Total MST weight = 1 + 1 + 2 = 4."
                        ],
                        "MST weight = 4."
                    ),
                    create_worked_ex(
                        "Example 2: Adding Constant to Edge Weights",
                        "Graph G has shortest path P between s and t with 3 edges (weight 10). Another path Q has 1 edge (weight 12). If 2 is added to every edge, which path is shorter?",
                        [
                            "Step 1: Original: P = 10, Q = 12. P is shorter.",
                            "Step 2: Add 2 to each edge: P has 3 edges -> New weight = 10 + 3(2) = 16.",
                            "Step 3: Q has 1 edge -> New weight = 12 + 1(2) = 14.",
                            "Step 4: Now Q is shorter than P (14 < 16)!",
                            "Step 5: Adding a constant alters shortest paths."
                        ],
                        "Q becomes shorter (14 < 16). Shortest paths do NOT preserve under addition."
                    ),
                    create_worked_ex(
                        "Example 3: Topological Sorting Count in Disjoint DAG",
                        "DAG has 4 vertices {A, B, C, D}. Edges: A -> B, C -> D. Find number of valid topological sorts.",
                        [
                            "Step 1: A must precede B; C must precede D.",
                            "Step 2: Total permutations of 4 elements = 4! = 24.",
                            "Step 3: Probability A precedes B is 1/2.",
                            "Step 4: Probability C precedes D is independent: 1/2.",
                            "Step 5: Valid topological sorts = 24 * (1/2) * (1/2) = 6."
                        ],
                        "Exactly 6 valid topological sorts."
                    ),
                    create_worked_ex(
                        "Example 4: Dijkstra Failure with Negative Edge",
                        "Graph has edges (S, A, 5), (S, B, 2), (B, A, -4). Show Dijkstra failure.",
                        [
                            "Step 1: Dijkstra starts at S: dist(S)=0, dist(A)=5, dist(B)=2.",
                            "Step 2: Min unvisited is B (dist 2). Mark B as visited. Relax neighbors: dist(A) = min(5, 2 + (-4)) = -2.",
                            "Step 3: Min unvisited is A (dist -2). Mark A as visited.",
                            "Step 4: If an edge from A back to an earlier vertex existed, Dijkstra would not re-examine it.",
                            "Step 5: Dijkstra cannot handle negative edges."
                        ],
                        "Dijkstra fails because visited vertices are never updated."
                    ),
                    create_worked_ex(
                        "Example 5: Max-Flow Min-Cut Verification",
                        "A network has source s, sink t. Cut (S, T) has forward edges with capacities 10, 5, and backward edge with capacity 8. What is the cut capacity?",
                        [
                            "Step 1: Cut capacity sums ONLY forward edges from S to T.",
                            "Step 2: Forward capacities = 10 + 5 = 15.",
                            "Step 3: Backward edges (from T to S) contribute ZERO to cut capacity.",
                            "Step 4: Cut capacity = 15."
                        ],
                        "Cut capacity = 15 (backward edges ignored)."
                    )
                ],
                "formula_cheat_sheet": [
                    "Kruskal time: O(E log V)",
                    "Prim with min-heap: O(E log V)",
                    "Dijkstra: O((V + E) log V)",
                    "Bellman-Ford: O(V * E)",
                    "Floyd-Warshall: Theta(V^3)"
                ],
                "problem_solving_tricks": [
                    "Distinct edge weights guarantee a unique Minimum Spanning Tree.",
                    "Adding a constant weight to every edge preserves the MST, but DOES NOT preserve shortest paths."
                ],
                "common_gate_traps": [
                    "Using Dijkstra when negative edge weights exist (must use Bellman-Ford!).",
                    "Including backward edges when calculating cut capacity in Max-Flow problems."
                ]
            }
        ]
    }

def get_toc_notes():
    return {
        "subject_id": "theory_of_computation",
        "subject_name": "Theory of Computation",
        "code": "TOC",
        "weightage": "7-9 Marks",
        "overview": "Theory of Computation explores the mathematical limits of computability, formal language hierarchies, automata models, and Turing decidability.",
        "textbook_sources": [
            "Michael Sipser - Introduction to the Theory of Computation (3rd Ed)",
            "Peter Linz - An Introduction to Formal Languages and Automata (6th Ed)",
            "John E. Hopcroft, Rajeev Motwani, Jeffrey D. Ullman - Introduction to Automata Theory, Languages, and Computation (3rd Ed)"
        ],
        "chapters": [
            {
                "chapter_id": "toc_dfa_nfa",
                "title": "DFA, NFA & Myhill-Nerode Minimization",
                "core_concepts": """### Finite Automata: Determinism, Non-Determinism & Minimization
Finite automata are state machines with zero auxiliary memory, recognizing strictly the class of Regular Languages.

#### 1. Formal Definitions: DFA vs NFA
- **Deterministic Finite Automaton (DFA)**: 5-tuple $(Q, \\Sigma, \\delta, q_0, F)$:
  - Transition function is strictly deterministic: $\\delta: Q \\times \\Sigma \\to Q$.
  - Exactly one transition for every input symbol from every state.
- **Non-Deterministic Finite Automaton (NFA)**:
  - Transition function: $\\delta: Q \\times (\\Sigma \\cup \\{\\epsilon\\}) \\to 2^Q$.
  - Can transition to multiple states or along empty string $\\epsilon$.
- **Subset Construction (Rabin-Scott)**: Every NFA with $n$ states has an equivalent DFA with at most $2^n$ states.
  - $\\mathcal{L}(\\text{DFA}) \\equiv \\mathcal{L}(\\text{NFA})$. Non-determinism provides **no extra language recognition power** for finite automata!

#### 2. Complementation & Traps
- For DFA: Complementation is achieved simply by swapping final and non-final states: $F' = Q \\setminus F$.
- For NFA: Swapping final states does **NOT** compute complement language! You must convert to DFA first.

#### 3. Myhill-Nerode Theorem & State Minimization
- Two strings $x, y$ are indistinguishable under language $L$ ($x \\equiv_L y$) iff $\\forall z \\in \\Sigma^*, (xz \\in L \\iff yz \\in L)$.
- **Myhill-Nerode Theorem**: A language $L$ is regular if and only if the number of equivalence classes of $\\equiv_L$ is FINITE.
- The minimal DFA for $L$ has strictly $k$ states, where $k$ is the index (number of equivalence classes) of $\\equiv_L$.""",
                "professors_insight": "In GATE questions asking for the minimum DFA states to accept strings ending in a specific pattern or containing binary divisibility by $k$: Divisibility by $k$ in base $b$ always requires strictly $k$ states (corresponding to remainders $0, 1, \\dots, k-1$). If the problem says 'divisible by $k$ AND ending in...', construct the product automaton!",
                "formal_theorems": [
                    "Rabin-Scott Theorem: For any NFA N, there exists an equivalent DFA M such that L(M) = L(N), with |Q_DFA| <= 2^{|Q_NFA|}.",
                    "Myhill-Nerode Theorem: The minimum number of states in any DFA accepting regular language L equals the number of equivalence classes of the indistinguishability relation ==_L."
                ],
                "socratic_probe": {
                    "question": "Can complementation of an NFA be performed by simply swapping accepting and non-accepting states?",
                    "answer": "NO! Because in an NFA, a string is accepted if AT LEAST ONE computational path reaches a final state. Swapping states means a string is accepted if at least one path reaches a formerly non-final state. A string with paths reaching BOTH final and non-final states would be accepted by both the original NFA and the swapped NFA, violating complementation!"
                },
                "subtopics": [
                    {
                        "title": "Hopcroft's DFA Minimization Algorithm",
                        "content": "Hopcroft's algorithm partitions states into $P_0 = \\{F, Q \\setminus F\\}$. Iteratively splits partition blocks $B$ using input symbols $a \\in \\Sigma$ if $\\delta(B, a)$ spans multiple blocks. Runs in $O(|\\Sigma| n \\log n)$ time, producing the unique canonical minimal DFA."
                    },
                    {
                        "title": "Product Automaton for Regular Operations",
                        "content": "Given DFA $M_1 = (Q_1, \\delta_1)$ and $M_2 = (Q_2, \\delta_2)$, the cross-product automaton $M = M_1 \\times M_2$ has states $Q_1 \\times Q_2$. For $L_1 \\cap L_2$, $F = F_1 \\times F_2$. For $L_1 \\cup L_2$, $F = (F_1 \\times Q_2) \\cup (Q_1 \\times F_2)$. Proves regularity under Boolean closure."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "\\delta", "meaning": "Transition function", "domain": "Automata"},
                    {"symbol": "\\equiv_L", "meaning": "Myhill-Nerode indistinguishability equivalence relation", "domain": "Formal Languages"},
                    {"symbol": "2^Q", "meaning": "Power set of states", "domain": "NFA"}
                ],
                "edge_cases": [
                    "Dead / Trap State: In complete DFAs, invalid transitions MUST lead to a non-accepting dead state with self-loops on all symbols.",
                    "Empty Language: Minimal DFA has 1 non-accepting state with self-loops on all inputs."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Minimum DFA States for Binary Divisibility",
                        "Find minimum states in a DFA accepting binary numbers divisible by 3.",
                        [
                            "Step 1: Binary number read MSB to LSB.",
                            "Step 2: Possible remainders modulo 3 are {0, 1, 2} -> 3 states: q0, q1, q2.",
                            "Step 3: State transition logic: Next remainder = (2 * current + bit) % 3.",
                            "  From q0: on 0 -> (2*0+0)%3 = 0 (q0); on 1 -> (2*0+1)%3 = 1 (q1).",
                            "  From q1: on 0 -> (2*1+0)%3 = 2 (q2); on 1 -> (2*1+1)%3 = 0 (q0).",
                            "  From q2: on 0 -> (2*2+0)%3 = 1 (q1); on 1 -> (2*2+1)%3 = 2 (q2).",
                            "Step 4: Accepting state is q0 (remainder 0).",
                            "Step 5: Minimal DFA has strictly 3 states."
                        ],
                        "3 states (corresponding to remainders 0, 1, 2)."
                    ),
                    create_worked_ex(
                        "Example 2: Minimum DFA States for Pattern Suffix",
                        "Find minimum DFA states to accept strings over {0, 1} ending in '101'.",
                        [
                            "Step 1: States represent longest matching prefix of '101':",
                            "  q0: No prefix matched (initial).",
                            "  q1: '1' matched.",
                            "  q2: '10' matched.",
                            "  q3: '101' matched (accepting).",
                            "Step 2: Total states = length + 1 = 3 + 1 = 4 states.",
                            "Step 3: From q3: on '1' goes to q1; on '0' goes to q2.",
                            "Step 4: Minimal DFA has 4 states."
                        ],
                        "4 states."
                    ),
                    create_worked_ex(
                        "Example 3: NFA to DFA Subset Construction Explosion",
                        "An n-state NFA recognizes language L. What is the maximum states in equivalent minimal DFA?",
                        [
                            "Step 1: By Rabin-Scott subset construction, maximum DFA states = 2^n.",
                            "Step 2: For language L_n = strings where n-th character from the end is '1', NFA requires n + 1 states.",
                            "Step 3: Any DFA accepting L_n requires strictly 2^n states.",
                            "Step 4: Upper bound of 2^n is tight!"
                        ],
                        "Maximum 2^n states."
                    ),
                    create_worked_ex(
                        "Example 4: Myhill-Nerode Equivalence Classes Count",
                        "Language L = {w in {0, 1}* | number of 0s in w is even}. Find Myhill-Nerode equivalence classes.",
                        [
                            "Step 1: Two classes: Strings with even number of 0s, and strings with odd number of 0s.",
                            "Step 2: Any two strings with even 0s behave identically for all extensions z.",
                            "Step 3: Number of equivalence classes = 2.",
                            "Step 4: By Myhill-Nerode, minimal DFA has 2 states."
                        ],
                        "2 equivalence classes (minimal DFA has 2 states)."
                    ),
                    create_worked_ex(
                        "Example 5: Complementing a DFA vs NFA",
                        "DFA M has 4 states with 1 accepting state. How many accepting states does complement DFA M' have?",
                        [
                            "Step 1: In a DFA, complementation swaps final and non-final states: F' = Q \\ F.",
                            "Step 2: Total states |Q| = 4, |F| = 1.",
                            "Step 3: |F'| = 4 - 1 = 3 accepting states."
                        ],
                        "3 accepting states."
                    )
                ],
                "formula_cheat_sheet": [
                    "Binary mod k states: k",
                    "Ending in pattern of length n: n + 1 states",
                    "NFA to DFA max states: 2^n",
                    "Myhill-Nerode states: Index of ==_L"
                ],
                "problem_solving_tricks": [
                    "Divisibility by k in base b always requires k states for MSB-first inputs.",
                    "Never swap accepting states of an NFA to complement it; always convert to DFA first!"
                ],
                "common_gate_traps": [
                    "Forgetting the trap (dead) state in DFAs when transitions are not defined for all symbols.",
                    "Assuming every NFA requires 2^n states when converted to DFA (2^n is the upper bound; many convert with far fewer states)."
                ]
            },
            {
                "chapter_id": "toc_regular_pumping",
                "title": "Pumping Lemma & Regular Language Closures",
                "core_concepts": """### Pumping Lemma for Regular Languages & Closure Properties
The Pumping Lemma is a property satisfied by all regular languages, used as an adversarial proof technique to prove NON-regularity.

#### 1. Formal Statement of Pumping Lemma for Regular Languages
If $L$ is a regular language, there exists an integer pumping length $p \\ge 1$ such that for EVERY string $s \\in L$ with $|s| \\ge p$, $s$ can be partitioned into three substrings $s = x y z$ such that:
1. $|y| > 0$ ($y \\ne \\epsilon$, non-empty pump).
2. $|x y| \\le p$ (pump occurs within first $p$ characters).
3. $\\forall i \\ge 0, \\; x y^i z \\in L$.

#### 2. The Adversarial Game Proof Protocol
To prove $L$ is NOT regular:
1. Assume $L$ is regular $\\implies$ exists pumping length $p$.
2. **You** pick an adversarial string $s \\in L$ with $|s| \\ge p$ (e.g. $s = 0^p 1^p$).
3. Adversary picks partition $s = x y z$ subject to $|x y| \\le p$ and $|y| > 0$.
4. Since $|x y| \\le p$, $y$ must consist solely of characters from the first block (e.g. $y = 0^k, k \\ge 1$).
5. **You** pick $i$ (e.g. $i = 0$ or $i = 2$) such that $x y^i z \\notin L$, reaching a contradiction!

#### 3. Closure Properties of Regular Languages
Regular languages are closed under:
- **Boolean**: Union, Intersection, Complement.
- **Regular**: Concatenation, Kleene Star ($L^*$), Kleene Plus ($L^+$).
- **Transformation**: Reversal ($L^R$), Homomorphism, Inverse Homomorphism, Prefix, Suffix, Substring, Quotient with arbitrary language ($L / R$).
- **Decidable Decision Properties**: Emptiness ($L = \\emptyset$), Finiteness, Universality ($L = \\Sigma^*$), Equivalence ($L_1 = L_2$), Membership ($w \\in L$). ALL are DECIDABLE for regular languages!""",
                "professors_insight": "A crucial warning: The Pumping Lemma CANNOT be used to prove a language IS regular! It is only a necessary condition, not a sufficient one. There exist non-regular languages that satisfy the pumping lemma conditions. To prove a language IS regular, build a DFA, NFA, or regular expression.",
                "formal_theorems": [
                    "Pumping Lemma for Regular Languages: For all regular L, exists p >= 1 s.t. forall s in L (|s| >= p), exists xyz=s (|xy|<=p, |y|>0) s.t. forall i>=0 (xy^i z in L).",
                    "Regular Decidability Theorem: Emptiness, finiteness, universality, and equivalence are decidable for regular languages."
                ],
                "socratic_probe": {
                    "question": "If L is a non-regular language, can L* be regular?",
                    "answer": "YES! Let L = {0^p | p is prime}. L is famously non-regular. But L* = {0^2, 0^3, ...}* = {epsilon, 00, 000, 0000, ...} = {0^k | k != 1}, which is recognized by a simple 3-state DFA and is regular!"
                },
                "subtopics": [
                    {
                        "title": "Ultimate Periodicity of Unary Languages",
                        "content": "Any regular language over a single-letter alphabet $\\Sigma = \\{a\\}$ is ultimately periodic: the set of string lengths $\\{|w| : w \\in L\\}$ is eventually an arithmetic progression. Consequently, $L = \\{a^{n^2}\\}$ or $L = \\{a^p : p \\text{ is prime}\\}$ can NEVER be regular."
                    },
                    {
                        "title": "Homomorphism and Inverse Homomorphism Closure",
                        "content": "A homomorphism $h: \\Sigma \\to \\Gamma^*$ maps each symbol to a string. If $L$ is regular, $h(L)$ is regular. Conversely, for inverse homomorphism $h^{-1}(L) = \\{w \\in \\Sigma^* : h(w) \\in L\\}$, if $L$ is regular, $h^{-1}(L)$ is strictly regular."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "p", "meaning": "Pumping length", "domain": "\\mathbb{N}"},
                    {"symbol": "L^*", "meaning": "Kleene star closure", "domain": "Languages"},
                    {"symbol": "h(L)", "meaning": "Homomorphic image of language L", "domain": "Languages"}
                ],
                "edge_cases": [
                    "Finite Languages: EVERY finite language is trivially regular (can be written as a finite union of single-string DFAs).",
                    "Pumping with i = 0: Pumping down ($x y^0 z = x z$) is often the easiest way to break equality constraints like $0^p 1^p$."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Proving L = {0^n 1^n} is Non-Regular via Pumping Lemma",
                        "Prove L = {0^n 1^n | n >= 0} is not regular.",
                        [
                            "Step 1: Assume L is regular with pumping length p.",
                            "Step 2: Choose string s = 0^p 1^p in L. Length |s| = 2p >= p.",
                            "Step 3: By condition |xy| <= p, y must consist entirely of 0s: y = 0^k for some k >= 1.",
                            "Step 4: Pump with i = 2: s' = x y^2 z = 0^{p+k} 1^p.",
                            "Step 5: Since k >= 1, p + k != p. Number of 0s does not equal number of 1s.",
                            "Step 6: s' not in L. Contradiction! L is NOT regular."
                        ],
                        "Non-regular by contradiction."
                    ),
                    create_worked_ex(
                        "Example 2: Proving L = {a^{n^2}} is Non-Regular",
                        "Prove L = {a^{n^2} | n >= 0} is not regular.",
                        [
                            "Step 1: Assume L is regular with pumping length p.",
                            "Step 2: Pick s = a^{p^2}. Here |s| = p^2 >= p.",
                            "Step 3: s = xyz with |xy| <= p, |y| = k where 1 <= k <= p.",
                            "Step 4: Pump with i = 2: |s'| = |x y^2 z| = p^2 + k.",
                            "Step 5: Check next perfect square: (p + 1)^2 = p^2 + 2p + 1.",
                            "Step 6: Since 1 <= k <= p, p^2 < p^2 + k < p^2 + 2p + 1 = (p+1)^2.",
                            "Step 7: The length p^2 + k lies strictly between two consecutive squares! s' cannot be a square.",
                            "Step 8: Contradiction! L is NOT regular."
                        ],
                        "Length falls between consecutive squares; non-regular."
                    ),
                    create_worked_ex(
                        "Example 3: Regularity of Subset / Superset Languages",
                        "If L is regular and L1 subset L, is L1 necessarily regular?",
                        [
                            "Step 1: Let L = Sigma* = {0, 1}* (trivially regular).",
                            "Step 2: Any language over {0, 1} is a subset of Sigma*, including non-regular L1 = {0^n 1^n}.",
                            "Step 3: Since {0^n 1^n} is not regular, a subset of a regular language is NOT necessarily regular.",
                            "Step 4: Regular languages are NOT closed under arbitrary subsets or supersets."
                        ],
                        "Subsets of regular languages are not necessarily regular."
                    ),
                    create_worked_ex(
                        "Example 4: Regularity via Finite Exceptions",
                        "Let L be a regular language. L' is obtained by adding 10 strings and removing 5 strings from L. Is L' regular?",
                        [
                            "Step 1: Adding a finite set of strings: L union F1 (union of regular and finite is regular).",
                            "Step 2: Removing a finite set of strings: L \\ F2 = L cap (~F2) (regular).",
                            "Step 3: Any finite change to a regular language preserves regularity.",
                            "Step 4: L' is GUARANTEED to be regular."
                        ],
                        "L' is strictly regular (finite changes preserve regularity)."
                    ),
                    create_worked_ex(
                        "Example 5: Decidability of Regular Language Emptiness",
                        "How is emptiness (L = emptyset) decided for a DFA?",
                        [
                            "Step 1: Represent DFA as a directed graph where states are vertices and transitions are edges.",
                            "Step 2: Run BFS/DFS starting from start state q0.",
                            "Step 3: If any accepting state f in F is reachable from q0, L != emptyset.",
                            "Step 4: If no accepting state is reachable, L = emptyset.",
                            "Step 5: Graph reachability runs in O(V + E) time; emptiness is DECIDABLE."
                        ],
                        "Decidable in O(V + E) via BFS reachability."
                    )
                ],
                "formula_cheat_sheet": [
                    "Pumping lemma: |xy| <= p, |y| >= 1, xy^i z in L",
                    "Regular closed under: Union, Intersection, Complement, Star, Reverse, Homomorphism",
                    "Regular NOT closed under: Subset, Superset, Infinite union",
                    "All decision problems for Regular are DECIDABLE"
                ],
                "problem_solving_tricks": [
                    "To prove non-regularity of unary languages {a^f(n)}, check if f(n+1) - f(n) grows unboundedly (if it does, it's non-regular!).",
                    "Finite variations never destroy regularity."
                ],
                "common_gate_traps": [
                    "Using Pumping Lemma to prove a language IS regular (it can ONLY prove non-regularity!).",
                    "Assuming non-regular languages cannot be closed under Kleene star (L* can be regular even if L is not!)."
                ]
            },
            {
                "chapter_id": "toc_cfg_pda",
                "title": "Context-Free Grammars & Pushdown Automata",
                "core_concepts": """### Context-Free Languages, Pushdown Automata & Ambiguity
Context-Free Languages (CFLs) introduce unbounded LIFO auxiliary storage via an operational stack.

#### 1. Context-Free Grammars (CFG) & Normal Forms
A CFG is a 4-tuple $(V, \\Sigma, R, S)$ where productions have form $A \\to \\alpha$ ($A \\in V, \\alpha \\in (V \\cup \\Sigma)^*$).
- **Chomsky Normal Form (CNF)**: Every production is either $A \\to B C$ or $A \\to a$.
  - To derive a terminal string of length $n$, exactly $2n - 1$ derivation steps are required.
- **Greibach Normal Form (GNF)**: Every production has form $A \\to a \\alpha$ (starts with terminal).
  - Derives a string of length $n$ in exactly $n$ steps.
- **Ambiguity**: A grammar is ambiguous if there exists at least one string with two or more distinct parse trees (or distinct leftmost derivations).
- **Inherently Ambiguous CFL**: A language for which EVERY valid CFG is ambiguous (e.g. $L = \\{a^i b^j c^k : i=j \\lor j=k\\}$).

#### 2. Pushdown Automata (PDA): DPDA vs NPDA
- **NPDA (Non-Deterministic PDA)**: Recognizes the ENTIRE class of Context-Free Languages.
- **DPDA (Deterministic PDA)**: Recognizes strictly **Deterministic Context-Free Languages (DCFL)**:
  $$\\text{Regular} \\subset \\text{DCFL} \\subset \\text{CFL}$$
  - Unlike finite automata, **NPDA is strictly more powerful than DPDA**! (e.g. Even palindromes $w w^R$ require NPDA to guess the center).
- **DCFL Closure Properties**: Closed under Complement, but **NOT closed under Union or Intersection**!
- **CFL Closure Properties**: Closed under Union, Concatenation, Kleene star. **NOT closed under Intersection or Complement**!
  - However: $\\text{CFL} \\cap \\text{Regular} = \\text{CFL}$ (intersection of CFL with Regular is always CFL!).""",
                "professors_insight": "The most heavily tested TOC trap in GATE: CFLs are NOT closed under intersection! For example, $L_1 = \\{a^n b^n c^m\\}$ is CFL, and $L_2 = \\{a^m b^n c^n\\}$ is CFL. But $L_1 \\cap L_2 = \\{a^n b^n c^n\\}$, which requires two independent stack counters and is NOT context-free! Remember: CFL intersected with REGULAR is always CFL.",
                "formal_theorems": [
                    "CNF Derivation Length Theorem: Any string of length n derived from a CNF grammar takes exactly 2n - 1 steps.",
                    "DCFL Hierarchy Theorem: Regular subset DCFL subset CFL, with both inclusions being strict.",
                    "Parikh's Theorem: The commutative image of any context-free language is semi-linear (matches commutative image of a regular language)."
                ],
                "socratic_probe": {
                    "question": "Is the language of all palindromes {w in {0, 1}* | w = w^R} a DCFL?",
                    "answer": "NO! An automaton reading a general palindrome cannot know where the first half ends and the mirrored second half begins without guessing non-deterministically. Hence, general palindromes require an NPDA and are non-deterministic CFL. However, marked palindromes {w c w^R} with a distinct center delimiter c ARE a DCFL."
                },
                "subtopics": [
                    {
                        "title": "CYK Parsing Algorithm for CNF Grammars",
                        "content": "The Cocke-Younger-Kasami (CYK) algorithm determines whether a string of length $n$ is generated by a CNF grammar using dynamic programming: builds a triangular table $P[i, j]$ in $O(n^3 |R|)$ time. Demonstrates that membership for CFLs is polynomial-time decidable."
                    },
                    {
                        "title": "Pumping Lemma for Context-Free Languages",
                        "content": "If $L$ is CFL, exists $p$ such that any $s \\in L$ ($|s| \\ge p$) can be partitioned $s = u v x y z$ such that: 1. $|v x y| \\le p$. 2. $|v y| \\ge 1$. 3. $\\forall i \\ge 0, u v^i x y^i z \\in L$. Used to prove $a^n b^n c^n$ and $a^n b^n c^n d^n$ are not context-free."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "Z_0", "meaning": "Initial stack start symbol in PDA", "domain": "PDA"},
                    {"symbol": "DCFL", "meaning": "Deterministic Context-Free Language", "domain": "Language Hierarchy"},
                    {"symbol": "2n - 1", "meaning": "Derivation steps in Chomsky Normal Form", "domain": "Grammars"}
                ],
                "edge_cases": [
                    "Intersection of two CFLs: Can be CFL, regular, or non-CFL.",
                    "DPDA acceptance: Acceptance by empty stack is strictly weaker than acceptance by final state for DPDAs (acceptance by empty stack recognizes prefix-free DCFLs)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Chomsky Normal Form Derivation Steps",
                        "A CFG in CNF derives string w of length |w| = 12. How many derivation steps were performed?",
                        [
                            "Step 1: CNF productions are strictly of form A -> BC (adds 1 variable) or A -> a (produces 1 terminal).",
                            "Step 2: Formula for derivation steps: 2n - 1 where n = |w|.",
                            "Step 3: Steps = 2(12) - 1 = 24 - 1 = 23 steps."
                        ],
                        "2(12) - 1 = 23 steps."
                    ),
                    create_worked_ex(
                        "Example 2: Intersection of CFL with Regular Language",
                        "L1 = {a^n b^n | n >= 0} (CFL). L2 = {a* b*} (Regular). Is L1 cap L2 a CFL?",
                        [
                            "Step 1: L1 is a CFL. L2 is Regular.",
                            "Step 2: Theorem: The intersection of a Context-Free Language with a Regular Language is ALWAYS a Context-Free Language.",
                            "Step 3: L1 cap L2 = {a^n b^n | n >= 0}, which is a valid CFL."
                        ],
                        "Always CFL (CFL cap Regular = CFL)."
                    ),
                    create_worked_ex(
                        "Example 3: Identifying Inherent Ambiguity",
                        "Is L = {a^n b^n c^m} union {a^m b^n c^n} inherently ambiguous?",
                        [
                            "Step 1: Strings of the form a^k b^k c^k belong to BOTH sub-languages.",
                            "Step 2: Any grammar generating L must provide derivations via the first rule and via the second rule.",
                            "Step 3: Every string a^k b^k c^k will have at least two distinct parse trees in ANY valid CFG.",
                            "Step 4: Hence, L is INHERENTLY AMBIGUOUS."
                        ],
                        "Inherently ambiguous."
                    ),
                    create_worked_ex(
                        "Example 4: Deterministic vs Non-Deterministic CFL",
                        "Classify L1 = {w c w^R | w in {a, b}*} and L2 = {w w^R | w in {a, b}*}.",
                        [
                            "Step 1: In L1, marker 'c' signals the exact midpoint deterministically.",
                            "  A DPDA pushes w, sees 'c', and pops matching w^R -> L1 is a DCFL.",
                            "Step 2: In L2, there is no marker. Automaton must guess midpoint non-deterministically.",
                            "  Requires NPDA -> L2 is a non-deterministic CFL (NOT a DCFL)."
                        ],
                        "L1 is DCFL; L2 is non-deterministic CFL."
                    ),
                    create_worked_ex(
                        "Example 5: Decidability of CFL Properties",
                        "Which of following is decidable for CFL: (A) Emptiness (B) Universality (C) Equivalence?",
                        [
                            "Step 1: Emptiness (L = emptyset) is DECIDABLE for CFLs (test if start symbol generates any terminal string in O(n^3)).",
                            "Step 2: Universality (L = Sigma*) is UNDECIDABLE for CFLs.",
                            "Step 3: Equivalence (L1 = L2) is UNDECIDABLE for CFLs.",
                            "Step 4: Only Emptiness is decidable."
                        ],
                        "Only Emptiness is decidable for CFLs."
                    )
                ],
                "formula_cheat_sheet": [
                    "CNF steps: 2n - 1",
                    "CFL closed under: Union, Concatenation, Star",
                    "CFL NOT closed under: Intersection, Complement",
                    "CFL cap Regular = CFL",
                    "DCFL closed under: Complement (NOT Union, NOT Intersection)"
                ],
                "problem_solving_tricks": [
                    "To prove a language is not CFL, intersect it with a regular language to produce a known non-CFL like a^n b^n c^n.",
                    "If a language requires comparing 3 independent quantities (e.g. a^n b^n c^n), it CANNOT be context-free (single stack can only compare 2 quantities!)."
                ],
                "common_gate_traps": [
                    "Assuming CFLs are closed under intersection (they are NOT!).",
                    "Believing DPDA and NPDA have equivalent language power (NPDA is strictly more powerful!)."
                ]
            },
            {
                "chapter_id": "toc_turing",
                "title": "Turing Machines & Decidability",
                "core_concepts": """### Turing Machines, Church-Turing Thesis & Decidability
A Turing Machine (TM) is the foundational model of general-purpose computation, possessing an infinite read/write tape.

#### 1. Formal Turing Machine Specification
A 7-tuple $M = (Q, \\Sigma, \\Gamma, \\delta, q_0, q_{\\text{accept}}, q_{\\text{reject}})$:
- $\\Gamma$: Tape alphabet (contains blank symbol $\\_ \\in \\Gamma, \\Sigma \\subset \\Gamma$).
- Transition function: $\\delta: Q \\times \\Gamma \\to Q \\times \\Gamma \\times \\{L, R\\}$.
- **Turing-Decidable (Recursive Language - $\\text{REC}$)**:
  $M$ halts on **every** input string $w \\in \\Sigma^*$, accepting if $w \\in L$ and rejecting if $w \\notin L$. Never loops infinitely!
- **Turing-Recognizable (Recursively Enumerable - $\\text{RE}$)**:
  $M$ halts and accepts if $w \\in L$. If $w \\notin L$, $M$ may reject OR loop infinitely.

#### 2. The Halting Problem & Undecidability
- **Halting Problem ($HALT_{TM}$)**: Given $\\langle M, w \\rangle$, does $M$ halt on input $w$?
  $$HALT_{TM} = \\{ \\langle M, w \\rangle : M \\text{ halts on input } w \\}$$
  - **Turing's Proof via Diagonalization**:
    Suppose decider $H(\\langle M, w \\rangle)$ exists. Construct machine $D$: On input $\\langle M \\rangle$, run $H(\\langle M, \\langle M \\rangle \\rangle)$. If $H$ says halts, $D$ loops forever; if $H$ says loops, $D$ halts.
    Now run $D(\\langle D \\rangle)$: $D$ halts iff $D$ loops forever! Contradiction proves $HALT_{TM}$ is **UNDECIDABLE**.
- **Complement of Halting Problem**: $\\overline{HALT_{TM}}$ is NOT even Recursively Enumerable (not in $\\text{RE}$)!""",
                "professors_insight": "Understanding the distinction between Recursive (REC) and Recursively Enumerable (RE) is vital: A language $L$ is Recursive if and only if BOTH $L$ and its complement $\\overline{L}$ are Recursively Enumerable ($L \\in \\text{REC} \\iff L \\in \\text{RE} \\land \\overline{L} \\in \\text{RE}$). If $L$ is undecidable but in $\\text{RE}$, its complement $\\overline{L}$ is guaranteed to NOT be in $\\text{RE}$!",
                "formal_theorems": [
                    "Church-Turing Thesis: The intuitive notion of algorithm equals computation by a Turing Machine.",
                    "Post's Complement Theorem: Language L in REC iff L in RE and complement(L) in RE.",
                    "Turing's Undecidability Theorem: A_{TM} and HALT_{TM} are undecidable."
                ],
                "socratic_probe": {
                    "question": "If multi-tape Turing machines can read k tapes simultaneously, do they recognize languages that a single-tape TM cannot?",
                    "answer": "NO! Any k-tape Turing Machine running in time T(n) can be simulated by a single-tape Turing Machine in time O(T(n)^2). They recognize the EXACT same class of languages (REC and RE). Multi-tape provides at most quadratic speedup, never extra computability."
                },
                "subtopics": [
                    {
                        "title": "Chomsky Hierarchy Full Classification",
                        "content": "Hierarchy of Formal Languages:\n1. **Type-3 (Regular)**: Finite Automata ($O(1)$ memory).\n2. **Type-2 (Context-Free)**: Non-deterministic PDA (Stack memory).\n3. **Type-1 (Context-Sensitive)**: Linear Bounded Automaton (Tape bounded by input length).\n4. **Type-0 (Unrestricted / RE)**: Turing Machine (Infinite tape)."
                    },
                    {
                        "title": "Universal Turing Machine (UTM)",
                        "content": "A Universal Turing Machine $U$ takes an encoding of an arbitrary machine $\\langle M \\rangle$ and input $w$, simulating $M$ on $w$ step-by-step: $U(\\langle M, w \\rangle) = M(w)$. The mathematical foundation of programmable stored-program computers (von Neumann architecture)."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "REC", "meaning": "Recursive Languages (Decidable by halting TM)", "domain": "Complexity"},
                    {"symbol": "RE", "meaning": "Recursively Enumerable (Recognizable by TM)", "domain": "Complexity"},
                    {"symbol": "\\langle M, w \\rangle", "meaning": "Binary encoding of Turing machine M and input string w", "domain": "Computability"}
                ],
                "edge_cases": [
                    "Non-deterministic TM (NTM): NTM is computationally equivalent to deterministic TM; can be simulated deterministically with exponential time slowdown.",
                    "Semi-decidable: Synonymous with Recursively Enumerable (RE)."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Classification in Chomsky Hierarchy",
                        "Classify L = {a^n b^n c^n d^n | n >= 1} in the Chomsky hierarchy.",
                        [
                            "Step 1: Check if Regular: Requires counting, not regular.",
                            "Step 2: Check if CFL: Stack can count at most 2 matching segments (a^n b^n), cannot verify c^n and d^n simultaneously. Not CFL.",
                            "Step 3: Can a Linear Bounded Automaton (LBA) recognize it? Yes, marks a, b, c, d in-place using tape bounded by 4n.",
                            "Step 4: Therefore, L is a Context-Sensitive Language (Type-1) and Recursive."
                        ],
                        "Context-Sensitive (Type-1) and Recursive."
                    ),
                    create_worked_ex(
                        "Example 2: Post's Theorem Application",
                        "Language L is known to be in RE, but L is NOT in REC. What can be asserted about complement(L)?",
                        [
                            "Step 1: Post's Theorem states: L in REC iff (L in RE AND complement(L) in RE).",
                            "Step 2: We are given L in RE, but L not in REC.",
                            "Step 3: If complement(L) were in RE, then by Post's theorem L would be in REC (contradiction!).",
                            "Step 4: Therefore, complement(L) CANNOT be in RE (it is strictly non-RE)."
                        ],
                        "complement(L) is NOT in RE."
                    ),
                    create_worked_ex(
                        "Example 3: Turing Machine Tape Head Movement Count",
                        "A TM decides language {0^n 1^n} by crossing off 0 and 1. How many head movements on input of length 2n?",
                        [
                            "Step 1: In each pass, head sweeps across remaining input: 2n, 2n-2, 2n-4, ..., 2.",
                            "Step 2: Number of passes = n passes.",
                            "Step 3: Total movements = sum_{i=1}^n 2i = 2 * n(n+1)/2 = n(n+1) = O(n^2).",
                            "Step 4: Running time is O(n^2) on single-tape TM."
                        ],
                        "O(n^2) head movements."
                    ),
                    create_worked_ex(
                        "Example 4: Decidability of Regular Language by TM",
                        "Is every regular language Turing-decidable (Recursive)?",
                        [
                            "Step 1: Every regular language is accepted by a DFA.",
                            "Step 2: A DFA can be trivially simulated by a Turing machine that reads input left-to-right and halts.",
                            "Step 3: The TM always halts in |w| steps without looping.",
                            "Step 4: Therefore, every regular language is unconditionally DECIDABLE (REC)."
                        ],
                        "Yes, Regular subset REC."
                    ),
                    create_worked_ex(
                        "Example 5: Non-RE Language Construction",
                        "Show that non-Recursively Enumerable languages exist using cardinality argument.",
                        [
                            "Step 1: Every Turing Machine has a finite description; the set of all TMs is countably infinite (aleph_0).",
                            "Step 2: A language is a subset of Sigma*. The set of all languages is the power set P(Sigma*).",
                            "Step 3: By Cantor's theorem, P(Sigma*) is uncountably infinite (2^{aleph_0}).",
                            "Step 4: Since languages are uncountable and TMs are countable, there exist vastly more languages than Turing machines!",
                            "Step 5: Therefore, non-RE languages must exist."
                        ],
                        "Non-RE languages exist by Cantor's diagonalization."
                    )
                ],
                "formula_cheat_sheet": [
                    "L in REC iff L in RE and complement(L) in RE",
                    "Halting problem is RE but NOT REC",
                    "Complement of Halting problem is NOT RE",
                    "Regular subset DCFL subset CFL subset CSL subset REC subset RE"
                ],
                "problem_solving_tricks": [
                    "If a problem asks about complement of an undecidable RE language, the answer is always NOT RE.",
                    "All languages accepted by DFAs, NFAs, and DPDAs are strictly Recursive."
                ],
                "common_gate_traps": [
                    "Confusing Turing-decidable (REC) with Turing-recognizable (RE). REC always halts; RE can loop infinitely on non-members.",
                    "Assuming multi-tape TMs are more powerful than single-tape TMs (they have identical computability power!)."
                ]
            },
            {
                "chapter_id": "toc_undecidability",
                "title": "Reductions, Rice's Theorem & PCP",
                "core_concepts": """### Undecidability, Mapping Reductions & Rice's Theorem
Proving undecidability demonstrates fundamental mathematical limits of software verification.

#### 1. Mapping Reductions ($A \\le_m B$)
Language $A$ is mapping reducible to language $B$ ($A \\le_m B$) if there exists a computable function $f: \\Sigma^* \\to \\Sigma^*$ such that:
$$w \\in A \\iff f(w) \\in B$$
- **Core Reduction Theorems**:
  1. If $A \\le_m B$ and $B$ is decidable $\\implies A$ is decidable.
  2. **If $A \\le_m B$ and $A$ is undecidable $\\implies B$ is undecidable.** (Primary tool for proving undecidability!).
  3. If $A \\le_m B$ and $B \\in \\text{RE} \\implies A \\in \\text{RE}$.
  4. If $A \\le_m B$ and $A \\notin \\text{RE} \\implies B \\notin \\text{RE}$.

#### 2. Rice's Theorem: The Ultimate Undecidability Tool
- **Definition of Property of RE Languages**: A set of Turing machines $P$ is a property of languages if:
  $$\\mathcal{L}(M_1) = \\mathcal{L}(M_2) \\implies (M_1 \\in P \\iff M_2 \\in P)$$
  (The property depends ONLY on the language accepted, NOT on the syntax/states of $M$!).
- **Non-Trivial Property**: Contains some RE languages, but not all RE languages ($\\emptyset \\ne P \\ne \\text{RE}$).
- **Rice's Theorem**: **EVERY non-trivial semantic property of the language of a Turing machine is UNDECIDABLE!**
  - Is $\\mathcal{L}(M) = \\emptyset$? Undecidable (Rice's).
  - Is $\\mathcal{L}(M)$ finite? Undecidable (Rice's).
  - Is $\\mathcal{L}(M)$ regular? Undecidable (Rice's).
  - Is $\\mathcal{L}(M) = \\Sigma^*$? Undecidable (Rice's).
  - Does $\\mathcal{L}(M)$ contain string 'GATE'? Undecidable (Rice's).

#### 3. Post's Correspondence Problem (PCP)
- Given pairs of strings $(x_1, y_1), (x_2, y_2), \\dots, (x_k, y_k)$.
- Question: Does there exist an index sequence $i_1, i_2, \\dots, i_m$ such that:
  $$x_{i_1} x_{i_2} \\dots x_{i_m} = y_{i_1} y_{i_2} \\dots y_{i_m}?$$
- PCP is **UNDECIDABLE** over alphabets of size $\\ge 2$.
- Modified PCP (MPCP) forces sequence to start with index 1; used to prove CFG ambiguity and equivalence are undecidable!""",
                "professors_insight": "Rice's theorem is the biggest shortcut in GATE TOC, but students apply it blindly to syntactic properties. Rice's theorem applies ONLY to semantic properties (properties of the LANGUAGE $\\mathcal{L}(M)$). If a question asks: 'Does machine $M$ have 10 states?' or 'Does $M$ take more than 5 steps on input $\\epsilon$?' — these are properties of the MACHINE ENCODING itself, NOT its language! They are completely DECIDABLE!",
                "formal_theorems": [
                    "Rice's Theorem: Any non-trivial semantic property P of the language recognized by a Turing machine is undecidable.",
                    "Post Correspondence Theorem: PCP is undecidable for alphabets of size >= 2.",
                    "CFG Undecidability Theorem: Determining whether a CFG is ambiguous, or whether L(G_1) = L(G_2) for CFGs, is undecidable via reduction from PCP."
                ],
                "socratic_probe": {
                    "question": "Is the problem 'Does Turing machine M halt within 100 steps on input w' decidable?",
                    "answer": "YES! It is completely DECIDABLE. A universal Turing machine simply simulates M on w for exactly 100 steps. If M halts, answer YES; if 100 steps elapse without halting, answer NO. This is a finite simulation problem, NOT the general Halting Problem."
                },
                "subtopics": [
                    {
                        "title": "Decidable vs Undecidable Summary Table",
                        "content": "| Problem | Regular | DCFL | CFL | CSL | REC | RE |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n| Membership ($w \\in L$) | D | D | D | D | D | U |\n| Emptiness ($L = \\emptyset$) | D | D | D | U | U | U |\n| Finiteness | D | D | D | U | U | U |\n| Equivalence ($L_1 = L_2$) | D | D | U | U | U | U |\n| Universality ($L = \\Sigma^*$) | D | U | U | U | U | U |\n| Ambiguity of Grammar | - | - | U | - | - | - |"
                    },
                    {
                        "title": "Modified PCP to CFG Reduction",
                        "content": "MPCP is used to prove that CFG ambiguity is undecidable. By constructing two grammars $G_A$ and $G_B$ generating top and bottom strings of PCP tiles alongside index markers, $G_A \\cap G_B \\ne \\emptyset$ iff PCP has a match. Since testing intersection emptiness for CFGs is undecidable, CFG ambiguity is undecidable."
                    }
                ],
                "symbol_glossary": [
                    {"symbol": "A \\le_m B", "meaning": "Mapping reduction from problem A to problem B", "domain": "Reductions"},
                    {"symbol": "PCP", "meaning": "Post Correspondence Problem", "domain": "Undecidability"},
                    {"symbol": "\\mathcal{L}(M)", "meaning": "Language recognized by machine M", "domain": "Semantics"}
                ],
                "edge_cases": [
                    "Syntactic vs Semantic: 'M has an even number of states' is SYNTACTIC -> DECIDABLE. 'L(M) has even length strings' is SEMANTIC -> UNDECIDABLE.",
                    "PCP with 1-character alphabet: Trivial and DECIDABLE (reduces to checking if count(x_i) == count(y_i))."
                ],
                "worked_examples": [
                    create_worked_ex(
                        "Example 1: Applying Rice's Theorem to Language Emptiness",
                        "Determine if problem P = {<M> | L(M) is empty} is decidable using Rice's theorem.",
                        [
                            "Step 1: Check if P is a property of the language: If L(M1) = L(M2), both are either empty or non-empty. Yes, purely semantic.",
                            "Step 2: Check if P is non-trivial: Is there an RE language that is empty? Yes (L(M) = emptyset).",
                            "Step 3: Is there an RE language that is NOT empty? Yes (L(M) = Sigma*).",
                            "Step 4: Since P is a non-trivial property of RE languages, by Rice's Theorem, P is UNDECIDABLE."
                        ],
                        "Undecidable by Rice's theorem."
                    ),
                    create_worked_ex(
                        "Example 2: Distinguishing Syntactic from Semantic Properties",
                        "Classify: P1: {<M> | M halts on blank tape in <= 50 steps}. P2: {<M> | M halts on blank tape}.",
                        [
                            "Step 1: In P1, the step count is bounded by 50. We simulate M on blank tape for 50 steps. If halts, YES; else NO. P1 is DECIDABLE.",
                            "Step 2: In P2, there is no step bound. This is the classic Halting Problem on blank tape. P2 is UNDECIDABLE."
                        ],
                        "P1 is Decidable; P2 is Undecidable."
                    ),
                    create_worked_ex(
                        "Example 3: Reduction Direction Validation",
                        "Problem A is undecidable. We show A reduces to B (A <=_m B). What can we conclude about B?",
                        [
                            "Step 1: A <=_m B means: 'B is at least as hard as A'.",
                            "Step 2: If B were decidable, we could use B's decider to decide A.",
                            "Step 3: But A is known to be undecidable.",
                            "Step 4: Therefore, B MUST BE UNDECIDABLE."
                        ],
                        "B is undecidable."
                    ),
                    create_worked_ex(
                        "Example 4: Post Correspondence Problem Tile Matching",
                        "PCP instance: List A = [b, ba, a], List B = [bb, aa, ba]. Does a match exist?",
                        [
                            "Step 1: Try index 1: A[1] = b, B[1] = bb. Match must begin with index 1 (since only A[1]=b and B[1]=bb have matching first character 'b').",
                            "Step 2: A has 'b', B has 'bb' (B has extra 'b').",
                            "Step 3: To match extra 'b', next tile in A must start with 'b': Pick tile 1 again (A[1]=b, B[1]=bb) or tile 2 (A[2]=ba, B[2]=aa).",
                            "Step 4: If tile 1: A='bb', B='bbbb' (B grows faster).",
                            "Step 5: If tile 2: A='b ba', B='bb aa' -> A='bba', B='bbaa' (mismatch at position 3: 'a' vs 'b').",
                            "Step 6: No sequence of indices can ever equate the strings. No match exists."
                        ],
                        "No match exists."
                    ),
                    create_worked_ex(
                        "Example 5: Decidability of CFG Ambiguity",
                        "Is the question 'Is CFG G ambiguous?' decidable?",
                        [
                            "Step 1: CFG ambiguity can be reduced directly from the Post Correspondence Problem (PCP).",
                            "Step 2: Since PCP is undecidable, CFG ambiguity is strictly UNDECIDABLE."
                        ],
                        "Undecidable via reduction from PCP."
                    )
                ],
                "formula_cheat_sheet": [
                    "A <=_m B and A undecidable => B undecidable",
                    "A <=_m B and B decidable => A decidable",
                    "Rice's: Non-trivial semantic property of RE language = Undecidable",
                    "CFG Ambiguity is Undecidable",
                    "PCP is Undecidable"
                ],
                "problem_solving_tricks": [
                    "Ask: 'Does the property depend on the code syntax, or the language output?' Language output = Rice's theorem = Undecidable.",
                    "Bounded step execution (<= k steps) is ALWAYS decidable."
                ],
                "common_gate_traps": [
                    "Applying Rice's theorem to properties with bounded execution steps (bounded steps = decidable!).",
                    "Reversing reduction logic: Showing B <=_m A does NOT prove B is undecidable if A is undecidable."
                ]
            }
        ]
    }
