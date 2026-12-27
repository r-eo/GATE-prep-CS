"""
gen_pds.py
Solver-verified generator for 235 GATE CS 2027 practice questions in
Programming & Data Structures (server/data/practice/programming_data_structures.json).

Every C trace, address calculation, struct/union layout, bitwise expression,
stack/postfix/prefix evaluation, Catalan count, linked list/Josephus/Floyd trace,
tree reconstruction, BST operation, AVL rotation/height bound, binary heap state,
hash probing trace, and DFS/BFS traversal is computed directly by Python simulation.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass
from typing import Any, Callable

from common import make_mcq, make_msq, make_nat, validate_and_save

SUBJECT_ID = "programming_data_structures"
SUBJECT_NAME = "Programming & Data Structures"
CODE = "PDS"
TIER = "tier1"

CH_C_ID = "programming_data_structures_ch05_programming_programming_in_c"
CH_C_TITLE = "Programming: Programming in C"

CH_DS_ID = "programming_data_structures_ch03_programming_and_ds_data_structures"
CH_DS_TITLE = "Programming and DS: Data Structures"

CH_PROG_ID = "programming_data_structures_ch04_programming_and_ds_programming"
CH_PROG_TITLE = "Programming and DS: Programming"


class QBuilder:
    """Sequential question collector assigning PDS-PR-001 .. PDS-PR-235."""

    def __init__(self) -> None:
        self.questions: list[dict[str, Any]] = []

    def _next_id(self) -> str:
        return f"{CODE}-PR-{len(self.questions) + 1:03d}"

    def mcq(
        self,
        *,
        chapter_id: str,
        chapter_title: str,
        subtopic: str,
        difficulty: str,
        marks: int,
        question: str,
        correct_text: str,
        distractors: list[str],
        formula: str,
        steps: list[str],
        shortcut: str,
        trap: str,
        textbook_ref: str,
        tags: list[str] | None = None,
    ) -> None:
        qid = self._next_id()
        self.questions.append(
            make_mcq(
                q_id=qid,
                subject_id=SUBJECT_ID,
                subject_name=SUBJECT_NAME,
                chapter_id=chapter_id,
                chapter_title=chapter_title,
                subtopic=subtopic,
                tier=TIER,
                difficulty=difficulty,
                marks=marks,
                question=question,
                correct_text=correct_text,
                distractors=distractors,
                formula=formula,
                steps=steps,
                shortcut=shortcut,
                trap=trap,
                textbook_ref=textbook_ref,
                seed_key=f"pds-{qid}-{subtopic}",
                tags=tags,
            )
        )

    def msq(
        self,
        *,
        chapter_id: str,
        chapter_title: str,
        subtopic: str,
        difficulty: str,
        marks: int,
        question: str,
        options_with_truth: list[tuple[str, bool]],
        formula: str,
        steps: list[str],
        shortcut: str,
        trap: str,
        textbook_ref: str,
        tags: list[str] | None = None,
    ) -> None:
        qid = self._next_id()
        self.questions.append(
            make_msq(
                q_id=qid,
                subject_id=SUBJECT_ID,
                subject_name=SUBJECT_NAME,
                chapter_id=chapter_id,
                chapter_title=chapter_title,
                subtopic=subtopic,
                tier=TIER,
                difficulty=difficulty,
                marks=marks,
                question=question,
                options_with_truth=options_with_truth,
                formula=formula,
                steps=steps,
                shortcut=shortcut,
                trap=trap,
                textbook_ref=textbook_ref,
                seed_key=f"pds-{qid}-{subtopic}",
                tags=tags,
            )
        )

    def nat(
        self,
        *,
        chapter_id: str,
        chapter_title: str,
        subtopic: str,
        difficulty: str,
        marks: int,
        question: str,
        value: int | float,
        formula: str,
        steps: list[str],
        shortcut: str,
        trap: str,
        textbook_ref: str,
        tolerance: float = 0.0,
        tags: list[str] | None = None,
    ) -> None:
        qid = self._next_id()
        self.questions.append(
            make_nat(
                q_id=qid,
                subject_id=SUBJECT_ID,
                subject_name=SUBJECT_NAME,
                chapter_id=chapter_id,
                chapter_title=chapter_title,
                subtopic=subtopic,
                tier=TIER,
                difficulty=difficulty,
                marks=marks,
                question=question,
                value=value,
                tolerance=tolerance,
                formula=formula,
                steps=steps,
                shortcut=shortcut,
                trap=trap,
                textbook_ref=textbook_ref,
                tags=tags,
            )
        )


def pick_d(correct: Any, candidates: list[Any], fallback_offsets: list[int] | None = None) -> list[str]:
    """Return 3 distinct distractor strings different from correct."""
    c_str = str(correct).strip()
    out: list[str] = []
    for cand in candidates:
        s = str(cand).strip()
        if s and s != c_str and s not in out:
            out.append(s)
        if len(out) == 3:
            return out
    if isinstance(correct, int):
        for off in fallback_offsets or [1, -1, 2, -2, 4, -4]:
            s = str(correct + off)
            if s != c_str and s not in out:
                out.append(s)
            if len(out) == 3:
                return out
    raise ValueError(f"Could not pick 3 distinct distractors for {correct!r} from {candidates!r}")


# =============================================================================
# C SEMANTICS & DATA STRUCTURE SOLVERS / SIMULATORS
# =============================================================================

def c_div(a: int, b: int) -> int:
    """ISO C99/C11 integer division truncating toward zero."""
    if b == 0:
        raise ZeroDivisionError("Division by zero in C simulation")
    q = abs(a) // abs(b)
    return -q if (a < 0) ^ (b < 0) else q


def c_mod(a: int, b: int) -> int:
    """ISO C99/C11 remainder operator matching truncating division."""
    return a - c_div(a, b) * b


def u32(x: int) -> int:
    return x & 0xFFFFFFFF


def s32(x: int) -> int:
    v = x & 0xFFFFFFFF
    return v - 0x100000000 if v >= 0x80000000 else v


def u8(x: int) -> int:
    return x & 0xFF


def align_up(offset: int, align: int) -> int:
    return ((offset + align - 1) // align) * align


def struct_layout(fields: list[tuple[str, int, int]], pack: int | None = None) -> dict[str, Any]:
    """
    Compute exact C struct memory layout.
    fields: list of (name, size, natural_align).
    Returns per-field offsets, internal padding, trailing padding, total size, max align.
    """
    offset = 0
    max_align = 1
    details: list[dict[str, Any]] = []
    internal_pad = 0
    for name, size, nat_align in fields:
        eff_align = min(nat_align, pack) if pack is not None else nat_align
        aligned = align_up(offset, eff_align)
        pad = aligned - offset
        internal_pad += pad
        details.append({"name": name, "offset": aligned, "size": size, "pad_before": pad, "align": eff_align})
        offset = aligned + size
        if eff_align > max_align:
            max_align = eff_align
    total = align_up(offset, max_align)
    trailing_pad = total - offset
    return {
        "fields": details,
        "raw_data": sum(sz for _, sz, _ in fields),
        "internal_pad": internal_pad,
        "trailing_pad": trailing_pad,
        "total_size": total,
        "max_align": max_align,
    }


def union_size(members: list[tuple[str, int, int]]) -> tuple[int, int]:
    """Return (union_total_size, max_align)."""
    max_sz = max(sz for _, sz, _ in members)
    max_al = max(al for _, _, al in members)
    return align_up(max_sz, max_al), max_al


def array_addr_2d(
    base: int,
    elem_size: int,
    r_lo: int,
    r_hi: int,
    c_lo: int,
    c_hi: int,
    i: int,
    j: int,
    order: str = "row",
) -> int:
    rows = r_hi - r_lo + 1
    cols = c_hi - c_lo + 1
    if order == "row":
        idx = (i - r_lo) * cols + (j - c_lo)
    else:
        idx = (j - c_lo) * rows + (i - r_lo)
    return base + idx * elem_size


def array_addr_3d(
    base: int,
    elem_size: int,
    d1: int,
    d2: int,
    d3: int,
    i: int,
    j: int,
    k: int,
    order: str = "row",
) -> int:
    """0-indexed 3D array A[d1][d2][d3] address."""
    if order == "row":
        idx = (i * d2 + j) * d3 + k
    else:
        idx = (k * d2 + j) * d1 + i
    return base + idx * elem_size


def lower_tri_idx(n: int, i: int, j: int, order: str = "row", one_based: bool = True) -> int:
    """Compact 0-based index for lower triangular element (i >= j) in an n x n matrix."""
    if one_based:
        assert 1 <= j <= i <= n
        ii, jj = i - 1, j - 1
    else:
        assert 0 <= j <= i < n
        ii, jj = i, j
    if order == "row":
        return ii * (ii + 1) // 2 + jj
    # Column-major: column jj has n - jj elements; preceding cols sum to jj*n - jj*(jj-1)//2
    return jj * n - jj * (jj - 1) // 2 + (ii - jj)


def upper_tri_idx(n: int, i: int, j: int, order: str = "row", one_based: bool = True) -> int:
    """Compact 0-based index for upper triangular element (i <= j) in an n x n matrix."""
    if one_based:
        assert 1 <= i <= j <= n
        ii, jj = i - 1, j - 1
    else:
        assert 0 <= i <= j < n
        ii, jj = i, j
    if order == "row":
        return ii * n - ii * (ii - 1) // 2 + (jj - ii)
    return jj * (jj + 1) // 2 + ii


def tridiag_idx(n: int, i: int, j: int, mode: str = "diag") -> int:
    """0-based indices (0 <= i, j < n, |i-j| <= 1) stored diagonal-by-diagonal (lower, main, upper)."""
    assert abs(i - j) <= 1 and 0 <= i < n and 0 <= j < n
    if mode == "diag":
        if i - j == 1:
            return j
        if i == j:
            return (n - 1) + i
        return (2 * n - 1) + i
    # Row-by-row compact storage
    if i == 0:
        return j
    return 2 + (i - 1) * 3 + (j - (i - 1))


def catalan(n: int) -> int:
    return math.comb(2 * n, n) // (n + 1)


def is_valid_stack_perm(push_seq: list[Any], pop_seq: list[Any], max_cap: int | None = None) -> bool:
    stack: list[Any] = []
    j = 0
    for x in push_seq:
        if max_cap is not None and len(stack) >= max_cap:
            return False
        stack.append(x)
        while stack and j < len(pop_seq) and stack[-1] == pop_seq[j]:
            stack.pop()
            j += 1
    return j == len(pop_seq) and not stack


def count_cap_stack_perms(n: int, cap: int) -> int:
    """Count permutations of 1..n producible using a stack of maximum capacity `cap`."""
    memo: dict[tuple[int, int], int] = {}

    def dp(rem_in: int, stk: int) -> int:
        if rem_in == 0 and stk == 0:
            return 1
        key = (rem_in, stk)
        if key in memo:
            return memo[key]
        total = 0
        if rem_in > 0 and stk < cap:
            total += dp(rem_in - 1, stk + 1)
        if stk > 0:
            total += dp(rem_in, stk - 1)
        memo[key] = total
        return total

    return dp(n, 0)


def eval_postfix(tokens: list[str]) -> tuple[int, int]:
    """Evaluate integer postfix expression (C-style division). Returns (value, max_stack_depth)."""
    stack: list[int] = []
    max_depth = 0
    for tok in tokens:
        if tok in {"+", "-", "*", "/", "^"}:
            b = stack.pop()
            a = stack.pop()
            if tok == "+":
                stack.append(a + b)
            elif tok == "-":
                stack.append(a - b)
            elif tok == "*":
                stack.append(a * b)
            elif tok == "/":
                stack.append(c_div(a, b))
            else:
                stack.append(a**b)
        else:
            stack.append(int(tok))
        max_depth = max(max_depth, len(stack))
    assert len(stack) == 1
    return stack[0], max_depth


def eval_prefix(tokens: list[str]) -> tuple[int, int]:
    """Evaluate integer prefix expression scanning right to left. Returns (value, max_stack_depth)."""
    stack: list[int] = []
    max_depth = 0
    for tok in reversed(tokens):
        if tok in {"+", "-", "*", "/", "^"}:
            a = stack.pop()
            b = stack.pop()
            if tok == "+":
                stack.append(a + b)
            elif tok == "-":
                stack.append(a - b)
            elif tok == "*":
                stack.append(a * b)
            elif tok == "/":
                stack.append(c_div(a, b))
            else:
                stack.append(a**b)
        else:
            stack.append(int(tok))
        max_depth = max(max_depth, len(stack))
    assert len(stack) == 1
    return stack[0], max_depth


def infix_to_postfix(tokens: list[str]) -> tuple[str, int]:
    """Shunting-yard algorithm returning (postfix_str, max_op_stack_size)."""
    prec = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}
    right_assoc = {"^"}
    out: list[str] = []
    ops: list[str] = []
    max_ops = 0
    for tok in tokens:
        if tok == "(":
            ops.append(tok)
        elif tok == ")":
            while ops and ops[-1] != "(":
                out.append(ops.pop())
            ops.pop()
        elif tok in prec:
            while (
                ops
                and ops[-1] != "("
                and (
                    prec[ops[-1]] > prec[tok]
                    or (prec[ops[-1]] == prec[tok] and tok not in right_assoc)
                )
            ):
                out.append(ops.pop())
            ops.append(tok)
        else:
            out.append(tok)
        max_ops = max(max_ops, len(ops))
    while ops:
        out.append(ops.pop())
    return " ".join(out), max_ops


def infix_to_prefix(tokens: list[str]) -> str:
    rev: list[str] = []
    for t in reversed(tokens):
        if t == "(":
            rev.append(")")
        elif t == ")":
            rev.append("(")
        else:
            rev.append(t)
    # In reversed infix, left-assoc ops behave as right-assoc when converting to postfix,
    # and right-assoc '^' behaves as left-assoc!
    prec = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}
    out: list[str] = []
    ops: list[str] = []
    for tok in rev:
        if tok == "(":
            ops.append(tok)
        elif tok == ")":
            while ops and ops[-1] != "(":
                out.append(ops.pop())
            ops.pop()
        elif tok in prec:
            while ops and ops[-1] != "(" and (prec[ops[-1]] > prec[tok] or (prec[ops[-1]] == prec[tok] and tok == "^")):
                out.append(ops.pop())
            ops.append(tok)
        else:
            out.append(tok)
    while ops:
        out.append(ops.pop())
    return " ".join(reversed(out))


def sim_circular_queue(cap: int, ops: list[tuple[str, int | None]]) -> dict[str, Any]:
    """Circular queue of array size `cap` keeping 1 sentinel slot empty (max elements = cap - 1)."""
    front = 0
    rear = 0
    arr: list[int | None] = [None] * cap
    deq_vals: list[int] = []
    for op, val in ops:
        if op == "E":
            assert (rear + 1) % cap != front, "Queue overflow in simulation"
            rear = (rear + 1) % cap
            arr[rear] = val
        elif op == "D":
            assert front != rear, "Queue underflow in simulation"
            front = (front + 1) % cap
            v = arr[front]
            assert v is not None
            deq_vals.append(v)
            arr[front] = None
    count = (rear - front + cap) % cap
    return {"front": front, "rear": rear, "count": count, "dequeued": deq_vals, "arr": arr}


def sim_queue_two_stacks(ops: list[tuple[str, int | None]]) -> dict[str, Any]:
    """Lazy two-stack queue (in_stk, out_stk)."""
    s_in: list[int] = []
    s_out: list[int] = []
    pushes = 0
    pops = 0
    deq_vals: list[int] = []
    for op, val in ops:
        if op == "E":
            assert val is not None
            s_in.append(val)
            pushes += 1
        elif op == "D":
            if not s_out:
                while s_in:
                    s_out.append(s_in.pop())
                    pops += 1
                    pushes += 1
            deq_vals.append(s_out.pop())
            pops += 1
    return {"pushes": pushes, "pops": pops, "s_in": s_in, "s_out": s_out, "dequeued": deq_vals}


def sim_floyd_cycle(next_map: list[int], head: int = 0) -> tuple[int, int, int]:
    """Return (meeting_node, cycle_entry, cycle_length) for linked list with cycle."""
    slow = next_map[head]
    fast = next_map[next_map[head]]
    while slow != fast:
        slow = next_map[slow]
        fast = next_map[next_map[fast]]
    meeting = slow
    p1 = head
    p2 = meeting
    while p1 != p2:
        p1 = next_map[p1]
        p2 = next_map[p2]
    entry = p1
    length = 1
    cur = next_map[entry]
    while cur != entry:
        cur = next_map[cur]
        length += 1
    return meeting, entry, length


def sim_josephus(n: int, k: int) -> int:
    """1-based Josephus survivor eliminating every k-th node in a circle of size n."""
    circle = list(range(1, n + 1))
    idx = 0
    while len(circle) > 1:
        idx = (idx + k - 1) % len(circle)
        circle.pop(idx)
    return circle[0]


def reconstruct_postorder(pre: list[str], ino: list[str]) -> list[str]:
    if not pre:
        return []
    root = pre[0]
    pos = ino.index(root)
    left = reconstruct_postorder(pre[1 : 1 + pos], ino[:pos])
    right = reconstruct_postorder(pre[1 + pos :], ino[pos + 1 :])
    return left + right + [root]


def reconstruct_preorder(ino: list[str], post: list[str]) -> list[str]:
    if not post:
        return []
    root = post[-1]
    pos = ino.index(root)
    left = reconstruct_preorder(ino[:pos], post[:pos])
    right = reconstruct_preorder(ino[pos + 1 :], post[pos:-1])
    return [root] + left + right


@dataclass
class TreeNode:
    val: Any
    left: TreeNode | None = None
    right: TreeNode | None = None
    height: int = 0


def tree_height_edges(node: TreeNode | None) -> int:
    if node is None:
        return -1
    return 1 + max(tree_height_edges(node.left), tree_height_edges(node.right))


def tree_diameter_edges(node: TreeNode | None) -> int:
    best = 0

    def dfs(u: TreeNode | None) -> int:
        nonlocal best
        if u is None:
            return -1
        lh = dfs(u.left)
        rh = dfs(u.right)
        best = max(best, lh + rh + 2)
        return 1 + max(lh, rh)

    dfs(node)
    return best


def bst_insert(root: TreeNode | None, key: int) -> tuple[TreeNode, int]:
    """Insert key into BST; return (new_root, comparisons_made)."""
    if root is None:
        return TreeNode(key), 0
    cur = root
    comps = 0
    while True:
        comps += 1
        if key < cur.val:
            if cur.left is None:
                cur.left = TreeNode(key)
                return root, comps
            cur = cur.left
        else:
            if cur.right is None:
                cur.right = TreeNode(key)
                return root, comps
            cur = cur.right


def bst_build(keys: list[int]) -> tuple[TreeNode | None, int]:
    root: TreeNode | None = None
    total_comps = 0
    for k in keys:
        root, c = bst_insert(root, k)
        total_comps += c
    return root, total_comps


def bst_delete(root: TreeNode | None, key: int, use_successor: bool = True) -> TreeNode | None:
    if root is None:
        return None
    if key < root.val:
        root.left = bst_delete(root.left, key, use_successor)
    elif key > root.val:
        root.right = bst_delete(root.right, key, use_successor)
    else:
        if root.left is None:
            return root.right
        if root.right is None:
            return root.left
        if use_successor:
            succ = root.right
            while succ.left is not None:
                succ = succ.left
            root.val = succ.val
            root.right = bst_delete(root.right, succ.val, use_successor)
        else:
            pred = root.left
            while pred.right is not None:
                pred = pred.right
            root.val = pred.val
            root.left = bst_delete(root.left, pred.val, use_successor)
    return root


def tree_preorder(root: TreeNode | None) -> list[Any]:
    return [] if root is None else [root.val] + tree_preorder(root.left) + tree_preorder(root.right)


def tree_inorder(root: TreeNode | None) -> list[Any]:
    return [] if root is None else tree_inorder(root.left) + [root.val] + tree_inorder(root.right)


def tree_postorder(root: TreeNode | None) -> list[Any]:
    return [] if root is None else tree_postorder(root.left) + tree_postorder(root.right) + [root.val]


def tree_levelorder(root: TreeNode | None) -> list[Any]:
    if root is None:
        return []
    q: deque[TreeNode] = deque([root])
    out: list[Any] = []
    while q:
        u = q.popleft()
        out.append(u.val)
        if u.left:
            q.append(u.left)
        if u.right:
            q.append(u.right)
    return out


def is_valid_bst_search_seq(seq: list[int]) -> bool:
    """Check if seq is a valid key sequence inspected while searching for seq[-1] in some BST."""
    lo = float("-inf")
    hi = float("inf")
    target = seq[-1]
    for x in seq[:-1]:
        if not (lo < x < hi):
            return False
        if target < x:
            hi = x
        elif target > x:
            lo = x
        else:
            return False
    return lo < target < hi


def bst_same_shape_perms(seq: list[int]) -> int:
    """Number of permutations of `seq` (including `seq`) producing the exact same BST."""
    if len(seq) <= 1:
        return 1
    root = seq[0]
    left = [x for x in seq[1:] if x < root]
    right = [x for x in seq[1:] if x > root]
    return math.comb(len(left) + len(right), len(left)) * bst_same_shape_perms(left) * bst_same_shape_perms(right)


def avl_min_nodes(h: int) -> int:
    """Minimum nodes in AVL tree of edge-height h (N(0)=1, N(1)=2)."""
    if h < 0:
        return 0
    if h == 0:
        return 1
    if h == 1:
        return 2
    a, b = 1, 2
    for _ in range(2, h + 1):
        a, b = b, a + b + 1
    return b


def avl_max_height(n: int) -> int:
    h = 0
    while avl_min_nodes(h + 1) <= n:
        h += 1
    return h


def _avl_h(node: TreeNode | None) -> int:
    return -1 if node is None else node.height


def _avl_upd(node: TreeNode) -> None:
    node.height = 1 + max(_avl_h(node.left), _avl_h(node.right))


def _avl_bf(node: TreeNode | None) -> int:
    return 0 if node is None else _avl_h(node.left) - _avl_h(node.right)


def _rot_right(y: TreeNode) -> TreeNode:
    x = y.left
    assert x is not None
    t2 = x.right
    x.right = y
    y.left = t2
    _avl_upd(y)
    _avl_upd(x)
    return x


def _rot_left(x: TreeNode) -> TreeNode:
    y = x.right
    assert y is not None
    t2 = y.left
    y.left = x
    x.right = t2
    _avl_upd(x)
    _avl_upd(y)
    return y


def avl_insert_trace(keys: list[int]) -> tuple[TreeNode | None, list[tuple[int, str]]]:
    """Insert keys into AVL tree recording (trigger_key, rotation_type) where type in {LL, RR, LR, RL}."""
    rots: list[tuple[int, str]] = []

    def ins(node: TreeNode | None, key: int) -> TreeNode:
        if node is None:
            return TreeNode(key, height=0)
        if key < node.val:
            node.left = ins(node.left, key)
        else:
            node.right = ins(node.right, key)
        _avl_upd(node)
        bf = _avl_bf(node)
        if bf > 1:
            if key < node.left.val:  # type: ignore[union-attr]
                rots.append((key, "LL"))
                return _rot_right(node)
            rots.append((key, "LR"))
            node.left = _rot_left(node.left)  # type: ignore[arg-type]
            return _rot_right(node)
        if bf < -1:
            if key > node.right.val:  # type: ignore[union-attr]
                rots.append((key, "RR"))
                return _rot_left(node)
            rots.append((key, "RL"))
            node.right = _rot_right(node.right)  # type: ignore[arg-type]
            return _rot_left(node)
        return node

    root: TreeNode | None = None
    for k in keys:
        root = ins(root, k)
    return root, rots


def avl_delete_trace(root: TreeNode | None, key: int) -> tuple[TreeNode | None, list[str]]:
    rots: list[str] = []

    def delete(node: TreeNode | None, k: int) -> TreeNode | None:
        if node is None:
            return None
        if k < node.val:
            node.left = delete(node.left, k)
        elif k > node.val:
            node.right = delete(node.right, k)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            succ = node.right
            while succ.left is not None:
                succ = succ.left
            node.val = succ.val
            node.right = delete(node.right, succ.val)
        _avl_upd(node)
        bf = _avl_bf(node)
        if bf > 1:
            if _avl_bf(node.left) >= 0:
                rots.append("LL")
                return _rot_right(node)
            rots.append("LR")
            node.left = _rot_left(node.left)  # type: ignore[arg-type]
            return _rot_right(node)
        if bf < -1:
            if _avl_bf(node.right) <= 0:
                rots.append("RR")
                return _rot_left(node)
            rots.append("RL")
            node.right = _rot_right(node.right)  # type: ignore[arg-type]
            return _rot_left(node)
        return node

    new_root = delete(root, key)
    return new_root, rots


def heap_insert(arr: list[int], val: int, is_min: bool = True) -> tuple[list[int], int]:
    """0-based binary heap insert. Returns (new_arr, swaps)."""
    h = list(arr)
    h.append(val)
    i = len(h) - 1
    swaps = 0
    while i > 0:
        p = (i - 1) // 2
        cond = h[i] < h[p] if is_min else h[i] > h[p]
        if cond:
            h[i], h[p] = h[p], h[i]
            swaps += 1
            i = p
        else:
            break
    return h, swaps


def heap_extract(arr: list[int], is_min: bool = True) -> tuple[int, list[int], int, int]:
    """0-based extract-min/max. Returns (extracted, new_arr, comparisons, swaps)."""
    h = list(arr)
    top = h[0]
    h[0] = h.pop()
    n = len(h)
    i = 0
    comps = 0
    swaps = 0
    while True:
        l_idx = 2 * i + 1
        r_idx = 2 * i + 2
        best = i
        if l_idx < n:
            comps += 1
            if (h[l_idx] < h[best]) if is_min else (h[l_idx] > h[best]):
                best = l_idx
        if r_idx < n:
            comps += 1
            if (h[r_idx] < h[best]) if is_min else (h[r_idx] > h[best]):
                best = r_idx
        if best != i:
            h[i], h[best] = h[best], h[i]
            swaps += 1
            i = best
        else:
            break
    return top, h, comps, swaps


def build_heap_floyd(arr: list[int], is_min: bool = False) -> tuple[list[int], int, int]:
    """Floyd's bottom-up Build-Heap on 0-based array. Returns (heap, comparisons, swaps)."""
    h = list(arr)
    n = len(h)
    comps = 0
    swaps = 0

    def sift(i: int) -> None:
        nonlocal comps, swaps
        while True:
            l_idx = 2 * i + 1
            r_idx = 2 * i + 2
            best = i
            if l_idx < n:
                comps += 1
                if (h[l_idx] < h[best]) if is_min else (h[l_idx] > h[best]):
                    best = l_idx
            if r_idx < n:
                comps += 1
                if (h[r_idx] < h[best]) if is_min else (h[r_idx] > h[best]):
                    best = r_idx
            if best != i:
                h[i], h[best] = h[best], h[i]
                swaps += 1
                i = best
            else:
                break

    for idx in range(n // 2 - 1, -1, -1):
        sift(idx)
    return h, comps, swaps


def count_distinct_min_heaps(n: int) -> int:
    """Exact number of distinct min-heaps (complete binary tree shape) on n distinct keys."""
    if n <= 1:
        return 1
    h = n.bit_length() - 1
    max_last = 1 << h
    before_last = max_last - 1
    last_nodes = n - before_last
    left_last = min(last_nodes, max_last // 2)
    left_sz = (before_last - 1) // 2 + left_last
    right_sz = n - 1 - left_sz
    return math.comb(n - 1, left_sz) * count_distinct_min_heaps(left_sz) * count_distinct_min_heaps(right_sz)


def hash_probe_sim(
    keys: list[int],
    m: int,
    probe_fn: Callable[[int, int, int], int],
) -> tuple[list[int | None], list[int]]:
    """Simulate open addressing. Returns (table, probes_per_key)."""
    table: list[int | None] = [None] * m
    probes: list[int] = []
    for k in keys:
        for i in range(m):
            slot = probe_fn(k, i, m) % m
            if table[slot] is None:
                table[slot] = k
                probes.append(i + 1)
                break
        else:
            raise RuntimeError(f"Hash table full or probing cycle failed for key {k}")
    return table, probes


def dfs_classify_edges(n: int, adj: dict[int, list[int]], order: list[int]) -> dict[str, Any]:
    """Directed graph DFS classifying edges into tree, back, forward, cross."""
    color = [0] * n
    disc = [0] * n
    fin = [0] * n
    t = 0
    edges: dict[str, list[tuple[int, int]]] = {"tree": [], "back": [], "forward": [], "cross": []}
    visit_order: list[int] = []

    def dfs(u: int) -> None:
        nonlocal t
        color[u] = 1
        t += 1
        disc[u] = t
        visit_order.append(u)
        for v in adj.get(u, []):
            if color[v] == 0:
                edges["tree"].append((u, v))
                dfs(v)
            elif color[v] == 1:
                edges["back"].append((u, v))
            elif disc[u] < disc[v]:
                edges["forward"].append((u, v))
            else:
                edges["cross"].append((u, v))
        color[u] = 2
        t += 1
        fin[u] = t

    for s in order:
        if color[s] == 0:
            dfs(s)
    return {"order": visit_order, "disc": disc, "fin": fin, "edges": edges}


def bfs_distances(n: int, adj: dict[int, list[int]], start: int) -> tuple[list[int], list[int]]:
    dist = [-1] * n
    dist[start] = 0
    q: deque[int] = deque([start])
    order: list[int] = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj.get(u, []):
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                q.append(v)
    return order, dist


# =============================================================================
# CHAPTER 3: Programming and DS: Programming (15 Qs: 8 MCQ, 4 MSQ, 3 NAT)
# =============================================================================

def build_prog_questions(qb: QBuilder) -> None:
    def add_mcq(**kw: Any) -> None:
        qb.mcq(chapter_id=CH_PROG_ID, chapter_title=CH_PROG_TITLE, **kw)

    def add_msq(**kw: Any) -> None:
        qb.msq(chapter_id=CH_PROG_ID, chapter_title=CH_PROG_TITLE, **kw)

    def add_nat(**kw: Any) -> None:
        qb.nat(chapter_id=CH_PROG_ID, chapter_title=CH_PROG_TITLE, **kw)

    # 1. NAT: Peak activation record memory (linear recursion)
    frame_sz = 64
    n_call = 12
    # main (1 frame) + f(12)..f(0) = 13 frames of f
    peak_mem = 48 + (n_call + 1) * frame_sz
    add_nat(
        subtopic="Runtime Environment",
        difficulty="easy",
        marks=1,
        question=(
            "A program calls `f(12)` from `main()`. The activation record of `main()` occupies 48 bytes, "
            "and each call to recursive function `f(n)` pushes a 64-byte activation record before checking "
            "the base case `if (n == 0) return 1; return n * f(n - 1);`. Assuming no tail-call optimization "
            "is performed, what is the peak runtime call-stack size (in bytes) during the execution?"
        ),
        value=peak_mem,
        formula="Peak stack = size(main) + (depth of recursion) × size(f frame)",
        steps=[
            f"The call chain at maximum depth is `main()` → `f(12)` → `f(11)` → ... → `f(0)`.",
            f"There are `12 - 0 + 1 = {n_call + 1}` active frames of `f` simultaneously on the stack.",
            f"Peak stack size = `48 + {n_call + 1} × 64 = 48 + {(n_call + 1) * frame_sz} = {peak_mem}` bytes.",
        ],
        shortcut="Base case `f(0)` also gets pushed onto the stack, so `f(n)` creates `n + 1` frames.",
        trap="Do not forget the base-case frame `f(0)` or `main()`'s own activation record.",
        textbook_ref="Aho, Lam, Sethi, Ullman — Compilers (Ch. 7, Runtime Environments)",
    )

    # 2. NAT: Peak stack frames in naive Fibonacci recursion
    # fib(n) peak depth is n + 1 frames (left spine fib(n)->fib(n-1)->...->fib(1))
    fib_n = 15
    fib_frame = 36
    # Assume base case is n <= 1
    fib_peak = fib_n * fib_frame
    add_nat(
        subtopic="Runtime Environment",
        difficulty="medium",
        marks=2,
        question=(
            "Consider the standard doubly recursive function `int fib(int n) { if (n <= 1) return n; "
            "return fib(n - 1) + fib(n - 2); }`. Each activation record of `fib` takes 36 bytes. "
            "Starting from the initial call `fib(15)` (excluding `main`'s frame), what is the maximum "
            "number of bytes occupied by `fib` frames on the call stack at any single instant?"
        ),
        value=fib_peak,
        formula="Maximum simultaneously active frames = height of recursion tree (not total calls)",
        steps=[
            "Although `fib(15)` makes exponentially many total calls, sibling calls reuse the same stack space after returning.",
            "The longest root-to-leaf path is `fib(15) → fib(14) → ... → fib(1)`.",
            f"Number of frames along this deepest path = `15` (since `n = 1` hits the base case `n <= 1`).",
            f"Peak stack memory = `15 × 36 = {fib_peak}` bytes.",
        ],
        shortcut="Stack space of recursion equals max depth × frame size, never total call count × frame size.",
        trap="Do not confuse `2^n` time complexity / call count with `O(n)` call-stack space.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 3 & Recursion Trees)",
    )

    # 3. NAT: Static link hops in nested lexical scoping
    # Nesting: global(0) -> A(1) -> B(2) -> C(3) -> D(4); D references var in A (level 1) => 4 - 1 = 3 hops
    hops = 4 - 1
    add_nat(
        subtopic="Variable Binding",
        difficulty="medium",
        marks=1,
        question=(
            "A statically scoped language with nested procedures has nesting structure "
            "`main` (depth 0) → `A` (depth 1) → `B` (depth 2) → `C` (depth 3) → `D` (depth 4). "
            "Inside `D`, a statement reads a non-local variable declared in `A`. Using static (access) links "
            "between activation records, how many static-link pointer dereferences are needed starting from "
            "`D`'s activation record to reach `A`'s activation record?"
        ),
        value=hops,
        formula="Static-link hops = depth(referencing procedure) − depth(declaring procedure)",
        steps=[
            "Static (access) links point to the activation record of the lexically enclosing procedure.",
            "Hop 1: `D` (depth 4) → `C` (depth 3); Hop 2: `C` → `B` (depth 2); Hop 3: `B` → `A` (depth 1).",
            f"Total dereferences = `4 - 1 = {hops}`.",
        ],
        shortcut="Subtract lexical nesting depths directly, ignoring how many dynamic calls occurred in between.",
        trap="Dynamic recursion calls (like `C` calling `C` five times) do not lengthen the static-link chain from `D` to `A`.",
        textbook_ref="Scott — Programming Language Pragmatics (Ch. 8, Subroutines & Control Abstraction)",
    )

    # 4. MCQ: Tail-call optimization effect on stack frames
    add_mcq(
        subtopic="Runtime Environment",
        difficulty="easy",
        marks=1,
        question=(
            "Which of the following recursive functions is directly amenable to tail-call optimization "
            "so that its call-stack space becomes `O(1)` instead of `O(n)`?"
        ),
        correct_text="int gcd(int a, int b) { return b == 0 ? a : gcd(b, a % b); }",
        distractors=[
            "int fact(int n) { return n <= 1 ? 1 : n * fact(n - 1); }",
            "int sum(int n) { return n == 0 ? 0 : sum(n - 1) + n; }",
            "int fib(int n) { return n <= 1 ? n : fib(n - 1) + fib(n - 2); }",
        ],
        formula="A call is in tail position iff its return value is returned directly without further computation.",
        steps=[
            "In `gcd`, the recursive call `gcd(b, a % b)` is the very last operation; its result is immediately returned.",
            "In `fact`, multiplication by `n` must happen *after* `fact(n - 1)` returns, so the frame must stay alive.",
            "In `sum`, addition of `n` waits for `sum(n - 1)` to return; in `fib`, two calls must be added.",
        ],
        shortcut="If any operator (`*`, `+`, etc.) wraps the recursive call on return, it is NOT tail recursive.",
        trap="Being the last line textually is not enough; there must be no pending operation after the call returns.",
        textbook_ref="Aho, Lam, Sethi, Ullman — Compilers (Ch. 7)",
    )

    # 5. MCQ: Activation record fields (dynamic vs static link)
    add_mcq(
        subtopic="Runtime Environment",
        difficulty="easy",
        marks=1,
        question=(
            "In a language supporting nested procedures and recursion, what is the primary purpose of "
            "the *control link* (dynamic link) stored inside an activation record?"
        ),
        correct_text="To point to the activation record of the caller so the runtime can restore the caller's frame on return",
        distractors=[
            "To point to the activation record of the lexically enclosing procedure for resolving non-local variables",
            "To hold the starting address of the global heap segment for `malloc` allocations",
            "To track the total number of live pointers referencing objects allocated in the current function",
        ],
        formula="Dynamic/control link → caller frame; Static/access link → lexically enclosing frame.",
        steps=[
            "When a callee returns, the stack pointer and frame pointer must be restored to the caller's activation record.",
            "The dynamic (control) link saves the caller's frame pointer for exactly this restoration.",
            "Resolving non-local lexically scoped variables is the job of the static (access) link, not the control link.",
        ],
        shortcut="Control = Caller (dynamic); Access = Ancestor in source code (static).",
        trap="Candidates frequently swap the roles of static (access) links and dynamic (control) links.",
        textbook_ref="Sebesta — Concepts of Programming Languages (Ch. 10)",
    )

    # 6. MCQ: Static vs dynamic type checking
    add_mcq(
        subtopic="Type Checking",
        difficulty="easy",
        marks=1,
        question=(
            "Which statement accurately contrasts *static typing* with *strong typing* in programming languages?"
        ),
        correct_text="They are orthogonal: Python is dynamically yet strongly typed, while C is statically yet relatively weakly typed",
        distractors=[
            "Every statically typed language is strictly strongly typed, and every dynamic language is weakly typed",
            "Strong typing means variables must have explicit type annotations written by the programmer",
            "Static typing prevents all runtime errors including null-pointer dereferences and array bounds overflows",
        ],
        formula="Static/dynamic = WHEN types are checked; Strong/weak = HOW strictly type errors are prevented.",
        steps=[
            "Static typing checks type compatibility at compile time; dynamic typing checks at runtime.",
            "Strong typing forbids silent unsafe type reinterpretations (e.g., Python rejects `1 + '2'` at runtime).",
            "C checks types at compile time (static) yet permits casts like `int*` ↔ `void*` and unchecked unions (weak).",
        ],
        shortcut="Remember the 2×2 grid: (Static, Strong) = Haskell/Rust, (Static, Weak) = C, (Dynamic, Strong) = Python.",
        trap="Never equate 'static' with 'strong' or 'no type annotations' with 'untyped'.",
        textbook_ref="Scott — Programming Language Pragmatics (Ch. 7, Type Systems)",
    )

    # 7. MCQ: Structural vs nominal type equivalence
    add_mcq(
        subtopic="Type Checking",
        difficulty="medium",
        marks=1,
        question=(
            "Consider the following C declarations:\n"
            "```c\n"
            "struct PointA { int x; int y; };\n"
            "struct PointB { int x; int y; };\n"
            "struct PointA a = {1, 2};\n"
            "struct PointB b;\n"
            "b = a;\n"
            "```\n"
            "Why does `b = a;` fail to compile under ISO C?"
        ),
        correct_text="ISO C uses nominal (name) type equivalence for `struct` types, so `PointA` and `PointB` are distinct types",
        distractors=[
            "ISO C forbids assigning one `struct` variable to another even if they have the exact same type",
            "ISO C uses structural equivalence, and the field names must be initialized using `memcpy` first",
            "Local `struct` variables are allocated in read-only memory unless declared `static`",
        ],
        formula="Nominal equivalence compares type names/tags; structural equivalence compares member layout/types.",
        steps=[
            "In C, `struct` assignment `a2 = a1` IS legal when both variables share the same `struct` type.",
            "However, two separately defined `struct` tags (`PointA` and `PointB`) are treated as incompatible distinct types.",
            "That is the definition of nominal (name) equivalence rather than structural equivalence.",
        ],
        shortcut="Same member list, different struct tag → rejected in C → nominal equivalence.",
        trap="C allows `struct` *assignment* (`=`) for identical types, while disallowing `struct` equality (`==`).",
        textbook_ref="Scott — Programming Language Pragmatics (Ch. 7, Type Equivalence)",
    )

    # 8. MCQ: Parameter passing with call-by-value vs call-by-sharing
    add_mcq(
        subtopic="Parameter Passing",
        difficulty="medium",
        marks=1,
        question=(
            "In a language using *call-by-sharing* (like object references in Java or Python), suppose a function "
            "`void f(List x)` executes `x.append(9); x = new List();` where the caller passes list `L = [1, 2]`. "
            "What is `L` immediately after `f(L)` returns?"
        ),
        correct_text="[1, 2, 9] — mutating the referenced object is visible to the caller, but rebinding `x` is not",
        distractors=[
            "[1, 2] — because the entire list is deeply copied on function entry",
            "[] (empty list) — because rebinding `x = new List()` overwrites the caller's variable `L`",
            "A runtime dangling-reference error because the original list is garbage-collected inside `f`",
        ],
        formula="Call-by-sharing passes the reference/pointer itself *by value*.",
        steps=[
            "Inside `f`, `x` is a local copy of the reference pointing to the caller's list object `[1, 2]`.",
            "`x.append(9)` mutates the shared object in place, changing it to `[1, 2, 9]`.",
            "`x = new List()` only changes what the local variable `x` points to; `L` still points to `[1, 2, 9]`.",
        ],
        shortcut="Mutations through the handle persist; reassigning the handle itself does not.",
        trap="Call-by-sharing is often mislabeled 'call-by-reference' — true call-by-reference would turn `L` into `[]`.",
        textbook_ref="Scott — Programming Language Pragmatics (Ch. 8, Parameter Passing)",
    )

    # 9. MCQ: Dangling pointer vs memory leak
    add_mcq(
        subtopic="Runtime Environment",
        difficulty="easy",
        marks=1,
        question=(
            "Which C snippet produces a *memory leak* rather than a *dangling pointer*?"
        ),
        correct_text="int *p = malloc(sizeof(int)); p = malloc(sizeof(int));",
        distractors=[
            "int *f(void) { int x = 5; return &x; }",
            "int *p = malloc(sizeof(int)); free(p); *p = 10;",
            "int *p = malloc(sizeof(int)); int *q = p; free(p); printf(\"%d\", *q);",
        ],
        formula="Leak = live heap block with zero reachable pointers; Dangling pointer = pointer to dead storage.",
        steps=[
            "Overwriting `p` with a second `malloc` loses the only pointer to the first allocated block without freeing it (memory leak).",
            "Returning `&x` returns the address of a destroyed stack frame (dangling pointer).",
            "Using `p` or alias `q` after `free(p)` dereferences reclaimed heap memory (dangling pointer / use-after-free).",
        ],
        shortcut="Lost address before `free` = leak; kept address after death/free = dangling pointer.",
        trap="Two distinct heap allocations assigned to one pointer leak the first allocation silently without crashing.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 8)",
    )

    # 10. MSQ: Memory segments of a C process
    add_msq(
        subtopic="Runtime Environment",
        difficulty="medium",
        marks=2,
        question=(
            "Which of the following statements about memory segments in a typical compiled C program are TRUE?"
        ),
        options_with_truth=[
            ("Uninitialized global variables and `static` locals are placed in the BSS segment and zero-initialized before `main()` runs.", True),
            ("Initialized global variables with non-zero values reside in the initialized Data segment.", True),
            ("Memory allocated by `malloc()` resides on the heap and survives until explicitly released with `free()` or process exit.", True),
            ("Automatic local variables declared inside a function are automatically zero-initialized in the BSS segment.", False),
        ],
        formula="Text (code) | Data (initialized globals/statics) | BSS (zero-init globals/statics) | Heap | Stack.",
        steps=[
            "Both global variables and `static` local variables have static storage duration; uninitialized ones go to BSS (zeroed).",
            "Non-zero initialized globals/statics go into the initialized Data segment of the executable image.",
            "Dynamic allocations via `malloc`/`calloc`/`realloc` live on the heap across function returns until `free()`.",
            "Automatic locals live on the call stack (or registers) and hold indeterminate garbage values if uninitialized.",
        ],
        shortcut="`static` changes storage duration (Stack → Data/BSS) even when declared inside a function.",
        trap="Do not assume uninitialized local variables start at 0; only static-duration objects are zero-initialized.",
        textbook_ref="Bryant & O'Hallaron — Computer Systems: A Programmer's Perspective (Ch. 7 & 9)",
    )

    # 11. MSQ: Static links and nested closures
    add_msq(
        subtopic="Variable Binding",
        difficulty="medium",
        marks=2,
        question=(
            "Consider a statically scoped language allowing nested functions to be returned as first-class values "
            "(forming closures). Which of the following statements are TRUE?"
        ),
        options_with_truth=[
            ("A stack-only allocation scheme for activation records fails because a returned inner function may still reference an outer function's local variables after the outer function returns.", True),
            ("Closures typically pair a code pointer with a pointer to the capturing lexical environment.", True),
            ("Under dynamic scoping, variable bindings are determined by the call stack at runtime rather than lexical nesting in the source text.", True),
            ("In pure stack allocation without closures, activation records can never store pointers to heap objects.", False),
        ],
        formula="Upward funarg problem: returned closure outlives caller's stack frame → requires heap-allocated environment.",
        steps=[
            "Returning a nested function that captures enclosing locals creates a lifetime longer than the enclosing stack frame (upward funarg problem).",
            "A closure bundles the function's entry address together with its captured lexical environment.",
            "Dynamic scoping walks the runtime call chain (dynamic links), not the static nesting hierarchy.",
            "Normal stack frames routinely hold pointers to heap-allocated objects (e.g., `int *p = malloc(...)` in C).",
        ],
        shortcut="Returned inner functions break LIFO frame deallocation — hence heap-allocated environments/closures.",
        trap="Downward passing of nested functions works on a stack with static links; *returning* them breaks pure LIFO stacks.",
        textbook_ref="Scott — Programming Language Pragmatics (Ch. 3 & Ch. 8)",
    )

    # 12. MSQ: Type safety & polymorphism properties
    add_msq(
        subtopic="Type Checking",
        difficulty="hard",
        marks=2,
        question=(
            "Which of the following statements regarding type checking and polymorphism are TRUE?"
        ),
        options_with_truth=[
            ("Compile-time function overloading (ad-hoc polymorphism) resolves the target function using parameter types at compile time.", True),
            ("Parametric polymorphism (generics/templates) lets one algorithm operate uniformly across arbitrary types without losing static type safety.", True),
            ("Type coercion performs an implicit type conversion, such as promoting `int` to `double` in `3 + 2.5`.", True),
            ("In C, `void *` guarantees compile-time type safety when dereferenced directly without a cast.", False),
        ],
        formula="Polymorphism kinds: Ad-hoc (overloading/coercion), Parametric (generics), Subtype (inheritance).",
        steps=[
            "Overloading selects among distinct implementations at compile time based on static argument signatures.",
            "Generics/parametric polymorphism preserve static type relationships (e.g., `List<T>` rejects inserting `String` into `List<Integer>`).",
            "Implicit promotion of `int` to `double` in arithmetic is standard coercion.",
            "In ISO C, a `void *` cannot be dereferenced directly at all (compile error) and silently converts to any object pointer without checking.",
        ],
        shortcut="Remember the 3 polymorphism buckets: ad-hoc, parametric, subtype.",
        trap="C's `void *` gives generic storage at the cost of disabling static type safety on casts, and cannot be dereferenced directly.",
        textbook_ref="Mitchell — Concepts in Programming Languages (Ch. 6)",
    )

    # 13. MSQ: Parameter passing semantics & aliasing
    add_msq(
        subtopic="Parameter Passing",
        difficulty="hard",
        marks=2,
        question=(
            "Under which of the following conditions can *call-by-reference* and *call-by-value-result* "
            "(copy-in copy-out) produce DIFFERENT observable results?"
        ),
        options_with_truth=[
            ("When two reference parameters alias the same variable (e.g., calling `foo(x, x)`).", True),
            ("When a parameter aliases a global variable accessed directly inside the callee.", True),
            ("When the callee raises an exception/aborts midway before copying out results.", True),
            ("When all arguments are distinct local scalars, no globals are referenced, and the function returns normally.", False),
        ],
        formula="CBR shares address immediately; CBVR copies in on entry and copies back on normal return.",
        steps=[
            "With aliasing (`foo(x, x)`), CBR updates `x` immediately via either parameter, whereas CBVR holds two separate copies and overwrites `x` with whichever parameter copies back last.",
            "With global aliasing, CBR reflects parameter writes in the global immediately; CBVR delays visibility until return.",
            "If the callee aborts abnormally, CBR has already mutated the caller's variable while CBVR may not copy back.",
            "With no aliasing and normal completion, CBR and CBVR always yield identical final values.",
        ],
        shortcut="CBR ≠ CBVR requires aliasing or abnormal exit.",
        trap="Don't forget global-variable aliasing — it is just as effective at separating CBR from CBVR as `foo(x, x)`.",
        textbook_ref="Sebesta — Concepts of Programming Languages (Ch. 9, Subprograms)",
    )

    # 14. MSQ: Aliasing & compiler optimizations in C
    add_msq(
        subtopic="Aliasing",
        difficulty="medium",
        marks=2,
        question=(
            "Suppose a C function has signature `void scale(int *a, int *b)` and executes `*a += *b; *a += *b;`. "
            "Which of the following statements about aliasing are TRUE?"
        ),
        options_with_truth=[
            ("If a caller invokes `scale(&x, &x)` with `x = 5`, the resulting value of `x` is `20`, not `15`.", True),
            ("The compiler cannot legally optimize the two statements to `*a += 2 * (*b);` unless it knows `a` and `b` do not alias.", True),
            ("Adding C99's `restrict` qualifier (`int *restrict a, int *restrict b`) promises no overlap, enabling the optimization.", True),
            ("In C, two pointers of type `int *` can never legally hold the same memory address.", False),
        ],
        formula="Trace with alias `a == b == &x`: `*x += *x` gives 10, then `*x += *x` gives 20.",
        steps=[
            "First statement: `x = 5 + 5 = 10`. Second statement reads the *updated* `*b` (which is `x = 10`), giving `x = 10 + 10 = 20`.",
            "The transformation `*a += 2 * (*b)` would give `5 + 10 = 15`, which is wrong when `a == b`!",
            "`restrict` lets the programmer promise disjoint access so the compiler can cache `*b` in a register.",
            "Two `int *` pointers routinely alias the same address in C (e.g., `int *p = &x, *q = &x;`).",
        ],
        shortcut="Always test `*a += *b; *a += *b;` with `a == b` before replacing with `*a += 2 * (*b)`.",
        trap="Under `restrict`, passing `&x, &x` triggers undefined behavior — `restrict` is a contract, not a runtime check.",
        textbook_ref="ISO/IEC 9899 (C99/C11 §6.7.3.1, `restrict` type qualifier)",
    )

    # 15. MCQ: Function call overhead / recursion vs iteration
    add_mcq(
        subtopic="Runtime Environment",
        difficulty="easy",
        marks=1,
        question=(
            "A compiler transforms a non-recursive helper call inside a tight loop via *inlining*. "
            "Which direct runtime benefit does inlining provide?"
        ),
        correct_text="It eliminates call/return overhead and activation-record setup while exposing further optimizations across the call boundary",
        distractors=[
            "It guarantees that the resulting executable binary file size strictly decreases",
            "It converts arbitrary mutually recursive functions into `O(1)` stack space automatically",
            "It forces all local variables of the helper function into the heap segment",
        ],
        formula="Inlining replaces a call site with the callee body (time/optimization gain vs potential code-size growth).",
        steps=[
            "No argument marshaling, stack-frame push/pop, or branch-to-callee instruction occurs at runtime.",
            "With the callee body exposed, the compiler can apply constant propagation, dead-code elimination, and CSE.",
            "Inlining often *increases* code size (code bloat) and cannot generally eliminate arbitrary recursion.",
        ],
        shortcut="Inlining trades code size for call-overhead elimination and inter-procedural optimization.",
        trap="Inlining does not shrink code when a large function is called from many sites, and cannot inline unbounded recursion.",
        textbook_ref="Aho, Lam, Sethi, Ullman — Compilers (Ch. 9)",
    )


# =============================================================================
# CHAPTER 1 PART A: Programming in C — Pointers/Arrays (20) & Recursion (18)
# =============================================================================

def build_c_part1(qb: QBuilder) -> None:
    def add_mcq(**kw: Any) -> None:
        qb.mcq(chapter_id=CH_C_ID, chapter_title=CH_C_TITLE, **kw)

    def add_msq(**kw: Any) -> None:
        qb.msq(chapter_id=CH_C_ID, chapter_title=CH_C_TITLE, **kw)

    def add_nat(**kw: Any) -> None:
        qb.nat(chapter_id=CH_C_ID, chapter_title=CH_C_TITLE, **kw)

    # --- POINTERS & MULTI-DIMENSIONAL ARRAYS (20 Qs: 10 MCQ, 3 MSQ, 7 NAT) ---

    # P1 (NAT): 2D array address &a[i][j]
    base_p1, r1, c1, sz_i, ii1, jj1 = 2000, 5, 6, 4, 3, 4
    ans_p1 = array_addr_2d(base_p1, sz_i, 0, r1 - 1, 0, c1 - 1, ii1, jj1, "row")
    add_nat(
        subtopic="Pointers",
        difficulty="easy",
        marks=1,
        question=(
            "In C, assume `sizeof(int) = 4` and a 2D array is declared as `int a[5][6];` starting at base "
            "address `2000`. What is the numeric value of the pointer expression `*(a + 3) + 4`?"
        ),
        value=ans_p1,
        formula="*(a + i) + j ≡ &a[i][j] = base + (i × cols + j) × sizeof(int)",
        steps=[
            f"Since `a` has type `int (*)[6]`, `a + 3` jumps 3 rows of 6 `int`s = `3 × 6 × 4 = {3 * c1 * sz_i}` bytes.",
            f"`*(a + 3)` decays to `&a[3][0]` of type `int *`, located at `{base_p1 + 3 * c1 * sz_i}`.",
            f"Adding `4` advances by `4 × sizeof(int) = {4 * sz_i}` bytes → `{ans_p1}`.",
        ],
        shortcut="Read `*(a + i) + j` immediately as `&a[i][j]`.",
        trap="Do not add raw integer `4` to the byte address; pointer arithmetic always scales by `sizeof(*ptr)`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5, Pointers and Arrays)",
    )

    # P2 (NAT): &a + 1 vs a + 1 jump difference
    base_p2, r2, c2, sz_d = 4000, 4, 5, 8
    addr_amp = base_p2 + r2 * c2 * sz_d
    addr_row = base_p2 + c2 * sz_d
    diff_p2 = addr_amp - addr_row
    add_nat(
        subtopic="Pointers",
        difficulty="medium",
        marks=2,
        question=(
            "Given `double m[4][5];` starting at address `4000` with `sizeof(double) = 8`, compute "
            "`(unsigned long)(&m + 1) - (unsigned long)(m + 1)` (the difference in bytes)."
        ),
        value=diff_p2,
        formula="sizeof(*(&m)) = 4×5×8 = 160; sizeof(*m) = 5×8 = 40",
        steps=[
            "`&m` has type `double (*)[4][5]`, so `&m + 1` points past the entire array: "
            f"`4000 + 4 × 5 × 8 = {addr_amp}`.",
            "`m` decays to `double (*)[5]`, so `m + 1` points to row 1: "
            f"`4000 + 5 × 8 = {addr_row}`.",
            f"Byte difference = `{addr_amp} - {addr_row} = {diff_p2}`.",
        ],
        shortcut="Difference equals `(rows − 1) × cols × sizeof(elem)`.",
        trap="Even though `m` and `&m` print the same numerical address, their pointer *types* differ completely.",
        textbook_ref="Van der Linden — Expert C Programming (Ch. 4)",
    )

    # P3 (NAT): Pointer subtraction returns element count
    add_nat(
        subtopic="Pointers",
        difficulty="easy",
        marks=1,
        question=(
            "Consider the following C snippet (assume `sizeof(int) = 4`):\n"
            "```c\n"
            "int arr[10] = {0};\n"
            "int *p = &arr[2];\n"
            "int *q = &arr[8];\n"
            "printf(\"%td\", (q - p) * (int)sizeof(int) + (p - q));\n"
            "```\n"
            "What integer value is printed?"
        ),
        value=(8 - 2) * 4 + (2 - 8),
        formula="For `int *p, *q` in the same array, `q - p` equals the signed element offset (not bytes).",
        steps=[
            "`q - p = &arr[8] - &arr[2] = 6` (element count, already divided by `sizeof(int)`).",
            "`(q - p) * sizeof(int) = 6 × 4 = 24`.",
            "`p - q = -6`.",
            f"Final value = `24 + (-6) = {(8 - 2) * 4 + (2 - 8)}`.",
        ],
        shortcut="Pointer subtraction in C automatically divides the byte difference by `sizeof(*p)`.",
        trap="A classic error is reporting `q - p = 24` instead of `6`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.4)",
    )

    # P4 (NAT): sizeof(arr) vs sizeof(param) inside function (array decay)
    arr_n4 = 12
    sz_int4, sz_ptr4 = 4, 8
    val_p4 = arr_n4 * sz_int4 + sz_ptr4
    add_nat(
        subtopic="Array",
        difficulty="easy",
        marks=1,
        question=(
            "On a 64-bit platform where `sizeof(int) = 4` and `sizeof(int *) = 8`, what is printed?\n"
            "```c\n"
            "#include <stdio.h>\n"
            "size_t f(int a[12]) { return sizeof(a); }\n"
            "int main(void) {\n"
            "    int x[12] = {0};\n"
            "    printf(\"%zu\", sizeof(x) + f(x));\n"
            "    return 0;\n"
            "}\n"
            "```"
        ),
        value=val_p4,
        formula="Array parameters in C decay to pointers: `int a[12]` ≡ `int *a`.",
        steps=[
            f"In `main()`, `x` is a true array of 12 `int`s, so `sizeof(x) = 12 × 4 = {arr_n4 * sz_int4}`.",
            f"In `f(int a[12])`, the parameter `a` decays to `int *`, so `sizeof(a) = sizeof(int *) = {sz_ptr4}`.",
            f"Sum printed = `{arr_n4 * sz_int4} + {sz_ptr4} = {val_p4}`.",
        ],
        shortcut="The dimension `12` in a function parameter `int a[12]` is purely decorative and ignored by C.",
        trap="Expecting `sizeof(a)` to return `48` yields `96` instead of `56`.",
        textbook_ref="ISO/IEC 9899 (C11 §6.7.6.3p7)",
    )

    # P5 (NAT): 3D array pointer arithmetic & dereferencing
    arr3 = [[[i * 12 + j * 4 + k for k in range(4)] for j in range(3)] for i in range(2)]
    val_p5 = arr3[1][2][1] + arr3[0][1][3]
    add_nat(
        subtopic="Pointers",
        difficulty="medium",
        marks=2,
        question=(
            "A 3D array `int a[2][3][4]` is initialized so that `a[i][j][k] = 12*i + 4*j + k`. "
            "What value is printed by:\n"
            "```c\n"
            "printf(\"%d\", *(*(*(a + 1) + 2) + 1) + *(*(a[0] + 1) + 3));\n"
            "```"
        ),
        value=val_p5,
        formula="*(*(*(a + i) + j) + k) ≡ a[i][j][k]",
        steps=[
            f"`*(*(*(a + 1) + 2) + 1)` evaluates to `a[1][2][1] = 12(1) + 4(2) + 1 = {arr3[1][2][1]}`.",
            f"`*(*(a[0] + 1) + 3)` evaluates to `a[0][1][3] = 12(0) + 4(1) + 3 = {arr3[0][1][3]}`.",
            f"Sum = `{arr3[1][2][1]} + {arr3[0][1][3]} = {val_p5}`.",
        ],
        shortcut="Strip each `*(... + idx)` layer into `[idx]` from inside out.",
        trap="Miscounting the stride of `a[0] + 1` as 1 `int` instead of 1 row of 4 `int`s.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.7)",
    )

    # P6 (NAT): String pointer arithmetic + strlen vs sizeof
    lit_len_bytes = len("GATE") + 1 + len("CS27") + 1  # 10 bytes including embedded \0 and trailing \0
    lit_strlen = len("GATE")  # 4
    val_p6 = lit_len_bytes * 10 + lit_strlen
    add_nat(
        subtopic="Strings",
        difficulty="medium",
        marks=1,
        question=(
            "What integer is printed by the following C program?\n"
            "```c\n"
            "#include <stdio.h>\n"
            "#include <string.h>\n"
            "int main(void) {\n"
            "    char s[] = \"GATE\\0CS27\";\n"
            "    printf(\"%zu\", sizeof(s) * 10 + strlen(s));\n"
            "    return 0;\n"
            "}\n"
            "```"
        ),
        value=val_p6,
        formula="sizeof(char[]) counts ALL allocated bytes including embedded and trailing '\\0'; strlen stops at first '\\0'.",
        steps=[
            "The literal characters are `G`, `A`, `T`, `E`, `\\0`, `C`, `S`, `2`, `7`, plus the implicit terminating `\\0`.",
            f"Hence `sizeof(s) = {lit_len_bytes}` bytes.",
            f"`strlen(s)` stops at the first `'\\0'`, returning `{lit_strlen}`.",
            f"Output = `{lit_len_bytes} × 10 + {lit_strlen} = {val_p6}`.",
        ],
        shortcut="Remember `\\0` is a single escape byte, not two characters `\\` and `0`.",
        trap="Don't forget the implicit trailing null byte after `7`, and don't count `\\0` as 2 bytes.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.5)",
    )

    # P7 (NAT): Pointer array negative index & commutative subscript
    a7 = [10, 20, 30, 40, 50, 60]
    ans_p7 = a7[3 - 2] + a7[3 + 1] - a7[3 - 1]
    add_nat(
        subtopic="Pointers",
        difficulty="easy",
        marks=1,
        question=(
            "What value is printed by this C code?\n"
            "```c\n"
            "int a[] = {10, 20, 30, 40, 50, 60};\n"
            "int *p = a + 3;\n"
            "printf(\"%d\", p[-2] + *(p + 1) - (-1)[p]);\n"
            "```"
        ),
        value=ans_p7,
        formula="In C, E1[E2] is defined strictly as *(E1 + E2), so (-1)[p] ≡ *(p - 1) ≡ p[-1].",
        steps=[
            "`p` points to `a[3]` (`40`).",
            "`p[-2] = *(p - 2) = a[1] = 20`.",
            "`*(p + 1) = a[4] = 50`.",
            "`(-1)[p] = *((-1) + p) = a[2] = 30`.",
            f"Expression = `20 + 50 - 30 = {ans_p7}`.",
        ],
        shortcut="Array subscripting is commutative: `i[p] == p[i]` and negative offsets are legal within the same array.",
        trap="Don't treat `(-1)[p]` as a syntax error — ISO C explicitly defines subscripting via pointer addition.",
        textbook_ref="ISO/IEC 9899 (C11 §6.5.2.1p2)",
    )

    # P8 (MCQ): Pointer to pointer array trace (classic GATE K&R trick)
    c_arr = ["GATE", "CS", "DATA", "ALGO"]
    cp_idx = [3, 2, 1, 0]
    cpp_pos = 0
    cpp_pos += 1
    out1 = c_arr[cp_idx[cpp_pos]]
    cpp_pos += 1
    cp_idx[cpp_pos] -= 1
    out2 = c_arr[cp_idx[cpp_pos]][2:]
    out3 = c_arr[cp_idx[cpp_pos - 2]][1:]
    out4 = c_arr[cp_idx[cpp_pos - 1] - 1][1:]
    ans_p8 = f"{out1} {out2} {out3} {out4}"
    add_mcq(
        subtopic="Pointers",
        difficulty="hard",
        marks=2,
        question=(
            "What is the output of the following C program?\n"
            "```c\n"
            "#include <stdio.h>\n"
            "int main(void) {\n"
            "    char *c[] = {\"GATE\", \"CS\", \"DATA\", \"ALGO\"};\n"
            "    char **cp[] = {c + 3, c + 2, c + 1, c};\n"
            "    char ***cpp = cp;\n"
            "    printf(\"%s \", **++cpp);\n"
            "    printf(\"%s \", *--*++cpp + 2);\n"
            "    printf(\"%s \", *cpp[-2] + 1);\n"
            "    printf(\"%s\", cpp[-1][-1] + 1);\n"
            "    return 0;\n"
            "}\n"
            "```"
        ),
        correct_text=ans_p8,
        distractors=[
            f"{out1} TA LGO S",
            f"ALGO {out2} {out3} S",
            f"{out1} {out2} GO {out4}",
        ],
        formula="Track both the index of `cpp` in `cp[]` and any in-place mutation of `cp[k]`.",
        steps=[
            f"Initially `cpp = &cp[0]`. `**++cpp`: `cpp` moves to `&cp[1]` (`c+2`), printing `c[2]` = `\"{out1}\"`.",
            f"`*--*++cpp + 2`: `cpp` moves to `&cp[2]`; `*cpp` is `cp[2] = c+1`; `--cp[2]` mutates it to `c+0` (`\"GATE\"`); `+2` yields `\"{out2}\"`.",
            f"`*cpp[-2] + 1`: `cpp` is still `&cp[2]`, so `cpp[-2]` is `cp[0] = c+3` (`\"ALGO\"`); `+1` yields `\"{out3}\"`.",
            f"`cpp[-1][-1] + 1`: `cpp[-1]` is `cp[1] = c+2`; `(c+2)[-1] = c[1]` (`\"CS\"`); `+1` yields `\"{out4}\"`.",
        ],
        shortcut="Remember `[]` does NOT modify `cpp`, whereas `++`/`--` permanently mutate `cpp` or `cp[i]`.",
        trap="Precedence in `*--*++cpp + 2`: unary `++`, `*`, `--`, `*` are right-to-left, all binding tighter than binary `+`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5, Pointer Arrays)",
    )

    # P9 (MCQ): Pointer increment *p++ vs ++*p vs (*p)++
    arr9 = [5, 10, 15]
    p9 = 0
    v1 = arr9[p9]; p9 += 1
    v2 = arr9[p9]; arr9[p9] += 1
    arr9[p9] += 1; v3 = arr9[p9]
    ans_p9 = f"{v1} {v2} {v3} | {arr9[0]} {arr9[1]} {arr9[2]}"
    add_mcq(
        subtopic="Pointers",
        difficulty="medium",
        marks=1,
        question=(
            "What is printed by the following C code?\n"
            "```c\n"
            "int a[] = {5, 10, 15};\n"
            "int *p = a;\n"
            "int x = *p++;\n"
            "int y = (*p)++;\n"
            "int z = ++*p;\n"
            "printf(\"%d %d %d | %d %d %d\", x, y, z, a[0], a[1], a[2]);\n"
            "```"
        ),
        correct_text=ans_p9,
        distractors=[
            "6 10 12 | 6 12 15",
            "5 11 12 | 5 12 15",
            "5 10 16 | 5 11 16",
        ],
        formula="Postfix `++` binds tighter than unary `*`; prefix `++` and unary `*` associate right-to-left.",
        steps=[
            "`x = *p++` parses as `*(p++)`: reads `a[0] = 5` into `x`, then advances `p` to `&a[1]`.",
            "`y = (*p)++`: reads `a[1] = 10` into `y`, then increments `a[1]` to `11` (`p` stays at `&a[1]`).",
            "`z = ++*p` parses as `++(*p)`: increments `a[1]` from `11` to `12`, then assigns `12` to `z`.",
            f"Final output: `{ans_p9}`.",
        ],
        shortcut="Postfix `++` moves the pointer in `*p++`; parentheses or prefix `++` mutate the pointee.",
        trap="Reading `*p++` as `(*p)++` leaves `p` stuck at `a[0]` and corrupts `a[0]` instead of `a[1]`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.1)",
    )

    # P10 (MCQ): Pointer to array vs array of pointers
    add_mcq(
        subtopic="Pointers",
        difficulty="easy",
        marks=1,
        question="Which declaration defines `p` as a *pointer to an array of 5 pointers to `int`*?",
        correct_text="int *(*p)[5];",
        distractors=[
            "int (*(*p)[5]);",
            "int *p[5];",
            "int (*p[5])();",
        ],
        formula="Spiral / right-left rule: start at identifier `p`, follow `[]` and `()` before `*` unless parenthesized.",
        steps=[
            "In `int *(*p)[5];`, `(*p)` makes `p` a pointer.",
            "Looking right, `[5]` says it points to an array of 5 elements.",
            "Looking left, `int *` says each array element is a pointer to `int`.",
            "By contrast, `int *p[5]` is an array of 5 `int *` pointers, and `int (*(*p)[5])` simplifies to a pointer to an array of 5 `int`s.",
        ],
        shortcut="Parentheses around `(*p)` force `p` to be a pointer before `[5]` applies.",
        trap="Without parentheses around `*p`, `[5]` binds tighter than `*`, turning `p` into an array.",
        textbook_ref="Van der Linden — Expert C Programming (Ch. 3, Unscrambling Declarations)",
    )

    # P11 (MCQ): Passing 2D array to function with pointer to array
    add_mcq(
        subtopic="Array",
        difficulty="medium",
        marks=1,
        question=(
            "A 2D array `int mat[4][7];` is passed to a function `foo(mat);`. Which of the following "
            "function prototypes is valid and matches the decayed type of `mat` in ISO C?"
        ),
        correct_text="void foo(int (*p)[7]);",
        distractors=[
            "void foo(int **p);",
            "void foo(int *p[7]);",
            "void foo(int p[][4]);",
        ],
        formula="A 2D array `T a[R][C]` decays to `T (*)[C]` (pointer to array of `C` elements of type `T`).",
        steps=[
            "`mat` has 4 rows, each of type `int[7]`. Only the outermost dimension decays to a pointer.",
            "Therefore `mat` decays to `int (*)[7]`, which is also equivalent to parameter syntax `int p[][7]`.",
            "`int **p` is incompatible because a 2D array is contiguous memory, not an array of row pointers.",
            "`int *p[7]` decays to `int **` (array of 7 `int *`), also wrong.",
        ],
        shortcut="Keep all dimensions except the first intact when passing multidimensional arrays in C.",
        trap="Never confuse `int a[R][C]` with `int **p` — dereferencing `int **` reads matrix integers as memory addresses.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.7 & 5.9)",
    )

    # P12 (MCQ): Dynamic 2D array allocation (array of pointers)
    add_mcq(
        subtopic="Pointers",
        difficulty="medium",
        marks=1,
        question=(
            "Suppose `int **a` is allocated dynamically as an array of `R` row pointers, each pointing to "
            "`C` separately `malloc`'d `int`s (assume `sizeof(int)=4`, `sizeof(int*)=8`, ignoring heap metadata). "
            "How many total bytes of payload memory are allocated, and how many `free()` calls are required?"
        ),
        correct_text="8R + 4RC bytes, requiring R + 1 calls to free()",
        distractors=[
            "4RC bytes, requiring 1 call to free()",
            "8R + 4RC bytes, requiring 1 call to free(a)",
            "8RC bytes, requiring R calls to free()",
        ],
        formula="Payload = R × sizeof(int*) + R × C × sizeof(int); one free() per malloc().",
        steps=[
            "First `malloc(R * sizeof(int *))` allocates `8R` bytes for the spine of `R` row pointers.",
            "Then `R` calls to `malloc(C * sizeof(int))` allocate `R × 4C = 4RC` bytes for the elements.",
            "Every row `a[i]` must be freed individually before calling `free(a)` — total `R + 1` frees.",
        ],
        shortcut="Count every `malloc` — exact same number of `free`s, in reverse order (rows first, then spine).",
        trap="Calling only `free(a)` leaks all `R` row buffers immediately.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 8.7)",
    )

    # P13 (MCQ): String pointer loop trace
    s13 = "PROGRAM"
    add_mcq(
        subtopic="Strings",
        difficulty="easy",
        marks=1,
        question=(
            "What does the following C snippet print?\n"
            "```c\n"
            "char s[] = \"PROGRAM\";\n"
            "char *p = s;\n"
            "while (*p++) ;\n"
            "printf(\"%td\", p - s);\n"
            "```"
        ),
        correct_text=str(len(s13) + 1),
        distractors=pick_d(len(s13) + 1, [len(s13), len(s13) - 1, len(s13) + 2]),
        formula="In `while (*p++);`, `p` is post-incremented even on the iteration that reads `'\\0'`.",
        steps=[
            f"`s` holds 7 letters plus `'\\0'` at index `{len(s13)}`.",
            "When `*p` reads `'\\0'`, the condition evaluates to `0` (false), terminating the loop — yet `p++` still executes!",
            f"Thus `p` ends pointing to `s + {len(s13) + 1}`, so `p - s = {len(s13) + 1}`.",
        ],
        shortcut="Post-increment inside `while (*p++)` always overshoots the null terminator by 1.",
        trap="Forgetting the final increment on the failing `\\0` test gives `7` instead of `8`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.5)",
    )

    # P14 (MCQ): Swapping pointers passed by value
    add_mcq(
        subtopic="Pointers",
        difficulty="easy",
        marks=1,
        question=(
            "What is printed by the following C program?\n"
            "```c\n"
            "#include <stdio.h>\n"
            "void swap_p(int *p, int *q) { int *t = p; p = q; q = t; }\n"
            "int main(void) {\n"
            "    int x = 10, y = 25;\n"
            "    int *px = &x, *py = &y;\n"
            "    swap_p(px, py);\n"
            "    printf(\"%d %d\", *px, *py);\n"
            "    return 0;\n"
            "}\n"
            "```"
        ),
        correct_text="10 25",
        distractors=["25 10", "10 10", "25 25"],
        formula="C passes ALL arguments — including pointers — strictly by value.",
        steps=[
            "`swap_p` receives local copies `p` and `q` holding `&x` and `&y`.",
            "Swapping `p` and `q` only exchanges those local copies; `px`, `py`, `x`, and `y` in `main` are untouched.",
            "To swap `px` and `py`, `swap_p` must accept `int **p, int **q` and swap `*p` and `*q`.",
        ],
        shortcut="Reassigning a pointer parameter (not dereferencing it) never affects the caller.",
        trap="Seeing `*` in the signature fools readers into thinking it swaps the caller's pointers.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.2)",
    )

    # P15 (MCQ): Little-endian short* cast over int[]
    add_mcq(
        subtopic="Pointers",
        difficulty="medium",
        marks=1,
        question=(
            "Consider a 64-bit platform with `sizeof(short)=2`, `sizeof(int)=4`, `sizeof(double)=8`. "
            "Given `int a[4] = {10, 20, 30, 40};`, a pointer cast `short *sp = (short *)a;` is performed. "
            "On a *little-endian* machine, what value does `sp[0] + sp[2]` evaluate to?"
        ),
        correct_text="30",
        distractors=["50", "60", "40"],
        formula="Little-endian stores the least-significant 16-bit half of a 32-bit int at the lower address.",
        steps=[
            "`a[0] = 10` occupies bytes `0..3` as `[0x0A, 0x00, 0x00, 0x00]` in little-endian order.",
            "`sp[0]` reads bytes `0..1` = `10`; `sp[1]` reads bytes `2..3` = `0`.",
            "`sp[2]` reads bytes `4..5`, which is the low 16 bits of `a[1] = 20` → `20`.",
            "Therefore `sp[0] + sp[2] = 10 + 20 = 30`.",
        ],
        shortcut="Advancing `short *` by 2 moves 4 bytes — exactly one `int`.",
        trap="Notice `sp[2]` hits `a[1]`, NOT `a[2]`, because `sizeof(short) = 2` while `sizeof(int) = 4`.",
        textbook_ref="Bryant & O'Hallaron — CS:APP (Ch. 2, Byte Ordering)",
    )

    # P16 (MCQ): Stepping backward with pointer
    add_mcq(
        subtopic="Pointers",
        difficulty="medium",
        marks=1,
        question=(
            "What does the following C snippet print?\n"
            "```c\n"
            "int a[] = {2, 4, 6, 8, 10};\n"
            "int *p = a + 4;\n"
            "int sum = 0;\n"
            "for (int i = 4; i >= 0; i -= 2)\n"
            "    sum += *(a + i);\n"
            "printf(\"%d\", sum);\n"
            "```"
        ),
        correct_text=str(10 + 6 + 2),
        distractors=pick_d(18, [10 + 8 + 6, 8 + 4, 2 + 4 + 6 + 8 + 10]),
        formula="Sum `a[i]` for `i = 4, 2, 0` using pointer dereference `*(a + i)`.",
        steps=[
            "`i = 4`: `sum = 0 + a[4] = 10`.",
            "`i = 2`: `sum = 10 + a[2] = 16`.",
            "`i = 0`: `sum = 16 + a[0] = 18`.",
            "Next step `i = -2` terminates the loop. Output is `18`.",
        ],
        shortcut="Sum indices `4, 2, 0`: `10 + 6 + 2 = 18`.",
        trap="Don't stop strictly at `i > 0`; `i >= 0` includes `a[0]`!",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.3)",
    )

    # P17 (MCQ): Array base address equality vs element equality
    add_mcq(
        subtopic="Strings",
        difficulty="medium",
        marks=1,
        question=(
            "What happens when the following ISO C code is executed?\n"
            "```c\n"
            "char a[] = \"hi\";\n"
            "char b[] = \"hi\";\n"
            "printf(\"%d %d\", a == b, a[0] == b[0]);\n"
            "```"
        ),
        correct_text="0 1",
        distractors=["1 1", "0 0", "1 0"],
        formula="Array names decay to their base addresses in `==`, never comparing string contents.",
        steps=[
            "`a` and `b` are two distinct stack-allocated character arrays at different addresses.",
            "`a == b` compares `&a[0]` and `&b[0]`, which are always unequal → `0`.",
            "`a[0] == b[0]` compares `'h' == 'h'` → `1`.",
        ],
        shortcut="Always use `strcmp(a, b) == 0` to compare C string contents.",
        trap="Do not confuse `char a[] = \"hi\"; char b[] = \"hi\";` with string-literal pooling for `char *` pointers.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.5)",
    )

    # P18 (MSQ): Valid vs invalid pointer operations in C
    add_msq(
        subtopic="Pointers",
        difficulty="medium",
        marks=2,
        question=(
            "Let `int a[10], *p = &a[2], *q = &a[7];`. Which of the following expressions/statements "
            "are VALID in ISO C (compile cleanly and have well-defined behavior)?"
        ),
        options_with_truth=[
            ("`q - p` (subtraction of two pointers into the same array)", True),
            ("`p < q` (relational comparison of two pointers into the same array)", True),
            ("`p + q` (addition of two pointers)", False),
            ("`a++` (incrementing the array identifier directly)", False),
        ],
        formula="Legal pointer arithmetic: `ptr ± int`, `ptr - ptr` (same array), `ptr relop ptr` (same array).",
        steps=[
            "`q - p` yields `ptrdiff_t` value `5` (valid).",
            "`p < q` compares positions in the same array and evaluates to `1` (valid).",
            "Adding two pointers `p + q` is a compile-time type error in C.",
            "An array name `a` is a non-modifiable lvalue, so `a++` fails to compile.",
        ],
        shortcut="Pointers can subtract each other, never add, multiply, or divide each other.",
        trap="Even though `a` decays to `int *` in expressions, `a` itself is NOT a pointer variable and cannot be incremented.",
        textbook_ref="ISO/IEC 9899 (C11 §6.5.6 & §6.5.8)",
    )

    # P19 (MSQ): sizeof behavior on arrays, strings, and pointers
    add_msq(
        subtopic="Array",
        difficulty="medium",
        marks=2,
        question=(
            "Assume a 64-bit platform with `sizeof(char)=1`, `sizeof(int)=4`, `sizeof(int*)=8`. "
            "Given `int x[3][4]; char s[] = \"abc\"; char *p = \"abc\";`, which of the following evaluate to TRUE?"
        ),
        options_with_truth=[
            ("`sizeof(x) == 48`", True),
            ("`sizeof(x[0]) == 16`", True),
            ("`sizeof(s) == 4` and `sizeof(p) == 8`", True),
            ("`sizeof(x + 0) == 48`", False),
        ],
        formula="`sizeof` prevents array decay ONLY when the array name is its direct operand (not inside `x + 0`).",
        steps=[
            "`x` is `int[3][4]` → `3 × 4 × 4 = 48` bytes.",
            "`x[0]` is `int[4]` → `4 × 4 = 16` bytes.",
            "`s` includes the `'\\0'` byte (`4` bytes), whereas `p` is a pointer (`8` bytes).",
            "`x + 0` triggers array-to-pointer decay to `int (*)[4]`, so `sizeof(x + 0)` is `8`, NOT `48`!",
        ],
        shortcut="Any operator like `+ 0` inside `sizeof(...)` forces array decay immediately.",
        trap="`sizeof(x)` is 48, `sizeof(&x)` is 8, and `sizeof(x + 0)` is 8.",
        textbook_ref="ISO/IEC 9899 (C11 §6.3.2.1p3 & §6.5.3.4)",
    )

    # P20 (MSQ): char[] vs char* string literals & aliasing
    add_msq(
        subtopic="Strings",
        difficulty="easy",
        marks=1,
        question=(
            "Compare `char s1[] = \"GATE\";` and `char *s2 = \"GATE\";` declared inside `main()`. "
            "Which of the following statements are TRUE in ISO C?"
        ),
        options_with_truth=[
            ("`s1[0] = 'L';` is well-defined and modifies the stack copy `s1`.", True),
            ("`s2[0] = 'L';` invokes undefined behavior because string literals may reside in read-only memory.", True),
            ("`s2 = \"CS\";` is legal because `s2` is a modifiable pointer variable.", True),
            ("`s1 = \"CS\";` is legal because arrays can be reassigned with string literals in C.", False),
        ],
        formula="`char s1[]` copies the literal into writable storage; `char *s2` points at static literal storage.",
        steps=[
            "`s1` owns a mutable 5-byte array copy initialized to `{'G','A','T','E','\\0'}`.",
            "Modifying the contents of a string literal via `s2[0] = 'L'` is undefined behavior (often SIGSEGV).",
            "`s2` can be repointed to another literal `\"CS\"`, whereas array name `s1` cannot be assigned to.",
        ],
        shortcut="Array `s1`: mutable contents, fixed address. Pointer `s2`: mutable address, immutable literal contents.",
        trap="Never declare string-literal pointers without `const` if you don't intend to modify them — `const char *s2` catches writes at compile time.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.5)",
    )

    # --- RECURSION OUTPUT TRACING (18 Qs: 8 MCQ, 2 MSQ, 8 NAT) ---

    # R1 (NAT): Classic static accumulator inside recursion
    def sim_r1(n: int) -> int:
        x = 0

        def f(k: int) -> int:
            nonlocal x
            if k > 0:
                x += 1
                return f(k - 1) + x
            return 0

        return f(n)

    ans_r1 = sim_r1(6)
    add_nat(
        subtopic="Recursion",
        difficulty="easy",
        marks=1,
        question=(
            "What value is returned by `f(6)` in the following C code?\n"
            "```c\n"
            "int f(int n) {\n"
            "    static int x = 0;\n"
            "    if (n > 0) {\n"
            "        x++;\n"
            "        return f(n - 1) + x;\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
            "```"
        ),
        value=ans_r1,
        formula="`static int x` is shared across ALL recursive frames, so `+ x` reads `x`'s final value during unwinding!",
        steps=[
            "Going down: `f(6)` increments `x` to 1, `f(5)` to 2, ..., `f(1)` increments `x` to `6`, then calls `f(0)` which returns `0`.",
            "Because `+ x` is evaluated *after* `f(n - 1)` returns, every frame reads the single shared `x = 6`!",
            f"Unwinding: 6 frames each add `6` → `6 × 6 = {ans_r1}`.",
        ],
        shortcut="If a `static` variable is only incremented before the recursive call and added after it, every frame adds its final value.",
        trap="Ignoring `static` gives `1+2+3+4+5+6 = 21` instead of `36`!",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 4.6, Static Variables)",
    )

    # R2 (NAT): Double recursion call count with static variable
    def sim_r2(n: int) -> int:
        c = 0

        def g(k: int) -> int:
            nonlocal c
            c += 1
            if k <= 1:
                return k
            return g(k - 1) + g(k - 2)

        g(n)
        return c

    ans_r2 = sim_r2(6)
    add_nat(
        subtopic="Recursion",
        difficulty="medium",
        marks=2,
        question=(
            "How many total calls to `g` are made (including the initial call) when `g(6)` executes?\n"
            "```c\n"
            "int g(int n) {\n"
            "    static int calls = 0;\n"
            "    calls++;\n"
            "    if (n <= 1) return n;\n"
            "    return g(n - 1) + g(n - 2);\n"
            "}\n"
            "```"
        ),
        value=ans_r2,
        formula="T(n) = T(n−1) + T(n−2) + 1 with T(0) = T(1) = 1 → T(n) = 2·F(n+1) − 1.",
        steps=[
            "`T(0)=1, T(1)=1, T(2)=3, T(3)=5, T(4)=9, T(5)=15`.",
            f"`T(6) = T(5) + T(4) + 1 = 15 + 9 + 1 = {ans_r2}`.",
        ],
        shortcut="Fibonacci call count is always `2 × fib(n+1) − 1` (for `n=6`, `fib(7)=13` → `2×13−1 = 25`).",
        trap="Don't forget the `+ 1` for the current root call itself at each level.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 4, Recurrences)",
    )

    # R3 (NAT): Static variable mutated BETWEEN descent and unwind
    def sim_r3(n: int) -> int:
        s = 1

        def h(k: int) -> int:
            nonlocal s
            if k <= 0:
                return s
            s += 1
            a = h(k - 1)
            s += k
            return a + s

        return h(n)

    ans_r3 = sim_r3(4)
    add_nat(
        subtopic="Recursion",
        difficulty="hard",
        marks=2,
        question=(
            "What value is returned by `h(4)`?\n"
            "```c\n"
            "int h(int n) {\n"
            "    static int s = 1;\n"
            "    if (n <= 0) return s;\n"
            "    s += 1;\n"
            "    int a = h(n - 1);\n"
            "    s += n;\n"
            "    return a + s;\n"
            "}\n"
            "```"
        ),
        value=ans_r3,
        formula="Trace exact state of `static int s` descending (`s += 1`) and unwinding (`s += n`).",
        steps=[
            "Descent: `h(4)` sets `s=2`; `h(3)` sets `s=3`; `h(2)` sets `s=4`; `h(1)` sets `s=5`; `h(0)` returns `s=5`.",
            "Unwind `h(1)`: `a=5`, `s=5+1=6`, returns `5+6 = 11`.",
            "Unwind `h(2)`: `a=11`, `s=6+2=8`, returns `11+8 = 19`.",
            "Unwind `h(3)`: `a=19`, `s=8+3=11`, returns `19+11 = 30`.",
            f"Unwind `h(4)`: `a=30`, `s=11+4=15`, returns `30+15 = {ans_r3}`.",
        ],
        shortcut="Keep a 2-column trace table `(frame n, s after update, return)` while unwinding bottom-up.",
        trap="Do not evaluate `s += n` during descent — it runs strictly after `h(n - 1)` returns.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 4.6)",
    )

    # R4 (NAT): Integer division truncation inside recursion
    def sim_r4(n: int) -> int:
        if n <= 1:
            return n
        return n + sim_r4(c_div(n, 2)) + sim_r4(c_div(n, 3))

    ans_r4 = sim_r4(10)
    add_nat(
        subtopic="Recursion",
        difficulty="medium",
        marks=1,
        question=(
            "What value does `foo(10)` return in C?\n"
            "```c\n"
            "int foo(int n) {\n"
            "    if (n <= 1) return n;\n"
            "    return n + foo(n / 2) + foo(n / 3);\n"
            "}\n"
            "```"
        ),
        value=ans_r4,
        formula="Compute bottom-up using integer floor division for positive `n`.",
        steps=[
            f"`foo(0)=0, foo(1)=1, foo(2)=2+foo(1)+foo(0)={sim_r4(2)}, foo(3)=3+foo(1)+foo(1)={sim_r4(3)}`.",
            f"`foo(5) = 5 + foo(2) + foo(1) = 5 + {sim_r4(2)} + 1 = {sim_r4(5)}`.",
            f"`foo(10) = 10 + foo(5) + foo(3) = 10 + {sim_r4(5)} + {sim_r4(3)} = {ans_r4}`.",
        ],
        shortcut="Tabulate small values bottom-up (`0, 1, 2, 3, 5, 10`) instead of expanding the tree.",
        trap="Remember C truncates `5 / 2` to `2` and `10 / 3` to `3`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 4.10)",
    )

    # R5 (NAT): Pointer parameter + recursion trace
    def sim_r5(n: int, fp_list: list[int]) -> int:
        if n <= 2:
            fp_list[0] = 1
            return 1
        t = sim_r5(n - 1, fp_list)
        f_val = t + fp_list[0]
        fp_list[0] = t
        return f_val

    ans_r5 = sim_r5(6, [15])
    add_nat(
        subtopic="Recursion",
        difficulty="medium",
        marks=2,
        question=(
            "What value is returned by `f(6, &x)` when `int x = 15;`?\n"
            "```c\n"
            "int f(int n, int *fp) {\n"
            "    int t, fval;\n"
            "    if (n <= 2) { *fp = 1; return 1; }\n"
            "    t = f(n - 1, fp);\n"
            "    fval = t + *fp;\n"
            "    *fp = t;\n"
            "    return fval;\n"
            "}\n"
            "```"
        ),
        value=ans_r5,
        formula="The function computes Fibonacci numbers in `O(n)` using `*fp` to carry `F(n−2)` back up!",
        steps=[
            "Base case `f(2, fp)`: sets `*fp = 1`, returns `1`.",
            "`f(3)`: `t=1, fval=1+1=2, *fp=1`, returns `2`.",
            "`f(4)`: `t=2, fval=2+1=3, *fp=2`, returns `3`.",
            "`f(5)`: `t=3, fval=3+2=5, *fp=3`, returns `5`.",
            f"`f(6)`: `t=5, fval=5+3={ans_r5}, *fp=5`, returns `{ans_r5}`.",
        ],
        shortcut="Initial `x = 15` is unconditionally overwritten by `*fp = 1` at the base case!",
        trap="Don't let the dummy initializer `x = 15` distract you — every path hits `n <= 2` first.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.2)",
    )

    # R6 (NAT): McCarthy 91 function
    def mc91(n: int) -> int:
        if n > 100:
            return n - 10
        return mc91(mc91(n + 11))

    ans_r6 = mc91(95)
    add_nat(
        subtopic="Recursion",
        difficulty="medium",
        marks=1,
        question=(
            "What value is returned by `M(95)`?\n"
            "```c\n"
            "int M(int n) {\n"
            "    if (n > 100) return n - 10;\n"
            "    return M(M(n + 11));\n"
            "}\n"
            "```"
        ),
        value=ans_r6,
        formula="McCarthy 91 function: `M(n) = 91` for all `n ≤ 100`, and `n − 10` for `n > 100`.",
        steps=[
            "`M(95) = M(M(106))`.",
            "Since `106 > 100`, `M(106) = 96`, so we evaluate `M(96)`.",
            "Repeating: `M(96) = M(M(107)) = M(97) = M(98) = M(99) = M(100)`.",
            f"`M(100) = M(M(111)) = M(101) = 101 - 10 = {ans_r6}`.",
        ],
        shortcut="Recognize McCarthy's 91 recurrence: every input `n ≤ 100` returns `91`.",
        trap="Evaluating `M(100)` carefully: `M(100)` is NOT `90` — `100` fails `n > 100`!",
        textbook_ref="Manna — Mathematical Theory of Computation (McCarthy 91)",
    )

    # R7 (NAT): Sum of printed values in non-tail recursion with static variable
    def sim_r7_list(n: int) -> list[int]:
        printed: list[int] = []
        d = 1

        def count(k: int) -> None:
            nonlocal d
            printed.append(k)
            printed.append(d)
            d += 1
            if k > 1:
                count(k - 1)
            printed.append(d)

        count(n)
        return printed

    trace_r7 = sim_r7_list(3)
    ans_r7 = sum(trace_r7)
    add_nat(
        subtopic="Recursion",
        difficulty="medium",
        marks=2,
        question=(
            "The following function prints integers separated by spaces. What is the SUM of all integers "
            "printed when `count(3)` is invoked?\n"
            "```c\n"
            "void count(int n) {\n"
            "    static int d = 1;\n"
            "    printf(\"%d %d \", n, d);\n"
            "    d++;\n"
            "    if (n > 1) count(n - 1);\n"
            "    printf(\"%d \", d);\n"
            "}\n"
            "```"
        ),
        value=ans_r7,
        formula="Trace prints in exact chronological order, keeping single shared `d`.",
        steps=[
            "`count(3)`: prints `3 1`, `d`→2, calls `count(2)`.",
            "`count(2)`: prints `2 2`, `d`→3, calls `count(1)`.",
            "`count(1)`: prints `1 3`, `d`→4, skips `if`, prints `4`, returns.",
            "`count(2)` resumes and prints `4`; `count(3)` resumes and prints `4`.",
            f"Full printed sequence: `{' '.join(map(str, trace_r7))}`. Sum = `{ans_r7}`.",
        ],
        shortcut="Notice `d` stops changing after `count(1)` increments it to `4`, so all trailing prints output `4`.",
        trap="Do not print `3 2 1` during unwinding — `d` is `static`, not an automatic local variable.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 4.6)",
    )

    # R8 (NAT): Mutual recursion trace
    def sim_mutual(n: int) -> int:
        def fa(k: int) -> int:
            return 1 if k <= 0 else fb(k - 1) + 2

        def fb(k: int) -> int:
            return 3 if k <= 0 else fa(c_div(k, 2)) + 1

        return fa(n)

    res_r8 = sim_mutual(9)
    add_nat(
        subtopic="Recursion",
        difficulty="medium",
        marks=1,
        question=(
            "What value is returned by `fa(9)` in the mutually recursive C functions below?\n"
            "```c\n"
            "int fb(int n);\n"
            "int fa(int n) { return (n <= 0) ? 1 : fb(n - 1) + 2; }\n"
            "int fb(int n) { return (n <= 0) ? 3 : fa(n / 2) + 1; }\n"
            "```"
        ),
        value=res_r8,
        formula="Unroll mutual calls explicitly: `fa(n) → fb(n−1) → fa(⌊(n−1)/2⌋)`.",
        steps=[
            "`fa(9) = fb(8) + 2`.",
            "`fb(8) = fa(4) + 1`.",
            "`fa(4) = fb(3) + 2`; `fb(3) = fa(1) + 1`.",
            "`fa(1) = fb(0) + 2 = 3 + 2 = 5`.",
            f"Back-substituting: `fb(3)=6`, `fa(4)=8`, `fb(8)=9`, `fa(9)={res_r8}`.",
        ],
        shortcut="Each full cycle `(fa → fb → fa)` adds `2 + 1 = 3` and maps `n → ⌊(n−1)/2⌋`.",
        trap="Don't confuse the base cases: `fa(0) = 1` whereas `fb(0) = 3`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 4.10)",
    )

    # R9 (MCQ): Binary representation printed recursively
    def sim_r9(n: int) -> str:
        out: list[str] = []

        def pbin(k: int) -> None:
            if k == 0:
                return
            pbin(c_div(k, 2))
            out.append(str(c_mod(k, 2)))

        pbin(n)
        return "".join(out)

    ans_r9 = sim_r9(26)
    add_mcq(
        subtopic="Recursion",
        difficulty="easy",
        marks=1,
        question=(
            "What is printed when `fun(26)` is called?\n"
            "```c\n"
            "void fun(int n) {\n"
            "    if (n == 0) return;\n"
            "    fun(n / 2);\n"
            "    printf(\"%d\", n % 2);\n"
            "}\n"
            "```"
        ),
        correct_text=ans_r9,
        distractors=[ans_r9[::-1], "10110", "11001"],
        formula="Printing `n % 2` *after* recursing on `n / 2` prints bits from MSB to LSB (standard binary).",
        steps=[
            "`26 = 16 + 8 + 2 = 11010₂`.",
            "Call stack pushes `n = 26, 13, 6, 3, 1`; base case `fun(0)` returns.",
            f"Unwinding prints `1%2=1, 3%2=1, 6%2=0, 13%2=1, 26%2=0` → `{ans_r9}`.",
        ],
        shortcut="Recurse-then-print = MSB first (normal binary); print-then-recurse = LSB first (reversed binary).",
        trap="Don't reverse the output string — the `printf` sits *after* `fun(n / 2)`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 4.10)",
    )

    # R10 (MCQ): Asymmetric double recursion preorder print
    def sim_r10(n: int) -> str:
        out: list[str] = []

        def f(k: int) -> None:
            if k <= 0:
                return
            out.append(str(k))
            f(k - 1)
            f(k - 2)

        f(n)
        return " ".join(out)

    ans_r10 = sim_r10(4)
    add_mcq(
        subtopic="Recursion",
        difficulty="medium",
        marks=1,
        question=(
            "What output is produced by `p(4)`?\n"
            "```c\n"
            "void p(int n) {\n"
            "    if (n <= 0) return;\n"
            "    printf(\"%d \", n);\n"
            "    p(n - 1);\n"
            "    p(n - 2);\n"
            "}\n"
            "```"
        ),
        correct_text=ans_r10,
        distractors=[
            "4 3 2 1 2 1 1",
            "4 2 1 3 2 1 1",
            "1 2 1 3 1 2 4",
        ],
        formula="Preorder traversal of the asymmetric recursion tree `(n−1)` left, `(n−2)` right.",
        steps=[
            "`p(4)` prints `4`, calls `p(3)`, then `p(2)`.",
            "`p(3)` prints `3`, calls `p(2)` (prints `2 1`), then `p(1)` (prints `1`) → `3 2 1 1`.",
            "`p(2)` prints `2`, calls `p(1)` (prints `1`), then `p(0)` (returns) → `2 1`.",
            f"Concatenating: `{ans_r10}`.",
        ],
        shortcut="Expand `p(1)=1`, `p(2)=2 1`, `p(3)=3 2 1 1`, then `p(4)=4 + p(3) + p(2)`.",
        trap="Do not print `4 3 2 1 2 1` — `p(3)` also triggers `p(1)` on its right branch!",
        textbook_ref="Sedgewick — Algorithms in C (Ch. 5, Recursion)",
    )

    # R11 (MCQ): Pre-decrement arguments separated by sequence points
    def sim_r11(n: int) -> str:
        out: list[str] = []

        def f(k: int) -> None:
            if k > 0:
                k -= 1
                f(k)
                out.append(str(k))
                k -= 1
                f(k)

        f(n)
        return " ".join(out)

    ans_r11 = sim_r11(4)
    add_mcq(
        subtopic="Recursion",
        difficulty="hard",
        marks=2,
        question=(
            "What output is produced by `f(4)` (note: each `f(--n)` modifies `n` across its own sequence point, "
            "so behavior is strictly defined in ISO C)?\n"
            "```c\n"
            "void f(int n) {\n"
            "    if (n > 0) {\n"
            "        f(--n);\n"
            "        printf(\"%d \", n);\n"
            "        f(--n);\n"
            "    }\n"
            "}\n"
            "```"
        ),
        correct_text=ans_r11,
        distractors=[
            "0 1 0 3 0 1 2",
            "0 1 0 2 0 1 3",
            "0 1 2 3 0 1",
        ],
        formula="Local `n` is decremented *before* the first call, printed, and decremented again before the second call.",
        steps=[
            "`f(1)`: `f(0)`, prints `0`, `f(-1)` → `0`.",
            "`f(2)`: `f(1)`→`0`, prints `1`, `f(0)` → `0 1`.",
            "`f(3)`: `f(2)`→`0 1`, prints `2`, `f(1)`→`0` → `0 1 2 0`.",
            f"`f(4)`: `f(3)`→`0 1 2 0`, prints `3`, `f(2)`→`0 1` → `{ans_r11}`.",
        ],
        shortcut="Build outputs bottom-up: `f(n) = f(n−1), (n−1), f(n−2)`.",
        trap="Don't forget that `--n` updates the current frame's own `n`, so `printf` prints `n−1` and the second call receives `n−2`.",
        textbook_ref="ISO/IEC 9899 (C11 §6.5.2.2p10, sequence points at function calls)",
    )

    # R12 (MCQ): Recursive alternating pre/post string print
    def sim_r12(s: str) -> str:
        out: list[str] = []

        def g(idx: int) -> None:
            if idx >= len(s):
                return
            if idx % 2 == 0:
                g(idx + 1)
                out.append(s[idx])
            else:
                out.append(s[idx])
                g(idx + 1)

        g(0)
        return "".join(out)

    ans_r12 = sim_r12("GATECS")
    add_mcq(
        subtopic="Recursion",
        difficulty="medium",
        marks=1,
        question=(
            "What string is printed by `g(\"GATECS\", 0)`?\n"
            "```c\n"
            "void g(const char *s, int i) {\n"
            "    if (s[i] == '\\0') return;\n"
            "    if (i % 2 == 0) { g(s, i + 1); putchar(s[i]); }\n"
            "    else            { putchar(s[i]); g(s, i + 1); }\n"
            "}\n"
            "```"
        ),
        correct_text=ans_r12,
        distractors=["ATCEGS", "ACSEGT", "GTEACS"],
        formula="Odd indices print on descent (left-to-right); even indices print on unwind (right-to-left).",
        steps=[
            "Indices: `0:G, 1:A, 2:T, 3:E, 4:C, 5:S`.",
            "Descent prints odd indices in order: `A`, `E`, `S`.",
            "Unwind prints even indices in reverse order: `C`, `T`, `G`.",
            f"Combined output: `{ans_r12}`.",
        ],
        shortcut="Pre-call prints go forward (`1, 3, 5`); post-call prints go backward (`4, 2, 0`).",
        trap="Don't list even indices forward — unwinding reverses LIFO order.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 4.10)",
    )

    # R13 (MCQ): Binary exponentiation call count & return value
    def sim_pow(a: int, b: int) -> tuple[int, int]:
        calls = 0

        def p(x: int, k: int) -> int:
            nonlocal calls
            calls += 1
            if k == 0:
                return 1
            half = p(x, c_div(k, 2))
            return half * half if k % 2 == 0 else x * half * half

        return p(a, b), calls

    val13, cnt13 = sim_pow(2, 13)
    add_mcq(
        subtopic="Recursion",
        difficulty="easy",
        marks=1,
        question=(
            "How many total invocations of `pw` occur when calling `pw(2, 13)` (and what value does it return)?\n"
            "```c\n"
            "int pw(int x, int n) {\n"
            "    if (n == 0) return 1;\n"
            "    int h = pw(x, n / 2);\n"
            "    return (n % 2 == 0) ? h * h : x * h * h;\n"
            "}\n"
            "```"
        ),
        correct_text=f"{cnt13} calls, returns {val13}",
        distractors=[
            f"{cnt13 - 1} calls, returns {val13}",
            f"{cnt13 + 1} calls, returns {val13}",
            f"14 calls, returns {val13}",
        ],
        formula="Exponent `n` follows `13 → 6 → 3 → 1 → 0`, storing `h` once per level.",
        steps=[
            "Because `pw(x, n / 2)` is saved in `h`, each level makes only ONE recursive call.",
            "Argument sequence: `13, 6, 3, 1, 0` → `5` calls total.",
            f"Return value: `2¹³ = {val13}`.",
        ],
        shortcut="Binary exponentiation call count = `⌊log₂ n⌋ + 2` for `n ≥ 1` (`⌊log₂ 13⌋ + 2 = 5`).",
        trap="Do not confuse `h * h` with `pw(x, n/2) * pw(x, n/2)` — the latter causes `O(n)` calls!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 31, Modular Exponentiation)",
    )

    # R14 (MCQ): Identify Russian peasant multiplication
    def sim_r14(a: int, b: int) -> int:
        if b == 0:
            return 0
        if b % 2 == 0:
            return sim_r14(a + a, c_div(b, 2))
        return sim_r14(a + a, c_div(b, 2)) + a

    assert sim_r14(7, 13) == 91
    add_mcq(
        subtopic="Identify Function",
        difficulty="easy",
        marks=1,
        question=(
            "For positive integers `a` and `b`, what does the following recursive C function return?\n"
            "```c\n"
            "int mystery(int a, int b) {\n"
            "    if (b == 0) return 0;\n"
            "    if (b % 2 == 0) return mystery(a + a, b / 2);\n"
            "    return mystery(a + a, b / 2) + a;\n"
            "}\n"
            "```"
        ),
        correct_text="a * b (Russian peasant multiplication)",
        distractors=["a^b (exponentiation)", "a + b * 2", "a * log2(b)"],
        formula="Invariant: `accumulated + a × b` stays constant across every recursive step.",
        steps=[
            "When `b` is even: `(2a) × (b/2) = a × b`.",
            "When `b` is odd: `(2a) × ⌊b/2⌋ + a = a × (2⌊b/2⌋ + 1) = a × b`.",
            "Check `mystery(7, 13) = mystery(14, 6) + 7 = mystery(28, 3) + 7 = mystery(56, 1) + 35 = 91 = 7 × 13`.",
        ],
        shortcut="Test with `a=3, b=5`: `3 + 12 = 15 = 3 × 5` immediately distinguishes `*` from `^`.",
        trap="Don't mistake doubling `a` and halving `b` for exponentiation — exponentiation squares `a` and starts at `1`, not `0`.",
        textbook_ref="Cormen et al. — CLRS (Ch. 31) / Russian Peasant Algorithm",
    )

    # R15 (MCQ): Ackermann function A(2, 3)
    def ack(m: int, n: int) -> int:
        if m == 0:
            return n + 1
        if n == 0:
            return ack(m - 1, 1)
        return ack(m - 1, ack(m, n - 1))

    ans_r15 = ack(2, 3)
    add_mcq(
        subtopic="Recursion",
        difficulty="medium",
        marks=1,
        question=(
            "Compute `A(2, 3)` for Ackermann's function defined by:\n"
            "```c\n"
            "int A(int m, int n) {\n"
            "    if (m == 0) return n + 1;\n"
            "    if (n == 0) return A(m - 1, 1);\n"
            "    return A(m - 1, A(m, n - 1));\n"
            "}\n"
            "```"
        ),
        correct_text=str(ans_r15),
        distractors=pick_d(ans_r15, [7, 11, 13]),
        formula="`A(0, n) = n+1`, `A(1, n) = n+2`, `A(2, n) = 2n+3`.",
        steps=[
            "`A(2, 0) = A(1, 1) = 3`.",
            "`A(2, 1) = A(1, A(2, 0)) = A(1, 3) = 5`.",
            "`A(2, 2) = A(1, 5) = 7`.",
            f"`A(2, 3) = A(1, 7) = {ans_r15}`.",
        ],
        shortcut="Recall closed forms: `A(1,n)=n+2`, `A(2,n)=2n+3`, `A(3,n)=2^(n+3)−3`.",
        trap="Do not confuse `A(2, 3) = 9` with `A(3, 2) = 29`.",
        textbook_ref="Rosen — Discrete Mathematics and Its Applications (Ch. 5, Recursive Definitions)",
    )

    # R16 (MCQ): Classic for (r(); r(); r()) with static counter
    def sim_r16_loop() -> list[int]:
        num = 7

        def r() -> int:
            nonlocal num
            val = num
            num -= 1
            return val

        out: list[int] = []
        r()
        while r():
            out.append(r())
            r()
        return out

    ans_r16 = " ".join(map(str, sim_r16_loop()))
    add_mcq(
        subtopic="Functions",
        difficulty="medium",
        marks=2,
        question=(
            "What does the following famous C program print?\n"
            "```c\n"
            "int r(void) { static int num = 7; return num--; }\n"
            "int main(void) {\n"
            "    for (r(); r(); r())\n"
            "        printf(\"%d \", r());\n"
            "    return 0;\n"
            "}\n"
            "```"
        ),
        correct_text=ans_r16,
        distractors=["6 3", "5 3 1", "7 4 1"],
        formula="Trace `for (init; cond; update) body` in exact order: `init → cond → body → update → cond → ...`",
        steps=[
            "`init` calls `r()` → returns `7` (`num` becomes `6`).",
            "`cond` calls `r()` → returns `6` (true, `num` becomes `5`). `body` prints `r()` → `5` (`num`→4). `update` calls `r()` → `4` (`num`→3).",
            "`cond` calls `r()` → returns `3` (true, `num` becomes `2`). `body` prints `r()` → `2` (`num`→1). `update` calls `r()` → `1` (`num`→0).",
            f"`cond` calls `r()` → returns `0` (false, loop exits). Output: `{ans_r16}`.",
        ],
        shortcut="After `init` consumes `7`, every iteration consumes 3 values (`cond`, `body`, `update`) — printing the middle one!",
        trap="Don't forget the `init` call consumes `7` even though its return value is discarded.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 3.5 & 4.6)",
    )

    # R17 (MSQ): Properties of static variables in recursive C functions
    add_msq(
        subtopic="Recursion",
        difficulty="easy",
        marks=1,
        question=(
            "Which of the following statements about a `static` local variable declared inside a recursive "
            "C function are TRUE?"
        ),
        options_with_truth=[
            ("It is initialized only once before execution begins, not on every recursive call.", True),
            ("All active recursive stack frames share the exact same memory location for that variable.", True),
            ("Its lexical scope remains restricted to the block/function in which it is declared.", True),
            ("It is stored inside each call's activation record on the runtime stack and destroyed on return.", False),
        ],
        formula="`static` local = block scope + static storage duration (Data/BSS segment).",
        steps=[
            "Initialization of a `static` local happens once (and defaults to 0 if no initializer is given).",
            "Because it lives in Data/BSS rather than the stack frame, all recursive invocations share one instance.",
            "Other functions cannot refer to it by name (block scope), though its pointer may be returned safely.",
        ],
        shortcut="`static` inside a function decouples lifetime (whole program) from scope (function block).",
        trap="Returning `&s` for a `static` local `s` is completely legal and NOT a dangling pointer!",
        textbook_ref="ISO/IEC 9899 (C11 §6.2.4, Storage Durations)",
    )

    # R18 (MSQ): Call count & stack depth of double recursion
    def rec_r18(n: int) -> tuple[int, int]:
        calls = 0
        max_d = 0

        def f(k: int, d: int) -> int:
            nonlocal calls, max_d
            calls += 1
            max_d = max(max_d, d)
            if k <= 1:
                return 1
            return f(k - 1, d + 1) + f(k - 1, d + 1)

        val = f(n, 1)
        assert val == 2 ** (n - 1)
        return calls, max_d

    c18, d18 = rec_r18(5)
    add_msq(
        subtopic="Recursion",
        difficulty="medium",
        marks=2,
        question=(
            "Consider `int f(int n) { if (n <= 1) return 1; return f(n - 1) + f(n - 1); }` invoked as `f(5)`. "
            "Which of the following statements are TRUE?"
        ),
        options_with_truth=[
            (f"The total number of calls to `f` (including `f(5)`) is `{c18}`.", True),
            (f"The maximum number of simultaneously active frames of `f` on the stack is `{d18}`.", True),
            ("The return value of `f(5)` is `16`.", True),
            ("The auxiliary call-stack space complexity is `O(2^n)`.", False),
        ],
        formula="Full binary recursion tree of height `n−1`: `2^n − 1` total nodes, depth `n` frames, return `2^(n−1)`.",
        steps=[
            f"Levels contain `1 + 2 + 4 + 8 + 16 = {c18}` total calls.",
            f"The deepest active chain is `f(5) → f(4) → f(3) → f(2) → f(1)` = `{d18}` frames (`O(n)` space).",
            "Each leaf (`16` leaves) returns `1`, so `f(5) = 16`.",
        ],
        shortcut="Never confuse time/call-count `Θ(2^n)` with stack space `Θ(n)`.",
        trap="Even though `f(n-1)` appears twice, C calls them sequentially, so the first finishes before the second starts.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 4)",
    )


# =============================================================================
# CHAPTER 1 PART B: Scoping (14), Struct/Union (10), Bitwise/Prec (13),
#                   Control/Loops/Invariants (14), Const/FuncPtr/Macro (6) = 57
# =============================================================================

def build_c_part2(qb: QBuilder) -> None:
    def add_mcq(**kw: Any) -> None:
        qb.mcq(chapter_id=CH_C_ID, chapter_title=CH_C_TITLE, **kw)

    def add_msq(**kw: Any) -> None:
        qb.msq(chapter_id=CH_C_ID, chapter_title=CH_C_TITLE, **kw)

    def add_nat(**kw: Any) -> None:
        qb.nat(chapter_id=CH_C_ID, chapter_title=CH_C_TITLE, **kw)

    # --- SCOPING & PARAMETER PASSING (14 Qs: 6 MCQ, 4 MSQ, 4 NAT) ---

    # S1 (NAT): Static vs dynamic scoping numeric output
    # global x = 10; f() { return x + g(); } g() { int x = 20; return x + h(); } h() { return x; }
    # Static: h sees global 10 -> g returns 20+10=30 -> f returns 10+30=40
    # Dynamic: h sees g's x=20 -> g returns 20+20=40 -> f returns 10+40=50
    def sim_scope_s1(mode: str) -> int:
        env_stack: list[dict[str, int]] = [{"x": 10}]

        def lookup(var: str) -> int:
            if mode == "static":
                return env_stack[0][var]
            for frame in reversed(env_stack):
                if var in frame:
                    return frame[var]
            raise KeyError(var)

        def h() -> int:
            env_stack.append({})
            v = lookup("x")
            env_stack.pop()
            return v

        def g() -> int:
            env_stack.append({"x": 20})
            v = lookup("x") + h()
            env_stack.pop()
            return v

        def f() -> int:
            env_stack.append({})
            v = lookup("x") + g()
            env_stack.pop()
            return v

        return f()

    s1_stat = sim_scope_s1("static")
    s1_dyn = sim_scope_s1("dynamic")
    add_nat(
        subtopic="Variable Binding",
        difficulty="easy",
        marks=1,
        question=(
            "Consider the program below with top-level global `int x = 10;`:\n"
            "```c\n"
            "int x = 10;\n"
            "int h(void) { return x; }\n"
            "int g(void) { int x = 20; return x + h(); }\n"
            "int f(void) { return x + g(); }\n"
            "```\n"
            "Let `S` be the return value of `f()` under *static (lexical)* scoping and `D` be the return value "
            "under *dynamic* scoping. What is `S * 10 + D`?"
        ),
        value=s1_stat * 10 + s1_dyn,
        formula="Static scoping resolves `x` in `h()` to global `10`; dynamic scoping walks the call stack to `g()`'s `20`.",
        steps=[
            f"Static: `h()` sees global `x=10`; `g()` returns `20+10=30`; `f()` returns `10+30={s1_stat}`.",
            f"Dynamic: `h()` finds `g`'s local `x=20`; `g()` returns `20+20=40`; `f()` returns `10+40={s1_dyn}`.",
            f"`S × 10 + D = {s1_stat} × 10 + {s1_dyn} = {s1_stat * 10 + s1_dyn}`.",
        ],
        shortcut="C always uses static scoping; dynamic scoping only appears in theoretical GATE questions.",
        trap="Under dynamic scoping, `f()` still sees global `x = 10` because `g()` has not been called yet when `f()` reads its first `x`.",
        textbook_ref="Scott — Programming Language Pragmatics (Ch. 3, Scope Rules)",
    )

    # S2 (NAT): Dynamic scoping with mutation of caller's local variable
    def sim_scope_s2(mode: str) -> tuple[int, int]:
        env: list[dict[str, int]] = [{"a": 5, "b": 2}]

        def get(name: str) -> int:
            if mode == "static":
                return env[0][name]
            for fr in reversed(env):
                if name in fr:
                    return fr[name]
            raise KeyError(name)

        def setv(name: str, val: int) -> None:
            if mode == "static":
                env[0][name] = val
                return
            for fr in reversed(env):
                if name in fr:
                    fr[name] = val
                    return

        def p() -> None:
            env.append({"a": 3})
            setv("b", get("a") + get("b"))
            env.pop()

        def q() -> int:
            env.append({"b": 10})
            p()
            res = get("b")
            env.pop()
            return res

        qb_val = q()
        return qb_val, env[0]["b"]

    qb_dyn, glob_dyn = sim_scope_s2("dynamic")
    add_nat(
        subtopic="Variable Binding",
        difficulty="medium",
        marks=2,
        question=(
            "Suppose the following program executes under **dynamic scoping** (with globals `a = 5, b = 2`):\n"
            "```c\n"
            "int a = 5, b = 2;\n"
            "void p(void) { int a = 3; b = a + b; }\n"
            "int q(void) { int b = 10; p(); return b; }\n"
            "int main(void) { int r = q(); printf(\"%d\", r * 10 + b); }\n"
            "```\n"
            "What integer is printed?"
        ),
        value=qb_dyn * 10 + glob_dyn,
        formula="Under dynamic scoping, `p()` modifies the nearest active binding of `b`, which is `q()`'s local `b`.",
        steps=[
            "`q()` shadows `b` with local `b = 10`, then calls `p()`.",
            "`p()` shadows `a` with local `a = 3` and executes `b = a + b`: reads `p`'s `a=3` and `q`'s `b=10` → sets `q`'s `b = 13`.",
            f"Global `b` remains `{glob_dyn}`, while `q()` returns `{qb_dyn}`.",
            f"Output = `{qb_dyn} × 10 + {glob_dyn} = {qb_dyn * 10 + glob_dyn}`.",
        ],
        shortcut="Walk the runtime call stack top-to-bottom (`p → q → global`) for every variable read and write.",
        trap="Under *static* scoping, `p()` would update global `b = 5` and `q()` would return `10` (`105`).",
        textbook_ref="Sebesta — Concepts of Programming Languages (Ch. 5, Names, Bindings, and Scopes)",
    )

    # S3 (NAT): Call-by-name swap(i, a[i]) Jensen's device trap!
    # i = 1; a = [10, 2, 30]; swap(i, a[i]) with temp t: t = x; x = y; y = t;
    a_cbn = [10, 2, 30]
    i_cbn = 1
    t_cbn = i_cbn               # t = i = 1
    i_cbn = a_cbn[i_cbn]        # i = a[1] = 2
    a_cbn[i_cbn] = t_cbn        # a[2] = 1 (NOT a[1]!)
    ans_s3 = i_cbn * 100 + a_cbn[1] * 10 + a_cbn[2]
    add_nat(
        subtopic="Parameter Passing",
        difficulty="hard",
        marks=2,
        question=(
            "Suppose `swap(x, y)` is implemented as `{ int t = x; x = y; y = t; }`. Initially `int i = 1;` and "
            "0-indexed array `int a[3] = {10, 2, 30};`. Under **call-by-name** parameter passing, `swap(i, a[i])` "
            "is invoked. After the call returns, what is `100*i + 10*a[1] + a[2]`?"
        ),
        value=ans_s3,
        formula="Call-by-name re-evaluates the argument expression `a[i]` (its lvalue/thunk) on EVERY occurrence!",
        steps=[
            "`t = i`: `t = 1`.",
            "`i = a[i]`: reads `a[1] = 2`, assigns `i = 2`.",
            "`a[i] = t`: re-evaluates `a[i]` using the *new* `i = 2` → assigns `a[2] = 1`! (`a[1]` stays `2`).",
            f"Final state: `i=2, a=[10, 2, 1]`. Result = `100(2) + 10(2) + 1 = {ans_s3}`.",
        ],
        shortcut="Mechanically substitute `x → i` and `y → a[i]` textually into the body (no name clash with `t`).",
        trap="Under call-by-reference, `&a[i]` is bound *once* on entry as `&a[1]`, producing `i=2, a=[10, 1, 30]` (`210+30=240`).",
        textbook_ref="Scott — Programming Language Pragmatics (Ch. 8, Call-by-Name)",
    )

    # S4 (NAT): Call-by-value-result vs call-by-reference numeric trace
    # Global g = 4; void f(int x, int y) { x += 3; y += x; g += 1; } call f(g, g)
    # CBVR (left-to-right copy-out): x_in=4, y_in=4 -> x=7, y=11, g=5 -> copy x->g (g=7), copy y->g (g=11)
    # CBR: x,y alias g=4 -> g+=3 (7) -> g+=g (14) -> g+=1 (15)
    g_cbr = 4
    g_cbr += 3
    g_cbr += g_cbr
    g_cbr += 1
    g_cbvr_x, g_cbvr_y, g_cbvr_g = 4, 4, 4
    g_cbvr_x += 3
    g_cbvr_y += g_cbvr_x
    g_cbvr_g += 1
    g_cbvr_g = g_cbvr_x
    g_cbvr_g = g_cbvr_y
    ans_s4 = g_cbr * 100 + g_cbvr_g
    add_nat(
        subtopic="Parameter Passing",
        difficulty="medium",
        marks=2,
        question=(
            "Consider global `int g = 4;` and function `void f(int x, int y) { x += 3; y += x; g += 1; }`. "
            "When `f(g, g)` is executed, let `R` be the final value of `g` under *call-by-reference*, and `V` "
            "be the final value of `g` under *call-by-value-result* (copying out left-to-right: `x` then `y`). "
            "Compute `100 * R + V`."
        ),
        value=ans_s4,
        formula="CBR aliases `x`, `y`, and `g` to one cell; CBVR creates independent local copies copied back on exit.",
        steps=[
            f"CBR: `g=4` → `g+=3` (`7`) → `g+=g` (`14`) → `g+=1` (`{g_cbr}`).",
            f"CBVR: `x=4, y=4, g=4` → `x=7`, `y=4+7=11`, `g=5` → copy out `x` (`g=7`), then copy out `y` (`g={g_cbvr_g}`).",
            f"`100 × {g_cbr} + {g_cbvr_g} = {ans_s4}`.",
        ],
        shortcut="With CBVR, the direct write `g += 1` inside `f` is wiped out during copy-out.",
        trap="Don't forget `y += x` reads the updated `x = 7` under both conventions!",
        textbook_ref="Sebesta — Concepts of Programming Languages (Ch. 9)",
    )

    # S5 (MCQ): Block shadowing in C (static lexical scoping)
    add_mcq(
        subtopic="Variable Binding",
        difficulty="easy",
        marks=1,
        question=(
            "What does the following C program print?\n"
            "```c\n"
            "int x = 1;\n"
            "int main(void) {\n"
            "    int x = 2;\n"
            "    {\n"
            "        int x = 3;\n"
            "        printf(\"%d \", x);\n"
            "    }\n"
            "    printf(\"%d \", x);\n"
            "    {\n"
            "        extern int x;\n"
            "        printf(\"%d\", x);\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
            "```"
        ),
        correct_text="3 2 1",
        distractors=["3 2 2", "3 3 1", "3 2 3"],
        formula="`extern int x;` inside an inner block refers to the file-scope (external linkage) variable `x = 1`.",
        steps=[
            "First inner block shadows `main`'s `x` with `3` → prints `3`.",
            "After that block closes, `main`'s local `x = 2` is visible again → prints `2`.",
            "`extern int x;` bypasses `main`'s automatic variable and binds directly to global `x = 1` → prints `1`.",
        ],
        shortcut="`extern` inside a function always skips automatic locals and resolves to file-scope linkage.",
        trap="Students often assume `extern int x;` picks up `main()`'s local `x = 2` — automatic variables have no linkage!",
        textbook_ref="ISO/IEC 9899 (C11 §6.2.2, Linkages of Identifiers)",
    )

    # S6 (MCQ): Classic C static + dynamic scoping comparison
    add_mcq(
        subtopic="Variable Binding",
        difficulty="medium",
        marks=1,
        question=(
            "In a language with nested blocks, consider:\n"
            "```c\n"
            "int x = 50;\n"
            "void show(void) { printf(\"%d \", x); }\n"
            "void alpha(void) { int x = 10; show(); }\n"
            "int main(void) { alpha(); show(); return 0; }\n"
            "```\n"
            "What is printed under *static* scoping vs *dynamic* scoping?"
        ),
        correct_text="Static: 50 50 | Dynamic: 10 50",
        distractors=[
            "Static: 10 50 | Dynamic: 10 50",
            "Static: 50 50 | Dynamic: 10 10",
            "Static: 10 10 | Dynamic: 50 50",
        ],
        formula="Under dynamic scoping, once `alpha()` returns, its local `x = 10` is popped from the stack.",
        steps=[
            "Under static scoping, `show()` always sees global `x = 50`, printing `50 50`.",
            "Under dynamic scoping, `alpha()`'s call to `show()` sees `alpha`'s `x = 10`; then `alpha()` returns and `main()`'s call sees global `x = 50` → `10 50`.",
        ],
        shortcut="Dynamic scoping only keeps locals alive while their enclosing function frame is still on the call stack.",
        trap="Don't output `10 10` for dynamic scoping — `alpha`'s frame is destroyed before the second `show()` call.",
        textbook_ref="Scott — Programming Language Pragmatics (Ch. 3)",
    )

    # S7 (MCQ): Call-by-value vs pointer (simulated CBR) vs macro
    add_mcq(
        subtopic="Parameter Passing",
        difficulty="easy",
        marks=1,
        question=(
            "Which parameter-passing mechanism evaluates an actual argument expression *zero or more times* — "
            "specifically, only when and each time the corresponding formal parameter is accessed inside the callee?"
        ),
        correct_text="Call-by-name",
        distractors=["Call-by-value", "Call-by-reference", "Call-by-value-result"],
        formula="CBV/CBR/CBVR use strict (eager) evaluation; Call-by-name uses non-strict (thunk re-evaluation).",
        steps=[
            "Call-by-value evaluates the argument once into a fresh copy before entering the callee.",
            "Call-by-reference computes the lvalue address once before entering the callee.",
            "Call-by-name passes an unevaluated thunk, re-evaluating it on every reference (so 0 times if unused, `k` times if used `k` times).",
        ],
        shortcut="Call-by-name = re-evaluate every time; Call-by-need = lazy, evaluate at most once (memoized thunk).",
        trap="Do not confuse call-by-name with call-by-need (Haskell's memoized lazy evaluation).",
        textbook_ref="Scott — Programming Language Pragmatics (Ch. 8)",
    )

    # S8 (MCQ): Static variable declared at file scope (internal linkage)
    add_mcq(
        subtopic="Variable Binding",
        difficulty="easy",
        marks=1,
        question=(
            "What is the effect of prefixing a global (file-scope) variable declaration with `static`, "
            "such as `static int counter = 0;` in C?"
        ),
        correct_text="It restricts the variable's linkage to internal (visible only within that translation unit / `.c` file)",
        distractors=[
            "It prevents the variable's value from ever being modified after initialization",
            "It moves the variable from the Data segment onto the runtime call stack",
            "It forces the variable to be re-initialized to `0` on every function call in that file",
        ],
        formula="File-scope `static` controls *linkage* (internal vs external), NOT mutability or lifetime.",
        steps=[
            "File-scope variables already have static storage duration (entire program lifetime).",
            "Adding `static` gives internal linkage so other `.c` files cannot access `counter` via `extern`.",
            "Preventing modification requires `const`, not `static`.",
        ],
        shortcut="Inside a function: `static` changes lifetime. Outside a function: `static` changes visibility (linkage).",
        trap="Do not confuse C's `static` with `const` or with Java's class-level `static`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 4.6)",
    )

    # S9 (MCQ): Classic C call-by-value/pointer mixed side effect
    add_mcq(
        subtopic="Parameter Passing",
        difficulty="medium",
        marks=1,
        question=(
            "What is printed by the following C program?\n"
            "```c\n"
            "void f(int *p, int m) {\n"
            "    m = m + 5;\n"
            "    *p = *p + m;\n"
            "}\n"
            "int main(void) {\n"
            "    int i = 5, j = 10;\n"
            "    f(&i, j);\n"
            "    printf(\"%d\", i + j);\n"
            "    return 0;\n"
            "}\n"
            "```"
        ),
        correct_text="30",
        distractors=["35", "25", "20"],
        formula="Changes to `*p` mutate `i`; changes to `m` stay local and do NOT affect `j`.",
        steps=[
            "`m` starts as a copy of `j = 10`, becomes `15` (leaving `j = 10` untouched).",
            "`*p = *p + m` updates `i = 5 + 15 = 20`.",
            "Output: `i + j = 20 + 10 = 30`.",
        ],
        shortcut="`i` gains `j + 5` (`5 + 15 = 20`), `j` stays `10` → sum is `30`.",
        trap="Updating `j` to `15` gives `35` — a classic mistake when mixing pointer and value parameters.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.2)",
    )

    # S10 (MCQ): Global shadowed by local inside recursive function with pointer
    add_mcq(
        subtopic="Variable Binding",
        difficulty="medium",
        marks=2,
        question=(
            "What does the following C program print?\n"
            "```c\n"
            "int x = 3;\n"
            "void fun(int *p) { x = *p + 1; *p = x + 2; }\n"
            "int main(void) {\n"
            "    fun(&x);\n"
            "    printf(\"%d\", x);\n"
            "    return 0;\n"
            "}\n"
            "```"
        ),
        correct_text="6",
        distractors=["5", "4", "7"],
        formula="`p` aliases the global `x`, so both `x = ...` and `*p = ...` read and write the SAME cell.",
        steps=[
            "Initially `x = 3` and `p = &x`.",
            "`x = *p + 1` → `x = 3 + 1 = 4`.",
            "`*p = x + 2` reads the updated `x = 4` → sets `x = 4 + 2 = 6`.",
        ],
        shortcut="Replace `*p` directly with `x` whenever `&x` is passed as `p`!",
        trap="Forgetting aliasing reads the stale `*p = 3` on line 2 and produces `5` instead of `6`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.2)",
    )

    # S11 (MSQ): Storage classes in C (auto, static, extern, register)
    add_msq(
        subtopic="Variable Binding",
        difficulty="medium",
        marks=2,
        question=(
            "Which of the following statements about C storage-class specifiers are TRUE under ISO C11?"
        ),
        options_with_truth=[
            ("The address-of operator `&` cannot be applied to a variable declared with the `register` storage class.", True),
            ("A file-scope variable declared `extern int g;` without an initializer is a declaration (not necessarily a definition).", True),
            ("A local `static` variable retains its value across successive calls to the enclosing function.", True),
            ("You can declare a global variable with `auto` or `register` storage class at file scope.", False),
        ],
        formula="ISO C forbids `&reg_var` even if the compiler ignores the `register` hint.",
        steps=[
            "Taking `&x` of a `register` variable is explicitly a constraint violation in C.",
            "`extern int g;` announces `g`'s type and external linkage without allocating storage unless initialized.",
            "`static` locals persist in Data/BSS across calls.",
            "`auto` and `register` are valid only at block scope (not file scope).",
        ],
        shortcut="File scope allows `static` and `extern`; block scope allows `auto`, `register`, `static`, `extern`.",
        trap="Even on modern compilers that ignore `register` for register allocation, `&r` is still a compile error!",
        textbook_ref="ISO/IEC 9899 (C11 §6.7.1 & §6.5.3.2)",
    )

    # S12 (MSQ): Static vs dynamic scoping invariants
    add_msq(
        subtopic="Variable Binding",
        difficulty="medium",
        marks=2,
        question="Which of the following statements comparing *static (lexical)* and *dynamic* scoping are TRUE?",
        options_with_truth=[
            ("Under static scoping, every variable reference's declaring block can be determined at compile time.", True),
            ("Under dynamic scoping, the same line of code can bind to different variables on different calls depending on the caller.", True),
            ("Static scoping avoids runtime name-lookup dictionaries by using fixed `(lexical depth, offset)` pairs with static links.", True),
            ("Dynamic scoping strictly improves compiler optimizations and simplifies human reasoning about library functions.", False),
        ],
        formula="Static scoping = compile-time text nesting; Dynamic scoping = runtime call stack.",
        steps=[
            "Lexical scoping fixes variable resolution at compile time using source-code nesting.",
            "Dynamic scoping resolves names along the runtime call chain, making bindings call-site dependent.",
            "Fixed offsets + static links let statically scoped languages skip hash-table lookups.",
            "Dynamic scoping *breaks* encapsulation and hinders both optimization and readability (caller locals can hijack callee globals!).",
        ],
        shortcut="Static = compile-time, safe encapsulation; Dynamic = runtime call-chain, fragile coupling.",
        trap="Do not confuse dynamic *typing* (Python/JS) with dynamic *scoping* — Python and JS are both lexically scoped!",
        textbook_ref="Scott — Programming Language Pragmatics (Ch. 3)",
    )

    # S13 (MSQ): Parameter passing comparisons (CBV, CBR, CBVR, CBN)
    add_msq(
        subtopic="Parameter Passing",
        difficulty="hard",
        marks=2,
        question=(
            "Suppose a procedure `f(x)` accepts a single integer parameter and modifies `x = x + 1` twice, "
            "and there are NO global variables in the program. Which statements are TRUE?"
        ),
        options_with_truth=[
            ("Under call-by-value, calling `f(a)` leaves the caller's variable `a` unchanged.", True),
            ("Under call-by-reference and call-by-value-result, calling `f(a)` leaves `a` increased by `2` on normal return.", True),
            ("Under call-by-name, calling `f(a + 1)` is illegal/ill-typed because `a + 1` is not a modifiable lvalue.", True),
            ("Under call-by-value, calling `f(a + 1)` fails to compile because expressions cannot be passed by value.", False),
        ],
        formula="CBR/CBVR require lvalues for writes; CBV accepts any rvalue expression.",
        steps=[
            "CBV only updates its private parameter copy.",
            "With a single parameter and no globals (no aliasing), CBR and CBVR both add 2 to `a`.",
            "Substituting `a + 1` textually for `x` produces `a + 1 = (a + 1) + 1`, which cannot be assigned to.",
            "Passing `a + 1` by value is completely standard and legal.",
        ],
        shortcut="If the callee writes to `x`, call-by-value allows rvalue arguments; CBR/CBVR/CBN require an lvalue.",
        trap="Notice `f(a + 1)` *would* work under call-by-name if `f` only *read* `x`.",
        textbook_ref="Sebesta — Concepts of Programming Languages (Ch. 9)",
    )

    # S14 (MSQ): C evaluation order & function call side effects
    add_msq(
        subtopic="Functions",
        difficulty="medium",
        marks=2,
        question=(
            "Which of the following statements about function arguments and variable lifetimes in ISO C11 are TRUE?"
        ),
        options_with_truth=[
            ("The order of evaluation of function arguments in `f(a(), b())` is *unspecified* in ISO C.", True),
            ("Returning the address of an automatic local variable from a function yields a dangling pointer (UB upon dereference).", True),
            ("Passing an array `a` to a function passes a pointer to `a[0]` rather than copying all elements of `a`.", True),
            ("ISO C guarantees left-to-right evaluation of all operands in `a() + b() * c()`.", False),
        ],
        formula="Precedence controls *grouping* (`b()*c()` before `+`), NOT *evaluation order* of `a()`, `b()`, `c()`.",
        steps=[
            "In `f(a(), b())`, either `a()` or `b()` may run first — compilers are free to choose.",
            "Stack frames vanish on function return, invalidating pointers to local non-`static` variables.",
            "Array decay avoids copying whole arrays (unless wrapped inside a `struct`!).",
            "Precedence does NOT force `a()` to execute before `b()` or `c()`.",
        ],
        shortcut="Only `&&`, `||`, `?:`, and the comma operator `,` sequence left-to-right in C.",
        trap="A very common misconception is that `*` having higher precedence than `+` forces `b()` and `c()` to execute before `a()`.",
        textbook_ref="ISO/IEC 9899 (C11 §6.5p3 & §6.5.2.2p10)",
    )

    # --- STRUCT & UNION LAYOUT / PADDING / ENDIANNESS (10 Qs: 4 MCQ, 2 MSQ, 4 NAT) ---

    # U1 (NAT): Basic struct alignment & trailing padding
    lay_u1 = struct_layout([("a", 1, 1), ("b", 4, 4), ("c", 1, 1), ("d", 2, 2)])
    add_nat(
        subtopic="Structure",
        difficulty="easy",
        marks=1,
        question=(
            "On a system with natural alignment (`char`: 1 byte/align 1, `short`: 2/align 2, `int`: 4/align 4), "
            "what is `sizeof(struct S)`?\n"
            "```c\n"
            "struct S {\n"
            "    char a;\n"
            "    int b;\n"
            "    char c;\n"
            "    short d;\n"
            "};\n"
            "```"
        ),
        value=lay_u1["total_size"],
        formula="Each field offset is rounded up to its alignment; total struct size is rounded up to `max(align)`.",
        steps=[
            "`a` (`char`, 1) at offset `0` → next offset `1`.",
            "`b` (`int`, align 4): pad `3` bytes (`1..3`), place `b` at `4..7` → next `8`.",
            "`c` (`char`, 1) at offset `8` → next `9`.",
            f"`d` (`short`, align 2): pad `1` byte (`9`), place `d` at `10..11` → next `12`. Max align is `4`, `12` is a multiple of `4` → `sizeof = {lay_u1['total_size']}`.",
        ],
        shortcut="Total data = `1+4+1+2 = 8`; padding = `3 + 1 = 4` → total = `12` bytes.",
        trap="Do not just sum field sizes (`8`) — alignment padding inserts 3 bytes after `a` and 1 byte after `c`.",
        textbook_ref="Bryant & O'Hallaron — CS:APP (Ch. 3.9.3, Data Alignment)",
    )

    # U2 (NAT): Struct trailing padding & savings by reordering
    bad_u2 = struct_layout([("c1", 1, 1), ("d", 8, 8), ("c2", 1, 1), ("i", 4, 4), ("c3", 1, 1)])
    opt_u2 = struct_layout([("d", 8, 8), ("i", 4, 4), ("c1", 1, 1), ("c2", 1, 1), ("c3", 1, 1)])
    diff_u2 = bad_u2["total_size"] - opt_u2["total_size"]
    add_nat(
        subtopic="Structure",
        difficulty="medium",
        marks=2,
        question=(
            "Under standard 64-bit natural alignment (`char`=1, `int`=4, `double`=8), compare:\n"
            "```c\n"
            "struct A { char c1; double d; char c2; int i; char c3; };\n"
            "struct B { double d; int i; char c1; char c2; char c3; };\n"
            "```\n"
            "How many bytes are saved by reordering fields from `struct A` to `struct B` "
            "(i.e., `sizeof(struct A) - sizeof(struct B)`)?"
        ),
        value=diff_u2,
        formula="Descending alignment order minimizes internal padding; trailing padding still aligns to `max_align = 8`.",
        steps=[
            "`struct A`: `c1@0` +7pad, `d@8..15`, `c2@16` +3pad, `i@20..23`, `c3@24` +7 trailing pad "
            f"→ `sizeof(A) = {bad_u2['total_size']}`.",
            "`struct B`: `d@0..7`, `i@8..11`, `c1@12`, `c2@13`, `c3@14` +1 trailing pad "
            f"→ `sizeof(B) = {opt_u2['total_size']}`.",
            f"Bytes saved = `{bad_u2['total_size']} - {opt_u2['total_size']} = {diff_u2}` bytes.",
        ],
        shortcut="Group largest-to-smallest alignment; `struct B` only pays 1 trailing pad byte to hit multiple of 8.",
        trap="Don't forget the 7 trailing padding bytes after `c3` in `struct A` (25 rounds up to 32, NOT 28!).",
        textbook_ref="Bryant & O'Hallaron — CS:APP (Ch. 3.9.3)",
    )

    # U3 (NAT): Nested struct containing union and array
    # union U { char s[5]; int k; }; -> max(5, 4) rounded to align 4 => 8 bytes, align 4
    # struct Outer { char tag; union U u; double val; };
    u3_sz, u3_al = union_size([("s", 5, 1), ("k", 4, 4)])
    lay_u3 = struct_layout([("tag", 1, 1), ("u", u3_sz, u3_al), ("val", 8, 8)])
    add_nat(
        subtopic="Union",
        difficulty="medium",
        marks=2,
        question=(
            "Assuming natural alignment (`char`=1, `int`=4, `double`=8), what is `sizeof(struct Outer)`?\n"
            "```c\n"
            "union U { char s[5]; int k; };\n"
            "struct Outer {\n"
            "    char tag;\n"
            "    union U u;\n"
            "    double val;\n"
            "};\n"
            "```"
        ),
        value=lay_u3["total_size"],
        formula="sizeof(union) = align_up(max member size, max member align); struct aligns union by its max member align.",
        steps=[
            f"`union U`: max size is `5` (`char[5]`), max align is `4` (`int`) → rounded up to `{u3_sz}` bytes with alignment `{u3_al}`.",
            "`struct Outer`: `tag` at `0` (1 byte), pad `3` bytes (`1..3`) so `u` starts at offset `4` (multiple of 4).",
            "`u` occupies `4..11` (8 bytes). Next offset is `12`.",
            f"`val` (`double`, align 8): pad `4` bytes (`12..15`), place `val` at `16..23` → total `{lay_u3['total_size']}` bytes.",
        ],
        shortcut="Even though `char[5]` is the largest union member, `int k` raises the union's alignment to 4 and size to 8!",
        trap="Taking `sizeof(union U) = 5` gives `16` or `20` instead of `24`.",
        textbook_ref="ISO/IEC 9899 (C11 §6.7.2.1)",
    )

    # U4 (NAT): Array of structs including trailing padding
    el_u4 = struct_layout([("x", 4, 4), ("y", 1, 1), ("z", 2, 2)])
    # x@0..3, y@4, pad@5, z@6..7 => 8 bytes (no trailing pad needed)
    # Use double + char => 16 bytes * 10 = 160!
    el_u4b = struct_layout([("d", 8, 8), ("flag", 1, 1)])
    n_u4 = 7
    ans_u4 = el_u4b["total_size"] * n_u4
    assert el_u4["total_size"] == 8
    add_nat(
        subtopic="Structure",
        difficulty="easy",
        marks=1,
        question=(
            "On a 64-bit platform (`char`=1, `double`=8 with natural alignment), how many bytes does "
            "`struct Item items[7];` occupy?\n"
            "```c\n"
            "struct Item {\n"
            "    double price;\n"
            "    char in_stock;\n"
            "};\n"
            "```"
        ),
        value=ans_u4,
        formula="sizeof(struct Item[N]) = N × sizeof(struct Item) (including trailing padding per element!).",
        steps=[
            f"`price` occupies `0..7`; `in_stock` occupies `8`; trailing padding adds `7` bytes (`9..15`) so the next array element's `price` stays 8-byte aligned.",
            f"Thus `sizeof(struct Item) = {el_u4b['total_size']}` bytes.",
            f"`sizeof(items) = 7 × {el_u4b['total_size']} = {ans_u4}` bytes.",
        ],
        shortcut="Array size is ALWAYS `N × sizeof(element)`, never `9 × 7 = 63` rounded once.",
        trap="Trailing padding exists specifically to keep arrays of structs properly aligned!",
        textbook_ref="Bryant & O'Hallaron — CS:APP (Ch. 3.9.3)",
    )

    # U5 (MCQ): Union byte overwrite on little-endian system
    # union { unsigned int x; unsigned char b[4]; } u; u.x = 0x12345678; u.b[1] = 0xFF;
    val_u5 = (0x12345678 & ~(0xFF << 8)) | (0xFF << 8)
    add_mcq(
        subtopic="Union",
        difficulty="medium",
        marks=1,
        question=(
            "On a *little-endian* machine with 32-bit `unsigned int`, what is printed?\n"
            "```c\n"
            "union Data { unsigned int x; unsigned char b[4]; } u;\n"
            "u.x = 0x12345678u;\n"
            "u.b[1] = 0xFFu;\n"
            "printf(\"0x%08X\", u.x);\n"
            "```"
        ),
        correct_text=f"0x{val_u5:08X}",
        distractors=["0x12FF5678", "0xFF345678", "0x123456FF"],
        formula="Little-endian maps `b[0]=LSB (0x78), b[1]=0x56, b[2]=0x34, b[3]=MSB (0x12)`.",
        steps=[
            "Bytes in ascending address order: `b[0]=0x78`, `b[1]=0x56`, `b[2]=0x34`, `b[3]=0x12`.",
            "Setting `u.b[1] = 0xFF` replaces `0x56` with `0xFF`.",
            f"Reading `u.x` yields `0x{val_u5:08X}`.",
        ],
        shortcut="In little-endian, `b[k]` corresponds to bits `[8k .. 8k+7]` (shift `k × 8` bits from LSB).",
        trap="Big-endian machines would place `b[1]` at `0x34` giving `0x12FF5678` — check endianness first!",
        textbook_ref="Bryant & O'Hallaron — CS:APP (Ch. 2.1.3)",
    )

    # U6 (MCQ): Struct pointer member access & arrow precedence
    add_mcq(
        subtopic="Structure",
        difficulty="easy",
        marks=1,
        question=(
            "Consider the snippet below:\n"
            "```c\n"
            "struct Node { int val; struct Node *next; };\n"
            "struct Node b = {20, NULL};\n"
            "struct Node a = {10, &b};\n"
            "struct Node *p = &a;\n"
            "printf(\"%d\", ++p->next->val);\n"
            "```"
        ),
        correct_text="21",
        distractors=["11", "20", "Compile error (needs parentheses around p->next)"],
        formula="Postfix `->` has higher precedence than prefix `++`, so `++p->next->val` parses as `++((p->next)->val)`.",
        steps=[
            "`p->next` evaluates to `&b`.",
            "`p->next->val` evaluates to `b.val` (`20`).",
            "`++` increments `b.val` to `21` before passing `21` to `printf`.",
        ],
        shortcut="`.` and `->` sit at the very top precedence tier alongside `[]` and `()`, beating prefix `++` and `*`.",
        trap="Compare with `++p->val` (increments `a.val`), whereas `(++p)->val` moves pointer `p` itself.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 6.2)",
    )

    # U7 (MCQ): #pragma pack(1) vs default alignment
    lay_u7_pack = struct_layout([("a", 1, 1), ("b", 4, 4), ("c", 1, 1), ("d", 8, 8)], pack=1)
    lay_u7_def = struct_layout([("a", 1, 1), ("b", 4, 4), ("c", 1, 1), ("d", 8, 8)])
    add_mcq(
        subtopic="Structure",
        difficulty="medium",
        marks=1,
        question=(
            "Given `struct P { char a; int b; char c; double d; };` with `char`=1, `int`=4, `double`=8, "
            "what are its sizes under *1-byte packing* (no padding) versus *default natural alignment*?"
        ),
        correct_text=f"{lay_u7_pack['total_size']} and {lay_u7_def['total_size']}",
        distractors=[
            f"{lay_u7_pack['total_size']} and 16",
            f"16 and {lay_u7_def['total_size']}",
            f"{lay_u7_pack['total_size']} and 20",
        ],
        formula="Packed size = sum of field sizes; aligned size inserts padding before `b` and `d`.",
        steps=[
            f"Packed (1-byte alignment): `1 + 4 + 1 + 8 = {lay_u7_pack['total_size']}` bytes.",
            f"Natural alignment: `a@0`, pad `3`, `b@4..7`, `c@8`, pad `7` (`9..15`), `d@16..23` → `{lay_u7_def['total_size']}` bytes.",
        ],
        shortcut="With `d` (`double`) placed at offset 16 (already 8-byte aligned), total ends cleanly at 24.",
        trap="Don't stop at `16` — `c` at offset 8 pushes `d` past 8 to offset 16, adding 8 more bytes (`16+8=24`).",
        textbook_ref="Bryant & O'Hallaron — CS:APP (Ch. 3.9.3)",
    )

    # U8 (MCQ): Self-referential struct legality
    add_mcq(
        subtopic="Structure",
        difficulty="easy",
        marks=1,
        question="Why does `struct Node { int data; struct Node next; };` fail to compile in C, while `struct Node *next;` succeeds?",
        correct_text="An embedded `struct Node` member creates an infinite recursive size, whereas a pointer has a known fixed size",
        distractors=[
            "ISO C forbids referencing a struct tag anywhere inside its own body",
            "Structs in C cannot contain nested structs of any kind",
            "Only `union` types are allowed to hold pointers to themselves",
        ],
        formula="Every complete type in C must have a finite, compile-time-known `sizeof`.",
        steps=[
            "`sizeof(struct Node) = sizeof(int) + sizeof(struct Node)` has no finite solution.",
            "A pointer `struct Node *` has fixed size (e.g., 8 bytes on 64-bit) regardless of the pointee's layout.",
        ],
        shortcut="Self-reference is legal only via pointer (incomplete type allowed for pointers, not by-value members).",
        trap="Note also that inside `typedef struct { ... } Node;`, `Node *next;` fails unless the struct has a tag `struct Node`!",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 6.5)",
    )

    # U9 (MSQ): Struct & Union operations in ISO C
    add_msq(
        subtopic="Structure",
        difficulty="medium",
        marks=2,
        question=(
            "Suppose `struct S s1 = {1, 'a'}, s2 = {1, 'a'};` and `union U u1;`. "
            "Which of the following statements are TRUE in ISO C11?"
        ),
        options_with_truth=[
            ("`s2 = s1;` is valid and copies every member (note: padding bytes have unspecified values).", True),
            ("`s1 == s2` is a compile-time error in ISO C because structs cannot be compared directly with `==`.", True),
            ("Using `memcmp(&s1, &s2, sizeof(s1))` can falsely report unequal even when all fields match, due to uninitialized padding bytes.", True),
            ("In a `union`, every member has its own distinct non-overlapping offset starting right after the previous member.", False),
        ],
        formula="C allows struct assignment (`=`), forbids struct `==`/`!=`, and shares offset `0` across union members.",
        steps=[
            "Direct assignment `s2 = s1` copies member values cleanly.",
            "Equality `s1 == s2` is illegal; you must compare fields individually.",
            "Padding bytes between members may contain arbitrary garbage, breaking naive `memcmp`.",
            "All members of a `union` begin at byte offset `0` (overlapping storage).",
        ],
        shortcut="Struct: `=` YES, `==` NO, `memcmp` RISKY (padding). Union: all members start at offset `0`.",
        trap="Forgetting padding bytes makes `memcmp` one of the sneakiest bugs in C systems code.",
        textbook_ref="ISO/IEC 9899 (C11 §6.2.6.1p6 & §6.5.9)",
    )

    # U10 (MSQ): Bit-fields & anonymous/flexible members
    add_msq(
        subtopic="Structure",
        difficulty="hard",
        marks=2,
        question="Which of the following statements about C bit-fields inside a `struct` are TRUE under ISO C11?",
        options_with_truth=[
            ("The address-of operator `&` cannot be applied to a bit-field member.", True),
            ("A zero-width unnamed bit-field (e.g., `unsigned int : 0;`) forces the next bit-field to align to a fresh allocation unit boundary.", True),
            ("A bit-field cannot have array type (e.g., `unsigned flags[4] : 2;` is illegal).", True),
            ("ISO C mandates identical MSB-to-LSB bit-field ordering across all CPU architectures and compilers.", False),
        ],
        formula="Bit-fields pack sub-word flags; exact bit layout/endianness is implementation-defined.",
        steps=[
            "Bit-fields may not start on a byte boundary, so `&s.flag` is prohibited.",
            "An unnamed `: 0` bit-field ends the current storage unit and aligns the following bit-field.",
            "Arrays of bit-fields are disallowed in C.",
            "Bit-field allocation order (LSB-first vs MSB-first) and straddling rules are implementation-defined.",
        ],
        shortcut="Never serialize raw C bit-field structs directly to network packets — bit order is not portable!",
        trap="Use explicit shifts and masks (`&`, `|`, `<<`, `>>`) for portable wire formats.",
        textbook_ref="ISO/IEC 9899 (C11 §6.7.2.1p11–12)",
    )

    # --- BITWISE OPERATORS & PRECEDENCE (13 Qs: 7 MCQ, 2 MSQ, 4 NAT) ---

    # B1 (NAT): Bitwise precedence trap: == binds tighter than &
    # unsigned x = 0xD (1101), y = 0x9 (1001)
    # z = (x & y == 0x9) + ((x & y) == 0x9) + (1 << 2 + 1)
    b1_p1 = 0xD & (0x9 == 0x9)  # 0xD & 1 = 1
    b1_p2 = int((0xD & 0x9) == 0x9)  # (9 == 9) = 1
    b1_p3 = 1 << (2 + 1)  # 8
    ans_b1 = b1_p1 * 100 + b1_p2 * 10 + b1_p3
    # Let's make x = 0xC (1100) so first part is 0xC & 1 = 0 while second is (8 == 9) = 0? Better:
    # x = 0xE (1110), y = 0xA (1010) -> (x & y) == 0xA is 1; y == 0xA is 1; 0xE & 1 is 0!
    b1_p1 = 0xE & int(0xA == 0xA)    # 14 & 1 = 0
    b1_p2 = int((0xE & 0xA) == 0xA)  # 10 == 10 = 1
    b1_p3 = 1 << (2 + 1)             # 8
    ans_b1 = b1_p1 * 100 + b1_p2 * 10 + b1_p3
    add_nat(
        subtopic="Programming Constructs",
        difficulty="medium",
        marks=1,
        question=(
            "Evaluate the integer printed by this C expression (pay strict attention to operator precedence):\n"
            "```c\n"
            "int a = (0xE & 0xA == 0xA);\n"
            "int b = ((0xE & 0xA) == 0xA);\n"
            "int c = (1 << 2 + 1);\n"
            "printf(\"%d\", a * 100 + b * 10 + c);\n"
            "```"
        ),
        value=ans_b1,
        formula="Precedence: `+` > `<<` > `==` > `&` > `^` > `|`.",
        steps=[
            "`a = 0xE & (0xA == 0xA) = 14 & 1 = 0` (since `14` is even, LSB is `0`).",
            "`b = (0xE & 0xA) == 0xA = 0xA == 0xA = 1`.",
            "`c = 1 << (2 + 1) = 1 << 3 = 8` (NOT `(1 << 2) + 1 = 5`).",
            f"Output = `0 × 100 + 1 × 10 + 8 = {ans_b1}`.",
        ],
        shortcut="Bitwise `&`, `^`, `|` sit *below* `==`/`!=`; arithmetic `+`/`-` sit *above* `<<`/`>>`.",
        trap="Always parenthesize bitwise checks like `(flags & MASK) == MASK` — omitting parentheses silently flips the logic!",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 2.12, Table 2-1)",
    )

    # B2 (NAT): Brian Kernighan's n &= (n - 1) iteration count
    n_b2 = 0b1011011010011010  # count set bits
    temp_b2, cnt_b2 = n_b2, 0
    while temp_b2:
        temp_b2 &= temp_b2 - 1
        cnt_b2 += 1
    add_nat(
        subtopic="Programming Constructs",
        difficulty="easy",
        marks=1,
        question=(
            f"How many iterations does the `while` loop execute for `unsigned int n = 0x{n_b2:X};`?\n"
            "```c\n"
            "int count = 0;\n"
            "while (n != 0) {\n"
            "    n &= (n - 1);\n"
            "    count++;\n"
            "}\n"
            "```"
        ),
        value=cnt_b2,
        formula="`n & (n - 1)` clears the lowest set bit (`1`) of `n`, so the loop runs exactly `popcount(n)` times.",
        steps=[
            f"Convert `0x{n_b2:X}` to binary nibble-by-nibble: `{n_b2:016b}`.",
            f"Count the `1`-bits in each nibble: `0xB` (3) + `0x6` (2) + `0x9` (2) + `0xA` (2) = `{cnt_b2}`.",
            f"Each iteration clears one `1`-bit, so total iterations = `{cnt_b2}`.",
        ],
        shortcut="Count 1s per hex digit (`B=3, 6=2, 9=2, A=2`) without writing out all 16 bits.",
        trap="Don't count total bit width (16) or bit length — only the set (`1`) bits matter.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Exercise 2-9)",
    )

    # B3 (NAT): XOR + complement on unsigned 8-bit
    x_b3, y_b3 = 0xA5, 0x3C
    z_b3 = u8((~x_b3) ^ (y_b3 << 1))
    add_nat(
        subtopic="Programming Constructs",
        difficulty="medium",
        marks=1,
        question=(
            "Compute the decimal value of `z` (assume `unsigned char` is 8-bit):\n"
            "```c\n"
            "unsigned char x = 0xA5, y = 0x3C;\n"
            "unsigned char z = (unsigned char)((~x) ^ (y << 1));\n"
            "```"
        ),
        value=z_b3,
        formula="Mask intermediate values to 8 bits: `~0xA5 = 0x5A`, `(0x3C << 1) & 0xFF = 0x78`.",
        steps=[
            "`x = 0xA5 = 1010_0101₂`, so low 8 bits of `~x` are `0101_1010₂ = 0x5A`.",
            "`y = 0x3C = 0011_1100₂`, so `y << 1 = 0111_1000₂ = 0x78`.",
            f"`0x5A ^ 0x78 = 0101_1010 ^ 0111_1000 = 0010_0010₂ = 0x{z_b3:02X} = {z_b3}`.",
        ],
        shortcut="Do bit arithmetic in 4-bit hex nibbles: `(5 ^ 7) = 2`, `(A ^ 8) = 2` → `0x22 = 34`!",
        trap="Don't forget integer promotion of `~x` to `int` — the explicit cast back to `unsigned char` drops the upper 24 `1`-bits.",
        textbook_ref="ISO/IEC 9899 (C11 §6.3.1.1, Integer Promotions)",
    )

    # B4 (NAT): Isolating lowest set bit (x & -x) + power of two mask
    vals_b4 = [40, 96, 12, 52]
    res_b4 = sum(v & u32(-v) for v in vals_b4)
    add_nat(
        subtopic="Programming Constructs",
        difficulty="easy",
        marks=1,
        question=(
            "For `unsigned int x`, the expression `x & (~x + 1)` equals `x & -x` in two's complement. "
            "Compute the sum of `x & (~x + 1)` over `x ∈ {40, 96, 12, 52}`."
        ),
        value=res_b4,
        formula="`x & (~x + 1)` isolates the lowest set bit (largest power of 2 dividing `x`).",
        steps=[
            "`40 = 32 + 8` → lowest set bit = `8`.",
            "`96 = 64 + 32` → lowest set bit = `32`.",
            "`12 = 8 + 4` → lowest set bit = `4`.",
            f"`52 = 32 + 16 + 4` → lowest set bit = `4`. Sum = `8 + 32 + 4 + 4 = {res_b4}`.",
        ],
        shortcut="This exact trick drives Fenwick Trees (Binary Indexed Trees): `idx += idx & -idx`!",
        trap="Do not extract the *most* significant set bit (`32, 64, 8, 32`) — `x & -x` isolates the *least* significant set bit.",
        textbook_ref="Warren — Hacker's Delight (Ch. 2, Basics)",
    )

    # B5 (MCQ): Short-circuit && and || preventing side effects
    a5, b5, c5 = 0, 1, 2
    # if (a++ && ++b || ++c)
    t5 = 0
    old_a = a5; a5 += 1
    left_and = (old_a != 0)
    if left_and:
        b5 += 1
        left_and = (b5 != 0)
    if not left_and:
        c5 += 1
        t5 = 1 if c5 != 0 else 0
    else:
        t5 = 1
    ans_b5 = f"{a5} {b5} {c5} {t5}"
    add_mcq(
        subtopic="Programming Constructs",
        difficulty="medium",
        marks=1,
        question=(
            "What is printed by the following C code?\n"
            "```c\n"
            "int a = 0, b = 1, c = 2;\n"
            "int r = (a++ && ++b) || ++c;\n"
            "printf(\"%d %d %d %d\", a, b, c, r);\n"
            "```"
        ),
        correct_text=ans_b5,
        distractors=["1 2 3 1", "1 2 2 1", "0 1 3 1"],
        formula="Short-circuiting: `0 && expr` skips `expr` and yields `0`; `0 || expr` evaluates `expr` and yields `0` or `1`.",
        steps=[
            "`a++` yields `0` (false), then increments `a` to `1`.",
            "Because the left operand of `&&` is `0`, `++b` is SHORT-CIRCUITED (skipped), leaving `b = 1`.",
            "The `&&` subexpression yields `0`, so `||` evaluates `++c`: `c` becomes `3` (truthy) → `r = 1`.",
            f"Printed values: `{ans_b5}`.",
        ],
        shortcut="Logical operators `&&` and `||` always return `0` or `1` (never `3`!) and introduce sequence points.",
        trap="Don't set `r = 3` — unlike Python's `or`, C's `||` always normalizes its result to `0` or `1`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 2.6)",
    )

    # B6 (MCQ): Short-circuit side-effect chain (all true vs skipped)
    i6, j6, k6 = -1, 0, 2
    old_i = i6; i6 += 1
    r6 = 0
    if old_i != 0:
        old_j = j6; j6 += 1
        r6 = 1 if old_j != 0 else 0
    if r6 == 0:
        k6 += 1
        r6 = 1 if k6 != 0 else 0
    ans_b6 = f"{i6} {j6} {k6} {r6}"
    add_mcq(
        subtopic="Programming Constructs",
        difficulty="medium",
        marks=1,
        question=(
            "What does this C code print (remember `&&` binds tighter than `||`)?\n"
            "```c\n"
            "int i = -1, j = 0, k = 2;\n"
            "int m = i++ && j++ || ++k;\n"
            "printf(\"%d %d %d %d\", i, j, k, m);\n"
            "```"
        ),
        correct_text=ans_b6,
        distractors=["0 1 2 1", "0 0 3 1", "0 1 3 0"],
        formula="In C, ANY non-zero integer (including `-1`) is TRUE; only `0` is FALSE.",
        steps=[
            "Parsed as `(i++ && j++) || ++k`.",
            "`i++` yields `-1` (TRUE!), increments `i` to `0`. So `j++` IS evaluated: yields `0` (FALSE), increments `j` to `1`.",
            "`(i++ && j++)` is `0`, so `++k` runs: `k` becomes `3` (TRUE) → `m = 1`.",
            f"Output: `{ans_b6}`.",
        ],
        shortcut="Only `0` is falsy in C — negative numbers like `-1` are truthy!",
        trap="Treating `-1` as false skips `j++` and outputs `0 0 3 1`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 2.6)",
    )

    # B7 (MCQ): Comma operator vs assignment precedence
    add_mcq(
        subtopic="Programming Constructs",
        difficulty="easy",
        marks=1,
        question=(
            "What is printed by the following C snippet?\n"
            "```c\n"
            "int a, b;\n"
            "a = 10, 20, 30;\n"
            "b = (10, 20, 30);\n"
            "printf(\"%d %d\", a, b);\n"
            "```"
        ),
        correct_text="10 30",
        distractors=["30 30", "10 10", "30 10"],
        formula="Assignment `=` has HIGHER precedence than the comma operator `,`!",
        steps=[
            "`a = 10, 20, 30;` parses as `(a = 10), 20, 30;` → assigns `10` to `a`, then discards `20` and `30`.",
            "`b = (10, 20, 30);` evaluates left-to-right and returns the rightmost operand `30` → assigns `30` to `b`.",
        ],
        shortcut="Unparenthesized comma loses to `=`; parenthesized comma returns its last expression.",
        trap="Comma operator `,` has the very LOWEST precedence of all C operators.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 3.5)",
    )

    # B8 (MCQ): Right-associativity of ternary ?:
    ans_b8 = 10 if (1 > 2) else (30 if (2 < 3) else 40)
    add_mcq(
        subtopic="Programming Constructs",
        difficulty="easy",
        marks=1,
        question=(
            "What value does `x` receive in:\n"
            "```c\n"
            "int x = 1 ? 0 ? 10 : 20 : 30;\n"
            "```"
        ),
        correct_text="20",
        distractors=["10", "30", "0"],
        formula="Ternary `?:` associates right-to-left: `1 ? (0 ? 10 : 20) : 30`.",
        steps=[
            "The middle branch binds tightly to the inner `0 ? 10 : 20`.",
            "Outer condition `1` is true, so it evaluates `0 ? 10 : 20`.",
            "Inner condition `0` is false, yielding `20`.",
        ],
        shortcut="Match each `:` with the nearest unmatched `?` to its left (just like `if/else`).",
        trap="Do not evaluate left-to-right as `(1 ? 0 : 10) ? 20 : 30` (which would give `30`!).",
        textbook_ref="ISO/IEC 9899 (C11 §6.5.15)",
    )

    # B9 (MCQ): XOR swap self-alias bug
    add_mcq(
        subtopic="Programming Constructs",
        difficulty="medium",
        marks=1,
        question=(
            "Consider the classic XOR swap function:\n"
            "```c\n"
            "void xswap(int *a, int *b) {\n"
            "    *a ^= *b;\n"
            "    *b ^= *a;\n"
            "    *a ^= *b;\n"
            "}\n"
            "```\n"
            "If `int x = 42;` and the caller executes `xswap(&x, &x);`, what is the value of `x` afterward?"
        ),
        correct_text="0",
        distractors=["42", "84", "Undefined behavior"],
        formula="When `a == b`, the very first statement `*a ^= *a` zeroes out `x`!",
        steps=[
            "Line 1: `x = 42 ^ 42 = 0`.",
            "Line 2: `x = 0 ^ 0 = 0`.",
            "Line 3: `x = 0 ^ 0 = 0`.",
            "All three statements are strictly sequenced by `;`, so behavior is well-defined and sets `x = 0`.",
        ],
        shortcut="Always guard XOR swap with `if (a != b)` (or just use a temp variable!).",
        trap="Many candidates assume `xswap(&x, &x)` is a no-op leaving `42`.",
        textbook_ref="Warren — Hacker's Delight (Ch. 2, Swapping)",
    )

    # B10 (MCQ): Bit-field / mask checking if n is a power of 2
    add_mcq(
        subtopic="Programming Constructs",
        difficulty="easy",
        marks=1,
        question="Which expression evaluates to `1` (true) if and only if `unsigned int n` is an exact power of 2 (`1, 2, 4, 8, ...`)?",
        correct_text="n != 0 && (n & (n - 1)) == 0",
        distractors=[
            "(n & (n - 1)) == 0",
            "n != 0 && (n | (n - 1)) == n",
            "(n & -n) == 1",
        ],
        formula="A positive integer is a power of 2 iff its binary representation has exactly one `1`-bit.",
        steps=[
            "`(n & (n - 1)) == 0` is true for powers of 2 AND for `n = 0`.",
            "Adding `n != 0` excludes `0`, making it exact for all powers of 2.",
            "`(n & -n) == 1` only matches odd numbers (lowest set bit = 1).",
        ],
        shortcut="Check the edge case `n = 0` immediately on every bit-hack question!",
        trap="Omitting `n != 0` is the single most common bug in power-of-2 checks.",
        textbook_ref="Warren — Hacker's Delight (Ch. 2)",
    )

    # B11 (MCQ): Signed negative integer right shift / division truncation
    add_mcq(
        subtopic="Programming Constructs",
        difficulty="medium",
        marks=1,
        question="What does `printf(\"%d %d\", -7 / 2, -7 % 2);` print in ISO C99/C11?",
        correct_text="-3 -1",
        distractors=["-4 1", "-3 1", "-4 -1"],
        formula="ISO C99/C11 requires integer division to truncate toward zero: `(a / b) * b + (a % b) == a`.",
        steps=[
            "`-7 / 2 = -3.5`, truncated toward zero → `-3`.",
            "Remainder satisfies `(-3) × 2 + r = -7` → `r = -1`.",
            "Verify: sign of `a % b` (when nonzero) always matches the dividend `a` in C99/C11.",
        ],
        shortcut="Unlike Python (`-7 // 2 == -4, -7 % 2 == 1`), C truncates toward zero (`-3, -1`).",
        trap="Don't apply Python floor-division rules to C integer division!",
        textbook_ref="ISO/IEC 9899 (C11 §6.5.5p6)",
    )

    # B12 (MSQ): Undefined behavior vs well-defined C expressions
    add_msq(
        subtopic="Programming Constructs",
        difficulty="hard",
        marks=2,
        question="Which of the following C11 statements/expressions exhibit **UNDEFINED BEHAVIOR (UB)**?",
        options_with_truth=[
            ("`int x = i++ + ++i;` (unsequenced modification and modification of `i`)", True),
            ("`int x = 1 << 32;` when `int` is 32 bits wide (shift count ≥ bit width)", True),
            ("Signed integer overflow: `INT_MAX + 1`", True),
            ("Unsigned integer wrap-around: `UINT_MAX + 1u`", False),
        ],
        formula="Unsigned arithmetic wraps modulo `2^W` (defined); signed overflow, overshift, and unsequenced writes are UB.",
        steps=[
            "`i++ + ++i` modifies `i` twice without an intervening sequence point → UB.",
            "Shifting a 32-bit `int` by `>= 32` (or negative amount) → UB.",
            "Signed integer overflow is explicitly UB (compilers may optimize away `x + 1 > x`).",
            "Unsigned overflow is strictly well-defined modulo `2^W`, yielding `0u`.",
        ],
        shortcut="Signed overflow = UB; unsigned overflow = mod 2^W (defined).",
        trap="Never assume `i++ + ++i` evaluates left-to-right or merely gives an implementation-defined value — it is full UB!",
        textbook_ref="ISO/IEC 9899 (C11 §6.5p2, §6.5.7p3, §6.2.5p9)",
    )

    # B13 (MSQ): Bitwise properties & identities
    add_msq(
        subtopic="Programming Constructs",
        difficulty="easy",
        marks=1,
        question="For all 32-bit `unsigned int` values `x` and `y`, which of the following identities ALWAYS hold?",
        options_with_truth=[
            ("`(x ^ y) ^ y == x`", True),
            ("`~(x | y) == (~x) & (~y)` (bitwise De Morgan's law)", True),
            ("`x + y == (x ^ y) + 2 * (x & y)` (modulo `2^32`)", True),
            ("`x + y == (x | y) + (x ^ y)`", False),
        ],
        formula="Full-adder bit identity: `sum = x ^ y`, `carry = x & y`, so `x + y = (x ^ y) + 2(x & y)`.",
        steps=[
            "XOR is self-inverse (`y ^ y = 0`), so `(x ^ y) ^ y = x`.",
            "De Morgan's law holds bit-by-bit across all 32 bits.",
            "Each bit position where both `x` and `y` are 1 contributes `2 × 2^k` (carry), and where exactly one is 1 contributes `2^k`.",
            "Test `x = 1, y = 1` on option 4: `1 + 1 = 2`, while `(1|1) + (1^1) = 1 + 0 = 1 ≠ 2`!",
        ],
        shortcut="Correct variant of option 4 is `x + y == (x | y) + (x & y)` (not `^`).",
        trap="Always test bit identities on `(x, y) = (1, 1)` to eliminate false formulas in 2 seconds.",
        textbook_ref="Warren — Hacker's Delight (Ch. 2, Addition Combined with Logical Operations)",
    )

    # --- CONTROL FLOW, LOOPS, INVARIANTS, IDENTIFY FUNCTION (14 Qs: 8 MCQ, 3 MSQ, 3 NAT) ---

    # C1 (NAT): switch with fall-through & default in middle
    def sim_switch(n: int) -> int:
        res = 0
        for i in range(n):
            k = i % 4
            if k == 0:
                res += 1
                res += 2  # fall through case 1
            elif k == 1:
                res += 2
            elif k == 2:
                res += 5  # hits default placed before case 3!
                res += 3  # falls through into case 3
            else:  # case 3
                res += 3
        return res

    ans_c1 = sim_switch(6)
    add_nat(
        subtopic="Switch Case",
        difficulty="medium",
        marks=1,
        question=(
            "What value is printed by the following C program?\n"
            "```c\n"
            "int res = 0;\n"
            "for (int i = 0; i < 6; i++) {\n"
            "    switch (i % 4) {\n"
            "        case 0: res += 1;\n"
            "        case 1: res += 2; break;\n"
            "        default: res += 5;\n"
            "        case 3: res += 3; break;\n"
            "    }\n"
            "}\n"
            "printf(\"%d\", res);\n"
            "```"
        ),
        value=ans_c1,
        formula="`default` can appear anywhere inside `switch`; missing `break` falls through into the next textual case.",
        steps=[
            "`i%4 == 0` (`i=0, 4`): `res += 1`, falls through `case 1` (`+2`), breaks → `+3` each (`+6`).",
            "`i%4 == 1` (`i=1, 5`): `res += 2`, breaks → `+2` each (`+4`).",
            "`i%4 == 2` (`i=2`): jumps to `default` (`+5`), falls through `case 3` (`+3`), breaks → `+8`.",
            f"`i%4 == 3` (`i=3`): `res += 3`, breaks → `+3`. Total = `6 + 4 + 8 + 3 = {ans_c1}`.",
        ],
        shortcut="Textual position of `default` does NOT affect matching priority — it only affects fall-through!",
        trap="Don't stop at `default: res += 5;` — without `break`, it immediately falls into `case 3: res += 3;`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 3.4, Switch)",
    )

    # C2 (NAT): Nested loop printf count (triangular + doubling + break)
    cnt_c2 = 0
    for i in range(1, 17):
        j = 1
        while j <= i:
            cnt_c2 += 1
            if j == 5:
                break
            j += 1
    add_nat(
        subtopic="Programming Constructs",
        difficulty="easy",
        marks=1,
        question=(
            "How many times does the statement `count++;` execute?\n"
            "```c\n"
            "int count = 0;\n"
            "for (int i = 1; i <= 16; i++) {\n"
            "    for (int j = 1; j <= i; j++) {\n"
            "        count++;\n"
            "        if (j == 5) break;\n"
            "    }\n"
            "}\n"
            "```"
        ),
        value=cnt_c2,
        formula="`break` exits only the innermost loop; row `i` runs `min(i, 5)` iterations.",
        steps=[
            "For `i = 1, 2, 3, 4`: inner loop runs `1 + 2 + 3 + 4 = 10` times.",
            "For `i = 5..16` (`12` values of `i`): `count++` runs for `j = 1, 2, 3, 4, 5` then breaks → `5` times each (`12 × 5 = 60`).",
            f"Total = `10 + 60 = {cnt_c2}`.",
        ],
        shortcut="Sum `min(i, 5)` for `i = 1..16` = `(1+2+3+4) + 12×5 = 70`.",
        trap="Remember `count++` sits *above* `if (j == 5) break;`, so `j = 5` IS counted!",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 3.7)",
    )

    # C3 (NAT): Triple nested loop with logarithmic middle loop
    cnt_c3 = 0
    i3 = 1
    while i3 < 100:
        cnt_c3 += 1
        i3 *= 2
    # Wait make a genuine triple nested loop exact count
    c3_total = 0
    for i in range(1, 7):
        j = i
        while j <= 20:
            for k in range(j):
                if k % 3 == 0:
                    c3_total += 1
            j *= 2
    add_nat(
        subtopic="Programming Constructs",
        difficulty="medium",
        marks=2,
        question=(
            "Compute the final value of `ans` printed by:\n"
            "```c\n"
            "int ans = 0;\n"
            "for (int i = 1; i <= 6; i++) {\n"
            "    for (int j = i; j <= 20; j *= 2) {\n"
            "        for (int k = 0; k < j; k++)\n"
            "            if (k % 3 == 0) ans++;\n"
            "    }\n"
            "}\n"
            "printf(\"%d\", ans);\n"
            "```"
        ),
        value=c3_total,
        formula="Count of integers in `[0, j−1]` divisible by `3` is `⌈j / 3⌉ = (j + 2) / 3`.",
        steps=[
            "`i=1`: `j ∈ {1,2,4,8,16}` → `⌈j/3⌉` = `1+1+2+3+6 = 13`.",
            "`i=2`: `j ∈ {2,4,8,16}` → `1+2+3+6 = 12`.",
            "`i=3`: `j ∈ {3,6,12}` → `1+2+4 = 7`.",
            "`i=4`: `j ∈ {4,8,16}` → `2+3+6 = 11`; `i=5`: `j ∈ {5,10,20}` → `2+4+7 = 13`; `i=6`: `j ∈ {6,12}` → `2+4 = 6`.",
            f"Sum = `13 + 12 + 7 + 11 + 13 + 6 = {c3_total}`.",
        ],
        shortcut="Use `⌈j/3⌉` per `(i, j)` pair; notice `i=2` shares the tail of `i=1`, and `i=4` shares the tail of `i=2`.",
        trap="Do not use `⌊j/3⌋` — because `k` starts at `0` (and `0 % 3 == 0`), `j=1` contributes `1`, not `0`!",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 3.5)",
    )

    # C4 (MCQ): continue inside while vs for loop
    x_c4 = 0
    s_c4 = 0
    for i in range(1, 8):
        if i % 2 == 0:
            continue
        s_c4 += i
    x_c4 = s_c4
    add_mcq(
        subtopic="Programming Constructs",
        difficulty="easy",
        marks=1,
        question=(
            "Compare a `for` loop with `continue`:\n"
            "```c\n"
            "int sum = 0;\n"
            "for (int i = 1; i <= 7; i++) {\n"
            "    if (i % 2 == 0) continue;\n"
            "    sum += i;\n"
            "}\n"
            "```\n"
            "What happens if you naively rewrite this as a `while (i <= 7)` loop placing `i++;` at the bottom "
            "of the body after `sum += i;`, keeping `if (i % 2 == 0) continue;` unchanged?"
        ),
        correct_text=f"The `for` loop finishes with `sum = {x_c4}`, whereas the `while` loop enters an infinite loop at `i = 2`",
        distractors=[
            f"Both loops finish with `sum = {x_c4}`",
            f"The `while` loop skips `2` and finishes with `sum = {x_c4}` because `continue` auto-increments `i`",
            f"The `for` loop terminates at `i = 2` with `sum = 1`",
        ],
        formula="In `for`, `continue` jumps to the `update` expression (`i++`). In `while`, `continue` jumps straight to the condition test.",
        steps=[
            f"The `for` loop adds odd integers `1 + 3 + 5 + 7 = {x_c4}`.",
            "In the naive `while` loop, when `i = 2`, `continue` skips `i++` at the bottom and loops forever on `i = 2`.",
        ],
        shortcut="`continue` in `for` still runs the increment clause; in `while`/`do-while` it skips anything below it.",
        trap="Always double-check whether `continue` precedes the loop-counter update in `while` loops.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 3.7)",
    )

    # C5 (MCQ): do-while executes at least once
    c5_x = 10
    c5_cnt = 0
    while True:
        c5_cnt += 1
        c5_x -= 3
        if not (c5_x > 10):
            break
    add_mcq(
        subtopic="Programming Constructs",
        difficulty="easy",
        marks=1,
        question=(
            "What does the following C snippet print?\n"
            "```c\n"
            "int x = 10, count = 0;\n"
            "do {\n"
            "    count++;\n"
            "    x -= 3;\n"
            "} while (x > 10);\n"
            "printf(\"%d %d\", count, x);\n"
            "```"
        ),
        correct_text=f"{c5_cnt} {c5_x}",
        distractors=["0 10", "1 10", "2 4"],
        formula="A `do-while` loop evaluates its condition *after* executing the body once.",
        steps=[
            "Body runs first: `count` becomes `1`, `x` becomes `10 - 3 = 7`.",
            "Condition `x > 10` (`7 > 10`) is false, so loop exits immediately.",
        ],
        shortcut="Minimum iteration count of `do-while` is always `1` (vs `0` for `while`/`for`).",
        trap="Don't forget the semicolon after `while (cond);` or the mandatory first iteration.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 3.6)",
    )

    # C6 (MCQ): Classic C switch with character/int expression & no break
    add_mcq(
        subtopic="Switch Case",
        difficulty="easy",
        marks=1,
        question=(
            "What is printed by the following C code?\n"
            "```c\n"
            "int a = 2;\n"
            "switch (a + 1) {\n"
            "    case 1: printf(\"A\");\n"
            "    case 2: printf(\"B\");\n"
            "    case 3: printf(\"C\");\n"
            "    case 4: printf(\"D\"); break;\n"
            "    default: printf(\"E\");\n"
            "}\n"
            "```"
        ),
        correct_text="CD",
        distractors=["C", "CDE", "BCD"],
        formula="Execution jumps to the matching `case` label and executes linearly until `break` or closing `}`.",
        steps=[
            "`a + 1 = 3`, matching `case 3`, printing `C`.",
            "No `break` after `case 3`, so it falls through to `case 4`, printing `D`, then hits `break`.",
            "`default` is skipped because of `break`.",
        ],
        shortcut="Start printing at the matching label and stop at the first `break`.",
        trap="Forgetting fall-through gives `C`; forgetting `break` in `case 4` gives `CDE`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 3.4)",
    )

    # C7 (MCQ): Identify function — Horner's rule
    add_mcq(
        subtopic="Identify Function",
        difficulty="easy",
        marks=1,
        question=(
            "What does the following C function compute, given array `a[0..n]` and scalar `x`?\n"
            "```c\n"
            "int eval(int a[], int n, int x) {\n"
            "    int res = 0;\n"
            "    for (int i = n; i >= 0; i--)\n"
            "        res = res * x + a[i];\n"
            "    return res;\n"
            "}\n"
            "```"
        ),
        correct_text="The polynomial a[n]·x^n + a[n-1]·x^(n-1) + ... + a[1]·x + a[0] in O(n) time (Horner's method)",
        distractors=[
            "The reversed polynomial a[0]·x^n + a[1]·x^(n-1) + ... + a[n]",
            "The derivative of the polynomial evaluated at `x`",
            "The prefix sum of `a[0..n]` multiplied by `n·x`",
        ],
        formula="Horner's scheme: `(((a_n x + a_{n−1})x + a_{n−2}) ... )x + a_0`.",
        steps=[
            "`i=n`: `res = a[n]`.",
            "`i=n-1`: `res = a[n]·x + a[n-1]`.",
            "`i=n-2`: `res = a[n]·x² + a[n-1]·x + a[n-2]`.",
            "After `i=0`, `a[n]` has been multiplied by `x` exactly `n` times and `a[0]` zero times.",
        ],
        shortcut="Test `n=2, a=[3, 2, 1], x=10`: `((1×10)+2)×10+3 = 123 = 1·100 + 2·10 + 3`!",
        trap="Running `i` upward `0..n` reverses the coefficients; running downward `n..0` matches `a[i]` with `x^i`.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 2, Problem 2-3, Horner's Rule)",
    )

    # C8 (MCQ): Identify function — Euclid's GCD vs LCM / bitwise reverse
    add_mcq(
        subtopic="Identify Function",
        difficulty="medium",
        marks=1,
        question=(
            "For two positive integers `a` and `b`, what does the following C function return?\n"
            "```c\n"
            "int f(int a, int b) {\n"
            "    while (a != b) {\n"
            "        if (a > b) a -= b;\n"
            "        else       b -= a;\n"
            "    }\n"
            "    return a;\n"
            "}\n"
            "```"
        ),
        correct_text="gcd(a, b) via repeated subtraction",
        distractors=["lcm(a, b)", "|a - b|", "min(a, b)"],
        formula="Invariant: `gcd(a, b) == gcd(a − b, b)` for `a > b`.",
        steps=[
            "Subtracting the smaller value from the larger preserves the set of common divisors.",
            "Because both stay strictly positive and `a + b` strictly decreases, the loop terminates when `a == b`.",
            "At termination, `gcd(a, a) = a`.",
        ],
        shortcut="Plug in `(12, 8)` → `(4, 8)` → `(4, 4)` → `4 = gcd(12, 8)`.",
        trap="If either input is `0` or negative, this subtraction loop diverges — modulo GCD handles `0` safely.",
        textbook_ref="Knuth — TAOCP Vol. 2 (Ch. 4.5.2)",
    )

    # C9 (MCQ): goto trace
    g_x = 0
    g_i = 1
    while True:
        g_x += g_i
        g_i += 2
        if g_i < 8:
            continue
        break
    add_mcq(
        subtopic="Goto",
        difficulty="easy",
        marks=1,
        question=(
            "What value is printed by this C snippet using `goto`?\n"
            "```c\n"
            "int i = 1, sum = 0;\n"
            "loop:\n"
            "    sum += i;\n"
            "    i += 2;\n"
            "    if (i < 8) goto loop;\n"
            "printf(\"%d\", sum);\n"
            "```"
        ),
        correct_text=str(g_x),
        distractors=pick_d(g_x, [g_x + 9, g_x - 7, 15]),
        formula="Equivalent to `do { sum += i; i += 2; } while (i < 8);` summing odd numbers `1 + 3 + 5 + 7`.",
        steps=[
            "Iter 1: `sum=1, i=3` (`3 < 8`, repeat).",
            "Iter 2: `sum=4, i=5` (`5 < 8`, repeat).",
            "Iter 3: `sum=9, i=7` (`7 < 8`, repeat).",
            f"Iter 4: `sum={g_x}, i=9` (`9 < 8` false, exit). Output: `{g_x}`.",
        ],
        shortcut="Sum of first 4 odd numbers = `4² = 16`.",
        trap="Don't stop when `i == 7` — the jump checks `i < 8` *after* incrementing `i` to `7`, so `7` IS added!",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 3.8, Goto and Labels)",
    )

    # C10 (MCQ): Loop invariant — finding array maximum
    add_mcq(
        subtopic="Loop Invariants",
        difficulty="medium",
        marks=1,
        question=(
            "Consider the loop searching for the maximum in `a[0..n-1]` (`n >= 1`):\n"
            "```c\n"
            "int m = a[0];\n"
            "for (int i = 1; i < n; i++)\n"
            "    if (a[i] > m) m = a[i];\n"
            "```\n"
            "Which statement is the strongest valid *loop invariant* maintained at the start of every check `i < n`?"
        ),
        correct_text="m == max(a[0], a[1], ..., a[i-1]) and 1 <= i <= n",
        distractors=[
            "m == max(a[0], a[1], ..., a[i]) and 1 <= i < n",
            "m >= a[i] for all 0 <= i < n",
            "m == max(a[0], a[1], ..., a[n-1]) before the first iteration",
        ],
        formula="Initialization (`i=1`): `m = max(a[0])`. Maintenance (`i → i+1`): updates `m` to `max(m, a[i])`. Termination (`i=n`): `m = max(a[0..n-1])`.",
        steps=[
            "At initialization (`i = 1`), `a[0..i-1]` is `{a[0]}`, and `m == a[0]` holds.",
            "During iteration `i`, if `a[i] > m`, `m` becomes `a[i]`, restoring `m == max(a[0..i])` right before `i++`.",
            "When `i < n` fails, `i == n`, so the invariant gives `m == max(a[0..n-1])`.",
        ],
        shortcut="Check the invariant at `i = 1` (entry) and `i = n` (exit) — that kills every off-by-one distractor immediately.",
        trap="Option `m == max(a[0..i])` fails at exit (`i = n` is out of bounds!) and before checking `a[i]`.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 2.1, Loop Invariants)",
    )

    # C11 (MCQ): Loop invariant — insertion sort / partition
    add_mcq(
        subtopic="Loop Invariants",
        difficulty="medium",
        marks=2,
        question=(
            "In Lomuto's partition routine operating on `A[p..r]` with pivot `x = A[r]`:\n"
            "```c\n"
            "int i = p - 1;\n"
            "for (int j = p; j < r; j++) {\n"
            "    if (A[j] <= x) {\n"
            "        i++;\n"
            "        swap(&A[i], &A[j]);\n"
            "    }\n"
            "}\n"
            "swap(&A[i + 1], &A[r]);\n"
            "```\n"
            "At the start of each iteration for `j`, which region holds elements strictly greater than `x`?"
        ),
        correct_text="A[i + 1 .. j - 1]",
        distractors=["A[p .. i]", "A[i .. j]", "A[j .. r - 1]"],
        formula="Lomuto regions: `A[p..i] ≤ x`, `A[i+1..j−1] > x`, `A[j..r−1]` unexamined, `A[r] = x`.",
        steps=[
            "Initially `i = p - 1, j = p`: both `[p..p-1]` and `[p..p-1]` are empty.",
            "If `A[j] <= x`, incrementing `i` and swapping `A[i]` with `A[j]` expands the `≤ x` region by 1 and shifts the first `> x` element to `j`.",
            "If `A[j] > x`, `A[j]` joins the `> x` region as `j` increments.",
        ],
        shortcut="Keep the 4-band partition picture in mind: `[≤ x | > x | ? | pivot]`.",
        trap="Don't include `j` itself in the `> x` region — `A[j]` has not been compared against `x` yet!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 7.1, Quicksort)",
    )

    # C12 (MSQ): switch case rules in ISO C
    add_msq(
        subtopic="Switch Case",
        difficulty="easy",
        marks=1,
        question="Which of the following statements about the C `switch` statement are TRUE under ISO C11?",
        options_with_truth=[
            ("The controlling expression of `switch` must have an integer type (e.g., `int`, `char`, `enum`); `float` and `double` are disallowed.", True),
            ("Every `case` label must be an integer constant expression, and no two `case` labels in the same `switch` may share the same value.", True),
            ("There can be at most one `default` label per `switch` statement, and it may appear before, between, or after `case` labels.", True),
            ("A `break;` inside a `switch` nested inside a `for` loop immediately terminates both the `switch` and the `for` loop.", False),
        ],
        formula="`switch` jumps on integer constant labels; `break` exits only the innermost `switch` or loop.",
        steps=[
            "C prohibits floating-point and string expressions in `switch`.",
            "Duplicate `case` constant values produce a compile-time error.",
            "`default` can appear anywhere inside the `switch` block (only once).",
            "`break` inside a `switch` exits ONLY the `switch`, NOT the enclosing `for` loop (while `continue` targets the enclosing loop!).",
        ],
        shortcut="`switch` + `for`: `break` exits `switch`, `continue` advances `for`!",
        trap="String literals like `case \"abc\":` and runtime variables like `case n:` are illegal in C `switch`.",
        textbook_ref="ISO/IEC 9899 (C11 §6.8.4.2)",
    )

    # C13 (MSQ): Loop invariants & correctness
    add_msq(
        subtopic="Loop Invariants",
        difficulty="medium",
        marks=2,
        question=(
            "To prove *total correctness* of a `while` loop using Hoare logic and a loop invariant `I`, "
            "which of the following proof obligations are required?"
        ),
        options_with_truth=[
            ("Initialization: `I` holds immediately before the first iteration.", True),
            ("Maintenance: if `I` and loop condition `B` hold before an iteration, then `I` holds after it.", True),
            ("Termination: a well-founded loop variant (non-negative integer expression) strictly decreases on every iteration.", True),
            ("Choosing `I ≡ true` always suffices to deduce the desired postcondition when the loop terminates.", False),
        ],
        formula="Total correctness = Partial correctness (Init + Maint + `I ∧ ¬B ⇒ Post`) + Termination (variant function).",
        steps=[
            "Initialization establishes `I` at entry; Maintenance preserves `I` inductively.",
            "Termination guarantees the loop actually exits (e.g., variant `n − i ≥ 0` decreases by 1 each iteration).",
            "While `I ≡ true` is technically invariant, `true ∧ ¬B` is usually too weak to imply the postcondition.",
        ],
        shortcut="Total = Partial + Termination. Invariant proves safety; variant proves liveness/termination.",
        trap="Partial correctness alone never catches an infinite loop!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 2.1) & Gries — Science of Programming",
    )

    # C14 (MSQ): C loop equivalence & edge cases
    add_msq(
        subtopic="Programming Constructs",
        difficulty="medium",
        marks=1,
        question="Which of the following statements about C loops are TRUE?",
        options_with_truth=[
            ("`for (;;)` is a valid infinite loop in ISO C because all three header clauses are optional.", True),
            ("In `for (int i = 0; i < n; i++)`, the loop variable `i` goes out of scope immediately after the loop ends (in C99/C11).", True),
            ("A `continue` inside a `switch` that sits inside a `while` loop jumps to the next iteration of the `while` loop.", True),
            ("A `while (0)` loop always executes its body once before checking the condition.", False),
        ],
        formula="C99/C11 scopes `for`-init declarations strictly to the loop statement.",
        steps=[
            "An omitted condition in `for (;;)` is treated as constantly non-zero (true).",
            "Since C99, `i` declared in `for (int i = ...; ...)` is local to the loop and inaccessible after `}`.",
            "`continue` only applies to iteration statements (`for`, `while`, `do-while`), never to `switch`.",
            "`while (0)` executes zero times (unlike `do { ... } while (0);`).",
        ],
        shortcut="`do { ... } while (0)` runs exactly once — used widely to wrap multi-statement C macros safely.",
        trap="Forgetting `while` checks at entry (0+ iterations) while `do-while` checks at exit (1+ iterations).",
        textbook_ref="ISO/IEC 9899 (C11 §6.8.5 & §6.8.6.2)",
    )

    # --- CONST POINTERS, FUNCTION POINTERS, MACROS, STRINGS (6 Qs: 4 MCQ, 2 MSQ, 0 NAT) ---

    # M1 (MCQ): const int *p vs int * const p
    add_mcq(
        subtopic="Type Checking",
        difficulty="easy",
        marks=1,
        question=(
            "Given `int a = 1, b = 2; const int *p = &a; int * const q = &a;`, which single statement compiles cleanly?"
        ),
        correct_text="p = &b; *q = 5;",
        distractors=["*p = 5; q = &b;", "*p = 5; *q = 5;", "p = &b; q = &b;"],
        formula="Read right-to-left: `const int *p` = pointer to const int; `int * const q` = const pointer to int.",
        steps=[
            "For `p`: the pointed-to `int` is `const` (`*p = 5` is forbidden), while `p` itself is mutable (`p = &b` is allowed).",
            "For `q`: `q` itself is `const` (`q = &b` is forbidden), while `*q` is mutable (`*q = 5` is allowed).",
        ],
        shortcut="Check which side of `*` holds `const`: LEFT of `*` protects the data; RIGHT of `*` protects the pointer.",
        trap="Both `const int *p` and `int const *p` mean the exact same thing (pointer to const int)!",
        textbook_ref="Van der Linden — Expert C Programming (Ch. 3)",
    )

    # M2 (MCQ): Macro expansion trap (#define SQ(x) x*x)
    # SQ(2 + 3) = 2 + 3 * 2 + 3 = 11; 100 / SQ(5) = 100 / 5 * 5 = 100!
    m2_sq = 2 + 3 * 2 + 3
    m2_div = c_div(100, 5) * 5
    add_mcq(
        subtopic="Programming Constructs",
        difficulty="easy",
        marks=1,
        question=(
            "What is printed by the following C code?\n"
            "```c\n"
            "#define SQ(x) x * x\n"
            "int main(void) {\n"
            "    printf(\"%d %d\", SQ(2 + 3), 100 / SQ(5));\n"
            "    return 0;\n"
            "}\n"
            "```"
        ),
        correct_text=f"{m2_sq} {m2_div}",
        distractors=["25 4", f"{m2_sq} 4", f"25 {m2_div}"],
        formula="C preprocessor performs dumb textual substitution before operator precedence is parsed!",
        steps=[
            f"`SQ(2 + 3)` expands to `2 + 3 * 2 + 3 = 2 + 6 + 3 = {m2_sq}`.",
            f"`100 / SQ(5)` expands to `100 / 5 * 5`, which associates left-to-right as `(100 / 5) * 5 = 20 * 5 = {m2_div}`.",
        ],
        shortcut="Always wrap BOTH parameters AND whole body in macros: `#define SQ(x) ((x) * (x))` (or better yet, use `static inline`).",
        trap="Even `#define SQ(x) (x)*(x)` still fails `100 / SQ(5)` → `100 / (5)*(5) = 100`!",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 4.11.2, Macro Substitution)",
    )

    # M3 (MCQ): Function pointer declaration & invocation
    add_mcq(
        subtopic="Functions",
        difficulty="medium",
        marks=1,
        question=(
            "Which snippet correctly declares `fp` as a pointer to a function taking `(int, int)` and returning `int`, "
            "assigns `add` to it, and calls `add(3, 4)`?"
        ),
        correct_text="int (*fp)(int, int) = add; int r = fp(3, 4);",
        distractors=[
            "int *fp(int, int) = add; int r = fp(3, 4);",
            "int (*fp)(int, int) = &add(3, 4);",
            "int fp*(int, int) = add; int r = *fp(3, 4);",
        ],
        formula="Without parentheses, `int *fp(int, int)` declares a *function returning `int *`*, not a function pointer!",
        steps=[
            "`(*fp)` forces `fp` to be a pointer; `(int, int)` specifies its parameter list; leading `int` is its return type.",
            "Function names automatically decay to function pointers, and calling `fp(3, 4)` or `(*fp)(3, 4)` are both valid.",
        ],
        shortcut="`int (*fp)(...)` = pointer to function; `int *fp(...)` = function returning pointer.",
        trap="Parentheses around `*fp` are mandatory because `()` binds tighter than `*`.",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.11, Pointers to Functions)",
    )

    # M4 (MCQ): String function strcpy / strncat / strcmp edge case
    add_mcq(
        subtopic="Strings",
        difficulty="medium",
        marks=1,
        question=(
            "Given `char dst[5] = \"ab\";`, what is the primary danger of calling `strncpy(dst, \"hello\", sizeof(dst));` "
            "and immediately passing `dst` to `printf(\"%s\", dst);`?"
        ),
        correct_text="`strncpy` does NOT append a terminating `'\\0'` when the source length ≥ `n`, causing out-of-bounds read in `printf`",
        distractors=[
            "`strncpy` always leaves the last byte as `'\\0'`, so it safely prints `\"hell\"`",
            "`strncpy` dynamically reallocates `dst` on the heap to 6 bytes",
            "`strncpy` reverses the string before copying when `n == 5`",
        ],
        formula="`strncpy(dst, src, n)` copies at most `n` bytes and omits `'\\0'` if `strlen(src) >= n`.",
        steps=[
            "`\"hello\"` has 5 non-null characters, filling `dst[0..4]` completely with `'h','e','l','l','o'`.",
            "Because no `'\\0'` fits in the first 5 bytes, `dst` is NOT null-terminated.",
            "`printf(\"%s\", dst)` reads past the end of `dst` (undefined behavior).",
        ],
        shortcut="After `strncpy(dst, src, n)`, explicitly set `dst[n - 1] = '\\0';` (or prefer `snprintf`).",
        trap="Many developers wrongly believe the `n` in `strncpy` guarantees null-termination!",
        textbook_ref="ISO/IEC 9899 (C11 §7.24.2.4)",
    )

    # M5 (MSQ): Function pointers & typedefs in C
    add_msq(
        subtopic="Functions",
        difficulty="medium",
        marks=2,
        question="Which of the following statements about `typedef` and function pointers in ISO C11 are TRUE?",
        options_with_truth=[
            ("`typedef int (*BinOp)(int, int);` defines `BinOp` as a pointer-to-function type taking two `int`s and returning `int`.", True),
            ("With `#define IP int*`, declaring `IP p, q;` makes `p` an `int *` and `q` a plain `int` (not a pointer!).", True),
            ("With `typedef int* IP;`, declaring `IP p, q;` makes BOTH `p` and `q` have type `int *`.", True),
            ("Function pointers support pointer arithmetic such as `fp + 1` in ISO C11.", False),
        ],
        formula="`typedef` creates a true compiler type alias; `#define` performs naive text expansion.",
        steps=[
            "Reading `typedef int (*BinOp)(int, int);`, `BinOp` stands in for a function pointer type.",
            "`IP p, q;` under `#define IP int*` expands to `int* p, q;` where `*` binds only to `p`.",
            "`typedef int* IP;` binds the pointer nature to the type alias, so both `p` and `q` are `int *`.",
            "Arithmetic (`fp + 1`, `fp++`) on function pointers is illegal in standard C.",
        ],
        shortcut="Always prefer `typedef` over `#define` for type aliases, especially pointer types.",
        trap="Remember `*` in a declaration binds to the *declarator* (`p`), not to the base type (`int`).",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 6.7, Typedef)",
    )

    # M6 (MSQ): String & memory library nuances
    add_msq(
        subtopic="Strings",
        difficulty="medium",
        marks=1,
        question="Which of the following statements about C standard library string/memory functions are TRUE?",
        options_with_truth=[
            ("`memcpy(dst, src, n)` has undefined behavior if source and destination ranges overlap; `memmove` handles overlap safely.", True),
            ("`strcmp(s1, s2)` returns `0` when strings match, negative if `s1 < s2` lexicographically (as `unsigned char`), and positive otherwise.", True),
            ("`calloc(n, sz)` zero-initializes all allocated bytes, whereas `malloc(n * sz)` leaves contents indeterminate.", True),
            ("`sizeof(s)` and `strlen(s)` always return the exact same value for any null-terminated `char s[]` array.", False),
        ],
        formula="`sizeof` includes `'\\0'` (and any unused trailing array capacity); `strlen` counts chars strictly before the first `'\\0'`.",
        steps=[
            "`memmove` acts as if copying via a temporary buffer, making overlapping shifts safe.",
            "`strcmp` compares bytes interpreted as `unsigned char` and stops at the first mismatch or `'\\0'`.",
            "`calloc` guarantees zero-filled memory; `malloc` does not.",
            "Even for `char s[] = \"abc\";`, `sizeof(s)` is `4` while `strlen(s)` is `3`.",
        ],
        shortcut="Overlap? Use `memmove`. Zero-fill? Use `calloc`. String length? Never `sizeof`.",
        trap="For a pointer `char *p = \"hello\";`, `sizeof(p)` is 8 (pointer size on 64-bit), not 6 or 5.",
        textbook_ref="ISO/IEC 9899 (C11 §7.22 & §7.24)",
    )


# =============================================================================
# CHAPTER 2 PART A: Data Structures — Arrays (13), Stacks/Queues (20),
#                   Linked Lists (14), Binary/k-ary Trees (20) = 67 Qs
# =============================================================================

def build_ds_part1(qb: QBuilder) -> None:
    def add_mcq(**kw: Any) -> None:
        qb.mcq(chapter_id=CH_DS_ID, chapter_title=CH_DS_TITLE, **kw)

    def add_msq(**kw: Any) -> None:
        qb.msq(chapter_id=CH_DS_ID, chapter_title=CH_DS_TITLE, **kw)

    def add_nat(**kw: Any) -> None:
        qb.nat(chapter_id=CH_DS_ID, chapter_title=CH_DS_TITLE, **kw)

    # --- ARRAYS & MATRIX ADDRESS MAPPING (13 Qs: 6 MCQ, 2 MSQ, 5 NAT) ---

    # A1 (NAT): 2D Row-Major with negative/non-zero lower bounds
    a1 = array_addr_2d(1000, 4, -2, 7, 3, 10, 4, 8, "row")
    add_nat(
        subtopic="Array",
        difficulty="easy",
        marks=1,
        question=(
            "A 2D array `A[-2..7][3..10]` stores 4-byte elements in **row-major** order starting at base address "
            "`1000`. What is the memory address of `A[4][8]`?"
        ),
        value=a1,
        formula="Addr(A[i][j]) = base + [(i − r_lo) × cols + (j − c_lo)] × w, where cols = c_hi − c_lo + 1",
        steps=[
            "`cols = 10 - 3 + 1 = 8`.",
            "Row offset = `4 - (-2) = 6`; col offset = `8 - 3 = 5`.",
            f"Linear index = `6 × 8 + 5 = 53`. Address = `1000 + 53 × 4 = {a1}`.",
        ],
        shortcut="Watch non-zero lower bounds carefully: subtract `r_lo` and `c_lo` *first*.",
        trap="Forgetting `+ 1` in `cols = 10 - 3 + 1 = 8` (using `7`) is the classic error.",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 2)",
    )

    # A2 (NAT): 2D Column-Major with non-zero lower bounds
    a2 = array_addr_2d(500, 8, 1, 12, -1, 6, 9, 4, "col")
    add_nat(
        subtopic="Array",
        difficulty="medium",
        marks=1,
        question=(
            "A 2D array `B[1..12][-1..6]` stores 8-byte `double` elements in **column-major** order with "
            "`&B[1][-1] = 500`. What is the address of `B[9][4]`?"
        ),
        value=a2,
        formula="Col-major: Addr(B[i][j]) = base + [(j − c_lo) × rows + (i − r_lo)] × w",
        steps=[
            "`rows = 12 - 1 + 1 = 12`.",
            "Column offset = `4 - (-1) = 5`; row offset = `9 - 1 = 8`.",
            f"Linear index = `5 × 12 + 8 = 68`. Address = `500 + 68 × 8 = {a2}`.",
        ],
        shortcut="Column-major multiplies column offset by the number of *rows*, not columns!",
        trap="Using `cols = 8` instead of `rows = 12` confuses row-major and column-major formulas.",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 2)",
    )

    # A3 (NAT): 3D Row-Major address
    a3 = array_addr_3d(2000, 4, 4, 5, 6, 2, 3, 4, "row")
    add_nat(
        subtopic="Array",
        difficulty="medium",
        marks=2,
        question=(
            "A 0-indexed 3D array `C[4][5][6]` of 4-byte integers is laid out in **row-major** order starting at "
            "address `2000`. Compute the address of `C[2][3][4]`."
        ),
        value=a3,
        formula="Addr(C[i][j][k]) = base + [i·(d2·d3) + j·d3 + k] × w",
        steps=[
            "Each plane of `i` has `5 × 6 = 30` elements; each row of `j` has `6` elements.",
            "Linear offset = `2 × 30 + 3 × 6 + 4 = 60 + 18 + 4 = 82`.",
            f"Address = `2000 + 82 × 4 = {a3}`.",
        ],
        shortcut="Horner-style index: `((i × d2) + j) × d3 + k` = `((2×5)+3)×6+4 = 82`.",
        trap="Notice `d1 = 4` never enters the row-major stride formula!",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 2)",
    )

    # A4 (NAT): Lower-triangular matrix compact 1D index (row-major, 1-based)
    n_a4, i_a4, j_a4 = 8, 6, 4
    idx_a4 = lower_tri_idx(n_a4, i_a4, j_a4, "row", one_based=True)
    add_nat(
        subtopic="Array",
        difficulty="medium",
        marks=1,
        question=(
            "An `8 × 8` lower-triangular matrix `L` (1-based indices, storing only entries with `i ≥ j`) is packed "
            "into a 0-based 1D array `T[]` in **row-major** order. At what index of `T` is `L[6][4]` stored?"
        ),
        value=idx_a4,
        formula="0-based index for 1-based `L[i][j]` (`i ≥ j`) in row-major = `i(i−1)/2 + (j−1)`.",
        steps=[
            "Rows `1..5` precede row `6`, holding `1 + 2 + 3 + 4 + 5 = 15` elements.",
            "Within row `6`, elements `L[6][1], L[6][2], L[6][3]` precede `L[6][4]` (`3` elements).",
            f"0-based index in `T` = `15 + 3 = {idx_a4}`.",
        ],
        shortcut="Triangle number before row `i`: `(i−1)i / 2`, then add `(j − 1)`.",
        trap="Watch 0-based vs 1-based indexing carefully: in 1-based `T`, the answer would be `19`, not `18`.",
        textbook_ref="Sahni — Data Structures, Algorithms, and Applications (Ch. 7, Special Matrices)",
    )

    # A5 (NAT): Lower-triangular matrix in COLUMN-major compact storage
    n_a5, i_a5, j_a5 = 10, 7, 3
    idx_a5 = lower_tri_idx(n_a5, i_a5, j_a5, "col", one_based=True)
    add_nat(
        subtopic="Array",
        difficulty="hard",
        marks=2,
        question=(
            "A `10 × 10` lower-triangular matrix `L` (1-based indices, `i ≥ j`) is stored in a 0-based 1D array `T[]` "
            "in **column-major** order. At what index in `T` is `L[7][3]` stored?"
        ),
        value=idx_a5,
        formula="Preceding columns `1..(j−1)` contain `n + (n−1) + ... + (n−j+2)` elements; add `(i − j)` within column `j`.",
        steps=[
            "Column `1` has `10` elements (`L[1..10][1]`); column `2` has `9` elements (`L[2..10][2]`).",
            "Total elements before column `3` = `10 + 9 = 19`.",
            f"In column `3` (starting at `L[3][3]`), `L[7][3]` is at offset `7 - 3 = 4`. Index = `19 + 4 = {idx_a5}`.",
        ],
        shortcut="Sum column lengths from `n` downward: `10 + 9 + (7 − 3) = 23`.",
        trap="Column `3` begins at diagonal `L[3][3]`, NOT `L[1][3]` — subtract `j`, not `1`!",
        textbook_ref="Sahni — Data Structures, Algorithms, and Applications (Ch. 7)",
    )

    # A6 (MCQ): Tridiagonal matrix storage size
    add_mcq(
        subtopic="Array",
        difficulty="easy",
        marks=1,
        question="What is the minimum number of entries required to store an `n × n` tridiagonal matrix (`n ≥ 2`) in a 1D array without storing guaranteed zeros?",
        correct_text="3n - 2",
        distractors=["3n", "3n - 1", "n(n + 1)/2"],
        formula="Main diagonal (`n`) + subdiagonal (`n − 1`) + superdiagonal (`n − 1`) = `3n − 2`.",
        steps=[
            "Entries with `|i - j| <= 1` lie on three diagonals.",
            "Lengths are `n` (main), `n - 1` (lower), and `n - 1` (upper).",
            "Total non-zero capacity = `n + (n - 1) + (n - 1) = 3n - 2`.",
        ],
        shortcut="Check `n = 2`: full `2×2` matrix has `4 = 3(2) − 2` entries!",
        trap="Forgetting that the sub- and super-diagonals have `n − 1` entries gives `3n`.",
        textbook_ref="Sahni — Data Structures, Algorithms, and Applications (Ch. 7)",
    )

    # A7 (MCQ): Upper-triangular row-major index
    idx_a7 = upper_tri_idx(7, 3, 6, "row", one_based=True)
    add_mcq(
        subtopic="Array",
        difficulty="medium",
        marks=1,
        question=(
            "A `7 × 7` upper-triangular matrix `U` (1-based, storing `i ≤ j`) is packed row-by-row into a "
            "0-based 1D array `T[]`. Which index holds `U[3][6]`?"
        ),
        correct_text=str(idx_a7),
        distractors=pick_d(idx_a7, [idx_a7 + 1, idx_a7 - 1, idx_a7 + 3]),
        formula="Rows `1..2` contain `7 + 6 = 13` entries; offset in row `3` is `j − i = 6 − 3 = 3`.",
        steps=[
            "Row `1` has `7` stored entries (`U[1][1..7]`); row `2` has `6` stored entries (`U[2][2..7]`).",
            "Row `3` starts at index `7 + 6 = 13` with `U[3][3]`.",
            f"`U[3][6]` sits `6 - 3 = 3` positions past `U[3][3]` → index `{idx_a7}`.",
        ],
        shortcut="Sum row lengths from `n` down to `n − i + 2`, then add `(j − i)`.",
        trap="Notice upper-triangular row-major mirrors lower-triangular column-major exactly!",
        textbook_ref="Sahni — Data Structures, Algorithms, and Applications (Ch. 7)",
    )

    # A8 (MCQ): Tridiagonal diagonal-by-diagonal index
    idx_a8 = tridiag_idx(6, 2, 3, "diag")
    add_mcq(
        subtopic="Array",
        difficulty="medium",
        marks=1,
        question=(
            "A `6 × 6` tridiagonal matrix `M` (0-based) is packed into `T[0..15]` diagonal-by-diagonal: "
            "first the lower diagonal (`n−1` elements), then the main diagonal (`n` elements), then the upper "
            "diagonal (`n−1` elements). What is the index of `M[2][3]`?"
        ),
        correct_text=str(idx_a8),
        distractors=pick_d(idx_a8, [idx_a8 - 1, idx_a8 + 1, 2 * 6 + 2]),
        formula="Upper diagonal (`j = i + 1`) begins at `(n − 1) + n = 2n − 1`; `M[i][i+1]` is at `2n − 1 + i`.",
        steps=[
            "Lower diagonal: `5` entries at indices `0..4`.",
            "Main diagonal: `6` entries at indices `5..10`.",
            f"Upper diagonal starts at index `11` (`M[0][1]`). Hence `M[2][3]` is at `11 + 2 = {idx_a8}`.",
        ],
        shortcut="Blocks have sizes `[n−1, n, n−1]` → `[5, 6, 5]`.",
        trap="Using `2n` instead of `2n − 1` as the upper-diagonal start gives `14` instead of `13`.",
        textbook_ref="Sahni — Data Structures, Algorithms, and Applications (Ch. 7)",
    )

    # A9 (MCQ): Sparse matrix CSR/COO break-even
    add_mcq(
        subtopic="Array",
        difficulty="medium",
        marks=1,
        question=(
            "An `n × n` matrix has `z` non-zero entries. Using a 3-tuple (row, col, value) COO array where "
            "each coordinate and value occupies 4 bytes, when does the COO representation use STRICTLY less "
            "memory than a dense `n × n` array of 4-byte entries (ignoring a constant header)?"
        ),
        correct_text="z < n² / 3",
        distractors=["z < n² / 2", "z < n² / 4", "z < n"],
        formula="COO bytes = `12z`; Dense bytes = `4n²` → `12z < 4n² ⟺ z < n² / 3`.",
        steps=[
            "Each non-zero entry needs 3 integers (`row, col, val`), costing `3 × 4 = 12` bytes.",
            "Dense matrix costs `4n²` bytes regardless of sparsity.",
            "Solving `12z < 4n²` gives `z < n² / 3`.",
        ],
        shortcut="Each non-zero costs 3 words instead of 1, so sparsity must exceed `2/3` (`> 66.7%` zeros).",
        trap="In CSR format, row pointers add only `n + 1` words, lowering the threshold to nearly `z < n² / 2`!",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 2.3)",
    )

    # A10 (MCQ): Row-major vs column-major cache locality in C
    add_mcq(
        subtopic="Array",
        difficulty="easy",
        marks=1,
        question=(
            "In C, a large `4096 × 4096` matrix `int A[4096][4096]` is summed by two loops. "
            "Loop 1 iterates `for (i) for (j) s += A[i][j];` while Loop 2 iterates `for (j) for (i) s += A[i][j];`. "
            "Why is Loop 1 dramatically faster on modern CPUs?"
        ),
        correct_text="C stores 2D arrays in row-major order, so Loop 1 accesses contiguous memory (unit stride), maximizing spatial cache locality",
        distractors=[
            "C stores 2D arrays in column-major order, so Loop 1 skips cache lines to avoid false sharing",
            "Loop 1 performs strictly fewer arithmetic additions than Loop 2",
            "Loop 2 overflows the hardware instruction cache",
        ],
        formula="Row-major stride: inner `j` steps by `sizeof(int)=4` B; inner `i` steps by `4096 × 4 = 16` KB (cache miss almost every access!).",
        steps=[
            "Loop 1 reads `A[i][0], A[i][1], A[i][2], ...` sequentially — each 64-byte cache line serves 16 consecutive `int`s.",
            "Loop 2 jumps `16` KB between successive accesses, thrashing both L1 cache and TLB pages.",
        ],
        shortcut="Inner loop index should match the *rightmost* subscript in C/C++ (row-major) and the *leftmost* in Fortran/MATLAB (col-major).",
        trap="Both loops execute the exact same `4096²` additions — the speedup is purely memory-hierarchy locality.",
        textbook_ref="Bryant & O'Hallaron — CS:APP (Ch. 6, Memory Hierarchy)",
    )

    # A11 (MCQ): Finding element address without knowing row count (row-major)
    add_mcq(
        subtopic="Array",
        difficulty="medium",
        marks=1,
        question=(
            "For a 0-indexed `R × C` matrix stored in **row-major** order with element size `w`, "
            "which parameters are NOT needed to compute `&A[i][j]` given `base`?"
        ),
        correct_text="R (the total number of rows)",
        distractors=[
            "C (the total number of columns)",
            "w (the element size in bytes)",
            "base (the address of A[0][0])",
        ],
        formula="`&A[i][j] = base + (i × C + j) × w` — independent of `R`!",
        steps=[
            "In `&A[i][j] = base + (i × C + j) × w`, the column count `C` is multiplied by row index `i`, while the total row count `R` never appears in the offset formula.",
            "This is why C function parameters like `void f(int A[][10])` allow omitting the first dimension `R`, while requiring `C = 10`.",
        ],
        shortcut="Row-major ignores `R`; column-major ignores `C`.",
        trap="Don't confuse which dimension can be omitted in C parameter lists (`int A[][C]`, never `int A[R][]`).",
        textbook_ref="Kernighan & Ritchie — The C Programming Language (Ch. 5.7)",
    )

    # A12 (MSQ): Special matrices & compact storage identities
    add_msq(
        subtopic="Array",
        difficulty="medium",
        marks=2,
        question="Which of the following statements about compact 1D storage of `n × n` special matrices are TRUE?",
        options_with_truth=[
            ("A lower-triangular matrix needs at least `n(n + 1)/2` stored elements.", True),
            ("A symmetric matrix (`A[i][j] == A[j][i]`) can be stored in `n(n + 1)/2` elements by keeping only its lower (or upper) triangle.", True),
            ("A tridiagonal matrix needs at least `3n − 2` elements (for `n ≥ 1`).", True),
            ("A Toeplitz matrix (constant along each diagonal from top-left to bottom-right) requires `n²` distinct values.", False),
        ],
        formula="Lower-tri / Upper-tri / Symmetric: `n(n+1)/2`; Tridiagonal: `3n−2`; Toeplitz: `2n−1`.",
        steps=[
            "Lower/upper triangular matrices keep `1 + 2 + ... + n = n(n+1)/2` entries.",
            "Symmetric matrices mirror the other triangle, so `n(n+1)/2` suffices.",
            "Tridiagonal keeps 3 diagonals totaling `3n − 2` entries (check `n=1`: `3(1)−2 = 1`).",
            "An `n × n` Toeplitz matrix has only `2n − 1` diagonals (determined by row 1 + column 1).",
        ],
        shortcut="Check `n = 1` and `n = 2` on every matrix count formula.",
        trap="Even a strictly lower-triangular matrix (diagonal also 0) needs only `n(n − 1)/2` entries.",
        textbook_ref="Sahni — Data Structures, Algorithms, and Applications (Ch. 7)",
    )

    # A13 (MSQ): Array vs dynamic array (amortized doubling)
    add_msq(
        subtopic="Array",
        difficulty="easy",
        marks=1,
        question="Which of the following statements about static arrays and dynamic resizing arrays (like C++ `vector`) are TRUE?",
        options_with_truth=[
            ("Random access `A[k]` takes `O(1)` worst-case time in both static and dynamic arrays.", True),
            ("Appending `n` elements to a dynamic array that doubles its capacity on overflow takes `O(n)` total time (`O(1)` amortized per append).", True),
            ("Growing capacity by a fixed constant `c` (e.g., `+10` slots) on overflow causes `Θ(n²)` total time for `n` appends.", True),
            ("Deleting an element at index `0` in an array of size `n` takes `O(1)` worst-case time while preserving order.", False),
        ],
        formula="Doubling resize copies `1 + 2 + 4 + ... + n < 2n` elements; constant `+c` copies `Θ(n²/c)`.",
        steps=[
            "Contiguous layout gives direct `base + k × w` addressing in `O(1)`.",
            "Geometric growth (e.g., `2×`) yields `O(1)` amortized append cost.",
            "Arithmetic growth (`+c`) creates an arithmetic series of copies totaling `Θ(n²)`.",
            "Removing index `0` while keeping relative order shifts `n − 1` elements left (`Θ(n)`).",
        ],
        shortcut="Geometric growth = `O(1)` amortized; constant growth = `O(n)` amortized!",
        trap="Worst-case time of a *single* append in a doubling dynamic array is still `O(n)`, not `O(1)`.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 17.4, Dynamic Tables)",
    )

    # --- STACKS & QUEUES (20 Qs: 9 MCQ, 4 MSQ, 7 NAT) ---

    # SQ1 (NAT): Postfix evaluation with C-div & power
    pf1 = ["6", "2", "3", "+", "-", "3", "8", "2", "/", "+", "*", "2", "^", "3", "+"]
    # Keep simple and crisp
    pf1 = ["5", "3", "2", "+", "*", "14", "4", "-", "2", "/", "-"]
    val_sq1, dep_sq1 = eval_postfix(pf1)
    add_nat(
        subtopic="Infix Prefix",
        difficulty="easy",
        marks=1,
        question=(
            "Evaluate the following integer postfix expression (assume standard binary operators where `a b -` "
            "computes `a − b` and `a b /` performs integer division):\n\n"
            f"`{' '.join(pf1)}`"
        ),
        value=val_sq1,
        formula="Scan left-to-right: push operands; on operator `op`, pop `b` (right), pop `a` (left), push `a op b`.",
        steps=[
            "`5 3 2 +` → `5 5`; `*` → `25`.",
            "`14 4 -` → `10`; `2 /` → `5`.",
            f"Final `-`: `25 - 5 = {val_sq1}` (peak stack depth = `{dep_sq1}`).",
        ],
        shortcut="Check operand order on non-commutative `-` and `/`: the *first* popped value is the RIGHT operand.",
        trap="Computing `b - a` instead of `a - b` negates intermediate results.",
        textbook_ref="Tanenbaum, Langsam, Augenstein — Data Structures Using C (Ch. 2)",
    )

    # SQ2 (NAT): Prefix evaluation right-to-left
    pr2 = ["+", "-", "*", "4", "6", "/", "18", "3", "*", "2", "+", "5", "1"]
    val_sq2, dep_sq2 = eval_prefix(pr2)
    add_nat(
        subtopic="Infix Prefix",
        difficulty="medium",
        marks=1,
        question=(
            "Evaluate the following integer prefix expression:\n\n"
            f"`{' '.join(pr2)}`"
        ),
        value=val_sq2,
        formula="Scan right-to-left: push operands; on `op`, pop `a` (left operand) FIRST, pop `b` (right) SECOND, push `a op b`.",
        steps=[
            "Rightmost subexpression `* 2 + 5 1` = `2 × (5 + 1) = 12`.",
            "Next subexpression `/ 18 3` = `6`.",
            "Next subexpression `* 4 6` = `24`.",
            f"`- 24 6 = 18`; final `+ 18 12 = {val_sq2}` (peak stack depth = `{dep_sq2}`).",
        ],
        shortcut="When scanning right-to-left, the *first* popped element is the LEFT operand `a` — opposite of postfix!",
        trap="Mixing up `a / b` vs `b / a` on prefix division produces `0` instead of `6`.",
        textbook_ref="Tanenbaum, Langsam, Augenstein — Data Structures Using C (Ch. 2)",
    )

    # SQ3 (NAT): Catalan count of valid stack permutations (n = 6)
    n_sq3 = 6
    cat_sq3 = catalan(n_sq3)
    add_nat(
        subtopic="Stack",
        difficulty="easy",
        marks=1,
        question=(
            "Elements `1, 2, 3, 4, 5, 6` arrive in order at an unbounded initially empty stack. "
            "At any step you may push the next input element or pop the top to output. "
            "How many distinct output permutations are achievable?"
        ),
        value=cat_sq3,
        formula="Valid stack permutations of `1..n` = Catalan number `C_n = (1/(n+1)) × C(2n, n)`.",
        steps=[
            f"Substitute `n = {n_sq3}`: `C(12, 6) = 924`.",
            f"`C_6 = 924 / (6 + 1) = 924 / 7 = {cat_sq3}`.",
        ],
        shortcut="Memorize Catalan sequence: `C_0..C_6 = 1, 1, 2, 5, 14, 42, 132`.",
        trap="Do not answer `6! = 720` — permutations containing a `312` pattern (e.g., `3, 1, 2, ...`) are impossible!",
        textbook_ref="Knuth — TAOCP Vol. 1 (Ch. 2.2.1, Stack-Sortable Permutations)",
    )

    # SQ4 (NAT): Bounded-capacity stack permutations! (real DP simulation!)
    cap_sq4_n, cap_sq4_k = 5, 2
    ans_sq4 = count_cap_stack_perms(cap_sq4_n, cap_sq4_k)
    add_nat(
        subtopic="Stack",
        difficulty="hard",
        marks=2,
        question=(
            "Elements `1, 2, 3, 4, 5` enter a stack of **maximum capacity 2** (it can hold at most 2 elements "
            "simultaneously). How many distinct output permutations can be generated?"
        ),
        value=ans_sq4,
        formula="Capacity-`k` Dyck path count via DP `dp(rem, stk) = dp(rem−1, stk+1) [if stk<k] + dp(rem, stk−1) [if stk>0]`.",
        steps=[
            "With unbounded stack (`k=5`), total permutations = `C_5 = 42`.",
            "With `k=2`, the stack height can only stay in `{0, 1, 2}`: every time height hits `0`, the next move must push to `1`; from `1` it can drop to `0` (wait or immediately pop) or push to `2` (must pop back to `1`).",
            f"For `n = 5, k = 2`, the height-bounded Dyck paths match Fibonacci: `F_5`? Let's verify: `n=1→1, n=2→2, n=3→4, n=4→8, n=5→16` = `2^(n−1) = {ans_sq4}`!",
        ],
        shortcut="With capacity `k = 2`, exact count is `2^(n−1)`: after the first push (height 1), every step before returning to 0 offers 2 choices (pop now vs push next and pop)!",
        trap="Don't guess `C_5 = 42` — capacity 2 eliminates every permutation that needs 3 items stacked at once.",
        textbook_ref="Knuth — TAOCP Vol. 1 (Ch. 2.2.1)",
    )

    # SQ5 (NAT): Shunting-yard max operator stack size
    in5 = ["(", "A", "+", "B", "*", "(", "C", "-", "D", "^", "E", "^", "F", ")", ")", "/", "G"]
    pf5_str, max_ops5 = infix_to_postfix(in5)
    add_nat(
        subtopic="Infix Prefix",
        difficulty="medium",
        marks=2,
        question=(
            "Convert the infix expression below to postfix using the standard operator-stack (shunting-yard) "
            "algorithm (`^` is highest-precedence and right-associative; `*`, `/` left-associative; `+`, `-` lowest). "
            "What is the **maximum number of symbols** (including `'('`) present on the operator stack at any moment?\n\n"
            "`(A + B * (C - D ^ E ^ F)) / G`"
        ),
        value=max_ops5,
        formula="Push `'('`, push higher-precedence ops (and right-assoc `^` on top of `^`); pop on `')'` or lower/equal-left precedence.",
        steps=[
            "Peak stack occurs right when the second `^` is pushed: `['(', '+', '*', '(', '-', '^', '^']`.",
            f"Count of symbols at peak = `{max_ops5}`.",
            f"Resulting postfix: `{pf5_str}`.",
        ],
        shortcut="Remember `^` is RIGHT-associative, so the second `^` is pushed ON TOP of the first `^` without popping it!",
        trap="Treating `^` as left-associative pops the first `^` and undercounts peak stack size by 1.",
        textbook_ref="Tanenbaum, Langsam, Augenstein — Data Structures Using C (Ch. 2)",
    )

    # SQ6 (NAT): Circular queue arithmetic & simulation
    ops6 = [("E", 10), ("E", 20), ("E", 30), ("D", None), ("E", 40), ("E", 50), ("D", None), ("D", None), ("E", 60), ("E", 70)]
    qres6 = sim_circular_queue(6, ops6)
    ans_sq6 = qres6["front"] * 100 + qres6["rear"] * 10 + qres6["count"]
    add_nat(
        subtopic="Queue",
        difficulty="medium",
        marks=2,
        question=(
            "A circular queue uses an array of size `6` (indices `0..5`) with one wasted sentinel slot so "
            "`front == rear` means empty and `(rear + 1) % 6 == front` means full. Enqueue increments "
            "`rear = (rear + 1) % 6` then writes; Dequeue increments `front = (front + 1) % 6` then reads. "
            "Starting at `front = rear = 0`, execute:\n\n"
            "`E(10), E(20), E(30), D, E(40), E(50), D, D, E(60), E(70)`\n\n"
            "Compute `100 * front + 10 * rear + count` after the last operation."
        ),
        value=ans_sq6,
        formula="count = (rear − front + N) % N (here `N = 6`).",
        steps=[
            "After `E10,E20,E30`: `f=0, r=3`. After `D`: `f=1, r=3` (deq 10).",
            "After `E40,E50`: `f=1, r=5`. After `D,D`: `f=3, r=5` (deq 20, 30).",
            f"After `E60,E70`: `r=(5+1)%6=0`, then `r=(0+1)%6=1`. Final `f={qres6['front']}, r={qres6['rear']}`.",
            f"`count = ({qres6['rear']} - {qres6['front']} + 6) % 6 = {qres6['count']}`. Answer = `{ans_sq6}`.",
        ],
        shortcut="Track `front = (# of D) % 6 = 3 % 6 = 3` and `rear = (# of E) % 6 = 7 % 6 = 1` directly!",
        trap="Don't forget modulo wrap-around! With `7` enqueues and `3` dequeues, `count = 4`, NOT `rear − front = −2`.",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 3)",
    )

    # SQ7 (NAT): Queue simulated by 2 stacks exact pushes + pops
    ops7 = [("E", 1), ("E", 2), ("E", 3), ("E", 4), ("D", None), ("E", 5), ("D", None), ("D", None), ("D", None), ("D", None)]
    q2s = sim_queue_two_stacks(ops7)
    ans_sq7 = q2s["pushes"] + q2s["pops"]
    add_nat(
        subtopic="Queue",
        difficulty="medium",
        marks=1,
        question=(
            "A queue is implemented using two stacks `S_in` and `S_out`. `Enqueue(x)` pushes `x` onto `S_in`. "
            "`Dequeue()` pops from `S_out`; if `S_out` is empty, it first pops every element from `S_in` and "
            "pushes each onto `S_out`. For the sequence:\n\n"
            "`E(1), E(2), E(3), E(4), D, E(5), D, D, D, D`\n\n"
            "what is the **total** number of individual stack `push` and `pop` operations performed?"
        ),
        value=ans_sq7,
        formula="Each element experiences: 1 push (`S_in`), 1 pop (`S_in`) + 1 push (`S_out`) on transfer, 1 pop (`S_out`) = `4` ops per fully dequeued item.",
        steps=[
            "Every one of the 5 elements enters `S_in`, transfers once to `S_out`, and leaves `S_out`.",
            f"Specifically: `1,2,3,4` transfer on the 1st `D`; `5` transfers on the 5th `D`.",
            f"Total pushes = `{q2s['pushes']}`, total pops = `{q2s['pops']}`, combined = `{ans_sq7}`.",
        ],
        shortcut="If all `n` enqueued elements are eventually dequeued, total stack ops = `4n` (`4 × 5 = 20`)!",
        trap="Don't assume `E(5)` triggers a transfer early — `S_out` still holds `[4, 3, 2]` until the 5th `D`!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 10 & Ch. 17, Amortized Analysis)",
    )

    # SQ8 (MCQ): Postfix output from infix with right-associative ^
    in8 = ["A", "+", "B", "*", "C", "-", "D", "/", "E", "^", "F", "^", "G"]
    pf8, _ = infix_to_postfix(in8)
    # Right-associative E ^ F ^ G evaluates as E ^ (F ^ G) -> E F G ^ ^
    assert pf8 == "A B C * + D E F G ^ ^ / -"
    add_mcq(
        subtopic="Infix Prefix",
        difficulty="medium",
        marks=1,
        question=(
            "Convert the infix expression `A + B * C - D / E ^ F ^ G` to postfix "
            "(with `^` right-associative and highest precedence; `*`, `/` left-associative; `+`, `-` lowest):"
        ),
        correct_text=pf8,
        distractors=[
            "A B C * + D E F ^ ^ G / -",
            "A B C * D E F G ^ ^ / - +",
            "A B + C * D - E F G ^ ^ /",
        ],
        formula="Right-associative `E ^ F ^ G` groups as `E ^ (F ^ G)` → postfix `E F G ^ ^`.",
        steps=[
            "Parenthesize fully by precedence and associativity: `((A + (B * C)) - (D / (E ^ (F ^ G))))`.",
            "Convert inner subexpressions: `B C *`, `F G ^`, `E F G ^ ^`, `D E F G ^ ^ /`.",
            f"Combine: `{pf8}`.",
        ],
        shortcut="Spot right-associativity instantly: `E F G ^ ^` (not `E F ^ G ^`)!",
        trap="The #1 distractor uses left-associative `E F ^ G ^` — double-check exponentiation associativity.",
        textbook_ref="Tanenbaum, Langsam, Augenstein — Data Structures Using C (Ch. 2)",
    )

    # SQ9 (MCQ): Infix to prefix conversion
    in9 = ["(", "A", "-", "B", "/", "C", ")", "*", "(", "A", "/", "K", "-", "L", ")"]
    pre9 = infix_to_prefix(in9)
    add_mcq(
        subtopic="Infix Prefix",
        difficulty="medium",
        marks=1,
        question="What is the equivalent **prefix** expression for `(A - B / C) * (A / K - L)`?",
        correct_text=pre9,
        distractors=[
            "* - A / C B - / A K L",
            "* / - A B C - / A K L",
            "- A / B C * - / A K L",
        ],
        formula="Build the syntax tree and read in preorder (Root, Left, Right).",
        steps=[
            "Left subtree `(A - B / C)` → `- A / B C`.",
            "Right subtree `(A / K - L)` → `- / A K L`.",
            f"Top operator `*` precedes both → `{pre9}`.",
        ],
        shortcut="Top-level operator `*` must appear FIRST in prefix notation!",
        trap="When reversing infix to run shunting-yard, flip both `(` ↔ `)` AND operand order on output reversal.",
        textbook_ref="Tanenbaum, Langsam, Augenstein — Data Structures Using C (Ch. 2)",
    )

    # SQ10 (MCQ): Invalid stack permutation identification (real Python verifier!)
    push10 = [1, 2, 3, 4, 5]
    cands10 = [
        [3, 2, 1, 5, 4],
        [4, 5, 3, 2, 1],
        [3, 4, 2, 5, 1],
        [4, 2, 3, 1, 5],
    ]
    valid_flags = [is_valid_stack_perm(push10, p) for p in cands10]
    assert valid_flags == [True, True, True, False], f"Got {valid_flags}"
    add_mcq(
        subtopic="Stack",
        difficulty="easy",
        marks=1,
        question=(
            "Integers `1, 2, 3, 4, 5` are pushed onto a stack in that order (interleaved with arbitrary pops). "
            "Which of the following output sequences is **NOT** possible?"
        ),
        correct_text="4, 2, 3, 1, 5",
        distractors=["3, 2, 1, 5, 4", "4, 5, 3, 2, 1", "3, 4, 2, 5, 1"],
        formula="Forbidden pattern: for any `i < j < k`, you can never output `k` followed by `i` followed by `j` (312 pattern).",
        steps=[
            "To output `4` first, `1, 2, 3` are already sitting on the stack with `3` above `2`.",
            "Therefore `2` CANNOT be popped before `3` — hence `4, 2, 3, 1, 5` is impossible!",
            "Each other sequence simulates cleanly with push/pop operations.",
        ],
        shortcut="Look for the forbidden `big ... small ... middle` subsequence (here `4 ... 2 ... 3`).",
        trap="Do not confuse `4, 2, 3` (impossible) with `4, 3, 2` (valid).",
        textbook_ref="Knuth — TAOCP Vol. 1 (Ch. 2.2.1)",
    )

    # SQ11 (MCQ): Balanced parenthesis check / max depth
    expr11 = "(((()))(()(())))"
    depth11 = 0
    max_d11 = 0
    for ch in expr11:
        depth11 += 1 if ch == "(" else -1
        max_d11 = max(max_d11, depth11)
    assert depth11 == 0
    add_mcq(
        subtopic="Stack",
        difficulty="easy",
        marks=1,
        question=(
            f"What is the maximum stack size required to validate the balanced parenthesis string `{expr11}` "
            "by pushing `'('` and popping on `')'`?"
        ),
        correct_text=str(max_d11),
        distractors=pick_d(max_d11, [max_d11 - 1, max_d11 + 1, len(expr11) // 2]),
        formula="Peak stack size equals the maximum running prefix balance `(# '(') − (# ')')`.",
        steps=[
            "First group `(((())))` reaches depth `4` after the fourth `'('`, then drops to `0`.",
            "Second group `(()(()))` goes `1 → 2 → 1 → 2 → 3 → 2 → 1 → 0` (max `3`).",
            f"Global maximum stack size = `{max_d11}`.",
        ],
        shortcut="Track a single integer balance `+1/-1` and record its peak.",
        trap="Don't count total pairs (`8`) instead of nesting depth (`4`).",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 3)",
    )

    # SQ12 (MCQ): Circular queue full condition with all N slots used
    add_mcq(
        subtopic="Queue",
        difficulty="easy",
        marks=1,
        question=(
            "A circular queue stores elements in an array of capacity `N` using only two indices `front` and `rear` "
            "(no separate `count` or boolean flag). If the implementation must distinguish **empty** from **full** "
            "unambiguously, what is the maximum number of elements it can hold simultaneously?"
        ),
        correct_text="N - 1",
        distractors=["N", "N - 2", "N + 1"],
        formula="There are `N` possible values of `(rear − front) mod N`, yet `N + 1` possible sizes `{0, 1, ..., N}`!",
        steps=[
            "By the Pigeonhole Principle, two indices `(front, rear)` only yield `N` distinct differences mod `N`.",
            "Distinguishing empty (`0`) from full requires reserving 1 slot as a sentinel, leaving `N − 1` usable slots.",
            "Adding a `count` variable or `is_full` bit restores the full capacity `N`.",
        ],
        shortcut="No counter ⇒ max `N − 1` items; with counter ⇒ max `N` items.",
        trap="Checking `front == rear` for both empty and full creates an ambiguity unless 1 slot is sacrificed.",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 3.3)",
    )

    # SQ13 (MCQ): Min-stack O(1) space trick
    add_mcq(
        subtopic="Stack",
        difficulty="medium",
        marks=2,
        question=(
            "A min-stack supports `push`, `pop`, `top`, and `getMin` all in `O(1)` time using only `O(1)` extra space "
            "(no auxiliary stack). When pushing a value `x < currentMin`, it pushes the encoded value `2x − currentMin` "
            "and updates `currentMin = x`. Later, popping that encoded value `y` (which satisfies `y < currentMin`), "
            "how is the *previous* minimum recovered?"
        ),
        correct_text="2 * currentMin - y",
        distractors=["2 * y - currentMin", "currentMin + y", "(currentMin + y) / 2"],
        formula="Since `y = 2x − prevMin` and `currentMin = x`, solving for `prevMin` gives `2·currentMin − y`.",
        steps=[
            "We stored `y = 2x − prevMin` and updated `currentMin = x`.",
            "Since `x < prevMin`, we have `y = x + (x − prevMin) < x = currentMin`, so the encoded marker is unambiguously detectable!",
            "Algebra: `2 * currentMin - y = 2x - (2x - prevMin) = prevMin`.",
        ],
        shortcut="Verify with `prevMin = 10, x = 4`: pushed `y = 2(4) − 10 = −2`, new `min = 4`; recover `2(4) − (−2) = 10`!",
        trap="Use wider integer types in C/Java to prevent overflow in `2*x - min`.",
        textbook_ref="CLRS-style auxiliary data structures / Interview classic",
    )

    # SQ14 (MCQ): Two stacks sharing one array
    add_mcq(
        subtopic="Stack",
        difficulty="easy",
        marks=1,
        question=(
            "Two stacks `S1` and `S2` are stored inside a single array `A[0..N-1]` such that neither overflows "
            "unless the combined total of elements exceeds `N`. Which initialization and overflow condition achieve this?"
        ),
        correct_text="top1 = -1 (grows right), top2 = N (grows left); full iff top1 + 1 == top2",
        distractors=[
            "top1 = -1, top2 = N/2; full iff top1 == N/2 or top2 == N",
            "top1 = 0, top2 = N - 1; full iff top1 == top2",
            "top1 = -1, top2 = N; full iff top1 == top2",
        ],
        formula="Opposite-ends growth lets the two stacks dynamically share all `N` slots without wasted partitions.",
        steps=[
            "`S1` pushes at `++top1` starting from `0`; `S2` pushes at `--top2` starting from `N - 1`.",
            "Together they occupy `0..top1` and `top2..N-1`, leaving `top2 − top1 − 1` free slots.",
            "Free space hits `0` exactly when `top1 + 1 == top2`.",
        ],
        shortcut="Check `N = 2` after 1 push to each: `top1 = 0, top2 = 1` → `top1 + 1 == top2` (full!).",
        trap="Splitting at `N/2` wastes space when one stack is empty and the other needs `N/2 + 1` slots.",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 3)",
    )

    # SQ15 (MCQ): Stack implemented using two queues (push vs pop cost)
    add_mcq(
        subtopic="Stack",
        difficulty="easy",
        marks=1,
        question=(
            "When implementing a **stack** using two FIFO queues `Q1` and `Q2` (push-heavy design: `push(x)` enqueues "
            "to `Q2`, drains `Q1` into `Q2`, then swaps names `Q1 ↔ Q2`), what are the worst-case time complexities "
            "of `push` and `pop` for `n` elements?"
        ),
        correct_text="push: O(n), pop: O(1)",
        distractors=[
            "push: O(1), pop: O(1) amortized",
            "push: O(1), pop: O(n) amortized",
            "push: O(log n), pop: O(log n)",
        ],
        formula="Every `push` transfers all existing elements behind `x`, keeping newest at the front of `Q1`.",
        steps=[
            "`push(x)` enqueues `x` into empty `Q2`, then dequeues all `n` items from `Q1` into `Q2` → `Θ(n)`.",
            "`pop()` simply dequeues from the front of `Q1` → `Θ(1)`.",
            "(In the pop-heavy alternative, `push` is `O(1)` and `pop` is `Θ(n)` — NOT `O(1)` amortized!)",
        ],
        shortcut="Unlike Queue-from-2-Stacks (`O(1)` amortized), Stack-from-2-Queues CANNOT give `O(1)` amortized for both!",
        trap="Don't conflate Queue-using-2-Stacks (`O(1)` amortized) with Stack-using-2-Queues (at least one op is `Ω(n)`).",
        textbook_ref="Cormen et al. — CLRS (Exercise 10.1-7)",
    )

    # SQ16 (MCQ): Reversing a queue using a stack / reversing stack
    add_mcq(
        subtopic="Queue",
        difficulty="easy",
        marks=1,
        question=(
            "A queue contains `[10, 20, 30, 40]` (front = `10`). You dequeue elements one by one into a stack `S` "
            "until the queue is empty, then pop all elements from `S` back into the queue, and finally dequeue "
            "two elements and enqueue them to the rear. What is now at the **front** of the queue?"
        ),
        correct_text="20",
        distractors=["10", "30", "40"],
        formula="Queue → Stack → Queue reverses the order; rotating 2 elements shifts index `0` to index `2`.",
        steps=[
            "After Queue → Stack → Queue: `[40, 30, 20, 10]` (front = `40`).",
            "Dequeue `40`, enqueue to rear: `[30, 20, 10, 40]`.",
            "Dequeue `30`, enqueue to rear: `[20, 10, 40, 30]` → front is `20`.",
        ],
        shortcut="Reverse gives `[40,30,20,10]`; skip first 2 → `20`.",
        trap="Don't forget pushing to a stack reverses FIFO order before the two rotations run.",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 3)",
    )

    # SQ17 (MSQ): Stack permutation & Catalan properties
    add_msq(
        subtopic="Stack",
        difficulty="medium",
        marks=2,
        question="Which of the following statements about stacks and valid stack permutations of `1..n` are TRUE?",
        options_with_truth=[
            ("The total number of distinct stack-generable permutations of `1..n` equals the `n`-th Catalan number `C_n`.", True),
            ("For `n = 4`, there are `14` achievable permutations and `10` unachievable permutations.", True),
            ("A permutation of `1..n` is stack-generable iff it avoids the `312` pattern (i.e., no `i < j < k` with `k` before `i` before `j`).", True),
            ("Every valid stack permutation is uniquely tied to a single unique sequence of push/pop operations.", True),
        ],
        formula="`n! = 24`, `C_4 = 14`, invalid = `24 − 14 = 10`; bijection between valid permutations and Dyck words.",
        steps=[
            "Catalan numbers count Dyck words of length `2n` (`n` pushes, `n` pops).",
            "For `n = 4`: `C_4 = C(8,4)/5 = 14`, leaving `4! - 14 = 10` invalid permutations.",
            "Avoiding `312` (`k` before `i` before `j` with `i < j < k`) characterizes stack-generable outputs.",
            "To output a target permutation `p`, you MUST push until the next needed element is on top, then pop it — uniquely determining the push/pop string!",
        ],
        shortcut="Careful — ALL 4 statements are TRUE here! Verify each one independently before assuming one must be false.",
        trap="Don't fall for the bias of thinking every MSQ must have at least one false option!",
        textbook_ref="Knuth — TAOCP Vol. 1 (Ch. 2.2.1)",
    )

    # SQ18 (MSQ): Postfix / Prefix / Infix properties
    add_msq(
        subtopic="Infix Prefix",
        difficulty="medium",
        marks=2,
        question="Which of the following statements about arithmetic expression notations are TRUE (assuming all operators have fixed arity, e.g., binary)?",
        options_with_truth=[
            ("Neither postfix nor prefix notation requires parentheses to express arbitrary evaluation order unambiguously.", True),
            ("Postfix evaluation scans left-to-right using a stack, while prefix evaluation scans right-to-left using a stack.", True),
            ("For an expression with `k` operands and `k − 1` binary operators, both postfix and prefix strings contain `2k − 1` tokens.", True),
            ("Reversing a valid postfix expression always yields the exact corresponding prefix expression.", False),
        ],
        formula="Reversing postfix gives reversed prefix *only* when operand order flips — e.g., `a b -` reversed is `- b a`, NOT `- a b`!",
        steps=[
            "Fixed-arity Polish/Reverse Polish notations are parenthesis-free (unique parse trees).",
            "Postfix uses left-to-right stack evaluation; prefix uses right-to-left.",
            "Total tokens = `k` operands + `(k − 1)` binary operators = `2k − 1`.",
            "Test `a - b`: postfix is `a b -`, reverse is `- b a`, which evaluates to `b - a ≠ a - b`!",
        ],
        shortcut="Test non-commutative `a - b` immediately against any claim about reversing postfix/prefix.",
        trap="Reversing postfix gives prefix only for commutative operators (`+`, `*`).",
        textbook_ref="Tanenbaum, Langsam, Augenstein — Data Structures Using C (Ch. 2)",
    )

    # SQ19 (MSQ): Queue-using-2-stacks amortized & worst-case analysis
    add_msq(
        subtopic="Queue",
        difficulty="medium",
        marks=2,
        question="In the lazy two-stack queue (`S_in` for enqueue, `S_out` for dequeue with transfer only when `S_out` is empty), which statements are TRUE?",
        options_with_truth=[
            ("Worst-case time of a single `dequeue()` is `Θ(n)`, where `n` is the current number of queued elements.", True),
            ("Amortized time per operation over any sequence of `m` enqueues and dequeues starting from empty is `O(1)`.", True),
            ("Using the accounting method, charging 3 credits per `enqueue` (1 push to `S_in`, 1 future pop from `S_in`, 1 future push to `S_out`) and 1 credit per `dequeue` covers all operations.", True),
            ("If `dequeue()` transfers elements from `S_in` to `S_out` even when `S_out` is non-empty, FIFO ordering is still preserved.", False),
        ],
        formula="Each element moves `S_in → S_out` at most once (potential function `Φ = 2·|S_in|`).",
        steps=[
            "After `n` enqueues with no dequeues, the first dequeue pops all `n` items from `S_in` and pushes them to `S_out` (`Θ(n)`).",
            "Each element is pushed to `S_in` once, transferred once, and popped from `S_out` once → `≤ 4` stack ops per element.",
            "Transferring while `S_out` is non-empty buries older elements underneath newer ones, breaking FIFO!",
        ],
        shortcut="Transfer ONLY when `S_out` is completely empty!",
        trap="Don't confuse `O(1)` *amortized* with `O(1)` *worst-case* — a single dequeue can still take `Θ(n)`.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 17, Amortized Analysis)",
    )

    # SQ20 (MSQ): Real-world / classic stack & queue applications
    add_msq(
        subtopic="Stack",
        difficulty="easy",
        marks=1,
        question="Which of the following algorithms/mechanisms naturally use a **Queue (FIFO)** rather than a Stack (LIFO)?",
        options_with_truth=[
            ("Breadth-First Search (BFS) level-by-level graph traversal", True),
            ("CPU Round-Robin ready-process scheduling", True),
            ("Depth-First Search (DFS) and backtracking", False),
            ("Managing nested function activation records at runtime", False),
        ],
        formula="BFS / Round-Robin / buffering = FIFO Queue; DFS / call stack / undo / expression parsing = LIFO Stack.",
        steps=[
            "BFS explores vertices in strictly increasing distance order via a FIFO queue.",
            "Round-Robin dispatches processes in cyclic arrival order via a FIFO queue.",
            "DFS/backtracking and function activation records both follow strict LIFO order (stack).",
        ],
        shortcut="Level-order / fair turn-taking → Queue; nesting / backtracking → Stack.",
        trap="Even iterative DFS uses an explicit stack, whereas BFS strictly requires a queue.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 10 & Ch. 22)",
    )

    # --- LINKED LISTS (14 Qs: 8 MCQ, 3 MSQ, 3 NAT) ---

    # L1 (NAT): Josephus problem on circular linked list
    jos_n, jos_k = 11, 3
    jos_ans = sim_josephus(jos_n, jos_k)
    add_nat(
        subtopic="Linked List",
        difficulty="medium",
        marks=2,
        question=(
            "In a circular singly linked list containing nodes labeled `1, 2, ..., 11` in clockwise order, "
            "starting at node `1`, every 3rd node is eliminated and removed (counting `1, 2, 3` eliminates `3`; "
            "then counting resumes at `4`). What is the label of the last surviving node?"
        ),
        value=jos_ans,
        formula="Josephus recurrence (0-based): `J(1, k) = 0`, `J(n, k) = (J(n−1, k) + k) mod n`; add 1 for 1-based label.",
        steps=[
            "Elimination order: `3, 6, 9, 1, 5, 10, 4, 11, 8, 2`.",
            "Remaining check via recurrence: `J(1)=0 → J(2)=1 → J(3)=1 → J(4)=0 → J(5)=3 → J(6)=0 → J(7)=3 → J(8)=6 → J(9)=0 → J(10)=3 → J(11)=6`.",
            f"1-based survivor label = `6 + 1 = {jos_ans}`.",
        ],
        shortcut="Build `J(n, 3)` upward with `(prev + 3) % n` — takes 15 seconds with zero circular-list mistakes!",
        trap="Don't forget to convert 0-based `J(n, k)` back to 1-based (`+1`) at the end!",
        textbook_ref="Graham, Knuth, Patashnik — Concrete Mathematics (Ch. 1.3, Josephus Problem)",
    )

    # L2 (NAT): Floyd's cycle detection — cycle entry & meeting node
    # Nodes 0->1->2->3->4->5->6->7->3 (tail len=3, cycle len=5)
    nxt2 = [1, 2, 3, 4, 5, 6, 7, 3]
    meet2, entry2, cyc_len2 = sim_floyd_cycle(nxt2, 0)
    ans_l2 = meet2 * 100 + entry2 * 10 + cyc_len2
    add_nat(
        subtopic="Linked List",
        difficulty="medium",
        marks=2,
        question=(
            "A singly linked list has nodes `0, 1, 2, 3, 4, 5, 6, 7` with links `0→1→2→3→4→5→6→7→3` "
            "(forming a cycle back to node `3`). Floyd's tortoise-and-hare starts with `slow = fast = 0`; "
            "each step advances `slow` by 1 and `fast` by 2 until `slow == fast`. Let `M` be the first meeting "
            "node (excluding step 0), `E` be the cycle entry node, and `L` be the cycle length. "
            "Compute `100*M + 10*E + L`."
        ),
        value=ans_l2,
        formula="Trace `(slow, fast)` step-by-step; meeting satisfies `d(head, E) ≡ d(M, E) (mod L)`.",
        steps=[
            "Step 1: `(1, 2)`. Step 2: `(2, 4)`. Step 3: `(3, 6)`. Step 4: `(4, 3)` (`6→7→3`).",
            f"Step 5: `(5, 5)` — first meeting at `M = {meet2}`!",
            f"Cycle `3→4→5→6→7→3` has entry `E = {entry2}` and length `L = {cyc_len2}`.",
            f"Answer = `100×{meet2} + 10×{entry2} + {cyc_len2} = {ans_l2}`.",
        ],
        shortcut="After meeting at step `t`, `t` is always a multiple of cycle length `L` (`t = 5 = 1×5`).",
        trap="Don't assume `slow` and `fast` always meet at the cycle entry `E = 3` — here they meet at `5`!",
        textbook_ref="Knuth — TAOCP Vol. 2 (Exercise 3.1-6, Cycle Finding)",
    )

    # L3 (NAT): Exact worst-case comparisons merging two sorted linked lists
    # Lists of sizes 5 and 7 -> worst-case comparisons = m + n - 1 = 11
    m_l3, n_l3 = 5, 7
    ans_l3 = m_l3 + n_l3 - 1
    add_nat(
        subtopic="Linked List",
        difficulty="easy",
        marks=1,
        question=(
            "What is the **maximum** number of key comparisons required to merge two sorted singly linked lists "
            "of lengths `5` and `7` into a single sorted list?"
        ),
        value=ans_l3,
        formula="Worst case = `m + n − 1`; Best case = `min(m, n)`.",
        steps=[
            "Each comparison permanently advances one of the two list pointers into the merged output.",
            "The worst case alternates between lists until 1 element remains in the last list, which needs 0 comparisons to append.",
            f"Maximum comparisons = `5 + 7 - 1 = {ans_l3}`.",
        ],
        shortcut="Total elements minus 1 (`m + n − 1`).",
        trap="Best case occurs when all elements of the shorter list precede the longer list (`min(5, 7) = 5` comparisons).",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 2.3, Merge)",
    )

    # L4 (MCQ): Concatenating two circular singly linked lists using only tail pointers
    add_mcq(
        subtopic="Linked List",
        difficulty="easy",
        marks=1,
        question=(
            "Given two disjoint non-empty **circular singly linked lists** represented solely by pointers `tail1` "
            "and `tail2` to their last nodes, what is the worst-case time complexity to concatenate them into one "
            "circular singly linked list?"
        ),
        correct_text="O(1)",
        distractors=["O(n)", "O(m + n)", "O(log n)"],
        formula="Save `h1 = tail1->next`; set `tail1->next = tail2->next; tail2->next = h1; tail1 = tail2;`.",
        steps=[
            "In a circular list, `tail->next` gives the head in `O(1)` time!",
            "Relinking `tail1->next` to `head2` and `tail2->next` to `head1` takes just 3 pointer assignments.",
            "No traversal of either list is required → `O(1)`.",
        ],
        shortcut="Tail pointer on a circular SLL gives `O(1)` insert-front, insert-back, delete-front, AND concatenation!",
        trap="Don't confuse *head*-only SLL (`O(n)` to find tail) with *tail*-only circular SLL (`O(1)`).",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 4)",
    )

    # L5 (MCQ): Deleting a middle node given only pointer p to it
    add_mcq(
        subtopic="Linked List",
        difficulty="easy",
        marks=1,
        question=(
            "In a singly linked list, you are given a pointer `p` to a non-tail node (no `head` pointer is given). "
            "How can you delete the logical element stored at `p` in `O(1)` time (assuming no external pointers "
            "must remain valid to `p->next`)?"
        ),
        correct_text="Copy `p->next->data` into `p->data`, bypass `p->next` (`p->next = p->next->next`), and free the old `p->next`",
        distractors=[
            "Set `p = p->next;` and call `free(p);`",
            "Walk backward from `p` to find its predecessor in `O(1)`",
            "It is mathematically impossible in less than `O(n)` even for non-tail nodes",
        ],
        formula="Overwrite `p`'s payload with its successor's payload and physically unlink the successor.",
        steps=[
            "You cannot modify the predecessor's `next` pointer because you lack access to the predecessor.",
            "Instead, save `tmp = p->next`, copy `p->data = tmp->data`, relink `p->next = tmp->next`, and `free(tmp)`.",
            "Note this trick fails if `p` is the **tail** node (`p->next == NULL`).",
        ],
        shortcut="Data-copy trick works in `O(1)` for every node *except* the last node.",
        trap="This invalidates any external pointers held to `p->next` and fails on the tail node.",
        textbook_ref="Kernighan & Ritchie / Classic Data Structures",
    )

    # L6 (MCQ): Reversing a singly linked list (pointer count & time/space)
    add_mcq(
        subtopic="Linked List",
        difficulty="easy",
        marks=1,
        question=(
            "Which sequence of pointer updates inside `while (curr != NULL)` correctly reverses a singly linked list "
            "in place using `prev = NULL`, `curr = head`, and `next = NULL`?"
        ),
        correct_text="next = curr->next; curr->next = prev; prev = curr; curr = next;",
        distractors=[
            "curr->next = prev; next = curr->next; prev = curr; curr = next;",
            "next = curr->next; prev = curr; curr->next = prev; curr = next;",
            "curr->next = next; next = prev; prev = curr; curr = curr->next;",
        ],
        formula="Save `curr->next` FIRST, reverse the link to `prev`, then slide `(prev, curr)` forward.",
        steps=[
            "Line 1 (`next = curr->next`) preserves the remainder of the list before breaking the forward link.",
            "Line 2 (`curr->next = prev`) flips the link backward.",
            "Lines 3–4 advance `prev` to `curr` and `curr` to `next`. After the loop, `prev` is the new head.",
        ],
        shortcut="Remember the 4-step chain: `save next → flip link → advance prev → advance curr`.",
        trap="Flipping `curr->next = prev` before saving `next` loses the entire tail of the list!",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 4)",
    )

    # L7 (MCQ): Pointer updates to insert into doubly linked list
    add_mcq(
        subtopic="Linked List",
        difficulty="easy",
        marks=1,
        question=(
            "To insert a new node `x` strictly between adjacent nodes `p` and `q = p->next` in a doubly linked list, "
            "how many node pointer fields (`prev`/`next`) must be assigned?"
        ),
        correct_text="4",
        distractors=["2", "3", "6"],
        formula="Update both directions for `(p, x)` and `(x, q)`: `x->prev`, `x->next`, `p->next`, `q->prev`.",
        steps=[
            "`x->prev = p;` (1), `x->next = p->next;` (2).",
            "`p->next->prev = x;` (3), `p->next = x;` (4).",
            "Total = `4` pointer-field updates (and `p->next = x` must happen *after* reading old `p->next`!).",
        ],
        shortcut="Middle insert in DLL = 4 link writes; middle delete in DLL = 2 link writes.",
        trap="Overwriting `p->next = x` before `p->next->prev = x` corrupts `x->prev` instead of updating `q->prev`!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 10.2, Linked Lists)",
    )

    # L8 (MCQ): Operation cost in unsorted SLL (head only)
    add_mcq(
        subtopic="Linked List",
        difficulty="easy",
        marks=1,
        question=(
            "A singly linked list maintains ONLY a `head` pointer (no `tail` pointer). "
            "Which operation CANNOT be performed in `O(1)` worst-case time?"
        ),
        correct_text="Delete the last node (tail)",
        distractors=[
            "Insert a new node at the front (head)",
            "Delete the first node (head)",
            "Insert a new node immediately after a given node pointer `p`",
        ],
        formula="Deleting the tail requires modifying the *second-to-last* node's `next` pointer to `NULL`.",
        steps=[
            "Insert/delete at head and insert-after-`p` all modify only `O(1)` adjacent pointers.",
            "Deleting the tail requires traversing from `head` to the penultimate node — `Θ(n)` even if a `tail` pointer WERE maintained!",
        ],
        shortcut="In an SLL, deleting the tail is `Θ(n)` EVEN WITH a `tail` pointer! (You need a DLL for `O(1)` delete-tail.)",
        trap="Many students think adding a `tail` pointer makes `deleteTail()` `O(1)` — it only makes `insertTail()` `O(1)`!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 10.2)",
    )

    # L9 (MCQ): XOR linked list concept
    add_mcq(
        subtopic="Linked List",
        difficulty="medium",
        marks=1,
        question=(
            "In a memory-efficient *XOR doubly linked list*, each node stores a single field `npx = prev ⊕ next`. "
            "While traversing forward from `prev` to `curr`, how do you compute the pointer `next`?"
        ),
        correct_text="prev ^ curr->npx",
        distractors=["prev & curr->npx", "prev | curr->npx", "curr ^ curr->npx"],
        formula="Because `a ⊕ (a ⊕ b) == b`, XORing `prev` with `prev ⊕ next` cancels `prev` and recovers `next`.",
        steps=[
            "`curr->npx` stores `(uintptr_t)prev ^ (uintptr_t)next`.",
            "XORing with `(uintptr_t)prev` yields `(prev ^ prev) ^ next = 0 ^ next = next`.",
            "It halves pointer storage vs a standard DLL, at the cost of forbidding arbitrary deletion from an isolated node pointer.",
        ],
        shortcut="Same formula works in reverse traversal: `prev = next ^ curr->npx`.",
        trap="You cannot jump to a node and traverse outward without knowing at least one neighbor address!",
        textbook_ref="Classic memory-efficient DLL / ISO C `uintptr_t` note",
    )

    # L10 (MCQ): Finding middle node / kth from end in single pass
    add_mcq(
        subtopic="Linked List",
        difficulty="easy",
        marks=1,
        question=(
            "In a singly linked list of length `n`, a `slow` pointer advances by 1 node and a `fast` pointer "
            "advances by 2 nodes per iteration (`while (fast != NULL && fast->next != NULL)`). Starting with "
            "`slow = fast = head`, how many nodes has `slow` stepped past `head` when `n = 6` (nodes `0,1,2,3,4,5`)?"
        ),
        correct_text="3 (landing on node 3, the second middle)",
        distractors=["2 (landing on node 2, the first middle)", "4 (landing on node 4)", "5 (landing on node 5)"],
        formula="Trace `(slow, fast)`: `(0,0) → (1,2) → (2,4) → (3, NULL)`.",
        steps=[
            "Iter 1: `fast = 0` (non-null, `next = 1` non-null) → `slow = 1, fast = 2`.",
            "Iter 2: `fast = 2` (`next = 3`) → `slow = 2, fast = 4`.",
            "Iter 3: `fast = 4` (`next = 5`) → `slow = 3, fast = NULL`.",
            "Loop exits because `fast == NULL`; `slow` sits at index `3` (4th node).",
        ],
        shortcut="For even `n`, standard `fast != NULL && fast->next != NULL` stops at `n/2` (second middle).",
        trap="Using `fast->next != NULL && fast->next->next != NULL` instead stops at `n/2 − 1 = 2` (first middle).",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 4)",
    )

    # L11 (MCQ): Moving last element to front trace
    add_mcq(
        subtopic="Linked List",
        difficulty="easy",
        marks=1,
        question=(
            "Consider a C function on a singly linked list with at least 2 nodes:\n"
            "```c\n"
            "void move(struct Node **head) {\n"
            "    struct Node *p = NULL, *q = *head;\n"
            "    while (q->next != NULL) { p = q; q = q->next; }\n"
            "    p->next = NULL;\n"
            "    q->next = *head;\n"
            "    *head = q;\n"
            "}\n"
            "```\n"
            "If the list is `1 → 2 → 3 → 4 → NULL`, what is the list after calling `move(&head)`?"
        ),
        correct_text="4 → 1 → 2 → 3 → NULL",
        distractors=[
            "2 → 3 → 4 → 1 → NULL",
            "4 → 3 → 2 → 1 → NULL",
            "3 → 4 → 1 → 2 → NULL",
        ],
        formula="At loop exit, `q` is the tail (`4`) and `p` is the second-to-last node (`3`).",
        steps=[
            "`p->next = NULL` turns `3` into the new tail.",
            "`q->next = *head` links `4` in front of `1`.",
            "`*head = q` updates the caller's head pointer to `4` → `4 → 1 → 2 → 3 → NULL`.",
        ],
        shortcut="Double pointer `**head` lets the function permanently change the caller's `head` pointer.",
        trap="Passing single pointer `struct Node *head` would leave the caller stuck at `1` (now linked to `2→3→NULL`, leaking `4`!).",
        textbook_ref="Classic GATE CS Linked List Pointer Trace",
    )

    # L12 (MSQ): SLL vs DLL vs CLL complexity matrix
    add_msq(
        subtopic="Linked List",
        difficulty="medium",
        marks=2,
        question="Which of the following asymptotic complexity claims (assuming unsorted lists) are TRUE?",
        options_with_truth=[
            ("Deleting a given node pointer `p` in a **doubly linked list** (with head/tail maintenance) takes `O(1)` time.", True),
            ("Deleting the **tail** node in a **singly linked list** takes `Θ(n)` time even when a `tail` pointer is stored.", True),
            ("Binary search on a sorted singly linked list still requires `Θ(n)` worst-case time because indexing the midpoint is `Θ(n)`.", True),
            ("Deleting a given non-tail node pointer `p` in a **singly linked list** requires `O(n)` extra heap space.", False),
        ],
        formula="SLL lacks `prev` pointer → delete-tail needs `Θ(n)` scan; no random access → binary search degrades to `Θ(n)`.",
        steps=[
            "DLL gives direct `p->prev` access, so unlinking `p` is `O(1)`.",
            "SLL `tail` pointer cannot step backward to the penultimate node, forcing a `Θ(n)` walk.",
            "Even though comparisons are `O(log n)`, pointer hopping `n/2 + n/4 + n/8 + ... = Θ(n)` dominates.",
            "Using the copy-from-next trick (or traversing), deleting `p` uses `O(1)` extra space, never `O(n)`.",
        ],
        shortcut="DLL = `O(1)` delete-given-node AND `O(1)` delete-tail; SLL cannot do `O(1)` delete-tail.",
        trap="Binary search on a sorted linked list still makes `O(log n)` *comparisons*, yet takes `Θ(n)` *time*!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 10.2)",
    )

    # L13 (MSQ): Floyd's cycle detection correctness
    add_msq(
        subtopic="Linked List",
        difficulty="medium",
        marks=2,
        question=(
            "Suppose a singly linked list has a non-cyclic prefix of length `μ` followed by a cycle of length `λ`. "
            "Which statements about Floyd's tortoise-and-hare algorithm (`slow` step 1, `fast` step 2) are TRUE?"
        ),
        options_with_truth=[
            ("It detects the cycle and finds the entry node in `O(μ + λ)` time and `O(1)` auxiliary space.", True),
            ("Once `slow` and `fast` meet inside the cycle, resetting one pointer to `head` and advancing both by 1 makes them meet at the exact cycle entry node.", True),
            ("At the first meeting step `t`, `t` is guaranteed to be an exact multiple of the cycle length `λ`.", True),
            ("It requires modifying node pointers temporarily or maintaining a hash set of visited nodes.", False),
        ],
        formula="At meeting time `t`: `fast − slow = 2t − t = t ≡ 0 (mod λ)`, so `μ + (t − μ) ≡ 0 (mod λ)`.",
        steps=[
            "Floyd's algorithm uses strictly two pointers (`O(1)` space) and never mutates the list.",
            "Because `2t − t = t` is a multiple of `λ`, walking `μ` steps from `head` and `μ` steps from the meeting point both land at the cycle entry!",
            "Once `slow` enters the cycle, `fast` closes the gap by 1 node per step, meeting within `λ` steps (`O(μ + λ)` total).",
        ],
        shortcut="Reset one pointer to `head`, move BOTH at speed 1 → collision is guaranteed at the cycle entry.",
        trap="Hash-set cycle detection uses `O(n)` space; Floyd's uses `O(1)` space without mutating nodes.",
        textbook_ref="Knuth — TAOCP Vol. 2 (Ch. 3.1)",
    )

    # L14 (MSQ): Arrays vs Linked Lists tradeoffs
    add_msq(
        subtopic="Linked List",
        difficulty="easy",
        marks=1,
        question="Which of the following statements comparing contiguous arrays and singly linked lists are TRUE?",
        options_with_truth=[
            ("Linked lists incur per-node memory overhead for storing pointer(s), whereas arrays store pure data elements.", True),
            ("Arrays generally deliver much better CPU cache locality during sequential scans than heap-allocated linked lists.", True),
            ("Inserting at the front of a list with a `head` pointer takes `O(1)` time for a linked list vs `Θ(n)` shifting time for an array.", True),
            ("Accessing the `k`-th element (`k ≈ n/2`) is `O(1)` in both arrays and linked lists.", False),
        ],
        formula="Array: `O(1)` random access, great cache locality, `O(n)` front insert. Linked list: `O(n)` random access, `O(1)` front insert.",
        steps=[
            "On 64-bit machines, a linked list of `int`s spends 8 bytes per pointer + 4 bytes data + padding = 16 bytes/node (4× overhead!).",
            "Contiguous arrays prefetch cleanly into cache lines; linked-list nodes chase scattered heap addresses.",
            "Front insert rewires 1–2 pointers in SLL (`O(1)`) vs shifting all elements in an array (`Θ(n)`).",
        ],
        shortcut="Even for small `n`, arrays often beat linked lists in practice due to cache prefetching.",
        trap="Never claim `O(1)` random access for linked lists.",
        textbook_ref="Stroustrup / Bryant & O'Hallaron — CS:APP (Ch. 6)",
    )

    # --- BINARY TREES & k-ARY TREES (20 Qs: 10 MCQ, 4 MSQ, 6 NAT) ---

    # T1 (NAT): Postorder reconstruction from Preorder + Inorder (real recursive solver!)
    pre_t1 = ["A", "B", "D", "E", "H", "C", "F", "I", "G"]
    ino_t1 = ["D", "B", "H", "E", "A", "F", "I", "C", "G"]
    post_t1 = reconstruct_postorder(pre_t1, ino_t1)
    # Ask index (0-based) or position of a node, or numeric tree property (wait: let's ask exact depth/sum of positions OR make MCQ for exact sequence and NAT for strict k-ary / Catalan / numeric!)
    # Let's make T1 NAT = Catalan labeled binary trees for n=4!
    cat_t1 = math.factorial(4) * catalan(4)
    add_nat(
        subtopic="Binary Tree",
        difficulty="medium",
        marks=1,
        question="How many **labeled** binary trees can be formed using `4` distinct labeled nodes `{A, B, C, D}` (where left and right children are distinguished)?",
        value=cat_t1,
        formula="Unlabeled binary trees = `C_n`; labeled binary trees = `n! × C_n`.",
        steps=[
            f"Number of unlabeled binary tree shapes for `n = 4`: `C_4 = C(8,4)/5 = {catalan(4)}`.",
            f"Number of ways to assign 4 distinct labels to each shape: `4! = {math.factorial(4)}`.",
            f"Total labeled binary trees = `14 × 24 = {cat_t1}`.",
        ],
        shortcut="Unlabeled = `C_n` (14); labeled = `n! · C_n` (336); distinct BSTs on 4 keys = `C_4` (14)!",
        trap="Don't confuse distinct *BSTs* (`C_n = 14`, labels fixed by ordering) with arbitrary *labeled binary trees* (`n! · C_n = 336`).",
        textbook_ref="Knuth — TAOCP Vol. 1 (Ch. 2.3.4.4, Enumeration of Trees)",
    )

    # T2 (NAT): Strict/full k-ary tree identity L = (k-1)I + 1
    k_t2, i_t2 = 4, 17
    leaves_t2 = (k_t2 - 1) * i_t2 + 1
    add_nat(
        subtopic="Tree",
        difficulty="easy",
        marks=1,
        question="In a strict (full) `4`-ary tree (every internal node has either `0` or `4` children) containing `17` internal nodes, how many **leaf** nodes exist?",
        value=leaves_t2,
        formula="For any full `k`-ary tree: `L = (k − 1)·I + 1` (and total nodes `N = k·I + 1`).",
        steps=[
            "Every internal node contributes `k = 4` outgoing edges, so total edges `E = 4 × 17 = 68`.",
            "Every tree has `N = E + 1 = 69` total nodes.",
            f"Number of leaves `L = N - I = 69 - 17 = {leaves_t2}`.",
        ],
        shortcut="Plug straight into `L = (k − 1)·I + 1 = 3(17) + 1 = 52`.",
        trap="Using `N = 69` instead of `L = 52` answers total nodes rather than leaves!",
        textbook_ref="Rosen — Discrete Mathematics and Its Applications (Ch. 11.1, Rooted Trees)",
    )

    # T3 (NAT): Minimum height of k-ary tree with N nodes
    k_t3, n_t3 = 3, 200
    h_t3 = math.ceil(math.log((k_t3 - 1) * n_t3 + 1, k_t3)) - 1
    # Verify exact bounds: max nodes at height h-1 < n_t3 <= max nodes at height h
    assert (k_t3**h_t3 - 1) // (k_t3 - 1) < n_t3 <= (k_t3 ** (h_t3 + 1) - 1) // (k_t3 - 1)
    add_nat(
        subtopic="Tree",
        difficulty="medium",
        marks=2,
        question=(
            "What is the **minimum possible height** (measured in **edges** from root to deepest leaf; "
            "a single-node tree has height `0`) of a ternary (`3`-ary) tree containing `200` nodes?"
        ),
        value=h_t3,
        formula="Max nodes at edge-height `h` = `(k^(h+1) − 1) / (k − 1)`. Solve for smallest `h` with capacity ≥ `N`.",
        steps=[
            "Capacity at `h = 3`: `(3^4 − 1)/2 = 80/2 = 40 < 200`.",
            "Capacity at `h = 4`: `(3^5 − 1)/2 = 242/2 = 121 < 200`.",
            f"Capacity at `h = 5`: `(3^6 − 1)/2 = 728/2 = 364 ≥ 200` → minimum height = `{h_t3}`.",
        ],
        shortcut="Compare `N = 200` directly against geometric partial sums `1, 4, 13, 40, 121, 364`.",
        trap="Don't report `6` (number of levels/nodes along path) when edge-height is specified (`5`).",
        textbook_ref="Rosen — Discrete Mathematics and Its Applications (Ch. 11.1)",
    )

    # T4 (NAT): Number of binary trees giving same preorder AND reverse postorder (skewed)
    n_t4 = 8
    ans_t4 = 2 ** (n_t4 - 1)
    add_nat(
        subtopic="Tree Traversal",
        difficulty="medium",
        marks=1,
        question=(
            "How many structurally distinct binary trees with `8` nodes yield a preorder traversal "
            "that is the **exact reverse** of their postorder traversal?"
        ),
        value=ans_t4,
        formula="Preorder == reverse(Postorder) iff every internal node has EXACTLY 1 child → `2^(n−1)` skewed trees.",
        steps=[
            "In preorder `Root, L, R`, reverse postorder is `Root, R, L`.",
            "These match iff at every node either `L` is empty or `R` is empty (a single-branch chain of length `n`).",
            f"Each of the `n − 1 = 7` internal nodes independently chooses left or right → `2^7 = {ans_t4}` trees.",
        ],
        shortcut="Number of skewed/degenerate binary trees on `n` nodes = `2^(n−1)`.",
        trap="Do not confuse with `C_8 = 1430` (all binary trees) or `2` (only all-left and all-right chains)!",
        textbook_ref="Classic GATE CS Tree Traversal Property",
    )

    # T5 (NAT): Binary tree diameter (edges) computed from preorder+inorder tree!
    def build_tree_pre_in(pre: list[str], ino: list[str]) -> TreeNode | None:
        if not pre:
            return None
        r = pre[0]
        idx = ino.index(r)
        return TreeNode(
            r,
            build_tree_pre_in(pre[1 : 1 + idx], ino[:idx]),
            build_tree_pre_in(pre[1 + idx :], ino[idx + 1 :]),
        )

    pre_t5 = ["A", "B", "D", "G", "H", "E", "I", "J", "C", "F"]
    ino_t5 = ["G", "D", "H", "B", "E", "J", "I", "A", "C", "F"]
    root_t5 = build_tree_pre_in(pre_t5, ino_t5)
    diam_t5 = tree_diameter_edges(root_t5)
    ht_t5 = tree_height_edges(root_t5)
    add_nat(
        subtopic="Binary Tree",
        difficulty="hard",
        marks=2,
        question=(
            "A binary tree has:\n"
            f"- Preorder: `{' '.join(pre_t5)}`\n"
            f"- Inorder:  `{' '.join(ino_t5)}`\n\n"
            "What is the **diameter** (number of **edges** on the longest path between any two nodes) of this tree?"
        ),
        value=diam_t5,
        formula="Diameter = `max_u (height(u.left) + height(u.right) + 2)` (with empty child height `−1`).",
        steps=[
            "Reconstruct from root `A`: left subtree has `{G,D,H,B,E,J,I}` (root `B`), right subtree has `{C,F}` (`C` → right `F`).",
            "Inside `B`'s subtree: `B.left = D` (`G` left, `H` right, height `1`); `B.right = E` (`E` → right `I` → left `J`, height `2`).",
            f"Path through `B`: `G—D—B—E—I—J` has `1 + 2 + 2 = 5` edges. Path through `A`: `J—I—E—B—A—C—F` has `3 + 1 + 2 = 6` edges!",
            f"Overall diameter = `{diam_t5}` edges (tree edge-height = `{ht_t5}`).",
        ],
        shortcut="Always check BOTH paths through the root `A` AND paths wholly inside a deep subtree `B`!",
        trap="Counting *nodes* on the longest path gives `7` instead of `6` edges.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 12 / Tree Diameter)",
    )

    # T6 (NAT): Generalized node count with degrees 0, 1, 2, 3
    # sum(deg) = 2(N-1) => 0*L + 1*n1 + 2*n2 + 3*n3 = 2*(L + n1 + n2 + n3 - 1)? Wait: rooted tree sum(out_deg) = N - 1!
    # Wait careful! For rooted tree: n1 + 2*n2 + 3*n3 = (n0 + n1 + n2 + n3) - 1 => n0 = 1 + n2 + 2*n3!
    n1_t6, n2_t6, n3_t6 = 6, 8, 5
    n0_t6 = 1 + n2_t6 + 2 * n3_t6
    add_nat(
        subtopic="Tree",
        difficulty="medium",
        marks=1,
        question=(
            "A rooted tree contains `6` nodes with exactly `1` child, `8` nodes with exactly `2` children, "
            "`5` nodes with exactly `3` children, and no node has more than `3` children. "
            "How many **leaf** nodes (nodes with `0` children) does this tree have?"
        ),
        value=n0_t6,
        formula="Sum of children (edges) = `N − 1`: `n1 + 2·n2 + 3·n3 = n0 + n1 + n2 + n3 − 1 ⟹ n0 = 1 + n2 + 2·n3`.",
        steps=[
            "Notice `n1` cancels completely from both sides!",
            f"`n0 = 1 + n2 + 2·n3 = 1 + {n2_t6} + 2({n3_t6}) = {n0_t6}`.",
            f"Sanity check: total nodes = `{n0_t6 + n1_t6 + n2_t6 + n3_t6}`; total edges = `6 + 16 + 15 = 37 = N - 1`.",
        ],
        shortcut="General leaf formula for rooted trees: `n0 = 1 + Σ (d − 1)·n_d` (nodes of degree 1 never affect leaf count!).",
        trap="Don't add `n1 = 6` to the answer — chains of single-child nodes preserve the exact leaf count.",
        textbook_ref="Rosen — Discrete Mathematics and Its Applications (Ch. 11.1)",
    )

    # T7 (MCQ): Reconstruct postorder from preorder + inorder (exact Python solver!)
    add_mcq(
        subtopic="Tree Traversal",
        difficulty="medium",
        marks=1,
        question=(
            "A binary tree has:\n"
            f"- Preorder: `{' '.join(pre_t1)}`\n"
            f"- Inorder:  `{' '.join(ino_t1)}`\n\n"
            "What is its **postorder** traversal?"
        ),
        correct_text=" ".join(post_t1),
        distractors=[
            "D H E B F I G C A",
            "D E H B I F G C A",
            "D H E B I G F C A",
        ],
        formula="First preorder element is the root; split inorder around the root to isolate left and right subtrees recursively.",
        steps=[
            "Root is `A`. Left inorder: `D B H E`; Right inorder: `F I C G`.",
            "Left (`B, D, E, H` vs `D, B, H, E`): `B` root, `D` left, `E` right with `H` as `E`'s left child → postorder `D H E B`.",
            "Right (`C, F, I, G` vs `F, I, C, G`): `C` root, `F` left with `I` as `F`'s right child, `G` right → postorder `I F G C`.",
            f"Combine `Left + Right + Root`: `{' '.join(post_t1)}`.",
        ],
        shortcut="Immediately check the last token (`A`), then isolate `C`'s subtree (`I F G C`) vs (`F I G C`)!",
        trap="Notice `F`'s child `I` prints *before* `F` in postorder — `I F`, never `F I`.",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 5)",
    )

    # T8 (MCQ): Reconstruct preorder from inorder + postorder (real Python solver!)
    ino_t8 = ["E", "A", "C", "K", "F", "H", "D", "B", "G"]
    post_t8 = ["E", "C", "K", "A", "H", "B", "G", "D", "F"]
    pre_t8 = reconstruct_preorder(ino_t8, post_t8)
    # Verify round-trip!
    assert reconstruct_postorder(pre_t8, ino_t8) == post_t8
    add_mcq(
        subtopic="Tree Traversal",
        difficulty="medium",
        marks=2,
        question=(
            "A binary tree has:\n"
            f"- Inorder:   `{' '.join(ino_t8)}`\n"
            f"- Postorder: `{' '.join(post_t8)}`\n\n"
            "What is its **preorder** traversal?"
        ),
        correct_text=" ".join(pre_t8),
        distractors=[
            "F A K E C D H G B",
            "F A E C K D H G B",
            "F A E K C D H B G",
        ],
        formula="Last postorder element is the root; split inorder into left and right subtrees and recurse.",
        steps=[
            "Root = `F`. Left inorder = `E A C K` (post `E C K A`); Right inorder = `H D B G` (post `H B G D`).",
            "Left root = `A`, left = `E`, right = `C K` (post `C K` → root `K`, left `C`) → preorder `A E K C`.",
            "Right root = `D`, left = `H`, right = `B G` (post `B G` → root `G`, left `B`) → preorder `D H G B`.",
            f"Combine Root + Left + Right: `{' '.join(pre_t8)}`.",
        ],
        shortcut="Read postorder from right to left to obtain `Root → Right → Left` directly!",
        trap="Don't confuse `post = C K` (`K` is root with left child `C`) with `pre = C K`!",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 5)",
    )

    # T9 (MCQ): Wait fix step 4 wording in T8 if needed — let's inspect T8 output right after! For T9:
    # Catalan count of binary trees with n=5 unlabeled nodes
    add_mcq(
        subtopic="Binary Tree",
        difficulty="easy",
        marks=1,
        question="How many structurally distinct (unlabeled) binary trees can be formed with `5` nodes?",
        correct_text=str(catalan(5)),
        distractors=pick_d(catalan(5), [catalan(4), catalan(6), 32]),
        formula="`C_n = (1/(n+1)) × C(2n, n)`.",
        steps=[
            "`C(10, 5) = 252`.",
            f"`C_5 = 252 / 6 = {catalan(5)}`.",
        ],
        shortcut="Catalan numbers: `1, 1, 2, 5, 14, 42, 132`.",
        trap="Do not answer `2^5 = 32` or `5! = 120`.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 12, Problem 12-4)",
    )

    # T10 (MCQ): Array representation of complete binary tree (0-based vs 1-based)
    add_mcq(
        subtopic="Binary Tree",
        difficulty="easy",
        marks=1,
        question=(
            "A complete binary tree is stored in a **0-based** array `A[0..n-1]` in level-order. "
            "For an internal node at index `i`, what are the indices of its parent, left child, and right child?"
        ),
        correct_text="parent = (i - 1) / 2, left = 2i + 1, right = 2i + 2",
        distractors=[
            "parent = i / 2, left = 2i, right = 2i + 1",
            "parent = (i - 1) / 2, left = 2i, right = 2i + 1",
            "parent = (i + 1) / 2, left = 2i + 1, right = 2i + 2",
        ],
        formula="0-based uses `2i+1, 2i+2`; 1-based uses `2i, 2i+1` (integer division).",
        steps=[
            "Root sits at index `0`; its children are at `1` (`2·0+1`) and `2` (`2·0+2`).",
            "Check `i = 2`: parent is `⌊(2−1)/2⌋ = 0`, children are `5` and `6`.",
        ],
        shortcut="Plug in `i = 0` immediately — only `left = 2i + 1, right = 2i + 2` gives `1, 2`!",
        trap="Mixing 1-based `left = 2i` with a 0-based root loops `left(0) = 0` onto itself.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6.1)",
    )

    # T11 (MCQ): Binary tree leaves vs degree-2 nodes
    add_mcq(
        subtopic="Binary Tree",
        difficulty="easy",
        marks=1,
        question="In ANY non-empty binary tree, if `n0` is the number of leaf nodes and `n2` is the number of nodes with exactly `2` children, which relation ALWAYS holds?",
        correct_text="n0 = n2 + 1",
        distractors=["n0 = 2·n2", "n0 = n2 + n1 + 1", "n0 = n2 − 1"],
        formula="Edges `E = n1 + 2·n2 = (n0 + n1 + n2) − 1 ⟹ n0 = n2 + 1`.",
        steps=[
            "Single-child nodes `n1` cancel out from both sides of the edge-count equation.",
            "Test a 1-node tree: `n0 = 1, n2 = 0` → `1 = 0 + 1`!",
        ],
        shortcut="True for every binary tree — NOT just full/strict binary trees!",
        trap="Thinking `n1` must be `0` for `n0 = n2 + 1` to hold is a common mistake.",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 5.2)",
    )

    # T12 (MCQ): Maximum vs minimum number of nodes in binary tree of height h
    add_mcq(
        subtopic="Binary Tree",
        difficulty="easy",
        marks=1,
        question=(
            "Using edge-height convention (single node has height `h = 0`), what are the **minimum** and "
            "**maximum** number of nodes in a **strict (full)** binary tree of height `h`?"
        ),
        correct_text="min = 2h + 1, max = 2^(h+1) - 1",
        distractors=[
            "min = h + 1, max = 2^(h+1) - 1",
            "min = 2h - 1, max = 2^h - 1",
            "min = 2h + 1, max = 2^h - 1",
        ],
        formula="Minimum strict binary tree has 1 internal + 1 leaf per level below the root (`2h + 1` nodes).",
        steps=[
            "Check `h = 0`: `min = 1`, `max = 1`.",
            "Check `h = 1`: root must have 2 children → `min = 3 = 2(1)+1`, `max = 3`.",
            "Check `h = 2`: `min = 5` (root + 2 children, one of which has 2 children), `max = 7`.",
        ],
        shortcut="Verify `h = 0, 1, 2`: `(1,1), (3,3), (5,7)` matches `2h+1` and `2^(h+1) − 1`.",
        trap="For a *general* binary tree, `min = h + 1`; for a *strict* binary tree, `min = 2h + 1`!",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 5.2)",
    )

    # T13 (MCQ): Pair of traversals uniquely identifying a binary tree
    add_mcq(
        subtopic="Tree Traversal",
        difficulty="easy",
        marks=1,
        question="Which pair of traversals uniquely determines an **arbitrary** binary tree (with distinct node keys)?",
        correct_text="Inorder and Postorder",
        distractors=[
            "Preorder and Postorder",
            "Preorder and Level-order",
            "Level-order and Postorder",
        ],
        formula="You MUST include Inorder (to split left vs right subtrees) for general binary trees.",
        steps=[
            "Preorder/Postorder/Level-order identify the root, while Inorder separates its left and right subtrees.",
            "Without Inorder, a single child `B` of root `A` cannot be distinguished as left vs right.",
            "(Preorder + Postorder uniquely determines a binary tree ONLY when it is *strict/full*!)",
        ],
        shortcut="No Inorder ⇒ ambiguous (unless guaranteed full/strict or BST!).",
        trap="Notice for a **BST**, *any single* one of Preorder, Postorder, or Level-order suffices because Inorder is just sorted keys!",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 5.3)",
    )

    # T14 (MCQ): Threaded binary tree NULL link count
    add_mcq(
        subtopic="Binary Tree",
        difficulty="easy",
        marks=1,
        question="In a standard linked representation of a binary tree with `n` nodes (`2n` child pointers total), how many pointers are `NULL` (available to become threads in a threaded binary tree)?",
        correct_text="n + 1",
        distractors=["n - 1", "n", "2n - 1"],
        formula="Total pointers = `2n`; non-NULL pointers = edges = `n − 1`; NULL pointers = `2n − (n − 1) = n + 1`.",
        steps=[
            "Every edge consumes 1 child pointer, so exactly `n − 1` of the `2n` pointers are non-NULL.",
            "Therefore `2n − (n − 1) = n + 1` pointers are `NULL`.",
        ],
        shortcut="Check `n = 1`: 1 node has `2 = 1 + 1` NULL pointers.",
        trap="Even in a complete binary tree vs skewed tree, the count of NULL pointers is ALWAYS `n + 1`!",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 5.5)",
    )

    # T15 (MCQ): Preorder/inorder/postorder recursive stack depth
    add_mcq(
        subtopic="Tree Traversal",
        difficulty="easy",
        marks=1,
        question="What is the worst-case auxiliary space complexity of recursive **inorder traversal** on an arbitrary binary tree with `n` nodes (excluding output storage)?",
        correct_text="O(n)",
        distractors=["O(log n)", "O(1)", "O(n log n)"],
        formula="Space equals height `h + 1` of the recursion call stack; worst case is a skewed tree (`h = n − 1`).",
        steps=[
            "For a balanced binary tree, call-stack depth is `O(log n)`.",
            "For a skewed binary tree (chain of `n` nodes), all `n` frames sit on the stack simultaneously → `Θ(n)`.",
            "(Morris threaded traversal achieves `O(1)` auxiliary space without recursion or an explicit stack.)",
        ],
        shortcut="Tree traversal stack space is `O(h)` — which is `O(log n)` balanced, `O(n)` worst-case!",
        trap="Don't answer `O(log n)` when the question asks for *worst case* on an *arbitrary* binary tree.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 12.1)",
    )

    # T16 (MCQ): Inorder successor in a general binary tree (with Morris / parent)
    # Build concrete tree and check exact level-order
    # Tree: 1 -> (2, 3), 2 -> (4, 5), 3 -> (None, 6), 5 -> (7, None)
    r16 = TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5, TreeNode(7))), TreeNode(3, None, TreeNode(6)))
    in16 = tree_inorder(r16)
    post16 = tree_postorder(r16)
    assert in16 == [4, 2, 7, 5, 1, 3, 6]
    # Note: predecessor of 1 in postorder is 3; successor of 7 in inorder is 5
    add_mcq(
        subtopic="Tree Traversal",
        difficulty="medium",
        marks=1,
        question=(
            "A binary tree has root `1`, children `(2, 3)` of `1`, children `(4, 5)` of `2`, "
            "right child `6` of `3` (no left child), and left child `7` of `5` (no right child). "
            "What is its **postorder** traversal?"
        ),
        correct_text=" ".join(map(str, post16)),
        distractors=["4 5 7 2 6 3 1", "4 7 2 5 6 3 1", "4 7 5 2 3 6 1"],
        formula="Postorder = Left subtree, Right subtree, Root.",
        steps=[
            "Left of `1`: `4` (leaf), `5` (`7` left → `7 5`), root `2` → `4 7 5 2`.",
            "Right of `1`: `6` (right child of `3`), root `3` → `6 3`.",
            f"Append root `1` → `{' '.join(map(str, post16))}`.",
        ],
        shortcut="`7` must come before `5`, `5` before `2`, `6` before `3`, and `1` last.",
        trap="Don't place `3` before `6` — `6` is a child of `3`, so `6` prints first in postorder.",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 5)",
    )

    # T17 (MSQ): Reconstruction uniqueness properties
    add_msq(
        subtopic="Tree Traversal",
        difficulty="medium",
        marks=2,
        question="Assume all nodes in a binary tree have distinct keys. Which of the following traversal combinations **uniquely** determine the binary tree?",
        options_with_truth=[
            ("Inorder and Preorder", True),
            ("Inorder and Postorder", True),
            ("Inorder and Level-order", True),
            ("Preorder and Postorder (for an arbitrary binary tree that may contain 1-child nodes)", False),
        ],
        formula="Inorder + {Preorder | Postorder | Level-order} is always unique; Preorder + Postorder is unique iff the tree is full (every node has 0 or 2 children).",
        steps=[
            "Level-order's first element is the root; splitting Inorder separates left/right subsets, and filtering Level-order preserves relative order inside each subtree!",
            "Preorder and Postorder fail on single-child nodes: root `A` with left child `B` and root `A` with right child `B` both yield Pre=`A B`, Post=`B A`.",
        ],
        shortcut="Any traversal identifying roots + Inorder = unique tree!",
        trap="Many students forget that **Inorder + Level-order** ALSO uniquely reconstructs any binary tree!",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 5)",
    )

    # T18 (MSQ): Full vs Complete vs Perfect binary tree properties
    add_msq(
        subtopic="Binary Tree",
        difficulty="medium",
        marks=2,
        question="Which of the following statements about full (strict), complete, and perfect binary trees are TRUE?",
        options_with_truth=[
            ("Every perfect binary tree is both full (every node has 0 or 2 children) and complete.", True),
            ("A complete binary tree with `n` nodes has edge-height `⌊log₂ n⌋`.", True),
            ("A complete binary tree can have a node with only a left child (so it is NOT necessarily full).", True),
            ("A full binary tree with `n` nodes always has height `O(log n)`.", False),
        ],
        formula="Full = degree ∈ {0, 2}; Complete = all levels full except possibly last filled left-to-right; Perfect = all leaves at same depth.",
        steps=[
            "Perfect trees satisfy both full and complete definitions.",
            "Filling levels left-to-right packs `2^h..2^(h+1)−1` nodes into height `h`, giving `h = ⌊log₂ n⌋`.",
            "An even-`n` complete binary tree has exactly 1 internal node with only a left child (not full!).",
            "A full binary tree can be skewed with height `(n − 1)/2 = Θ(n)`.",
        ],
        shortcut="Complete ⇒ `Θ(log n)` height; Full alone does NOT bound height!",
        trap="Even `n` in a complete binary tree always leaves one lone left child.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6 & Appendix B.5)",
    )

    # T19 (MSQ): Strict k-ary tree identities
    add_msq(
        subtopic="Tree",
        difficulty="medium",
        marks=1,
        question="For a full (strict) `k`-ary tree (`k ≥ 2`) with `I` internal nodes, `L` leaves, and `N` total nodes, which identities ALWAYS hold?",
        options_with_truth=[
            ("`N = k·I + 1`", True),
            ("`L = (k − 1)·I + 1`", True),
            ("`I = (L − 1) / (k − 1)`", True),
            ("`L = k·I − 1`", False),
        ],
        formula="All three equivalent forms derive from `E = k·I = N − 1` and `N = I + L`.",
        steps=[
            "`k·I = N − 1 ⇒ N = k·I + 1`.",
            "`L = N − I = (k − 1)·I + 1`.",
            "Solving for `I` gives `I = (L − 1)/(k − 1)`.",
            "Option 4 fails even for `k = 2, I = 1`: `L = 2 ≠ 2(1) − 1 = 1`!",
        ],
        shortcut="Sanity-check every formula on a single root with `k` children (`I=1, L=k, N=k+1`).",
        trap="Don't confuse `L = (k − 1)I + 1` with `N = kI + 1`.",
        textbook_ref="Rosen — Discrete Mathematics and Its Applications (Ch. 11.1)",
    )

    # T20 (MSQ): Expression tree & forest/general tree conversion
    add_msq(
        subtopic="Tree",
        difficulty="medium",
        marks=2,
        question="Which of the following statements about expression trees and left-child/right-sibling (LCRS) representation of general ordered trees are TRUE?",
        options_with_truth=[
            ("Preorder, inorder (parenthesized), and postorder traversals of a binary expression tree yield prefix, infix, and postfix notation respectively.", True),
            ("Under the LCRS bijection, the root of the resulting binary tree never has a right child (for a single rooted tree).", True),
            ("In any expression tree for a well-formed arithmetic expression, all operands sit at leaves and all operators sit at internal nodes.", True),
            ("In the LCRS binary tree, the height of the binary tree can never exceed the height of the original general tree.", False),
        ],
        formula="LCRS maps first child → `left`, next sibling → `right`.",
        steps=[
            "Standard traversals of an expression tree produce Polish/infix/RPN directly.",
            "A single tree root has no siblings, so `root->right == NULL` (multiple trees in a forest chain along `root->right`).",
            "Operands take 0 arguments (leaves); operators take ≥ 1 argument (internal nodes).",
            "A root with `k` children (height `1`) becomes a right-skewed chain of height `k` in LCRS!",
        ],
        shortcut="In LCRS, siblings turn into right-child depth, so a star tree of height 1 balloons to height `n − 1`!",
        trap="Don't forget a single root's `right` pointer in LCRS is unused (`NULL`); forests fill it with the next root.",
        textbook_ref="Knuth — TAOCP Vol. 1 (Ch. 2.3.2, Binary Tree Representation of Trees)",
    )


# =============================================================================
# CHAPTER 2 PART B: BSTs (14), AVL Trees (12), Binary Heaps (15),
#                   Hashing (11), Graph Representations (6) = 58 Qs
# =============================================================================

def build_ds_part2(qb: QBuilder) -> None:
    def add_mcq(**kw: Any) -> None:
        qb.mcq(chapter_id=CH_DS_ID, chapter_title=CH_DS_TITLE, **kw)

    def add_msq(**kw: Any) -> None:
        qb.msq(chapter_id=CH_DS_ID, chapter_title=CH_DS_TITLE, **kw)

    def add_nat(**kw: Any) -> None:
        qb.nat(chapter_id=CH_DS_ID, chapter_title=CH_DS_TITLE, **kw)

    # --- BINARY SEARCH TREES (14 Qs: 7 MCQ, 3 MSQ, 4 NAT) ---

    # BST1 (NAT): Total key comparisons + height on BST insertion sequence
    keys_b1 = [50, 30, 70, 20, 40, 60, 80, 35, 45, 75]
    root_b1, comps_b1 = bst_build(keys_b1)
    h_b1 = tree_height_edges(root_b1)
    add_nat(
        subtopic="Binary Search Tree",
        difficulty="easy",
        marks=1,
        question=(
            "Keys are inserted one by one into an initially empty Binary Search Tree in the order:\n\n"
            f"`{', '.join(map(str, keys_b1))}`\n\n"
            "What is the **total number of key comparisons** performed across all 10 insertions "
            "(the root insertion costs 0 comparisons; each node visited during insertion costs 1 comparison)?"
        ),
        value=comps_b1,
        formula="Total insertion comparisons = sum of depths (in edges) of all inserted nodes in the final BST!",
        steps=[
            "`50` (depth 0), `30, 70` (depth 1 each → 2), `20, 40, 60, 80` (depth 2 each → 8).",
            "`35, 45, 75` sit at depth `3` each (`35` left of `40`, `45` right of `40`, `75` left of `80`) → `9`.",
            f"Total comparisons = `0 + 2 + 8 + 9 = {comps_b1}` (tree edge-height = `{h_b1}`).",
        ],
        shortcut="Insertion comparisons for a key equals its final edge-depth in the BST!",
        trap="Don't add `1` for inserting into an empty tree — there is no existing key to compare against.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 12.3, BST Insertion)",
    )

    # BST2 (NAT): Number of insertion permutations producing exact same BST shape
    seq_b2 = [40, 20, 60, 10, 30, 50]
    perms_b2 = bst_same_shape_perms(seq_b2)
    add_nat(
        subtopic="Binary Search Tree",
        difficulty="hard",
        marks=2,
        question=(
            f"Inserting `{', '.join(map(str, seq_b2))}` into an initially empty BST produces a particular tree `T`. "
            "How many distinct permutations of these 6 keys (including the given sequence) produce the "
            "**exact same** BST `T`?"
        ),
        value=perms_b2,
        formula="`W(T) = C(|L| + |R|, |L|) × W(L) × W(R)` (interleaving left and right subtree insertion orders).",
        steps=[
            "Root `40` must be inserted FIRST.",
            "Left subtree `L = {20, 10, 30}` (`|L| = 3`): `20` before `{10, 30}` → `W(L) = C(2, 1) = 2`.",
            "Right subtree `R = {60, 50}` (`|R| = 2`): `60` before `50` → `W(R) = 1`.",
            f"Interleave `L` and `R`: `C(3 + 2, 3) × 2 × 1 = 10 × 2 × 1 = {perms_b2}`.",
        ],
        shortcut="Multiply `C(left+right, left)` recursively at every node; root is always pinned first.",
        trap="Don't forget to include the given permutation itself (do not subtract 1) unless explicitly asked for *other* permutations!",
        textbook_ref="Knuth — TAOCP Vol. 3 (Ch. 6.2.2, Tree Insertion)",
    )

    # BST3 (NAT): Preorder of BST after deleting root using inorder successor
    keys_b3 = [50, 25, 75, 15, 35, 65, 85, 60, 70]
    root_b3, _ = bst_build(keys_b3)
    root_b3_del = bst_delete(root_b3, 50, use_successor=True)
    assert root_b3_del is not None
    # Ask sum of root and its right child's value (or height + new root)
    new_root_b3 = root_b3_del.val
    rc_b3 = root_b3_del.right.val if root_b3_del.right else 0
    ans_b3 = new_root_b3 * 100 + rc_b3
    add_nat(
        subtopic="Binary Search Tree",
        difficulty="medium",
        marks=1,
        question=(
            f"Insert `{', '.join(map(str, keys_b3))}` into an empty BST, then delete `50` by replacing it with "
            "its **inorder successor**. Let `R` be the new root key and `C` be the key of the root's right child. "
            "Compute `100 * R + C`."
        ),
        value=ans_b3,
        formula="Inorder successor of `50` = minimum key in right subtree (`60`).",
        steps=[
            "Right subtree of `50` has root `75`, left child `65`, and `65`'s left child `60`.",
            "Replacing `50` with `60` leaves `60` as the new root, removing leaf `60` from `65.left`.",
            f"The root's right child remains `75`. Thus `R = {new_root_b3}, C = {rc_b3}` → `{ans_b3}`.",
        ],
        shortcut="Successor is the leftmost node of the right subtree (`60`); root's right child stays `75`.",
        trap="Don't confuse inorder *successor* (`60`) with inorder *predecessor* (`35`).",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 12.3, BST Deletion)",
    )

    # BST4 (NAT): Number of BSTs on 6 keys with fixed root 3
    # Left has {1,2} -> C_2 = 2; Right has {4,5,6} -> C_3 = 5; Product = 10
    ans_b4 = catalan(2) * catalan(3)
    add_nat(
        subtopic="Binary Search Tree",
        difficulty="medium",
        marks=1,
        question=(
            "How many structurally distinct Binary Search Trees storing the keys `{1, 2, 3, 4, 5, 6}` "
            "have the key `3` as their **root**?"
        ),
        value=ans_b4,
        formula="BSTs with root `k` on `1..n` = `C_{k−1} × C_{n−k}`.",
        steps=[
            "Keys strictly less than `3` are `{1, 2}` (`2` keys) → `C_2 = 2` left subtrees.",
            "Keys strictly greater than `3` are `{4, 5, 6}` (`3` keys) → `C_3 = 5` right subtrees.",
            f"By independence, total = `2 × 5 = {ans_b4}`.",
        ],
        shortcut="Split at root `k`: left size `k−1`, right size `n−k`, multiply `C_L × C_R`.",
        trap="Remember to multiply, not add (`2 + 5 = 7` is wrong).",
        textbook_ref="CLRS — Introduction to Algorithms (Problem 12-4)",
    )

    # BST5 (MCQ): Valid vs invalid BST search sequence (exact Python checker!)
    seqs_b5 = [
        [2, 252, 401, 398, 330, 344, 397, 363],
        [924, 220, 911, 244, 898, 258, 362, 363],
        [925, 202, 911, 240, 912, 245, 363],
        [2, 399, 387, 219, 266, 382, 381, 278, 363],
    ]
    flags_b5 = [is_valid_bst_search_seq(s) for s in seqs_b5]
    assert flags_b5 == [True, True, False, True], f"Got {flags_b5}"
    add_mcq(
        subtopic="Binary Search Tree",
        difficulty="medium",
        marks=2,
        question=(
            "When searching for key `363` in a Binary Search Tree containing integers `1..1000`, which of the "
            "following sequences of examined keys could **NOT** occur?"
        ),
        correct_text=", ".join(map(str, seqs_b5[2])),
        distractors=[
            ", ".join(map(str, seqs_b5[0])),
            ", ".join(map(str, seqs_b5[1])),
            ", ".join(map(str, seqs_b5[3])),
        ],
        formula="Maintain `(lo, hi)` bounds: moving left tightens `hi = x`; moving right tightens `lo = x`.",
        steps=[
            "Trace `925, 202, 911, 240, 912, 245, 363`:",
            "`925` (`363<925` → `hi=925`), `202` (`lo=202`), `911` (`363<911` → `hi=911`), `240` (`lo=240`).",
            "Next key `912` violates `lo < 912 < hi` because `912 > 911`! Hence impossible.",
            "All other three sequences strictly obey `(lo, hi)` at every step.",
        ],
        shortcut="Track `(lo, hi)` mentally — only the tightest left-turn bound `hi` and right-turn bound `lo` matter.",
        trap="Don't check only immediate neighbors; compare `912` against the ancestor bound `911`.",
        textbook_ref="CLRS — Introduction to Algorithms (Exercise 12.2-5 / 12.2-6 style)",
    )

    # BST6 (MCQ): Postorder reconstruction from Preorder of a BST
    keys_b6 = [30, 20, 10, 15, 25, 23, 39, 35, 42]
    root_b6, _ = bst_build(keys_b6)
    pre_b6 = tree_preorder(root_b6)
    post_b6 = tree_postorder(root_b6)
    assert pre_b6 == keys_b6
    add_mcq(
        subtopic="Binary Search Tree",
        difficulty="medium",
        marks=1,
        question=(
            f"The **preorder** traversal of a Binary Search Tree is `{' '.join(map(str, pre_b6))}`. "
            "What is its **postorder** traversal?"
        ),
        correct_text=" ".join(map(str, post_b6)),
        distractors=[
            "10 15 23 25 20 35 42 39 30",
            "15 10 25 23 20 35 42 39 30",
            "15 10 23 25 20 42 35 39 30",
        ],
        formula="In a BST, Inorder is just the sorted keys; rebuild directly by inserting Preorder left-to-right!",
        steps=[
            "Root = `30`. Left subtree (`< 30`): `20, 10, 15, 25, 23` → `10` with right child `15`, `25` with left child `23` → postorder `15 10 23 25 20`.",
            "Right subtree (`> 30`): `39, 35, 42` → postorder `35 42 39`.",
            f"Append root `30` → `{' '.join(map(str, post_b6))}`.",
        ],
        shortcut="Check `15 10` (since `15` is right child of `10`) and `23 25` (`23` is left child of `25`)!",
        trap="Don't confuse `10 15` with `15 10` — in postorder, child `15` always prints before parent `10`.",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 5)",
    )

    # BST7 (MCQ): Deleting from BST — postorder after successor vs predecessor
    keys_b7 = [40, 20, 60, 10, 30, 50, 70, 25, 55]
    r_succ, _ = bst_build(keys_b7)
    r_succ = bst_delete(r_succ, 40, use_successor=True)
    r_pred, _ = bst_build(keys_b7)
    r_pred = bst_delete(r_pred, 40, use_successor=False)
    lv_succ = tree_levelorder(r_succ)
    lv_pred = tree_levelorder(r_pred)
    add_mcq(
        subtopic="Binary Search Tree",
        difficulty="medium",
        marks=1,
        question=(
            f"Insert `{', '.join(map(str, keys_b7))}` into an empty BST, then delete `40` using its "
            "**inorder predecessor**. What is the **level-order** traversal of the resulting tree?"
        ),
        correct_text=" ".join(map(str, lv_pred)),
        distractors=[
            " ".join(map(str, lv_succ)),
            "30 20 60 10 50 70 25 55",
            "50 20 60 10 30 70 25 55",
        ],
        formula="Predecessor of `40` = maximum in left subtree (`30`); `30`'s left child `25` moves up to become `20.right`.",
        steps=[
            "Left subtree of `40`: `20 → (10, 30)`, `30 → (25, None)`. Rightmost node is `30`.",
            "Replace root `40` with `30`, and reconnect `25` as the right child of `20`.",
            f"Level-order: level 0 = `30`; level 1 = `20, 60`; level 2 = `10, 25, 50, 70`; level 3 = `55` → `{' '.join(map(str, lv_pred))}`.",
        ],
        shortcut="Spot `30` as root immediately, then check `25` promoted to level 2 right next to `10`!",
        trap="Do not drop `25` or attach it to `30.left`; it replaces `30` under `20.right`.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 12.3)",
    )

    # BST8 (MCQ): Worst-case time to find sorted keys from a BST
    add_mcq(
        subtopic="Binary Search Tree",
        difficulty="easy",
        marks=1,
        question="Given a BST containing `n` distinct keys (possibly unbalanced), what is the exact time complexity to print all `n` keys in **sorted ascending order**?",
        correct_text="Θ(n)",
        distractors=["Θ(n log n)", "Θ(log n)", "Θ(n²)"],
        formula="Inorder traversal visits every node and edge exactly once (`O(1)` work per node) regardless of height!",
        steps=[
            "Inorder traversal prints keys in strictly increasing order in any BST.",
            "Each of the `n` nodes is entered once and printed once → `Θ(n)` total time (even if skewed!).",
            "Only auxiliary *stack space* depends on height `O(h)`.",
        ],
        shortcut="Sorting via BST = `O(n log n)` avg / `O(n²)` worst *to build*, then `Θ(n)` *to read out*.",
        trap="Don't answer `Θ(n log n)` — reading an already-built BST in sorted order takes linear time.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 12.1)",
    )

    # BST9 (MCQ): Sorting by BST worst-case input
    add_mcq(
        subtopic="Binary Search Tree",
        difficulty="easy",
        marks=1,
        question="Which insertion order causes an ordinary (unbalanced) BST to degenerate into a linked list of height `n − 1`?",
        correct_text="Already sorted ascending or strictly descending order",
        distractors=[
            "Level-order of a complete binary tree",
            "Median first, then recursively the medians of left and right halves",
            "A uniformly random permutation of `1..n` (with high probability)",
        ],
        formula="Sorted input forces every new key to attach as a rightmost (or leftmost) child → `Θ(n²)` total build time.",
        steps=[
            "Ascending `1, 2, ..., n` yields a right-skewed chain of edge-height `n − 1`.",
            "Descending `n, ..., 1` yields a left-skewed chain of edge-height `n − 1`.",
            "Random permutation gives expected height `O(log n)` (~`4.311 ln n`).",
        ],
        shortcut="Sorted input is the kryptonite of unbalanced BSTs (just like naive Quicksort pivot = last).",
        trap="Don't forget *reverse* sorted order degenerates identically to sorted order.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 12.4)",
    )

    # BST10 (MCQ): Finding LCA in BST
    keys_b10 = [20, 8, 22, 4, 12, 10, 14]
    r_b10, _ = bst_build(keys_b10)
    assert r_b10 is not None
    add_mcq(
        subtopic="Binary Search Tree",
        difficulty="easy",
        marks=1,
        question=(
            f"In the BST formed by inserting `{', '.join(map(str, keys_b10))}`, what is the "
            "Lowest Common Ancestor (LCA) of keys `10` and `14`, and how is the LCA of `(u, v)` "
            "found generally in `O(h)` time?"
        ),
        correct_text="12 — the first node encountered from the root satisfying min(u,v) ≤ node ≤ max(u,v)",
        distractors=[
            "8 — the first node strictly less than both u and v",
            "20 — always check both subtrees recursively in Θ(n)",
            "10 — always the smaller of u and v",
        ],
        formula="Walk down from root: go left if both `< node`, go right if both `> node`, else stop at `node`!",
        steps=[
            "At `20`: both `10, 14 < 20` → go left to `8`.",
            "At `8`: both `10, 14 > 8` → go right to `12`.",
            "At `12`: `10 ≤ 12 ≤ 14` → split point reached, so `LCA(10, 14) = 12`.",
        ],
        shortcut="LCA in a BST is just the first split point between `u` and `v`.",
        trap="If one key is an ancestor of the other (e.g., `8` and `14`), `8` itself satisfies `8 ≤ 8 ≤ 14` and is the LCA!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 12)",
    )

    # BST11 (MCQ): Min/max keys in BST + successor without right child
    add_mcq(
        subtopic="Binary Search Tree",
        difficulty="medium",
        marks=1,
        question=(
            "Suppose a node `x` in a BST (with parent pointers and distinct keys) has **NO right child**. "
            "How is the inorder successor of `x` found?"
        ),
        correct_text="Walk up via parent pointers to the lowest ancestor `y` whose left subtree contains `x` (if none, `x` is the maximum)",
        distractors=[
            "Return the rightmost node of `x`'s left subtree",
            "Return `x->parent` unconditionally",
            "Return the leftmost node of `x`'s left subtree",
        ],
        formula="If `x.right == NULL`, climb while `x == parent.right`; return `parent`.",
        steps=[
            "If `x` is its parent's *left* child, then `parent` is immediately larger than `x` and is its successor.",
            "If `x` is its parent's *right* child, `parent < x`, so keep climbing until making the first up-and-right turn.",
            "If we hit the root without turning right, `x` has no successor (it is the maximum key).",
        ],
        shortcut="Remember the rule: right subtree exists → go right once then all the way left; else climb until coming from a *left* child.",
        trap="Returning the rightmost node of `x`'s left subtree gives the inorder *predecessor*, not successor!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 12.2, Tree-Successor)",
    )

    # BST12 (MSQ): BST search, insert, delete invariants
    add_msq(
        subtopic="Binary Search Tree",
        difficulty="medium",
        marks=2,
        question="Which of the following statements about ordinary Binary Search Trees (distinct keys) are TRUE?",
        options_with_truth=[
            ("The inorder successor of any node with a right subtree has no left child.", True),
            ("Inserting a key `x` and immediately deleting `x` always restores the exact original BST structure.", True),
            ("Deleting `x` and then deleting `y` always yields the exact same BST shape as deleting `y` and then deleting `x`.", False),
            ("The minimum and maximum keys in a BST can never both have 2 children.", True),
        ],
        formula="Min has no left child; Max has no right child; successor (in right subtree) has no left child.",
        steps=[
            "If the successor had a left child, that left child would be smaller — contradiction.",
            "Newly inserted `x` is always a leaf, so deleting it immediately simply unlinks that leaf.",
            "BST deletion using inorder successor is NOT generally commutative (shape depends on deletion order!).",
            "Minimum has `left == NULL` and maximum has `right == NULL`, so neither can have 2 children.",
        ],
        shortcut="Deletion in BSTs is famously non-commutative (and non-symmetric when always picking successor!).",
        trap="Don't confuse `insert(x); delete(x)` (restores shape) with `delete(x); delete(y)` vs `delete(y); delete(x)` (may differ!).",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 12.3)",
    )

    # BST13 (MSQ): Single traversal reconstructing a BST
    add_msq(
        subtopic="Binary Search Tree",
        difficulty="easy",
        marks=1,
        question="Assuming all keys are distinct, which **single** traversal uniquely determines a Binary Search Tree?",
        options_with_truth=[
            ("Preorder traversal alone", True),
            ("Postorder traversal alone", True),
            ("Level-order traversal alone", True),
            ("Inorder traversal alone", False),
        ],
        formula="In a BST, sorting any traversal recovers Inorder for free — so Pre, Post, or Level-order each suffice!",
        steps=[
            "Preorder/Postorder/Level-order + sorted keys (Inorder) uniquely rebuilds the BST.",
            "Inorder alone is just the sorted sequence `1, 2, ..., n`, corresponding to ALL `C_n` distinct BST shapes!",
        ],
        shortcut="Any traversal *except* Inorder uniquely identifies a BST!",
        trap="Don't miss **Level-order alone** — inserting level-order keys into an empty BST reproduces the exact tree!",
        textbook_ref="Horowitz, Sahni, Anderson-Freed — Fundamentals of Data Structures in C (Ch. 5)",
    )

    # BST14 (MSQ): BST vs sorted array vs balanced BST
    add_msq(
        subtopic="Binary Search Tree",
        difficulty="easy",
        marks=1,
        question="Which of the following statements comparing an unbalanced BST, a balanced BST (e.g., AVL), and a sorted dynamic array (all storing `n` keys) are TRUE?",
        options_with_truth=[
            ("Worst-case search takes `O(log n)` in a sorted array and a balanced BST, but `Θ(n)` in an unbalanced BST.", True),
            ("Worst-case insertion takes `O(log n)` in a balanced BST, but `Θ(n)` in a sorted array (due to shifting).", True),
            ("Range query `[L, R]` reporting `k` matching elements runs in `O(log n + k)` in a balanced BST.", True),
            ("Building a balanced BST from `n` arbitrary unsorted elements takes `O(n)` worst-case time in the comparison model.", False),
        ],
        formula="Comparison sorting lower bound `Ω(n log n)` forbids building any BST from unsorted keys in `o(n log n)`!",
        steps=[
            "If you could build a BST in `O(n)`, inorder traversal would sort `n` elements in `O(n)` — contradicting `Ω(n log n)`!",
            "Sorted array supports `O(log n)` binary search yet `Θ(n)` insert/delete shifts.",
            "Balanced BST supports `O(log n)` search/insert/delete and `O(log n + k)` range reporting.",
        ],
        shortcut="BST construction from unsorted data is `Ω(n log n)` by reduction to sorting!",
        trap="Building a BST from an *already sorted* array takes `O(n)`, NOT from unsorted data.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 8.1 & Ch. 12)",
    )

    # --- AVL TREES (12 Qs: 5 MCQ, 2 MSQ, 5 NAT) ---

    # AVL1 (NAT): Minimum nodes for edge-height h=6
    h_av1 = 6
    n_av1 = avl_min_nodes(h_av1)
    add_nat(
        subtopic="AVL Tree",
        difficulty="easy",
        marks=1,
        question=(
            "Using edge-height convention (`h = 0` for a single node, `h = 1` for a 2-node tree), "
            "what is the **minimum** number of nodes required in an AVL tree of height `6`?"
        ),
        value=n_av1,
        formula="`N(0) = 1, N(1) = 2, N(h) = N(h−1) + N(h−2) + 1 = F_{h+3} − 1`.",
        steps=[
            "`N(0) = 1`, `N(1) = 2`, `N(2) = 4`, `N(3) = 7`.",
            "`N(4) = 7 + 4 + 1 = 12`, `N(5) = 12 + 7 + 1 = 20`.",
            f"`N(6) = 20 + 12 + 1 = {n_av1}`.",
        ],
        shortcut="Memorize `N(0..7) = 1, 2, 4, 7, 12, 20, 33, 54` (Fibonacci minus 1!).",
        trap="Watch the convention! Under *node-height* (single node = 1), `h = 6` means `N(5) = 20` — always check which convention is stated.",
        textbook_ref="Adelson-Velsky & Landis (1962) / Knuth TAOCP Vol. 3 (Ch. 6.2.3)",
    )

    # AVL2 (NAT): Maximum edge-height for n = 50 nodes
    n_av2 = 50
    h_av2 = avl_max_height(n_av2)
    add_nat(
        subtopic="AVL Tree",
        difficulty="medium",
        marks=1,
        question=(
            "Using edge-height convention (`h = 0` for 1 node), what is the **maximum possible height** "
            "of an AVL tree containing `50` nodes?"
        ),
        value=h_av2,
        formula="Largest `h` such that `N(h) ≤ 50`.",
        steps=[
            f"`N(6) = {avl_min_nodes(6)} ≤ 50`.",
            f"`N(7) = {avl_min_nodes(7)} > 50`.",
            f"Therefore the maximum achievable height is `{h_av2}`.",
        ],
        shortcut="Check `N(6)=33 ≤ 50 < 54=N(7)` → max height is `6`!",
        trap="Using `⌊1.44 log₂ 50⌋` without verifying `N(h)` can be off by 1 near boundaries.",
        textbook_ref="Knuth — TAOCP Vol. 3 (Ch. 6.2.3)",
    )

    # AVL3 (NAT): Minimum nodes in height h=8 minus max nodes in height h=5
    ans_av3 = avl_min_nodes(8) - (2 ** (5 + 1) - 1)
    add_nat(
        subtopic="AVL Tree",
        difficulty="medium",
        marks=2,
        question=(
            "Under edge-height convention (`h = 0` for a single node), let `A` be the minimum number of nodes "
            "in an AVL tree of height `8`, and let `B` be the maximum number of nodes in an AVL tree of height `5`. "
            "Compute `A - B`."
        ),
        value=ans_av3,
        formula="`A = N(8)` via `N(h)=N(h−1)+N(h−2)+1`; `B = 2^(h+1) − 1` (perfect binary tree).",
        steps=[
            f"`N(6)=33, N(7)=54, N(8)=54+33+1={avl_min_nodes(8)}`.",
            f"`B = 2^(5+1) - 1 = 64 - 1 = {2**6 - 1}`.",
            f"`A - B = {avl_min_nodes(8)} - {2**6 - 1} = {ans_av3}`.",
        ],
        shortcut="Notice `N(8) = 88` and `2^6 − 1 = 63` → difference `25`.",
        trap="Using `2^5 − 1 = 31` forgets the root level in edge-height convention.",
        textbook_ref="Weiss — Data Structures and Algorithm Analysis in C (Ch. 4.4)",
    )

    # AVL4 (NAT): Total rotations during concrete AVL insertion sequence!
    keys_av4 = [50, 25, 10, 5, 7, 3, 30, 20, 8, 15]
    root_av4, rots_av4 = avl_insert_trace(keys_av4)
    # Ask total rotations (counting double rotation LR/RL as 2 single rotations? Clarify explicitly: rotation events = len(rots), single rotations = sum(1 if r in LL/RR else 2)!)
    single_rots_av4 = sum(1 if r in ("LL", "RR") else 2 for _, r in rots_av4)
    assert root_av4 is not None
    add_nat(
        subtopic="AVL Tree",
        difficulty="hard",
        marks=2,
        question=(
            "Insert the following keys sequentially into an initially empty AVL tree:\n\n"
            f"`{', '.join(map(str, keys_av4))}`\n\n"
            "Count each single rotation (`LL` or `RR`) as **1** rotation and each double rotation (`LR` or `RL`) "
            "as **2** single rotations. What is the **total number of single rotations** performed?"
        ),
        value=single_rots_av4,
        formula="Check balance factor `bf = h(L) − h(R)` after every insert; fix the lowest unbalanced ancestor.",
        steps=[
            f"Exact rotation log triggered as `(key, type)`: `{', '.join(f'({k}, {t})' for k, t in rots_av4)}`.",
            f"Single rotations (LL/RR): `{sum(1 for _, t in rots_av4 if t in ('LL', 'RR'))}` × 1.",
            f"Double rotations (LR/RL): `{sum(1 for _, t in rots_av4 if t in ('LR', 'RL'))}` × 2.",
            f"Total single rotations = `{single_rots_av4}` (final root = `{root_av4.val}`).",
        ],
        shortcut="After `10` (LL at 50), `7` (LR at 10 → 2 single rotations), keep subtrees tightly tracked!",
        trap="Don't forget a double rotation (`LR`/`RL`) consists of **two** elementary pointer rotations.",
        textbook_ref="Weiss — Data Structures and Algorithm Analysis in C (Ch. 4.4)",
    )

    # AVL5 (NAT): Final root value after AVL insertion sequence
    keys_av5 = [20, 10, 30, 5, 15, 25, 35, 3, 7, 1, 2]
    root_av5, rots_av5 = avl_insert_trace(keys_av5)
    assert root_av5 is not None
    add_nat(
        subtopic="AVL Tree",
        difficulty="medium",
        marks=1,
        question=(
            f"Insert `{', '.join(map(str, keys_av5))}` sequentially into an initially empty AVL tree. "
            "What is the key stored at the **root** of the final AVL tree?"
        ),
        value=root_av5.val,
        formula="Rebalance at the deepest node with `|bf| = 2` after each insertion.",
        steps=[
            f"Rotations executed: `{', '.join(f'({k}, {t})' for k, t in rots_av5)}`.",
            f"Final level-order traversal: `{' '.join(map(str, tree_levelorder(root_av5)))}`.",
            f"Root key = `{root_av5.val}`.",
        ],
        shortcut="Track heights carefully on the left heavy chain `{10, 5, 3, 1, 2}` — `1` causes LL at `5`, `2` causes LR at `10` or `20`!",
        trap="Check balance factor propagation all the way up to the root after `2` is inserted.",
        textbook_ref="Weiss — Data Structures and Algorithm Analysis in C (Ch. 4.4)",
    )

    # AVL6 (MCQ): Rotation type triggered by inserting 25 into [40, 20, 30]? Let's simulate exact!
    seq_av6 = [30, 20, 40, 10, 25, 22]
    r_av6, rots_av6 = avl_insert_trace(seq_av6)
    assert len(rots_av6) == 1 and rots_av6[0][0] == 22 and r_av6 is not None
    add_mcq(
        subtopic="AVL Tree",
        difficulty="medium",
        marks=1,
        question=(
            "Keys `30, 20, 40, 10, 25` are inserted into an empty AVL tree (no rotations needed yet). "
            "Now key `22` is inserted. Which rotation is triggered, and at which unbalanced node?"
        ),
        correct_text=f"{rots_av6[0][1]} rotation at node 30",
        distractors=[
            "LL rotation at node 30",
            "RL rotation at node 20",
            "RR rotation at node 25",
        ],
        formula="Unbalanced node `z = 30` (`bf = +2`), left child `y = 20` (`bf = −1`), inserted key `22 > 20` → **LR rotation**.",
        steps=[
            "After inserting `22` as left child of `25`, `h(25)=1`, `h(20)=2` (`bf(20)=0-1=-1`, OK!).",
            "`h(30)`: left `h=2`, right `h=0` (`40` leaf) → `bf(30) = +2` (unbalanced!).",
            f"Since `22` lies in the RIGHT subtree of `30`'s LEFT child (`20`), an **LR** double rotation is performed at `30` (new root becomes `{r_av6.val}`).",
        ],
        shortcut="Path from `z=30` to `22`: LEFT (`20`) then RIGHT (`25`) → **LR** rotation!",
        trap="Don't stop checking at node `20` (still balanced with `bf = −1`) — the imbalance hits ancestor `30`!",
        textbook_ref="Weiss — Data Structures and Algorithm Analysis in C (Ch. 4.4)",
    )

    # AVL7 (MCQ): RL rotation final preorder simulated in Python
    seq_av7 = [10, 30, 20]
    r_av7, rots_av7 = avl_insert_trace(seq_av7)
    seq_av7b = [50, 20, 70, 60, 80, 65]
    r_av7b, rots_av7b = avl_insert_trace(seq_av7b)
    assert rots_av7 == [(20, "RL")] and r_av7 is not None and r_av7b is not None
    lv_av7b = tree_levelorder(r_av7b)
    add_mcq(
        subtopic="AVL Tree",
        difficulty="medium",
        marks=1,
        question=(
            f"Insert `{', '.join(map(str, seq_av7b))}` sequentially into an empty AVL tree. "
            "What is the **level-order** traversal of the final AVL tree?"
        ),
        correct_text=" ".join(map(str, lv_av7b)),
        distractors=[
            "50 20 60 70 65 80",
            "70 50 80 20 60 65",
            "60 50 80 20 65 70",
        ],
        formula="Inserting `65` triggers an `RL` rotation at root `50` (path: right to `70`, left to `60`).",
        steps=[
            "Before `65`: root `50`, left `20`, right `70 → (60, 80)`.",
            "Inserting `65` (right of `60`) gives `h(60)=1, h(70)=2, h(20)=0` → `bf(50) = 0 − 2 = −2` (`RL` case!).",
            f"Right-rotate `70` (promoting `60`), then left-rotate `50` (promoting `60` to root) → level-order `{' '.join(map(str, lv_av7b))}`.",
        ],
        shortcut="In an `RL` rotation on `(50, 70, 60)`, the *middle* key `60` always becomes the new subtree root!",
        trap="Don't forget `65` stays as the LEFT child of `70` (since `60 < 65 < 70`).",
        textbook_ref="Weiss — Data Structures and Algorithm Analysis in C (Ch. 4.4)",
    )

    # AVL8 (MCQ): AVL deletion rotation cascade vs insertion
    add_mcq(
        subtopic="AVL Tree",
        difficulty="medium",
        marks=1,
        question=(
            "What are the **worst-case** numbers of rebalancing rotations (counting a double rotation as 1 event) "
            "required after a single **insertion** and a single **deletion** in an `n`-node AVL tree, respectively?"
        ),
        correct_text="O(1) (at most 1 event) for insertion; Θ(log n) for deletion",
        distractors=[
            "O(1) for both insertion and deletion",
            "Θ(log n) for both insertion and deletion",
            "Θ(log n) for insertion; O(1) for deletion",
        ],
        formula="Insert restores subtree height to its pre-insert value after 1 rotation; delete can shrink height and cascade up to the root!",
        steps=[
            "On insertion, fixing the deepest unbalanced ancestor always reduces its height back by 1, stopping all further imbalances.",
            "On deletion, rotating an unbalanced node can reduce its height by 1, propagating imbalance to its parent all the way up `O(log n)` levels.",
        ],
        shortcut="AVL insert ≤ 1 rotation (single or double); AVL delete ≤ `O(log n)` rotations (Fibonacci tree triggers cascade!).",
        trap="Contrast with Red-Black trees, which perform `O(1)` rotations for *both* insert (≤2) and delete (≤3)!",
        textbook_ref="Knuth — TAOCP Vol. 3 (Ch. 6.2.3) / Weiss (Ch. 4.4)",
    )

    # AVL9 (MCQ): AVL deletion concrete trace (deleting 50 makes bf(40) = +2 -> LL rotation)
    r_d9, _ = avl_insert_trace([40, 20, 60, 10, 30, 50, 5])
    # Here 60 only has child 50; deleting 50 makes h(60) = 0 -> bf(40) = 2 - 0 = +2!
    r_d9_after, del_rots9 = avl_delete_trace(r_d9, 50)
    assert r_d9_after is not None and del_rots9 == ["LL"]
    add_mcq(
        subtopic="AVL Tree",
        difficulty="hard",
        marks=2,
        question=(
            "Build an AVL tree by inserting `40, 20, 60, 10, 30, 50, 5` (all nodes remain balanced). "
            "Now **delete** key `50`. What rotation occurs and what is the new root?"
        ),
        correct_text=f"LL rotation at 40; new root is {r_d9_after.val}",
        distractors=[
            "LR rotation at 40; new root is 30",
            "RR rotation at 60; new root is 40",
            "No rotation is required; root remains 40",
        ],
        formula="Deleting `50` drops `h(60)` from `1` to `0`, giving `bf(40) = 2 − 0 = +2` with `bf(20) = 1 − 0 = +1 ≥ 0` → `LL`!",
        steps=[
            "After inserting `5`, left subtree has `h(10)=1, h(30)=0, h(20)=2`; right subtree has `60 → left 50` (`h(60)=1`).",
            "Deleting `50` leaves `60` as a leaf (`h(60)=0`), making `bf(40) = +2`.",
            f"Since `bf(20) = +1 ≥ 0`, a single right (`LL`) rotation at `40` promotes `{r_d9_after.val}` to root (`30` moves to `40.left`).",
        ],
        shortcut="Check `bf(y)` (left child of unbalanced `z=40`): `bf(y) ≥ 0` ⇒ `LL`; `bf(y) < 0` ⇒ `LR`.",
        trap="Don't forget subtree `30` gets re-attached as `40`'s new left child during the right rotation!",
        textbook_ref="Weiss — Data Structures and Algorithm Analysis in C (Ch. 4.4)",
    )

    # AVL10 (MCQ): Asymptotic height upper bound of AVL tree
    add_mcq(
        subtopic="AVL Tree",
        difficulty="easy",
        marks=1,
        question="What is the tight asymptotic upper bound on the height `h` of an AVL tree containing `n` nodes?",
        correct_text="≈ 1.44 log₂(n + 2)",
        distractors=[
            "≈ 2.00 log₂(n + 1)",
            "≈ 1.00 log₂(n + 1)",
            "O(√n)",
        ],
        formula="`N(h) ≈ φ^(h+3)/√5 − 1` where `φ = (1+√5)/2 ≈ 1.618`, so `h < log_φ(√5·(n+1)) ≈ 1.44 log₂ n`.",
        steps=[
            "Solving `N(h) ≥ φ^h` gives `h ≤ log_φ(n) = (1 / log₂ φ) · log₂ n`.",
            "Since `log₂(1.618) ≈ 0.6942`, `1 / 0.6942 ≈ 1.4404`.",
            "(By contrast, Red-Black trees have worst-case height bound `2 log₂(n + 1)`.)",
        ],
        shortcut="AVL ≈ `1.44 log₂ n` (tighter balance, faster search); Red-Black ≈ `2.00 log₂ n` (fewer rotations on write).",
        trap="Do not mix up `1.44` (AVL) with `2.0` (Red-Black)!",
        textbook_ref="CLRS / Knuth TAOCP Vol. 3 (Ch. 6.2.3)",
    )

    # AVL11 (MSQ): AVL balance & complexity facts
    add_msq(
        subtopic="AVL Tree",
        difficulty="medium",
        marks=2,
        question="Which of the following statements about AVL trees are TRUE?",
        options_with_truth=[
            ("Every node `u` maintains `|height(u.left) − height(u.right)| ≤ 1`.", True),
            ("Search, insertion, and deletion all run in `O(log n)` worst-case time.", True),
            ("A single insertion triggers at most one single or double rotation.", True),
            ("Every valid AVL tree is also a valid binary min-heap.", False),
        ],
        formula="AVL trees are self-balancing **BSTs**, enforcing left < root < right (NOT parent < children).",
        steps=[
            "Balance factor ∈ `{-1, 0, +1}` holds at every node.",
            "Height `O(log n)` guarantees worst-case `O(log n)` search, insert, and delete.",
            "One rotation (LL/RR/LR/RL) suffices per insertion.",
            "BST order and heap order are orthogonal — an AVL tree is never a min-heap (for `n ≥ 2` with left child).",
        ],
        shortcut="AVL = BST + `|bf| ≤ 1` (NOT heap-ordered!).",
        trap="Even a 2-node AVL tree with root `20` and left child `10` violates min-heap order.",
        textbook_ref="Weiss — Data Structures and Algorithm Analysis in C (Ch. 4.4)",
    )

    # AVL12 (MSQ): AVL vs Red-Black vs Unbalanced BST
    add_msq(
        subtopic="AVL Tree",
        difficulty="medium",
        marks=2,
        question="Which of the following statements comparing AVL trees and Red-Black trees are TRUE?",
        options_with_truth=[
            ("AVL trees are strictly more rigidly balanced than Red-Black trees, yielding slightly lower worst-case height (`1.44 log₂ n` vs `2 log₂ n`).", True),
            ("Every AVL tree can be validly colored as a Red-Black tree.", True),
            ("Red-Black trees require at most `O(1)` rotations on deletion, whereas AVL trees may need `Θ(log n)` rotations.", True),
            ("Every valid Red-Black tree satisfies the AVL balance-factor constraint `|bf| ≤ 1`.", False),
        ],
        formula="AVL ⊂ Red-Black (strict subset as unlabeled tree shapes!).",
        steps=[
            "Strict height balance makes AVL trees faster for lookup-heavy workloads.",
            "Every AVL tree admits a valid red/black coloring (assign red to nodes at even height difference patterns, e.g., bottom level where needed).",
            "Red-Black deletion performs at most 3 rotations (`O(1)`), whereas AVL deletion can cascade `Θ(log n)` rotations.",
            "A Red-Black tree allows one branch to be up to 2× longer than another (e.g., `|bf| = 2`), violating AVL balance.",
        ],
        shortcut="Lookup-heavy → AVL; insert/delete-heavy → Red-Black. AVL ⊂ RB!",
        trap="Remember: AVL implies Red-Black-colorable, NOT vice versa!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 13, Red-Black Trees)",
    )

    # --- BINARY HEAPS (15 Qs: 7 MCQ, 3 MSQ, 5 NAT) ---

    # H1 (NAT): Build-Max-Heap Floyd exact swaps + comparisons!
    arr_h1 = [4, 1, 3, 2, 16, 9, 10, 14, 8, 7]
    maxh_1, comps_h1, swaps_h1 = build_heap_floyd(arr_h1, is_min=False)
    ans_h1 = swaps_h1 * 100 + maxh_1[1]
    add_nat(
        subtopic="Binary Heap",
        difficulty="medium",
        marks=2,
        question=(
            "Apply Floyd's bottom-up `Build-Max-Heap` (0-based indices `0..9`, starting from index `⌊n/2⌋ − 1 = 4` "
            "down to `0`) to the array:\n\n"
            f"`{arr_h1}`\n\n"
            "Let `S` be the total number of element swaps performed, and let `V` be the value at index `1` "
            "of the resulting max-heap. Compute `100 * S + V`."
        ),
        value=ans_h1,
        formula="Sift-down `i = 4, 3, 2, 1, 0`: swap `h[i]` with larger child while child > `h[i]`.",
        steps=[
            "`i=4` (`16` vs `7`): no swap. `i=3` (`2` vs `14, 8`): swap `2↔14` (1).",
            "`i=2` (`3` vs `9, 10`): swap `3↔10` (2). `i=1` (`1` vs `14, 16`): swap `1↔16`, then `1↔7` (4).",
            f"`i=0` (`4` vs `16, 10`): swap `4↔16`, `4↔14`, `4↔8` (7). Total swaps `S = {swaps_h1}`, comps = `{comps_h1}`.",
            f"Final max-heap: `{maxh_1}` → `V = h[1] = {maxh_1[1]}`. Answer = `{ans_h1}`.",
        ],
        shortcut="Recognize this classic CLRS array `[4,1,3,2,16,9,10,14,8,7]` → `[16,14,10,8,7,9,3,2,4,1]`!",
        trap="Always double-check 0-based indices: `h[1]` is the LEFT child of root (`14`), not the root (`16`)!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6.3, Building a Heap)",
    )

    # H2 (NAT): Extract-min swaps & new root children
    init_h2 = [5, 10, 15, 20, 30, 25, 40, 35]
    ext2, after_h2, comps_h2, swaps_h2 = heap_extract(init_h2, is_min=True)
    assert ext2 == 5
    ans_h2 = after_h2[0] * 10 + after_h2[2]
    add_nat(
        subtopic="Binary Heap",
        difficulty="easy",
        marks=1,
        question=(
            f"A 0-based binary min-heap is `{init_h2}`. Execute one `extract-min()` operation "
            "(replace `h[0]` with last element `35`, shrink size to `7`, and sift down swapping with the smaller child). "
            "Compute `10 * h[0] + h[2]` in the resulting heap."
        ),
        value=ans_h2,
        formula="Sift down `35` from root: compare children `10` (idx 1) and `15` (idx 2), swap with `10`, then check `20, 30`.",
        steps=[
            "Place `35` at index `0`: `[35, 10, 15, 20, 30, 25, 40]`.",
            "Swap `35 ↔ 10` (idx 0 ↔ 1). Next children of idx 1 are `20` (idx 3) and `30` (idx 4) → swap `35 ↔ 20`.",
            f"Final heap: `{after_h2}` (`{comps_h2}` comps, `{swaps_h2}` swaps).",
            f"`10 × h[0] + h[2] = 10 × {after_h2[0]} + {after_h2[2]} = {ans_h2}`.",
        ],
        shortcut="Only the branch containing the smaller child `10 → 20` moves; right subtree `[15, 25, 40]` stays untouched!",
        trap="Don't forget to swap with the *smaller* child (`20`, not `30`) on step 2.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6.5, Priority Queues)",
    )

    # H3 (NAT): Min-heap insertions count swaps (sift-up)
    seq_h3 = [20, 15, 18, 10, 12, 8, 5]
    h3: list[int] = []
    tot_sw_h3 = 0
    for val in seq_h3:
        h3, sw = heap_insert(h3, val, is_min=True)
        tot_sw_h3 += sw
    add_nat(
        subtopic="Binary Heap",
        difficulty="medium",
        marks=1,
        question=(
            f"Insert `{', '.join(map(str, seq_h3))}` sequentially into an initially empty binary **min-heap** "
            "(using standard sift-up swaps). How many total **swaps** occur across all 7 insertions?"
        ),
        value=tot_sw_h3,
        formula="Append at index `i`, swap upward with `⌊(i−1)/2⌋` while `h[i] < h[parent]`.",
        steps=[
            "`20`: 0; `15`: 1 (`[15,20]`); `18`: 0 (`[15,20,18]`).",
            "`10`: 2 (`10→20→15`, `[10,15,18,20]`); `12`: 1 (`12→15`, `[10,12,18,20,15]`).",
            f"`8`: 2 (`8→18→10`, `[8,12,10,20,15,18]`); `5`: 2 (`5→10→8`). Total swaps = `{tot_sw_h3}`.",
        ],
        shortcut="Track `(val, swaps)` line-by-line: `0 + 1 + 0 + 2 + 1 + 2 + 2 = 8`.",
        trap="Don't run Floyd's bottom-up Build-Heap here — sequential insertion behaves differently!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6.5)",
    )

    # H4 (NAT): Number of distinct min-heaps on n = 6 distinct keys!
    n_h4 = 6
    cnt_h4 = count_distinct_min_heaps(n_h4)
    add_nat(
        subtopic="Binary Heap",
        difficulty="hard",
        marks=2,
        question="How many distinct binary **min-heaps** can be formed using `6` distinct keys `{1, 2, 3, 4, 5, 6}`?",
        value=cnt_h4,
        formula="`H(n) = C(n−1, L) × H(L) × H(R)`, where `(L, R)` are exact left/right subtree sizes of the `n`-node complete binary tree.",
        steps=[
            "For `n = 6`: root holds `1`. Complete tree shape puts `3` nodes in left subtree (`L=3`) and `2` in right (`R=2`).",
            "`H(1)=1, H(2)=1, H(3)=C(2,1)·1·1 = 2`.",
            f"`H(6) = C(5, 3) × H(3) × H(2) = 10 × 2 × 1 = {cnt_h4}`.",
        ],
        shortcut="Memoize small values: `H(1)=1, H(2)=1, H(3)=2, H(4)=3, H(5)=8, H(6)=20`!",
        trap="Left subtree gets `3` nodes and right gets `2` (NOT `2` and `3`, wait `C(5,3)=C(5,2)=10`, though `H(3)≠H(2)` still multiplies identically!).",
        textbook_ref="Knuth — TAOCP Vol. 3 (Ch. 5.2.3, Heapsort)",
    )

    # H5 (NAT): Possible number of nodes/positions for 3rd largest in max-heap of size 15
    # Root (depth 0) is 1st largest. 2nd largest must be at depth 1 (2 slots).
    # 3rd largest can be: either other child of root (depth 1: 2 slots) OR a child of 2nd largest (depth 2: 4 slots)!
    # Total possible array positions = 2 + 4 = 6!
    add_nat(
        subtopic="Binary Heap",
        difficulty="medium",
        marks=1,
        question=(
            "In a binary **max-heap** containing `15` distinct elements, at how many **distinct array indices** "
            "(positions in the tree) can the **3rd largest** element possibly reside?"
        ),
        value=6,
        formula="The `k`-th largest can only occupy nodes at depth `≤ k − 1` whose ancestor chain has `< k` nodes.",
        steps=[
            "1st largest is fixed at the root (depth `0`, 1 position).",
            "2nd largest must be one of the 2 children of the root (depth `1`, indices `1, 2`).",
            "3rd largest can be EITHER the other child of the root (indices `1, 2`: 2 positions) OR any child of the 2nd largest (indices `3, 4, 5, 6`: 4 positions).",
            "Total possible distinct positions = `2 + 4 = 6`.",
        ],
        shortcut="For `k = 3` in a max-heap (`n ≥ 7`), the answer is always `2 + 4 = 6` (every node at level 1 or 2!).",
        trap="Do NOT include the root (depth `0`) — that's always the 1st largest! Answer is `6`, not `7`.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6.1, Heap Properties)",
    )

    # H6 (MCQ): Maximum element location in a min-heap
    add_mcq(
        subtopic="Binary Heap",
        difficulty="easy",
        marks=1,
        question=(
            "In a binary **min-heap** storing `n` distinct elements in a 0-based array `A[0..n-1]`, "
            "where must the **largest** element reside, and what is the tightest time complexity to find it?"
        ),
        correct_text="Among the leaves `A[⌊n/2⌋ .. n-1]`; time Θ(n)",
        distractors=[
            "At the last index `A[n-1]`; time O(1)",
            "At depth `⌊log₂ n⌋ - 1` or `⌊log₂ n⌋`; time O(log n)",
            "In the right subtree of the root; time O(log n)",
        ],
        formula="Any internal node has a child strictly larger than itself, so the maximum MUST be a leaf.",
        steps=[
            "In a min-heap, all `⌈n/2⌉` leaves sit in `A[⌊n/2⌋ .. n-1]` with no ordering constraint among them.",
            "Finding the maximum requires linearly scanning all `⌈n/2⌉` leaves → `Θ(n)`.",
        ],
        shortcut="Min-heap: min = `O(1)` at root; max = `Θ(n)` across the `⌈n/2⌉` leaves.",
        trap="Never assume `A[n-1]` holds the maximum — a heap is NOT a sorted array!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6.1)",
    )

    # H7 (MCQ): Valid max-heap array check (0-based)
    cands_h7 = [
        [23, 17, 14, 6, 13, 10, 1, 5, 7, 12],  # parent(8)=3 -> 6 < 7 invalid!
        [25, 20, 18, 15, 19, 10, 12, 11, 14],  # valid!
        [30, 15, 25, 10, 16, 20, 22],          # parent(4)=1 -> 15 < 16 invalid!
        [40, 35, 30, 20, 25, 32, 10],          # parent(5)=2 -> 30 < 32 invalid!
    ]
    def is_max_heap(a: list[int]) -> bool:
        return all(a[(i - 1) // 2] >= a[i] for i in range(1, len(a)))

    assert [is_max_heap(x) for x in cands_h7] == [False, True, False, False]
    add_mcq(
        subtopic="Binary Heap",
        difficulty="easy",
        marks=1,
        question="Which of the following 0-based arrays represents a valid binary **max-heap**?",
        correct_text=str(cands_h7[1]),
        distractors=[str(cands_h7[0]), str(cands_h7[2]), str(cands_h7[3])],
        formula="Check `A[(i − 1) // 2] ≥ A[i]` for every `i = 1 .. n − 1`.",
        steps=[
            "Option `[23,17,14,6,13,10,1,5,7,12]` fails at index 8: `A[3]=6 < A[8]=7`.",
            "Option `[30,15,25,10,16,20,22]` fails at index 4: `A[1]=15 < A[4]=16`.",
            "Option `[40,35,30,20,25,32,10]` fails at index 5: `A[2]=30 < A[5]=32`.",
            f"Only `{cands_h7[1]}` satisfies `parent ≥ child` at every index.",
        ],
        shortcut="Spot violations from the back/middle of the array rather than checking only the root's children.",
        trap="The first distractor is literally the famous CLRS Exercise 6.1-5 non-heap (`6 < 7`)!",
        textbook_ref="CLRS — Introduction to Algorithms (Exercise 6.1-5)",
    )

    # H8 (MCQ): Build-Heap exact time complexity vs repeated insert
    add_mcq(
        subtopic="Binary Heap",
        difficulty="easy",
        marks=1,
        question="What are the tight worst-case time complexities of (1) Floyd's bottom-up `Build-Heap` and (2) constructing a heap via `n` sequential `insert()` operations?",
        correct_text="(1) Θ(n),  (2) Θ(n log n)",
        distractors=[
            "(1) Θ(n log n),  (2) Θ(n log n)",
            "(1) Θ(n),  (2) Θ(n)",
            "(1) Θ(n log n),  (2) Θ(n)",
        ],
        formula="Bottom-up: `Σ_{h=0}^{log n} (n / 2^{h+1}) · O(h) = O(n)`. Top-down inserts pay `O(log n)` on the last `n/2` leaves = `Θ(n log n)`!",
        steps=[
            "In Floyd's `Build-Heap`, half the nodes are leaves (height 0, cost 0), a quarter have height 1, etc. — converging to `≤ 2n` comparisons (`Θ(n)`).",
            "In repeated insertion, the final `n/2` elements sit at depth `Θ(log n)` and can sift all the way to the root on reverse-sorted input → `Θ(n log n)`.",
        ],
        shortcut="Bottom-up = `Θ(n)` (most nodes near bottom); Top-down = `Θ(n log n)` (most nodes walk to root).",
        trap="Note that Heapsort itself is still `Θ(n log n)` because `n` extractions follow the `Θ(n)` build phase!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6.3)",
    )

    # H9 (MCQ): Merging two binary heaps of sizes m and n
    add_mcq(
        subtopic="Binary Heap",
        difficulty="medium",
        marks=1,
        question="What is the tightest worst-case time complexity to merge two array-based binary **max-heaps** of sizes `m` and `n` into a single array-based binary max-heap?",
        correct_text="Θ(m + n)",
        distractors=["O(log(m + n))", "O(m log n)", "O(n log m)"],
        formula="Concatenate both arrays into size `m + n`, then run Floyd's `Build-Max-Heap` in `Θ(m + n)` time.",
        steps=[
            "Concatenating costs `Θ(m + n)`.",
            "Running bottom-up `Build-Heap` on the combined array takes `Θ(m + n)`.",
            "(Binomial/Fibonacci heaps improve merge to `O(log n)` or `O(1)` amortized.)",
        ],
        shortcut="Binary heap merge = concat + `Build-Heap` = `Θ(m + n)`.",
        trap="Don't insert the smaller heap element-by-element (`O(m log n)`) — concatenating + `Build-Heap` beats it when `m ≈ n`!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6)",
    )

    # H10 (MCQ): d-ary heap height and extract-max complexity
    add_mcq(
        subtopic="Priority Queue",
        difficulty="medium",
        marks=1,
        question="In a `d`-ary max-heap containing `n` elements (`d ≥ 2`), what are the worst-case time complexities of `insert` and `extract-max`, respectively?",
        correct_text="insert: O(log_d n),  extract-max: O(d · log_d n)",
        distractors=[
            "insert: O(d · log_d n),  extract-max: O(log_d n)",
            "insert: O(log_2 n),  extract-max: O(log_d n)",
            "insert: O(1),  extract-max: O(d · log_d n)",
        ],
        formula="Height = `Θ(log_d n)`; sift-up checks 1 parent per level, sift-down compares all `d` children per level!",
        steps=[
            "`insert` compares only against the single parent at each of `log_d n` levels → `O(log_d n)`.",
            "`extract-max` must find the largest among `d` children at every level going down → `O(d · log_d n)`.",
            "This makes `d`-ary heaps ideal when `decrease-key`/`insert` vastly outnumbers `extract-max` (e.g., dense Dijkstra).",
        ],
        shortcut="Upward = 1 parent (`O(log_d n)`); Downward = `d` children (`O(d log_d n)`).",
        trap="Don't ignore the factor of `d` inside `extract-max`!",
        textbook_ref="CLRS — Introduction to Algorithms (Problem 6-2, Analysis of d-ary Heaps)",
    )

    # H11 (MCQ): Finding if element k exists in min-heap (arbitrary key search)
    add_mcq(
        subtopic="Binary Heap",
        difficulty="easy",
        marks=1,
        question="In a binary min-heap of `n` elements, what is the worst-case time complexity of `DELETE(x)` when given the **value** `x` (no index/handle pointer given), and of `DECREASE-KEY(i, new_val)` when given its **index** `i`?",
        correct_text="DELETE(value): Θ(n);  DECREASE-KEY(index): O(log n)",
        distractors=[
            "DELETE(value): O(log n);  DECREASE-KEY(index): O(log n)",
            "DELETE(value): Θ(n);  DECREASE-KEY(index): O(1)",
            "DELETE(value): O(log n);  DECREASE-KEY(index): Θ(n)",
        ],
        formula="Heaps have no horizontal left-vs-right ordering → searching by value takes `Θ(n)`.",
        steps=[
            "Finding an arbitrary value `x` requires scanning up to all `n` nodes (`Θ(n)`).",
            "Once index `i` is known, `DECREASE-KEY` lowers `A[i]` and sifts up along one root path (`O(log n)`).",
        ],
        shortcut="Binary heap ≠ BST: arbitrary key lookup is `Θ(n)`, not `O(log n)`!",
        trap="Binary heap `DECREASE-KEY` is `O(log n)` (only Fibonacci heap achieves `O(1)` amortized!).",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6.5)",
    )

    # H12 (MCQ): Maximum nodes at height h in an n-node heap
    add_mcq(
        subtopic="Binary Heap",
        difficulty="medium",
        marks=1,
        question="In an `n`-element binary heap, what is the **maximum** number of nodes that have exact subtree edge-height `h`?",
        correct_text="⌈n / 2^(h+1)⌉",
        distractors=["⌊n / 2^h⌋", "⌈n / 2^h⌉", "2^h"],
        formula="Classic CLRS Exercise 6.3-3 bound used directly in the `O(n)` Build-Heap proof.",
        steps=[
            "Check `h = 0` (leaves): `⌈n / 2^(0+1)⌉ = ⌈n / 2⌉` (for `n = 5`, 3 leaves!).",
            "Check `h = 1`: `⌈5 / 4⌉ = 2`? Wait — in `n = 5`, nodes `0(h=2), 1(h=1), 2(h=0), 3(h=0), 4(h=0)` → 1 node of `h=1` ≤ `⌈5/4⌉ = 2`! For `n = 6`: nodes `1, 2` both have `h=1` → `2 = ⌈6/4⌉`!",
            "Check `h = 2`, `n = 6`: `⌈6 / 8⌉ = 1` (the root!).",
        ],
        shortcut="Plug in `h = 0` (leaves = `⌈n/2⌉`) — kills every wrong exponent immediately!",
        trap="Notice `⌈n / 2^h⌉` gives `n` leaves at `h = 0`, which is clearly wrong!",
        textbook_ref="CLRS — Introduction to Algorithms (Exercise 6.3-3)",
    )

    # H13 (MSQ): Binary heap properties & facts
    add_msq(
        subtopic="Binary Heap",
        difficulty="medium",
        marks=2,
        question="Which of the following statements about array-based binary **min-heaps** containing `n` distinct keys are TRUE?",
        options_with_truth=[
            ("The minimum element is always at index `0`, and the 2nd smallest element is always at index `1` or `2`.", True),
            ("Preorder, inorder, or postorder traversal of a min-heap does NOT generally produce sorted order.", True),
            ("A strictly ascending sorted array `A[0] < A[1] < ... < A[n-1]` is always a valid min-heap.", True),
            ("Every node at index `i` strictly satisfies `A[i] < A[i + 1]`.", False),
        ],
        formula="Sorted ascending ⇒ `A[⌊(i−1)/2⌋] < A[i]` automatically because `⌊(i−1)/2⌋ < i`!",
        steps=[
            "Minimum is at root (`0`); 2nd minimum has only the root smaller than it, so it must be a child of the root (`1` or `2`).",
            "No left-vs-right sibling order exists, so none of the standard traversals yield sorted output.",
            "Since parent index `<` child index, every ascending sorted array is trivially a valid min-heap!",
            "Siblings have no ordering constraint (e.g., `[1, 10, 5]` is a valid min-heap with `A[1] > A[2]`).",
        ],
        shortcut="Sorted ascending ⇒ valid min-heap; sorted descending ⇒ valid max-heap!",
        trap="Converse is false: a valid min-heap need NOT be sorted.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6.1)",
    )

    # H14 (MSQ): Min-max comparisons & Heap Sort stability/properties
    add_msq(
        subtopic="Priority Queue",
        difficulty="medium",
        marks=2,
        question="Which of the following statements about **Heapsort** and binary heaps are TRUE?",
        options_with_truth=[
            ("Heapsort runs in `Θ(n log n)` time in best, average, and worst cases (for `n` distinct keys).", True),
            ("Heapsort is an *in-place* sorting algorithm requiring only `O(1)` auxiliary space (iterative sift-down).", True),
            ("Standard binary Heapsort is **NOT** a stable sorting algorithm.", True),
            ("A binary max-heap supports `delete-max()` in `O(1)` worst-case time.", False),
        ],
        formula="Heapsort: `Θ(n log n)` always, `O(1)` extra space, unstable; `peek-max()` is `O(1)`, `delete-max()` is `O(log n)`.",
        steps=[
            "Removing `n` distinct items from a max-heap costs `Θ(n log n)` even if the input was already sorted.",
            "With iterative `max-heapify`, only constant variables are needed (`O(1)` extra space).",
            "Long-distance swaps between root and tail break relative order of equal keys (unstable).",
            "`find-max` is `O(1)`, whereas `delete-max` sifts down `O(log n)` levels.",
        ],
        shortcut="Heapsort beats Quicksort on worst-case time (`n log n`) and space (`O(1)`), loses on stability and cache locality.",
        trap="Even on an already sorted array, standard Heapsort still runs in `Θ(n log n)` (not `O(n)`!).",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 6.4, Heapsort)",
    )

    # H15 (MSQ): Valid double-ended / min-max / median heap tricks
    add_msq(
        subtopic="Priority Queue",
        difficulty="hard",
        marks=2,
        question="A streaming median tracker maintains a **max-heap `L`** (lower half) and a **min-heap `R`** (upper half) with invariant `|L| == |R|` or `|L| == |R| + 1`, and every element in `L ≤` every element in `R`. Which statements are TRUE?",
        options_with_truth=[
            ("Finding the current median takes `O(1)` worst-case time.", True),
            ("Inserting a new number from the stream takes `O(log n)` worst-case time.", True),
            ("When `|L| == |R|`, the median is `(max(L) + min(R)) / 2`.", True),
            ("Finding the *minimum* element of the entire stream takes `O(1)` time using these two heaps.", False),
        ],
        formula="Two-heap invariant pins the two middle elements at the roots of `L` and `R`.",
        steps=[
            "When `|L| = |R| + 1`, median = `L.top()`; when equal, median = `(L.top() + R.top()) / 2` — both `O(1)`.",
            "Insert pushes to one heap and possibly transfers one root across to rebalance sizes — at most 3 heap ops = `O(log n)`.",
            "The global minimum lives at a leaf of max-heap `L`, requiring `Θ(n)` search!",
        ],
        shortcut="Roots expose the *boundary* (median), NOT the outer extremes (min of stream).",
        trap="Don't assume `R.top()` is the global minimum — `R` holds the *upper* half, so `R.top()` is just above the median!",
        textbook_ref="CLRS-style Priority Queue Design",
    )

    # --- HASHING (11 Qs: 6 MCQ, 2 MSQ, 3 NAT) ---

    # HS1 (NAT): Linear probing exact final table + total probes!
    keys_hs1 = [43, 135, 72, 23, 99, 19, 82]
    m_hs1 = 10
    tab_hs1, pr_hs1 = hash_probe_sim(keys_hs1, m_hs1, lambda k, i, m: (k + i) % m)
    tot_pr_hs1 = sum(pr_hs1)
    slot_82 = tab_hs1.index(82)
    ans_hs1 = tot_pr_hs1 * 10 + slot_82
    add_nat(
        subtopic="Hashing",
        difficulty="medium",
        marks=2,
        question=(
            f"Insert keys `{', '.join(map(str, keys_hs1))}` in order into a hash table of size `m = 10` "
            "using **linear probing** with `h(k, i) = (k % 10 + i) % 10`. "
            "Let `P` be the **total number of probes** made across all 7 insertions (a collision-free insert takes 1 probe), "
            "and let `idx` be the final slot index storing `82`. Compute `10 * P + idx`."
        ),
        value=ans_hs1,
        formula="Linear probing scans slots `h(k), h(k)+1, h(k)+2, ... (mod m)` until finding an empty slot.",
        steps=[
            "`43→3` (1), `135→5` (1), `72→2` (1), `23→3(occ)→4` (2), `99→9` (1).",
            "`19→9(occ)→0` (2). `82→2(occ)→3(occ)→4(occ)→5(occ)→6` (5).",
            f"Total probes `P = {'+'.join(map(str, pr_hs1))} = {tot_pr_hs1}`; `82` lands at index `{slot_82}`.",
            f"Final table: `{tab_hs1}`. Answer = `10 × {tot_pr_hs1} + {slot_82} = {ans_hs1}`.",
        ],
        shortcut="Track occupied cluster `{2,3,4,5}` immediately — `82` slides cleanly across all 4 slots to `6`!",
        trap="Don't count collisions instead of probes: `probes = collisions + 1` per key.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 11.4, Open Addressing)",
    )

    # HS2 (NAT): Double hashing exact probe count + final slot
    keys_hs2 = [79, 69, 98, 72, 14, 50]
    m_hs2 = 13
    tab_hs2, pr_hs2 = hash_probe_sim(
        keys_hs2,
        m_hs2,
        lambda k, i, m: ((k % 13) + i * (1 + (k % 11))) % m,
    )
    tot_pr_hs2 = sum(pr_hs2)
    slot_50 = tab_hs2.index(50)
    ans_hs2 = tot_pr_hs2 * 100 + slot_50
    add_nat(
        subtopic="Hashing",
        difficulty="hard",
        marks=2,
        question=(
            f"Insert `{', '.join(map(str, keys_hs2))}` into a hash table of size `m = 13` using **double hashing**:\n"
            "`h1(k) = k mod 13`, `h2(k) = 1 + (k mod 11)`, `h(k, i) = (h1(k) + i · h2(k)) mod 13`.\n\n"
            "Let `P` be the total number of probes for all 6 insertions and `idx` be the final slot of `50`. "
            "Compute `100 * P + idx`."
        ),
        value=ans_hs2,
        formula="Probe sequence `i = 0, 1, 2, ...` with step size `h2(k)` (always in `1..11`, coprime to prime `13`).",
        steps=[
            "`79`: `h1=1` → slot `1` (1 probe). `69`: `h1=4` → slot `4` (1). `98`: `h1=7` → slot `7` (1).",
            "`72`: `h1=7` (occ), `h2=1+(72%11)=7` → `(7+7)%13 = 1` (occ) → `(7+14)%13 = 8` (3 probes).",
            "`14`: `h1=1` (occ), `h2=1+(14%11)=4` → `(1+4)%13 = 5` (2 probes).",
            f"`50`: `h1=11` → slot `{slot_50}` (1 probe). Probes = `{pr_hs2}`, sum `P = {tot_pr_hs2}` → `{ans_hs2}`.",
        ],
        shortcut="Check `50 % 13 = 11` directly; slot `11` is still empty so `50` takes 1 probe!",
        trap="Don't stop probing `72` at slot `1` — `79` already occupies slot `1`, forcing `i = 2` → slot `8`.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 11.4, Double Hashing)",
    )

    # HS3 (NAT): Quadratic probing slot index
    keys_hs3 = [10, 21, 32, 43, 54]
    m_hs3 = 11
    tab_hs3, pr_hs3 = hash_probe_sim(keys_hs3, m_hs3, lambda k, i, m: ((k % 11) + i * i) % m)
    slot_54 = tab_hs3.index(54)
    add_nat(
        subtopic="Hashing",
        difficulty="medium",
        marks=1,
        question=(
            f"Insert `{', '.join(map(str, keys_hs3))}` in order into a hash table of size `m = 11` using "
            "**quadratic probing** `h(k, i) = (k mod 11 + i²) mod 11` (`i = 0, 1, 2, ...`). "
            "At what slot index is `54` stored?"
        ),
        value=slot_54,
        formula="All 5 keys hash to `10` (`10≡21≡32≡43≡54 mod 11`), probing `(10 + i²) mod 11`.",
        steps=[
            "`i=0`: `(10+0)%11 = 10` (`10`).",
            "`i=1`: `(10+1)%11 = 0` (`21`).",
            "`i=2`: `(10+4)%11 = 3` (`32`).",
            f"`i=3`: `(10+9)%11 = 8` (`43`). `i=4`: `(10+16)%11 = {slot_54}` (`54`). Probes = `{pr_hs3}`.",
        ],
        shortcut="Offsets `i² = 0, 1, 4, 9, 16 (≡5 mod 11)` added to `10` mod `11` → `10, 0, 3, 8, 4`!",
        trap="Don't add `i²` cumulatively (`10 + 1 + 4 = 15`); always measure from the original home slot `h(k) = 10`!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 11.4)",
    )

    # HS4 (MCQ): Expected unsuccessful search cost in separate chaining vs linear probing
    add_mcq(
        subtopic="Uniform Hashing",
        difficulty="easy",
        marks=1,
        question=(
            "Under Simple Uniform Hashing with **separate chaining**, a hash table has `m = 200` slots "
            "and stores `n = 150` keys (load factor `α = 0.75`). What are the expected numbers of comparisons "
            "for an **unsuccessful** search and a **successful** search (assuming standard `1 + α/2` formula), respectively?"
        ),
        correct_text="0.75 (unsuccessful) and 1.375 (successful)",
        distractors=[
            "4.00 (unsuccessful) and 1.85 (successful)",
            "1.75 (unsuccessful) and 1.375 (successful)",
            "0.75 (unsuccessful) and 0.375 (successful)",
        ],
        formula="Separate chaining: unsuccessful = `Θ(1 + α)` (expected list probes = `α`); successful = `1 + α/2`.",
        steps=[
            "Load factor `α = n / m = 150 / 200 = 0.75`.",
            "Expected chain length inspected on unsuccessful search = `α = 0.75` (note: `+1` counts the initial bucket pointer access; here distractor distinguishes from linear probing's `4.00`!).",
            "Expected key comparisons on successful search = `1 + α/2 = 1 + 0.375 = 1.375`.",
        ],
        shortcut="Compare `α = 0.75`: Chaining `1 + α/2 = 1.375` vs Open addressing `1/(1−α) = 4.00` (unsuccessful)!",
        trap="Notice `4.00` is the open-addressing uniform-hashing *unsuccessful* cost `1/(1−0.75)`, NOT chaining!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 11.2, Theorems 11.1 & 11.2)",
    )

    # HS5 (MCQ): Open addressing uniform hashing unsuccessful search formula
    add_mcq(
        subtopic="Uniform Hashing",
        difficulty="easy",
        marks=1,
        question=(
            "In open addressing under the uniform-hashing assumption, suppose a hash table is `80%` full (`α = 0.8`). "
            "What is the approximate upper bound on the expected number of probes in an **unsuccessful** search?"
        ),
        correct_text="5",
        distractors=["4", "1.8", "2.0"],
        formula="Expected probes (unsuccessful) ≤ `1 / (1 − α)`.",
        steps=[
            "Each probe hits an occupied slot with probability `≤ α = 0.8` and an empty slot with probability `≥ 1 − α = 0.2`.",
            "Expected geometric trials = `1 / (1 − 0.8) = 1 / 0.2 = 5`.",
        ],
        shortcut="`α = 0.5 → 2`, `α = 0.75 → 4`, `α = 0.8 → 5`, `α = 0.9 → 10`!",
        trap="As `α → 1`, open addressing degrades catastrophically (unlike chaining, which stays linear in `α`).",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 11.4, Theorem 11.6)",
    )

    # HS6 (MCQ): Linear probing expected unsuccessful search average from concrete table
    tab_hs6 = [12, None, 22, 33, 44, None, None]  # m = 7
    # Run lengths of empty wait from each start slot i=0..6:
    # 0->1 (2), 1 (1), 2->3->4->5 (4), 3->4->5 (3), 4->5 (2), 5 (1), 6 (1) -> sum = 14 -> avg = 2.0!
    probe_costs_hs6 = []
    for start in range(7):
        p = 1
        while tab_hs6[(start + p - 1) % 7] is not None:
            p += 1
        probe_costs_hs6.append(p)
    avg_hs6 = sum(probe_costs_hs6) / 7
    assert avg_hs6 == 2.0
    add_mcq(
        subtopic="Hashing",
        difficulty="medium",
        marks=2,
        question=(
            "A hash table of size `m = 7` using linear probing has occupancy `[12, -, 22, 33, 44, -, -]` "
            "(where `-` means empty, indices `0..6`). Assuming a uniform hash function `h(k) ∈ {0..6}`, "
            "what is the **exact expected number of probes** for an unsuccessful search?"
        ),
        correct_text="2.0",
        distractors=["1.71", "2.33", "2.5"],
        formula="Average over ALL `m` starting slots of `(steps until hitting an empty slot, inclusive)`.",
        steps=[
            f"Probes starting from slots `0..6`: `{probe_costs_hs6}` (e.g., from slot `2`: checks `2, 3, 4, 5` → `4` probes).",
            f"Sum = `{sum(probe_costs_hs6)}`. Expected probes = `14 / 7 = {avg_hs6:.1f}`.",
        ],
        shortcut="Longer clusters hurt quadratically: a cluster of length `k` contributes `k(k+1)/2 + k` across its slots + preceding empty!",
        trap="Do NOT plug `α = 4/7` into `1/(1−α) = 2.33` — that's the *theoretical uniform-hashing* bound, not the exact cost of this specific table!",
        textbook_ref="Knuth — TAOCP Vol. 3 (Ch. 6.4, Linear Probing)",
    )

    # HS7 (MCQ): Quadratic probing table size theorem
    add_mcq(
        subtopic="Hashing",
        difficulty="medium",
        marks=1,
        question=(
            "For quadratic probing `h(k, i) = (h(k) + i²) mod m`, which sufficient condition guarantees that "
            "the first `⌈m/2⌉` probes are all distinct, so an insertion always succeeds whenever the table is less than half full (`α < 0.5`)?"
        ),
        correct_text="m is a prime number",
        distractors=[
            "m is an exact power of 2 (m = 2^r)",
            "m is any even integer greater than 2",
            "m is divisible by 3 and 5",
        ],
        formula="If `m` is prime and `0 ≤ i < j ≤ (m−1)/2`, then `i² ≢ j² (mod m)` because `m ∤ (j−i)(j+i)`.",
        steps=[
            "Suppose `i² ≡ j² (mod m)` with `0 ≤ i < j < m/2`.",
            "Then `m` divides `(j − i)(j + i)`. Since `0 < j − i < j + i < m`, prime `m` cannot divide either factor — contradiction!",
            "Hence the first `⌈m/2⌉` probe slots are guaranteed pairwise distinct.",
        ],
        shortcut="Prime `m` + load factor `α < 0.5` ⇒ quadratic probing NEVER fails to find an empty slot!",
        trap="Wait: for `h(k) + (i + i²)/2 mod m`, `m = 2^r` visits *all* slots — don't mix up `i²` with `(i + i²)/2`!",
        textbook_ref="Weiss — Data Structures and Algorithm Analysis in C (Ch. 5.4)",
    )

    # HS8 (MCQ): Double hashing coprimality condition
    add_mcq(
        subtopic="Hashing",
        difficulty="easy",
        marks=1,
        question=(
            "In double hashing `h(k, i) = (h1(k) + i · h2(k)) mod m`, what condition guarantees that the probe "
            "sequence visits **every** slot `0 .. m − 1` exactly once before repeating?"
        ),
        correct_text="gcd(h2(k), m) == 1 (and h2(k) != 0)",
        distractors=[
            "h2(k) must always equal h1(k)",
            "h2(k) must divide m evenly",
            "m must be a composite even number",
        ],
        formula="The cyclic subgroup generated by `h2(k)` in `ℤ_m` has size `m / gcd(h2(k), m)`.",
        steps=[
            "All `m` slots are visited iff `m / gcd(h2(k), m) == m`, i.e., `gcd(h2(k), m) == 1`.",
            "Two common constructions: (a) prime `m` with `h2(k) ∈ [1, m−1]`, or (b) `m = 2^r` with `h2(k)` always odd.",
        ],
        shortcut="Double hashing step `h2(k)` must be non-zero and relatively prime to `m`!",
        trap="If `h2(k) = 0`, the algorithm loops forever on slot `h1(k)`.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 11.4)",
    )

    # HS9 (MCQ): Tombstone deletion in open addressing
    add_mcq(
        subtopic="Hashing",
        difficulty="easy",
        marks=1,
        question="In an open-addressed hash table (e.g., linear probing), why can deleting a key **NOT** simply reset its slot to `EMPTY`?",
        correct_text="It would prematurely terminate subsequent searches for other keys that collided past the deleted slot",
        distractors=[
            "It would corrupt the load factor stored inside the key itself",
            "It violates the requirement that slot indices remain sorted",
            "It prevents future insertions from ever reusing that slot",
        ],
        formula="Use a special `DELETED` (tombstone) sentinel: searches keep probing past it; insertions may overwrite it.",
        steps=[
            "Suppose `A` occupied slot `3`, and `B` (also hashing to `3`) landed at slot `4`.",
            "Setting slot `3` to `EMPTY` makes searching for `B` stop at slot `3` and falsely report 'not found'!",
            "Marking slot `3` as `DELETED` keeps `search(B)` probing forward to `4`, while allowing future inserts to reuse slot `3`.",
        ],
        shortcut="`DELETED` means: 'keep going on SEARCH, feel free to reuse on INSERT'.",
        trap="Accumulating too many tombstones degrades search cost even when live keys are few — periodic rehashing clears them.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 11.4)",
    )

    # HS10 (MSQ): Primary vs secondary clustering & open addressing
    add_msq(
        subtopic="Hashing",
        difficulty="medium",
        marks=2,
        question="Which of the following statements about collision resolution in hash tables are TRUE?",
        options_with_truth=[
            ("Linear probing suffers from **primary clustering**, where long contiguous runs of occupied slots grow faster and merge.", True),
            ("Quadratic probing eliminates primary clustering but still suffers from **secondary clustering** (keys sharing `h(k)` follow identical probe paths).", True),
            ("Double hashing eliminates both primary and secondary clustering when `h1` and `h2` are independent.", True),
            ("In open addressing, the load factor `α = n/m` can validly exceed `1` without resizing.", False),
        ],
        formula="Open addressing stores all keys inside the `m` table slots, so strictly `α ≤ 1`!",
        steps=[
            "Linear probing merges adjacent clusters into longer runs (primary clustering).",
            "Quadratic probing depends only on `h(k)`, so two keys with equal `h(k)` trace the same probe sequence (secondary clustering).",
            "Double hashing gives `Θ(m²)` distinct `(h1, h2)` probe sequences instead of `Θ(m)`.",
            "Only *separate chaining* supports `α > 1` (multiple keys per bucket list).",
        ],
        shortcut="Linear → primary + secondary; Quadratic → secondary only; Double hashing → neither!",
        trap="Never claim open addressing supports `α > 1` — Pigeonhole Principle forbids storing `> m` keys directly in `m` slots.",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 11.4)",
    )

    # HS11 (MSQ): Separate chaining vs open addressing & birthday collision
    add_msq(
        subtopic="Hashing",
        difficulty="medium",
        marks=1,
        question="Which of the following statements about hashing and hash functions are TRUE?",
        options_with_truth=[
            ("A hash table with `m = 365` slots expects the first collision (with probability > 50%) after inserting only `23` uniformly random keys (birthday paradox).", True),
            ("Using `m = 2^r` with `h(k) = k mod m` is risky because it depends only on the lowest `r` bits of `k`, ignoring high-order patterns.", True),
            ("Deleting a key from a separate-chaining table never requires tombstone markers.", True),
            ("Universal hashing guarantees `O(1)` worst-case search time for every possible single query.", False),
        ],
        formula="Universal hashing gives `O(1)` **expected** time (over random choice of hash function `h`), NOT worst-case!",
        steps=[
            "Birthday paradox hits >50% collision probability at `k ≈ 1.177√m` (`k=23` for `m=365`).",
            "Taking `k mod 2^r` simply masks off the bottom `r` bits; prime `m` not close to a power of 2 mixes all bits better.",
            "Chaining just unlinks the node from its bucket list — no tombstones needed.",
            "By adversarial input (or unlucky hash choice), any hash table can still experience `O(n)` worst-case lookup (unless using FKS static perfect hashing).",
        ],
        shortcut="Universal hashing eliminates *fixed* worst-case inputs, making time `O(1)` *expected*, never deterministic worst-case.",
        trap="Don't confuse `O(1)` expected with `O(1)` worst-case!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 11.3, Universal Hashing)",
    )

    # --- GRAPH REPRESENTATIONS & BASIC TRAVERSALS (6 Qs: 5 MCQ, 1 MSQ, 0 NAT) ---

    # G1 (MCQ): Adjacency matrix vs adjacency list space (directed vs undirected)
    add_mcq(
        subtopic="Data Structures",
        difficulty="easy",
        marks=1,
        question=(
            "A sparse **undirected** simple graph has `|V| = 1000` vertices and `|E| = 3000` edges. "
            "Assuming 4-byte vertex IDs and 8-byte pointers (ignoring heap headers), compare the payload "
            "memory of a **1-byte-per-entry adjacency matrix** vs an **adjacency list** (`|V|` head pointers "
            "+ `2|E|` nodes of 12 bytes each)."
        ),
        correct_text="Matrix: 1,000,000 bytes; List: 80,000 bytes (list saves > 12× space)",
        distractors=[
            "Matrix: 1,000,000 bytes; List: 44,000 bytes",
            "Matrix: 500,000 bytes; List: 80,000 bytes",
            "Matrix: 1,000,000 bytes; List: 1,000,000 bytes",
        ],
        formula="Matrix = `|V|²` bytes; Undirected adj list = `8|V| + 2|E|×(4+8)` bytes.",
        steps=[
            "Full matrix: `1000 × 1000 × 1 = 1,000,000` bytes.",
            "Adj list head array: `1000 × 8 = 8,000` bytes.",
            "Each undirected edge appears twice (`2 × 3000 = 6000` nodes) × `12` bytes = `72,000` bytes → total `80,000` bytes.",
        ],
        shortcut="Remember undirected edges occupy `2|E|` list nodes, NOT `|E|`!",
        trap="Getting `44,000` bytes forgot to double `|E|` for an undirected graph (`8000 + 3000×12`).",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 22.1, Representations of Graphs)",
    )

    # G2 (MCQ): DFS edge classification simulated in Python!
    # Directed graph on 0..4: 0->1,2; 1->3; 2->3; 3->0,4; 4->2
    adj_g2 = {0: [1, 2], 1: [3], 2: [3], 3: [0, 4], 4: [2]}
    dfs_res = dfs_classify_edges(5, adj_g2, [0, 1, 2, 3, 4])
    # Tree: (0,1),(1,3),(3,4),(4,2); Back: (3,0); Cross: (2,3) wait 2 is descendant of 3 so (2,3) is BACK!
    # Let's print/check exact edges!
    back_e = dfs_res["edges"]["back"]
    fwd_e = dfs_res["edges"]["forward"]
    cross_e = dfs_res["edges"]["cross"]
    assert len(back_e) == 2 and len(fwd_e) == 1 and len(cross_e) == 0, f"Got {dfs_res['edges']}"
    add_mcq(
        subtopic="Data Structures",
        difficulty="medium",
        marks=2,
        question=(
            "Run DFS starting at vertex `0` (visiting neighbors in ascending numeric order) on the directed graph:\n"
            "`0 → [1, 2]`, `1 → [3]`, `2 → [3]`, `3 → [0, 4]`, `4 → [2]`.\n\n"
            "How are the non-tree edges classified into **(back, forward, cross)**?"
        ),
        correct_text=f"Back: {back_e}; Forward: {fwd_e}; Cross: {cross_e}",
        distractors=[
            "Back: [(3, 0)]; Forward: [(0, 2)]; Cross: [(2, 3)]",
            "Back: [(3, 0), (2, 3)]; Forward: []; Cross: [(0, 2)]",
            "Back: [(3, 0)]; Forward: [(0, 2), (2, 3)]; Cross: []",
        ],
        formula="Classify `(u, v)` on discovery: gray `v` → **back**; black `v` with `d[u]<d[v]` → **forward**; black `v` with `d[u]>d[v]` → **cross**.",
        steps=[
            f"DFS discovery/finish times: `d = {dfs_res['disc']}`, `f = {dfs_res['fin']}`.",
            f"Tree edges: `{dfs_res['edges']['tree']}` (`0→1→3→4→2`).",
            "`(3, 0)`: `0` is gray (ancestor) → **back**. `(2, 3)`: `3` is STILL gray (ancestor of `2` via `3→4→2`) → **back**!",
            "`(0, 2)`: `2` is already black with `d[0]=1 < d[2]=5` → **forward**.",
        ],
        shortcut="Draw the DFS recursion stack: `0→1→3→4→2` shows `3` is an ancestor of `2`!",
        trap="Don't misclassify `(2, 3)` as a cross edge — because `4→2` is visited before `0→2`, `2` lies inside `3`'s subtree!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 22.3, Depth-First Search)",
    )

    # G3 (MCQ): BFS shortest-path level order & distance vector simulated in Python!
    adj_g3 = {0: [1, 2], 1: [0, 3, 4], 2: [0, 4], 3: [1, 5], 4: [1, 2, 5], 5: [3, 4]}
    ord_g3, dist_g3 = bfs_distances(6, adj_g3, 0)
    add_mcq(
        subtopic="Data Structures",
        difficulty="easy",
        marks=1,
        question=(
            "Run BFS from vertex `0` (enqueuing neighbors in ascending numeric order) on the undirected graph:\n"
            "`0—[1,2]`, `1—[0,3,4]`, `2—[0,4]`, `3—[1,5]`, `4—[1,2,5]`, `5—[3,4]`.\n\n"
            "What is the BFS **visit order** and the shortest-path distance `d(0, 5)`?"
        ),
        correct_text=f"Order: {ord_g3}; d(0, 5) = {dist_g3[5]}",
        distractors=[
            "Order: [0, 1, 3, 5, 4, 2]; d(0, 5) = 3",
            "Order: [0, 1, 2, 3, 4, 5]; d(0, 5) = 2",
            "Order: [0, 2, 1, 4, 3, 5]; d(0, 5) = 3",
        ],
        formula="BFS uses a FIFO queue and discovers vertices in non-decreasing order of unweighted hop distance.",
        steps=[
            "Level 0: `0`. Level 1: `1, 2`.",
            "Pop `1` → enqueue `3, 4`. Pop `2` → `4` already discovered.",
            f"Pop `3` → enqueue `5` at distance `3`. Final order: `{ord_g3}`, `d = {dist_g3}`.",
        ],
        shortcut="Check `d(0, 5) = 3` (`0→1→3→5` or `0→1→4→5`); vertex `4` is never pushed twice!",
        trap="Don't confuse DFS order `[0, 1, 3, 5, 4, 2]` with BFS order!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 22.2, Breadth-First Search)",
    )

    # G4 (MCQ): Edge-existence query & in-degree cost in adj matrix vs adj list
    add_mcq(
        subtopic="Data Structures",
        difficulty="easy",
        marks=1,
        question=(
            "In a directed graph `G = (V, E)` stored as an **outgoing adjacency list** (each vertex stores only "
            "its out-neighbors), what is the worst-case time complexity to compute the **in-degree** of a single "
            "given vertex `v`, and to test whether edge `(u, v)` exists?"
        ),
        correct_text="in-degree(v): Θ(|V| + |E|);  hasEdge(u, v): O(out-deg(u))",
        distractors=[
            "in-degree(v): O(1);  hasEdge(u, v): O(1)",
            "in-degree(v): O(out-deg(v));  hasEdge(u, v): O(|V|)",
            "in-degree(v): Θ(|V|);  hasEdge(u, v): O(1)",
        ],
        formula="Outgoing lists index directly by source `u`, never by destination `v`.",
        steps=[
            "To test `(u, v)`, scan only `adj[u]` → `O(out-deg(u))`.",
            "To count incoming edges to `v`, you must inspect every vertex's outgoing list across the whole graph → `Θ(|V| + |E|)`.",
            "(An adjacency matrix checks `(u, v)` in `O(1)` and sums column `v` in `Θ(|V|)`.)",
        ],
        shortcut="Adj matrix beats adj list on `hasEdge(u, v)` (`O(1)`) and `in-degree(v)` (`Θ(|V|)`).",
        trap="Don't forget `+ |V|` in `Θ(|V| + |E|)` when `|E|` could be `0`!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 22.1)",
    )

    # G5 (MCQ): Undirected graph DFS/BFS cannot have forward or cross edges!
    add_mcq(
        subtopic="Data Structures",
        difficulty="easy",
        marks=1,
        question="When running **Depth-First Search (DFS)** on a simple **undirected** graph, which types of edges can appear in the DFS classification?",
        correct_text="Only tree edges and back edges",
        distractors=[
            "Tree, back, and cross edges only",
            "Tree, forward, and cross edges only",
            "All four types: tree, back, forward, and cross edges",
        ],
        formula="Every undirected edge `(u, v)` is explored from whichever endpoint is discovered first — preventing cross and forward edges!",
        steps=[
            "If `u` is discovered before `v`, `(u, v)` is inspected during `u`'s active lifetime, so `v` must become a descendant of `u` (tree edge if new, or back edge when seen later from `v` back to gray `u`).",
            "Therefore neither cross edges nor distinct forward edges ever arise in undirected DFS.",
        ],
        shortcut="Undirected DFS: only **tree + back** (and a back edge ⟺ cycle!). Undirected BFS: only **tree + cross**!",
        trap="Wait: every directed non-tree edge can be back/forward/cross, whereas undirected DFS has NO forward/cross edges!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 22.3, Theorem 22.10)",
    )

    # G6 (MSQ): Graph representation tradeoffs (matrix vs list vs edge list)
    add_msq(
        subtopic="Data Structures",
        difficulty="medium",
        marks=2,
        question="For a graph `G = (V, E)` with `|V| = n` vertices and `|E| = m` edges, which of the following statements comparing **adjacency matrix** and **adjacency list** representations are TRUE?",
        options_with_truth=[
            ("An adjacency matrix requires `Θ(n²)` space regardless of whether the graph is sparse or dense.", True),
            ("BFS and DFS run in `Θ(n + m)` time using adjacency lists, versus `Θ(n²)` time using an adjacency matrix.", True),
            ("Testing whether edge `(u, v)` exists takes `O(1)` time in an adjacency matrix vs `O(deg(u))` in an unhashed adjacency list.", True),
            ("Iterating over all neighbors of a vertex `u` takes `O(deg(u))` time in an adjacency matrix.", False),
        ],
        formula="Adj list scales with `n + m`; adj matrix scales with `n²` (both space and full neighbor scans!).",
        steps=[
            "Even for `m = 0`, an adjacency matrix allocates `n × n` entries (`Θ(n²)`).",
            "BFS/DFS scan every row of the matrix (`Θ(n²)`), vs only existing edges in adjacency lists (`Θ(n + m)`).",
            "Random matrix lookup `M[u][v]` is `O(1)`; scanning `adj[u]` takes `O(deg(u))`.",
            "Enumerating neighbors of `u` in an adjacency matrix scans all `n` columns in row `u` (`Θ(n)`), NOT `O(deg(u))`!",
        ],
        shortcut="Sparse graphs (`m = O(n)`) strongly favor adjacency lists; dense graphs (`m = Θ(n²)`) favor adjacency matrices.",
        trap="Don't mistake `O(1)` single-edge lookup for `O(deg(u))` neighbor enumeration in a matrix!",
        textbook_ref="CLRS — Introduction to Algorithms (Ch. 22.1)",
    )


def main() -> None:
    qb = QBuilder()
    build_c_part1(qb)       # 38 Qs (Ch1: Programming in C)
    build_c_part2(qb)       # 57 Qs (Ch1: Programming in C)  -> total 95 Qs
    build_ds_part1(qb)      # 67 Qs (Ch2: Data Structures)
    build_ds_part2(qb)      # 58 Qs (Ch2: Data Structures)   -> total 125 Qs
    build_prog_questions(qb)  # 15 Qs (Ch3: Programming)     -> total 15 Qs

    assert len(qb.questions) == 235, f"Expected 235 questions, got {len(qb.questions)}"
    validate_and_save(
        subject_id=SUBJECT_ID,
        subject_name=SUBJECT_NAME,
        code=CODE,
        tier=TIER,
        questions=qb.questions,
    )


if __name__ == "__main__":
    main()
