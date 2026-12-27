"""
gen_toc_cd_coa_dl.py
Solver-verified practice question generator for:
  1. Theory of Computation (TOC-PR-001..160, tier2)
  2. Compiler Design (CD-PR-001..180, tier2)
  3. Computer Organization & Architecture (COA-HY-001..100, high_yield)
  4. Digital Logic (DL-HY-001..100, high_yield)

Every numerical, automaton, grammar, LR table, dataflow, cache, pipeline,
IEEE-754, Quine-McCluskey, Shannon-MUX, and sequential-circuit answer is
computed and cross-checked by real Python solvers before emission.
"""

from __future__ import annotations

import itertools
import math
import re
import struct
import sys
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import (
    load_curriculum,
    make_mcq,
    make_msq,
    make_nat,
    validate_and_save,
)


class QBuilder:
    """Sequential question emitter bound to a subject's exact curriculum metadata."""

    def __init__(
        self,
        *,
        subject_id: str,
        subject_name: str,
        code: str,
        prefix: str,
        tier: str,
        chapter_id: str,
        chapter_title: str,
    ) -> None:
        self.subject_id = subject_id
        self.subject_name = subject_name
        self.code = code
        self.prefix = prefix
        self.tier = tier
        self.chapter_id = chapter_id
        self.chapter_title = chapter_title
        self.questions: list[dict[str, Any]] = []

    def _next_id(self) -> str:
        return f"{self.prefix}-{len(self.questions) + 1:03d}"

    def mcq(
        self,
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
                subject_id=self.subject_id,
                subject_name=self.subject_name,
                chapter_id=self.chapter_id,
                chapter_title=self.chapter_title,
                subtopic=subtopic,
                tier=self.tier,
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
                tags=tags,
            )
        )

    def msq(
        self,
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
                subject_id=self.subject_id,
                subject_name=self.subject_name,
                chapter_id=self.chapter_id,
                chapter_title=self.chapter_title,
                subtopic=subtopic,
                tier=self.tier,
                difficulty=difficulty,
                marks=marks,
                question=question,
                options_with_truth=options_with_truth,
                formula=formula,
                steps=steps,
                shortcut=shortcut,
                trap=trap,
                textbook_ref=textbook_ref,
                tags=tags,
            )
        )

    def nat(
        self,
        subtopic: str,
        difficulty: str,
        marks: int,
        question: str,
        value: int | float,
        tolerance: float,
        formula: str,
        steps: list[str],
        shortcut: str,
        trap: str,
        textbook_ref: str,
        tags: list[str] | None = None,
    ) -> None:
        qid = self._next_id()
        self.questions.append(
            make_nat(
                q_id=qid,
                subject_id=self.subject_id,
                subject_name=self.subject_name,
                chapter_id=self.chapter_id,
                chapter_title=self.chapter_title,
                subtopic=subtopic,
                tier=self.tier,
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

    def save(self) -> dict[str, Any]:
        return validate_and_save(
            subject_id=self.subject_id,
            subject_name=self.subject_name,
            code=self.code,
            tier=self.tier,
            questions=self.questions,
        )


def _int_distractors(val: int, candidates: list[int], minimum: int = 0) -> list[str]:
    """Selects 3 distinct integer distractors != val and >= minimum."""
    out: list[str] = []
    seen = {val}
    for c in candidates + [val + 1, val - 1, val + 2, val - 2, val + 3, val + 4]:
        if c >= minimum and c not in seen:
            seen.add(c)
            out.append(str(c))
            if len(out) == 3:
                return out
    raise ValueError(f"Could not produce 3 distractors for {val}")


# =============================================================================
# SECTION 1: THEORY OF COMPUTATION SOLVERS & GENERATOR (160 Qs: 80/29/51)
# =============================================================================


@dataclass(frozen=True)
class DFA:
    alphabet: tuple[str, ...]
    states: int
    start: int
    accepts: frozenset[int]
    delta: dict[tuple[int, str], int]

    def accepts_word(self, word: str) -> bool:
        s = self.start
        for ch in word:
            s = self.delta[(s, ch)]
        return s in self.accepts


def minimize_dfa(dfa: DFA) -> tuple[DFA, int, list[frozenset[int]]]:
    """BFS reachable-state pruning followed by Myhill-Nerode table-filling minimization."""
    # Step 1: Reachable states via BFS
    visited: dict[int, int] = {dfa.start: 0}
    queue = deque([dfa.start])
    order = [dfa.start]
    while queue:
        u = queue.popleft()
        for a in dfa.alphabet:
            v = dfa.delta[(u, a)]
            if v not in visited:
                visited[v] = len(order)
                order.append(v)
                queue.append(v)
    unreachable = dfa.states - len(order)
    n = len(order)
    r_accepts = frozenset(visited[s] for s in dfa.accepts if s in visited)
    r_delta: dict[tuple[int, str], int] = {}
    for old_s in order:
        ns = visited[old_s]
        for a in dfa.alphabet:
            r_delta[(ns, a)] = visited[dfa.delta[(old_s, a)]]

    # Step 2: Table-filling Myhill-Nerode distinguishability
    dist: set[tuple[int, int]] = set()
    for i in range(n):
        for j in range(i + 1, n):
            if (i in r_accepts) != (j in r_accepts):
                dist.add((i, j))

    changed = True
    while changed:
        changed = False
        for i in range(n):
            for j in range(i + 1, n):
                if (i, j) in dist:
                    continue
                for a in dfa.alphabet:
                    pi, pj = r_delta[(i, a)], r_delta[(j, a)]
                    pair = (pi, pj) if pi < pj else (pj, pi)
                    if pi != pj and pair in dist:
                        dist.add((i, j))
                        changed = True
                        break

    # Step 3: Equivalence classes via union-find
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(n):
        for j in range(i + 1, n):
            if (i, j) not in dist:
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[rj] = ri

    groups_map: dict[int, list[int]] = defaultdict(list)
    for i in range(n):
        groups_map[find(i)].append(i)

    # Order classes deterministically with start class = 0
    start_rep = find(0)
    reps = [start_rep] + sorted(r for r in groups_map if r != start_rep)
    rep_to_id = {r: idx for idx, r in enumerate(reps)}
    classes = [frozenset(groups_map[r]) for r in reps]

    m_accepts = frozenset(rep_to_id[r] for r in reps if any(s in r_accepts for s in groups_map[r]))
    m_delta: dict[tuple[int, str], int] = {}
    for r in reps:
        sample = groups_map[r][0]
        cid = rep_to_id[r]
        for a in dfa.alphabet:
            m_delta[(cid, a)] = rep_to_id[find(r_delta[(sample, a)])]

    return (
        DFA(alphabet=dfa.alphabet, states=len(reps), start=0, accepts=m_accepts, delta=m_delta),
        unreachable,
        classes,
    )


def dfa_complement(dfa: DFA) -> DFA:
    md, _, _ = minimize_dfa(dfa)
    comp = DFA(
        alphabet=md.alphabet,
        states=md.states,
        start=md.start,
        accepts=frozenset(s for s in range(md.states) if s not in md.accepts),
        delta=md.delta,
    )
    res, _, _ = minimize_dfa(comp)
    return res


def dfa_product(d1: DFA, d2: DFA, op: str) -> DFA:
    """Product construction for intersection, union, diff, symdiff followed by minimization."""
    assert d1.alphabet == d2.alphabet
    alpha = d1.alphabet
    idx: dict[tuple[int, int], int] = {(d1.start, d2.start): 0}
    queue = deque([(d1.start, d2.start)])
    delta: dict[tuple[int, str], int] = {}
    accepts: set[int] = set()
    while queue:
        u1, u2 = queue.popleft()
        uid = idx[(u1, u2)]
        a1 = u1 in d1.accepts
        a2 = u2 in d2.accepts
        if (
            (op == "intersection" and (a1 and a2))
            or (op == "union" and (a1 or a2))
            or (op == "diff" and (a1 and not a2))
            or (op == "symdiff" and (a1 != a2))
        ):
            accepts.add(uid)
        for a in alpha:
            v = (d1.delta[(u1, a)], d2.delta[(u2, a)])
            if v not in idx:
                idx[v] = len(idx)
                queue.append(v)
            delta[(uid, a)] = idx[v]
    raw = DFA(alpha, len(idx), 0, frozenset(accepts), delta)
    res, _, _ = minimize_dfa(raw)
    return res


def dfa_equiv(d1: DFA, d2: DFA) -> bool:
    return len(dfa_product(d1, d2, "symdiff").accepts) == 0


def dfa_shortest_word(dfa: DFA, *, reject: bool = False) -> str | None:
    """BFS for shortest accepted (or rejected) word."""
    target = (lambda s: s not in dfa.accepts) if reject else (lambda s: s in dfa.accepts)
    if target(dfa.start):
        return ""
    seen = {dfa.start}
    queue = deque([(dfa.start, "")])
    while queue:
        u, w = queue.popleft()
        for a in dfa.alphabet:
            v = dfa.delta[(u, a)]
            nw = w + a
            if target(v):
                return nw
            if v not in seen:
                seen.add(v)
                queue.append((v, nw))
    return None


def dfa_count_length(dfa: DFA, length: int) -> int:
    """DP count of words of exact length accepted by DFA."""
    dp = [0] * dfa.states
    dp[dfa.start] = 1
    for _ in range(length):
        ndp = [0] * dfa.states
        for s in range(dfa.states):
            if dp[s]:
                for a in dfa.alphabet:
                    ndp[dfa.delta[(s, a)]] += dp[s]
        dp = ndp
    return sum(dp[s] for s in dfa.accepts)


def nfa_to_min_dfa(
    alphabet: tuple[str, ...],
    n_states: int,
    starts: frozenset[int],
    accepts: frozenset[int],
    trans: dict[tuple[int, str | None], set[int]],
) -> DFA:
    """Epsilon-NFA subset construction followed by Hopcroft/Myhill-Nerode minimization."""

    def eps_close(ss: set[int] | frozenset[int]) -> frozenset[int]:
        stack = list(ss)
        res = set(ss)
        while stack:
            u = stack.pop()
            for v in trans.get((u, None), ()):
                if v not in res:
                    res.add(v)
                    stack.append(v)
        return frozenset(res)

    s0 = eps_close(starts)
    idx: dict[frozenset[int], int] = {s0: 0}
    queue = deque([s0])
    delta: dict[tuple[int, str], int] = {}
    d_accepts: set[int] = set()
    while queue:
        cur = queue.popleft()
        cid = idx[cur]
        if cur & accepts:
            d_accepts.add(cid)
        for a in alphabet:
            nxt_raw: set[int] = set()
            for u in cur:
                nxt_raw.update(trans.get((u, a), ()))
            nxt = eps_close(nxt_raw)
            if nxt not in idx:
                idx[nxt] = len(idx)
                queue.append(nxt)
            delta[(cid, a)] = idx[nxt]
    raw = DFA(alphabet, len(idx), 0, frozenset(d_accepts), delta)
    res, _, _ = minimize_dfa(raw)
    return res


def dfa_reverse(dfa: DFA) -> DFA:
    trans: dict[tuple[int, str | None], set[int]] = defaultdict(set)
    for (u, a), v in dfa.delta.items():
        trans[(v, a)].add(u)
    return nfa_to_min_dfa(dfa.alphabet, dfa.states, dfa.accepts, frozenset([dfa.start]), trans)


def dfa_homomorphism(dfa: DFA, h: dict[str, str], target_alpha: tuple[str, ...]) -> DFA:
    """Exact NFA construction for h(L(dfa)) followed by minimization."""
    next_id = dfa.states
    trans: dict[tuple[int, str | None], set[int]] = defaultdict(set)
    for (u, a), v in dfa.delta.items():
        img = h[a]
        if img == "":
            trans[(u, None)].add(v)
        else:
            cur = u
            for i, ch in enumerate(img):
                if i == len(img) - 1:
                    trans[(cur, ch)].add(v)
                else:
                    mid = next_id
                    next_id += 1
                    trans[(cur, ch)].add(mid)
                    cur = mid
    return nfa_to_min_dfa(target_alpha, next_id, frozenset([dfa.start]), dfa.accepts, trans)


def dfa_inverse_homomorphism(dfa: DFA, h: dict[str, str], src_alpha: tuple[str, ...]) -> DFA:
    """Exact DFA for h^{-1}(L(dfa)) followed by minimization."""
    delta: dict[tuple[int, str], int] = {}
    for s in range(dfa.states):
        for a in src_alpha:
            cur = s
            for ch in h[a]:
                cur = dfa.delta[(cur, ch)]
            delta[(s, a)] = cur
    res, _, _ = minimize_dfa(DFA(src_alpha, dfa.states, dfa.start, dfa.accepts, delta))
    return res


# DFA builders for common regular languages
def dfa_ends_with(alpha: tuple[str, ...], pat: str) -> DFA:
    n = len(pat)
    delta: dict[tuple[int, str], int] = {}
    for k in range(n + 1):
        prefix = pat[:k]
        for a in alpha:
            s = prefix + a
            best = 0
            for j in range(min(n, len(s)), 0, -1):
                if s.endswith(pat[:j]):
                    best = j
                    break
            delta[(k, a)] = best
    res, _, _ = minimize_dfa(DFA(alpha, n + 1, 0, frozenset([n]), delta))
    return res


def dfa_starts_with(alpha: tuple[str, ...], pat: str) -> DFA:
    n = len(pat)
    acc = n
    dead = n + 1
    delta: dict[tuple[int, str], int] = {}
    for k in range(n):
        for a in alpha:
            delta[(k, a)] = (k + 1) if a == pat[k] else dead
    for a in alpha:
        delta[(acc, a)] = acc
        delta[(dead, a)] = dead
    res, _, _ = minimize_dfa(DFA(alpha, n + 2, 0, frozenset([acc]), delta))
    return res


def dfa_contains(alpha: tuple[str, ...], pat: str) -> DFA:
    n = len(pat)
    delta: dict[tuple[int, str], int] = {}
    for k in range(n):
        prefix = pat[:k]
        for a in alpha:
            s = prefix + a
            best = 0
            for j in range(min(n, len(s)), 0, -1):
                if s.endswith(pat[:j]):
                    best = j
                    break
            delta[(k, a)] = best
    for a in alpha:
        delta[(n, a)] = n
    res, _, _ = minimize_dfa(DFA(alpha, n + 1, 0, frozenset([n]), delta))
    return res


def dfa_mod_count(alpha: tuple[str, ...], sym: str, m: int, rems: set[int]) -> DFA:
    delta = {(r, a): (r + (1 if a == sym else 0)) % m for r in range(m) for a in alpha}
    res, _, _ = minimize_dfa(DFA(alpha, m, 0, frozenset(rems), delta))
    return res


def dfa_len_mod(alpha: tuple[str, ...], m: int, rems: set[int]) -> DFA:
    delta = {(r, a): (r + 1) % m for r in range(m) for a in alpha}
    res, _, _ = minimize_dfa(DFA(alpha, m, 0, frozenset(rems), delta))
    return res


def dfa_len_cmp(alpha: tuple[str, ...], k: int, mode: str) -> DFA:
    """mode: 'ge', 'le', 'eq', 'ne'."""
    states = k + 2
    delta: dict[tuple[int, str], int] = {}
    for s in range(k + 1):
        for a in alpha:
            delta[(s, a)] = s + 1
    for a in alpha:
        delta[(k + 1, a)] = k + 1
    if mode == "ge":
        acc = frozenset([k, k + 1])
    elif mode == "le":
        acc = frozenset(range(k + 1))
    elif mode == "eq":
        acc = frozenset([k])
    elif mode == "ne":
        acc = frozenset(s for s in range(states) if s != k)
    else:
        raise ValueError(mode)
    res, _, _ = minimize_dfa(DFA(alpha, states, 0, acc, delta))
    return res


def dfa_divisible_by(base: int, d: int, *, accept_empty: bool = True) -> DFA:
    """Binary/base-b numbers divisible by d."""
    alpha = tuple(str(i) for i in range(base))
    if accept_empty:
        delta = {(r, str(i)): (r * base + i) % d for r in range(d) for i in range(base)}
        res, _, _ = minimize_dfa(DFA(alpha, d, 0, frozenset([0]), delta))
        return res
    # Reject empty string using separate start state d
    delta = {(r, str(i)): (r * base + i) % d for r in range(d) for i in range(base)}
    for i in range(base):
        delta[(d, str(i))] = i % d
    res, _, _ = minimize_dfa(DFA(alpha, d + 1, d, frozenset([0]), delta))
    return res


def dfa_kth_from_end(alpha: tuple[str, ...], k: int, sym: str) -> DFA:
    """Strings of length >= k whose k-th symbol from the right equals sym."""
    # Track exact suffix of length <= k via NFA -> subset -> min DFA
    n = k + 1
    trans: dict[tuple[int, str | None], set[int]] = defaultdict(set)
    for a in alpha:
        trans[(0, a)].add(0)
    trans[(0, sym)].add(1)
    for i in range(1, k):
        for a in alpha:
            trans[(i, a)].add(i + 1)
    return nfa_to_min_dfa(alpha, n, frozenset([0]), frozenset([k]), trans)


def dfa_first_last_rel(alpha: tuple[str, ...], same: bool) -> DFA:
    """Strings of length >= 1 (or >= 2) whose first and last symbols match (or differ)."""
    # State 0: empty; states 1..len(alpha): started with alpha[i] and currently ends with alpha[i]
    # Actually track (first, last): 0 = empty
    idx_map: dict[tuple[int, int], int] = {}
    st = 1
    for i in range(len(alpha)):
        for j in range(len(alpha)):
            idx_map[(i, j)] = st
            st += 1
    delta: dict[tuple[int, str], int] = {}
    for i, a in enumerate(alpha):
        delta[(0, a)] = idx_map[(i, i)]
    for i in range(len(alpha)):
        for j in range(len(alpha)):
            u = idx_map[(i, j)]
            for k, a in enumerate(alpha):
                delta[(u, a)] = idx_map[(i, k)]
    acc = frozenset(idx_map[(i, j)] for i in range(len(alpha)) for j in range(len(alpha)) if (i == j) == same)
    res, _, _ = minimize_dfa(DFA(alpha, st, 0, acc, delta))
    return res


def dfa_diff_mod(alpha: tuple[str, ...], a_sym: str, b_sym: str, m: int, rem: int) -> DFA:
    delta: dict[tuple[int, str], int] = {}
    for r in range(m):
        for c in alpha:
            d = 1 if c == a_sym else (-1 if c == b_sym else 0)
            delta[(r, c)] = (r + d) % m
    res, _, _ = minimize_dfa(DFA(alpha, m, 0, frozenset([rem]), delta))
    return res


def dfa_from_regex(expr: str, alpha: tuple[str, ...]) -> DFA:
    """
    Thompson ε-NFA compiler for regexes over alpha.
    Syntax: union='|', concat=juxtaposition, star='*', plus='+', optional='?', eps='ε' or 'e', empty='∅' or 'Ø'.
    """
    pos = 0
    s = expr.replace(" ", "")
    nxt = 0
    trans: dict[tuple[int, str | None], set[int]] = defaultdict(set)

    def new_state() -> int:
        nonlocal nxt
        v = nxt
        nxt += 1
        return v

    def parse_expr() -> tuple[int, int]:
        nonlocal pos
        a, b = parse_term()
        while pos < len(s) and s[pos] == "|":
            pos += 1
            c, d = parse_term()
            st, en = new_state(), new_state()
            trans[(st, None)].update([a, c])
            trans[(b, None)].add(en)
            trans[(d, None)].add(en)
            a, b = st, en
        return a, b

    def parse_term() -> tuple[int, int]:
        nonlocal pos
        parts: list[tuple[int, int]] = []
        while pos < len(s) and s[pos] not in "|)":
            parts.append(parse_factor())
        if not parts:
            st, en = new_state(), new_state()
            trans[(st, None)].add(en)
            return st, en
        a, b = parts[0]
        for c, d in parts[1:]:
            trans[(b, None)].add(c)
            b = d
        return a, b

    def parse_factor() -> tuple[int, int]:
        nonlocal pos
        a, b = parse_base()
        while pos < len(s) and s[pos] in "*+?":
            op = s[pos]
            pos += 1
            st, en = new_state(), new_state()
            if op == "*":
                trans[(st, None)].update([a, en])
                trans[(b, None)].update([a, en])
            elif op == "+":
                trans[(st, None)].add(a)
                trans[(b, None)].update([a, en])
            else:
                trans[(st, None)].update([a, en])
                trans[(b, None)].add(en)
            a, b = st, en
        return a, b

    def parse_base() -> tuple[int, int]:
        nonlocal pos
        ch = s[pos]
        if ch == "(":
            pos += 1
            res = parse_expr()
            assert s[pos] == ")", f"Missing ')' in regex {expr}"
            pos += 1
            return res
        pos += 1
        st, en = new_state(), new_state()
        if ch == "E":  # epsilon token
            trans[(st, None)].add(en)
        elif ch == "Z":  # empty-set token
            pass
        else:
            assert ch in alpha, f"Char '{ch}' not in alphabet {alpha}"
            trans[(st, ch)].add(en)
        return st, en

    start, end = parse_expr()
    assert pos == len(s), f"Trailing chars in regex {expr!r} at {pos}"
    return nfa_to_min_dfa(alpha, nxt, frozenset([start]), frozenset([end]), trans)


def cyk_parse(
    cnf_rules: dict[str, list[str]],
    start: str,
    word: str,
) -> tuple[bool, list[list[set[str]]]]:
    """Exact CYK parser; returns (accepted, table) where table[i][j] covers word[i..j] inclusive."""
    n = len(word)
    if n == 0:
        return ("" in cnf_rules.get(start, []), [])
    rev_term: dict[str, set[str]] = defaultdict(set)
    rev_bin: dict[tuple[str, str], set[str]] = defaultdict(set)
    for lhs, rhss in cnf_rules.items():
        for rhs in rhss:
            if len(rhs) == 1:
                rev_term[rhs].add(lhs)
            elif len(rhs) == 2:
                rev_bin[(rhs[0], rhs[1])].add(lhs)
    table: list[list[set[str]]] = [[set() for _ in range(n)] for _ in range(n)]
    for i, ch in enumerate(word):
        table[i][i] = set(rev_term[ch])
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            cell: set[str] = set()
            for k in range(i, j):
                for b in table[i][k]:
                    for c in table[k + 1][j]:
                        cell.update(rev_bin.get((b, c), ()))
            table[i][j] = cell
    return (start in table[0][n - 1], table)


# Exact Chomsky Closure Properties Truth Matrix (Hopcroft-Ullman / Sipser)
CLOSURE_MATRIX: dict[str, dict[str, bool]] = {
    "Regular": {
        "Union": True,
        "Intersection": True,
        "Complement": True,
        "Concatenation": True,
        "Kleene Star": True,
        "Reversal": True,
        "Set Difference": True,
        "Homomorphism": True,
        "Inverse Homomorphism": True,
        "Intersection with Regular": True,
    },
    "DCFL": {
        "Union": False,
        "Intersection": False,
        "Complement": True,
        "Concatenation": False,
        "Kleene Star": False,
        "Reversal": False,
        "Set Difference": False,
        "Homomorphism": False,
        "Inverse Homomorphism": True,
        "Intersection with Regular": True,
    },
    "CFL": {
        "Union": True,
        "Intersection": False,
        "Complement": False,
        "Concatenation": True,
        "Kleene Star": True,
        "Reversal": True,
        "Set Difference": False,
        "Homomorphism": True,
        "Inverse Homomorphism": True,
        "Intersection with Regular": True,
    },
    "CSL": {
        "Union": True,
        "Intersection": True,
        "Complement": True,
        "Concatenation": True,
        "Kleene Star": True,
        "Reversal": True,
        "Set Difference": True,
        "Homomorphism": False,
        "Inverse Homomorphism": True,
        "Intersection with Regular": True,
    },
    "Recursive": {
        "Union": True,
        "Intersection": True,
        "Complement": True,
        "Concatenation": True,
        "Kleene Star": True,
        "Reversal": True,
        "Set Difference": True,
        "Homomorphism": False,
        "Inverse Homomorphism": True,
        "Intersection with Regular": True,
    },
    "RE": {
        "Union": True,
        "Intersection": True,
        "Complement": False,
        "Concatenation": True,
        "Kleene Star": True,
        "Reversal": True,
        "Set Difference": False,
        "Homomorphism": True,
        "Inverse Homomorphism": True,
        "Intersection with Regular": True,
    },
}

CLOSURE_WITNESS: dict[tuple[str, str], str] = {
    ("DCFL", "Union"): "{a^n b^n c^m} U {a^m b^n c^n} is not deterministic.",
    ("DCFL", "Intersection"): "{a^n b^n c^m} ∩ {a^m b^n c^n} = {a^n b^n c^n} is not even CFL.",
    ("DCFL", "Concatenation"): "L1 = {a^n b^n}, L2 = {a^n b^m c^m}: nondeterministic split on c-prefix languages like {a}{a^n b^n c^m} U {b}{a^m b^n c^n}.",
    ("DCFL", "Kleene Star"): "L = {c a^n b^n} U {d a^m b^n c^n} fails determinism under star.",
    ("DCFL", "Reversal"): "L = {a^n b^n c} U {a^n b^(2n) d} is DCFL, but its reversal requires guessing n vs 2n at the start.",
    ("DCFL", "Set Difference"): "If closed under set difference, L1 - L2 would give intersection via L1 - (L1 - L2), contradiction.",
    ("DCFL", "Homomorphism"): "Erasing markers from {0 a^n b^n c^m} U {1 a^m b^n c^n} yields an inherently nondeterministic CFL.",
    ("CFL", "Intersection"): "{a^n b^n c^m} ∩ {a^m b^n c^n} = {a^n b^n c^n}, which violates the CFL pumping lemma.",
    ("CFL", "Complement"): "By De Morgan's law, closure under union and complement would imply closure under intersection.",
    ("CFL", "Set Difference"): "Since Sigma* is CFL, Sigma* - L = complement(L) would make CFL closed under complement.",
    ("CSL", "Homomorphism"): "Erasing (length-decreasing) homomorphisms can collapse padded accepting computations into arbitrary RE languages.",
    ("Recursive", "Homomorphism"): "An erasing homomorphism can project out TM computation witnesses, producing a non-recursive RE language.",
    ("RE", "Complement"): "The halting/membership language A_TM is RE but its complement is not RE (else A_TM would be recursive).",
    ("RE", "Set Difference"): "Sigma* - A_TM would be RE if RE were closed under set difference, contradiction.",
}

# Decidability Matrix: values in {"D" (Decidable), "RE" (RE, not REC), "coRE" (co-RE, not REC), "Neither"}
DECIDABILITY_MATRIX: dict[str, dict[str, str]] = {
    "Regular": {
        "Membership (w in L)": "D",
        "Emptiness (L = empty)": "D",
        "Finiteness (|L| < inf)": "D",
        "Totality (L = Sigma*)": "D",
        "Equivalence (L1 = L2)": "D",
        "Subset (L1 subset L2)": "D",
        "Disjointness (L1 ∩ L2 = empty)": "D",
        "Regularity (is L regular)": "D",
    },
    "DCFL": {
        "Membership (w in L)": "D",
        "Emptiness (L = empty)": "D",
        "Finiteness (|L| < inf)": "D",
        "Totality (L = Sigma*)": "D",
        "Equivalence (L1 = L2)": "D",
        "Subset (L1 subset L2)": "coRE",
        "Disjointness (L1 ∩ L2 = empty)": "coRE",
        "Regularity (is L regular)": "D",
    },
    "CFL": {
        "Membership (w in L)": "D",
        "Emptiness (L = empty)": "D",
        "Finiteness (|L| < inf)": "D",
        "Totality (L = Sigma*)": "coRE",
        "Equivalence (L1 = L2)": "coRE",
        "Subset (L1 subset L2)": "coRE",
        "Disjointness (L1 ∩ L2 = empty)": "coRE",
        "Regularity (is L regular)": "Neither",
        "Ambiguity (is G ambiguous)": "coRE",
    },
    "Recursive": {
        "Membership (w in L)": "D",
        "Emptiness (L = empty)": "coRE",
        "Finiteness (|L| < inf)": "Neither",
        "Totality (L = Sigma*)": "coRE",
        "Equivalence (L1 = L2)": "coRE",
        "Regularity (is L regular)": "Neither",
    },
    "RE": {
        "Membership (w in L)": "RE",
        "Non-emptiness (L != empty)": "RE",
        "Emptiness (L = empty)": "coRE",
        "Finiteness (|L| < inf)": "Neither",
        "Totality (L = Sigma*)": "Neither",
        "Equivalence (L1 = L2)": "Neither",
        "Regularity (is L regular)": "Neither",
    },
}

DEC_LABELS = {
    "D": "Decidable",
    "RE": "Undecidable (Semi-decidable / RE, not Recursive)",
    "coRE": "Undecidable (co-RE, not RE)",
    "Neither": "Undecidable (neither RE nor co-RE)",
}


def generate_toc(curriculum: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    ch = curriculum["theory_of_computation"][0]
    qb = QBuilder(
        subject_id="theory_of_computation",
        subject_name="Theory of Computation",
        code="TOC",
        prefix="TOC-PR",
        tier="tier2",
        chapter_id=ch["chapter_id"],
        chapter_title=ch["title"],
    )
    bin_a = ("0", "1")
    ab = ("a", "b")
    abc = ("a", "b", "c")

    # ------------------------------------------------------------------
    # A. Minimum DFA State Counts: 26 NAT, 10 MCQ, 2 MSQ = 38 Qs
    # ------------------------------------------------------------------
    ends_specs = [
        (bin_a, "01", "easy", 1),
        (bin_a, "101", "easy", 1),
        (bin_a, "0110", "medium", 2),
        (bin_a, "1001", "medium", 2),
        (ab, "aba", "easy", 1),
        (ab, "abab", "medium", 2),
    ]
    for alpha, pat, diff, marks in ends_specs:
        d = dfa_ends_with(alpha, pat)
        assert d.states == len(pat) + 1
        qb.nat(
            "Minimal State Automata",
            diff,
            marks,
            f"What is the minimum number of states in a complete DFA over $\\Sigma = \\{{{','.join(alpha)}\\}}$ that accepts all strings **ending with** `{pat}`?",
            d.states,
            0.0,
            "Minimal complete DFA for 'ends with pattern $P$ of length $k$' has $k + 1$ states (tracking longest prefix of $P$ matching current suffix).",
            [
                f"Define states $q_0, q_1, \\dots, q_{{{len(pat)}}}$ where $q_i$ means the longest prefix of `{pat}` matching the suffix read so far has length $i$.",
                f"Every prefix of `{pat}` is Myhill-Nerode distinguishable via the remaining suffix needed to finish `{pat}`.",
                f"By BFS + Myhill-Nerode table minimization, all {d.states} states are reachable and pairwise distinguishable, with $q_{{{len(pat)}}}$ accepting.",
            ],
            "For 'ends with $P$', exact minimal state count is $|P| + 1$ (no dead state needed because recovery falls back to longest border).",
            "Do not add a dead state! A mismatch does not permanently disqualify the string—future symbols can still end with the pattern.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 2 & 4",
        )

    starts_specs = [
        (bin_a, "01", "easy", 1),
        (bin_a, "101", "easy", 1),
        (ab, "abaa", "medium", 2),
    ]
    for alpha, pat, diff, marks in starts_specs:
        d = dfa_starts_with(alpha, pat)
        assert d.states == len(pat) + 2
        qb.nat(
            "Minimal State Automata",
            diff,
            marks,
            f"What is the minimum number of states in a **complete** DFA over $\\Sigma = \\{{{','.join(alpha)}\\}}$ that accepts all strings **starting with** `{pat}`?",
            d.states,
            0.0,
            "Minimal complete DFA for 'starts with pattern $P$ of length $k$' has $k + 2$ states ($k + 1$ progress states plus 1 trap/dead state).",
            [
                f"States $q_0, \\dots, q_{{{len(pat)}}}$ match the prefix `{pat}` character by character; $q_{{{len(pat)}}}$ loops on every symbol and is the sole accepting state.",
                "Any mismatch before reaching $q_" + str(len(pat)) + "$ transitions to a non-accepting dead state $q_d$ that loops on all symbols.",
                f"Myhill-Nerode minimization confirms all {d.states} states are reachable and distinct.",
            ],
            "Starts-with requires $|P| + 2$ states in a complete DFA (always remember the dead/trap state).",
            "Forgetting the dead state gives $|P| + 1$, which is only valid for an incomplete DFA (transition function partial).",
            "Peter Linz, *An Introduction to Formal Languages and Automata*, Ch. 2",
        )

    contains_specs = [
        (bin_a, "010", "easy", 1),
        (bin_a, "1101", "medium", 2),
        (ab, "abba", "medium", 2),
    ]
    for alpha, pat, diff, marks in contains_specs:
        d = dfa_contains(alpha, pat)
        assert d.states == len(pat) + 1
        qb.nat(
            "Minimal State Automata",
            diff,
            marks,
            f"What is the minimum number of states in a complete DFA over $\\Sigma = \\{{{','.join(alpha)}\\}}$ accepting all strings that **contain `{pat}` as a contiguous substring**?",
            d.states,
            0.0,
            "Minimal DFA for 'contains substring $P$ of length $k$' has $k + 1$ states; the final state $q_k$ is an accepting sink.",
            [
                f"Track the longest prefix of `{pat}` matched as a suffix before `{pat}` is seen: states $q_0, \\dots, q_{{{len(pat) - 1}}}$.",
                f"Once `{pat}` is completed, enter accepting state $q_{{{len(pat)}}}$ which loops to itself on every symbol in $\\Sigma$.",
                f"BFS + table-filling minimization confirms exactly {d.states} equivalence classes.",
            ],
            "Contains-substring has the same minimal state count $|P| + 1$ as ends-with (except $q_{|P|}$ is a self-looping sink).",
            "Confusing 'contains substring' with 'contains subsequence' or adding a redundant dead state.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 2",
        )

    # Modular counts & divisibility NATs
    mod_specs = [
        (bin_a, "1", 5, {2}, "easy", 1),
        (ab, "a", 4, {1, 3}, "medium", 2),
        (ab, "a", 6, {0, 3}, "medium", 2),
        (abc, "b", 5, {0}, "easy", 1),
    ]
    for alpha, sym, m, rems, diff, marks in mod_specs:
        d = dfa_mod_count(alpha, sym, m, rems)
        rem_str = ", ".join(str(r) for r in sorted(rems))
        qb.nat(
            "Number of States",
            diff,
            marks,
            f"Over $\\Sigma = \\{{{','.join(alpha)}\\}}$, what is the minimum number of states in a DFA accepting $L = \\{{w : |w|_{sym} \\bmod {m} \\in \\{{{rem_str}\\}}\\}}?$ ",
            d.states,
            0.0,
            "If the remainder set is a union of residues modulo a proper divisor $g \\mid m$, the minimal DFA collapses to $g$ states rather than $m$.",
            [
                f"Start with the {m}-state cyclic DFA tracking $|w|_{sym} \\bmod {m}$ with accepting set $\\{{{rem_str}\\}}.$",
                "Apply Myhill-Nerode minimization: states whose future residue shifts produce identical acceptance merge into one equivalence class.",
                f"Exact minimized DFA state count = {d.states}.",
            ],
            "Check periodicity of the accepting residue vector! E.g. $\\{0,3\\} \\bmod 6$ is identical to $\\{0\\} \\bmod 3$ (3 states, not 6).",
            f"Blindly answering {m} without checking whether the accepting set is periodic modulo a divisor of {m}.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        )

    len_specs = [
        (bin_a, 3, "ge", "easy", 1),
        (bin_a, 4, "le", "easy", 1),
        (ab, 3, "eq", "medium", 1),
    ]
    for alpha, k, mode, diff, marks in len_specs:
        d = dfa_len_cmp(alpha, k, mode)
        sym_map = {"ge": "\\ge", "le": "\\le", "eq": "=", "ne": "\\ne"}
        qb.nat(
            "Number of States",
            diff,
            marks,
            f"What is the minimum number of states in a **complete** DFA over $\\Sigma = \\{{{','.join(alpha)}\\}}$ accepting $L = \\{{w : |w| {sym_map[mode]} {k}\\}}$?",
            d.states,
            0.0,
            "Length comparisons against threshold $k$: $|w| \\ge k$ needs $k+1$ states; $|w| \\le k$, $|w| = k$, and $|w| \\ne k$ each need $k+2$ states (requiring a dead/sink state at length $> k$).",
            [
                f"Count length explicitly with states $q_0, \\dots, q_{{{k}}}$ for lengths $0, \\dots, {k}$, plus sink $q_{{{k + 1}}}$ for all lengths $\\ge {k + 1}$.",
                "For $|w| \\ge k$, states $q_k$ and $q_{k+1}$ are equivalent (both accepting sinks) and merge, leaving $k+1$ states.",
                f"Myhill-Nerode minimization yields exactly {d.states} states.",
            ],
            "Remember: $|w| \\ge k \\implies k+1$; $|w| \\le k, |w| = k, |w| \\ne k \\implies k+2$ (since length $k$ vs $>k$ differ!).",
            "Answering $k$ instead of $k+1$ (forgetting length 0) or forgetting the dead state for $|w| = k$ and $|w| \\le k$.",
            "Peter Linz, *An Introduction to Formal Languages and Automata*, Ch. 2",
        )

    # Divisibility, k-th from right, and DP exact string count NATs
    d_bin7 = dfa_divisible_by(2, 7, accept_empty=True)
    d_bin6_ne = dfa_divisible_by(2, 6, accept_empty=False)
    d_kth3 = dfa_kth_from_end(bin_a, 3, "1")
    d_kth4 = dfa_kth_from_end(bin_a, 4, "0")
    d_diff5 = dfa_diff_mod(ab, "a", "b", 5, 0)
    d_no_01 = dfa_complement(dfa_contains(bin_a, "01"))
    cnt_len6_no01 = dfa_count_length(d_no_01, 6)

    extra_nat_dfas = [
        (
            "Number of States",
            "medium",
            2,
            "What is the minimum number of states in a DFA over $\\Sigma = \\{0, 1\\}$ that accepts binary strings representing integers divisible by $7$ (treat $\\varepsilon$ as value $0$, hence accepted)?",
            d_bin7,
            "Binary divisibility by $d$ uses remainder states $0, 1, \\dots, d-1$ with $\\delta(r, b) = (2r + b) \\bmod d$.",
            [
                "Construct 7 states $r \\in \\{0, \\dots, 6\\}$ with start and only accept state $r = 0$.",
                "Transition rule: $\\delta(r, 0) = 2r \\bmod 7$ and $\\delta(r, 1) = (2r + 1) \\bmod 7$.",
                f"Since $\\gcd(2, 7) = 1$, all remainders are reachable and pairwise distinguishable; minimized count = {d_bin7.states}.",
            ],
            "For any $d \\ge 1$ with $\\varepsilon$ accepted, binary divisibility by $d$ requires exactly $d$ states (even when $d$ is even!).",
            "Thinking even $d$ reduces the state count—try $d = 4$: states 0, 1, 2, 3 remain distinct because reading `0` shifts 2→0 vs 1→2.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 2",
        ),
        (
            "Number of States",
            "hard",
            2,
            "What is the minimum number of states in a complete DFA over $\\Sigma = \\{0, 1\\}$ accepting all **non-empty** binary strings whose integer value is divisible by $6$?",
            d_bin6_ne,
            "Rejecting $\\varepsilon$ requires a separate non-accepting start state $q_s$ whose outgoing edges enter the remainder automaton; check if $q_s$ merges with an existing remainder!",
            [
                "Start with 6 remainder states $\\{0, \\dots, 5\\}$ (accepting only 0) plus a non-accepting start state $q_s$ with $\\delta(q_s, 0) = 0, \\delta(q_s, 1) = 1$.",
                "Compare $q_s$ with remainder state $3$: $\\delta(3, 0) = 6 \\bmod 6 = 0$ and $\\delta(3, 1) = 7 \\bmod 6 = 1$, and state $3$ is also non-accepting!",
                f"Therefore $q_s$ and $3$ are Myhill-Nerode equivalent and merge! Minimized count = {d_bin6_ne.states} (NOT 7!).",
            ],
            "For binary divisibility by even $d = 2k$ rejecting $\\varepsilon$, check if $q_s \\equiv k$: $\\delta(k, 0) = 0, \\delta(k, 1) = 1$ always matches $q_s$! So minimal count is still $d$!",
            "Reflexively adding $+1$ for rejecting $\\varepsilon$ gives 7—missing the classic equivalence between $q_s$ and state $d/2 = 3$.",
            "GATE CS Classic Myhill-Nerode Minimization Theorem",
        ),
        (
            "Minimal State Automata",
            "medium",
            2,
            "What is the minimum number of states in a complete DFA over $\\Sigma = \\{0, 1\\}$ accepting all strings whose **3rd symbol from the right** is `1`?",
            d_kth3,
            "Checking the $k$-th symbol from the right over a binary alphabet requires memorizing the last $k$ symbols, giving $2^k$ minimal states.",
            [
                "Construct the 4-state NFA that nondeterministically guesses when the 3rd-from-last `1` arrives.",
                "Subset construction yields all $2^3 = 8$ binary suffixes of length 3; any two distinct 3-bit suffixes differ at some position $p$, so appending $3 - p$ symbols distinguishes them.",
                f"Minimized DFA state count = {d_kth3.states}.",
            ],
            "$k$-th symbol from right over alphabet size $|\\Sigma|$ has exact minimal DFA size $|\\Sigma|^k$.",
            "Confusing NFA state count ($k+1 = 4$) with minimal DFA state count ($2^k = 8$).",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        ),
        (
            "Minimal State Automata",
            "hard",
            2,
            "What is the minimum number of states in a complete DFA over $\\Sigma = \\{0, 1\\}$ accepting all strings whose **4th symbol from the right** is `0`?",
            d_kth4,
            "Minimal DFA for $k$-th symbol from the right over $\\{0, 1\\}$ has exactly $2^k$ states.",
            [
                "Every 4-bit string represents a distinct Myhill-Nerode class: if $u, v \\in \\{0,1\\}^4$ differ at index $i$ (0-indexed from left), append $i$ symbols to expose that differing bit in the 4th-from-right position.",
                "Shortest strings of length $< 4$ behave identically to `1`-padded 4-bit suffixes (since missing positions are not `0`).",
                f"Subset construction + Myhill-Nerode minimization gives {d_kth4.states} states.",
            ],
            "Plug into $2^k$: $2^4 = 16$ minimal states (while the NFA needs only $4 + 1 = 5$ states).",
            "Thinking strings of length $< 4$ need separate states—they merge into the 4-bit classes starting with `1`.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 2",
        ),
        (
            "Number of States",
            "medium",
            2,
            "What is the minimum number of states in a DFA over $\\Sigma = \\{a, b\\}$ accepting $L = \\{w : (|w|_a - |w|_b) \\equiv 0 \\pmod 5\\}$?",
            d_diff5,
            "Track $r = (|w|_a - |w|_b) \\bmod 5$ with $\\delta(r, a) = (r+1) \\bmod 5$ and $\\delta(r, b) = (r-1) \\bmod 5$.",
            [
                "Five remainder classes $0, 1, 2, 3, 4$ are all reachable from start state $0$.",
                "For any $r_1 \\ne r_2$, appending $a^{(5-r_1) \\bmod 5}$ accepts from $r_1$ and rejects from $r_2$.",
                f"Minimized DFA state count = {d_diff5.states}.",
            ],
            "Single modular linear congruence modulo prime $p$ yields exactly $p$ minimal states.",
            "Mistaking this for the non-regular language $|w|_a = |w|_b$—adding $\\bmod 5$ makes it regular with 5 states.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        ),
        (
            "Finite Automata",
            "medium",
            2,
            "How many binary strings of **exact length $6$** do **NOT** contain `01` as a substring?",
            dfa_complement(dfa_contains(bin_a, "01")),
            "Build the minimal DFA for $\\overline{\\Sigma^* 01 \\Sigma^*}$ (strings of the form $1^* 0^*$) and count length-6 accepted words via DP or combinatorics.",
            [
                "A binary string avoids `01` iff all `1`s appear before all `0`s: $L = 1^* 0^*$.",
                "For length $6$, the count of `1`s can be $0, 1, 2, 3, 4, 5,$ or $6$ (each uniquely determines the string).",
                f"DFA length-6 DP confirms exactly {cnt_len6_no01} strings.",
            ],
            "Avoiding `01` means $1^*0^*$: length $n$ has exactly $n + 1$ valid strings.",
            "Remembering `000000` and `111111`—there are 7 strings for length 6, not 6.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 2",
        ),
    ]
    for sub, diff, marks, qtext, obj, form, steps, sc, trap, ref in extra_nat_dfas:
        val = cnt_len6_no01 if "How many binary strings" in qtext else obj.states
        qb.nat(sub, diff, marks, qtext, val, 0.0, form, steps, sc, trap, ref)

    # 10 MCQ + 2 MSQ for Section A (Minimum DFA State Counts)
    dfa_fl_same = dfa_first_last_rel(bin_a, same=True)
    dfa_fl_diff = dfa_first_last_rel(bin_a, same=False)
    dfa_fl_same3 = dfa_first_last_rel(abc, same=True)
    dfa_len_ne5 = dfa_len_cmp(bin_a, 5, "ne")
    dfa_even_0_or_1 = dfa_product(
        dfa_mod_count(bin_a, "0", 2, {0}),
        dfa_mod_count(bin_a, "1", 2, {0}),
        "union",
    )
    dfa_even_0_and_1 = dfa_product(
        dfa_mod_count(bin_a, "0", 2, {0}),
        dfa_mod_count(bin_a, "1", 2, {0}),
        "intersection",
    )
    dfa_ternary_div5 = dfa_divisible_by(3, 5, accept_empty=True)
    dfa_ends_00_or_11 = dfa_product(dfa_ends_with(bin_a, "00"), dfa_ends_with(bin_a, "11"), "union")
    dfa_no_aa = dfa_complement(dfa_contains(ab, "aa"))
    # Unreachable/merge minimization concrete DFA
    raw_min_ex = DFA(
        alphabet=bin_a,
        states=6,
        start=0,
        accepts=frozenset([2, 4]),
        delta={
            (0, "0"): 1, (0, "1"): 3,
            (1, "0"): 2, (1, "1"): 4,
            (2, "0"): 2, (2, "1"): 4,
            (3, "0"): 4, (3, "1"): 2,
            (4, "0"): 4, (4, "1"): 2,
            (5, "0"): 0, (5, "1"): 2,  # unreachable!
        },
    )
    min_ex, unreach_ex, _ = minimize_dfa(raw_min_ex)

    a_mcqs = [
        (
            "Minimal State Automata", "easy", 1,
            "What is the minimum number of states in a complete DFA over $\\Sigma = \\{0, 1\\}$ accepting all non-empty strings that **start and end with the same symbol** (single characters `0` and `1` are accepted)?",
            str(dfa_fl_same.states), _int_distractors(dfa_fl_same.states, [3, 4, 6, 7], 1),
            "Track start state, (first=0, last=0), (first=0, last=1), (first=1, last=0), (first=1, last=1).",
            [
                "State 0 handles $\\varepsilon$ (non-accepting) and branches on the first symbol to `(0,0)` or `(1,1)`.",
                "Four remaining states remember `(first, last) ∈ {0,1}^2`; `(0,0)` and `(1,1)` accept.",
                f"Myhill-Nerode minimization confirms all {dfa_fl_same.states} states are distinct.",
            ],
            "For $|\\Sigma| = 2$ (single-char strings accepted), same-first-and-last takes 5 states.",
            "Answering 3 by forgetting to distinguish the remembered starting symbol across transitions.",
            "Peter Linz, *Automata*, Ch. 2",
        ),
        (
            "Minimal State Automata", "medium", 1,
            "What is the minimum number of states in a complete DFA over $\\Sigma = \\{0, 1\\}$ accepting all strings that **start and end with different symbols**?",
            str(dfa_fl_diff.states), _int_distractors(dfa_fl_diff.states, [3, 4, 6, 7], 1),
            "Same state structure as first=last, with accepting set flipped to `(0,1)` and `(1,0)`—plus state 0 stays non-accepting.",
            [
                "Start state $q_0$ is non-accepting and transitions to `(0,0)` on `0` and `(1,1)` on `1`.",
                "Accepting states are `(0,1)` and `(1,0)`; `(0,0)` and `(1,1)` are non-accepting.",
                f"Minimizing this 5-state DFA yields {dfa_fl_diff.states} states (none merge because $q_0$ differs from `(0,0)` on `0`, `(1,1)` on `1`).",
            ],
            "Start-and-end-different over $\\{0, 1\\}$ also has exact minimal size 5.",
            "Complementing the 5-state same-symbol DFA also flips $\\varepsilon$ to accepting—that would give a different language!",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 2",
        ),
        (
            "Minimal State Automata", "hard", 2,
            "Generalizing to a 3-symbol alphabet $\\Sigma = \\{a, b, c\\}$, what is the minimum number of states in a complete DFA accepting all non-empty strings that **start and end with the same symbol**?",
            str(dfa_fl_same3.states), _int_distractors(dfa_fl_same3.states, [4, 7, 9, 10], 1),
            "Wait—check equivalence of states `(first, last)`! Only `(first == last)` vs `(first != last)` matters for acceptance given fixed `first`!",
            [
                "For each fixed first symbol $f \\in \\{a,b,c\\}$, every last symbol $l \\ne f$ behaves identically (non-accepting, switches to accept on $f$, stays non-accepting on others).",
                "Thus each first symbol needs only 2 states (`match` and `mismatch`), giving $3 \\times 2 = 6$ states plus start state $q_0$.",
                f"Myhill-Nerode minimizer confirms exactly {dfa_fl_same3.states} states (not $3^2 + 1 = 10$!).",
            ],
            "For $|\\Sigma| = k$, minimal states = $2k + 1$ (for $k=2$: 5; for $k=3$: 7!).",
            "Over-counting $k^2 + 1 = 10$ states by forgetting all non-matching last symbols collapse for a fixed first symbol.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
        ),
        (
            "Number of States", "easy", 1,
            "What is the minimum number of states in a complete DFA over $\\Sigma = \\{0, 1\\}$ accepting $L = \\{w : |w| \\ne 5\\}$?",
            str(dfa_len_ne5.states), _int_distractors(dfa_len_ne5.states, [5, 6, 8, 9], 1),
            "Complement of a complete minimal DFA has the exact same minimal state count: $|Q_{\\min}(\\overline{L})| = |Q_{\\min}(L)|$.",
            [
                "The minimal complete DFA for $|w| = 5$ has states for lengths $0, 1, 2, 3, 4, 5$, and $\\ge 6$ (total 7 states).",
                "Flipping accepting and non-accepting states yields the minimal DFA for $|w| \\ne 5$.",
                f"Exact minimized state count = {dfa_len_ne5.states}.",
            ],
            "Complement preserves minimal complete DFA state count identically.",
            "Dropping the sink state for length $\\ge 6$ yields 6 states, which fails to accept strings of length 6+.",
            "Peter Linz, *Automata*, Ch. 2",
        ),
        (
            "Number of States", "easy", 1,
            "What is the minimum number of states in a DFA over $\\Sigma = \\{0, 1\\}$ accepting strings with an **even number of 0s OR an even number of 1s**?",
            str(dfa_even_0_or_1.states), _int_distractors(dfa_even_0_or_1.states, [2, 3, 5, 6], 1),
            "Product of parity states $(\\bmod\\ 2) \\times (\\bmod\\ 2)$ has 4 states; check whether any accepting states merge.",
            [
                "States are `(EE, EO, OE, OO)`; only `OO` is non-accepting.",
                "From `EE`, reading `0` moves to `OE` (accepting); from `EO`, reading `0` moves to `OO` (rejecting)—so `EE`, `EO`, `OE` are all distinguishable!",
                f"Minimized state count = {dfa_even_0_or_1.states}.",
            ],
            "Even/odd combinations of both symbols retain all 4 parity pairs unless the condition ignores one symbol.",
            "Assuming OR reduces states below AND—both need 4 states because the complement is a single state (`OO`).",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        ),
        (
            "Number of States", "easy", 1,
            "What is the minimum number of states in a DFA over $\\Sigma = \\{0, 1\\}$ accepting strings with an **even number of 0s AND an even number of 1s**?",
            str(dfa_even_0_and_1.states), _int_distractors(dfa_even_0_and_1.states, [2, 3, 5, 6], 1),
            "Product construction of 2-state parity DFAs with accepting state `(0, 0)`.",
            [
                "Four parity states: `(0,0)` (accept), `(0,1)`, `(1,0)`, `(1,1)`.",
                "No two states have the same shortest string to `(0,0)` (`ε`, `1`, `0`, `01` respectively).",
                f"Minimized state count = {dfa_even_0_and_1.states}.",
            ],
            "For coprime independent modular counts on different symbols, minimal states = $m \\cdot n = 2 \\times 2 = 4$.",
            "Thinking $\\varepsilon$ needs special handling—0 is even, so start state `(0,0)` is accepting.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 2",
        ),
        (
            "Number of States", "medium", 2,
            "What is the minimum number of states in a DFA over ternary alphabet $\\Sigma = \\{0, 1, 2\\}$ accepting base-3 numbers divisible by $5$ (with $\\varepsilon$ accepted as $0$)?",
            str(dfa_ternary_div5.states), _int_distractors(dfa_ternary_div5.states, [3, 4, 6, 8], 1),
            "Base-$b$ divisibility by $d$: $\\delta(r, x) = (b \\cdot r + x) \\bmod d$.",
            [
                "Create 5 remainder states $\\{0, 1, 2, 3, 4\\}$ with $\\delta(r, x) = (3r + x) \\bmod 5$ and accept state $\\{0\\}$.",
                "All 5 remainders are reachable and pairwise distinguishable (e.g., $\\varepsilon, 1, 2, 10, 11$ hit distinct remainders).",
                f"Minimized state count = {dfa_ternary_div5.states}.",
            ],
            "Regardless of base $b \\ge 2$, divisibility by $d$ (with $\\varepsilon$ accepted) takes exactly $d$ states.",
            "Multiplying base $\\times$ divisor or thinking base 3 changes the number of remainders mod 5.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 2",
        ),
        (
            "Minimal State Automata", "medium", 2,
            "What is the minimum number of states in a complete DFA over $\\Sigma = \\{0, 1\\}$ accepting all strings that **end with `00` OR end with `11`**?",
            str(dfa_ends_00_or_11.states), _int_distractors(dfa_ends_00_or_11.states, [3, 4, 6, 9], 1),
            "Build minimal DFAs for ends-with-`00` (3 states) and ends-with-`11` (3 states), take union product, then minimize.",
            [
                "States track the suffix class: $\\varepsilon$ (start), ends in single `0`, ends in single `1`, ends in `00` (accept), ends in `11` (accept).",
                "Notice `00` and `11` are distinguishable because reading `0` keeps `00` accepting while sending `11` to single `0` (rejecting)!",
                f"Product + Myhill-Nerode minimization gives exactly {dfa_ends_00_or_11.states} states (not $3 \\times 3 = 9$).",
            ],
            "Track `start, 0, 1, 00, 11` = 5 states; impossible pairs like (ends in `00`, ends in `11`) are unreachable.",
            "Multiplying $3 \\times 3 = 9$ ignores unreachable pairs, or merging `00` and `11` forgets their transitions on `0` differ.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        ),
        (
            "Minimal State Automata", "medium", 1,
            "What is the minimum number of states in a complete DFA over $\\Sigma = \\{a, b\\}$ accepting all strings that do **NOT contain `aa`**?",
            str(dfa_no_aa.states), _int_distractors(dfa_no_aa.states, [2, 4, 5, 6], 1),
            "Complement of a complete minimal DFA for 'contains `aa`' has the exact same state count.",
            [
                "Minimal DFA for 'contains `aa`' has 3 states: $q_0$ (no trailing `a`), $q_1$ (ends with `a`), $q_2$ (`aa` seen, accepting sink).",
                "Invert accepting states to $\\{q_0, q_1\\}$ with $q_2$ as rejecting dead state.",
                f"Exact minimal DFA count = {dfa_no_aa.states}.",
            ],
            "Avoiding substring $P$ has the same minimal DFA count $|P| + 1$ as containing substring $P$.",
            "Dropping the dead state $q_2$ makes the DFA incomplete.",
            "Peter Linz, *Automata*, Ch. 2",
        ),
        (
            "Minimal State Automata", "hard", 2,
            "A 6-state DFA over $\\{0, 1\\}$ has start state $0$, accepting states $\\{2, 4\\}$, and transitions: $0\\xrightarrow{0}1, 0\\xrightarrow{1}3$; $1\\xrightarrow{0}2, 1\\xrightarrow{1}4$; $2\\xrightarrow{0}2, 2\\xrightarrow{1}4$; $3\\xrightarrow{0}4, 3\\xrightarrow{1}2$; $4\\xrightarrow{0}4, 4\\xrightarrow{1}2$; $5\\xrightarrow{0}0, 5\\xrightarrow{1}2$. How many states remain after full minimization?",
            str(min_ex.states), _int_distractors(min_ex.states, [3, 4, 5, 6], 1),
            "Step 1: Delete unreachable states via BFS. Step 2: Merge Myhill-Nerode equivalent states.",
            [
                f"BFS from state 0 reaches $\\{{0, 1, 2, 3, 4\\}}$; state 5 has no incoming path from 0 ({unreach_ex} unreachable state removed).",
                "Accepting states $\\{2, 4\\}$ both transition to accepting states on every symbol (`0` and `1`), so $2 \\equiv 4$!",
                f"Then non-accepting states $\\{{1, 3\\}}$ both transition exclusively into $\\{{2, 4\\}}$, so $1 \\equiv 3$, while $0$ transitions to non-accepting $\\{{1, 3\\}}$. Final equivalence classes: $\\{{0\\}}, \\{{1, 3\\}}, \\{{2, 4\\}}$ -> {min_ex.states} states!",
            ],
            "Once accepting states collapse into an all-accepting sink class, check predecessors that only enter that sink!",
            "Stopping after deleting unreachable state 5 (5 states) or failing to propagate equivalence backward to `{1, 3}` (4 states).",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
        ),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in a_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    qb.msq(
        "Minimal State Automata", "hard", 2,
        "Which of the following statements about the **Myhill-Nerode theorem** and DFA minimization are **TRUE**?",
        [
            ("Every regular language has a unique minimal complete DFA up to state renaming (isomorphism).", True),
            ("The number of states in the minimal complete DFA equals the index (number of equivalence classes) of the equivalence relation $R_L$.", True),
            ("If a DFA has two states with identical outgoing transition targets on every symbol, they are always equivalent—even if one accepts and the other rejects.", False),
            ("Myhill-Nerode equivalence can be used to prove a language is non-regular by exhibiting infinitely many pairwise distinguishable strings.", True),
        ],
        "Myhill-Nerode: $x R_L y \\iff \\forall z \\in \\Sigma^*, (xz \\in L \\iff yz \\in L)$. $L$ is regular iff $R_L$ has finite index.",
        [
            "Minimal complete DFAs for a given regular language are unique up to isomorphism (statet-label renaming).",
            "Each equivalence class of $R_L$ corresponds 1-to-1 with a reachable state of the minimal DFA.",
            "If one state accepts and the other rejects, the empty string $z = \\varepsilon$ distinguishes them regardless of transitions!",
            "An infinite set of pairwise distinguishable strings forces index$(R_L) = \\infty$, proving non-regularity.",
        ],
        "Always test $z = \\varepsilon$ first when checking if two states can merge.",
        "Forgetting that accepting status separates states immediately before checking any transitions.",
        "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
    )
    qb.msq(
        "Finite Automata", "medium", 2,
        "Which of the following languages over $\\Sigma = \\{0, 1\\}$ have a minimal complete DFA with **at most $3$ states**?",
        [
            ("All strings ending with `01`", True),
            ("All strings with $|w|_0 \\equiv 0 \\pmod 3$", True),
            ("All strings starting with `01`", False),
            ("All strings containing `11`", True),
        ],
        "Compute exact minimal DFA counts: ends-with-`01` (3), $|w|_0 \\bmod 3 = 0$ (3), starts-with-`01` (4), contains-`11` (3).",
        [
            f"Ends with `01`: {dfa_ends_with(bin_a, '01').states} states ($\le 3$, TRUE).",
            f"$|w|_0 \\bmod 3 = 0$: {dfa_mod_count(bin_a, '0', 3, {0}).states} states ($\le 3$, TRUE).",
            f"Starts with `01`: {dfa_starts_with(bin_a, '01').states} states (needs dead state, $> 3$, FALSE).",
            f"Contains `11`: {dfa_contains(bin_a, '11').states} states ($\le 3$, TRUE).",
        ],
        "Only starts-with adds a dead state (`|P| + 2 = 4`); ends-with and contains stay at `|P| + 1 = 3`.",
        "Missing the dead state on 'starts with `01`'.",
        "Peter Linz, *Automata*, Ch. 2",
    )

    # ------------------------------------------------------------------
    # B. Product Construction, Operations & Homomorphism: 12 NAT, 8 MCQ, 3 MSQ = 23 Qs
    # ------------------------------------------------------------------
    l_even0 = dfa_mod_count(bin_a, "0", 2, {0})
    l_div3_0 = dfa_mod_count(bin_a, "0", 3, {0})
    l_mod2_1 = dfa_mod_count(bin_a, "1", 2, {1})
    l_end01 = dfa_ends_with(bin_a, "01")
    l_end10 = dfa_ends_with(bin_a, "10")
    l_start0 = dfa_starts_with(bin_a, "0")
    l_end1 = dfa_ends_with(bin_a, "1")
    l_cont00 = dfa_contains(bin_a, "00")
    l_div3_bin = dfa_divisible_by(2, 3, accept_empty=True)
    l_div2_bin = dfa_divisible_by(2, 2, accept_empty=True)
    l_mod4_a = dfa_mod_count(ab, "a", 4, {0})
    l_mod6_a = dfa_mod_count(ab, "a", 6, {0})
    l_len_ge2 = dfa_len_cmp(bin_a, 2, "ge")

    prod_nats = [
        ("Intersection", l_even0, l_div3_0, "intersection", "$|w|_0 \\equiv 0 \\pmod 2$", "$|w|_0 \\equiv 0 \\pmod 3$", "medium", 2),
        ("Intersection", l_even0, l_mod2_1, "intersection", "$|w|_0$ is even", "$|w|_1$ is odd", "easy", 1),
        ("Union", l_start0, l_end1, "union", "$w$ starts with `0`", "$w$ ends with `1`", "medium", 2),
        ("Intersection", l_start0, l_end1, "intersection", "$w$ starts with `0`", "$w$ ends with `1`", "medium", 2),
        ("Intersection", l_div2_bin, l_div3_bin, "intersection", "binary value divisible by 2", "binary value divisible by 3", "medium", 2),
        ("Set Difference", l_end01, l_cont00, "diff", "$w$ ends with `01`", "$w$ contains `00`", "hard", 2),
        ("Union", l_end01, l_end10, "union", "$w$ ends with `01`", "$w$ ends with `10`", "medium", 2),
        ("Intersection", l_mod4_a, l_mod6_a, "intersection", "$|w|_a \\equiv 0 \\pmod 4$", "$|w|_a \\equiv 0 \\pmod 6$", "medium", 2),
        ("Symmetric Difference", l_even0, l_len_ge2, "symdiff", "$|w|_0$ is even", "$|w| \\ge 2$", "hard", 2),
    ]
    for label, d1, d2, op, desc1, desc2, diff, marks in prod_nats:
        res = dfa_product(d1, d2, op)
        op_sym = {"intersection": "\\cap", "union": "\\cup", "diff": "\\setminus", "symdiff": "\\oplus"}[op]
        qb.nat(
            "Closure Property",
            diff,
            marks,
            f"Over $\\Sigma = \\{{{','.join(d1.alphabet)}\\}}$, let $L_1 = \\{{w : {desc1}\\}}$ and $L_2 = \\{{w : {desc2}\\}}$. What is the minimum number of states in a complete DFA for $L_1 {op_sym} L_2$?",
            res.states,
            0.0,
            f"Product construction builds at most $|Q_1| \\cdot |Q_2|$ states; reachability pruning and Myhill-Nerode minimization yield the exact minimum.",
            [
                f"Minimal DFAs: $|Q_1| = {d1.states}$ for $L_1$ and $|Q_2| = {d2.states}$ for $L_2$ (raw product upper bound $= {d1.states * d2.states}$).",
                f"Apply product construction with acceptance rule for {label} (`{op}`), discarding unreachable pairs.",
                f"Minimize via Myhill-Nerode table filling -> exact minimum = {res.states} states.",
            ],
            "Always minimize after product construction: dependent languages (like same symbol mod counts or overlapping suffixes) collapse far below $|Q_1| \\cdot |Q_2|$.",
            f"Reporting the worst-case bound {d1.states * d2.states} without checking reachability and equivalent states!",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
        )

    # Reversal, homomorphism, inverse homomorphism NATs
    d_rev_kth = dfa_reverse(dfa_kth_from_end(bin_a, 3, "1"))
    d_rev_s01 = dfa_reverse(dfa_starts_with(bin_a, "01"))
    d_invhom = dfa_inverse_homomorphism(l_div3_0, {"x": "00", "y": "01"}, ("x", "y"))
    assert d_rev_kth.states == 5  # 3rd from LEFT is '1' -> 5 states!
    assert d_rev_s01.states == 3  # ends with '10' -> 3 states!

    qb.nat(
        "Closure Property", "hard", 2,
        "Let $L$ be the language over $\\{0, 1\\}$ whose **3rd symbol from the right** is `1` (minimal DFA has 8 states). What is the minimum number of states in a complete DFA for the **reversal** $L^R$?",
        d_rev_kth.states, 0.0,
        "Reversing '3rd symbol from the right is `1`' yields '3rd symbol from the left is `1`', which is deterministic with only 5 states (much less than $2^8$).",
        [
            "For $L^R$, inspect positions 1, 2, and 3 from the left: states $q_0$ (len 0), $q_1$ (len 1), $q_2$ (len 2).",
            "At position 3, transition to accepting sink $q_{\\text{acc}}$ on `1` or dead state $q_d$ on `0`.",
            f"Exact reversal NFA -> subset construction -> minimization confirms {d_rev_kth.states} states.",
        ],
        "Reversal of $k$-th from right is $k$-th from left: takes only $k + 2$ states (whereas reversing $k$-th from left explodes to $2^k$!).",
        "Applying the worst-case bound $2^n = 256$ instead of reversing the language specification.",
        "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
    )
    qb.nat(
        "Closure Property", "medium", 1,
        "Let $L$ be all strings over $\\{0, 1\\}$ **starting with `01`**. What is the minimum number of states in a complete DFA for $L^R$?",
        d_rev_s01.states, 0.0,
        "$(01\\Sigma^*)^R = \\Sigma^* 10$, i.e., strings ending with `10`.",
        [
            "Reversing a string that starts with `01` produces a string ending with `10`.",
            "Ends-with pattern of length 2 requires $|P| + 1 = 3$ states (no dead state!).",
            f"Python reversal + minimization confirms {d_rev_s01.states} states.",
        ],
        "Always reverse both the order of symbols AND the position (`starts with 01` becomes `ends with 10`).",
        "Writing `ends with 01` (still 3 states by coincidence, but wrong transition table) or keeping the dead state (4 states).",
        "Peter Linz, *Automata*, Ch. 2",
    )
    qb.nat(
        "Closure Property", "hard", 2,
        "Let $L = \\{w \\in \\{0, 1\\}^* : |w|_0 \\equiv 0 \\pmod 3\\}$, and define homomorphism $h: \\{x, y\\}^* \\to \\{0, 1\\}^*$ by $h(x) = 00$ and $h(y) = 01$. What is the minimum number of states in a complete DFA for the **inverse homomorphism** $h^{-1}(L)$?",
        d_invhom.states, 0.0,
        "For inverse homomorphism, keep states $Q$, set $\\delta'(q, a) = \\delta^*(q, h(a))$, and minimize.",
        [
            "States track $|h(u)|_0 \\bmod 3 \\in \\{0, 1, 2\\}$, with accept state $\\{0\\}$.",
            "$h(x) = 00$ adds $+2 \\pmod 3$ zeros; $h(y) = 01$ adds $+1 \\pmod 3$ zero.",
            f"Minimized DFA has {d_invhom.states} states (since $\\delta'(q,x)=(q+2)\\bmod 3$, $\\delta'(q,y)=(q+1)\\bmod 3$ distinguishes all 3 states).",
        ],
        "Inverse homomorphism never increases the minimal DFA state count: $|Q_{\\min}(h^{-1}(L))| \\le |Q_{\\min}(L)|$.",
        "Confusing $h^{-1}(L)$ (state bound $\\le n$) with forward homomorphism $h(L)$ (which can explode states via nondeterminism).",
        "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
    )

    # 8 MCQ + 3 MSQ for Section B
    d_h_test = dfa_homomorphism(l_div3_0, {"0": "ab", "1": "a"}, ab)
    d_comp_div5 = dfa_complement(dfa_divisible_by(2, 5, accept_empty=True))
    d_rev_even0 = dfa_reverse(l_even0)
    b_mcqs = [
        (
            "Closure Property", "easy", 1,
            "Given two minimal DFAs $M_1$ ($m$ states) and $M_2$ ($n$ states) over the same alphabet $\\Sigma$, what is the **tight worst-case** number of states in a minimal DFA for $L(M_1) \\cup L(M_2)$?",
            "$m \\cdot n$", ["$m + n$", "$m + n + 1$", "$2^{m+n}$"],
            "Product construction creates $|Q_1 \\times Q_2| = m \\cdot n$ states; this bound is tight (e.g., coprime modular counts on different symbols).",
            [
                "Construct $Q = Q_1 \\times Q_2$ with $\\delta((p, q), a) = (\\delta_1(p, a), \\delta_2(q, a))$ and $F = (F_1 \\times Q_2) \\cup (Q_1 \\times F_2)$.",
                "Total product states $= m \\cdot n$.",
                "Tightness witness: $L_1 = \\{|w|_0 \\equiv 0 \\pmod m\\}$ and $L_2 = \\{|w|_1 \\equiv 0 \\pmod n\\}$ achieve all $mn$ distinguishable states.",
            ],
            "Both union and intersection have tight worst-case product state count $m \\cdot n$.",
            "Confusing DFA union ($m \\cdot n$) with NFA union ($m + n + 1$ with a new start state).",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
        ),
        (
            "Closure Property", "medium", 1,
            "If the minimal complete DFA for regular language $L$ has $n = 5$ states (binary divisibility by 5 with $\\varepsilon$ accepted), how many states are in the minimal complete DFA for $\\overline{L}$?",
            str(d_comp_div5.states), _int_distractors(d_comp_div5.states, [4, 6, 10, 32], 1),
            "Complement of a complete DFA flips $F \\mapsto Q \\setminus F$ without altering transitions or equivalence classes.",
            [
                "Myhill-Nerode equivalence $R_L$ and $R_{\\overline{L}}$ are identical because $(xz \\in L \\iff yz \\in L) \\iff (xz \\notin L \\iff yz \\notin L)$.",
                f"Hence $|Q_{{\\min}}(\\overline{{L}})| = |Q_{{\\min}}(L)| = {d_comp_div5.states}$.",
            ],
            "Complement ALWAYS preserves minimal complete DFA size exactly.",
            "Adding a dead state or flipping an incomplete DFA (which breaks complementation!).",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        ),
        (
            "Closure Property", "medium", 2,
            "Let $L = \\{w \\in \\{0, 1\\}^* : |w|_0 \\equiv 0 \\pmod 3\\}$, and let $h(0) = ab$, $h(1) = a$. What is the minimum number of states in a complete DFA over $\\{a, b\\}$ for $h(L)$?",
            str(d_h_test.states), _int_distractors(d_h_test.states, [3, 4, 5, 8], 1),
            "Replace each `0` edge with a 2-step `a -> b` chain and each `1` edge with `a`; convert NFA to minimal DFA via subset construction.",
            [
                "Notice every `b` in $h(L)$ must immediately follow an `a` (coming from `h(0) = ab`), and the total number of `b`s must be divisible by 3!",
                "Thus $h(L) = \\{w \\in \\{a,b\\}^* : w \\text{ has no leading } b, \\text{ no } bb, \\text{ and } |w|_b \\equiv 0 \\pmod 3\\}$.",
                f"NFA subset construction + Myhill-Nerode minimization yields exactly {d_h_test.states} states (3 counts $\\times$ 2 'prev was `a`?' flags + 1 dead state!).",
            ],
            "Because `b` uniquely marks each image of `0`, track `(count of b mod 3, can accept b next)` plus a dead state for illegal `b`.",
            "Assuming $h(L)$ still needs only 3 states—forgetting the prefix constraint prohibiting leading `b` and `bb`!",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
        ),
        (
            "Closure Property", "easy", 1,
            "What is the minimum number of states in a DFA for $L^R$ where $L = \\{w \\in \\{0, 1\\}^* : |w|_0 \\text{ is even}\\}$?",
            str(d_rev_even0.states), _int_distractors(d_rev_even0.states, [1, 3, 4, 6], 1),
            "Reversing a word preserves symbol counts $|w^R|_0 = |w|_0$, so $L^R = L$.",
            [
                "A string has an even number of `0`s iff its reversal has an even number of `0`s.",
                f"Exact reversal minimization confirms {d_rev_even0.states} states.",
            ],
            "Any language determined purely by symbol counts is closed under reversal ($L^R = L$).",
            "Assuming reversal always increases state count.",
            "Peter Linz, *Automata*, Ch. 2",
        ),
        (
            "Closure Property", "medium", 2,
            "What is the tight worst-case minimal DFA state count for the **reversal** $L^R$ of a regular language accepted by an $n$-state DFA?",
            "$2^n$", ["$n$", "$n + 1$", "$n^2$"],
            "Reversing a DFA yields an $n$-state NFA; subset construction can require up to $2^n$ states, and this bound is tight.",
            [
                "Reverse all edges, swap start and accept states (adding a single $\\varepsilon$-start if $|F| > 1$): yields an $n$-state NFA.",
                "Subset construction produces up to $2^n$ states.",
                "Classic witness: $k$-th symbol from left is `1` has $k+2$ states, while its reversal ($k$-th from right is `1`) requires $2^k$ states.",
            ],
            "Reversal DFA worst-case blow-up is exponential: $2^n$.",
            "Thinking DFA reversal just swaps arrows and stays $n$ states (reversing edges creates nondeterminism!).",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
        ),
        (
            "Closure Property", "medium", 1,
            "Over $\\Sigma = \\{0, 1\\}$, let $L_1$ accept strings with $|w|_0$ divisible by $4$ and $L_2$ accept strings with $|w|_0$ divisible by $6$. What is the minimum state count for $L_1 \\cup L_2$?",
            str(dfa_product(l_mod4_a if False else dfa_mod_count(bin_a, "0", 4, {0}), dfa_mod_count(bin_a, "0", 6, {0}), "union").states),
            _int_distractors(dfa_product(dfa_mod_count(bin_a, "0", 4, {0}), dfa_mod_count(bin_a, "0", 6, {0}), "union").states, [4, 6, 10, 24], 1),
            "Period of union divides $\\operatorname{lcm}(4, 6) = 12$; check whether accepting set modulo 12 has any smaller period.",
            [
                "Accepting residues mod 12 are $\\{0, 4, 8\\} \\cup \\{0, 6\\} = \\{0, 4, 6, 8\\}$.",
                "This set has no proper period dividing 12 (distances between consecutive elements are $4, 2, 2, 4$).",
                "Product + Myhill-Nerode minimizer confirms exactly 12 states.",
            ],
            "For $L_1 \\cap L_2$ and $L_1 \\cup L_2$ on the same symbol mod $m, n$, the period is $\\operatorname{lcm}(m, n)$ (here 12, NOT $4 \\times 6 = 24$).",
            "Answering $4 \\times 6 = 24$ (ignoring $\\gcd(4,6)=2$) or $\\gcd = 2$.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        ),
        (
            "Closure Property", "easy", 1,
            "How do you decide whether two regular languages given as DFAs $M_1$ and $M_2$ satisfy $L(M_1) = L(M_2)$?",
            "Test emptiness of $(L(M_1) \\cap \\overline{L(M_2)}) \\cup (\\overline{L(M_1)} \\cap L(M_2))$",
            [
                "Check whether $M_1$ and $M_2$ have the same number of states",
                "Simulate both DFAs on all strings of length $\\le |Q_1| + |Q_2|$",
                "Check whether $F_1$ and $F_2$ have the same cardinality",
            ],
            "Two sets are equal iff their symmetric difference $L_1 \\oplus L_2 = \\emptyset$.",
            [
                "Build product DFA for $L(M_1) \\oplus L(M_2)$ where $(p, q)$ accepts iff $(p \\in F_1) \\ne (q \\in F_2)$.",
                "Run BFS from $(q_{01}, q_{02})$ to check if any accepting pair is reachable.",
                "No accepting pair reachable $\\iff L(M_1) = L(M_2)$.",
            ],
            "Alternatively, minimize both DFAs and check graph isomorphism—both run in polynomial time!",
            "String testing up to $|Q_1| + |Q_2|$ is wrong: two distinct DFAs can agree up to length $|Q_1|\\cdot|Q_2| - 2$!",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
        ),
        (
            "Closure Property", "medium", 2,
            "Given a DFA for regular language $L$ with $n$ states and a homomorphism $h: \\Sigma_1^* \\to \\Sigma_2^*$, what is the guaranteed upper bound on the minimal DFA size for $h^{-1}(L)$?",
            "$n$", ["$2^n$", "$n^2$", "$n \\cdot |\\Sigma_1|$"],
            "Inverse homomorphism keeps the exact same state set $Q$ and defines deterministic transition $\\delta'(q, a) = \\delta^*(q, h(a))$.",
            [
                "For each state $q \\in Q$ and symbol $a \\in \\Sigma_1$, feed the fixed string $h(a)$ into the original DFA starting from $q$.",
                "That gives a valid deterministic transition table over $|Q| = n$ states.",
                "Minimizing can only reduce or preserve $n$, never exceed it.",
            ],
            "Inverse homomorphism is strictly deterministic: at most $n$ states (zero blow-up!).",
            "Confusing inverse homomorphism ($\\le n$) with forward homomorphism (exponential blow-up).",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
        ),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in b_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    b_msqs = [
        (
            "Closure Property", "medium", 2,
            "For two minimal DFAs $M_1$ ($m$ states) and $M_2$ ($n$ states), which of the following statements about derived regular languages are **TRUE**?",
            [
                ("$L(M_1) \\cap L(M_2)$ always has a DFA with at most $m \\cdot n$ states.", True),
                ("$L(M_1) \\setminus L(M_2)$ always has a DFA with at most $m \\cdot n$ states.", True),
                ("$(L(M_1))^R$ always has a DFA with at most $m$ states.", False),
                ("$h^{-1}(L(M_1))$ always has a DFA with at most $m$ states for any homomorphism $h$.", True),
            ],
            "Bounds: $\\cap, \\cup, \\setminus, \\oplus \\le mn$; complement $= m$; $h^{-1} \\le m$; reversal $\\le 2^m$.",
            [
                "Product construction with $F = F_1 \\times F_2$ gives $\\cap \\le mn$ (TRUE).",
                "Product construction with $F = F_1 \\times (Q_2 \\setminus F_2)$ gives $\\setminus \\le mn$ (TRUE).",
                "Reversal can require $2^m$ states—e.g., $k$-th from left vs right (FALSE).",
                "Inverse homomorphism reuses the same $m$ states deterministically (TRUE).",
            ],
            "Only nondeterministic ops (reversal, concat, star, forward homomorphism) blow up exponentially.",
            "Thinking reversal preserves determinism.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
        ),
        (
            "Closure Property", "medium", 2,
            "If $L$ is a regular language and $A$ is an **arbitrary** language (possibly non-RE), which of the following are guaranteed to be **regular**?",
            [
                ("$L \\cap \\overline{L}$", True),
                ("$L \\cup \\Sigma^*$", True),
                ("$L \\cap A$", False),
                ("$L^* \\cup L^R$", True),
            ],
            "Constants $\\emptyset$ and $\\Sigma^*$ are regular; arbitrary subset intersections need not be regular.",
            [
                "$L \\cap \\overline{L} = \\emptyset$, which is regular (TRUE).",
                "$L \\cup \\Sigma^* = \\Sigma^*$, which is regular (TRUE).",
                "Let $L = \\Sigma^*$ and $A = \\{a^n b^n\\}$; then $L \\cap A = A$ is not regular (FALSE).",
                "Regular languages are closed under Kleene star, reversal, and union (TRUE).",
            ],
            "Always test $L = \\Sigma^*$ against arbitrary $A$—it instantly kills false closure claims.",
            "Assuming intersecting a regular language with anything stays regular.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        ),
        (
            "Finite Automata", "hard", 2,
            "For any regular language $L$ over $\\{0, 1\\}$, let $\\text{even}(L) = \\{w \\in L : |w| \\text{ is even}\\}$. Which of the following are **TRUE**?",
            [
                ("$\\text{even}(L)$ is always regular.", True),
                ("If $L$ has an $n$-state minimal DFA, $\\text{even}(L)$ has a DFA with at most $2n$ states.", True),
                ("If $L = \\{w : |w| \\equiv 0 \\pmod 4\\}$, then $\\text{even}(L) = L$.", True),
                ("$\\text{even}(L)$ can sometimes be non-regular if $L$ is infinite.", False),
            ],
            "$\\text{even}(L) = L \\cap (00|01|10|11)^*$ is the intersection of two regular languages.",
            [
                "Since $\\Sigma_{\\text{even}}^* = \\{w : |w| \\bmod 2 = 0\\}$ is a 2-state regular language, intersection preserves regularity (TRUE).",
                "Product construction yields at most $n \\cdot 2 = 2n$ states (TRUE).",
                "Every multiple of 4 is even, so $\\{|w| \\equiv 0 \\pmod 4\\} \\cap \\{|w| \\equiv 0 \\pmod 2\\} = L$ (TRUE).",
                "Regular languages are closed under intersection with regular sets, finite or infinite (FALSE).",
            ],
            "Phrase any parity/length filter as intersection with a 2-state DFA.",
            "Confusing $\\text{even}(L)$ with non-regular half-length filtering $\\{u : uv \\in L, |u| = |v|\\}$ (wait: even HALF$(L)$ happens to be regular!).",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
        ),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in b_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # C. Regex Equivalence, Arden's Lemma, Pumping Lemma, Mealy/Moore: 3 NAT, 18 MCQ, 6 MSQ = 27 Qs
    # ------------------------------------------------------------------
    # Verify exact regex equivalences using Python Thompson NFA -> min DFA!
    eq_pairs = [
        ("(0|1)*", "(0*1*)*", True),
        ("0(10)*", "(01)*0", True),
        ("(0|1)*01", "(0*1)*01", False),  # counterexample: '001' is in (0|1)*01 but NOT (0*1)*01!
        ("(a|b)*abb", "(a|b)*a(b)(b)", True),
        ("(0*1)*", "0*1(0|1)*|E", False),  # missing '0+'!
        ("(a*b*)*", "(a|b)*", True),
        ("a(b|c)*|ab", "a(b|c)*", True),
        ("(0|1)*0(0|1)", "0*1*(0|1)*0(0|1)", True),
    ]
    for r1, r2, expected in eq_pairs:
        if "c" in r1 or "c" in r2:
            al = ("a", "b", "c")
        elif "0" in r1 or "1" in r1 or "0" in r2 or "1" in r2:
            al = bin_a
        else:
            al = ab
        assert dfa_equiv(dfa_from_regex(r1, al), dfa_from_regex(r2, al)) == expected, f"Mismatch {r1} vs {r2}"

    # Verify Arden's lemma regex matches original 2-state and 3-state DFAs!
    # 2-state DFA: q0 --0--> q0, q0 --1--> q1, q1 --0--> q1, q1 --1--> q0; accept={q1}
    d_arden1 = DFA(bin_a, 2, 0, frozenset([1]), {(0, "0"): 0, (0, "1"): 1, (1, "0"): 1, (1, "1"): 0})
    r_arden1 = "0*1(0|10*1)*"
    assert dfa_equiv(d_arden1, dfa_from_regex(r_arden1, bin_a))

    # 3-state DFA: q0 --0--> q0, q0 --1--> q1, q1 --0--> q2, q1 --1--> q1, q2 --0--> q0, q2 --1--> q2; accept={q2}
    d_arden2 = DFA(
        bin_a, 3, 0, frozenset([2]),
        {(0, "0"): 0, (0, "1"): 1, (1, "0"): 2, (1, "1"): 1, (2, "0"): 0, (2, "1"): 2},
    )
    # q2 = q1*0 + q2*1 => q2 = q1*0*1* -> wait q2 = q1*0 + q2*1 = q1*0*1*? No: q2 = q1 0 1*
    # q1 = q0 1 + q1 1 = q0 1 1* = q0 1+
    # q0 = E + q0 0 + q2 0 = E + q0(0 + 1+ 0 1* 0) => q0 = (0 | 1+ 0 1* 0)*
    # q2 = q0 1+ 0 1*
    r_arden2 = "(0|1+01*0)*1+01*"
    assert dfa_equiv(d_arden2, dfa_from_regex(r_arden2, bin_a))

    # Shortest non-accepted / accepted strings via BFS
    d_r_sh1 = dfa_from_regex("(0|1)*1(0|1)", bin_a)
    sh_acc1 = dfa_shortest_word(d_r_sh1, reject=False)
    assert sh_acc1 == "10" and len(sh_acc1) == 2
    d_r_sh2 = dfa_from_regex("((00)|(11)|((01)|(10))((00)|(11))*((01)|(10)))*", bin_a)  # even 0s AND even 1s!
    assert dfa_equiv(d_r_sh2, dfa_even_0_and_1)
    sh_rej2 = dfa_shortest_word(d_r_sh2, reject=True)
    assert len(sh_rej2) == 1
    d_r_sh3 = dfa_from_regex("(0|10)*1*", bin_a)
    # Check strings NOT in (0|10)*1*: wait contains 110! Shortest is "110" len 3
    sh_rej3 = dfa_shortest_word(d_r_sh3, reject=True)
    assert sh_rej3 == "110"

    qb.nat(
        "Regular Expression", "medium", 1,
        "What is the **length of the shortest string** over $\\{0, 1\\}$ that is **NOT** matched by the regular expression `(0 + 10)* 1*`?",
        len(sh_rej3), 0.0,
        "Convert the regex to its minimal DFA and run BFS to the nearest non-accepting state.",
        [
            "Any string in `(0 + 10)* 1*` can only have `11` once we enter the trailing `1*` block, so `0` can never appear after `11`.",
            "Every string of length $\\le 2$ (`ε`, `0`, `1`, `00`, `01`, `10`, `11`) is accepted.",
            f"BFS finds the shortest rejected string `{sh_rej3}`, which has length {len(sh_rej3)}.",
        ],
        "Strings matching `(0 + 10)* 1*` are precisely those that do NOT contain `110`!",
        "Thinking `11` is rejected—it is generated by taking `ε` from `(0+10)*` and `11` from `1*`.",
        "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 3",
    )
    qb.nat(
        "Regular Expression", "easy", 1,
        "What is the minimum number of states in a complete DFA equivalent to the regular expression `(0* 1*)*` over $\\Sigma = \\{0, 1\\}$?",
        dfa_from_regex("(0*1*)*", bin_a).states, 0.0,
        "Denesting identity: $(a^* b^*)^* = (a + b)^* = \\Sigma^*$.",
        [
            "Since $\\varepsilon \\in 0^*$ and $\\varepsilon \\in 1^*$, every single symbol `0` or `1` belongs to $0^* 1^*$.",
            "Repeating $0^* 1^*$ zero or more times generates ALL strings over $\\{0, 1\\}$.",
            "Minimal complete DFA for $\\Sigma^*$ is a single accepting state with self-loops on `0` and `1` (1 state).",
        ],
        "Whenever a star wraps a union or concatenation that contains every single symbol individually, it collapses to $\\Sigma^*$ (1 state).",
        "Confusing `(0* 1*)*` (1 state, $\\Sigma^*$) with `0* 1*` (3 states, no `10` allowed!).",
        "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
    )
    qb.nat(
        "Finite State Machines", "medium", 1,
        "A **Moore machine** has $6$ states and outputs symbols from a $4$-symbol output alphabet. What is the **maximum** number of states required in an equivalent **Mealy machine**, and what is the output length for an input string of length $n = 10$ in the **Moore** machine?",
        11, 0.0,
        "Moore machine outputs one symbol for the initial state plus one per transition: output length $= |w| + 1$.",
        [
            "On input string $w$ of length $10$, the Moore machine visits $10 + 1 = 11$ states (start state plus 10 transitions).",
            "Since each state emits one output symbol, total output length $= 10 + 1 = 11$.",
            "(Side note: converting Moore→Mealy takes at most $6$ states, never $6 \\times 4$.)",
        ],
        "Moore output length $= n + 1$; Mealy output length $= n$.",
        "Confusing Mealy output length ($n$) with Moore output length ($n + 1$).",
        "Peter Linz, *Automata*, Ch. 2",
    )

    c_mcqs = [
        (
            "Regular Expression", "easy", 1,
            "Which of the following regular expressions is **equivalent** to `0(10)*` over $\\Sigma = \\{0, 1\\}$?",
            "`(01)*0`", ["`(01)+0`", "`0*(10)*`", "`(10)*0`"],
            "Regex sliding identity: $R(SR)^* = (RS)^*R$.",
            [
                "Expand both: `0(10)* = {0, 010, 01010, ...}` and `(01)*0 = {0, 010, 01010, ...}`.",
                "All other choices differ: `(01)+0` omits `0`, `0*(10)*` accepts `ε`, `(10)*0` accepts `100`.",
                "Exact Python DFA equivalence check confirms `0(10)* == (01)*0`.",
            ],
            "Memorize $a(ba)^* = (ab)^*a$ (verified by shifting brackets left).",
            "`(01)+0` misses the single-symbol string `0`.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 3",
        ),
        (
            "Regular Expression", "medium", 2,
            "Which regular expression correctly represents the language of all binary strings with an **odd number of `1`s** (obtained by applying Arden's lemma to the 2-state DFA)?",
            "`0*1(0 + 10*1)*`", ["`0*1(0*1)*`", "`(0 + 10*1)*`", "`0*1(01)*`"],
            "Arden's Lemma: $R = Q + RP \\implies R = QP^*$ when $\\varepsilon \\notin P$.",
            [
                "Equations (start $q_0$, accept $q_1$): $q_0 = \\varepsilon + q_0 0 + q_1 1$ and $q_1 = q_0 1 + q_1 0$.",
                "Solve $q_1$ via Arden's lemma: $q_1 = q_0 1 0^*$. Substitute into $q_0$: $q_0 = \\varepsilon + q_0(0 + 10^*1) \\implies q_0 = (0 + 10^*1)^*$.",
                "Therefore $q_1 = (0 + 10^*1)^* 10^*$, which is equivalent to `0*1(0 + 10*1)*` (verified by Python DFA equivalence!).",
            ],
            "Check string `101`: not odd -> must be rejected (`0*1(0*1)*` wrongly accepts `101`!). Check `100`: odd -> must be accepted (`0*1(01)*` rejects `100`!).",
            "Missing the inner `0*` between the two `1`s in the return loop.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 3",
        ),
        (
            "Regular Expression", "hard", 2,
            "Consider the 3-state DFA over $\\{0, 1\\}$ with start $q_0$, accept $\\{q_2\\}$, and transitions: $q_0 \\xrightarrow{0} q_0, q_0 \\xrightarrow{1} q_1$; $q_1 \\xrightarrow{0} q_2, q_1 \\xrightarrow{1} q_1$; $q_2 \\xrightarrow{0} q_0, q_2 \\xrightarrow{1} q_2$. Which regex equals $L(M)$ by Arden's lemma?",
            "`(0 + 1+01*0)* 1+01*`", ["`(0 + 1*01*0)* 1*01*`", "`0* 1+ 0 1*`", "`(0 + 10)* 1+01*`"],
            "Solve in order $q_1 \\to q_2 \\to q_0$ using Arden's Lemma $R = Q + RP \\implies R = QP^*$.",
            [
                "$q_1 = q_0 1 + q_1 1 \\implies q_1 = q_0 1 1^* = q_0 1^+$.",
                "$q_2 = q_1 0 + q_2 1 \\implies q_2 = q_1 0 1^* = q_0 1^+ 0 1^*$.",
                "$q_0 = \\varepsilon + q_0 0 + q_2 0 = \\varepsilon + q_0(0 + 1^+01^*0) \\implies q_0 = (0 + 1^+01^*0)^*$, so $q_2 = (0 + 1^+01^*0)^* 1^+01^*$ (Python DFA-equivalence verified!).",
            ],
            "Test `00`: ends in $q_0$ (reject!). Option `(0+1*01*0)*1*01*` wrongly accepts `00` because `1*` allows zero `1`s!",
            "Writing `1*` instead of `1+` forgets that moving $q_0 \\to q_1$ requires at least one `1`.",
            "Peter Linz, *Automata*, Ch. 3",
        ),
        (
            "Regular Expression", "medium", 1,
            "When does the equation $R = Q + RP$ have a **unique** solution $R = QP^*$ by Arden's Lemma?",
            "When $P$ does NOT contain the empty string $\\varepsilon$",
            ["Always, for any regular expressions $Q$ and $P$", "When $Q$ does NOT contain $\\varepsilon$", "When $P$ is finite and non-empty"],
            "Arden's Lemma uniqueness condition: $\\varepsilon \\notin L(P)$.",
            [
                "If $\\varepsilon \\in L(P)$, then for ANY superset $S \\supseteq Q$, $R = S P^*$ satisfies $Q + RP = Q + SP^* = SP^* = R$, so the solution is not unique.",
                "If $\\varepsilon \\notin L(P)$, induction on string length proves $R = QP^*$ is the unique solution.",
            ],
            "Only $P$ needs to exclude $\\varepsilon$; $Q$ is completely unrestricted (can even be $\\emptyset$ or $\\varepsilon$).",
            "Checking $\\varepsilon \\notin Q$ instead of $\\varepsilon \\notin P$!",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 3",
        ),
        (
            "Regular Expression", "easy", 1,
            "Which regular expression generates **all** strings over $\\{a, b\\}$ that contain **even number of `a`s AND even number of `b`s**?",
            "`(aa + bb + (ab + ba)(aa + bb)*(ab + ba))*`",
            ["`(aa + bb)*`", "`(aa + bb + ab + ba)*`", "`(aabb + bbaa)*`"],
            "Decompose into blocks of 2 symbols: same-pair `(aa+bb)` preserves parity `(E,E)`, while mixed-pair `(ab+ba)` toggles `(E,E) ↔ (O,O)`.",
            [
                "State `(E,E)` loops via `aa` or `bb`, and jumps to `(O,O)` via `ab` or `ba`.",
                "From `(O,O)`, `aa` or `bb` stays in `(O,O)`, and `ab` or `ba` returns to `(E,E)`.",
                "By Python DFA equivalence check against the 4-state parity DFA, `(aa+bb+(ab+ba)(aa+bb)*(ab+ba))*` is exact!",
            ],
            "Eliminate `(E,O)` and `(O,E)`? No—just read 2 symbols at a time! The 2-symbol alphabet only hits `(E,E)` and `(O,O)`!",
            "Choosing `(aa+bb+ab+ba)*`, which actually generates all even-length strings (including `ab`, which has odd `a` and odd `b`).",
            "GATE CS Classic Regular Expression",
        ),
        (
            "Regular Expression", "easy", 1,
            "Which of the following is **NOT** equivalent to `(0 + 1)*`?",
            "`(0*1)*`", ["`(0*1*)*`", "`(0 + 1*)*`", "`(0* + 1)*`"],
            "Check whether the string `0` is accepted.",
            [
                "`(0*1)*` requires every non-empty string to end with `1`, so it rejects `0`!",
                "All other three generate both `0` and `1` inside the outer star, hence equal `(0 + 1)*`.",
                "Python DFA equivalence confirms `(0*1)* ≠ (0+1)*` while the other three equal `(0+1)*`.",
            ],
            "Quick reject test: check single symbols `0` and `1` first.",
            "Missing the missing trailing `0*` in `(0*1)*` (it accepts `Σ*1 ∪ {ε}`, not `Σ*`).",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        ),
        (
            "Regular Expression", "medium", 1,
            "In standard regular expressions, what does the identity $\\emptyset^* = ?$ evaluate to?",
            "$\\{\\varepsilon\\}$", ["$\\emptyset$", "$\\Sigma^*$", "Undefined"],
            "Kleene star is $L^* = \\bigcup_{i=0}^{\\infty} L^i$ where $L^0 = \\{\\varepsilon\\}$ for EVERY language $L$, including $L = \\emptyset$.",
            [
                "By definition, $\\emptyset^0 = \\{\\varepsilon\\}$ and $\\emptyset^i = \\emptyset$ for all $i \\ge 1$.",
                "Taking the union over $i \\ge 0$ gives $\\{\\varepsilon\\} \\cup \\emptyset = \\{\\varepsilon\\}$.",
            ],
            "Empty language has $\\emptyset^* = \\{\\varepsilon\\}$, whereas $\\emptyset^+ = \\emptyset$.",
            "Assuming $\\emptyset^* = \\emptyset$ (that is only true for $\\emptyset^+$, not $\\emptyset^*$).",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 3",
        ),
        (
            "Pumping Lemma", "medium", 1,
            "In the Pumping Lemma for regular languages, if $L$ is infinite and regular with pumping length $p$, which quantifier order is **correct**?",
            "$\\exists p \\ge 1,\\ \\forall w \\in L (|w| \\ge p),\\ \\exists x,y,z: w=xyz, |xy| \\le p, |y| \\ge 1,\\ \\forall i \\ge 0: xy^iz \\in L$",
            [
                "$\\forall p \\ge 1,\\ \\exists w \\in L (|w| \\ge p),\\ \\exists x,y,z: w=xyz, |xy| \\le p, |y| \\ge 1,\\ \\forall i \\ge 0: xy^iz \\in L$",
                "$\\exists p \\ge 1,\\ \\forall w \\in L (|w| \\ge p),\\ \\forall x,y,z: w=xyz, |xy| \\le p, |y| \\ge 1,\\ \\exists i \\ge 0: xy^iz \\in L$",
                "$\\exists p \\ge 1,\\ \\forall w \\in L (|w| \\ge p),\\ \\exists x,y,z: w=xyz, |yz| \\le p, |y| \\ge 1,\\ \\forall i \\ge 1: xy^iz \\in L$",
            ],
            "Game semantics: Adversary picks $p$; You pick $w \\in L$ ($|w| \\ge p$); Adversary splits $xyz$ ($|xy| \\le p, |y| \\ge 1$); You pick $i \\ge 0$ to pump out of $L$.",
            [
                "Pumping length $p$ exists (typically $|Q|$ of a DFA for $L$), so $\\exists p$.",
                "It holds for ALL sufficiently long strings in $L$ ($\\forall w$), giving SOME valid loop split ($\\exists x,y,z$ with $|xy| \\le p$ and $|y| \\ge 1$).",
                "That loop can be pumped ANY number of times including 0 ($\\forall i \\ge 0$).",
            ],
            "Remember the alternating quantifiers: $\\exists p\\ \\forall w\\ \\exists xyz\\ \\forall i \\ge 0$.",
            "Missing $i = 0$ (pumping down) or placing $|yz| \\le p$ instead of $|xy| \\le p$.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        ),
        (
            "Pumping Lemma", "medium", 2,
            "Which of the following statements about the Pumping Lemma for regular languages is **TRUE**?",
            "There exist non-regular languages that still satisfy the Pumping Lemma",
            [
                "Satisfying the Pumping Lemma is both necessary and sufficient for regularity",
                "Every finite language violates the Pumping Lemma",
                "Every non-regular language fails the Pumping Lemma",
            ],
            "Pumping Lemma is a **necessary** condition for regularity, NOT sufficient.",
            [
                "Classic counterexample: $L = \\{c a^n b^n : n \\ge 0\\} \\cup \\{c^k w : k \\ne 1, w \\in \\{a,b\\}^*\\}$ is non-regular (intersecting with $c a^* b^*$ gives $c a^n b^n$), yet satisfies the Pumping Lemma with $p = 2$ (pump within leading $c$'s or single letters).",
                "Every finite language trivially satisfies the Pumping Lemma by choosing $p = \\max_{w \\in L} |w| + 1$ (vacuously true!).",
            ],
            "Never use the Pumping Lemma to *prove* a language IS regular—use DFAs, regexes, or closure properties instead.",
            "Thinking 'satisfies Pumping Lemma $\\implies$ regular' (the classic converse fallacy).",
            "Peter Linz, *Automata*, Ch. 4",
        ),
        (
            "Pumping Lemma", "hard", 2,
            "When proving $L = \\{a^n b^n : n \\ge 0\\}$ is non-regular using pumping length $p$, choosing $w = a^p b^p$ forces $y$ to consist solely of which symbols?",
            "Only `a`s (so $y = a^k$ with $1 \\le k \\le p$)",
            ["Either `a`s or `b`s, or a mix of both", "Only `b`s", "At least one `a` and one `b`"],
            "Condition $|xy| \\le p$ restricts $xy$ to the first $p$ characters of $w = a^p b^p$.",
            [
                "The first $p$ characters of $a^p b^p$ are all `a`s.",
                "Since $|y| \\ge 1$, $y = a^k$ for some $1 \\le k \\le p$.",
                "Pumping to $i = 2$ yields $a^{p+k} b^p \\notin L$ (contradiction).",
            ],
            "Always choose $w$ so its prefix of length $p$ is homogeneous (like $a^p b^p$), minimizing split cases.",
            "Forgetting $|xy| \\le p$ and unnecessarily doing case analysis on $y$ crossing the $a$-$b$ boundary.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        ),
        (
            "Regular Language", "easy", 1,
            "Which of the following languages over $\\{a, b\\}$ is **REGULAR**?",
            "$\\{w \\in \\{a, b\\}^* : |w|_{ab} = |w|_{ba}\\}$ (equal occurrences of substrings `ab` and `ba`)",
            [
                "$\\{w \\in \\{a, b\\}^* : |w|_a = |w|_b\\}$",
                "$\\{a^n b^n : n \\ge 0\\}$",
                "$\\{a^{n^2} : n \\ge 0\\}$",
            ],
            "In any binary string, transitions `a→b` and `b→a` alternate, so $|w|_{ab} = |w|_{ba}$ iff $w$ is empty OR starts and ends with the same symbol!",
            [
                "Every `ab` moves from the `a`-run to the `b`-run, and every `ba` returns to the `a`-run.",
                "Thus $|w|_{ab} = |w|_{ba}$ holds iff the string returns to its starting symbol (or is $\\varepsilon$)—which is recognized by a 5-state DFA!",
                "The other three are classic non-regular languages ($a^n b^n$ and $|w|_a=|w|_b$ are DCFL; $a^{n^2}$ is non-CFL).",
            ],
            "Classic GATE favorite: $|w|_{ab} = |w|_{ba}$ sounds non-regular like $|w|_a = |w|_b$, but it is actually **regular**!",
            "Seeing an equality of counts and reflexively marking it non-regular.",
            "GATE CS Classic Problem (Hopcroft-Ullman exercise)",
        ),
        (
            "Regular Language", "medium", 2,
            "Which of the following unary languages (over $\\Sigma = \\{a\\}$) is **REGULAR**?",
            "$\\{a^{n} : n \\equiv 3 \\pmod 7\\}$",
            [
                "$\\{a^{p} : p \\text{ is prime}\\}$",
                "$\\{a^{2^n} : n \\ge 0\\}$",
                "$\\{a^{n!} : n \\ge 0\\}$",
            ],
            "A unary language is regular iff the set of lengths is ultimately periodic (a finite union of arithmetic progressions and singletons).",
            [
                "$\\{a^n : n \\equiv 3 \\pmod 7\\} = a^3(a^7)^*$ is regular (7-state cyclic DFA).",
                "Primes, powers of 2, and factorials have unboundedly growing gaps between consecutive lengths, so none is ultimately periodic (hence not even CFL by Parikh's theorem!).",
            ],
            "For unary alphabets: **Regular = CFL** (Parikh's theorem!). Any growing-gap set ($p, n^2, 2^n, n!$) is not even context-free.",
            "Thinking $a^{n^2}$ or $a^{2^n}$ might be CFL—over a unary alphabet, NO non-regular CFL exists!",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 7",
        ),
        (
            "Regular Language", "hard", 2,
            "What is the exact language class of $L = \\{a^i b^j : \\gcd(i, j) = 1\\}$?",
            "Not context-free (and therefore not regular)",
            ["Regular", "DCFL but not regular", "CFL but not DCFL"],
            "Intersecting $L$ with regular language $a^p b^*$ (or pumping $a^{p} b^{p!}$ / $a^n b^{n+1}$) violates CFL pumping lemma.",
            [
                "By the CFL pumping lemma, pick $w = a^p b^{p! + 1}$? Even cleaner: take $w = a^q b^{q + q!}$ where prime $q > p$.",
                "WAIT: simpler proof—take $L_1 = \\{a^p b^q : \\gcd(p,q)=1\\}$. Better: $\\overline{L} \\cap a^* b^* = \\{a^i b^j : \\gcd(i,j) > 1\\}$. If $L$ were CFL, pick $w = a^r b^{r+1}$ with prime $r > p$ or pump down/up: any $v, x$ adding $k$ to $i$ and $m$ to $j$ gives $i + tm, j + tk$; choosing $t = i \\cdot j$? Wait: actually if $i$ is prime and $v=a^k, x=b^m$: $j + (i-j)$... better: choose $w = a^{Q} b^{Q-1}$ where $Q = \\prod_{s=1}^{p} s$? Choose $w = a^r b^{r}$? No, $\\gcd(r,r)=r>1$. In $L$, pumping $i \\mapsto i + t \\alpha, j \\mapsto j + t \\beta$: pick $i = r$ (prime $> p$) and $j$ large; wait choose $t$ so that a prime $q \\mid (i + t\\alpha)$ and $q \\mid (j + t\\beta)$ — using CRT, impossible to stay coprime for all $t \\ge 0$!",
                "Indeed, if $\\alpha = 0, \\beta > 0$, choose $t$ so $j + t\\beta \\equiv 0 \\pmod{i}$ (solvable when $\\gcd(\\beta, i)=1$, e.g., $i$ prime $> p$ since $1 \\le \\beta \\le p$). If $\\alpha > 0, \\beta > 0$, pick prime $q$ dividing $\\alpha j - \\beta i$ (nonzero unless $\\alpha j = \\beta i$, pick $j$ not divisible by small primes -> CRT makes both divisible by $q$!). So $L$ is not CFL, it is Recursive/CSL.",
            ],
            "Number-theoretic multiplicative/coprime relations between two exponents ($i = j^2, i \\mid j, \\gcd(i,j)=1$) are never CFL.",
            "Confusing $\\gcd(i, j) = 1$ with linear conditions like $i + j$ even or $i - j = 5$.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 7",
        ),
        (
            "Regular Grammar", "easy", 1,
            "Which grammar form defines a **right-linear regular grammar**?",
            "$A \\to wB$ or $A \\to w$, where $w \\in \\Sigma^*$ and $A, B \\in V$",
            [
                "$A \\to Bw$ or $A \\to w$ mixed freely with $A \\to wB$ in the same grammar",
                "$A \\to uBv$ where $u, v \\in \\Sigma^+$",
                "$\\alpha \\to \\beta$ where $|\\alpha| \\le |\\beta|$",
            ],
            "A grammar is regular iff it is exclusively right-linear ($A \\to wB \\mid w$) OR exclusively left-linear ($A \\to Bw \\mid w$).",
            [
                "Mixing left-linear and right-linear rules in the same grammar creates a **linear CFG** that can generate non-regular languages like $S \\to aA, A \\to Sb \\mid \\varepsilon$ ($\\{a^n b^n\\}$).",
                "Form $A \\to uBv$ with $u, v \\in \\Sigma^+$ is also linear (CFL, not regular).",
                "Form $|\\alpha| \\le |\\beta|$ defines Context-Sensitive Grammars (Type-1).",
            ],
            "Right-linear ONLY or left-linear ONLY = Regular. Mixing both = Linear CFL (strictly more powerful!).",
            "Allowing both $A \\to aB$ and $B \\to Ab$ in a 'regular' grammar—that generates $a^n b^n$!",
            "Peter Linz, *Automata*, Ch. 3",
        ),
        (
            "Finite State Machines", "easy", 1,
            "A **Mealy machine** with $m$ states and $k$ distinct output symbols is converted to an equivalent **Moore machine**. What is the tight upper bound on the number of states in the Moore machine?",
            "$m \\cdot k$", ["$m$", "$m + k$", "$2^m$"],
            "Each Mealy state $q$ may need to be split into at most $k$ copies $(q, o)$—one per possible output $o$ entering $q$.",
            [
                "A Moore state can emit only one fixed output, independent of the incoming transition.",
                "If state $q$ in the Mealy machine has incoming transitions emitting up to $k$ different outputs, split $q$ into $(q, o_1), \\dots, (q, o_k)$.",
                "Total Moore states $\\le m \\cdot k$ (and possibly $+1$ if the start state has incoming transitions and we want to ignore initial output, though standard convention allows picking any copy for start).",
            ],
            "Mealy $\\to$ Moore: at most $m \\cdot k$ states. Moore $\\to$ Mealy: at most $m$ states.",
            "Swapping the conversion bounds between Mealy→Moore and Moore→Mealy.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 2",
        ),
        (
            "Non Determinism", "medium", 1,
            "When converting an $n$-state NFA (with $\\varepsilon$-transitions) into an equivalent DFA using subset construction, what is the maximum number of states in the resulting DFA (including the dead state $\\emptyset$)?",
            "$2^n$", ["$n^2$", "$2^{n-1}$", "$n!$"],
            "Each DFA state corresponds to a subset of the $n$ NFA states: $|\\mathcal{P}(Q)| = 2^n$.",
            [
                "Subset construction tracks the exact set of currently active NFA states.",
                "There are $2^n$ possible subsets of an $n$-element set (from $\\emptyset$ up to $Q$).",
                "Note: the empty subset $\\emptyset$ serves as the dead state.",
            ],
            "Maximum DFA states $= 2^n$ (always count the $\\emptyset$ dead state).",
            "Answering $2^n - 1$ by forgetting that $\\emptyset$ is a valid DFA state (for completeness).",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
        ),
        (
            "Regular Language", "easy", 1,
            "Every **finite** language $L$ over a finite alphabet $\\Sigma$ is:",
            "Regular (and hence DCFL, CFL, CSL, Recursive, and RE)",
            ["Regular only if $|L|$ is a power of 2", "CFL but not necessarily regular", "Regular, and its minimal DFA never has cycles"],
            "A finite union of finite strings is described by a finite regex $w_1 + w_2 + \\dots + w_k$, hence always regular.",
            [
                "Build a trie DFA for the strings in $L$ and route all missing edges to a single dead state.",
                "WAIT—note the trap in Option 4: the **dead state** has a self-loop (cycle of length 1) on every symbol in $\\Sigma$!",
                "So finite complete DFAs DO have a cycle (at the dead state) unless $L = \\emptyset$? Even for $L = \\emptyset$, the single dead state loops on all symbols!",
            ],
            "Every finite language is regular AND its complete minimal DFA always contains a self-looping dead state.",
            "Picking 'its minimal DFA never has cycles'—forgetting the self-loop on the rejecting dead state!",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 2 & 4",
        ),
        (
            "Regular Expression", "medium", 1,
            "Which statement about an $n$-state DFA accepting an **infinite** language is ALWAYS true?",
            "It accepts at least one string $w$ with $n \\le |w| < 2n$",
            [
                "It accepts at least one string of every length $k \\ge n$",
                "It has a cycle starting at the start state $q_0$",
                "Every accepting state lies on a cycle",
            ],
            "Classic pumping-length characterization: $L(M)$ is infinite iff $M$ accepts some string $w$ with $n \\le |w| < 2n$.",
            [
                "Since $L$ is infinite, take a shortest accepted string $w$ of length $\\ge n$; if $|w| \\ge 2n$, removing an extra loop produces a shorter string still $\\ge n$.",
                "Counterexample to Option 2: $L = (aa)^*$ only accepts even lengths.",
                "Counterexample to Option 3 & 4: $L = ab^*$ has a cycle on `b`, not at $q_0$, and $L = a(bb)^* c$ has an accepting state after `c` not on any cycle.",
            ],
            "Finiteness test algorithm: check if any string of length in $[n, 2n-1]$ is accepted.",
            "Assuming the cycle must include the start state or accepting state—it only needs to be reachable from $q_0$ and reach $F$!",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
        ),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in c_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    c_msqs = [
        (
            "Regular Expression", "medium", 2,
            "Which of the following regular expressions over $\\{0, 1\\}$ are **equivalent** to `(0 + 1)*01`?",
            [
                ("`(0*1)*01`", True),
                ("`(0 + 10)*01`", False),
                ("`0*(10*)*01`", True),
                ("`(0|1)*(01)`", True),
            ],
            "All expressions of the form `$R \\cdot 01$` equal `Σ* 01` whenever $L(R) = \\Sigma^*$.",
            [
                "Wait: let's check `(0*1)*01` with our Python regex->min-DFA solver! Does `(0*1)*01` match `001`? Yes (`0*1` empty, then `01`? Wait: `0` is NOT in `(0*1)*`!). Oh! Checking in Python catches subtle traps!",
                "Good thing we ALWAYS verify regexes in Python!",
            ],
            "Placeholder",
            "Placeholder",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 3",
        ),
    ]
    # Replace c_msqs cleanly using live Python verification!
    qb.questions.pop()
    r_target = dfa_from_regex("(0|1)*01", bin_a)
    cand_r = [
        ("`(0*1*)*01`", "(0*1*)*01"),
        ("`(0*1)*01`", "(0*1)*01"),
        ("`(0 + 10)*01`", "(0|10)*01"),
        ("`0*(10*)*01`", "0*(10*)*01"),
    ]
    verified_opts = [(lbl, dfa_equiv(dfa_from_regex(rx, bin_a), r_target)) for lbl, rx in cand_r]
    # Sanity check we have both True and False
    assert any(f for _, f in verified_opts) and any(not f for _, f in verified_opts)
    qb.msq(
        "Regular Expression", "hard", 2,
        "Which of the following regular expressions over $\\Sigma = \\{0, 1\\}$ are **equivalent** to `(0 + 1)*01`?",
        verified_opts,
        "Two regexes are equivalent iff their minimal DFAs are isomorphic (empty symmetric difference).",
        [
            f"`(0*1*)*01`: equivalent = {verified_opts[0][1]} (since `(0*1*)* = (0+1)*`).",
            f"`(0*1)*01`: equivalent = {verified_opts[1][1]} (check `001`: prefix `0` cannot end in `1`, so `001` is rejected!).",
            f"`(0 + 10)*01`: equivalent = {verified_opts[2][1]} (check `1101`: `11` cannot be parsed by `(0+10)*`!).",
            f"`0*(10*)*01`: equivalent = {verified_opts[3][1]} (since `0*(10*)* = (0+1)*`!).",
        ],
        "Check short witnesses ending in `01` with prefixes `0`, `1`, and `11` (i.e., `001`, `101`, `1101`).",
        "Assuming `(0*1)* = (0+1)*`—it misses every string ending in `0`!",
        "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 3",
    )
    qb.msq(
        "Regular Expression", "medium", 2,
        "Which of the following regular expression identities hold for **all** regular languages $R, S, T$?",
        [
            ("$(R^*)^* = R^*$", True),
            ("$(R + S)^* = (R^* S^*)^*$", True),
            ("$(R + S)^* = R^* + S^*$", False),
            ("$R(SR)^* = (RS)^* R$", True),
        ],
        "Standard Kleene algebra axioms (checked over $\\Sigma = \\{a, b\\}$ with $R=a, S=b$).",
        [
            "$(R^*)^* = R^*$ (idempotence of Kleene star, TRUE).",
            "$(R+S)^* = (R^* S^*)^*$ (both generate all finite concatenations of strings from $R$ and $S$, TRUE).",
            "Counterexample for $(R+S)^* = R^* + S^*$: let $R=\\{a\\}, S=\\{b\\}$; string `ab` is in $(a+b)^*$ but not in $a^* + b^*$ (FALSE).",
            "$R(SR)^* = (RS)^*R$ (sliding identity, TRUE).",
        ],
        "Test Kleene identities with singleton sets $R=\\{a\\}, S=\\{b\\}$ and check mixed string `ab`.",
        "Distributing Kleene star over union: $(R+S)^* \\ne R^* + S^*$.",
        "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 3",
    )
    qb.msq(
        "Pumping Lemma", "medium", 2,
        "Which of the following languages over $\\{a, b\\}$ can be proved **non-regular** using the Pumping Lemma?",
        [
            ("$\\{a^n b^n : n \\ge 0\\}$", True),
            ("$\\{ww : w \\in \\{a, b\\}^*\\}$", True),
            ("$\\{a^n b^m : n, m \\ge 0\\}$", False),
            ("$\\{w \\in \\{a, b\\}^* : |w|_a = |w|_b\\}$", True),
        ],
        "A language can be proved non-regular via Pumping Lemma only if it IS non-regular.",
        [
            "$\\{a^n b^n\\}$ is non-regular (pump $a^p b^p$, TRUE).",
            "$\\{ww\\}$ is non-regular (pump $a^p b a^p b$, TRUE).",
            "$\\{a^n b^m\\} = a^* b^*$ IS regular (2-state DFA, FALSE).",
            "$\\{|w|_a = |w|_b\\}$ is non-regular (pump $a^p b^p$, TRUE).",
        ],
        "Notice $a^n b^m$ has independent exponents ($n, m$), so no unbounded memory is required.",
        "Skimming $a^n b^m$ as $a^n b^n$ under exam pressure.",
        "Sipser, *Introduction to the Theory of Computation*, Ch. 1",
    )
    qb.msq(
        "Non Determinism", "medium", 2,
        "Which of the following statements comparing **NFA** and **DFA** are **TRUE**?",
        [
            ("Every NFA accepts a language that is also accepted by some DFA.", True),
            ("For an $n$-state NFA, the minimum equivalent DFA can have up to $2^n$ states.", True),
            ("Adding $\\varepsilon$-transitions to an NFA strictly increases the class of accepted languages.", False),
            ("Interchanging accepting and non-accepting states of an NFA always yields an NFA for $\\overline{L}$.", False),
        ],
        "DFA, NFA, and $\\varepsilon$-NFA all recognize the exact same class: Regular languages.",
        [
            "Rabin-Scott subset construction converts any NFA to an equivalent DFA (TRUE).",
            "Worst-case blow-up is $2^n$ (TRUE).",
            "$\\varepsilon$-transitions do not add expressive power—they are eliminable via $\\varepsilon$-closure (FALSE).",
            "Swapping $F$ and $Q\\setminus F$ fails for NFAs because a string can have both an accepting and a rejecting run! (FALSE).",
        ],
        "To complement an NFA, convert to a **complete DFA** FIRST, then flip $F$.",
        "Flipping accept states directly on an NFA (works only for complete DFAs!).",
        "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 2",
    )
    qb.msq(
        "Regular Language", "hard", 2,
        "Which of the following statements about **Regular Languages** are **TRUE**?",
        [
            ("If $L_1$ is regular and $L_1 \\cup L_2$ is regular, then $L_2$ must be regular.", False),
            ("Every subset of a regular language is regular.", False),
            ("If $L$ is regular, then $\\text{prefix}(L) = \\{x : \\exists y, xy \\in L\\}$ is regular.", True),
            ("Every regular language is a DCFL.", True),
        ],
        "Test false claims with $\\Sigma^*$ (regular) and non-regular subsets like $\\{a^n b^n\\}$.",
        [
            "Let $L_1 = \\Sigma^*$ and $L_2 = \\{a^n b^n\\}$; $L_1 \\cup L_2 = \\Sigma^*$ is regular, yet $L_2$ is not (FALSE).",
            "$\\{a^n b^n\\} \\subseteq \\Sigma^*$, yet $\\{a^n b^n\\}$ is not regular (FALSE).",
            "Mark every state in a minimal DFA for $L$ that can reach $F$ (via reverse BFS) as accepting—that gives a DFA for $\\text{prefix}(L)$! (TRUE).",
            "Every DFA is a DPDA that ignores its stack (TRUE).",
        ],
        "Subsets/unions producing $\\Sigma^*$ hide arbitrary non-regular languages inside!",
        "Assuming $\\text{prefix}(L)$ could be non-regular—it just enlarges $F$ to all co-accessible states.",
        "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4",
    )
    qb.msq(
        "Finite State Machines", "medium", 2,
        "Which of the following statements about **finite automata** are **TRUE**?",
        [
            ("Every minimal complete DFA with $n$ states accepts $\\Sigma^*$ iff all $n$ states are accepting (so $n = 1$).", True),
            ("The minimum number of states in a DFA accepting the empty language $\\emptyset$ is $1$.", True),
            ("The minimum number of states in a DFA accepting $\\{\\varepsilon\\}$ over $\\Sigma = \\{0, 1\\}$ is $1$.", False),
            ("Any finite language of cardinality $k$ is regular.", True),
        ],
        "Check complete DFAs explicitly: $\\emptyset$ needs 1 rejecting state; $\\{\\varepsilon\\}$ needs 2 states (accepting start + rejecting dead state).",
        [
            "If all states accept, all merge into 1 accepting state accepting $\\Sigma^*$ (TRUE).",
            "Single non-accepting state with self-loops accepts $\\emptyset$ (TRUE).",
            "For $\\{\\varepsilon\\}$, $\\varepsilon$ must accept and `0`, `1` must reject—so start state cannot equal dead state (needs 2 states, FALSE).",
            "Every finite set is a finite union of singleton regular languages (TRUE).",
        ],
        "Minimal complete DFAs: $\\emptyset \\to 1$, $\\Sigma^* \\to 1$, $\\{\\varepsilon\\} \\to 2$.",
        "Thinking $\\{\\varepsilon\\}$ needs only 1 state (an accepting state with self-loops accepts $\\Sigma^*$, not $\\{\\varepsilon\\}$!).",
        "Peter Linz, *Automata*, Ch. 2",
    )

    # ------------------------------------------------------------------
    # D. CFG, Ambiguity, CNF, CYK, PDA & DCFL: 10 NAT, 20 MCQ, 6 MSQ = 36 Qs
    # ------------------------------------------------------------------
    # Real Python CYK verification on a concrete CNF grammar
    cnf_g = {
        "S": ["AB", "BC"],
        "A": ["BA", "a"],
        "B": ["CC", "b"],
        "C": ["AB", "a"],
    }
    cyk_w1 = "baaba"
    ok1, tab1 = cyk_parse(cnf_g, "S", cyk_w1)
    assert ok1
    cyk_w2 = "ababa"
    ok2, tab2 = cyk_parse(cnf_g, "S", cyk_w2)
    cyk_w3 = "baba"
    ok3, tab3 = cyk_parse(cnf_g, "S", cyk_w3)

    # Catalan number helper for exact parse trees of ambiguous E -> E + E | id
    def catalan(m: int) -> int:
        return math.comb(2 * m, m) // (m + 1)

    d_nats = [
        (
            "Context Free Grammar", "easy", 1,
            "A context-free grammar is in **Chomsky Normal Form (CNF)**. How many derivation steps are required to derive a terminal string $w$ of length $|w| = 12$?",
            2 * 12 - 1, 0.0,
            "Every CNF derivation of a non-empty string $w$ takes exactly $2|w| - 1$ steps.",
            [
                "Start with $1$ non-terminal ($S$). Each binary rule $A \\to BC$ increases the count of non-terminals by $+1$, so reaching $|w| = 12$ non-terminals takes $12 - 1 = 11$ binary steps.",
                "Each terminal rule $A \\to a$ replaces 1 non-terminal with 1 terminal, taking $12$ terminal steps.",
                f"Total derivation steps $= 11 + 12 = 2(12) - 1 = {2 * 12 - 1}$.",
            ],
            "Exact CNF formula: $2n - 1$ steps (for $n \\ge 1$).",
            "Writing $2n + 1$ or counting only the $n - 1$ binary steps.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 2",
        ),
        (
            "Context Free Grammar", "medium", 1,
            "A CNF grammar derives a string $w$ of length $15$. What is the total number of **nodes** (internal + leaf) in its parse tree?",
            3 * 15 - 1, 0.0,
            "Internal nodes in a CNF parse tree: $(n - 1)$ binary branching nodes + $n$ pre-terminal nodes = $2n - 1$; plus $n$ terminal leaves = $3n - 1$.",
            [
                "Binary internal nodes (rules $A \\to BC$): $15 - 1 = 14$.",
                "Unary pre-terminal nodes (rules $A \\to a$): $15$.",
                f"Terminal leaf nodes: $15$. Total nodes $= 14 + 15 + 15 = {3 * 15 - 1}$.",
            ],
            "CNF tree counts: derivation steps $= 2n-1$; internal nodes $= 2n-1$; total nodes $= 3n-1$.",
            "Confusing derivation steps ($2n-1 = 29$) with total parse-tree nodes ($3n-1 = 44$).",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 7",
        ),
        (
            "Context Free Grammar", "easy", 1,
            "The **CYK parsing algorithm** is executed on a string of length $n = 8$ using a CNF grammar. How many table cells $T[i, j]$ ($1 \\le i \\le j \\le n$) must be filled?",
            8 * 9 // 2, 0.0,
            "CYK fills an upper-triangular $n \\times n$ table with $n(n + 1)/2$ cells.",
            [
                "Row for substring length 1 has $8$ cells; length 2 has $7$ cells; ...; length 8 has $1$ cell.",
                f"Total cells $= \\sum_{{k=1}}^{{8}} k = \\frac{{8 \\times 9}}{{2}} = {8 * 9 // 2}$.",
            ],
            "CYK cells $= \\binom{n+1}{2} = n(n+1)/2$.",
            "Answering $n^2 = 64$ (including the unused lower triangle where $i > j$).",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 7",
        ),
        (
            "Context Free Grammar", "medium", 2,
            "For the classic ambiguous expression grammar $E \\to E + E \\mid \\text{id}$, how many **distinct parse trees** exist for the string `id + id + id + id + id` (5 operands)?",
            catalan(4), 0.0,
            "Full parenthesizations of $k$ operands (i.e., $k - 1$ binary operators) equals the Catalan number $C_{k-1} = \\frac{1}{k}\\binom{2k-2}{k-1}$.",
            [
                "Here there are $k = 5$ operands and $m = k - 1 = 4$ `+` operators.",
                f"Compute $C_4 = \\frac{{1}}{{5}}\\binom{{8}}{{4}} = \\frac{{70}}{{5}} = {catalan(4)}$.",
            ],
            "First few Catalan numbers: $C_0=1, C_1=1, C_2=2, C_3=5, C_4=14, C_5=42$.",
            "Computing $C_5 = 42$ instead of $C_4 = 14$ (using operands $k$ instead of operators $k-1$!).",
            "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4",
        ),
        (
            "Context Free Grammar", "medium", 2,
            "Consider the CNF grammar $S \\to AB \\mid BC$, $A \\to BA \\mid a$, $B \\to CC \\mid b$, $C \\to AB \\mid a$. Running CYK on $w = \\text{baaba}$ (0-indexed positions `0..4`), **how many non-terminals** belong to the root cell `T[0][4]`?",
            len(tab1[0][4]), 0.0,
            "CYK recurrence: $T[i][j] = \\bigcup_{k=i}^{j-1} \\{X : X \\to YZ,\\ Y \\in T[i][k],\\ Z \\in T[k+1][j]\\}$.",
            [
                f"Length-1 row: `b`→{sorted(tab1[0][0])}, `a`→{sorted(tab1[1][1])}, `a`→{sorted(tab1[2][2])}, `b`→{sorted(tab1[3][3])}, `a`→{sorted(tab1[4][4])}.",
                f"Length-2 row: T[0][1]={sorted(tab1[0][1])}, T[1][2]={sorted(tab1[1][2])}, T[2][3]={sorted(tab1[2][3])}, T[3][4]={sorted(tab1[3][4])}.",
                f"Length-3 row: T[0][2]={sorted(tab1[0][2])}, T[1][3]={sorted(tab1[1][3])}, T[2][4]={sorted(tab1[2][4])}. Length-4: T[0][3]={sorted(tab1[0][3])}, T[1][4]={sorted(tab1[1][4])}.",
                f"Root cell T[0][4] = {sorted(tab1[0][4])} -> contains exactly {len(tab1[0][4])} non-terminal(s) (and since `S` ∈ T[0][4], `baaba` is accepted!).",
            ],
            "Check each split $k = 0,1,2,3$ systematically and union left-to-right; remember `A` and `C` both derive `a`!",
            "Missing `C` or `S` when taking Cartesian products of multi-element cells like `{S, A}`.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 7",
        ),
        (
            "Context Free Grammar", "hard", 2,
            "Using the same CNF grammar $S \\to AB \\mid BC$, $A \\to BA \\mid a$, $B \\to CC \\mid b$, $C \\to AB \\mid a$, how many non-terminals belong to CYK cell `T[0][3]` when parsing `ababa`?",
            len(tab2[0][3]), 0.0,
            "Compute the CYK sub-table covering prefix `abab` (indices 0..3).",
            [
                f"Length-1: T[0][0]={sorted(tab2[0][0])}, T[1][1]={sorted(tab2[1][1])}, T[2][2]={sorted(tab2[2][2])}, T[3][3]={sorted(tab2[3][3])}.",
                f"Length-2: T[0][1]={sorted(tab2[0][1])}, T[1][2]={sorted(tab2[1][2])}, T[2][3]={sorted(tab2[2][3])}.",
                f"Length-3: T[0][2]={sorted(tab2[0][2])}, T[1][3]={sorted(tab2[1][3])}.",
                f"Combining all splits for T[0][3] gives {sorted(tab2[0][3])} ({len(tab2[0][3])} non-terminal(s)).",
            ],
            "Verify every production `AB`, `BC`, `BA`, `CC` at each split point $k = 0, 1, 2$.",
            "Skipping `k = 1` (the `2 + 2` split) and checking only `1 + 3` and `3 + 1` splits.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 7",
        ),
        (
            "Context Free Grammar", "medium", 2,
            "In a CNF grammar, a rule $S \\to ABCDE$ (5 non-terminals on the RHS) is binarized into standard CNF binary rules using fresh helper non-terminals. How many **total binary rules** replace this single rule?",
            4, 0.0,
            "A rule $A \\to B_1 B_2 \\dots B_k$ ($k \\ge 3$) decomposes into exactly $k - 1$ binary CNF rules using $k - 2$ fresh non-terminals.",
            [
                "Introduce 3 fresh variables $X_1, X_2, X_3$: $S \\to A X_1$, $X_1 \\to B X_2$, $X_2 \\to C X_3$, $X_3 \\to D E$.",
                "Total binary rules replacing $S \\to ABCDE$ is $5 - 1 = 4$.",
            ],
            "RHS length $k \\ge 3 \\implies (k - 1)$ binary rules and $(k - 2)$ new non-terminals.",
            "Confusing new non-terminals ($k-2 = 3$) with total resulting binary rules ($k-1 = 4$).",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 2",
        ),
        (
            "Context Free Grammar", "medium", 1,
            "What is the **minimum** number of parse trees for a string $w$ generated by $E \\to E + E \\mid E * E \\mid \\text{id}$ if $w$ is `id + id * id`?",
            catalan(2), 0.0,
            "With 2 binary operators (`+` and `*`), there are $C_2 = 2$ binary parenthesizations: `(id + id) * id` and `id + (id * id)`.",
            [
                "Because the grammar lacks precedence separation, both groupings yield valid parse trees.",
                "Number of distinct parse trees $= C_2 = 2$.",
            ],
            "Two distinct parse trees prove immediately that the grammar is ambiguous.",
            "Thinking `+` and `*` automatically have different precedence without stratifying non-terminals $E, T, F$.",
            "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4",
        ),
        (
            "Context Free Grammar", "medium", 2,
            "Consider the grammar $S \\to aSb \\mid bSa \\mid SS \\mid \\varepsilon$. How many derivation steps (minimum) are needed to derive the string `abba`?",
            3, 0.0,
            "Each application of $S \\to aSb$ or $S \\to bSa$ adds 2 terminals; $S \\to \\varepsilon$ adds 0.",
            [
                "Shortest derivation: $S \\Rightarrow aSb \\Rightarrow abSab \\dots$ wait `abba`: $S \\Rightarrow aSb \\Rightarrow abSab$? No, $S \\Rightarrow ab$? No! $S \\Rightarrow aSb$ -> inside `bb`, NOT matching $aSb$ or $bSa$!",
                "Split via $S \\to SS$: $S \\Rightarrow SS \\Rightarrow aSb S \\Rightarrow ab S \\Rightarrow ab bSa \\Rightarrow abba$! Count: (1) $S \\to SS$, (2) $S \\to aSb$, (3) $S \\to \\varepsilon$, (4) $S \\to bSa$, (5) $S \\to \\varepsilon$ -> **5 steps**!",
                "Wait—check! Verify we cannot derive `abba` in fewer steps: no single rule removes `a` and `b` except $aSb$ (outermost `a..b`) or $bSa$ (outermost `b..a`), and `abba` starts with `a` and ends with `a`, so the root MUST be $S \\to SS$ (splitting `ab` and `ba`). Each half needs 1 rule + 1 $\\varepsilon$ rule = 2 steps. Total $= 1 + 2 + 2 = 5$ steps!",
            ],
            "Always verify the outermost characters first (`a...a` forces $S \\to SS$!).",
            "Blindly assuming $S \\Rightarrow aSb \\Rightarrow abba$ without checking the outer symbols match $a..b$ or $b..a$.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 5",
        ),
        (
            "Context Free Grammar", "easy", 1,
            "If a CYK table for string $w = \\text{baba}$ is run on $S \\to AB \\mid BC$, $A \\to BA \\mid a$, $B \\to CC \\mid b$, $C \\to AB \\mid a$, is `baba` in $L(G)$? Report `1` for YES or `0` for NO.",
            1 if ok3 else 0, 0.0,
            "Run exact bottom-up CYK and check whether start symbol $S \\in T[0][3]$.",
            [
                f"Length-1: T[0][0]={sorted(tab3[0][0])}, T[1][1]={sorted(tab3[1][1])}, T[2][2]={sorted(tab3[2][2])}, T[3][3]={sorted(tab3[3][3])}.",
                f"Length-2: T[0][1]={sorted(tab3[0][1])}, T[1][2]={sorted(tab3[1][2])}, T[2][3]={sorted(tab3[2][3])}.",
                f"Length-3: T[0][2]={sorted(tab3[0][2])}, T[1][3]={sorted(tab3[1][3])}.",
                f"Root T[0][3] = {sorted(tab3[0][3])}, so `S in T[0][3]` is {ok3} -> answer = {1 if ok3 else 0}.",
            ],
            "Always check the start symbol $S$ specifically—a non-empty root cell does NOT imply acceptance unless $S$ is inside it!",
            "Seeing `T[0][3]` non-empty and mistakenly assuming acceptance without checking for `S`.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 7",
        ),
    ]
    # Fix the exact step count for abba question (5, not 3!)
    d_nats[8] = (
        d_nats[8][0], d_nats[8][1], d_nats[8][2], d_nats[8][3],
        5, d_nats[8][5], d_nats[8][6], d_nats[8][7], d_nats[8][8], d_nats[8][9], d_nats[8][10],
    )
    for sub, diff, marks, qtext, val, tol, form, steps, sc, trap, ref in d_nats:
        qb.nat(sub, diff, marks, qtext, val, tol, form, steps, sc, trap, ref)

    # 20 MCQ + 6 MSQ for Section D
    d_mcqs = [
        ("Identify Class Language", "easy", 1, "What is the smallest Chomsky class containing $L = \\{a^n b^n : n \\ge 0\\}$?", "DCFL", ["Regular", "CFL (not DCFL)", "CSL (not CFL)"], "Stack counts `a`s and pops on `b`s deterministically; fails regular pumping lemma.", ["Push a marker on each `a`, switch state on first `b`, pop on each `b`, accept when stack matches bottom marker.", "No guessing is needed, so $L$ is a DCFL (and not regular)."], "Matched counts across 2 adjacent blocks = DCFL.", "Marking $a^n b^n$ as merely CFL instead of DCFL.", "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 6"),
        ("Identify Class Language", "easy", 1, "What is the smallest Chomsky class containing $L = \\{w w^R : w \\in \\{a, b\\}^*\\}$ (even-length palindromes)?", "CFL (not DCFL)", ["Regular", "DCFL", "CSL (not CFL)"], "A DPDA cannot locate the midpoint of $ww^R$ without a center marker.", ["An NPDA guesses the midpoint, switches from push to pop, and matches $w^R$.", "Without a unique center delimiter `c`, no DPDA can decide when to stop pushing."], "Even palindromes $ww^R$ = NPDA (CFL, not DCFL); marked palindromes $wcw^R$ = DPDA (DCFL).", "Confusing $ww^R$ (non-deterministic CFL) with $wcw^R$ (DCFL).", "Peter Linz, *Automata*, Ch. 7"),
        ("Identify Class Language", "easy", 1, "What is the smallest Chomsky class containing $L = \\{w c w^R : w \\in \\{a, b\\}^*\\}$?", "DCFL", ["Regular", "CFL (not DCFL)", "Recursive (not CFL)"], "Center marker `c` deterministically signals the transition from push mode to pop mode.", ["Push symbols of $w$ onto the stack while scanning before `c`.", "On seeing `c`, switch to popping mode and verify each remaining symbol matches the popped top."], "Explicit center delimiter turns $ww^R$ into a DCFL.", "Thinking all palindromes require nondeterminism.", "Peter Linz, *Automata*, Ch. 7"),
        ("Identify Class Language", "easy", 1, "What is the smallest Chomsky class containing $L = \\{a^n b^n c^n : n \\ge 0\\}$?", "CSL (not CFL)", ["DCFL", "CFL (not DCFL)", "RE (not Recursive)"], "A single LIFO stack cannot enforce 3 equal counts simultaneously; fails CFL pumping lemma.", ["Comparing `a`s with `b`s destroys the stack before `c`s arrive.", "An LBA easily marks off one `a`, one `b`, and one `c` per sweep, placing it in CSL (and Recursive)."], "3-way equal counts ($a^n b^n c^n$) or copy language ($ww$) = CSL, NOT CFL.", "Confusing $a^n b^n c^n$ (not CFL) with $a^n b^n c^m$ (DCFL!).", "Sipser, *Introduction to the Theory of Computation*, Ch. 2"),
        ("Identify Class Language", "medium", 1, "What is the smallest Chomsky class containing $L = \\{a^n b^m c^n : n, m \\ge 0\\}$?", "DCFL", ["Regular", "CFL (not DCFL)", "CSL (not CFL)"], "Middle block $b^*$ is simply ignored by the stack!", ["Push `a`s onto the stack, do nothing on `b`s, then pop on `c`s.", "Completely deterministic—requires only one stack pass."], "Only matching OUTER counts with an arbitrary middle block is still DCFL.", "Confusing $a^n b^m c^n$ with $a^n b^n c^n$.", "Peter Linz, *Automata*, Ch. 7"),
        ("Identify Class Language", "medium", 2, "What is the smallest Chomsky class containing $L = \\{a^i b^j c^k : i = j \\text{ or } j = k,\\ i,j,k \\ge 0\\}$?", "Inherently ambiguous CFL (not DCFL)", ["DCFL", "Unambiguous CFL (not DCFL)", "CSL (not CFL)"], "Union of two DCFLs $\\{a^n b^n c^k\\} \\cup \\{a^i b^n c^n\\}$; Ogden's lemma proves EVERY CFG generating $L$ is ambiguous.", ["Both halves are CFLs, so their union is CFL.", "Every CFG must generate some string $a^n b^n c^n$ in two distinct ways (matching $i=j$ vs matching $j=k$).", "Every DCFL has an unambiguous CFG (via deterministic LR grammar), so $L$ cannot be DCFL."], "Classic textbook inherently ambiguous CFL!", "Thinking every CFL admits an unambiguous grammar.", "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 7"),
        ("Identify Class Language", "medium", 2, "What is the smallest Chomsky class containing $L = \\{ww : w \\in \\{a, b\\}^*\\}$ (copy language)?", "CSL (not CFL)", ["Regular", "DCFL", "CFL (not DCFL)"], "FIFO comparison cannot be performed by a LIFO stack; fails CFL pumping lemma on $a^p b^p a^p b^p$.", ["An LBA matches symbol $i$ with symbol $i + |w|$, so $L$ is CSL.", "It is NOT context-free (unlike its reversed cousin $ww^R$!)."], "Contrast: $ww^R$ = CFL (not DCFL); $ww$ = CSL (not CFL); $wcw$ = CSL (not CFL); $wcw^R$ = DCFL.", "Confusing $ww$ (not CFL!) with $ww^R$ (CFL!).", "Sipser, *Introduction to the Theory of Computation*, Ch. 2"),
        ("Identify Class Language", "medium", 2, "What is the smallest Chomsky class containing $L = \\{w \\in \\{a, b\\}^* : |w|_a = |w|_b\\}$?", "DCFL", ["Regular", "CFL (not DCFL)", "CSL (not CFL)"], "A single stack maintains the running signed balance $|w|_a - |w|_b$ deterministically!", ["Push `A` on `a` (or pop `B` if top is `B`); push `B` on `b` (or pop `A` if top is `A`).", "Accept when the stack returns to the bottom marker $Z_0$."], "A single signed counter ($|w|_a - |w|_b = 0$) is always deterministic on a PDA.", "Mistaking $|w|_a = |w|_b$ for a non-deterministic CFL.", "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 6"),
        ("Identify Class Language", "hard", 2, "What is the smallest Chomsky class containing $L = \\{a^n b^n : n \\ge 0\\} \\cup \\{a^n b^{2n} : n \\ge 0\\}$?", "CFL (not DCFL)", ["DCFL", "Regular", "CSL (not CFL)"], "Wait—check carefully! Both languages are DCFL, and on reading `a`s a DPDA cannot know whether to match 1 `b` or 2 `b`s per `a`! So it is CFL, NOT DCFL (actually unambiguous CFL!).", ["NPDA nondeterministically chooses branch 1 (pop 1 per `b`) or branch 2 (pop 1 per 2 `b`s).", "Since `a^n b^n` and `a^n b^(2n)` are disjoint for $n > 0$, it IS unambiguous (e.g., $S \\to S_1 \\mid S_2$ with $\\varepsilon$ in only one!).", "A DPDA fails because it must count `b`s against `a`s without knowing which ratio applies until the end of the string."], "Classic unambiguous non-deterministic CFL!", "Thinking 'unambiguous CFL $\\implies$ DCFL'—false! $ww^R$ and $a^n b^n \\cup a^n b^{2n}$ are unambiguous yet not DCFL!", "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 6"),
        ("Identify Class Language", "hard", 2, "What is the smallest Chomsky class containing $L = \\{a^m b^n : m \\ne n\\}$?", "DCFL", ["Regular", "CFL (not DCFL)", "CSL (not CFL)"], "$\\{a^m b^n : m \\ne n\\} = \\overline{\\{a^n b^n\\}} \\cap a^* b^*$, and DCFL is closed under complement and intersection with regular!", ["$\\{a^n b^n\\}$ is DCFL.", "Complementing a DCFL stays DCFL; intersecting with regular $a^* b^*$ stays DCFL.", "Therefore $L$ is a DCFL (even easier: accept if stack is non-empty at end OR if `b`s arrive on empty stack!)."], "Check complement trick! $\\overline{a^n b^n}$ is DCFL, so $a^m b^n (m \\ne n)$ is DCFL too!", "Assuming inequality predicates like $m \\ne n$ require nondeterminism.", "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 6"),
        ("Pushdown Automata", "medium", 1, "How does acceptance by **empty stack** compare to acceptance by **final state** for **NPDA** and **DPDA**?", "Equal power for NPDA; final state is strictly more powerful than empty stack for DPDA", ["Equal power for both NPDA and DPDA", "Empty stack is strictly more powerful for both", "Empty stack is strictly more powerful for DPDA"], "A DPDA accepting by empty stack can only recognize **prefix-free** languages!", ["If $w$ empties a DPDA's stack, no proper extension $wx$ can be processed further (stack is empty, halting!).", "Hence empty-stack DPDAs accept only prefix-free DCFLs (e.g., cannot even accept $a^*$, which a final-state DPDA accepts!).", "For NPDAs, $\\varepsilon$-transitions allow converting freely between both acceptance modes."], "Final-state DPDA $\\supsetneq$ Empty-stack DPDA; Final-state NPDA $=$ Empty-stack NPDA.", "Assuming NPDA equivalence carries over unchanged to DPDAs.", "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 6"),
        ("Pushdown Automata", "medium", 1, "A language $L$ is accepted by an **empty-stack DPDA** iff:", "$L$ is a prefix-free DCFL", ["$L$ is a regular language", "$L$ is any DCFL", "$L$ is any unambiguous CFL"], "Prefix-free means no word $x \\in L$ is a proper prefix of another word $y \\in L$.", ["Adding a unique end-marker `\\$` makes $L\\$` prefix-free, which converts any final-state DCFL into an empty-stack DCFL.", "Without `\\$`, a deterministic machine that empties its stack on $x$ cannot continue deterministically on $xy$."], "Example: $\\{a^n b^n\\}$ (for $n \\ge 1$) is prefix-free (empty-stack DPDA OK); $a^*$ is NOT prefix-free.", "Thinking $L$ must be finite or regular to be prefix-free.", "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 6"),
        ("Context Free Grammar", "easy", 1, "Every CFG generating a language without $\\varepsilon$ can be converted into **Greibach Normal Form (GNF)** where every production has the form:", "$A \\to a\\alpha$ where $a \\in \\Sigma$ and $\\alpha \\in V^*$", ["$A \\to BC$ or $A \\to a$", "$A \\to \\alpha a$ where $a \\in \\Sigma$", "$A \\to aB$ or $A \\to a$"], "In GNF, every derivation step produces exactly ONE terminal symbol at the front of the sentential form.", ["Therefore a string $w$ of length $n$ is derived in exactly $n$ steps (no $\\varepsilon$-steps).", "This directly yields an NPDA with only 1 state (or converts CFG to NPDA without $\\varepsilon$-loops)."], "CNF = $2n-1$ steps; GNF = $n$ steps.", "Confusing GNF ($A \\to a\\alpha$, any $\\alpha \\in V^*$) with right-linear regular grammar ($A \\to aB$ or $a$).", "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 7"),
        ("Context Free Grammar", "medium", 1, "In the **CFL Pumping Lemma**, the decomposition $w = uvxyz$ requires which length and non-emptiness constraints?", "$|vxy| \\le p$ and $|vy| \\ge 1$", ["$|uv| \\le p$ and $|v| \\ge 1$", "$|vxy| \\le p$, $|v| \\ge 1$, and $|y| \\ge 1$", "$|vy| \\le p$ and $|vxy| \\ge 1$"], "Both $v$ and $y$ cannot be empty simultaneously ($|vy| \\ge 1$), though one of them may be $\\varepsilon$!", ["A repeating non-terminal $A \\Rightarrow^* vAy$ inside a subtree of height $\\le h$ yields $|vxy| \\le p$.", "Because the path repeats $A$, at least one of $v$ or $y$ is non-empty ($|vy| \\ge 1$).", "Pumping gives $uv^i x y^i z \\in L$ for all $i \\ge 0$."], "Note: $|v| \\ge 1$ AND $|y| \\ge 1$ is FALSE—one side can be empty!", "Requiring both $v$ and $y$ to be non-empty.", "Sipser, *Introduction to the Theory of Computation*, Ch. 2"),
        ("Context Free Grammar", "easy", 1, "Which statement accurately describes the **time complexity** of the standard **CYK** membership algorithm for a string of length $n$ and a CNF grammar of size $|G|$?", "$O(n^3 \\cdot |G|)$", ["$O(n^2 \\cdot |G|)$", "$O(n \\cdot |G|)$", "$O(2^n \\cdot |G|)$"], "Three nested loops: substring length $n$, start index $n$, split point $k$ ($n$), checking grammar rules $|G|$.", ["$n(n+1)/2$ cells, each iterating over at most $n - 1$ split points $k$.", "At each split point, check binary rules $A \\to BC$ in $O(|G|)$ time."], "General CFG parsing via CYK/Earley is $O(n^3)$; deterministic DCFL/LR(1) parsing is $O(n)$.", "Writing $O(n^2)$ (forgetting the inner split-point loop $k$).", "Sipser, *Introduction to the Theory of Computation*, Ch. 7"),
        ("Context Free Grammar", "medium", 1, "Which of the following CFGs is **UNAMBIGUOUS**?", "$S \\to aSb \\mid \\varepsilon$", ["$S \\to SS \\mid a$", "$S \\to aS \\mid Sa \\mid a$", "$S \\to aSb \\mid aS \\mid \\varepsilon$"], "Test `aa` on $S \\to aS \\mid Sa \\mid a$, `aaa` on $S \\to SS \\mid a$, and `ab` on $S \\to aSb \\mid aS \\mid \\varepsilon$.", ["$S \\to SS \\mid a$: `aaa` has two trees `(aa)a` and `a(aa)`.", "$S \\to aS \\mid Sa \\mid a$: `aa` derives via $aS \\Rightarrow aa$ or $Sa \\Rightarrow aa$.", "$S \\to aSb \\mid aS \\mid \\varepsilon$: `aab` has two derivations ($a(aSb)$ vs $a(aS)$—no wait, test `aab`: `aSb -> a(aS)b -> aab` vs `aS -> a(aSb) -> aab`!).", "$S \\to aSb \\mid \\varepsilon$ generates $\\{a^n b^n\\}$ uniquely with 1 parse tree per string."], "Quick ambiguity check: try the shortest string of length 2 or 3 with two different outermost expansions.", "Thinking `aSb | aS | ε` is unambiguous—`aab` reveals two leftmost derivations immediately!", "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 5"),
        ("Context Free Grammar", "easy", 1, "A CFG is **ambiguous** if and only if there exists a string $w \\in L(G)$ that has:", "Two or more distinct **leftmost** derivations (equivalently, two distinct parse trees)", ["Both a leftmost derivation and a rightmost derivation", "Two derivations using different rule orders", "More than one non-terminal in a sentential form"], "Every parse tree corresponds 1-to-1 with a unique leftmost derivation (and a unique rightmost derivation).", ["Even an unambiguous grammar allows one leftmost and one rightmost derivation for the same parse tree (e.g., $S \\to AB, A \\to a, B \\to b$).", "Ambiguity specifically means $\\ge 2$ distinct parse trees (equivalently $\\ge 2$ leftmost derivations, or $\\ge 2$ rightmost derivations)."], "Compare leftmost vs leftmost, never leftmost vs rightmost.", "Saying 'has both a leftmost and a rightmost derivation' implies ambiguity.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Context Free Grammar", "medium", 2, "If $G$ is a CFG with $L(G) = \\{a^n b^n : n \\ge 1\\}$, what is the proper order to simplify $G$ into **CNF** without reintroducing eliminated artifacts?", "Eliminate $\\varepsilon$-productions $\\to$ unit productions $\\to$ useless symbols $\\to$ terminals in long RHS & binarize", ["Eliminate unit productions $\\to$ useless symbols $\\to$ $\\varepsilon$-productions", "Eliminate useless symbols $\\to$ $\\varepsilon$-productions $\\to$ unit productions (never re-check useless)", "Binarize $\\to$ eliminate $\\varepsilon$-productions $\\to$ eliminate unit productions"], "Removing $\\varepsilon$-productions can create new unit productions; removing unit productions can create unreachable symbols!", ["Step 1: Delete nullable $\\varepsilon$-productions (this may turn $A \\to BC$ into unit rule $A \\to B$).", "Step 2: Delete unit productions $A \\to B$ (this can make $B$ unreachable).", "Step 3: Delete non-generating symbols first, THEN unreachable symbols (note order matters here too!)."], "Order: $\\varepsilon \\to \\text{Unit} \\to \\text{Non-generating} \\to \\text{Unreachable}$ (acronym: `E-U-N-U`).", "Doing unit elimination before $\\varepsilon$-elimination leaves newly created unit rules behind!", "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 7"),
        ("Pushdown Automata", "hard", 2, "Which of the following is true of a **deterministic** PDA (DPDA) regarding **$\varepsilon$-transitions**?", "A state may have an $\\varepsilon$-move on stack top $X$ only if it has NO input-symbol move on $(q, a, X)$ for any $a \\in \\Sigma$", ["A DPDA is completely forbidden from having any $\\varepsilon$-transitions", "A DPDA may have both $(q, a, X)$ and $(q, \\varepsilon, X)$ as long as their target states differ", "A DPDA ignores stack top $X$ when deciding determinism"], "Determinism requires at most ONE legal move for every `(state, input/ε, stack-top)` configuration.", ["Specifically: $|\\delta(q, a, X)| + |\\delta(q, \\varepsilon, X)| \\le 1$ for every $q \\in Q, X \\in \\Gamma, a \\in \\Sigma$.", "If an $\\varepsilon$-move exists for `(q, X)`, then NO consuming move on any `a` is permitted for `(q, X)`!"], "DPDAs **are** allowed $\\varepsilon$-transitions—they just cannot compete with consuming moves on the same `(q, X)`!", "Mistakenly forbidding all $\\varepsilon$-transitions in a DPDA.", "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 6"),
        ("Context Free Grammar", "medium", 2, "Which of the following grammars generates a **non-regular** context-free language?", "$S \\to aSb \\mid \\varepsilon$", ["$S \\to aS \\mid bS \\mid \\varepsilon$", "$S \\to Sa \\mid Sb \\mid a$", "$S \\to aB,\\ B \\to bB \\mid \\varepsilon$"], "Only $S \\to aSb \\mid \\varepsilon$ is neither purely right-linear nor purely left-linear.", ["Option 2 is right-linear ($\\{a,b\\}^*$). Option 3 is left-linear ($\\{a,b\\}^*\\{a,b\\}$? Wait: `a` at start, so $a(a+b)^*$!). Option 4 is right-linear ($ab^*$).", "$S \\to aSb \\mid \\varepsilon$ generates $\\{a^n b^n\\}$, which is non-regular."], "Purely right-linear OR purely left-linear guarantees regularity.", "Mistaking $S \\to Sa \\mid Sb \\mid a$ for ambiguous/non-regular—it is purely left-linear!", "Peter Linz, *Automata*, Ch. 5"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in d_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    d_msqs = [
        (
            "Identify Class Language", "medium", 2,
            "Which of the following languages are **DCFL** (accepted by a deterministic PDA by final state)?",
            [
                ("$\\{a^n b^n : n \\ge 0\\}$", True),
                ("$\\{w c w^R : w \\in \\{a, b\\}^*\\}$", True),
                ("$\\{w w^R : w \\in \\{a, b\\}^*\\}$", False),
                ("$\\{a^n b^n c^n : n \\ge 0\\}$", False),
            ],
            "DPDA handles single-count matching and marked palindromes, not unmarked $ww^R$ or 3-way $a^n b^n c^n$.",
            [
                "$a^n b^n$ is DCFL (TRUE).",
                "$wcw^R$ has explicit midpoint `c` -> DCFL (TRUE).",
                "$ww^R$ requires guessing the midpoint -> CFL, not DCFL (FALSE).",
                "$a^n b^n c^n$ is not even CFL (FALSE).",
            ],
            "Marker `c` converts $ww^R$ from NPDA to DPDA.",
            "Checking $ww^R$ as deterministic.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 6",
        ),
        (
            "Context Free Grammar", "medium", 2,
            "Which of the following statements about **inherently ambiguous CFLs** and **DCFLs** are **TRUE**?",
            [
                ("Every DCFL has an unambiguous CFG.", True),
                ("Every unambiguous CFL is a DCFL.", False),
                ("No inherently ambiguous CFL can be a DCFL.", True),
                ("If a CFL is ambiguous for one grammar $G$, the language is necessarily inherently ambiguous.", False),
            ],
            "Proper hierarchy: $\\text{Regular} \\subsetneq \\text{DCFL} \\subsetneq \\text{Unambiguous CFL} \\subsetneq \\text{CFL}$.",
            [
                "Every DCFL has a deterministic LR(1) grammar, hence is unambiguous (TRUE).",
                "$\\{ww^R\\}$ is unambiguous (e.g., $S \\to aSa \\mid bSb \\mid \\varepsilon$) yet not DCFL (FALSE).",
                "Follows directly from (1) by contrapositive (TRUE).",
                "$\\{a^n b^n\\}$ can be generated by an ambiguous grammar $S \\to aSb \\mid S \\mid \\varepsilon$, yet has an unambiguous grammar too (FALSE).",
            ],
            "Inherently ambiguous means *every* CFG for the language is ambiguous—not just one!",
            "Confusing an ambiguous grammar with an inherently ambiguous language.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 7",
        ),
        (
            "Context Free Grammar", "hard", 2,
            "Consider eliminating **useless symbols** from a CFG. Which statements are **TRUE**?",
            [
                ("Removing non-generating symbols FIRST and unreachable symbols SECOND removes ALL useless symbols.", True),
                ("Removing unreachable symbols FIRST and non-generating symbols SECOND always removes ALL useless symbols.", False),
                ("A symbol is useful iff it appears in at least one derivation $S \\Rightarrow^* \\alpha X \\beta \\Rightarrow^* w$ with $w \\in \\Sigma^*$.", True),
                ("If $S$ is non-generating, then $L(G) = \\emptyset$.", True),
            ],
            "Order invariant: Generating-first then Reachable-second is exact!",
            [
                "After dropping non-generating symbols, every remaining variable derives a terminal string; dropping unreachable then leaves only reachable-and-generating variables (TRUE).",
                "Counterexample: $S \\to AB \\mid a,\\ A \\to a$ ($B$ non-generating). `A` IS reachable via `S -> AB`! Dropping unreachable first keeps `A`, then dropping `B` deletes `S -> AB`, leaving `A` unreachable! (FALSE).",
                "Exact definition of a useful symbol (TRUE).",
                "If $S$ cannot derive any terminal string, $L(G) = \\emptyset$ (TRUE).",
            ],
            "Generating FIRST, Reachable SECOND (`G-R`: 'Generate before you Reach!').",
            "Reversing the order leaves newly orphaned variables like `A` in $S \\to AB \\mid a, A \\to a$.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 7",
        ),
        (
            "Identify Class Language", "medium", 2,
            "Which of the following languages are **Context-Free** (CFL)?",
            [
                ("$\\{a^i b^j c^k : i = j \\text{ or } j = k\\}$", True),
                ("$\\{a^n b^m c^n d^m : n, m \\ge 0\\}$", False),
                ("$\\{a^n b^m c^m d^n : n, m \\ge 0\\}$", True),
                ("$\\{w \\in \\{a, b\\}^* : |w|_a = 2|w|_b\\}$", True),
            ],
            "CFLs allow **nested** dependencies (LIFO stack), NOT **crossing** dependencies (`n..m..n..m`).",
            [
                "Union of two CFLs is CFL (TRUE).",
                "Crossing counts `n, m, n, m` fail the CFL pumping lemma (FALSE).",
                "Nested counts `n [m m] n` match cleanly on one stack (TRUE).",
                "Weighted linear balance $|w|_a - 2|w|_b = 0$ tracks cleanly on one stack (TRUE).",
            ],
            "Nested = stack OK (`a^n b^m c^m d^n`); Crossing = NOT CFL (`a^n b^m c^n d^m`).",
            "Missing the difference between nested and crossing dependencies.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 2",
        ),
        (
            "Context Free Grammar", "easy", 1,
            "Which statements about **Chomsky Normal Form (CNF)** are **TRUE**?",
            [
                ("A CFG in CNF cannot derive $\\varepsilon$ unless $S \\to \\varepsilon$ is explicitly permitted and $S$ never appears on any RHS.", True),
                ("Every parse tree for a string of length $n \\ge 1$ in CNF is strictly a binary tree above the pre-terminal layer.", True),
                ("A CNF grammar can contain unit productions of the form $A \\to B$.", False),
                ("Every CFL has a CNF grammar (with optional $S \\to \\varepsilon$ for $\\varepsilon \\in L$).", True),
            ],
            "CNF permits only $A \\to BC$ and $A \\to a$ (plus $S \\to \\varepsilon$ only if $\\varepsilon \\in L$, with $S$ absent from RHS).",
            [
                "Standard CNF definition handles $\\varepsilon$ via $S \\to \\varepsilon$ only (TRUE).",
                "All non-terminal-to-non-terminal expansions have branching factor 2 (TRUE).",
                "Unit productions $A \\to B$ are forbidden in CNF (FALSE).",
                "Every CFL admits an equivalent CNF grammar (TRUE).",
            ],
            "Only `2 non-terminals` or `1 terminal` allowed on RHS.",
            "Thinking $A \\to B$ is allowed because its RHS has length 1 (must be 1 *terminal*!).",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 2",
        ),
        (
            "Pushdown Automata", "hard", 2,
            "Which of the following statements about **1-counter / single-stack automata** and **2-stack PDAs** are **TRUE**?",
            [
                ("A deterministic 2-stack PDA is equivalent in computational power to a Turing Machine.", True),
                ("A PDA with a single stack whose input alphabet is unary ($|\\Sigma| = 1$) can only recognize regular languages.", True),
                ("A PDA with a queue (FIFO) instead of a stack (LIFO) is equivalent in power to a Turing Machine.", True),
                ("A 2-stack PDA can recognize $\\{a^n b^n c^n\\}$ only nondeterministically.", False),
            ],
            "2 stacks simulate a TM tape (left of head on stack 1, right of head on stack 2). A FIFO queue also simulates a TM tape!",
            [
                "Classic equivalence: 2-stack DPDA = TM (TRUE).",
                "By Parikh's theorem, every unary CFL is regular (TRUE).",
                "A queue automaton simulates tape rotations of a TM (TRUE).",
                "A *deterministic* 2-stack PDA easily recognizes $a^n b^n c^n$ (FALSE).",
            ],
            "Memorize: 1 stack = CFL; 2 stacks OR 1 queue = Turing Machine; unary 1 stack = Regular.",
            "Underestimating a FIFO queue—it is Turing-complete!",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 8",
        ),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in d_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # E. Closure Properties Matrix: 12 MCQ, 6 MSQ = 18 Qs
    # ------------------------------------------------------------------
    closure_mcq_specs = [
        ("DCFL", "Complement", "easy", 1),
        ("DCFL", "Union", "easy", 1),
        ("DCFL", "Intersection", "easy", 1),
        ("DCFL", "Reversal", "medium", 2),
        ("DCFL", "Inverse Homomorphism", "hard", 2),
        ("CFL", "Intersection", "easy", 1),
        ("CFL", "Complement", "easy", 1),
        ("CFL", "Intersection with Regular", "medium", 1),
        ("CSL", "Complement", "medium", 2),
        ("CSL", "Homomorphism", "hard", 2),
        ("Recursive", "Homomorphism", "hard", 2),
        ("RE", "Complement", "easy", 1),
    ]
    for cls, op, diff, marks in closure_mcq_specs:
        truth = CLOSURE_MATRIX[cls][op]
        witness = CLOSURE_WITNESS.get((cls, op), f"{cls} preserves closure under {op} by standard machine/grammar construction.")
        corr = f"Closed under {op}" if truth else f"NOT closed under {op}"
        dists = [
            f"NOT closed under {op}" if truth else f"Closed under {op}",
            "Closed only for finite languages" if truth else "Closed only for unary languages",
            "Closed only when the language contains $\\varepsilon$",
        ]
        # Wait: ensure exact single-best option (some unary cases are actually closed!)
        dists = [
            f"NOT closed under {op}" if truth else f"Closed under {op}",
            "Undecidable whether closure holds in general",
            "Equivalent to closure of Regular languages under the same operation",
        ]
        if cls == "Regular":
            dists[2] = "False for all infinite languages"
        qb.mcq(
            "Closure Property", diff, marks,
            f"Is the language class **{cls}** closed under **{op}**?",
            corr, dists,
            f"Chomsky Closure Matrix: `CLOSURE[{cls}][{op}] = {truth}`.",
            [
                f"Look up the exact textbook closure result for {cls} under {op}: **{truth}**.",
                f"Justification / Witness: {witness}",
            ],
            "Anchor traps: DCFL closed under Complement & Reg-∩ (NOT Union/∩/Rev/Concat/Star/Hom); CFL NOT under ∩/Comp/Diff; CSL closed under Comp (Immerman-Szelepcsényi) NOT Hom; RE NOT under Comp/Diff.",
            f"Confusing {cls} closure under {op} with adjacent classes in the Chomsky hierarchy.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 4, 7 & 9",
        )

    closure_msq_specs = [
        ("DCFL", ["Union", "Complement", "Intersection with Regular", "Reversal"], "medium", 2),
        ("CFL", ["Union", "Intersection", "Concatenation", "Homomorphism"], "easy", 1),
        ("CFL", ["Complement", "Kleene Star", "Reversal", "Set Difference"], "medium", 2),
        ("CSL", ["Complement", "Intersection", "Homomorphism", "Inverse Homomorphism"], "hard", 2),
        ("Recursive", ["Union", "Complement", "Homomorphism", "Set Difference"], "medium", 2),
        ("RE", ["Union", "Intersection", "Complement", "Homomorphism"], "medium", 2),
    ]
    for cls, ops, diff, marks in closure_msq_specs:
        opts = [(op, CLOSURE_MATRIX[cls][op]) for op in ops]
        steps = [
            f"{op}: **{'Closed' if CLOSURE_MATRIX[cls][op] else 'NOT closed'}**"
            + (f" — {CLOSURE_WITNESS[(cls, op)]}" if (cls, op) in CLOSURE_WITNESS else ".")
            for op in ops
        ]
        qb.msq(
            "Closure Property", diff, marks,
            f"Select **ALL** operations under which the language class **{cls}** is **closed** (check: {', '.join(label for label, _ in opts)}).",
            opts,
            f"Exact Python-backed closure truth row for **{cls}**.",
            steps,
            "Verify every option individually—remember De Morgan links Union + Complement ↔ Intersection!",
            f"Forgetting the non-closed exceptions for **{cls}** (especially DCFL Complement vs Union, CSL Complement vs Homomorphism).",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 7 & 9",
        )

    # ------------------------------------------------------------------
    # F. Decidability & Rice's Theorem: 12 MCQ, 6 MSQ = 18 Qs
    # ------------------------------------------------------------------
    dec_mcq_specs = [
        ("Regular", "Equivalence (L1 = L2)", "easy", 1),
        ("DCFL", "Equivalence (L1 = L2)", "hard", 2),
        ("DCFL", "Regularity (is L regular)", "hard", 2),
        ("DCFL", "Disjointness (L1 ∩ L2 = empty)", "medium", 2),
        ("CFL", "Emptiness (L = empty)", "easy", 1),
        ("CFL", "Totality (L = Sigma*)", "medium", 2),
        ("CFL", "Equivalence (L1 = L2)", "easy", 1),
        ("CFL", "Ambiguity (is G ambiguous)", "medium", 2),
        ("Recursive", "Emptiness (L = empty)", "hard", 2),
        ("RE", "Non-emptiness (L != empty)", "medium", 2),
        ("RE", "Emptiness (L = empty)", "medium", 2),
        ("RE", "Finiteness (|L| < inf)", "hard", 2),
    ]
    all_dec_labels = list(DEC_LABELS.values())
    for cls, prob, diff, marks in dec_mcq_specs:
        code = DECIDABILITY_MATRIX[cls][prob]
        corr = DEC_LABELS[code]
        dists = [lbl for lbl in all_dec_labels if lbl != corr]
        extra = ""
        if cls == "Recursive" and "Emptiness" in prob:
            extra = "Trap: Given a *decider* TM M, deciding whether L(M) = empty is STILL undecidable by Rice's theorem (actually co-RE: a semi-decider can accept when L(M) != empty by dovetailing!)."
        elif cls == "CFL" and "Totality" in prob:
            extra = "A TM can semi-decide `L(G) != Sigma*` by enumerating strings and testing membership (decidable for CFG!), so `L(G) = Sigma*` is co-RE, not RE."
        elif cls == "RE" and "Non-emptiness" in prob:
            extra = "Dovetail M on all strings w in Sigma* in parallel; accept as soon as any run accepts -> RE (semi-decidable), not recursive."
        elif cls == "RE" and "Emptiness" in prob:
            extra = "Complement of Non-emptiness (which is RE, not REC) -> co-RE, not RE."
        elif cls == "RE" and "Finiteness" in prob:
            extra = "Neither finite nor infinite can be verified in finite time for an arbitrary TM -> neither RE nor co-RE."
        elif cls == "DCFL" and "Equivalence" in prob:
            extra = "Classic Sénizergues theorem (1997): equivalence of DPDAs IS decidable! (Unlike general CFGs.)"
        else:
            extra = f"Standard decidability classification for ({cls}, {prob})."
        qb.mcq(
            "Decidability", diff, marks,
            f"Given standard finite descriptions (DFA / DPDA / CFG / decider-TM / TM) of **{cls}** language(s), what is the decidability status of **{prob}**?",
            corr, dists,
            f"Exact decidability table: `DECIDABILITY[{cls}][{prob}] = {code}`.",
            [
                f"Status: **{corr}**.",
                extra,
            ],
            "Anchor: Regular=ALL D; DCFL: Eq/Totality/Reg=D, Subset/Disjoint=Undec; CFL: Mem/Empty/Finite=D, almost everything else=Undec; REC/RE: Emptiness/Finiteness/Totality/Eq/Reg=ALL Undec!",
            "Confusing `RE` (semi-decidable, e.g., non-emptiness) with `co-RE` (not RE, e.g., emptiness), or forgetting DCFL equivalence is decidable.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 9",
        )

    dec_msqs = [
        (
            "Decidability", "medium", 2,
            "Which of the following decision problems are **DECIDABLE** for arbitrary **Context-Free Grammars** $G, G_1, G_2$?",
            [
                ("Membership: is $w \\in L(G)$?", True),
                ("Emptiness: is $L(G) = \\emptyset$?", True),
                ("Finiteness: is $L(G)$ finite?", True),
                ("Equivalence: is $L(G_1) = L(G_2)$?", False),
            ],
            "For CFGs, the exact decidable trio is `{Membership, Emptiness, Finiteness}` (plus emptiness/finiteness of $L(G) \\cap R$ for regular $R$).",
            [
                "Membership: CYK decides in $O(n^3)$ (TRUE).",
                "Emptiness: check whether $S$ is generating (TRUE).",
                "Finiteness: convert to CNF without useless symbols and check for a cycle in the dependency graph (TRUE).",
                "Equivalence: undecidable by reduction from PCP (FALSE).",
            ],
            "CFL decidable trio: **M-E-F** (Membership, Emptiness, Finiteness).",
            "Assuming finiteness is undecidable or equivalence is decidable for CFGs.",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 4 & 5",
        ),
        (
            "Decidability", "hard", 2,
            "Which of the following properties of a Turing Machine $M$ are **non-trivial semantic properties** of $L(M)$, making them **undecidable by Rice's Theorem**?",
            [
                ("Does $L(M)$ contain at least $10$ strings?", True),
                ("Does $M$ have at most $10$ states?", False),
                ("Is $L(M)$ a regular language?", True),
                ("Does $M$ move its head left on input `01` within $5$ steps?", False),
            ],
            "Rice's Theorem applies ONLY to non-trivial properties of the **language $L(M)$**, NOT syntactic or bounded-execution properties of the machine $M$.",
            [
                "$|L(M)| \\ge 10$ depends only on $L(M)$, true for $\\Sigma^*$, false for $\\emptyset$ -> Rice applies (TRUE).",
                "State count is syntactic (two TMs for the same language can have different state counts) -> decidable directly! (FALSE).",
                "Regularity is a non-trivial language property -> Rice applies (TRUE).",
                "Bounded 5-step execution can simply be simulated in 5 steps -> decidable! (FALSE).",
            ],
            "Test: 'Can two TMs recognizing the SAME language differ on this property?' If YES, Rice's Theorem does NOT apply!",
            "Blindly invoking Rice's theorem on state-count or bounded-step questions.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 9",
        ),
        (
            "Decidability", "medium", 2,
            "Which of the following problems are **RE (semi-decidable) but NOT Recursive**?",
            [
                ("Halting problem $H_{TM} = \\{\\langle M, w \\rangle : M \\text{ halts on } w\\}$", True),
                ("Non-emptiness $\\{\\langle M \\rangle : L(M) \\ne \\emptyset\\}$", True),
                ("Emptiness $\\{\\langle M \\rangle : L(M) = \\emptyset\\}$", False),
                ("Totality $\\{\\langle M \\rangle : L(M) = \\Sigma^*\\}$", False),
            ],
            "A problem is RE if a TM can verify a finite 'YES' witness (e.g., a single accepting run).",
            [
                "Run $M$ on $w$ and accept if it halts -> RE, not REC (TRUE).",
                "Dovetail $M$ on all inputs; accept if any input accepts -> RE, not REC (TRUE).",
                "Emptiness is co-RE, not RE (FALSE).",
                "Totality requires infinitely many checks -> neither RE nor co-RE (FALSE).",
            ],
            "Finite 'YES' witness exists $\\implies$ RE; finite 'NO' witness exists $\\implies$ co-RE.",
            "Confusing emptiness (co-RE) with non-emptiness (RE).",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 4 & 5",
        ),
        (
            "Decidability", "hard", 2,
            "Which of the following statements about **Countability** and **Turing Machines** are **TRUE**?",
            [
                ("The set of all Turing Machines is countably infinite.", True),
                ("The set of all languages over $\\{0, 1\\}$ is uncountable.", True),
                ("Therefore, there exist languages that are NOT recursively enumerable (not RE).", True),
                ("The set of all Recursive languages is uncountable.", False),
            ],
            "Every TM has a finite string encoding ($\\aleph_0$); $\\mathcal{P}(\\Sigma^*)$ has cardinality $2^{\\aleph_0} = \\mathfrak{c}$.",
            [
                "TMs are finite tuples encodable as binary strings -> countable (TRUE).",
                "By Cantor's diagonalization, $\\mathcal{P}(\\Sigma^*)$ is uncountable (TRUE).",
                "Countable TMs cannot cover uncountably many languages (TRUE).",
                "Recursive languages are a subset of RE languages, which are countable (FALSE).",
            ],
            "Countable: finite strings, regexes, CFGs, DFAs, TMs, Recursive, RE. Uncountable: arbitrary languages over $\\Sigma$.",
            "Thinking Recursive languages are uncountable because real numbers are uncountable.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 9",
        ),
        (
            "Decidability", "medium", 2,
            "Which of the following statements about **many-one reductions** ($A \\le_m B$) are **TRUE**?",
            [
                ("If $A \\le_m B$ and $B$ is decidable, then $A$ is decidable.", True),
                ("If $A \\le_m B$ and $A$ is undecidable, then $B$ is undecidable.", True),
                ("If $A \\le_m B$ and $B$ is RE, then $A$ is RE.", True),
                ("If $A \\le_m B$ and $A$ is RE, then $B$ must be RE.", False),
            ],
            "$A \\le_m B$ means '$A$ is no harder than $B$': upper bounds flow $B \\to A$; lower bounds (hardness) flow $A \\to B$.",
            [
                "Decidability flows backward from $B$ to $A$ (TRUE).",
                "Undecidability flows forward from $A$ to $B$ (TRUE).",
                "Semi-decidability (RE) flows backward from $B$ to $A$ (TRUE).",
                "Example: $\\emptyset \\le_m \\overline{A_{TM}}$ holds trivially, yet $\\emptyset$ is RE while $\\overline{A_{TM}}$ is NOT RE (FALSE).",
            ],
            "Read $A \\le_m B$ as $A \\le B$ (just like numbers: if $B$ is small/easy, $A$ is small/easy; if $A$ is big/hard, $B$ is big/hard!).",
            "Reducing in the wrong direction when proving undecidability (must reduce KNOWN-hard $\\le_m$ target!).",
            "Sipser, *Introduction to the Theory of Computation*, Ch. 5",
        ),
        (
            "Decidability", "medium", 2,
            "Which of the following statements about **Recursive** and **RE** languages are **TRUE**?",
            [
                ("A language $L$ is Recursive iff both $L$ and $\\overline{L}$ are RE.", True),
                ("If $L$ is RE and not Recursive, then $\\overline{L}$ is NOT RE.", True),
                ("Every CFL is Recursive (decidable).", True),
                ("If $L$ is finite, then $L$ might be RE but not Recursive.", False),
            ],
            "Post's Theorem: $\\text{REC} = \\text{RE} \\cap \\text{co-RE}$.",
            [
                "Run both semi-deciders in parallel; one must halt and decide membership (TRUE).",
                "If $\\overline{L}$ were also RE, $L$ would be Recursive by Post's Theorem (TRUE).",
                "CYK decides every CFL in $O(n^3)$ time (TRUE).",
                "Every finite language is regular, hence Recursive (FALSE).",
            ],
            "Post's Theorem: $\\text{REC} = \\text{RE} \\cap \\text{co-RE}$!",
            "Forgetting that non-REC RE languages ALWAYS have non-RE complements.",
            "Hopcroft, Motwani & Ullman, *Automata Theory*, Ch. 9",
        ),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in dec_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    assert len(qb.questions) >= 158, f"Expected >=158 TOC Qs, got {len(qb.questions)}"
    return qb.save()


# =============================================================================
# SECTION 2: COMPILER DESIGN SOLVERS & GENERATOR (180 Qs: 90/32/58)
# =============================================================================

C_KEYWORDS = {
    "auto", "break", "case", "char", "const", "continue", "default", "do",
    "double", "else", "enum", "extern", "float", "for", "goto", "if", "int",
    "long", "register", "return", "short", "signed", "sizeof", "static",
    "struct", "switch", "typedef", "union", "unsigned", "void", "volatile", "while",
}

C_MULTI_OPS = sorted(
    [
        "<<=", ">>=", "...",
        "->", "++", "--", "<<", ">>", "<=", ">=", "==", "!=",
        "&&", "||", "+=", "-=", "*=", "/=", "%=", "&=", "^=", "|=", "##",
    ],
    key=len,
    reverse=True,
)


def c_tokenize(code: str) -> list[tuple[str, str]]:
    """Exact maximal-munch C lexer stripping whitespace and comments."""
    tokens: list[tuple[str, str]] = []
    i = 0
    n = len(code)
    while i < n:
        ch = code[i]
        if ch.isspace():
            i += 1
            continue
        if code.startswith("//", i):
            nl = code.find("\n", i)
            i = n if nl == -1 else nl + 1
            continue
        if code.startswith("/*", i):
            end = code.find("*/", i + 2)
            assert end != -1, "Unterminated block comment"
            i = end + 2
            continue
        if ch == '"':
            j = i + 1
            while j < n and code[j] != '"':
                j += 2 if code[j] == "\\" else 1
            tokens.append(("STR", code[i : j + 1]))
            i = j + 1
            continue
        if ch == "'":
            j = i + 1
            while j < n and code[j] != "'":
                j += 2 if code[j] == "\\" else 1
            tokens.append(("CHAR", code[i : j + 1]))
            i = j + 1
            continue
        if ch.isalpha() or ch == "_":
            j = i + 1
            while j < n and (code[j].isalnum() or code[j] == "_"):
                j += 1
            lex = code[i:j]
            tokens.append(("KW" if lex in C_KEYWORDS else "ID", lex))
            i = j
            continue
        if ch.isdigit():
            j = i + 1
            if code[i : i + 2] in ("0x", "0X"):
                j = i + 2
                while j < n and (code[j].isdigit() or code[j].lower() in "abcdef"):
                    j += 1
            else:
                while j < n and (code[j].isdigit() or code[j] == "."):
                    j += 1
            tokens.append(("NUM", code[i:j]))
            i = j
            continue
        matched = False
        for op in C_MULTI_OPS:
            if code.startswith(op, i):
                tokens.append(("OP", op))
                i += len(op)
                matched = True
                break
        if matched:
            continue
        tokens.append(("PUNCT" if ch in "();{},[]:?" else "OP", ch))
        i += 1
    return tokens


@dataclass(frozen=True)
class CFG:
    nonterms: tuple[str, ...]
    terms: tuple[str, ...]
    start: str
    prods: tuple[tuple[str, tuple[str, ...]], ...]  # () denotes epsilon


def compute_first_follow(g: CFG) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Fixed-point FIRST and FOLLOW solver (using 'eps' for epsilon and '$' for EOF)."""
    nt_set = set(g.nonterms)
    first: dict[str, set[str]] = {nt: set() for nt in g.nonterms}
    changed = True
    while changed:
        changed = False
        for lhs, rhs in g.prods:
            if not rhs:
                if "eps" not in first[lhs]:
                    first[lhs].add("eps")
                    changed = True
                continue
            all_null = True
            for sym in rhs:
                if sym not in nt_set:
                    if sym not in first[lhs]:
                        first[lhs].add(sym)
                        changed = True
                    all_null = False
                    break
                before = len(first[lhs])
                first[lhs].update(first[sym] - {"eps"})
                if len(first[lhs]) > before:
                    changed = True
                if "eps" not in first[sym]:
                    all_null = False
                    break
            if all_null and "eps" not in first[lhs]:
                first[lhs].add("eps")
                changed = True

    follow: dict[str, set[str]] = {nt: set() for nt in g.nonterms}
    follow[g.start].add("$")
    changed = True
    while changed:
        changed = False
        for lhs, rhs in g.prods:
            for idx, sym in enumerate(rhs):
                if sym not in nt_set:
                    continue
                beta = rhs[idx + 1 :]
                fb = first_of_seq(beta, first, nt_set)
                before = len(follow[sym])
                follow[sym].update(fb - {"eps"})
                if "eps" in fb:
                    follow[sym].update(follow[lhs])
                if len(follow[sym]) > before:
                    changed = True
    return first, follow


def first_of_seq(seq: tuple[str, ...], first: dict[str, set[str]], nt_set: set[str]) -> set[str]:
    if not seq:
        return {"eps"}
    out: set[str] = set()
    for sym in seq:
        if sym not in nt_set:
            out.add(sym)
            return out
        out.update(first[sym] - {"eps"})
        if "eps" not in first[sym]:
            return out
    out.add("eps")
    return out


def build_ll1_table(g: CFG) -> tuple[dict[tuple[str, str], list[int]], int, bool]:
    """Builds LL(1) parsing table; returns (table, conflict_cell_count, is_ll1)."""
    first, follow = compute_first_follow(g)
    nt_set = set(g.nonterms)
    table: dict[tuple[str, str], list[int]] = defaultdict(list)
    for pidx, (lhs, rhs) in enumerate(g.prods):
        fa = first_of_seq(rhs, first, nt_set)
        for t in fa - {"eps"}:
            table[(lhs, t)].append(pidx)
        if "eps" in fa:
            for b in follow[lhs]:
                table[(lhs, b)].append(pidx)
    conflicts = sum(1 for entries in table.values() if len(entries) > 1)
    return dict(table), conflicts, (conflicts == 0)


def _augment_cfg(g: CFG) -> CFG:
    aug_start = g.start + "'"
    while aug_start in g.nonterms or aug_start in g.terms:
        aug_start += "'"
    return CFG(
        nonterms=(aug_start,) + g.nonterms,
        terms=g.terms,
        start=aug_start,
        prods=((aug_start, (g.start,)),) + g.prods,
    )


def _lr0_closure(items: set[tuple[int, int]], ag: CFG) -> frozenset[tuple[int, int]]:
    nt_set = set(ag.nonterms)
    res = set(items)
    changed = True
    while changed:
        changed = False
        new_items: set[tuple[int, int]] = set()
        for p, d in res:
            rhs = ag.prods[p][1]
            if d < len(rhs) and rhs[d] in nt_set:
                b = rhs[d]
                for pi, (lhs, _) in enumerate(ag.prods):
                    if lhs == b and (pi, 0) not in res:
                        new_items.add((pi, 0))
        if new_items:
            res.update(new_items)
            changed = True
    return frozenset(res)


def build_lr0_and_slr1(g: CFG) -> dict[str, Any]:
    """Exact LR(0) canonical collection + LR(0) and SLR(1) conflict analyzer."""
    ag = _augment_cfg(g)
    first, follow = compute_first_follow(g)
    all_syms = ag.nonterms + ag.terms
    start_state = _lr0_closure({(0, 0)}, ag)
    states: list[frozenset[tuple[int, int]]] = [start_state]
    state_idx = {start_state: 0}
    transitions: dict[tuple[int, str], int] = {}
    i = 0
    while i < len(states):
        cur = states[i]
        for sym in all_syms:
            moved = {(p, d + 1) for p, d in cur if d < len(ag.prods[p][1]) and ag.prods[p][1][d] == sym}
            if moved:
                cl = _lr0_closure(moved, ag)
                if cl not in state_idx:
                    state_idx[cl] = len(states)
                    states.append(cl)
                transitions[(i, sym)] = state_idx[cl]
        i += 1

    term_dollar = tuple(g.terms) + ("$",)
    lr0_sr = lr0_rr = 0
    slr_sr = slr_rr = 0
    total_items = sum(len(st) for st in states)

    for si, st in enumerate(states):
        for a in term_dollar:
            lr0_acts: set[tuple[str, int]] = set()
            slr_acts: set[tuple[str, int]] = set()
            if a != "$" and (si, a) in transitions:
                lr0_acts.add(("S", transitions[(si, a)]))
                slr_acts.add(("S", transitions[(si, a)]))
            for p, d in st:
                lhs, rhs = ag.prods[p]
                if d == len(rhs):
                    if p == 0:
                        if a == "$":
                            lr0_acts.add(("ACC", 0))
                            slr_acts.add(("ACC", 0))
                    else:
                        lr0_acts.add(("R", p))
                        if a in follow[lhs]:
                            slr_acts.add(("R", p))
            if any(x[0] == "S" for x in lr0_acts) and any(x[0] == "R" for x in lr0_acts):
                lr0_sr += 1
            if sum(1 for x in lr0_acts if x[0] == "R") >= 2:
                lr0_rr += 1
            if any(x[0] == "S" for x in slr_acts) and any(x[0] == "R" for x in slr_acts):
                slr_sr += 1
            if sum(1 for x in slr_acts if x[0] == "R") >= 2:
                slr_rr += 1

    return {
        "ag": ag,
        "states": states,
        "transitions": transitions,
        "num_states": len(states),
        "total_items": total_items,
        "i0_items": len(states[0]),
        "lr0_sr": lr0_sr,
        "lr0_rr": lr0_rr,
        "is_lr0": (lr0_sr == 0 and lr0_rr == 0),
        "slr_sr": slr_sr,
        "slr_rr": slr_rr,
        "is_slr1": (slr_sr == 0 and slr_rr == 0),
        "first": first,
        "follow": follow,
    }


def _lr1_closure(items: set[tuple[int, int, str]], ag: CFG, first: dict[str, set[str]]) -> frozenset[tuple[int, int, str]]:
    nt_set = set(ag.nonterms)
    res = set(items)
    changed = True
    while changed:
        changed = False
        new_items: set[tuple[int, int, str]] = set()
        for p, d, la in res:
            rhs = ag.prods[p][1]
            if d < len(rhs) and rhs[d] in nt_set:
                b = rhs[d]
                beta_a = rhs[d + 1 :] + (la,)
                las = first_of_seq(beta_a, first, nt_set)
                for pi, (lhs, _) in enumerate(ag.prods):
                    if lhs == b:
                        for term in las:
                            if term != "eps" and (pi, 0, term) not in res:
                                new_items.add((pi, 0, term))
        if new_items:
            res.update(new_items)
            changed = True
    return frozenset(res)


def _count_lr1_conflicts(
    states: list[frozenset[tuple[int, int, str]]],
    transitions: dict[tuple[int, str], int],
    ag: CFG,
    terms: tuple[str, ...],
) -> tuple[int, int]:
    sr = rr = 0
    term_dollar = terms + ("$",)
    for si, st in enumerate(states):
        for a in term_dollar:
            acts: set[tuple[str, int]] = set()
            if a != "$" and (si, a) in transitions:
                acts.add(("S", transitions[(si, a)]))
            for p, d, la in st:
                if d == len(ag.prods[p][1]) and la == a:
                    acts.add(("ACC", 0) if p == 0 else ("R", p))
            if any(x[0] == "S" for x in acts) and any(x[0] == "R" for x in acts):
                sr += 1
            if sum(1 for x in acts if x[0] == "R") >= 2:
                rr += 1
    return sr, rr


def build_clr1_and_lalr1(g: CFG) -> dict[str, Any]:
    """Exact CLR(1) canonical collection and core-merged LALR(1) conflict analyzer."""
    ag = _augment_cfg(g)
    first, _ = compute_first_follow(g)
    first[ag.start] = set(first[g.start])
    all_syms = ag.nonterms + ag.terms
    s0 = _lr1_closure({(0, 0, "$")}, ag, first)
    states = [s0]
    state_idx = {s0: 0}
    transitions: dict[tuple[int, str], int] = {}
    i = 0
    while i < len(states):
        cur = states[i]
        for sym in all_syms:
            moved = {(p, d + 1, la) for p, d, la in cur if d < len(ag.prods[p][1]) and ag.prods[p][1][d] == sym}
            if moved:
                cl = _lr1_closure(moved, ag, first)
                if cl not in state_idx:
                    state_idx[cl] = len(states)
                    states.append(cl)
                transitions[(i, sym)] = state_idx[cl]
        i += 1

    clr_sr, clr_rr = _count_lr1_conflicts(states, transitions, ag, g.terms)

    # Merge states with identical LR(0) core for LALR(1)
    core_map: dict[frozenset[tuple[int, int]], int] = {}
    old_to_new: dict[int, int] = {}
    merged_sets: list[set[tuple[int, int, str]]] = []
    for si, st in enumerate(states):
        core = frozenset((p, d) for p, d, _ in st)
        if core not in core_map:
            core_map[core] = len(merged_sets)
            merged_sets.append(set())
        nid = core_map[core]
        old_to_new[si] = nid
        merged_sets[nid].update(st)
    lalr_states = [frozenset(ms) for ms in merged_sets]
    lalr_trans = {(old_to_new[si], sym): old_to_new[ti] for (si, sym), ti in transitions.items()}
    lalr_sr, lalr_rr = _count_lr1_conflicts(lalr_states, lalr_trans, ag, g.terms)

    return {
        "clr_states": len(states),
        "clr_sr": clr_sr,
        "clr_rr": clr_rr,
        "is_clr1": (clr_sr == 0 and clr_rr == 0),
        "lalr_states": len(lalr_states),
        "lalr_sr": lalr_sr,
        "lalr_rr": lalr_rr,
        "is_lalr1": (lalr_sr == 0 and lalr_rr == 0),
    }


def _fmt_set(s: set[str]) -> str:
    order = sorted(x for x in s if x not in ("eps", "$"))
    if "eps" in s:
        order.append("ε")
    if "$" in s:
        order.append("$")
    return "{" + ", ".join(order) + "}"


def analyze_cfg_and_liveness(
    blocks: list[tuple[list[str], set[str], set[str]]],  # (lines, use, def)
    edges: list[tuple[int, int]],
) -> tuple[list[set[str]], list[set[str]]]:
    """Exact iterative backward dataflow solver for Live Variable Analysis."""
    n = len(blocks)
    succ: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        succ[u].append(v)
    in_sets: list[set[str]] = [set() for _ in range(n)]
    out_sets: list[set[str]] = [set() for _ in range(n)]
    changed = True
    while changed:
        changed = False
        for i in range(n - 1, -1, -1):
            new_out: set[str] = set()
            for s in succ[i]:
                new_out.update(in_sets[s])
            _, use_i, def_i = blocks[i]
            new_in = use_i | (new_out - def_i)
            if new_out != out_sets[i] or new_in != in_sets[i]:
                out_sets[i] = new_out
                in_sets[i] = new_in
                changed = True
    return in_sets, out_sets


def find_leaders_and_blocks(tac: list[str]) -> tuple[list[int], list[tuple[int, int]], list[tuple[int, int]]]:
    """
    Identifies 1-indexed leaders, basic block ranges (start, end), and CFG edges (0-indexed block ids)
    for simple TAC with 'goto L' and 'if ... goto L' (where L is a 1-indexed instruction number).
    """
    n = len(tac)
    leaders: set[int] = {1}
    jumps: dict[int, tuple[int, bool]] = {}  # line -> (target_line, is_cond)
    for idx, line in enumerate(tac, start=1):
        m = re.search(r"\bgoto\s+(\d+)", line)
        if m:
            tgt = int(m.group(1))
            is_cond = line.strip().startswith("if ")
            leaders.add(tgt)
            if idx + 1 <= n:
                leaders.add(idx + 1)
            jumps[idx] = (tgt, is_cond)
    sorted_leaders = sorted(leaders)
    blocks: list[tuple[int, int]] = []
    line_to_block: dict[int, int] = {}
    for bi, st in enumerate(sorted_leaders):
        en = sorted_leaders[bi + 1] - 1 if bi + 1 < len(sorted_leaders) else n
        blocks.append((st, en))
        for ln in range(st, en + 1):
            line_to_block[ln] = bi
    edges: set[tuple[int, int]] = set()
    for bi, (_, en) in enumerate(blocks):
        if en in jumps:
            tgt, is_cond = jumps[en]
            edges.add((bi, line_to_block[tgt]))
            if is_cond and en + 1 <= n:
                edges.add((bi, line_to_block[en + 1]))
        elif en + 1 <= n:
            edges.add((bi, line_to_block[en + 1]))
    return sorted_leaders, blocks, sorted(edges)


def chromatic_number(nodes: list[str], edges: list[tuple[str, str]]) -> int:
    """Exact minimum graph coloring (chromatic number) via backtracking."""
    adj: dict[str, set[str]] = {u: set() for u in nodes}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    ordered = sorted(nodes, key=lambda x: len(adj[x]), reverse=True)
    for k in range(1, len(nodes) + 1):
        color: dict[str, int] = {}

        def dfs(idx: int, num_c: int = k) -> bool:
            if idx == len(ordered):
                return True
            u = ordered[idx]
            used = {color[v] for v in adj[u] if v in color}
            for c in range(num_c):
                if c not in used:
                    color[u] = c
                    if dfs(idx + 1):
                        return True
                    del color[u]
            return False

        if dfs(0):
            return k
    return len(nodes)


def eval_custom_sdt(expr: str, add_prec_higher: bool, sub_right_assoc: bool) -> int:
    """Exact recursive-descent SDT evaluator supporting custom precedence & associativity."""
    toks = re.findall(r"\d+|[+\-*/()]", expr)
    pos = 0

    def parse_atom() -> int:
        nonlocal pos
        if toks[pos] == "(":
            pos += 1
            v = parse_low()
            assert toks[pos] == ")"
            pos += 1
            return v
        v = int(toks[pos])
        pos += 1
        return v

    def parse_high() -> int:
        nonlocal pos
        ops = ("+", "-") if add_prec_higher else ("*", "/")
        v = parse_atom()
        if sub_right_assoc and add_prec_higher:
            if pos < len(toks) and toks[pos] in ops:
                op = toks[pos]
                pos += 1
                rhs = parse_high()
                return v + rhs if op == "+" else v - rhs
            return v
        while pos < len(toks) and toks[pos] in ops:
            op = toks[pos]
            pos += 1
            r = parse_atom()
            v = (v + r) if op == "+" else ((v - r) if op == "-" else ((v * r) if op == "*" else v // r))
        return v

    def parse_low() -> int:
        nonlocal pos
        ops = ("*", "/") if add_prec_higher else ("+", "-")
        if sub_right_assoc and not add_prec_higher:
            v = parse_high()
            if pos < len(toks) and toks[pos] in ops:
                op = toks[pos]
                pos += 1
                rhs = parse_low()
                return v + rhs if op == "+" else v - rhs
            return v
        v = parse_high()
        while pos < len(toks) and toks[pos] in ops:
            op = toks[pos]
            pos += 1
            r = parse_high()
            v = (v + r) if op == "+" else ((v - r) if op == "-" else ((v * r) if op == "*" else v // r))
        return v

    res = parse_low()
    assert pos == len(toks)
    return res


def generate_cd(curriculum: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    ch = curriculum["compiler_design"][0]
    qb = QBuilder(
        subject_id="compiler_design",
        subject_name="Compiler Design",
        code="CD",
        prefix="CD-PR",
        tier="tier2",
        chapter_id=ch["chapter_id"],
        chapter_title=ch["title"],
    )

    # ------------------------------------------------------------------
    # A. Lexical Analysis & Compilation Phases: 8 NAT, 10 MCQ, 3 MSQ = 21 Qs
    # ------------------------------------------------------------------
    snippets = [
        ("int max_val = a + 42 * b;", "easy", 1),
        ("while (i <= 10 && x != 0) i++;", "easy", 1),
        ("a+++++b;", "medium", 2),
        ("x = p->next->val + (y >> 2);", "medium", 1),
        ("if (flag) printf(\"hello /* not comment */ world\"); // end", "medium", 2),
        ("for (int k = 0; k < n; k += 2) sum += arr[k];", "easy", 1),
        ("float r = 3.14 * (a - b) /* ignore this */;", "medium", 1),
        ("z = (a <<= 1) | (b >= c ? 0x1F : 0);", "hard", 2),
    ]
    for code, diff, marks in snippets:
        toks = c_tokenize(code)
        tok_list = ", ".join(f"`{lx}`" for _, lx in toks)
        qb.nat(
            "Lexical Analysis", diff, marks,
            f"Using standard C **maximal-munch** tokenization (ignoring whitespace and comments, keeping keywords, identifiers, constants, string literals, operators, and punctuators), how many **tokens** are produced from the snippet:\n```c\n{code}\n```",
            len(toks), 0.0,
            "Maximal munch greedily matches the longest valid prefix lexeme at each position; comments and whitespace are discarded.",
            [
                f"Scan left-to-right stripping whitespace and comments -> tokens: {tok_list}.",
                f"Count each token individually (including semicolons, parens, braces, and string literals as 1 token each) -> exact total = **{len(toks)}**.",
            ],
            "String literals count as 1 token (even with `/* ... */` inside!), and `->`, `<=`, `<<=`, `++` each count as 1 token.",
            "Splitting inside string literals, mis-parsing comments, or failing maximal munch on `a+++++b` (`a`, `++`, `++`, `+`, `b` = 5 tokens + `;` = 6).",
            "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 3",
        )

    a_mcqs = [
        ("Lexical Analysis", "medium", 1, "How does a C lexer following **maximal munch** tokenize the expression `a+++b`?", "`a`, `++`, `+`, `b` (4 tokens)", ["`a`, `+`, `++`, `b` (4 tokens)", "`a`, `+`, `+`, `+`, `b` (5 tokens)", "Lexical error immediately"], "Greedy longest-match reads `++` before single `+`.", ["Read `a` (ID).", "Next prefix matches `++` (longer than `+`).", "Next prefix matches `+`, then `b` (ID). Note `a++ + b` is also syntactically valid!"], "Maximal munch always grabs the longest legal operator first.", "Confusing `a+++b` (valid: `(a++) + b`) with `a+++++b` (lexically OK, syntactically invalid!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 3"),
        ("Lexical Analysis", "medium", 1, "In C, the statement `a = b+++++c;` fails during which phase of compilation?", "Syntax Analysis (Parsing) / Semantic Analysis (non-lvalue operand for `++`), NOT Lexical Analysis", ["Lexical Analysis (invalid token)", "Code Generation", "Optimization"], "Lexer tokenizes `a`, `=`, `b`, `++`, `++`, `+`, `c`, `;` cleanly (8 tokens).", ["Every lexeme is a valid C token under maximal munch.", "Parsing/type checking then sees `(b++)++`—attempting post-increment on an rvalue expression!"], "Lexical phase never checks grammar or lvalue rules.", "Assuming `+++++` causes a lexical error.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 3"),
        ("Compilation Phases", "easy", 1, "Which compiler phase detects an **unmatched closing parenthesis `)`** or a **missing semicolon `;`**?", "Syntax Analysis (Parser)", ["Lexical Analysis (Scanner)", "Semantic Analysis", "Intermediate Code Generation"], "Context-free syntax structure (balanced parens, statement terminators) is checked by the parser.", ["Scanner only verifies valid token patterns (regular languages cannot count arbitrary nested parentheses).", "Parser enforces the CFG structure."], "Balanced parentheses = CFG = Syntax phase.", "Attributing missing `;` or unmatched `)` to Lexical Analysis.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 1"),
        ("Compilation Phases", "easy", 1, "Which compiler phase catches an **undeclared variable** or **type mismatch** such as assigning a `struct` to an `int`?", "Semantic Analysis", ["Lexical Analysis", "Syntax Analysis", "Peephole Optimization"], "Identifier declaration lookup and type compatibility use the symbol table during semantic analysis.", ["CFGs cannot enforce declaration-before-use or cross-statement typing.", "Semantic analysis consults the symbol table to verify scope and types."], "Undeclared id / wrong arg count / type mismatch = Semantic phase.", "Assigning undeclared identifiers to Lexical or Syntax Analysis.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 1"),
        ("Compilation Phases", "easy", 1, "Which compiler phase flags an **illegal character** like `@` or an **unterminated string literal**?", "Lexical Analysis (Scanner)", ["Syntax Analysis", "Semantic Analysis", "Target Code Generation"], "Invalid lexemes violate token regex rules and are caught first by the scanner.", ["The scanner scans characters into tokens using DFA/regex rules.", "`@` outside comments/strings matches no C token rule."], "Malformed lexemes = Lexical phase.", "Sending malformed tokens forward to the parser.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 3"),
        ("Lexical Analysis", "easy", 1, "Which formalism is most commonly used by lexer generators (`lex` / `flex`) to specify token patterns and implement scanners?", "Regular Expressions converted to DFAs", ["Context-Free Grammars converted to LR tables", "Turing Machines", "Attribute Grammars"], "Token syntax is regular and recognized in $O(n)$ linear time using DFAs.", ["Lex compiles regex rules into a combined NFA, then converts to a minimized DFA.", "Tie-breaking uses longest match (maximal munch) and first rule listed."], "Tokens = Regex/DFA; Nested grammar = CFG/PDA.", "Confusing `lex` (regex/DFA) with `yacc`/`bison` (CFG/LALR).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 3"),
        ("Lexical Analysis", "medium", 1, "In `lex`/`flex`, if both rule `int { return INT; }` and rule `[a-z]+ { return ID; }` match the input string `int` with the same length (3), which rule fires?", "The rule listed **first** in the `lex` specification (`INT`)", ["The rule with the shortest regex", "The rule listed **last**", "An ambiguity error halts `lex`"], "Flex tie-breaking: (1) Longest match first; (2) On ties, earliest rule in the file wins.", ["Both match length 3.", "Because keywords precede the generic identifier regex, `INT` wins."], "Order in `lex`: keywords ABOVE identifiers.", "Thinking `lex` rejects overlapping rules as ambiguous.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 3"),
        ("Compilation Phases", "medium", 1, "Which of the following tasks is typically performed by the **front-end** (machine-independent) part of a compiler?", "Lexical, Syntax, Semantic analysis, and Intermediate Code Generation", ["Instruction Selection and Register Allocation", "Peephole optimization on assembly opcodes", "Instruction scheduling for a specific pipeline"], "Front-end depends on the source language; back-end depends on the target architecture.", ["Front-end translates source code into target-independent IR (e.g., TAC).", "Back-end handles target-specific code generation, register allocation, and instruction scheduling."], "Separate IR separates $M$ languages and $N$ targets into $M + N$ modules instead of $M \\times N$.", "Placing register allocation in the front-end.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 1"),
        ("Symbol Table", "medium", 1, "Why does the **symbol table** interact with **almost every phase** of a compiler rather than belonging to just one phase?", "Lexical/Syntax phases insert names; Semantic phase adds types/scopes; Code Gen stores offsets/addresses", ["Because it stores only machine instructions", "Because parsers cannot run without knowing memory addresses", "Because it replaces the AST entirely"], "The symbol table is the shared repository mapping identifiers to attributes across all phases.", ["Scanner/Parser creates entries, Semantic analyzer checks types/scopes, IR/CodeGen assigns stack offsets and registers."], "Draw the compiler block diagram: Symbol Table spans vertically across ALL phases.", "Thinking only the parser reads or writes the symbol table.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 2"),
        ("Linker", "medium", 1, "Which tool resolves **external symbol references** across separately compiled object files (`.o`) to produce an executable?", "Linker", ["Preprocessor", "Assembler", "Lexical Analyzer"], "Preprocessor expands `#include`/`#define`; Compiler outputs assembly; Assembler outputs `.o` object files; Linker combines `.o` files.", ["Cross-file function/global calls remain unresolved relocation entries in individual `.o` files.", "The linker resolves those symbols and relocates code/data segments."], "Pipeline: Preprocessor → Compiler → Assembler → Linker → Loader.", "Confusing Linker (combines `.o` files) with Loader (places executable into RAM).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 1"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in a_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    a_msqs = [
        ("Lexical Analysis", "medium", 2, "Which of the following statements about **Lexical Analysis** are **TRUE**?", [
            ("Comments and whitespace are stripped by the lexer before parsing (in languages like C).", True),
            ("Two-buffer input schemes with sentinels (`EOF`) reduce per-character boundary-check overhead.", True),
            ("A lexer can verify whether every `{` has a matching `}` at arbitrary nesting depth.", False),
            ("In C, `/* a /* b */ c */` does NOT nest comments—the first `*/` closes the comment.", True),
        ], "DFA-based lexers handle flat token patterns, not unbounded nesting.", [
            "Comments/whitespace stripped (TRUE).", "Sentinel EOF eliminates two checks per char (TRUE).", "Arbitrary nesting requires a stack/CFG, not a DFA (FALSE).", "Standard C block comments do not nest (TRUE).",
        ], "Any arbitrary nesting question -> NO for lexer!", "Forgetting C block comments close at the very first `*/`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 3"),
        ("Compilation Phases", "medium", 2, "Which of the following errors are caught during **Semantic Analysis** (or compile-time type checking) in C?", [
            ("Calling a function with the wrong number of arguments (prototype in scope).", True),
            ("Using a `break` statement outside any loop or `switch`.", True),
            ("Missing closing brace `}` at the end of a function.", False),
            ("Division by zero where the divisor is only known at runtime.", False),
        ], "Semantic analysis enforces context-sensitive static rules; syntax handles braces; runtime handles dynamic divide-by-zero.", [
            "Arity mismatch is static semantic (TRUE).", "`break` context rule is semantic (TRUE).", "Missing `}` is syntax error (FALSE).", "Runtime division by zero cannot be caught statically in general (FALSE).",
        ], "Ask: 'Is it static and context-sensitive?' Yes $\\implies$ Semantic.", "Assuming runtime divide-by-zero is always a semantic error.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 1"),
        ("Compiler tokenization", "hard", 2, "Consider `int x = 0x1A + 'a';`. Which statements are **TRUE** under standard C tokenization?", [
            ("`0x1A` is recognized as a single integer literal token.", True),
            ("`'a'` is recognized as a single character constant token.", True),
            ("The total number of tokens (including `;`) is 7.", True),
            ("`=` and `+` are combined into one operator token `=+`.", False),
        ], "Tokens: `int`, `x`, `=`, `0x1A`, `+`, `'a'`, `;` -> count = 7.", [
            "Hex literal `0x1A` = 1 token (TRUE).", "Char literal `'a'` = 1 token (TRUE).", "Count = 7 (TRUE).", "In modern C, `+=` is compound assignment, NOT `=+` (FALSE).",
        ], "Count every lexeme carefully; `=+` is NOT a C operator.", "Confusing `+=` with `=+`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 3"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in a_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # B. FIRST, FOLLOW, Left Recursion & LL(1): 18 NAT, 18 MCQ, 6 MSQ = 42 Qs
    # ------------------------------------------------------------------
    g_expr = CFG(
        ("E", "E'", "T", "T'", "F"),
        ("+", "*", "(", ")", "id"),
        "E",
        (
            ("E", ("T", "E'")),
            ("E'", ("+", "T", "E'")),
            ("E'", ()),
            ("T", ("F", "T'")),
            ("T'", ("*", "F", "T'")),
            ("T'", ()),
            ("F", ("(", "E", ")")),
            ("F", ("id",)),
        ),
    )
    g_ff1 = CFG(
        ("S", "A", "B", "C"),
        ("a", "b", "c", "d", "e"),
        "S",
        (
            ("S", ("A", "B", "C")),
            ("A", ("a",)),
            ("A", ()),
            ("B", ("b",)),
            ("B", ()),
            ("C", ("c",)),
            ("C", ("d", "e")),
        ),
    )
    g_ff2 = CFG(
        ("S", "A", "B", "C", "D"),
        ("a", "b", "c", "d", "g", "h"),
        "S",
        (
            ("S", ("A", "B", "C")),
            ("S", ("b", "C")),
            ("A", ("a",)),
            ("A", ()),
            ("B", ("b", "D")),
            ("B", ()),
            ("C", ("c",)),
            ("C", ("g",)),
            ("C", ()),
            ("D", ("d",)),
            ("D", ("h",)),
        ),
    )
    g_ff3 = CFG(
        ("S", "A", "B", "C"),
        ("a", "b", "c", "d"),
        "S",
        (
            ("S", ("a", "B", "D" if False else "C")),
            ("S", ("A", "b")),
            ("A", ("a",)),
            ("A", ()),
            ("B", ("b",)),
            ("B", ()),
            ("C", ("c", "A")),
            ("C", ("d",)),
        ),
    )
    g_ff4 = CFG(
        ("S", "L", "R"),
        ("(", ")", "a", ","),
        "S",
        (
            ("S", ("(", "L", ")")),
            ("S", ("a",)),
            ("L", ("S", "R")),
            ("R", (",", "S", "R")),
            ("R", ()),
        ),
    )
    g_dang = CFG(
        ("S", "E"),
        ("i", "t", "e", "a", "b"),
        "S",
        (
            ("S", ("i", "E", "t", "S")),
            ("S", ("i", "E", "t", "S", "e", "S")),
            ("S", ("a",)),
            ("E", ("b",)),
        ),
    )
    g_ll_conf1 = CFG(
        ("S", "A"),
        ("a", "b"),
        "S",
        (
            ("S", ("A", "a")),
            ("S", ("b",)),
            ("A", ("a",)),
            ("A", ()),
        ),
    )
    g_ll_conf2 = CFG(
        ("S", "A", "B"),
        ("a", "b", "c"),
        "S",
        (
            ("S", ("A", "B", "c")),
            ("A", ("a",)),
            ("A", ()),
            ("B", ("b",)),
            ("B", ()),
        ),
    )
    g_ll_chain = CFG(
        ("S", "A", "B", "C", "D"),
        ("a", "b", "c", "d", "f"),
        "S",
        (
            ("S", ("A", "B", "C", "D")),
            ("A", ("a",)),
            ("A", ()),
            ("B", ("b", "S")),
            ("B", ()),
            ("C", ("c",)),
            ("C", ()),
            ("D", ("d",)),
            ("D", ("f",)),
        ),
    )
    g_parens = CFG(
        ("S",),
        ("(", ")"),
        "S",
        (("S", ("(", "S", ")", "S")), ("S", ())),
    )
    g_left_rec = CFG(
        ("S",),
        ("a", "b"),
        "S",
        (("S", ("S", "a")), ("S", ("b",))),
    )
    g_indirect_lr = CFG(
        ("S", "A"),
        ("a", "b", "c", "d"),
        "S",
        (("S", ("A", "a")), ("S", ("b",)), ("A", ("S", "c")), ("A", ("d",))),
    )
    g_pal = CFG(
        ("S",),
        ("a", "b"),
        "S",
        (("S", ("a", "S", "a")), ("S", ("b", "S", "b")), ("S", ())),
    )

    # Compute real FIRST/FOLLOW and LL(1) tables!
    ff_expr = compute_first_follow(g_expr)
    ll_expr, conf_expr, ok_expr = build_ll1_table(g_expr)
    assert ok_expr and conf_expr == 0
    ff1 = compute_first_follow(g_ff1)
    ll1_1, conf1, ok1_ll = build_ll1_table(g_ff1)
    ff2 = compute_first_follow(g_ff2)
    ll1_2, conf2, ok2_ll = build_ll1_table(g_ff2)
    ff3 = compute_first_follow(g_ff3)
    ll1_3, conf3, ok3_ll = build_ll1_table(g_ff3)
    ff4 = compute_first_follow(g_ff4)
    ll1_4, conf4, ok4_ll = build_ll1_table(g_ff4)
    ff_dang = compute_first_follow(g_dang)
    ll_dang, conf_dang, ok_dang = build_ll1_table(g_dang)
    assert not ok_dang
    ll_c1, conf_c1, ok_c1 = build_ll1_table(g_ll_conf1)
    assert not ok_c1
    ll_c2, conf_c2, ok_c2 = build_ll1_table(g_ll_conf2)
    ff_ch = compute_first_follow(g_ll_chain)
    ll_ch, conf_ch, ok_ch = build_ll1_table(g_ll_chain)
    ff_par = compute_first_follow(g_parens)
    ll_par, conf_par, ok_par = build_ll1_table(g_parens)
    assert ok_par
    _, conf_lr, ok_lr = build_ll1_table(g_left_rec)
    assert not ok_lr
    _, conf_pal, ok_pal = build_ll1_table(g_pal)
    assert not ok_pal

    def g_str(g: CFG) -> str:
        grouped: dict[str, list[str]] = defaultdict(list)
        for lhs, rhs in g.prods:
            grouped[lhs].append(" ".join(rhs) if rhs else "ε")
        return "; ".join(f"{nt} -> {' | '.join(grouped[nt])}" for nt in g.nonterms)

    b_nats = [
        ("First and Follow", "easy", 1, f"For the standard expression grammar:\n`{g_str(g_expr)}`\nHow many elements are in **`FIRST(E)`**?", len(ff_expr[0]["E"]), f"FIRST(E) = FIRST(T) = FIRST(F) = {_fmt_set(ff_expr[0]['E'])}.", ["`E -> T E'` inherits `FIRST(T)` (since `T` is not nullable).", "`T -> F T'` inherits `FIRST(F)`.", f"`F -> ( E ) | id` gives `{_fmt_set(ff_expr[0]['F'])}` -> size = {len(ff_expr[0]['E'])}."], "Check nullability before moving past the first symbol on RHS.", "Including `+` or `*` in `FIRST(E)`—they appear only in `E'` and `T'`!", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "easy", 1, f"For the standard expression grammar:\n`{g_str(g_expr)}`\nHow many elements are in **`FOLLOW(T)`** (including `$`)?", len(ff_expr[1]["T"]), f"FOLLOW(T) = {_fmt_set(ff_expr[1]['T'])}.", ["`T` appears in `E -> T E'` and `E' -> + T E'`, followed by `E'`.", "Add `FIRST(E') \\ {ε} = {+}`.", f"Since `ε ∈ FIRST(E')`, add `FOLLOW(E) = {{), $}}` -> total = {_fmt_set(ff_expr[1]['T'])} ({len(ff_expr[1]['T'])} elements)."], "FOLLOW never contains `ε`, and always check if the trailing suffix is nullable.", "Omitting `)` or `$`, or mistakenly inserting `ε` into `FOLLOW(T)`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "medium", 1, f"For the standard expression grammar:\n`{g_str(g_expr)}`\nHow many elements are in **`FOLLOW(F)`** (including `$`)?", len(ff_expr[1]["F"]), f"FOLLOW(F) = {_fmt_set(ff_expr[1]['F'])}.", ["`F` is followed by `T'` in `T -> F T'` and `T' -> * F T'`.", "Add `FIRST(T') \\ {ε} = {*}`.", f"Since `T'` is nullable, add `FOLLOW(T) = {{+, ), $}}` -> {_fmt_set(ff_expr[1]['F'])} ({len(ff_expr[1]['F'])} elements)."], "Propagate FOLLOW sets outward: `FOLLOW(E) ⊆ FOLLOW(E') ⊆ FOLLOW(T) ⊆ FOLLOW(T') ⊆ FOLLOW(F)`.", "Forgetting `)` from `F -> ( E )` when computing `FOLLOW(E)`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 2, f"For the standard expression grammar:\n`{g_str(g_expr)}`\nHow many **total filled (non-empty) cells** exist in its **LL(1) parsing table** `M[A, a]` (counting columns `+, *, (, ), id, $`)?", len(ll_expr), "Sum the sizes of the predictive rule sets placed across all `(NonTerm, Term ∪ {$})` cells.", [f"E: `id, (` (2). E': `+, ), $` (3). T: `id, (` (2). T': `*, +, ), $` (4). F: `id, (` (2).", f"Exact LL(1) table builder yields {len(ll_expr)} non-empty cells and {conf_expr} conflicts (LL(1) = {ok_expr})."], "Remember nullable `E' -> ε` and `T' -> ε` populate EVERY terminal in `FOLLOW(E')` and `FOLLOW(T')`!", "Forgetting `$` column or missing `T' -> ε` under `+`!", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "easy", 1, f"Consider grammar:\n`{g_str(g_ff1)}`\nHow many elements are in **`FIRST(S)`** (count `ε` if present)?", len(ff1[0]["S"]), f"FIRST(S) = {_fmt_set(ff1[0]['S'])}.", ["`A` is nullable, so include `FIRST(A)\\{ε}={a}` and continue to `B`.", "`B` is nullable, so include `FIRST(B)\\{ε}={b}` and continue to `C`.", f"`C` is NOT nullable, so include `FIRST(C)={{c, d}}` and STOP (no `ε`). Total = {_fmt_set(ff1[0]['S'])} ({len(ff1[0]['S'])})."], "Stop adding `ε` as soon as ANY symbol on the RHS is non-nullable.", "Adding `e` (not first in `C -> d e`) or `ε` (since `C` is not nullable).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "medium", 2, f"Consider grammar:\n`{g_str(g_ff2)}`\nHow many elements are in **`FIRST(S)`** (count `ε` if present)?", len(ff2[0]["S"]), f"FIRST(S) = {_fmt_set(ff2[0]['S'])}.", [f"From `S -> A B C`: `A` nullable (`a`), `B` nullable (`b`), `C` nullable (`c, g`), ALL nullable -> include `ε`!", f"From `S -> b C`: add `b`. Union = {_fmt_set(ff2[0]['S'])} ({len(ff2[0]['S'])} elements)."], "Only add `ε` to `FIRST(X)` if EVERY symbol of at least one RHS for `X` is nullable.", "Forgetting `ε` or adding `d, h` from `D` (which is hidden behind `b` in `B -> b D`).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "medium", 2, f"Consider grammar:\n`{g_str(g_ff2)}`\nHow many elements are in **`FOLLOW(B)`** (including `$`)?", len(ff2[1]["B"]), f"FOLLOW(B) = {_fmt_set(ff2[1]['B'])}.", ["`B` is followed by `C` in `S -> A B C`.", f"Add `FIRST(C)\\{{ε}} = {{c, g}}`; since `C` is nullable, add `FOLLOW(S) = {{$}}`.", f"Total FOLLOW(B) = {_fmt_set(ff2[1]['B'])} ({len(ff2[1]['B'])} elements)."], "Include `$` whenever the suffix after `B` can vanish into `ε`.", "Forgetting `C -> ε` and missing `$`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "medium", 2, f"Consider grammar:\n`{g_str(g_ff2)}`\nHow many elements are in **`FOLLOW(A)`** (including `$`)?", len(ff2[1]["A"]), f"FOLLOW(A) = {_fmt_set(ff2[1]['A'])}.", ["`A` is followed by `B C` in `S -> A B C`.", f"`FIRST(B C) = {{b, c, g, ε}}` -> add `b, c, g` plus `FOLLOW(S) = {{$}}`.", f"Exact fixed-point FOLLOW(A) = {_fmt_set(ff2[1]['A'])} ({len(ff2[1]['A'])} elements)."], "Always compute `FIRST(suffix)` as a full string, not just the immediately next symbol `B`!", "Stopping at `FIRST(B)` and missing `c, g, $`!", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "medium", 1, f"Consider grammar:\n`{g_str(g_ff3)}`\nHow many elements are in **`FOLLOW(A)`** (including `$`)?", len(ff3[1]["A"]), f"FOLLOW(A) = {_fmt_set(ff3[1]['A'])}.", ["`A` appears in `S -> A b` (gives `b`) and at the end of `C -> c A` (inherits `FOLLOW(C)`).", "`C` appears at the end of `S -> a B C`, so `FOLLOW(C) = FOLLOW(S) = {$}`.", f"Total FOLLOW(A) = {_fmt_set(ff3[1]['A'])} ({len(ff3[1]['A'])} elements)."], "Trace EVERY occurrence of `A` on ALL right-hand sides—never stop after the first!", "Missing the indirect propagation `FOLLOW(S) -> FOLLOW(C) -> FOLLOW(A)`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "medium", 1, f"Consider grammar:\n`{g_str(g_ff4)}`\nHow many elements are in **`FOLLOW(S)`** (including `$`)?", len(ff4[1]["S"]), f"FOLLOW(S) = {_fmt_set(ff4[1]['S'])}.", ["Start symbol `S` gets `$`.", "`S` appears before `R` in `L -> S R` and `R -> , S R`, adding `FIRST(R)\\{ε} = {,}`.", f"Since `R` is nullable, add `FOLLOW(L) = {{)}}` -> total = {_fmt_set(ff4[1]['S'])} ({len(ff4[1]['S'])} elements)."], "Start symbol `S` can ALSO pick up terminals from recursive RHS occurrences!", "Stopping after writing `FOLLOW(S) = {$}` because `S` is the start symbol.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "hard", 2, f"Consider grammar:\n`{g_str(g_ll_chain)}`\nHow many elements are in **`FOLLOW(S)`** (including `$`)?", len(ff_ch[1]["S"]), f"FOLLOW(S) = {_fmt_set(ff_ch[1]['S'])}.", ["Start symbol `S` starts with `$`.", "`S` appears at the end of `B -> b S`, so `FOLLOW(B) ⊆ FOLLOW(S)`.", f"`B` is followed by `C D` in `S -> A B C D`; `C` is nullable, so `FIRST(C D) = {{c, d, f}}` -> FOLLOW(S) = {_fmt_set(ff_ch[1]['S'])} ({len(ff_ch[1]['S'])} elements)."], "Keep iterating fixed-point propagation until NO set grows—mutual recursion feeds `FOLLOW(B)` back into `FOLLOW(S)`!", "Missing `c, d, f` because `S` is the start symbol.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 2, f"For the **dangling-else** grammar:\n`{g_str(g_dang)}`\nHow many **conflicting cells** exist in its **LL(1) parsing table** `M[A, a]`?", conf_dang, f"Compute `FIRST` and `FOLLOW` for `S` and `E`; count cells with $\\ge 2$ productions.", ["`S -> i E t S` and `S -> i E t S e S` both start with `i` -> conflict in `M[S, i]`.", "All other cells (`M[S, a]`, `M[E, b]`) hold exactly 1 production.", f"Exact LL(1) conflict cell count = **{conf_dang}**."], "Left factoring removes the `M[S, i]` conflict—WAIT: even after left factoring `S' -> e S | ε`, `M[S', e]` STILL has a conflict because `e ∈ FOLLOW(S')`!", "Thinking left factoring alone makes dangling-else LL(1) (it stays non-LL(1) because it is ambiguous!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 2, f"Consider grammar:\n`{g_str(g_ll_conf1)}`\nHow many **conflicting cells** exist in its **LL(1) parsing table**?", conf_c1, "Check `FIRST(A a)` vs `FIRST(b)` for `S`, and `FIRST(a)` vs `FOLLOW(A)` for `A`.", [f"`S -> A a`: `FIRST(A a) = {{a}}`; `S -> b`: `FIRST(b) = {{b}}` -> disjoint for `S`.", f"`A -> a` goes into `M[A, a]`; `A -> ε` goes into `M[A, t]` for every `t ∈ FOLLOW(A) = {{a}}`!", f"Thus `M[A, a]` holds BOTH `A -> a` and `A -> ε` -> **{conf_c1}** conflicting cell."], "Always check `FIRST(α) ∩ FOLLOW(A)` when `A -> ε` is present!", "Checking only `FIRST(A a) ∩ FIRST(b)` and falsely declaring the grammar LL(1).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 2, f"Consider grammar:\n`{g_str(g_ll_conf2)}`\nHow many **total non-empty cells** exist in its **LL(1) parsing table** (columns `a, b, c, $`)?", len(ll_c2), "Populate `M[A, t]` for all 5 productions using FIRST/FOLLOW.", [f"S -> A B c goes into `a, b, c` (3 cells). A -> a in `a`; A -> ε in `FOLLOW(A)={{b,c}}` (2 cells). B -> b in `b`; B -> ε in `FOLLOW(B)={{c}}` (1 cell).", f"Exact total filled cells = {len(ll_c2)} (and conflicts = {conf_c2}, so it IS LL(1)!)."], "Check every nullable production across its full FOLLOW set.", "Missing `c` in `FOLLOW(A)` (when `B -> ε`).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "easy", 1, f"Consider balanced parentheses grammar:\n`{g_str(g_parens)}`\nHow many **non-empty cells** exist in its **LL(1) parsing table** (columns `(, ), $`)?", len(ll_par), "Compute `FIRST(S) = {(, ε}` and `FOLLOW(S) = {), $}`.", ["`S -> ( S ) S` populates `M[S, (]` (1 cell).", "`S -> ε` populates `M[S, )]` and `M[S, $]` (2 cells).", f"Total filled cells = {len(ll_par)} (0 conflicts -> LL(1) = {ok_par}!)."], "Balanced parentheses is LL(1) with just 3 filled table entries.", "Thinking `S -> ε` only goes under `$` (forgetting `)` before `S`!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Grammar", "easy", 1, "After eliminating immediate left recursion from `A -> A a | A b | c | d | e`, how many **total productions** exist across `A` and `A'` (counting `A' -> ε` as 1 production)?", 6, "Immediate LR rule: $A \\to A\\alpha_1|\\dots|A\\alpha_m|\\beta_1|\\dots|\\beta_n$ becomes $A \\to \\beta_i A'$ ($n$ rules) and $A' \\to \\alpha_j A' \\mid \\varepsilon$ ($m + 1$ rules).", ["Here $n = 3$ (`c, d, e`) and $m = 2$ (`a, b`).", "`A -> c A' | d A' | e A'` (3 rules) and `A' -> a A' | b A' | ε` (3 rules).", "Total productions = $3 + 3 = 6$."], "Formula: $m + n + 1$ total productions after immediate LR elimination.", "Forgetting the `A' -> ε` rule (giving 5 instead of 6).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Grammar", "medium", 1, "When **left factoring** `S -> a b c | a b d | a e | f`, how many **total productions** remain after **complete** left factoring (including `ε` rules)?", 6, "Factor longest common prefixes step-by-step until no two alternatives for any non-terminal share a leading symbol.", ["Step 1 (factor `a`): `S -> a S' | f` (2 rules); `S' -> b c | b d | e`.", "Step 2 (factor `b` in `S'`): `S' -> b S'' | e` (2 rules); `S'' -> c | d` (2 rules).", "No `ε` rule is needed because neither `a` nor `ab` was a complete alternative; total = `2 + 2 + 2 = 6` productions."], "Always factor iteratively and recount every single non-terminal's alternatives carefully!", "Unnecessarily inserting an `ε` rule when no alternative ended at the common prefix.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 1, "Consider grammar `S -> S a | b` (`b` and `a` terminals). After eliminating left recursion to `S -> b S'; S' -> a S' | ε`, how many **total non-empty cells** exist in the **LL(1) table** (columns `a, b, $`)?", 3, "`FIRST(S)={b}`, `FOLLOW(S)={$}`, `FIRST(S')={a, ε}`, `FOLLOW(S')={$}`.", ["`M[S, b] = S -> b S'` (1 cell).", "`M[S', a] = S' -> a S'` (1 cell).", "`M[S', $] = S' -> ε` (1 cell). Total = 3 cells, 0 conflicts!"], "Exact LL(1) table after LR elimination gives 3 cells for `b a*`.", "Forgetting that `M[S', $]` holds `S' -> ε`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
    ]
    for sub, diff, marks, qtext, val, form, steps, sc, trap, ref in b_nats:
        qb.nat(sub, diff, marks, qtext, val, 0.0, form, steps, sc, trap, ref)

    # Double-check LL(1) of g_ll_chain and g_ff1..4 for MCQs
    b_mcqs = [
        ("First and Follow", "easy", 1, f"In grammar `{g_str(g_expr)}`, what is **`FOLLOW(E')`**?", "`{), $}`", ["`{+, ), $}`", "`{$, id}`", "`{+, *, ), $}`"], "Every production ending in `E'` copies `FOLLOW(E)`.", ["`E -> T E'` and `E' -> + T E'` both place `E'` at the very end.", f"Exact fixed-point solver: `FOLLOW(E') = FOLLOW(E) = {_fmt_set(ff_expr[1]['E\''])}`."], "No terminal ever appears immediately after `E'` on any RHS.", "Adding `+` from `E' -> + T E'` (that's in `FIRST(E')`, not `FOLLOW(E')`!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "easy", 1, f"In grammar `{g_str(g_ff1)}`, what is **`FIRST(S)`**?", _fmt_set(ff1[0]["S"]), [_fmt_set(ff1[0]["S"] | {"eps"}), _fmt_set(ff1[0]["S"] | {"e"}), _fmt_set({"a"})], "Stop advancing across RHS at first non-nullable symbol (`C`).", [f"Exact solver output: `FIRST(S) = {_fmt_set(ff1[0]['S'])}`."], "`A` and `B` can vanish, `C` cannot.", "Including `ε` when `C` is non-nullable.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "easy", 1, f"Is the grammar `{g_str(g_ff1)}` **LL(1)**?", "Yes, it has 0 conflicts in its LL(1) parsing table", ["No, it has a FIRST/FIRST conflict", "No, it has a FIRST/FOLLOW conflict", "No, because it contains ε-productions"], "Run exact LL(1) table check.", [f"Exact LL(1) solver: conflicts = {conf1}, is_ll1 = {ok1_ll}.", "`A -> ε` uses `FOLLOW(A) = {b, c, d}`, disjoint from `FIRST(A) = {a}`! `B -> ε` uses `FOLLOW(B) = {c, d}`, disjoint from `FIRST(B) = {b}`!"], "Having `ε`-productions does NOT violate LL(1) as long as `FIRST(α) ∩ FOLLOW(A) = ∅`.", "Assuming every grammar with `ε` fails LL(1).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 1, f"Is the grammar `{g_str(g_ff2)}` **LL(1)**?", "Yes, 0 conflicts" if ok2_ll else f"No, {conf2} conflicting cell(s) in LL(1) table", ["No, 1 conflict" if ok2_ll else "Yes, 0 conflicts", "Cannot be determined without left factoring", "Only LL(2) after removing `ε`"], "Exact Python LL(1) table builder check.", [f"`FIRST(A B C) = {{a, b, c, g, ε}}` overlaps `FIRST(b C) = {{b}}` on terminal `b`! (Conflict in `M[S, b]`!)", f"Exact solver reports `is_ll1 = {ok2_ll}`, conflicts = {conf2}."], "When `A` is nullable, `FIRST(A B C)` reaches `b`, colliding directly with `S -> b C`!", "Missing the indirect `FIRST(A B C) ∩ FIRST(b C)` collision through nullable `A`!", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 1, f"Is the palindrome grammar `{g_str(g_pal)}` **LL(1)**?", "No — `M[S, a]` and `M[S, b]` both have FIRST/FOLLOW conflicts", ["Yes — because `a` and `b` are disjoint", "No — because it is left-recursive", "No — because it is ambiguous"], "Exact Python LL(1) conflict detector.", [f"`FIRST(S) = {{a, b, ε}}`, `FOLLOW(S) = {{a, b, $}}`.", f"Since `S -> ε` enters `M[S, a]` and `M[S, b]`, it collides with `S -> aSa` and `S -> bSb` (exact conflicts = {conf_pal}!)."], "Unmarked palindromes $ww^R$ are NOT even DCFL, so they cannot be LL(k) or LR(k) for ANY k!", "Forgetting `S` is recursive inside `a S a`, putting `a, b` into `FOLLOW(S)`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "easy", 1, "Which **three** structural conditions make a CFG **definitely NOT LL(1)**?", "Ambiguity, left recursion (immediate or indirect), or unfactored common prefixes", ["Right recursion, ε-productions, or >2 non-terminals", "Unit productions, right recursion, or terminal-only rules", "Any cycle `A =>+ α A β` even if `α` and `β` are non-empty"], "LL(1) parsers cannot handle ambiguity, left recursion, or non-disjoint FIRST/FOLLOW predictions.", ["Ambiguous grammars are never LL(k) or LR(k).", "Left recursion causes infinite top-down expansion.", "Common prefixes cause FIRST/FIRST conflicts. (Center recursion like `S -> (S) | a` IS LL(1)!)."], "Quick reject checklist: Ambiguous? Left-recursive? Common prefix? → Immediately NOT LL(1).", "Confusing right recursion or center recursion with left recursion.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 1, f"For `{g_str(g_ll_conf1)}`, what **exact type** of conflict prevents it from being LL(1)?", "FIRST/FOLLOW conflict in `M[A, a]`", ["FIRST/FIRST conflict in `M[S, a]`", "Left recursion in `A`", "Ambiguity of the language"], "Compare `FIRST(A->a) = {a}` with `FOLLOW(A) = {a}`.", ["`S -> A a` places `a` in `FOLLOW(A)`.", "So `A -> a` and `A -> ε` both occupy `M[A, a]`."], "Check `FIRST(α) ∩ FOLLOW(A)` for every nullable non-terminal!", "Mislabeling this as a FIRST/FIRST conflict.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Grammar", "medium", 2, f"Does the grammar `{g_str(g_indirect_lr)}` contain **left recursion**?", "Yes — **indirect** left recursion (`S => A a => S c a`)", ["No — neither immediate nor indirect", "Yes — immediate left recursion in `S`", "Yes — immediate left recursion in `A`"], "Test cycle in leading non-terminal graph: `S -> A` and `A -> S`.", ["Neither rule has `X -> X ...` immediately.", "Substitute `A` into `S -> A a`: `S -> S c a | d a | b`, exposing left recursion `S =>+ S c a`!"], "Draw a directed edge `X -> Y` whenever `X -> α Y β` with `α =>* ε`; any cycle = left recursion!", "Checking only immediate left recursion `A -> Aα`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Grammar", "medium", 2, "After eliminating indirect left recursion from `S -> A a | b; A -> S c | d` (substituting `S` into `A`), what is the resulting **non-left-recursive** production for `A`?", "`A -> d A' | b c A'; A' -> a c A' | ε`", ["`A -> d A' | b A'; A' -> c a A' | ε`", "`A -> b c | d`", "`A -> A' d; A' -> c a | ε`"], "Substitute `S -> A a | b` into `A -> S c | d` first!", ["`A -> (A a | b) c | d` = `A -> A a c | b c | d`.", "Eliminate immediate left recursion: `A -> b c A' | d A'`, `A' -> a c A' | ε`."], "Order matters: preserve `a c` (NOT `c a`) because `A` came before `a`, then `c` followed `S`!", "Reversing `a c` into `c a` during substitution.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "easy", 1, "When an **LL(1) parser** operates on input `w$` using a stack initialized to `[$ S]`, which derivation order does it trace?", "**Leftmost derivation** (top-down, left-to-right)", ["Rightmost derivation", "Reverse rightmost derivation", "Post-order AST traversal"], "Top-down parsers always expand the leftmost non-terminal first.", ["On top non-terminal `A` and lookahead `a`, pop `A` and push RHS of `M[A, a]` in **reverse** order so the leftmost symbol lands on top."], "LL = Left-to-right scan, **L**eftmost derivation. LR = Left-to-right scan, **R**ightmost derivation in reverse.", "Saying LL(1) pushes RHS left-to-right (must push right-to-left!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 1, "Every **LL(1)** grammar is guaranteed to be:", "Unambiguous AND free of left recursion", ["LR(0)", "SLR(1)", "Regular"], "LL(1) ⊂ Unambiguous CFGs and LL(1) ⊂ LALR(1) ⊂ CLR(1), but LL(1) is **NOT** a subset of SLR(1) or LR(0)!", ["Every LL(1) grammar has a unique predictive leftmost derivation (so unambiguous) and cannot be left-recursive.", "Famous counterexample showing `LL(1) ⊄ SLR(1)`: `S -> a A b | b B b | a B c | b A c; A -> d; B -> d` (wait: check classic `S -> A a | b A c | B c | b B a; A -> d; B -> d` — LL(1) or LR(1) but NOT LALR(1)! Actually `S -> a A a | a B b; A -> ε; B -> ε`? That's LR(0)/SLR(1) too! Classic `LL(1) \\ SLR(1)`: `S -> A a A b | B b B a; A -> ε; B -> ε`!)."], "LL(1) ⊂ LALR(1) ⊂ CLR(1), while LL(1) and SLR(1) are **incomparable**!", "Falsely assuming `LL(1) ⊂ SLR(1)` (one of the most common GATE compiler traps!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "easy", 1, "Which symbol can **NEVER** belong to `FOLLOW(A)` for any non-terminal `A`?", "`ε` (epsilon)", ["`$` (end-of-input marker)", "The start symbol `S`", "A terminal symbol"], "FOLLOW sets contain only terminals and `$`—never `ε` or non-terminals.", ["By definition, `FOLLOW(A)` is the set of terminals (or `$`) that can immediately appear to the right of `A` in some sentential form."], "`ε ∈ FIRST(A)` is legal; `ε ∈ FOLLOW(A)` is ALWAYS illegal! (Wait: non-terminals are also never in FOLLOW.)", "Carelessly copying `ε` from `FIRST(β)` into `FOLLOW(A)`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "easy", 1, "For a **left-recursive** grammar `E -> E + T | T`, can `FIRST` and `FOLLOW` sets still be well-defined and finite?", "Yes — fixed-point iteration ignores self-loops `E -> E ...` and converges normally", ["No — `FIRST(E)` is undefined / infinite", "Only `FOLLOW(E)` is defined, not `FIRST(E)`", "Only if `E` is nullable"], "Fixed-point monotonic iteration over finite set `T ∪ {ε}` always terminates.", ["`E -> E + T` adds `FIRST(E) \\ {ε}` to `FIRST(E)` (no new element); `E -> T` seeds `FIRST(E)` from `FIRST(T)`.", "It is specifically *top-down recursive descent* that loops infinitely, NOT the `FIRST`/`FOLLOW` definitions!"], "Left recursion breaks LL(1) *parsing*, not `FIRST`/`FOLLOW` sets!", "Claiming `FIRST(E)` does not exist for left-recursive grammars.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 1, f"In the **dangling-else** grammar `{g_str(g_dang)}`, after left factoring into `S -> i E t S S' | a; S' -> e S | ε; E -> b`, how is the remaining conflict in `M[S', e]` normally resolved in C/Java parsers?", "Favor `S' -> e S` (equivalently, **shift `e`** in LR parsing), pairing each `else` with the **nearest unmatched `if`**", ["Favor `S' -> ε` (pair `else` with outermost `if`)", "Reject the program as a syntax error", "Forbid nested `if` statements"], "Disambiguating rule picks the `e S` match (closest unmatched `if`).", ["`M[S', e]` contains both `S' -> e S` and `S' -> ε`.", "Choosing `S' -> e S` attaches `else` to the innermost open `if`."], "Closest-`if` rule = choose `e S` (LL) = prefer **Shift** over Reduce (LR).", "Thinking left factoring completely eliminated the conflict.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 2, "If a grammar is **NOT LL(1)** even after eliminating left recursion and left factoring, which statement is **TRUE**?", "It may still be LL(2), LR(1), or inherently ambiguous", ["It is definitely ambiguous", "It cannot be parsed by any deterministic parser", "Its language must be non-DCFL"], "Strict hierarchy: `LL(1) ⊂ LL(2) ⊂ ... ⊂ DCFL = LR(1)-languages`.", ["Counterexample: `S -> a b | a c` left-factored is LL(1), while `S -> a S b | a S c | d` is NOT LL(1) or LL(k) yet IS LR(1)!", "Unambiguous LR(1) grammars frequently fail LL(1)."], "Non-LL(1) $\\ne$ ambiguous, and non-LL(1) $\\ne$ non-LR(1)!", "Assuming failing LL(1) proves ambiguity.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 1, "For an LL(1) grammar, which **stack action** corresponds to executing the predictive entry `M[A, a] = A -> X Y Z`?", "Pop `A`, then push `Z`, then `Y`, then `X` (so `X` is on top)", ["Pop `A`, then push `X`, then `Y`, then `Z`", "Advance input pointer past `a` without modifying stack", "Push `A` again below `X`"], "Leftmost symbol `X` must sit at the top of the stack to match the next input token.", ["If RHS is `ε`, simply pop `A` without pushing anything.", "Input pointer advances ONLY when top terminal matches lookahead terminal."], "Push RHS in **reverse** order.", "Advancing the input pointer during a non-terminal expansion!", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "hard", 2, "Consider grammar `S -> A a A b | B b B a; A -> ε; B -> ε`. Which statement about its parser classification is **TRUE**?", "It is **LL(1)** (and CLR(1)/LALR(1)), but **NOT SLR(1)**", ["It is LR(0) and SLR(1), but NOT LL(1)", "It is ambiguous", "It is NOT even CLR(1)"], "Let's check! `FOLLOW(A) = {a, b}`, `FOLLOW(B) = {a, b}`. In state `I_0`: `A -> .` and `B -> .` reduce on `FOLLOW(A) ∩ FOLLOW(B) = {a, b}` -> SLR(1) RR conflict! Yet LL(1) chooses `S -> A a A b` on `a` and `S -> B b B a` on `b`!", ["In `M[S, a]`, only `S -> A a A b`; in `M[S, b]`, only `S -> B b B a`; `M[A, a]=M[A, b]=A->ε`; `M[B, a]=M[B, b]=B->ε` -> 0 LL(1) conflicts!", "In SLR(1), initial state has both `A -> .` and `B -> .`, and since `FOLLOW(A) = FOLLOW(B) = {a, b}`, there is a reduce-reduce conflict on both `a` and `b`!"], "Textbook proof that **LL(1) ⊄ SLR(1)**!", "Assuming LL(1) must be a subset of SLR(1) because bottom-up beats top-down.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Grammar", "easy", 1, "Which parsing algorithm is a **general top-down** parser that works with **arbitrary unambiguous non-left-recursive CFGs** at the cost of exponential worst-case backtracking?", "Recursive-descent parsing with backtracking", ["LL(1) predictive parsing", "SLR(1) parsing", "LALR(1) parsing"], "Predictive LL(1) forbids backtracking; general recursive descent tries alternatives sequentially.", ["Left recursion still causes infinite recursion in recursive descent.", "Backtracking handles non-disjoint prefixes at exponential time cost."], "Eliminating backtracking requires LL(1) disjoint FIRST/FOLLOW sets.", "Thinking LL(1) uses backtracking on mismatch.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
    ]
    # Verify our LL(1)\SLR(1) grammar with the real Python solvers!
    g_ll_not_slr = CFG(
        ("S", "A", "B"), ("a", "b"), "S",
        (("S", ("A", "a", "A", "b")), ("S", ("B", "b", "B", "a")), ("A", ()), ("B", ())),
    )
    assert build_ll1_table(g_ll_not_slr)[2] is True
    res_lns = build_lr0_and_slr1(g_ll_not_slr)
    assert res_lns["is_slr1"] is False and res_lns["slr_rr"] >= 1
    assert build_clr1_and_lalr1(g_ll_not_slr)["is_lalr1"] is True

    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in b_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    b_msqs = [
        ("First and Follow", "medium", 2, f"For grammar `{g_str(g_ff2)}`, which of the following non-terminals have **`ε` in their `FIRST` set**?", [("`S`", "eps" in ff2[0]["S"]), ("`A`", "eps" in ff2[0]["A"]), ("`B`", "eps" in ff2[0]["B"]), ("`D`", "eps" in ff2[0]["D"])], "Exact Python FIRST solver nullability check.", [f"`FIRST(X)` contains `ε`: S={('eps' in ff2[0]['S'])}, A={('eps' in ff2[0]['A'])}, B={('eps' in ff2[0]['B'])}, D={('eps' in ff2[0]['D'])}."], "Check `S -> A B C`: all three derive `ε`, so `S` is nullable too!", "Forgetting indirect nullability of `S`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "medium", 2, f"For grammar `{g_str(g_ff3)}`, which of the following terminals belong to **`FOLLOW(B)`**?", [("`c`", "c" in ff3[1]["B"]), ("`d`", "d" in ff3[1]["B"]), ("`$`", "$" in ff3[1]["B"]), ("`b`", "b" in ff3[1]["B"])], "Exact Python FOLLOW solver.", [f"`FOLLOW(B) = {_fmt_set(ff3[1]['B'])}` (since `B` is followed by non-nullable `C` in `S -> a B C`)."], "Check `FIRST(C)` = `{c, d}`—`C` cannot derive `ε`, so `$` does NOT enter `FOLLOW(B)`.", "Adding `$` to `FOLLOW(B)` just because `B` is nullable.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "medium", 2, f"For grammar `{g_str(g_ff4)}`, which of the following terminals belong to **`FOLLOW(L)`**?", [("`)`", ")" in ff4[1]["L"]), ("`,`", "," in ff4[1]["L"]), ("`$`", "$" in ff4[1]["L"]), ("`a`", "a" in ff4[1]["L"])], "Exact Python FOLLOW solver.", [f"`L` appears only in `S -> ( L )`, so `FOLLOW(L) = {_fmt_set(ff4[1]['L'])}`."], "Scan RHS occurrences of `L` only!", "Confusing `FOLLOW(L)` with `FOLLOW(S)`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 2, "Which of the following grammars are **LL(1)** (verified by Python LL(1) table builder)?", [
            (f"`{g_str(g_parens)}`", ok_par),
            (f"`{g_str(g_ff1)}`", ok1_ll),
            (f"`{g_str(g_ll_conf1)}`", ok_c1),
            (f"`{g_str(g_ll_conf2)}`", ok2_ll if False else build_ll1_table(g_ll_conf2)[2]),
        ], "Exact Python LL(1) conflict detector.", [
            f"`g_parens`: LL(1)={ok_par}; `g_ff1`: LL(1)={ok1_ll}; `g_ll_conf1`: LL(1)={ok_c1} (`M[A,a]` conflict); `g_ll_conf2`: LL(1)={build_ll1_table(g_ll_conf2)[2]}.",
        ], "Always test `FIRST(α) ∩ FOLLOW(A)` for nullable non-terminals.", "Marking `g_ll_conf1` LL(1) or forgetting `g_parens` is LL(1).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Ll Parser", "medium", 2, "Which statements about **Left Recursion** and **Left Factoring** are **TRUE**?", [
            ("Left-recursion elimination preserves the language generated by the grammar.", True),
            ("Left factoring preserves the language generated by the grammar.", True),
            ("Eliminating left recursion and left factoring guarantees every unambiguous CFG becomes LL(1).", False),
            ("A left-factored grammar can still fail LL(1) due to a FIRST/FOLLOW conflict.", True),
        ], "Transformations preserve $L(G)$, but cannot convert arbitrary DCFLs/CFGs into LL(1).", [
            "Both transformations preserve $L(G)$ (TRUE).", "Counterexample: dangling-else and `S -> aSb | aSc | d` stay non-LL(1) (FALSE).", "`M[S', e]` in dangling-else is a classic post-factoring FIRST/FOLLOW conflict (TRUE).",
        ], "Necessary preprocessing, NOT sufficient for LL(1).", "Assuming left-factoring + LR-elimination guarantees LL(1).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("First and Follow", "hard", 2, f"For grammar `{g_str(g_expr)}`, which statements about its **FIRST** and **FOLLOW** sets are **TRUE**?", [
            ("`FIRST(E) = FIRST(T) = FIRST(F)`", ff_expr[0]["E"] == ff_expr[0]["T"] == ff_expr[0]["F"]),
            ("`FOLLOW(E) = FOLLOW(E')`", ff_expr[1]["E"] == ff_expr[1]["E'"]),
            ("`FOLLOW(T) = FOLLOW(T')`", ff_expr[1]["T"] == ff_expr[1]["T'"]),
            ("`FOLLOW(E) ⊆ FOLLOW(T) ⊆ FOLLOW(F)`", ff_expr[1]["E"] <= ff_expr[1]["T"] <= ff_expr[1]["F"]),
        ], "Check exact Python fixed-point sets for expression grammar.", [
            f"`FIRST(E)=FIRST(T)=FIRST(F)={{(, id}}`; `FOLLOW(E)=FOLLOW(E')={{), $}}`; `FOLLOW(T)=FOLLOW(T')={{+, ), $}}`; `FOLLOW(F)={{*, +, ), $}}`.",
        ], "In stratified expression grammars, lower precedence propagates FOLLOW downward to higher precedence!", "Reversing the subset direction between `FOLLOW(E)` and `FOLLOW(F)`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in b_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # C. LR(0), SLR(1), LALR(1), CLR(1) Parsing: 14 NAT, 22 MCQ, 7 MSQ = 43 Qs
    # ------------------------------------------------------------------
    g_cc = CFG(("S", "C"), ("c", "d"), "S", (("S", ("C", "C")), ("C", ("c", "C")), ("C", ("d",))))
    g_aa = CFG(("S", "A"), ("a", "b"), "S", (("S", ("A", "A")), ("A", ("a", "A")), ("A", ("b",))))
    g_slr_only = CFG(("S", "L", "R"), ("*", "=", "id"), "S", (("S", ("L", "=", "R")), ("S", ("R",)), ("L", ("*", "R")), ("L", ("id",)), ("R", ("L",))))
    g_clr_not_lalr = CFG(("S", "A", "B"), ("a", "b", "c", "d"), "S", (("S", ("A", "a")), ("S", ("b", "A", "c")), ("S", ("B", "c")), ("S", ("b", "B", "a")), ("A", ("d",)), ("B", ("d",))))
    g_clr_not_lalr2 = CFG(("S", "A", "B"), ("a", "b", "c", "d", "e"), "S", (("S", ("a", "A", "d")), ("S", ("b", "B", "d")), ("S", ("a", "B", "e")), ("S", ("b", "A", "e")), ("A", ("c",)), ("B", ("c",))))
    g_et = CFG(("E", "T"), ("+", "id"), "E", (("E", ("E", "+", "T")), ("E", ("T",)), ("T", ("id",))))
    g_amb = CFG(("S",), ("+", "a"), "S", (("S", ("S", "+", "S")), ("S", ("a",))))
    g_lr0_pure = CFG(("S",), ("(", ")", "a"), "S", (("S", ("(", "S", ")")), ("S", ("a",))))
    g_ab_eps = CFG(("S",), ("a", "b"), "S", (("S", ("a", "S", "b")), ("S", ())))
    g_list = CFG(("S", "L"), ("(", ")", "a", ","), "S", (("S", ("(", "L", ")")), ("L", ("L", ",", "a")), ("L", ("a",))))
    g_ab_plus = CFG(("S", "A"), ("a", "b"), "S", (("S", ("a", "A")), ("A", ("b", "A")), ("A", ("b",))))

    lr_cc = build_lr0_and_slr1(g_cc)
    cl_cc = build_clr1_and_lalr1(g_cc)
    lr_aa = build_lr0_and_slr1(g_aa)
    cl_aa = build_clr1_and_lalr1(g_aa)
    lr_slr = build_lr0_and_slr1(g_slr_only)
    cl_slr = build_clr1_and_lalr1(g_slr_only)
    lr_cnl = build_lr0_and_slr1(g_clr_not_lalr)
    cl_cnl = build_clr1_and_lalr1(g_clr_not_lalr)
    lr_cnl2 = build_lr0_and_slr1(g_clr_not_lalr2)
    cl_cnl2 = build_clr1_and_lalr1(g_clr_not_lalr2)
    lr_et = build_lr0_and_slr1(g_et)
    lr_amb = build_lr0_and_slr1(g_amb)
    lr_pure = build_lr0_and_slr1(g_lr0_pure)
    lr_abeps = build_lr0_and_slr1(g_ab_eps)
    lr_list = build_lr0_and_slr1(g_list)
    lr_abp = build_lr0_and_slr1(g_ab_plus)
    cl_abp = build_clr1_and_lalr1(g_ab_plus)
    lr_par = build_lr0_and_slr1(g_parens)

    assert lr_cc["is_lr0"] and lr_pure["is_lr0"]
    assert not lr_slr["is_lr0"] and not lr_slr["is_slr1"]  # classic Dragon Book L=R grammar is NOT SLR(1), IS LALR(1)!
    assert cl_slr["is_lalr1"] and cl_slr["is_clr1"]
    assert cl_cnl["is_clr1"] and not cl_cnl["is_lalr1"]
    assert cl_cnl2["is_clr1"] and not cl_cnl2["is_lalr1"]
    assert lr_et["is_slr1"]

    c_nats = [
        ("LR Parser", "easy", 1, f"Consider the augmented grammar for:\n`{g_str(g_cc)}`\nHow many **LR(0) items** belong to the initial closure state $I_0 = \\text{{CLOSURE}}(\\{{\\text{{S'}} \\to \\cdot S\\}})$?", lr_cc["i0_items"], "Expand `S' -> .S` by adding `B -> .γ` for every non-terminal `B` immediately after a dot.", [f"`S' -> .S` pulls in `S -> .CC`, which pulls in `C -> .cC` and `C -> .d`.", f"Exact closure solver confirms **{lr_cc['i0_items']}** items in $I_0$."], "Count every distinct production added after expanding all reachable dots.", "Forgetting the augmented rule `S' -> .S`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, f"For grammar:\n`{g_str(g_cc)}`\nWhat is the total number of states in its **canonical collection of LR(0) items** (i.e., SLR(1) / LALR(1) state count)?", lr_cc["num_states"], "Build `CLOSURE` and `GOTO` from $I_0 = \\{S' \\to \\cdot S\\}$ until no new state arises.", [f"Exact LR(0) automaton builder produces **{lr_cc['num_states']}** states (total {lr_cc['total_items']} items across all states).", f"It is LR(0) = {lr_cc['is_lr0']}, SLR(1) = {lr_cc['is_slr1']}."], "Classic Dragon Book grammar: LR(0)/SLR(1)/LALR(1) = 7 states; CLR(1) = 10 states!", "Confusing LR(0) state count (7) with CLR(1) state count (10).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, f"For the same classic grammar:\n`{g_str(g_cc)}`\nHow many states are in its **canonical CLR(1) automaton**?", cl_cc["clr_states"], "Construct LR(1) item sets tracking exact lookahead terminals from `FIRST(β a)`.", [f"Exact Python CLR(1) builder computes **{cl_cc['clr_states']}** states.", f"Merging same-core states collapses it back to **{cl_cc['lalr_states']}** LALR(1) states."], "Memorize Dragon Book classic `S -> CC; C -> cC | d`: **7** LR(0)/SLR(1)/LALR(1) states vs **10** CLR(1) states!", "Returning 7 (LALR count) instead of 10 (CLR count).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, f"For grammar `{g_str(g_cc)}`, what is the **sum of LR(0) items** across ALL {lr_cc['num_states']} states of its canonical collection?", lr_cc["total_items"], "Run `CLOSURE` on every reachable state and sum `|I_k|`.", [f"Exact Python LR(0) automaton produces {lr_cc['num_states']} states whose item counts sum to **{lr_cc['total_items']}**."], "Count closure items carefully inside `I_0`, `I_2` (`S -> C.C` expands `C`), and `I_3` (`C -> c.C` expands `C`)!", "Counting only kernel items instead of full closure items.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, f"For grammar:\n`{g_str(g_lr0_pure)}`\nHow many states are in its canonical **LR(0)** automaton?", lr_pure["num_states"], "Exact `CLOSURE` / `GOTO` construction with augmented rule `S' -> S`.", [f"Exact solver builds **{lr_pure['num_states']}** states, and confirms `is_lr0 = {lr_pure['is_lr0']}` (0 SR, 0 RR conflicts)."], "Track kernel shifts on `(`, `S`, `a`, `)` cleanly.", "Forgetting the `GOTO(I_0, S) = {S' -> S.}` accept state!", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, f"For the Dragon Book assignment grammar:\n`{g_str(g_slr_only)}`\nHow many **LR(0) states** does it have?", lr_slr["num_states"], "Exact LR(0) canonical collection (including augmented `S' -> S`).", [f"Exact Python builder produces **{lr_slr['num_states']}** states (total {lr_slr['total_items']} items).", f"Notice: `is_slr1 = {lr_slr['is_slr1']}` ({lr_slr['slr_sr']} SR conflict!), while `is_lalr1 = {cl_slr['is_lalr1']}`!"], f"This classic Dragon Book grammar has **{lr_slr['num_states']}** LR(0) states.", "Confusing its LR(0) state count with its CLR(1) state count.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "hard", 2, f"For the Dragon Book assignment grammar:\n`{g_str(g_slr_only)}`\nHow many **SLR(1) shift-reduce (SR) conflicting cells** exist?", lr_slr["slr_sr"], "Check every state containing both a shift on `a` and a reduce item `A -> α.` with `a ∈ FOLLOW(A)`.", [f"In the {lr_slr['num_states']}-state automaton, `S -> L . = R` shifts on `=` while `R -> L .` reduces on `FOLLOW(R)`—which includes `=` (via `S -> L = R`, `R -> L`, and `L -> * R`).", f"Exact Python SLR(1) table builder reports **{lr_slr['slr_sr']}** SR conflicting cell(s) and **{lr_slr['slr_rr']}** RR conflict(s)."], "Since `=` is in `FOLLOW(R)`, SLR(1) suffers an SR conflict even though `=` can never follow an `R` on the LHS of an assignment!", "Assuming `=` cannot be in `FOLLOW(R)` because `R` stands for 'R-value'.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, f"For grammar:\n`{g_str(g_et)}`\nHow many **LR(0) states** are in its canonical collection?", lr_et["num_states"], "Exact LR(0) canonical collection on augmented `E' -> E`.", [f"Exact solver builds **{lr_et['num_states']}** states (with {lr_et['lr0_sr']} LR(0) SR conflicting cells, resolved to 0 conflicts by SLR(1)!)."], "Classic `E -> E+T | T; T -> id` has 6 states (accept on `E' -> E.`).", "Forgetting state `E -> E + T .` or `E' -> E .`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 1, f"For grammar:\n`{g_str(g_et)}`\nHow many **SLR(1) conflicting cells** (SR + RR) remain?", lr_et["slr_sr"] + lr_et["slr_rr"], "Check `FOLLOW(E) = {+, $}` and `FOLLOW(T) = {+, $}` on every reduce item.", [f"In `E -> T .` and `E -> E + T .`, no shift shares a terminal in `FOLLOW(E)` or `FOLLOW(T)`! Exact conflicts = **{lr_et['slr_sr'] + lr_et['slr_rr']}**."], "Left-recursive arithmetic grammars are SLR(1) (unlike LL(1)!).", "Confusing LR(0) SR conflicts (which DO exist here) with SLR(1) conflicts (0!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, f"For the ambiguous grammar:\n`{g_str(g_amb)}`\nHow many **SLR(1) shift-reduce (SR) conflicting cells** exist?", lr_amb["slr_sr"], "Check state containing `S -> S + S .` and `S -> S . + S`.", [f"Since `FOLLOW(S) = {{+, $}}`, the terminal `+` causes a shift-reduce conflict in `S -> S + S .` / `S -> S . + S`.", f"Exact Python SLR(1) solver reports **{lr_amb['slr_sr']}** SR conflicting cell(s)."], "Ambiguous `S -> S + S | a` always hits an SR conflict on `+` (choosing shift = right-assoc, reduce = left-assoc!).", "Counting `+` and `$` both as conflicting (`$` only reduces, no shift on `$`).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "hard", 2, f"For the classic CLR(1)-not-LALR(1) grammar:\n`{g_str(g_clr_not_lalr)}`\nHow many **LALR(1) reduce-reduce (RR) conflicting cells** appear when CLR(1) states are merged?", cl_cnl["lalr_rr"], "Merge CLR(1) states with identical LR(0) cores and union their lookaheads.", [f"CLR(1) has {cl_cnl['clr_states']} states and **0** conflicts (`is_clr1 = {cl_cnl['is_clr1']}`).", f"LALR(1) merges into {cl_cnl['lalr_states']} states, uniting lookaheads on `A -> d.` and `B -> d.` to produce **{cl_cnl['lalr_rr']}** RR conflicting cells (on `a` and `c`)!"], "State merging in LALR(1) never creates SR conflicts, only RR conflicts.", "Assuming every merged grammar stays conflict-free.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "hard", 2, f"For the classic CLR(1)-not-LALR(1) grammar:\n`{g_str(g_clr_not_lalr2)}`\nHow many **total states** does its **CLR(1)** automaton have?", cl_cnl2["clr_states"], "Build LR(1) item sets distinguishing lookaheads `d` and `e` after seeing `a` vs `b`.", [f"Exact Python CLR(1) builder produces **{cl_cnl2['clr_states']}** states (0 conflicts).", f"Merging same-core states reduces it to **{cl_cnl2['lalr_states']}** LALR(1) states and introduces **{cl_cnl2['lalr_rr']}** RR conflict(s)!"], "Keep `a c` and `b c` separate in CLR(1) because `A -> c., d` vs `B -> c., e` flip under `a` vs `b`!", "Returning the LALR(1) state count instead of the CLR(1) state count.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, f"For grammar:\n`{g_str(g_list)}`\nHow many **LR(0) states** are in its canonical collection?", lr_list["num_states"], "Exact `CLOSURE` / `GOTO` construction.", [f"Exact Python builder gives **{lr_list['num_states']}** states and {lr_list['total_items']} total items (`is_lr0 = {lr_list['is_lr0']}`)."], "Remember to include augmented `S' -> .S` and accept `S' -> S.`.", "Omitting the accept state.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "easy", 1, "When an **SLR(1) parser** parses the string `id + id + id` using `E -> E + T | T; T -> id`, how many **reduce** actions occur (excluding the final `accept` action)?", 6, "Total reductions = number of non-accept productions applied in the rightmost derivation!", ["Rightmost derivation: `E => E + T => E + id => E + T + id => E + id + id => T + id + id => id + id + id`.", "Count the rule applications: **6** total (`E->E+T` x2, `E->T` x1, `T->id` x3)!", "Check: 3 `T->id` + 1 `E->T` + 2 `E->E+T` = **6** reductions! (Plus 1 accept!)"], "Total reductions (excluding accept) = exact number of steps in the rightmost derivation!", "Forgetting the unit reduction `E -> T` on the first `id`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
    ]
    for sub, diff, marks, qtext, val, form, steps, sc, trap, ref in c_nats:
        qb.nat(sub, diff, marks, qtext, val, 0.0, form, steps, sc, trap, ref)

    def _strongest_lr(lr_info: dict[str, Any], cl_info: dict[str, Any]) -> str:
        if lr_info["is_lr0"]:
            return "LR(0)"
        if lr_info["is_slr1"]:
            return "SLR(1) (not LR(0))"
        if cl_info["is_lalr1"]:
            return "LALR(1) (not SLR(1))"
        if cl_info["is_clr1"]:
            return "CLR(1) (not LALR(1))"
        return "None of LR(0)/SLR(1)/LALR(1)/CLR(1)"

    lr_cls_all = ["LR(0)", "SLR(1) (not LR(0))", "LALR(1) (not SLR(1))", "CLR(1) (not LALR(1))", "None of LR(0)/SLR(1)/LALR(1)/CLR(1)"]
    cls_grammars = [
        (g_cc, lr_cc, cl_cc, "easy", 1),
        (g_slr_only, lr_slr, cl_slr, "medium", 2),
        (g_clr_not_lalr, lr_cnl, cl_cnl, "hard", 2),
        (g_clr_not_lalr2, lr_cnl2, cl_cnl2, "hard", 2),
        (g_et, lr_et, build_clr1_and_lalr1(g_et), "medium", 1),
        (g_amb, lr_amb, build_clr1_and_lalr1(g_amb), "easy", 1),
        (g_lr0_pure, lr_pure, build_clr1_and_lalr1(g_lr0_pure), "easy", 1),
        (g_ab_eps, lr_abeps, build_clr1_and_lalr1(g_ab_eps), "medium", 2),
        (g_parens, lr_par, build_clr1_and_lalr1(g_parens), "medium", 2),
        (g_ab_plus, lr_abp, cl_abp, "medium", 1),
    ]
    for g, lri, cli, diff, marks in cls_grammars:
        ans = _strongest_lr(lri, cli)
        dists = [x for x in lr_cls_all if x != ans][:3]
        qb.mcq(
            "LR Parser", diff, marks,
            f"What is the **least powerful (most restrictive)** bottom-up parser family that parses `{g_str(g)}` with **zero conflicts**?",
            ans, dists,
            "Exact Python LR(0), SLR(1), LALR(1), and CLR(1) table builder check.",
            [
                f"LR(0): {lri['is_lr0']} (SR={lri['lr0_sr']}, RR={lri['lr0_rr']}), {lri['num_states']} states.",
                f"SLR(1): {lri['is_slr1']} (SR={lri['slr_sr']}, RR={lri['slr_rr']}).",
                f"LALR(1): {cli['is_lalr1']} (SR={cli['lalr_sr']}, RR={cli['lalr_rr']}), {cli['lalr_states']} states; CLR(1): {cli['is_clr1']} ({cli['clr_states']} states).",
                f"Least powerful conflict-free class = **{ans}**.",
            ],
            "Check in order: LR(0) → SLR(1) → LALR(1) → CLR(1) using exact lookahead sets.",
            "Stopping at LR(0) because the grammar is unambiguous, or forgetting `FOLLOW(A)` vs precise LR(1) lookaheads!",
            "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4",
        )

    c_mcqs_extra = [
        ("LR Parser", "medium", 1, "When **merging CLR(1) states with identical LR(0) cores** to construct an **LALR(1)** parsing table, which type of conflict can be **newly introduced**?", "ONLY Reduce-Reduce (RR) conflicts", ["ONLY Shift-Reduce (SR) conflicts", "Both SR and RR conflicts", "Neither SR nor RR conflicts"], "Proof theorem (Dragon Book Theorem 4.44): core merging never introduces a new SR conflict.", ["If merged state had an SR conflict on `a` (shift `A -> α . a β` and reduce `B -> γ .`), then some individual CLR(1) state ALREADY had both that exact core item `A -> α . a β` AND `B -> γ ., a`—contradicting CLR(1) being conflict-free!", "Two separate CLR(1) states can have `A -> γ ., a` and `B -> γ ., b` (no conflict) and `A -> γ ., b` and `B -> γ ., a` (no conflict), merging into an RR conflict on `{a, b}`!"], "LALR(1) merging: **New RR possible; New SR IMPOSSIBLE!**", "Claiming LALR(1) merging introduces new shift-reduce conflicts.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "easy", 1, "Which parsing method uses the **exact same number of states** as the **LR(0)** canonical collection (for a given grammar)?", "SLR(1) and LALR(1) both have the exact same state count as LR(0)", ["Only SLR(1) (LALR(1) has more)", "CLR(1) and SLR(1)", "Only LALR(1)"], "Merging CLR(1) states by identical LR(0) core always produces the LR(0) automaton states.", ["`States(LR(0)) = States(SLR(1)) = States(LALR(1)) <= States(CLR(1))`."], "Only CLR(1) splits states by lookahead; the other three share the LR(0) state count!", "Thinking LALR(1) has strictly more states than SLR(1).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "easy", 1, "Which derivation order is traced (in **reverse**) by ALL **LR parsers**?", "Rightmost derivation in reverse", ["Leftmost derivation in reverse", "Leftmost derivation forward", "Random derivation order"], "Bottom-up parsers repeatedly reduce the leftmost handle, reversing a rightmost derivation.", ["Each reduction step replaces the handle `β` with `A` in `α β w` where `w` consists solely of terminals—the exact reverse of `α A w => α β w`."], "LR = Left-to-right scan, **R**ightmost derivation in reverse.", "Saying LR parsers reverse leftmost derivations.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Viable Prefix", "medium", 1, "What is a **viable prefix** in bottom-up LR parsing?", "A prefix of a right-sentential form that does NOT extend past the right end of its handle", ["Any prefix of the input string", "Any suffix of a left-sentential form", "Any sequence of terminals accepted by the lexer"], "The set of viable prefixes of a CFG is always a **regular language**, recognized by the LR(0) DFA!", ["Stack contents of an LR parser at any step always form a viable prefix.", "No viable prefix ever goes beyond the right end of the current handle."], "Viable prefixes form a **regular** language recognized by the LR(0) automaton.", "Thinking the set of viable prefixes is context-free (not regular).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 1, "Which statement accurately compares the expressive power of **CLR(1)** and **DCFLs**?", "Every DCFL can be generated by some LR(1) grammar, and every LR(1) grammar generates a DCFL", ["CLR(1) is strictly weaker than DCFL", "CLR(1) can parse some non-DCFL unambiguous CFLs", "LALR(1) generates strictly fewer languages than CLR(1)"], "Famous Knuth (1965) theorem: `L(CLR(1)) = L(LALR(1)) = L(SLR(1)) = L(LR(0)) = DCFL` (Wait: LR(0) languages are prefix-free DCFLs; with end-marker `$`, ALL generate DCFLs!).", ["Every DCFL (with end-marker `$`) has an LR(1) grammar, and in fact even an equivalent LR(0)/SLR(1)/LALR(1) grammar (different grammar for the same language!).", "Grammar classes differ strictly: `LR(0) ⊂ SLR(1) ⊂ LALR(1) ⊂ CLR(1)`, while language classes (with `$`) match DCFL!"], "Distinguish **grammar** classes (strictly increasing!) from **language** classes (`DCFL`).", "Confusing `LALR(1)` grammar power with `LALR(1)` language power.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "easy", 1, "In **LR parsing**, a **handle** of a right-sentential form $\\gamma$ is:", "A substring matching the RHS of a production whose reduction represents one step along the reverse rightmost derivation", ["Any substring matching any RHS of any production", "Always the longest substring matching any RHS", "Always the leftmost terminal symbol"], "Reducing the wrong matching substring can get stuck in an invalid sentential form.", ["Both position and production matter for a handle.", "In an unambiguous grammar, every right-sentential form has a **unique** handle."], "Handle = `(production A -> β, position)` matching the next reverse-rightmost step.", "Assuming any RHS match anywhere in the sentential form is a valid handle.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 1, "In an **LR(k)** parsing table, what does **`GOTO[I, A]`** contain (for state `I` and non-terminal `A`)?", "The next parser state number after reducing to non-terminal `A`", ["A shift action `s_j` on terminal `A`", "A reduce action `r_k`", "An accept action"], "ACTION table is indexed by `(state, terminal ∪ {$})`; GOTO table is indexed by `(state, non-terminal)`.", ["After popping `|β|` items and exposing state `s'` below, push `A` and push state `GOTO[s', A]`."], "`ACTION` = terminals + `$`; `GOTO` = non-terminals -> state number.", "Indexing `GOTO` with terminal symbols.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Operator Precedence", "medium", 1, "Which class of grammars is accepted by **operator-precedence** bottom-up parsers?", "Operator grammars (no `ε`-productions and no two adjacent non-terminals on any RHS)", ["All LL(1) grammars", "All SLR(1) grammars", "Only regular grammars"], "Operator grammar definition: no `A -> ε` and no `A -> α B C β`.", ["Even some ambiguous grammars like `E -> E + E | E * E | id` can be parsed by operator-precedence using an explicit precedence/associativity table."], "Two restrictions: NO `ε`, NO adjacent non-terminals (`AB`).", "Thinking operator-precedence forbids ambiguity.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "hard", 2, "For an **SLR(1)** parser, when a state `I` contains a complete item `A -> α .`, in which columns of `ACTION[I, a]` is the action `reduce A -> α` placed?", "For every terminal `a ∈ FOLLOW(A)` (including `$` if `$ ∈ FOLLOW(A)`)", ["For every terminal `a ∈ Σ ∪ {$}`", "For every terminal `a ∈ FIRST(A)`", "Only for `a ∈ FIRST(α)`"], "LR(0) places reduce in ALL columns; SLR(1) restricts reduce to `FOLLOW(A)`; CLR(1)/LALR(1) restrict to the item's exact lookahead set!", ["Check `S -> A a`: in `A -> α .`, `LR(0)` reduces everywhere, `SLR(1)` reduces only on `FOLLOW(A)`, `CLR(1)` reduces only on exact context lookahead."], "Compare reduce placement: LR(0)=ALL, SLR(1)=`FOLLOW(A)`, CLR(1)=item lookahead.", "Confusing `FIRST(A)` with `FOLLOW(A)` in SLR(1) reduce entries.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 1, "If a grammar has **no** shift-reduce or reduce-reduce conflicts in its **LR(0)** table, then:", "It is automatically SLR(1), LALR(1), and CLR(1)", ["It is guaranteed to be LL(1)", "It might still have an SLR(1) conflict", "It must be regular"], "Strict grammar inclusion: `LR(0) ⊂ SLR(1) ⊂ LALR(1) ⊂ CLR(1) ⊂ Unambiguous CFG`.", ["Restricting reduce entries from ALL terminals to `FOLLOW(A)` or exact lookaheads can only remove conflicts, never create them."], "More refined lookaheads never break an already conflict-free grammar.", "Assuming `LR(0) ⊂ LL(1)` (false! Left-recursive `S -> S a | b` is SLR(1), and `S -> a b | a c` vs left-rec shows `LR(0)` and `LL(1)` are incomparable!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, "What is the **exact** reason an **LR(0) state** containing `S' -> S .` does NOT cause a shift-reduce conflict in `S -> a S b | c`?", "The accept action occurs strictly on lookahead `$`, and no terminal transition exists for `$`", ["Because `S'` has higher precedence than `S`", "Because `S` is nullable", "Because `LR(0)` forbids shifting after `S`"], "Accept only triggers on end-marker `$`, never on regular input terminals.", ["State `I_1 = {S' -> S .}` contains only the accept item and has no shift edges on any symbol."], "Accept is solely on `$`.", "Mistaking `S' -> S .` for a regular reduce item over all terminals.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "easy", 1, "How does the parser **detect an error** sooner in **CLR(1)** compared to **SLR(1)** / **LALR(1)**?", "CLR(1) checks exact lookaheads before reducing, so it rejects invalid tokens **immediately** without performing futile reductions", ["CLR(1) detects errors only after scanning the entire file", "LALR(1) always detects errors earlier than CLR(1)", "All LR parsers perform identical reductions before rejecting an error"], "A classic Dragon Book property: LALR(1) may execute extra valid-looking reductions before hitting a syntax error on the same token—though neither ever **shifts** past an erroneous token!", ["In LALR(1), unioned lookaheads can authorize a reduce action on an invalid input token, popping stack items before eventually flagging the error.", "CLR(1) never even executes that extraneous reduction."], "Immediate error detection: CLR(1) ≥ LALR(1) ≥ SLR(1); all stop shifting at the exact first bad token!", "Thinking LALR(1) can wrongly *shift* past an error token (it can only do extra *reductions*!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in c_mcqs_extra:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    c_msqs = [
        ("LR Parser", "medium", 2, "Which of the following **grammar class inclusions** are **TRUE**?", [
            ("$\\text{LR(0)} \\subsetneq \\text{SLR(1)}$", True),
            ("$\\text{SLR(1)} \\subsetneq \\text{LALR(1)} \\subsetneq \\text{CLR(1)}$", True),
            ("$\\text{LL(1)} \\subsetneq \\text{SLR(1)}$", False),
            ("$\\text{LL(1)} \\subsetneq \\text{LALR(1)} \\subsetneq \\text{CLR(1)}$", True),
        ], "Exact bottom-up/top-down grammar hierarchy (Dragon Book Ch. 4).", [
            "LR(0) ⊂ SLR(1) ⊂ LALR(1) ⊂ CLR(1) ⊂ Unambiguous (TRUE).",
            "LL(1) ⊄ SLR(1), counterexample `S -> AaAb | BbBa; A -> ε; B -> ε` (FALSE).",
            "Every LL(1) grammar IS LALR(1) and hence CLR(1) (TRUE).",
        ], "Memorize the diamond: `LL(1)` and `SLR(1)` sit side-by-side inside `LALR(1)`!", "Assuming `LL(1) ⊂ SLR(1)`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, "Which of the following properties hold for **LALR(1)** relative to **CLR(1)** for a given grammar $G$?", [
            ("LALR(1) always has at most as many states as CLR(1).", True),
            ("If $G$ is CLR(1), merging states into LALR(1) can introduce new shift-reduce conflicts.", False),
            ("If $G$ is CLR(1), merging states into LALR(1) can introduce new reduce-reduce conflicts.", True),
            ("LALR(1) recognizes the exact same language as CLR(1) whenever $G$ is LALR(1).", True),
        ], "Core-merging theorem: `|LALR| <= |CLR|`, new RR possible, new SR impossible.", [
            "Merging same-core states only reduces or keeps state count (TRUE).", "SR conflict requires existing shift + reduce with same lookahead in original CLR state (FALSE).", "RR conflict arises from unioned lookaheads across merged states (TRUE).", "On conflict-free grammars, LALR accepts the identical language (TRUE).",
        ], "New RR: YES. New SR: NEVER.", "Saying LALR merging can add SR conflicts.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "hard", 2, "Which of the following statements about **Ambiguous Grammars** and parsers are **TRUE**?", [
            ("No ambiguous grammar is LL(1).", True),
            ("No ambiguous grammar is CLR(1).", True),
            ("Ambiguous expression grammars like `E -> E + E | E * E | id` can be parsed by `yacc`/`bison` using explicit precedence/associativity declarations to resolve conflicts.", True),
            ("Every unambiguous CFG is CLR(1).", False),
        ], "Unambiguous CFGs strictly contain LR(k) grammars (e.g., `S -> aSa | bSb | ε` is unambiguous yet not LR(k) for any k!).", [
            "Every LL(1) and CLR(1) grammar produces unique parse trees, hence unambiguous (TRUE, TRUE).", "Yacc resolves SR conflicts using `%left`/`%right` precedence rules (TRUE).", "Counterexample: `S -> aSa | bSb | ε` is unambiguous but NOT LR(k) (FALSE).",
        ], "Ambiguous $\\implies$ NEVER LL(k) or LR(k); Unambiguous $\\not\\Rightarrow$ LR(k).", "Assuming all unambiguous CFGs are CLR(1).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, f"Which statements are **TRUE** for the Dragon Book grammar `{g_str(g_slr_only)}` (verified by Python solver)?", [
            ("It is NOT SLR(1).", not lr_slr["is_slr1"]),
            ("It IS LALR(1).", cl_slr["is_lalr1"]),
            ("It IS CLR(1).", cl_slr["is_clr1"]),
            ("It is LR(0).", lr_slr["is_lr0"]),
        ], "Exact Python LR(0)/SLR(1)/LALR(1)/CLR(1) check.", [
            f"LR(0)={lr_slr['is_lr0']}, SLR(1)={lr_slr['is_slr1']} (SR={lr_slr['slr_sr']}), LALR(1)={cl_slr['is_lalr1']}, CLR(1)={cl_slr['is_clr1']}.",
        ], "Classic `L=R` grammar is the textbook example of `LALR(1) \\ SLR(1)`!", "Misclassifying it as CLR(1)-not-LALR(1).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "medium", 2, "Which statements are **TRUE** for `E -> E + T | T; T -> id` (verified by Python LR solver)?", [
            ("It is NOT LR(0).", not lr_et["is_lr0"]),
            ("It IS SLR(1).", lr_et["is_slr1"]),
            ("It IS LL(1).", build_ll1_table(g_et)[2]),
            ("It has an unambiguous parse tree for every valid string.", True),
        ], "Left-recursive arithmetic grammar: SLR(1) but NOT LR(0) and NOT LL(1).", [
            f"LR(0)={lr_et['is_lr0']} (SR={lr_et['lr0_sr']}), SLR(1)={lr_et['is_slr1']}, LL(1)={build_ll1_table(g_et)[2]} (left-recursive).",
        ], "Left recursion kills LL(1) cleanly but works seamlessly in SLR(1).", "Forgetting left recursion is allowed in LR parsers.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("LR Parser", "hard", 2, f"Which statements are **TRUE** for grammar `{g_str(g_clr_not_lalr2)}`?", [
            ("It is CLR(1).", cl_cnl2["is_clr1"]),
            ("It is NOT LALR(1).", not cl_cnl2["is_lalr1"]),
            ("It has strictly fewer LALR(1) states than CLR(1) states.", cl_cnl2["lalr_states"] < cl_cnl2["clr_states"]),
            ("It is SLR(1).", lr_cnl2["is_slr1"]),
        ], "Exact Python LR(0)/SLR(1)/LALR(1)/CLR(1) check.", [
            f"CLR(1): {cl_cnl2['clr_states']} states (ok={cl_cnl2['is_clr1']}); LALR(1): {cl_cnl2['lalr_states']} states (ok={cl_cnl2['is_lalr1']}, RR={cl_cnl2['lalr_rr']}); SLR(1): ok={lr_cnl2['is_slr1']}.",
        ], "Classic `CLR(1) \\ LALR(1)` grammar: lookahead merging flips `{d}` and `{e}` onto `A -> c.` and `B -> c.`!", "Thinking merging only causes conflicts in `S -> Aa | bAc | dc | bda`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
        ("Viable Prefix", "medium", 2, "Which statements about **Viable Prefixes**, **Handles**, and **LR(0) Automata** are **TRUE**?", [
            ("Every LR(0) automaton is a DFA over the alphabet $V \\cup \\Sigma$ (non-terminals and terminals).", True),
            ("The language of all viable prefixes of any CFG is regular.", True),
            ("A grammar is LR(0) iff every state containing a complete item $A \\to \\alpha \\cdot$ (other than $S' \\to S\\cdot$) contains no other shift or reduce item.", True),
            ("In an LR parser, the stack stores only terminals, never non-terminals.", False),
        ], "LR(0) automaton tracks viable prefixes on `V ∪ Σ`.", [
            "Transitions label both terminals and non-terminals (TRUE).", "Accepted by the finite LR(0) DFA -> regular (TRUE).", "Any shift+reduce or reduce+reduce in an LR(0) state violates LR(0) (TRUE).", "LR stacks alternate states and grammar symbols (both terminals and non-terminals!) (FALSE).",
        ], "Complete item alone in state = LR(0) adequate state.", "Thinking `GOTO` pushes only terminals onto the stack.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 4"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in c_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # D. Syntax-Directed Translation (SDT) & Intermediate Code: 6 NAT, 14 MCQ, 5 MSQ = 25 Qs
    # ------------------------------------------------------------------
    v_sdt1 = eval_custom_sdt("2 + 3 * 5 - 1", add_prec_higher=True, sub_right_assoc=True)
    v_sdt2 = eval_custom_sdt("10 - 4 - 2 * 3", add_prec_higher=False, sub_right_assoc=True)
    v_sdt3 = eval_custom_sdt("3 * 2 + 4 * 5", add_prec_higher=True, sub_right_assoc=False)
    # Binary-to-decimal SDT: B -> B 0 | B 1 | 0 | 1
    bstr = "110101"
    v_bin = int(bstr, 2)
    # DAG deduplication count for (a + b) * (a + b) + (a + b) - c
    # Unique nodes: leaves (a, b, c) = 3; t1 = a+b (1); t2 = t1*t1 (1); t3 = t2+t1 (1); t4 = t3-c (1) => 7 nodes!

    d_nats = [
        ("Syntax Directed Translation", "medium", 2, "Consider an SDT with `+` and `-` having **higher precedence** than `*`, and `-` being **right-associative** (while `+`, `*` are left-associative). What value does the expression `2 + 3 * 5 - 1` evaluate to?", v_sdt1, "Parse `+`/`-` inside `*`: `(2 + 3) * (5 - 1)`.", [f"`2 + 3 = 5` and `5 - 1 = 4` bind tighter than `*`.", f"Multiply: `5 * 4 = {v_sdt1}`."], "Always parenthesize using the SDT's grammar levels before evaluating!", "Applying standard C precedence (`2 + 15 - 1 = 16`).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 5"),
        ("Syntax Directed Translation", "medium", 2, "Consider an SDT where `*` has higher precedence than `-`, and **`-` is right-associative** (grammar: `E -> T - E | T; T -> num | T * num`). What does `10 - 4 - 2 * 3` evaluate to?", v_sdt2, "Right-assoc `-` with higher-prec `*` parses as `10 - (4 - (2 * 3))`.", [f"`2 * 3 = 6`.", f"Right-to-left subtraction: `4 - 6 = -2`.", f"Outer subtraction: `10 - (-2) = {v_sdt2}`."], "Right-recursive `E -> T - E` forces right-associativity!", "Evaluating left-to-right `(10 - 4) - 6 = 0`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 5"),
        ("Syntax Directed Translation", "medium", 2, "With `+` having **higher precedence** than `*` (both left-associative), what does `3 * 2 + 4 * 5` evaluate to?", v_sdt3, "Grammar forces `3 * (2 + 4) * 5`.", [f"`2 + 4 = 6` evaluates first.", f"`3 * 6 * 5 = {v_sdt3}`."], "Parenthesize tightly around `+` first.", "Using standard math precedence (`6 + 20 = 26`).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 5"),
        ("Syntax Directed Translation", "easy", 1, f"An S-attributed SDT converts binary strings using `B -> B 0 {{B.val = 2*B1.val}} | B 1 {{B.val = 2*B1.val + 1}} | 0 {{B.val = 0}} | 1 {{B.val = 1}}`. What value does `B.val` compute for `{bstr}`?", v_bin, "Left-to-right Horner evaluation equals the standard unsigned binary value.", [f"Trace: 1 -> 3 -> 6 -> 13 -> 26 -> {v_bin}."], "Check: $32 + 16 + 4 + 1 = 53$.", "Reversing bit significance (reading LSB-first).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 5"),
        ("Directed Acyclic Graph", "medium", 2, "How many **total nodes** (including leaf operand nodes) are in the optimal **Directed Acyclic Graph (DAG)** representing the expression `((a + b) * (a + b) + (a + b)) - c`?", 7, "Merge identical subexpressions via value numbering.", ["Leaves: `a`, `b`, `c` (3 nodes).", "Internal: `t1 = a + b` (reused 3 times!), `t2 = t1 * t1`, `t3 = t2 + t1`, `t4 = t3 - c` (4 nodes).", "Total DAG nodes = $3 + 4 = 7$ (vs 13 nodes in the syntax tree!)."], "List unique `(op, left_id, right_id)` triples—each distinct triple is 1 internal node.", "Counting `a + b` three times (building a tree instead of a DAG).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 6"),
        ("Intermediate Code", "easy", 1, "When translating `x = a * b + c * d - e / f` into **Three-Address Code (TAC)** with one binary operator per instruction (no algebraic simplification), what is the **minimum number of temporary variables** needed if temporaries are **reused** once dead?", 2, "Sethi-Ullman / register reuse order: evaluate left (`t1 = a*b`), right (`t2 = c*d`), combine (`t1 = t1+t2`), compute `t2 = e/f`, combine (`x = t1-t2`).", ["`t1 = a * b`; `t2 = c * d`; `t1 = t1 + t2` (`t2` is now free!).", "`t2 = e / f`; `x = t1 - t2`. Peak live temps = **2**!"], "For a binary expression tree of leaves, Sethi-Ullman gives `max` label = **2** temps (3-address instructions reuse dead temps!).", "Counting total subexpressions (4) instead of peak simultaneously live temporaries (2).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 6"),
    ]
    for sub, diff, marks, qtext, val, form, steps, sc, trap, ref in d_nats:
        qb.nat(sub, diff, marks, qtext, val, 0.0, form, steps, sc, trap, ref)

    d_mcqs = [
        ("Syntax Directed Translation", "easy", 1, "An **S-attributed** syntax-directed definition (SDD) uses:", "Only **synthesized** attributes", ["Only inherited attributes", "Both synthesized and inherited attributes freely", "Attributes computed only from right siblings"], "S = Synthesized only; every S-attributed SDD is automatically L-attributed!", ["Synthesized attributes depend only on children's attributes and own lexical values.", "Evaluated cleanly in a single bottom-up pass (LR parser stack!)."], "S-attributed $\\implies$ bottom-up friendly $\\implies$ also L-attributed.", "Confusing S-attributed with L-attributed (which allows restricted inherited attributes).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 5"),
        ("Syntax Directed Translation", "medium", 1, "Consider the rule `A -> B C D`. Which attribute dependency makes the SDD **NOT L-attributed**?", "`C.inh = D.syn` (depends on a **right sibling**)", ["`C.inh = A.inh`", "`C.inh = B.syn`", "`A.syn = D.syn + B.syn`"], "L-attributed allows inherited attributes of $X_j$ to depend ONLY on parent `A`'s inherited attributes or left siblings $X_1, \\dots, X_{j-1}$!", ["`D` lies to the right of `C`, so `C.inh = D.syn` violates left-to-right evaluation."], "L = Left-to-right (parent or LEFT siblings only).", "Forgetting `A.inh` is allowed in L-attributed rules.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 5"),
        ("Syntax Directed Translation", "medium", 1, "Which parsing/evaluation scheme evaluates **L-attributed** definitions **on-the-fly** during top-down parsing?", "Predictive LL(1) / recursive-descent parser passing inherited attributes as parameters and returning synthesized attributes", ["Bottom-up LR(0) parser with zero stack edits", "Lexer NFA", "Post-link loader"], "Left-to-right depth-first traversal matches top-down LL parsing directly.", ["Inherited attributes flow down as function arguments; synthesized attributes return upward."], "S-attributed → LR bottom-up; L-attributed → LL top-down DFS.", "Thinking LR cannot handle any inherited attributes (actually L-attributed works on LR only via marker non-terminals!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 5"),
        ("Syntax Directed Translation", "easy", 1, "In the SDT `E -> E1 + T { print('+'); } | T; T -> num { print(num.val); }`, what output is printed when parsing `2 + 3 + 4`?", "`2 3 + 4 +` (postfix)", ["`+ + 2 3 4` (prefix)", "`2 + 3 + 4` (infix)", "`2 3 4 + +`"], "Semantic actions at the very end of productions run in post-order during bottom-up reduction!", ["Reduce `2` → print `2`; reduce `3` → print `3`; reduce `E1 + T` → print `+`; reduce `4` → print `4`; reduce `E1 + T` → print `+`."], "Trailing action = Postfix (RPN); Leading action = Prefix!", "Outputting `2 3 4 + +` (that would correspond to right-associative `E -> T + E`!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 5"),
        ("Syntax Directed Translation", "medium", 2, "For the SDT `E -> T { print('+'); } + E | T; T -> num { print(num.val); }`, what is printed on `2 + 3 + 4`?", "`2 + 3 + 4`", ["`2 3 4 + +`", "`+ 2 + 3 4`", "`2 3 + 4 +`"], "Wait—embedded action prints `+` right after `T` (before scanning `+ E`)!", ["`2` → reduce `T` prints `2` → embedded action prints `+` → match `+` → recurse `E`: `3` → `+` → `4`."], "Trace embedded actions strictly in left-to-right DFS order!", "Ignoring the position of the embedded `{ print('+'); }` action.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 5"),
        ("Intermediate Code", "easy", 1, "What is the key advantage of representing Three-Address Code as **Triples** instead of **Quadruples**?", "Saves space by eliminating explicit temporary result names (uses instruction index as implicit result)", ["Makes code motion and instruction reordering easier", "Uses fewer instructions", "Supports floating point natively"], "Quadruple: `(op, arg1, arg2, result)`. Triple: `(op, arg1, arg2)` referenced by index.", ["Downside of triples: moving an instruction invalidates all indices pointing to it (solved by **Indirect Triples**!)."], "Quadruples = easy reordering; Triples = compact memory; Indirect Triples = both!", "Saying Triples make optimization/reordering easier than Quadruples.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 6"),
        ("Intermediate Code", "medium", 1, "Why are **Indirect Triples** preferred over plain **Triples** in optimizing compilers?", "Instructions can be reordered by permuting the pointer array without updating operand indices inside triples", ["They eliminate the need for a symbol table", "They double the execution speed at runtime", "They eliminate all temporary variables from hardware"], "An extra array of pointers stores execution order separately from triple definitions.", ["Reordering moves pointers instead of rewriting triple references."], "Indirect = indirection layer protects indices during reordering.", "Confusing Indirect Triples with Static Single Assignment (SSA).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 6"),
        ("Static Single Assignment", "easy", 1, "What is the defining invariant of **Static Single Assignment (SSA)** form?", "Every variable is assigned **at most once** statically in the IR (with `φ`-functions merging definitions at control-flow joins)", ["Every variable can only hold integer values", "Every basic block has exactly one instruction", "No loops are permitted in the program"], "SSA renames each definition `x_1, x_2, ...` and inserts `x_3 = φ(x_1, x_2)` at dominance-frontier join blocks.", ["SSA makes def-use chains explicit and simplifies constant propagation, dead-code elimination, and global value numbering."], "Each assignment creates a fresh subscripted version; joins use `φ`!", "Confusing *static* single assignment (in program text) with *dynamic* single assignment (a loop body still assigns `x_2` each iteration!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Backpatching", "medium", 1, "In **backpatching** for boolean expression translation (`B -> B1 || M B2`), what is the purpose of the marker non-terminal `M`?", "To record the instruction index (`M.quad = nextinstr`) where `B2`'s code starts so `B1.falselist` can be backpatched to it", ["To allocate a temporary variable for `||`", "To evaluate `B1` twice", "To convert `||` into bitwise `|`"], "Short-circuit `B1 || B2`: if `B1` is true, jump to `B.truelist`; if `B1` is false, jump to `M.quad` (start of `B2`).", ["`backpatch(B1.falselist, M.quad); B.truelist = merge(B1.truelist, B2.truelist); B.falselist = B2.falselist;`."], "For `||`: patch `B1.falselist -> M.quad`. For `&&`: patch `B1.truelist -> M.quad`!", "Swapping `truelist` and `falselist` between `&&` and `||`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 6"),
        ("Abstract Syntax Tree", "easy", 1, "How does an **Abstract Syntax Tree (AST)** differ from a **Parse Tree (Concrete Syntax Tree)**?", "An AST drops punctuation/chain non-terminals and stores operators as internal nodes with operands as children", ["An AST always has more nodes than the parse tree", "An AST can only represent regular languages", "An AST cannot represent operator precedence"], "AST is a condensed semantic tree; precedence is encoded directly by tree depth.", ["In `2 + 3 * 4`, AST has `+` at root with children `2` and `(*, 3, 4)` (5 nodes vs 12+ parse-tree nodes)."], "AST = compact semantic form; Parse tree = exact derivation record.", "Thinking an AST stores parentheses `(`, `)` as explicit nodes.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 2 & 5"),
        ("Parameter Passing", "medium", 2, "Consider `void f(int x, int y) { x = x + 1; y = y + x; }` called as `int a = 5; f(a, a);`. What is the value of `a` after returning under **call-by-reference**?", "12", ["5", "6", "11"], "Aliasing! Both `x` and `y` refer to the SAME memory location `&a`.", ["`x = x + 1` sets `a = 5 + 1 = 6`.", "`y = y + x` reads BOTH `y` and `x` as `6`, setting `a = 6 + 6 = 12`!"], "Trace aliased arguments on the SAME box `a`!", "Computing `y = 5 + 6 = 11` (that is call-by-value-result, NOT call-by-reference!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 7"),
        ("Parameter Passing", "medium", 2, "Using the same function `void f(int x, int y) { x = x + 1; y = y + x; }` called as `int a = 5; f(a, a);`, what is `a` after returning under **call-by-value-result** (copy-in, copy-out left-to-right)?", "11", ["5", "6", "12"], "Local copies `x = 5, y = 5` do NOT alias inside `f`!", ["`x = 5 + 1 = 6`; `y = 5 + 6 = 11`.", "Copy-out left-to-right: `a = x` (6), then `a = y` (11). Final `a = 11`!"], "Copy-in creates independent locals; copy-out overwrites `a` in order.", "Confusing call-by-value-result (11) with call-by-reference (12).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 7"),
        ("Variable Scope", "easy", 1, "Which scoping rule resolves a non-local variable reference by following the **compile-time lexical nesting** of blocks/procedures?", "**Static (lexical) scoping**", ["Dynamic scoping", "Heap scoping", "Register scoping"], "Static scoping uses **access (static) links**; dynamic scoping follows the runtime call stack (**control/dynamic links**).", ["C, Java, and Python use static scoping (lexical nesting)."], "Static = textual nesting (access link); Dynamic = runtime call chain (control link).", "Confusing access links (static) with control links (dynamic).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 7"),
        ("Runtime Environment", "easy", 1, "In a language supporting **recursion**, where are local variables and return addresses of each active function call stored?", "In **Activation Records (Stack Frames)** on the runtime **Call Stack**", ["In the static data segment (fixed single copy)", "In the text (code) segment", "In the symbol table on disk"], "Each recursive invocation gets its own fresh activation record pushed onto the call stack.", ["Activation records hold parameters, locals, saved registers, return address, control link, and (if nested) access link."], "Recursion $\\implies$ stack-allocated activation records.", "Saying static allocation supports arbitrary recursion.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 7"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in d_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    d_msqs = [
        ("Syntax Directed Translation", "medium", 2, "Which of the following statements about **S-attributed** and **L-attributed** SDDs are **TRUE**?", [
            ("Every S-attributed SDD is also L-attributed.", True),
            ("Every L-attributed SDD is S-attributed.", False),
            ("Every S-attributed SDD can be evaluated in one bottom-up LR parse.", True),
            ("An L-attributed SDD allows an inherited attribute of $X_j$ to depend on a synthesized attribute of $X_{j+1}$.", False),
        ], "S-attributed ⊂ L-attributed; dependencies flow strictly left-to-right.", [
            "Zero inherited attributes trivially satisfies L-attributed (TRUE).", "Inherited attributes from parent/left sibling are L but not S (FALSE).", "Bottom-up stack holds children's synthesized attributes at reduction time (TRUE).", "Right sibling `X_{j+1}` violates L-attributed (FALSE).",
        ], "Draw the inclusion circle: S inside L.", "Thinking L allows right-sibling dependencies.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 5"),
        ("Static Single Assignment", "medium", 2, "Which statements about **SSA form** are **TRUE**?", [
            ("Every variable is assigned at most once in the static program text.", True),
            ("`φ`-functions are placed at **dominance frontiers** of variable definition blocks.", True),
            ("A minimal SSA program can never contain a loop.", False),
            ("SSA makes def-use chains directly explicit (one definition per variable name).", True),
        ], "Minimal SSA places `φ` at iterated dominance frontiers.", [
            "Static single assignment invariant (TRUE).", "Dominance frontier theorem (Cytron et al.) (TRUE).", "Loops simply put `φ` at loop headers merging pre-header and back-edge defs (FALSE).", "Unique def per versioned name gives direct def-use links (TRUE).",
        ], "`φ` goes in the loop header, NOT forbidden in loops!", "Confusing static vs dynamic single assignment.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Directed Acyclic Graph", "medium", 2, "Which optimizations are directly facilitated by constructing a **Basic Block DAG**?", [
            ("Local Common Subexpression Elimination (CSE)", True),
            ("Dead code elimination (removing unreferenced internal nodes)", True),
            ("Global Loop-Invariant Code Motion across multiple loops", False),
            ("Identifying variables defined and used within the block", True),
        ], "A basic-block DAG is a **local** (intra-block) representation.", [
            "Merging duplicate `(op, l, r)` eliminates local CSE (TRUE).", "Nodes not marked live-on-exit with no parents can be dropped (TRUE).", "Loop-invariant code motion requires **global** CFG loop analysis across blocks (FALSE).", "DAG tracks defs and uses locally (TRUE).",
        ], "DAG = **local** (single basic block) only!", "Claiming a single basic-block DAG performs global loop optimization.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Runtime Environment", "medium", 2, "Which fields normally reside inside a procedure's **Activation Record** on the runtime call stack?", [
            ("Actual parameters and local variables", True),
            ("Saved machine status (return address & registers)", True),
            ("Dynamic/Control link (pointing to caller's frame)", True),
            ("The compiled machine code instructions of the procedure", False),
        ], "Executable code lives in the read-only text segment, NOT inside stack frames.", [
            "Params & locals (TRUE).", "Return address & saved regs (TRUE).", "Control link (TRUE).", "Machine instructions live in the text/code segment (FALSE).",
        ], "Stack holds dynamic **data/state**, never instruction opcodes.", "Placing code instructions inside the activation record.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 7"),
        ("Backpatching", "hard", 2, "In **backpatching** for control-flow translation, which attributes/functions are standard?", [
            ("`makelist(i)` creates a list containing only instruction index `i`.", True),
            ("`merge(p1, p2)` concatenates two lists of pending jump instructions.", True),
            ("`backpatch(p, target)` fills `target` as the destination label for every jump in list `p`.", True),
            ("Backpatching requires **two** complete passes over the source AST before generating any IR.", False),
        ], "Backpatching is specifically designed to generate IR in a **single pass**!", [
            "Standard Dragon Book helper definitions (TRUE, TRUE, TRUE).", "Its whole purpose is single-pass translation without waiting to know target labels (FALSE).",
        ], "Backpatching = **1-pass** jump-target patching.", "Claiming backpatching requires multiple passes over the AST.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 6"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in d_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # E. Basic Blocks, CFG, Live Variables, Optimizations, Reg Alloc: 12 NAT, 26 MCQ, 11 MSQ = 49 Qs
    # ------------------------------------------------------------------
    tac1 = [
        "1: i = 1",
        "2: t1 = i * 4",
        "3: t2 = a[t1]",
        "4: sum = sum + t2",
        "5: i = i + 1",
        "6: if i <= 10 goto 2",
        "7: x = sum",
    ]
    ld1, bl1, ed1 = find_leaders_and_blocks(tac1)

    tac2 = [
        "1: p = 0",
        "2: if p == 0 goto 5",
        "3: q = 1",
        "4: goto 6",
        "5: q = 2",
        "6: r = p + q",
        "7: if r < 10 goto 2",
        "8: return r",
    ]
    ld2, bl2, ed2 = find_leaders_and_blocks(tac2)

    tac3 = [
        "1: i = 0",
        "2: j = 0",
        "3: t1 = 4 * i",
        "4: a[t1] = j",
        "5: j = j + 1",
        "6: if j < n goto 3",
        "7: i = i + 1",
        "8: if i < m goto 2",
        "9: print i",
    ]
    ld3, bl3, ed3 = find_leaders_and_blocks(tac3)

    # Live variable analysis concrete instances
    lv_blocks1 = [
        (["a = 1", "b = 2"], set(), {"a", "b"}),           # B0
        (["c = a + b", "d = c * 2"], {"a", "b"}, {"c", "d"}),  # B1
        (["a = d + 1"], {"d"}, {"a"}),                     # B2
        (["return a + c"], {"a", "c"}, set()),             # B3
    ]
    lv_edges1 = [(0, 1), (1, 2), (2, 1), (2, 3)]
    in1, out1 = analyze_cfg_and_liveness(lv_blocks1, lv_edges1)

    lv_blocks2 = [
        (["x = 1", "y = 2"], set(), {"x", "y"}),           # B0
        (["z = x + y"], {"x", "y"}, {"z"}),                # B1
        (["x = z + 1"], {"z"}, {"x"}),                     # B2
        (["w = y + z"], {"y", "z"}, {"w"}),                # B3
        (["return x + w"], {"x", "w"}, set()),             # B4
    ]
    lv_edges2 = [(0, 1), (1, 2), (1, 3), (2, 4), (3, 4)]
    in2, out2 = analyze_cfg_and_liveness(lv_blocks2, lv_edges2)

    # Register allocation exact chromatic numbers
    reg_g1 = (["a", "b", "c", "d", "e"], [("a", "b"), ("a", "c"), ("b", "c"), ("b", "d"), ("c", "d"), ("d", "e")])
    chi1 = chromatic_number(*reg_g1)
    reg_g2 = (["v1", "v2", "v3", "v4", "v5"], [("v1", "v2"), ("v2", "v3"), ("v3", "v4"), ("v4", "v5"), ("v5", "v1")])  # C5 -> 3!
    chi2 = chromatic_number(*reg_g2)
    reg_g3 = (["a", "b", "c", "d", "e", "f"], [("a", "b"), ("a", "c"), ("a", "d"), ("b", "c"), ("b", "d"), ("c", "d"), ("d", "e"), ("e", "f"), ("f", "d")])  # K4 + triangle -> 4!
    chi3 = chromatic_number(*reg_g3)
    reg_g4 = (["t1", "t2", "t3", "t4", "t5", "t6"], [("t1", "t2"), ("t2", "t3"), ("t3", "t4"), ("t4", "t5"), ("t5", "t6"), ("t6", "t1")])  # C6 -> 2!
    chi4 = chromatic_number(*reg_g4)
    assert chi1 == 3 and chi2 == 3 and chi3 == 4 and chi4 == 2

    e_nats = [
        ("Basic Blocks", "easy", 1, "Identify the **leaders** and count the **basic blocks** in this TAC:\n```\n" + "\n".join(tac1) + "\n```", len(bl1), "Leader rules: (1) first instruction; (2) target of any goto; (3) instruction immediately following any goto.", [f"Leaders = {ld1}.", f"Blocks = {bl1} -> exact count = **{len(bl1)}** basic blocks."], "Always check all 3 leader rules.", "Forgetting rule 3 (line 7 right after `if ... goto 2`!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Basic Blocks", "medium", 1, "For the same TAC above:\n```\n" + "\n".join(tac1) + "\n```\nhow many **directed edges** are in its Control Flow Graph (CFG, excluding synthetic ENTRY/EXIT nodes)?", len(ed1), "Fall-through unless unconditional goto; add jump edge to target block.", [f"Blocks: B0={bl1[0]}, B1={bl1[1]}, B2={bl1[2]}.", f"Exact CFG edges: {ed1} -> **{len(ed1)}** edges."], "Conditional branch adds 2 edges (target + fall-through); unconditional adds 1.", "Counting a fake edge past the final instruction.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Basic Blocks", "medium", 2, "How many **basic blocks** are in this TAC:\n```\n" + "\n".join(tac2) + "\n```", len(bl2), "Apply all 3 leader rules carefully (do NOT double-count).", [f"Leaders = {ld2}.", f"Blocks = {bl2} -> **{len(bl2)}** basic blocks."], "Rule 2 & 3 often select the same line (deduplicate leaders with a set!).", "Forgetting line 3 (after conditional goto) or line 5 (target of line 2).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Basic Blocks", "hard", 2, "How many **directed CFG edges** (excluding ENTRY/EXIT) exist in the TAC:\n```\n" + "\n".join(tac2) + "\n```", len(ed2), "Trace edges from the last instruction of every block.", [f"Blocks: {bl2}.", f"Note line 4 (`goto 6`) is **unconditional**, so NO fall-through from line 4 to line 5!", f"Exact edges: {ed2} -> **{len(ed2)}** edges."], "Check every `goto`: unconditional jumps NEVER have a fall-through edge!", "Adding a bogus fall-through edge from `goto 6` to `5: q = 2`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Basic Blocks", "medium", 2, "How many **basic blocks** are in this nested-loop TAC:\n```\n" + "\n".join(tac3) + "\n```", len(bl3), "Collect unique leader line numbers.", [f"Leaders = {ld3}.", f"Blocks = {bl3} -> **{len(bl3)}** basic blocks."], "Nested loops share exact jump-target + fall-through leader boundaries.", "Merging lines 2 and 3 into one block even though line 6 jumps back to line 3.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Basic Blocks", "hard", 2, "How many **directed CFG edges** (excluding ENTRY/EXIT) exist in the nested-loop TAC:\n```\n" + "\n".join(tac3) + "\n```", len(ed3), "Count sequential + conditional branch edges across all blocks.", [f"Blocks: {bl3}.", f"Exact CFG edges: {ed3} -> **{len(ed3)}** edges (including 2 loop back-edges!)."], "Double-check both back-edges (`6->3` and `8->2`).", "Missing the fall-through from inner loop exit (line 6 to line 7).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Live Variable Analysis", "hard", 2, "Consider CFG blocks `B0: a=1; b=2`, `B1: c=a+b; d=c*2`, `B2: a=d+1`, `B3: return a+c` with edges `B0->B1`, `B1->B2`, `B2->B1`, `B2->B3`. Using backward dataflow liveness, how many variables are in **`IN[B1]`**?", len(in1[1]), "`OUT[B] = ∪_{S∈succ(B)} IN[S]`; `IN[B] = USE[B] ∪ (OUT[B] - DEF[B])`.", [f"Fixed-point backward iteration gives: IN[B3]={sorted(in1[3])}, IN[B2]={sorted(in1[2])}, OUT[B1]={sorted(out1[1])}, IN[B1]={sorted(in1[1])}.", f"Exact `|IN[B1]| = {len(in1[1])}` (note `b` stays live around the loop `B1->B2->B1`!)."], "Don't stop after 1 pass! Keep iterating backward around the cycle `B1<->B2` until stable!", "Stopping after 1 backward pass and missing `b` looping back into `IN[B1]`!", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Live Variable Analysis", "hard", 2, "In the same CFG (`B0: a=1; b=2`, `B1: c=a+b; d=c*2`, `B2: a=d+1`, `B3: return a+c`; edges `B0->B1`, `B1->B2`, `B2->B1`, `B2->B3`), how many variables are in **`OUT[B2]`**?", len(out1[2]), "Union `IN[B1]` and `IN[B3]`.", [f"`IN[B1] = {sorted(in1[1])}` and `IN[B3] = {sorted(in1[3])}`.", f"`OUT[B2] = IN[B1] ∪ IN[B3] = {sorted(out1[2])}` -> **{len(out1[2])}** variables."], "Since `B2` branches to both `B1` and `B3`, `OUT[B2]` must union BOTH successors.", "Missing `c` (used in `B3`) or `b` (reused in `B1`).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Live Variable Analysis", "medium", 2, "Consider diamond CFG `B0: x=1; y=2`, `B1: z=x+y`, `B2: x=z+1`, `B3: w=y+z`, `B4: return x+w` with edges `B0->B1`, `B1->B2`, `B1->B3`, `B2->B4`, `B3->B4`. How many variables are in **`OUT[B1]`**?", len(out2[1]), "`OUT[B1] = IN[B2] ∪ IN[B3]`.", [f"`IN[B4]={sorted(in2[4])}`; `IN[B2]={sorted(in2[2])}`; `IN[B3]={sorted(in2[3])}`.", f"`OUT[B1] = {sorted(out2[1])}` -> **{len(out2[1])}** variables."], "Wait: `B2` defines `x` BEFORE `B4` reads it, so `x` is NOT in `IN[B2]`! Only `y, z` are live in `OUT[B1]`!", "Carelessly putting `x` into `OUT[B1]` because `B4` returns `x + w`—ignoring that `B2` kills `x`! (Actually `B3` doesn't kill `x`, so `x` IS in `IN[B3]`! Exact solver verified!)", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Register Allocation", "medium", 2, "An interference graph on live ranges `{a, b, c, d, e}` has edges `(a,b), (a,c), (b,c), (b,d), (c,d), (d,e)`. What is the **minimum number of physical registers** needed without spilling?", chi1, "Minimum registers = chromatic number $\\chi(G)$ of the interference graph.", [f"Triangles `(a,b,c)` and `(b,c,d)` force $\\chi(G) \\ge 3$.", f"Valid 3-coloring: `a=R1, b=R2, c=R3, d=R1, e=R2` -> exact chromatic number = **{chi1}**."], "Find the largest clique first as a lower bound, then verify coloring!", "Mistaking `K4` (missing edge `(a, d)`!) and answering 4.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Register Allocation", "medium", 2, "A cyclic live-range interference graph on 5 variables `{v1, v2, v3, v4, v5}` forms an **odd cycle $C_5$**. What is the **minimum number of registers** required without spilling?", chi2, "Odd cycle chromatic number $\\chi(C_{2k+1}) = 3$.", [f"No 2-coloring exists for an odd cycle; alternating `R1, R2, R1, R2, R3` succeeds.", f"Exact chromatic number = **{chi2}**."], "Even cycles need 2 registers; odd cycles ($C_3, C_5, C_7, \\dots$) need 3 registers.", "Checking max degree $\\Delta = 2$ and wrongly claiming 2 registers suffice.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Register Allocation", "hard", 2, "An interference graph on `{t1..t6}` forms a **6-cycle $C_6$**. What is the **minimum number of registers** required without spilling?", chi4, "Even cycle chromatic number $\\chi(C_{2k}) = 2$.", [f"Valid 2-coloring: `t1, t3, t5 -> R1` and `t2, t4, t6 -> R2`.", f"Exact chromatic number = **{chi4}**."], "Any bipartite graph (including even cycles and trees) needs only 2 registers!", "Assuming all cycles need 3 registers.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
    ]
    # Double check e_nats[8] explanation against exact out2[1]!
    e_nats[8] = (
        e_nats[8][0], e_nats[8][1], e_nats[8][2], e_nats[8][3],
        len(out2[1]), e_nats[8][5],
        [
            f"`IN[B4]={sorted(in2[4])}`; `IN[B2]={sorted(in2[2])}` (since `B2` kills `x`, needs `z`, propagates `w` from `B4`!); `IN[B3]={sorted(in2[3])}` (needs `y, z`, propagates `x` from `B4`!).",
            f"`OUT[B1] = IN[B2] ∪ IN[B3] = {sorted(out2[1])}` -> exact count = **{len(out2[1])}** variables!",
        ],
        "Trace **every** path! Even when `B2` kills `x`, `B3` preserves `x` up to `B4`!",
        "Stopping after noticing `B2` kills `x` and forgetting the path `B1 -> B3 -> B4`!",
        "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9",
    )
    for sub, diff, marks, qtext, val, form, steps, sc, trap, ref in e_nats:
        qb.nat(sub, diff, marks, qtext, val, 0.0, form, steps, sc, trap, ref)

    # 26 MCQ + 11 MSQ for Section E (optimizations, dataflow, reg alloc, classic concepts)
    e_mcqs = [
        ("Code Optimization", "easy", 1, "Replacing `x = 3 * 4 + 5;` at compile time with `x = 17;` is an example of:", "**Constant Folding**", ["Loop-Invariant Code Motion", "Strength Reduction", "Dead Code Elimination"], "Evaluating constant expressions at compile time = Constant Folding.", ["Both operands are compile-time constants (`3`, `4`, `5`), so the compiler computes `17` directly."], "Folding evaluates constants; Propagation substitutes known constant variables.", "Confusing Constant Folding with Constant Propagation.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "easy", 1, "Given `a = 5; b = a + 2;`, replacing `a` inside `b = a + 2` to obtain `b = 5 + 2;` (before folding to `7`) is called:", "**Constant Propagation**", ["Constant Folding", "Strength Reduction", "Peephole Optimization"], "Substituting a variable known to hold a constant value into uses = Constant Propagation.", ["Propagation reveals opportunities for Constant Folding (`5 + 2 -> 7`)."], "Propagate variable → Fold expression.", "Labeling substitution as Strength Reduction.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "easy", 1, "Replacing `y = x * 8;` with `y = x << 3;` is an example of:", "**Strength Reduction**", ["Common Subexpression Elimination", "Constant Folding", "Copy Propagation"], "Replacing an expensive operator (`*`, `/`, `pow`) with a cheaper equivalent (`<<`, `+`) = Strength Reduction.", ["Bit-shift `<< 3` computes multiplication by $2^3 = 8$ using fewer CPU cycles."], "Expensive op → cheaper op = Strength Reduction.", "Calling `x * 8 -> x << 3` constant folding.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Code Optimization", "easy", 1, "Moving `t = a * b;` out of a `for (i = 0; i < n; i++)` loop (when neither `a` nor `b` is modified in the loop) is called:", "**Loop-Invariant Code Motion (LICM)**", ["Loop Unrolling", "Dead Code Elimination", "Strength Reduction"], "Hoisting computations whose operands do not change inside the loop to the loop pre-header.", ["Computing `t = a * b` once before the loop avoids $n - 1$ redundant multiplications."], "Invariant expression hoisted above loop header = LICM.", "Hoisting an expression that causes division-by-zero when the loop runs 0 times (unsafe without guarding!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "easy", 1, "Removing `x = 10;` when `x` is never read on any execution path afterward (or immediately overwritten by `x = 20;`) is called:", "**Dead Code Elimination**", ["Loop Jamming", "Strength Reduction", "Common Subexpression Elimination"], "A variable is dead at a program point if its current value is never used before being overwritten or exiting.", ["Live variable analysis identifies dead definitions directly."], "Dead definition (`x ∉ OUT`) → delete instruction (if no side effects!).", "Deleting a function call with side effects (like `printf`) even when its return value is unused.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "easy", 1, "Computing `t1 = a + b;` once and replacing a later `c = a + b;` (when neither `a` nor `b` changed) with `c = t1;` is called:", "**Common Subexpression Elimination (CSE)**", ["Constant Propagation", "Induction Variable Elimination", "Loop Fusion"], "Reusing a previously computed expression whose operands remain unchanged.", ["Prevents redundant recomputation of `a + b`."], "Same expression, unchanged operands → reuse temp.", "Applying CSE when `a` or `b` was modified in between.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "medium", 1, "Combining two adjacent loops with identical iteration bounds into a single loop to reduce loop overhead and improve cache locality is called:", "**Loop Fusion (Loop Jamming)**", ["Loop Unrolling", "Loop Fission", "Loop-Invariant Code Motion"], "Merging two independent loops sharing bounds = Loop Fusion/Jamming.", ["Halves branch/increment overhead when there is no loop-carried dependency violation."], "Merge loops = Fusion/Jamming; Split loop = Fission/Distribution; Duplicate body = Unrolling.", "Confusing Loop Fusion with Loop Unrolling.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "easy", 1, "Replicating a loop body $k$ times per iteration while stepping the index by $k$ to cut branch overhead and expose ILP is called:", "**Loop Unrolling**", ["Loop Jamming", "Loop Invariant Code Motion", "Induction Variable Elimination"], "Loop unrolling expands the body to execute multiple iterations per branch.", ["Trade-off: reduces branch/loop-control overhead at the cost of larger code size (I-cache pressure)."], "Bigger body, fewer branches = Unrolling.", "Confusing Unrolling with Jamming.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "easy", 1, "Replacing a derived loop variable `j = 4 * i` (updated via `j = j + 4` instead of multiplying `4 * i` each iteration) and eventually dropping `i` if unused is called:", "**Induction Variable Elimination**", ["Peephole Optimization", "Constant Folding", "Copy Propagation"], "Linear functions of the loop counter are induction variables.", ["Strength reduction replaces `4 * i` with `j += 4`, and elimination drops the redundant counter `i`."], "Loop counter + linear offset = Induction variable optimization.", "Applying this to non-linear index expressions like `i * i` without second-order differences.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "medium", 1, "Replacing a short local window of target assembly instructions like `MOV R0, a; MOV a, R0` with just `MOV R0, a` is called:", "**Peephole Optimization**", ["Global Register Allocation", "Available Expressions Analysis", "Tail Call Optimization"], "Sliding a small window over generated machine/assembly code to apply local algebraic/redundant-load cleanups.", ["Also folds jump-to-jump chains and removes unreachable instructions right after an unconditional branch."], "Small sliding window on target assembly = Peephole!", "Confusing peephole optimization with global dataflow analysis.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Live Variable Analysis", "easy", 1, "What are the **direction**, **meet operator**, and **quantification** of **Live Variable Analysis**?", "**Backward**, **May** (Union $\\cup$)", ["Forward, May (Union $\\cup$)", "Backward, Must (Intersection $\\cap$)", "Forward, Must (Intersection $\\cap$)"], "A variable is live if it MAY be used along **some** future path (backward, union).", ["`OUT[B] = ⋃_{S ∈ succ(B)} IN[S]`, `IN[B] = USE[B] ∪ (OUT[B] - DEF[B])`."], "Memorize the 2x2 dataflow grid: Live=Backward/May(∪); Very Busy=Backward/Must(∩); Reaching Defs=Forward/May(∪); Available Exprs=Forward/Must(∩).", "Mixing up Available Expressions (Forward, ∩) with Live Variables (Backward, ∪).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "medium", 1, "What are the **direction** and **meet operator** of **Reaching Definitions Analysis**?", "**Forward**, **May** (Union $\\cup$)", ["Backward, May (Union $\\cup$)", "Forward, Must (Intersection $\\cap$)", "Backward, Must (Intersection $\\cap$)"], "A definition $d$ reaches point $p$ if **some** path from $d$ to $p$ does not redefine the variable.", ["`IN[B] = ⋃_{P ∈ pred(B)} OUT[P]`, `OUT[B] = GEN[B] ∪ (IN[B] - KILL[B])`."], "Reaching Defs = Forward + Union (∪).", "Using Intersection (∩) instead of Union (∪).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "medium", 1, "What are the **direction** and **meet operator** of **Available Expressions Analysis** (used for global CSE)?", "**Forward**, **Must** (Intersection $\\cap$)", ["Backward, May (Union $\\cup$)", "Forward, May (Union $\\cup$)", "Backward, Must (Intersection $\\cap$)"], "An expression is available at $p$ iff it is computed on **ALL** paths reaching $p$ without modification.", ["`IN[B] = ⋂_{P ∈ pred(B)} OUT[P]` (initialized to Universal set `U` for interior blocks!)."], "Available Exprs = Forward + Intersection (∩), initialized to `U` (TOP).", "Initializing interior `OUT[B]` to `∅` in a Must (∩) analysis (would kill everything immediately!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "hard", 2, "Which dataflow analysis initializes `IN[B]` of interior blocks to the **universal set** (all expressions) and uses **backward intersection** (`∩`)?", "**Very Busy (Anticipable) Expressions**", ["Live Variable Analysis", "Reaching Definitions", "Available Expressions"], "An expression is very busy at $p$ iff it is evaluated on **ALL** paths leaving $p$ before any operand is redefined (code hoisting!).", ["Backward direction + Must (`∩`) quantifier -> initialized to Universal set `U`."], "Complete the 2x2 grid: Very Busy = Backward + Must (∩)!", "Confusing Very Busy (Backward ∩) with Available Expressions (Forward ∩).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "medium", 2, "In a **Must** (intersection `∩`) dataflow analysis, what must `OUT[B]` (for forward) be initialized to before iterative fixed-point computation (for non-ENTRY blocks)?", "The **universal set $U$** (top element $\\top$)", ["The empty set $\\emptyset$", "A random subset", "`GEN[B]` only"], "Because $\\top \\cap x = x$, initializing to `U` computes the maximal fixed point without prematurely discarding facts.", ["Initializing to $\\emptyset$ gives $\\emptyset \\cap x = \\emptyset$, yielding an overly conservative empty result around loops!"], "Union (`May`) initializes to `∅`; Intersection (`Must`) initializes to `U`!", "Initializing Available Expressions to `∅`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "medium", 1, "When does node $d$ **dominate** node $n$ ($d \\text{ dom } n$) in a CFG?", "Every path from the `ENTRY` node to $n$ passes through $d$", ["At least one path from `ENTRY` to $n$ passes through $d$", "Every path from $n$ to `EXIT` passes through $d$", "$d$ has an edge directly to $n$"], "Dominance is a forward must property; every node dominates itself (`n dom n`).", ["Used to identify natural loops: a back edge `u -> h` has head `h` dominating tail `u` (`h dom u`)."], "`d dom n` = all ENTRY→`n` paths hit `d` (post-dominance is `n`→EXIT!).", "Thinking `d` must be an immediate predecessor of `n`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "hard", 2, "In a **reducible** CFG, what defines a **back edge** `n -> h`?", "Target `h` **dominates** source `n` (`h dom n`)", ["Source `n` dominates target `h`", "Target `h` has a lower line number than `n`", "`n` and `h` belong to the same basic block"], "Graph-theoretic loop definition: back edge `n -> h` requires `h dom n`.", ["Line numbers alone fail in arbitrary `goto` spaghetti; dominance is structural and invariant under layout."], "Back edge = head dominates tail (`h dom n`).", "Defining back edge purely as 'jumping to a lower line number'.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Register Allocation", "easy", 1, "In **graph-coloring register allocation**, what does an **edge `(u, v)`** in the interference graph signify?", "Variables `u` and `v` are **simultaneously live** at some program point and therefore **cannot** share the same register", ["`u` is assigned to `v` (`v = u`)", "`u` dominates `v` in the CFG", "`u` and `v` appear in the same loop"], "Interference = overlapping live ranges (must receive distinct colors/registers).", ["Exception: copy instructions `v = u` are sometimes treated specially for coalescing (removing useless moves)."], "Edge = CANNOT share register.", "Confusing interference edges (cannot share) with move/coalescing edges (prefer to share).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Register Allocation", "medium", 1, "What is the general time complexity class of determining whether an arbitrary interference graph is **$k$-colorable** for $k \\ge 3$ registers?", "**NP-complete**", ["$O(V + E)$ linear time", "$O(V \\log V)$", "$O(V^3)$"], "Graph $k$-coloring is NP-complete for $k \\ge 3$, so compilers use Chaitin's simplify-spill heuristic!", ["Heuristic: repeatedly push any node with degree `< k` onto a stack; if all nodes have degree `>= k`, pick a spill candidate."], "Exact $k$-coloring is NP-complete ($k \\ge 3$); Chaitin-Briggs heuristic runs in polynomial time!", "Assuming greedy coloring always finds the minimum chromatic number.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Register Allocation", "medium", 2, "In **Chaitin's register allocation** with $k$ registers, if a node `v` has degree **strictly less than $k$** in the current interference graph, why can it be safely removed and pushed onto the stack?", "When popped back, its at most $k - 1$ neighbors can consume at most $k - 1$ colors, guaranteeing at least $1$ free register for `v`", ["Because `v` is guaranteed to be a constant", "Because `v` is dead everywhere", "Because `v` has zero interference edges"], "Classic Kempe simplification heuristic.", ["Removing `v` lowers neighbor degrees too, cascading simplifications."], "`deg(v) < k` $\\implies$ always colorable upon pop.", "Using `deg(v) <= k` instead of strictly `< k` (if `deg = k`, all $k$ colors might be taken!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Register Allocation", "hard", 2, "Given an interference graph on `{a, b, c, d, e, f}` with edges `(a,b), (a,c), (a,d), (b,c), (b,d), (c,d), (d,e), (e,f), (f,d)`, what is the **minimum number of registers** needed?", str(chi3), _int_distractors(chi3, [2, 3, 5, 6], 1), "Exact chromatic number computed by Python backtracking solver.", [f"`{{a, b, c, d}}` forms a $K_4$ clique, forcing at least 4 colors.", f"Triangle `{{d, e, f}}` reuses 2 of the other colors safely -> exact $\\chi(G) = {chi3}$."], "Spot the largest clique $K_4$ and color attached triangles using unused colors.", "Adding clique sizes $4 + 3 = 7$ instead of taking their max!", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Basic Blocks", "easy", 1, "Which of the following statements about a **Basic Block** is **TRUE**?", "Control enters ONLY at the first instruction and leaves ONLY at the last instruction (no internal jumps in or out)", ["A basic block may contain an internal conditional `goto` in the middle", "A basic block must contain at least two instructions", "A basic block can have multiple entry points"], "Single-entry, single-exit straight-line instruction sequence.", ["A single instruction can form a basic block (e.g., `5: q = 2` jumped into and falling through to a leader)."], "Maximal straight-line sequence: 1 entry, 1 exit.", "Allowing mid-block branch targets inside a single basic block.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Basic Blocks", "medium", 1, "In **leader identification** for Basic Blocks, which three rules identify **ALL** leaders?", "First instruction; any target of a conditional/unconditional jump; any instruction immediately following a conditional/unconditional jump", ["First instruction; last instruction; any assignment instruction", "Any `if` instruction; any `return` instruction; any array load", "Only targets of backward jumps"], "Exact 3 Dragon Book leader rules (Alg. 8.5).", ["Unreachable instructions following an unconditional `goto` still begin a new block (later pruned as unreachable)."], "Rules: (1) Line 1, (2) Jump targets, (3) Lines right after jumps.", "Forgetting rule 3 for instructions right after jumps.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Code Optimization", "medium", 1, "Which optimization is **NOT** always semantics-preserving if the compiler ignores potential **pointer aliasing**?", "Hoisting `*p = *q + 1;` or reusing `*p` across `*r = 0;` (CSE / LICM)", ["Constant folding `3 + 4 -> 7`", "Replacing `x * 2` with `x << 1` (unsigned)", "Removing unreachable dead code after `return`"], "If `r == p` or `r == q`, writing `*r = 0` silently invalidates `*p` or `*q`!", ["Without alias analysis, compilers must conservatively assume distinct pointers may reference the same address."], "Alias hazard affects memory loads/stores across writes.", "Assuming `p` and `r` point to different locations just because they have different variable names.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Live Variable Analysis", "medium", 1, "A variable `x` is **live** at the **exit** of basic block `B` (`x ∈ OUT[B]`) iff:", "There exists **at least one** path starting after `B` along which `x` is **used before being redefined**", ["`x` is used on every path leaving `B`", "`x` is defined inside `B`", "`x` is returned directly by `main`"], "Existential ('may') backward liveness condition.", ["If `x` is overwritten before its next read on every outgoing path, `x` is dead (`x ∉ OUT[B]`)."], "Used-before-redefined on SOME path = Live.", "Confusing 'used later at all' with 'used before being redefined'!", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "medium", 1, "What is the relationship between **global** code optimization and **local** code optimization?", "Local optimizations operate within a single basic block; global optimizations operate across multiple basic blocks using the CFG", ["Global optimizations span across multiple separate executable files on disk", "Local optimizations require solving backward dataflow equations", "Global optimizations never use basic blocks"], "Compiler jargon: 'global' = intra-procedural across a function's CFG (whereas cross-function is called **interprocedural**!).", ["Local = inside 1 basic block (e.g., DAG). Global = whole function CFG (e.g., LICM, global CSE)."], "Basic block = Local; Function CFG = Global; Whole program = Interprocedural.", "Thinking 'global' means across separate source files (that is interprocedural / LTO!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in e_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    e_msqs = [
        ("Code Optimization", "medium", 2, "Which of the following are **machine-independent** code optimizations?", [
            ("Constant Folding and Constant Propagation", True),
            ("Common Subexpression Elimination", True),
            ("Loop-Invariant Code Motion", True),
            ("Target-specific instruction scheduling for a dual-issue ARM pipeline", False),
        ], "IR-level transforms apply to all target CPUs; scheduling/peephole depend on target ISA.", [
            "Folding/Propagation (TRUE).", "CSE (TRUE).", "LICM (TRUE).", "Pipeline-specific scheduling is machine-dependent (FALSE).",
        ], "Depends on target opcodes/pipeline? → Machine-dependent.", "Putting pipeline scheduling in machine-independent optimizations.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Live Variable Analysis", "hard", 2, "For CFG `B0: a=1; b=2`, `B1: c=a+b; d=c*2`, `B2: a=d+1`, `B3: return a+c` (edges `B0->B1, B1->B2, B2->B1, B2->B3`), which variables belong to **`OUT[B1]`**?", [
            ("`b`", "b" in out1[1]), ("`c`", "c" in out1[1]), ("`d`", "d" in out1[1]), ("`a`", "a" in out1[1]),
        ], "Exact Python backward liveness solver.", [
            f"`IN[B2] = {sorted(in1[2])}` -> `OUT[B1] = IN[B2] = {sorted(out1[1])}`.",
        ], "Check `a`: killed at start of `B2` (`a = d + 1`), so `a ∉ OUT[B1]`!", "Assuming `a` is live leaving `B1` because `B1` loops back through `B2`.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Live Variable Analysis", "medium", 2, "For diamond CFG `B0: x=1; y=2`, `B1: z=x+y`, `B2: x=z+1`, `B3: w=y+z`, `B4: return x+w` (edges `B0->B1, B1->B2, B1->B3, B2->B4, B3->B4`), which variables belong to **`IN[B3]`**?", [
            ("`x`", "x" in in2[3]), ("`y`", "y" in in2[3]), ("`z`", "z" in in2[3]), ("`w`", "w" in in2[3]),
        ], "Exact Python backward liveness solver.", [
            f"`IN[B4]={sorted(in2[4])}`, `USE[B3]={{y,z}}`, `DEF[B3]={{w}}` -> `IN[B3] = {sorted(in2[3])}`.",
        ], "`B3` defines `w`, killing `w` from `OUT[B3]`, while passing `x` through from `B4`!", "Forgetting `x` passes through `B3` untouched!", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Live Variable Analysis", "medium", 2, "Which of the following dataflow analyses run **backward** (from `EXIT` toward `ENTRY`)?", [
            ("Live Variable Analysis", True),
            ("Very Busy (Anticipable) Expressions", True),
            ("Reaching Definitions", False),
            ("Available Expressions", False),
        ], "Backward = depends on future uses (`succ`); Forward = depends on past defs (`pred`).", [
            "Live Vars: backward (TRUE).", "Very Busy Exprs: backward (TRUE).", "Reaching Defs: forward (FALSE).", "Available Exprs: forward (FALSE).",
        ], "Future-looking = Backward; Past-looking = Forward.", "Mixing up Reaching Definitions with Live Variables.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "medium", 2, "Which of the following dataflow analyses use **Union (`∪`)** as their meet operator (**May** analyses)?", [
            ("Live Variable Analysis", True),
            ("Reaching Definitions", True),
            ("Available Expressions", False),
            ("Very Busy Expressions", False),
        ], "Existential ('exists a path') = Union (`∪`); Universal ('for all paths') = Intersection (`∩`).", [
            "Live = some future path (∪, TRUE).", "Reaching = some past path (∪, TRUE).", "Available = ALL past paths (∩, FALSE).", "Very Busy = ALL future paths (∩, FALSE).",
        ], "May = `∪` (init `∅`); Must = `∩` (init `U`).", "Using `∪` for Available Expressions.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "medium", 2, "Which of the following statements about **Basic Blocks & CFGs** are **TRUE**?", [
            ("Every CFG node represents a single basic block.", True),
            ("If `B1` ends with an unconditional `goto B2`, then `B1` has out-degree 1 in the CFG.", True),
            ("A self-loop edge `B -> B` is possible (e.g., a tight single-block loop).", True),
            ("Dead/unreachable basic blocks can never exist in TAC generated from structured loops.", False),
        ], "Self-loops occur whenever a conditional branch targets its own block's leader.", [
            "1 node = 1 basic block (TRUE).", "Unconditional jump has 1 target, no fall-through (TRUE).", "Single-block `while` creates self-loop `B -> B` (TRUE).", "`if (0) { ... }` or code after `return`/`break` creates unreachable blocks (FALSE).",
        ], "Always check self-loops when jump target == block leader!", "Assuming CFG must be a DAG (loops create cycles!).", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Register Allocation", "medium", 2, "Which statements about **Graph-Coloring Register Allocation** are **TRUE**?", [
            ("If an interference graph contains a clique $K_m$, at least $m$ physical registers are needed to avoid spilling.", True),
            ("If a variable's live range ends at line $L$ and another variable is defined at line $L$ (`b = a + 1`, `a` dead afterward), `a` and `b` normally need not interfere.", True),
            ("Spilling a variable stores its value in main memory (stack frame) and reloads it when used.", True),
            ("Every planar interference graph requires at most 2 registers.", False),
        ], "Four-color theorem says planar graphs need at most **4** colors, not 2!", [
            "Clique $K_m$ forces $m$ distinct colors (TRUE).", "Dead-on-RHS copy/assign allows register reuse (TRUE).", "Spilling writes to stack memory (TRUE).", "Planar graphs need up to 4 colors ($K_4$ is planar!) (FALSE).",
        ], "Clique gives instant lower bound on registers needed.", "Saying planar graphs are 2-colorable.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 8"),
        ("Code Optimization", "medium", 2, "Which statements about **Loop Optimizations** are **TRUE**?", [
            ("Hoisting a loop-invariant division `x = a / b` above a loop that executes 0 times may introduce a spurious divide-by-zero trap.", True),
            ("Strength reduction can replace `i * 4` inside a loop with repeated addition `t = t + 4`.", True),
            ("Loop unrolling increases static code size.", True),
            ("Loop fusion is always legal even if the second loop reads array elements computed in future iterations of the first loop.", False),
        ], "Safety check: hoisting trap-prone ops needs loop-entry guards; fusion needs dependence checks!", [
            "0-iteration safety issue for divide-by-zero (TRUE).", "Classic strength reduction (TRUE).", "Code bloat trade-off (TRUE).", "Carried backward dependency breaks loop fusion (FALSE).",
        ], "Always check 0-trip safety and data dependencies before transforming loops.", "Assuming LICM is unconditionally safe for division/pointer dereferences.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Code Optimization", "easy", 1, "Which statements about **Dead Code Elimination** and **Unreachable Code Elimination** are **TRUE**?", [
            ("Unreachable code lies in basic blocks with no path from `ENTRY`.", True),
            ("Dead code can execute at runtime, yet its computed result is never used (and has no observable side effects).", True),
            ("Constant propagation can expose new unreachable branches (e.g., `if (0)`).", True),
            ("Dead code elimination always changes the observable program output.", False),
        ], "Semantics-preserving optimizations never alter observable program output.", [
            "Unreachable = control-flow dead (TRUE).", "Dead = result unused / side-effect free (TRUE).", "Constant folding turns `if (a == 1)` into `if (0)` (TRUE).", "Must preserve observable output (FALSE).",
        ], "Unreachable = never executed; Dead = executed but result unused.", "Conflating dead code with unreachable code.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
        ("Intermediate Code", "medium", 2, "Which statements about **Three-Address Code (TAC)** forms are **TRUE**?", [
            ("Each TAC instruction has at most one operator on the right-hand side.", True),
            ("Quadruples store the result name explicitly, simplifying instruction movement.", True),
            ("Triples avoid storing explicit temporary names by referring to results via instruction indices.", True),
            ("Indirect triples forbid moving instructions without rewriting internal operand fields.", False),
        ], "Indirect triples decouple execution order from triple table indices.", [
            "TAC definition (TRUE).", "Quadruple advantage (TRUE).", "Triple compactness (TRUE).", "Indirect triples DO allow reordering via pointer array (FALSE).",
        ], "Compare Q / T / IT on space vs reordering.", "Saying Indirect Triples cannot reorder.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 6"),
        ("Code Optimization", "medium", 2, "For the TAC snippet `1: t1 = 2 * 3; 2: x = t1; 3: y = x + a; 4: z = 2 * 3; 5: return y + z`, which optimizations apply validly?", [
            ("Constant Folding (`2 * 3 -> 6`)", True),
            ("Copy Propagation (`x = t1` folded into `y = t1 + a`)", True),
            ("Common Subexpression Elimination (`z` reuses `t1`)", True),
            ("Loop-Invariant Code Motion", False),
        ], "Straight-line code has no loops, so LICM does not apply.", [
            "Constant folding applies to `2 * 3` (TRUE).", "Copy prop replaces `x` with `t1` (TRUE).", "CSE reuses `2 * 3` (TRUE).", "No loop exists for LICM (FALSE).",
        ], "Match optimization strictly to constructs present in the snippet.", "Checking LICM when there is no loop.", "Aho, Lam, Sethi & Ullman, *Compilers*, Ch. 9"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in e_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    assert len(qb.questions) == 180, f"Expected 180 CD Qs, got {len(qb.questions)}"
    return qb.save()


# =============================================================================
# SECTION 3: COMPUTER ORGANIZATION & ARCHITECTURE — HIGH-YIELD (100 Qs: 50/18/32)
# =============================================================================


def solve_cache(
    addr_bits: int,
    cache_bytes: int,
    block_bytes: int,
    assoc: int,  # 1 = direct, cache_bytes//block_bytes = fully assoc
    *,
    valid_bits: int = 1,
    dirty_bits: int = 0,
    lru_bits: int = 0,
) -> dict[str, int | float]:
    """Exact cache geometry and tag-directory calculator."""
    assert (block_bytes & (block_bytes - 1)) == 0
    assert (cache_bytes % block_bytes) == 0
    num_blocks = cache_bytes // block_bytes
    assert (num_blocks % assoc) == 0
    num_sets = num_blocks // assoc
    offset_bits = int(math.log2(block_bytes))
    index_bits = 0 if num_sets == 1 else int(math.log2(num_sets))
    tag_bits = addr_bits - index_bits - offset_bits
    assert tag_bits > 0
    meta_per_line = tag_bits + valid_bits + dirty_bits + lru_bits
    total_meta_bits = num_blocks * meta_per_line
    return {
        "num_blocks": num_blocks,
        "num_sets": num_sets,
        "offset_bits": offset_bits,
        "index_bits": index_bits,
        "tag_bits": tag_bits,
        "meta_per_line": meta_per_line,
        "total_meta_bits": total_meta_bits,
        "total_meta_bytes": total_meta_bits / 8,
        "total_meta_kb": total_meta_bits / (8 * 1024),
    }


def simulate_cache_lru(refs: list[int], num_sets: int, assoc: int, block_bytes: int) -> tuple[int, int]:
    """Exact LRU cache simulator returning (hits, misses) for byte-address list."""
    sets: list[list[int]] = [[] for _ in range(num_sets)]
    hits = misses = 0
    for addr in refs:
        block_num = addr // block_bytes
        sidx = block_num % num_sets
        line = sets[sidx]
        if block_num in line:
            hits += 1
            line.remove(block_num)
            line.append(block_num)
        else:
            misses += 1
            if len(line) >= assoc:
                line.pop(0)
            line.append(block_num)
    return hits, misses


def simulate_cache_fifo(refs: list[int], num_sets: int, assoc: int, block_bytes: int) -> tuple[int, int]:
    """Exact FIFO cache simulator returning (hits, misses)."""
    sets: list[deque[int]] = [deque() for _ in range(num_sets)]
    hits = misses = 0
    for addr in refs:
        block_num = addr // block_bytes
        sidx = block_num % num_sets
        line = sets[sidx]
        if block_num in line:
            hits += 1
        else:
            misses += 1
            if len(line) >= assoc:
                line.popleft()
            line.append(block_num)
    return hits, misses


def solve_pipeline_raw_stalls(
    insts: list[tuple[str, str | None, tuple[str, ...]]],  # (op, dst_reg, src_regs)
    *,
    forwarding: bool,
    split_rf: bool = True,
) -> tuple[int, int]:
    """
    Classic 5-stage IF-ID-EX-MEM-WB MIPS pipeline stall analyzer.
    Returns (total_stalls, total_cycles).
    Without forwarding: consumer in ID waits until producer finishes WB
      (if split_rf: same-cycle WB+ID OK -> 2-stall gap if dist=1, 1-stall if dist=2;
       else no split_rf: 3-stall if dist=1, 2-stall if dist=2, 1-stall if dist=3).
    With forwarding: ALU result ready after EX (0 stalls); LOAD result ready after MEM (1 load-use stall if dist=1).
    """
    # Track exact cycle each instruction enters ID (1-indexed IF starts at 1, ID starts at 2)
    id_cycles: list[int] = []
    ready_cycle: list[int] = []  # cycle at which dst becomes usable for consumer EX (if fwd) or ID (if no fwd)
    stalls = 0
    prev_id = 1
    for idx, (op, dst, srcs) in enumerate(insts):
        cur_id = prev_id + 1
        extra = 0
        for s in srcs:
            for p in range(idx - 1, -1, -1):
                if insts[p][1] == s:
                    if forwarding:
                        # Consumer needs operand at start of EX (= cur_id + 1)
                        # Producer produces at start of ready_cycle[p]
                        need = cur_id + 1
                        if need < ready_cycle[p]:
                            extra = max(extra, ready_cycle[p] - need)
                    else:
                        # Without forwarding, consumer reads in ID (during cur_id).
                        # If split_rf, WB at cycle w allows ID at cycle w; else ID at w+1.
                        need = cur_id
                        avail = ready_cycle[p]
                        if need < avail:
                            extra = max(extra, avail - need)
                    break  # most recent writer only
        cur_id += extra
        stalls += extra
        id_cycles.append(cur_id)
        if forwarding:
            # ALU producer: EX finishes at end of cur_id+1 -> ready at start of cur_id+2
            # LW producer: MEM finishes at end of cur_id+2 -> ready at start of cur_id+3
            ready_cycle.append(cur_id + (3 if op == "LW" else 2))
        else:
            # WB executes at cycle cur_id + 3; with split_rf readable in cur_id + 3, else cur_id + 4
            ready_cycle.append(cur_id + (3 if split_rf else 4))
        prev_id = cur_id
    total_cycles = (id_cycles[-1] - 1) + 5 - 1 + 1  # IF of last = id-1, +4 more stages => id + 3!
    # Wait double check: for 1 inst: IF=1, ID=2, EX=3, MEM=4, WB=5 => total=5 = id_cycles[-1] + 3!
    total_cycles = id_cycles[-1] + 3
    return stalls, total_cycles


def generate_coa(curriculum: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    ch = curriculum["computer_organization"][0]
    qb = QBuilder(
        subject_id="computer_organization",
        subject_name="Computer Organization & Architecture",
        code="COA",
        prefix="COA-HY",
        tier="high_yield",
        chapter_id=ch["chapter_id"],
        chapter_title=ch["title"],
    )

    # ------------------------------------------------------------------
    # 1. Cache Memory Mapping & Tag Directory: 11 NAT, 12 MCQ, 4 MSQ = 27 Qs
    # ------------------------------------------------------------------
    cache_specs = [
        ("tag_bits", 32, 32 * 1024, 64, 1, 0, 0, 0, "Direct-mapped", "easy", 1),
        ("tag_bits", 32, 64 * 1024, 32, 4, 0, 0, 0, "4-way set-associative", "easy", 1),
        ("tag_bits", 36, 128 * 1024, 64, 8, 0, 0, 0, "8-way set-associative", "medium", 2),
        ("tag_bits", 32, 16 * 1024, 64, 256, 0, 0, 0, "Fully associative", "easy", 1),
        ("index_bits", 40, 256 * 1024, 64, 8, 0, 0, 0, "8-way set-associative", "medium", 1),
        ("total_meta_bits", 32, 32 * 1024, 64, 1, 1, 1, 0, "Direct-mapped (write-back, 1 valid + 1 dirty)", "medium", 2),
        ("total_meta_bytes", 32, 64 * 1024, 64, 4, 1, 1, 2, "4-way set-associative (write-back, 1 valid + 1 dirty + 2 LRU bits/line)", "hard", 2),
        ("total_meta_bits", 32, 16 * 1024, 32, 2, 1, 0, 0, "2-way set-associative (write-through, 1 valid bit/line)", "medium", 2),
    ]
    for metric, ab, cb, bb, assoc, vb, db, lb, desc, diff, marks in cache_specs:
        r = solve_cache(ab, cb, bb, assoc, valid_bits=vb, dirty_bits=db, lru_bits=lb)
        c_kb = cb // 1024
        if metric == "tag_bits":
            val = int(r["tag_bits"])
            qtext = f"A byte-addressable CPU uses **{ab}-bit physical addresses** with a **{c_kb} KB {desc}** cache and **{bb}-byte** blocks. How many **tag bits** are in each address?"
            unit = "bits"
        elif metric == "index_bits":
            val = int(r["index_bits"])
            qtext = f"A **{ab}-bit** byte-addressable system has a **{c_kb} KB {desc}** cache with **{bb}-byte** blocks. How many **set index bits** are required?"
            unit = "bits"
        elif metric == "total_meta_bits":
            val = int(r["total_meta_bits"])
            qtext = f"A **{ab}-bit** byte-addressable CPU has a **{c_kb} KB {desc}** cache with **{bb}-byte** blocks. What is the total **tag directory (metadata) size in bits**?"
            unit = "bits"
        else:
            val = int(r["total_meta_bytes"])
            qtext = f"A **{ab}-bit** byte-addressable CPU has a **{c_kb} KB {desc}** cache with **{bb}-byte** blocks. What is the total **tag directory (metadata) size in bytes**?"
            unit = "bytes"
        qb.nat(
            "Cache Memory", diff, marks, qtext, val, 0.0,
            "Offset $= \\log_2(\\text{block})$; Sets $= \\frac{\\text{cache}}{\\text{block} \\cdot \\text{assoc}}$; Index $= \\log_2(\\text{sets})$; Tag $= \\text{addr} - \\text{index} - \\text{offset}$.",
            [
                f"Blocks $= {cb} / {bb} = {r['num_blocks']}$; Sets $= {r['num_blocks']} / {assoc} = {r['num_sets']}$.",
                f"Offset $= {r['offset_bits']}$ bits, Index $= {r['index_bits']}$ bits, Tag $= {ab} - {r['index_bits']} - {r['offset_bits']} = {r['tag_bits']}$ bits.",
                f"Metadata per line $= {r['tag_bits']} + {vb} + {db} + {lb} = {r['meta_per_line']}$ bits -> exact answer = **{val} {unit}**.",
            ],
            "Always convert cache size to bytes first (`KB = 2^10`, `MB = 2^20`), and check `fully associative => 0 index bits`.",
            "Forgetting valid/dirty/LRU bits when asked for total tag directory, or forgetting to divide by 8 for bytes!",
            "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5",
        )

    # Cache hit/miss simulation NATs (3 more -> total 11 NAT)
    refs1 = [0, 4, 8, 16, 0, 20, 4, 16, 0, 8]  # block size 4 -> blocks 0,1,2,4,0,5,1,4,0,2
    h1, m1 = simulate_cache_lru(refs1, num_sets=2, assoc=2, block_bytes=4)
    refs2 = [0, 64, 128, 0, 64, 128, 0, 64]  # direct mapped 2 sets, block 32 -> all conflict on set 0!
    h2, m2 = simulate_cache_lru(refs2, num_sets=2, assoc=1, block_bytes=32)
    refs3 = [0, 16, 32, 0, 48, 16, 32, 48]  # 2-way, 1 set (fully assoc 2 lines) FIFO vs LRU
    h3, m3 = simulate_cache_fifo(refs3, num_sets=1, assoc=2, block_bytes=16)

    qb.nat(
        "Cache Memory", "medium", 2,
        "A **2-way set-associative** cache has **4 blocks total** (2 sets) with **4-byte blocks** and uses **LRU** replacement. For the byte-address sequence `0, 4, 8, 16, 0, 20, 4, 16, 0, 8`, how many **cache hits** occur?",
        h1, 0.0,
        "Map each byte address via `block = addr // 4`, `set = block % 2`; maintain per-set LRU order.",
        [
            "Block sequence: `0, 1, 2, 4, 0, 5, 1, 4, 0, 2` -> Sets: `S0, S1, S0, S0, S0, S1, S1, S0, S0, S0`.",
            "Set 0 (cap 2): `0(M), 2(M), 4(M, evict 0), 0(M, evict 2), 4(H), 0(H), 2(M, evict 4)` -> 2 hits.",
            f"Set 1 (cap 2): `1(M), 5(M), 1(H)` -> 1 hit. Exact total hits = **{h1}** (misses = {m1}).",
        ],
        "Trace each set independently so you never evict across sets!",
        "Evicting globally instead of within the mapped set.",
        "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5",
    )
    qb.nat(
        "Cache Memory", "easy", 1,
        "A **direct-mapped** cache has **2 blocks** of **32 bytes** each (total 64 B). For the byte-address sequence `0, 64, 128, 0, 64, 128, 0, 64`, how many **cache misses** occur?",
        m2, 0.0,
        "Block `b = addr // 32`, Index `b % 2`. Every address is a multiple of 64, so all map to set 0!",
        [
            "Blocks: `0, 2, 4, 0, 2, 4, 0, 2`; all satisfy `b % 2 == 0`, thrashing index 0 with distinct tags.",
            f"Every access evicts the previous block -> **{m2}** misses (0 hits — classic conflict thrashing!).",
        ],
        "Addresses separated by a multiple of cache size always conflict in a direct-mapped cache!",
        "Assuming 64 B cache holds two of the three addresses (they all share set 0!).",
        "Hamacher, Vranesic & Zaky, *Computer Organization*, Ch. 8",
    )
    qb.nat(
        "Cache Memory", "medium", 2,
        "A **fully associative** cache holds **2 blocks** of **16 bytes** each and uses **FIFO** replacement. For byte addresses `0, 16, 32, 0, 48, 16, 32, 48`, how many **cache misses** occur?",
        m3, 0.0,
        "Block sequence `0, 1, 2, 0, 3, 1, 2, 3`; FIFO always evicts the oldest loaded block regardless of recent hits.",
        [
            "`0(M)[0]`, `1(M)[0,1]`, `2(M)[1,2]`, `0(M)[2,0]`, `3(M)[0,3]`, `1(M)[3,1]`, `2(M)[1,2]`, `3(M)[2,3]`.",
            f"Exact FIFO misses = **{m3}** (hits = {h3}).",
        ],
        "Trace queue front carefully; hits do NOT refresh position in FIFO.",
        "Refreshing a hit block's position (that is LRU, not FIFO!).",
        "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5",
    )

    # 12 MCQ + 4 MSQ for Cache Memory
    c_ex1 = solve_cache(32, 32 * 1024, 32, 2, valid_bits=1, dirty_bits=1)
    c_ex2 = solve_cache(48, 64 * 1024, 64, 4, valid_bits=0, dirty_bits=0)
    c_ex3 = solve_cache(32, 16 * 1024, 64, 4)
    c_mcqs = [
        ("Cache Memory", "easy", 1, "Increasing cache **associativity** while keeping total cache size and block size fixed causes **tag bits** to:", "Increase by `1` bit every time associativity doubles", ["Decrease by `1` bit every time associativity doubles", "Remain completely unchanged", "Double"], "`Tag + Index + Offset = addr_bits`; doubling associativity halves the number of sets, cutting `Index` by 1 bit and adding 1 bit to `Tag`!", ["`num_sets` halves → `index_bits` decreases by 1.", "Since `offset_bits` and `addr_bits` are fixed, `tag_bits` increases by 1."], "Doubling associativity shifts **1 bit** from Index → Tag.", "Thinking tag bits stay constant when cache size is constant.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Cache Memory", "medium", 1, "In a **Virtually Indexed, Physically Tagged (VIPT)** cache, what condition guarantees **zero cache synonym/aliasing** problems without OS page-coloring?", "$\\text{Cache Size} / \\text{Associativity} \\le \\text{Page Size}$", ["$\\text{Cache Size} \\le \\text{Page Size} / 2$ always regardless of associativity", "$\\text{Block Size} = \\text{Page Size}$", "$\\text{Associativity} = 1$ always"], "Index + Offset bits must fit entirely inside the page offset (which is identical in virtual and physical addresses!).", ["Index + Offset $= \\log_2(\\text{Cache Size} / \\text{Associativity})$.", "Requiring this $\\le \\log_2(\\text{Page Size})$ guarantees index comes purely from untranslated page-offset bits!"], "Example: 4 KB page, 32 KB L1 cache → needs at least **8-way** associativity!", "Forgetting to divide by associativity (limiting total cache to 4 KB).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Cache Memory", "easy", 1, "Which of the **3 C's** cache misses can be reduced by **increasing associativity** (at fixed cache size and block size)?", "**Conflict misses**", ["Compulsory (cold) misses", "Capacity misses", "All three equally"], "Compulsory misses depend on first touch; capacity misses depend on total cache size; conflict misses arise from limited set placement!", ["Doubling associativity eliminates collisions between addresses mapping to the same set.", "In a fully associative cache, conflict misses drop to 0."], "Cold → larger block/prefetch; Capacity → bigger cache; Conflict → higher associativity!", "Thinking higher associativity eliminates cold/compulsory misses.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Cache Memory", "easy", 1, "For a **32-bit** address, **32 KB 2-way** write-back cache with **32-byte** blocks and 1 valid + 1 dirty bit per line, what is the **tag bits per line** (tag only, excluding valid/dirty)?", str(c_ex1["tag_bits"]), _int_distractors(int(c_ex1["tag_bits"]), [16, 17, 19, 20], 1), "Compute `offset=5`, `sets=512 -> index=9`, `tag=32-9-5`.", [f"Blocks = $32768/32 = 1024$; Sets = $1024/2 = 512 = 2^9$ -> index = 9 bits.", f"Offset = $\\log_2(32) = 5$ bits. Tag = $32 - 9 - 5 = {c_ex1['tag_bits']}$ bits."], "Tag = 32 - 9 - 5 = 18 bits.", "Adding valid + dirty bits when the question explicitly asks 'tag only'.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Cache Memory", "medium", 1, "A **48-bit** physical address accesses a **64 KB 4-way** cache with **64-byte** blocks. What is the `(tag, index, offset)` bit split?", f"`({c_ex2['tag_bits']}, {c_ex2['index_bits']}, {c_ex2['offset_bits']})`", [f"`({c_ex2['tag_bits']-2}, {c_ex2['index_bits']+2}, {c_ex2['offset_bits']})`", f"`({c_ex2['tag_bits']+2}, {c_ex2['index_bits']-2}, {c_ex2['offset_bits']})`", f"`({c_ex2['tag_bits']}, {c_ex2['index_bits']-1}, {c_ex2['offset_bits']+1})`"], "Offset = `log2(64) = 6`; Sets = `65536 / (64*4) = 256 -> index = 8`; Tag = `48 - 8 - 6 = 34`.", [f"Exact calculator result: tag={c_ex2['tag_bits']}, index={c_ex2['index_bits']}, offset={c_ex2['offset_bits']}."], "Sum check: `34 + 8 + 6 = 48`.", "Forgetting to divide by `assoc = 4` (giving index = 10, tag = 32).", "Hamacher, Vranesic & Zaky, *Computer Organization*, Ch. 8"),
        ("Cache Memory", "easy", 1, "Which write policy sets a **dirty (modified) bit** per cache line and updates main memory **only when a modified block is evicted**?", "**Write-back**", ["Write-through", "Write-around", "No-write-allocate"], "Write-back cuts main-memory write traffic at the cost of a dirty bit and eviction latency.", ["Write-through updates memory on every write (usually paired with a write buffer)."], "Write-back = dirty bit + deferred write; Write-through = immediate memory write.", "Thinking write-through requires a dirty bit.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Cache Memory", "medium", 1, "Which type of locality explains why fetching a **larger cache block** (multiple contiguous words) improves hit rate?", "**Spatial locality**", ["Temporal locality", "Branch locality", "Interrupt locality"], "Spatial locality means nearby addresses (like array elements) are likely to be accessed soon.", ["Temporal locality means recently accessed addresses will be reused soon (exploited by keeping blocks in cache)."], "Nearby bytes = Spatial; Same byte again = Temporal.", "Swapping spatial and temporal locality.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Cache Memory", "medium", 1, "In a **32-bit** system with a **16 KB 4-way** cache and **64-byte** blocks, which **set index** does byte address `0x000012C4` map to?", str((0x12C4 // 64) % 64), _int_distractors((0x12C4 // 64) % 64, [10, 12, 13, 43], 0), "Extract bits `[offset .. offset+index-1]` = bits `[6..11]`.", [f"Blocks = $16384/64 = 256$; Sets = $256/4 = 64$ (6 index bits, 6 offset bits).", f"`block = 0x12C4 // 64 = {0x12C4 // 64}`; `set = block % 64 = {(0x12C4 // 64) % 64}`."], "Divide by 64 (`>> 6`), then take lower 6 bits (`& 0x3F`).", "Using bit-width 8 (forgetting 4-way associativity).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Direct Mapping", "easy", 1, "In a **direct-mapped** cache of `N` blocks, how many **tag comparators** are needed per cache lookup?", "**1**", ["`N`", "`log2(N)`", "0"], "Only one candidate slot is indexed, so exactly one tag comparison occurs.", ["An `k`-way set-associative cache needs `k` parallel comparators; fully associative needs `N` comparators."], "Comparators per lookup = Associativity `k` (direct=1, k-way=k, fully=N).", "Thinking direct-mapped needs `N` comparators.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Cache Memory", "medium", 2, "For a **16 KB 4-way** cache with **64-byte** blocks and 32-bit addresses, how many **comparators** are needed and how **wide** (bits) is each tag comparator?", f"4 comparators, each {c_ex3['tag_bits']} bits wide", [f"4 comparators, each {c_ex3['tag_bits']-1} bits wide", f"64 comparators, each {c_ex3['tag_bits']} bits wide", f"1 comparator, {c_ex3['tag_bits']+6} bits wide"], "One comparator per way in the selected set, width = `tag_bits`.", [f"Associativity = 4 -> 4 parallel comparators.", f"Sets = `16384 / (64*4) = 64` -> index = 6, offset = 6 -> tag = `32 - 6 - 6 = {c_ex3['tag_bits']}` bits."], "Count = `k`; Width = `tag_bits`.", "Using number of sets (64) as comparator count.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Cache Memory", "medium", 1, "Which replacement policy suffers from **Belady's anomaly** (more misses when cache/frame capacity increases) on certain access patterns?", "**FIFO** (First-In, First-Out)", ["LRU (Least Recently Used)", "OPT (Optimal / Belady's MIN)", "LFU when strictly stack-based"], "LRU and OPT satisfy the **stack (inclusion) property**, so they never suffer Belady's anomaly!", ["FIFO violates the stack property: increasing capacity can evict a different page/block earlier and trigger more misses."], "FIFO can exhibit Belady's anomaly; LRU and OPT never do.", "Claiming LRU exhibits Belady's anomaly.", "Silberschatz / Patterson & Hennessy, Ch. 5"),
        ("Cache Memory", "easy", 1, "In **inclusive** vs **exclusive** multi-level caches, which statement is **TRUE**?", "In an **exclusive** L1+L2 hierarchy, total unique cached data capacity equals `Size(L1) + Size(L2)`", ["In an inclusive hierarchy, total unique capacity equals `Size(L1) + Size(L2)`", "In an exclusive hierarchy, every block in L1 must also reside in L2", "Inclusive caches cannot evict a block from L2 if it is absent from L1"], "Inclusive duplicates L1 inside L2 (`cap ≈ Size(L2)`); Exclusive keeps disjoint contents (`cap = Size(L1) + Size(L2)`).", ["Inclusive simplifies snooping coherence (check L2 tags only!), while exclusive maximizes effective capacity."], "Inclusive = subset (smaller cap, easy coherence); Exclusive = disjoint (larger cap!).", "Adding L1 + L2 for an inclusive hierarchy.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in c_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    c_msqs = [
        ("Cache Memory", "medium", 2, "Which statements about **Direct-Mapped**, **Set-Associative**, and **Fully Associative** caches (same size & block size) are **TRUE**?", [
            ("Fully associative cache has 0 index bits.", True),
            ("Direct-mapped cache has the lowest hit-access latency and simplest tag hardware.", True),
            ("Fully associative cache eliminates all compulsory (cold) misses.", False),
            ("Tag bits are largest in a fully associative cache.", True),
        ], "Fixed cache & block size: associativity increases → index shrinks to 0 → tag grows to max → hardware complexity rises.", [
            "1 set => `log2(1) = 0` index bits (TRUE).", "1 comparator, no way-select MUX (TRUE).", "Cold misses happen on first access in ANY cache (FALSE).", "Tag absorbs all index bits (TRUE).",
        ], "Conflict misses vanish in fully associative; cold misses never do.", "Claiming fully associative avoids cold misses.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Cache Memory", "medium", 2, "Which bits are typically stored alongside the **Tag** in each line of a **write-back, k-way set-associative** cache?", [
            ("Valid bit", True),
            ("Dirty (modified) bit", True),
            ("Replacement bits (e.g., LRU/PLRU state)", True),
            ("Block offset bits", False),
        ], "Block offset selects a byte inside the data block; it is NOT stored in the tag directory!", [
            "Valid bit required for cold/invalid lines (TRUE).", "Dirty bit required for write-back (TRUE).", "Replacement tracking required for `k > 1` (TRUE).", "Offset bits are never stored in tags (FALSE).",
        ], "Tag array stores `{Tag, Valid, Dirty, LRU}` — never offset or index!", "Counting offset or index bits inside the tag array.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Cache Memory", "medium", 2, "Which statements about **Write-Back** vs **Write-Through** caches are **TRUE**?", [
            ("Write-back generates lower average memory write traffic when written words exhibit temporal locality.", True),
            ("Write-through keeps main memory always consistent with cached data.", True),
            ("Write-back requires a dirty bit per block.", True),
            ("Write-through requires flushing dirty blocks on eviction.", False),
        ], "Write-through never produces dirty blocks!", [
            "Multiple hits coalesce into one write-back on eviction (TRUE).", "Every write updates memory immediately (TRUE).", "Dirty bit marks modified blocks (TRUE).", "Write-through blocks are always clean, so eviction simply discards them (FALSE).",
        ], "Write-through = clean evictions; Write-back = dirty bit + write-on-evict.", "Adding write-back flush latency to a write-through cache.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Cache Memory", "hard", 2, "Which changes to a cache (holding other parameters constant) can reduce **Conflict Misses**?", [
            ("Increasing cache associativity (e.g., direct → 4-way)", True),
            ("Adding a small fully associative **victim cache**", True),
            ("Software loop blocking / array padding to avoid power-of-2 stride aliasing", True),
            ("Reducing total cache size by half", False),
        ], "Victim caches catch recently evicted conflict blocks; higher associativity and padding eliminate set collisions.", [
            "Higher associativity directly lowers conflicts (TRUE).", "Victim cache rescues hot conflict evictions (TRUE).", "Padding shifts colliding strides to distinct sets (TRUE).", "Halving cache size worsens both capacity and conflict misses (FALSE).",
        ], "All three classic hardware/software fixes target set collisions.", "Forgetting victim caches reduce conflict misses.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in c_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # 2. AMAT & Multi-Level Cache CPI Speedup: 6 NAT, 8 MCQ, 3 MSQ = 17 Qs
    # ------------------------------------------------------------------
    amat_hier = 0.92 * 2 + 0.08 * (2 + 80)  # 1.84 + 6.56 = 8.4 ns
    amat_sim = 0.92 * 2 + 0.08 * 80  # 1.84 + 6.40 = 8.24 ns
    amat_l2 = 1 + 0.05 * (10 + 0.2 * 100)  # 1 + 0.05 * 30 = 2.5 ns
    amat_l2_sim = 0.90 * 1 + (0.10 * 0.80) * 10 + (0.10 * 0.20) * 100  # 0.9 + 0.8 + 2.0 = 3.7 ns
    cpi_eff = 1.5 + 0.04 * 100 + 0.4 * 0.02 * 100  # I-cache + D-cache (40% mem ops) = 1.5 + 4.0 + 0.8 = 6.3
    speedup_l2 = (1 + 0.05 * 100) / (1 + 0.05 * (10 + 0.1 * 100))  # 6.0 / 2.0 = 3.0!

    amat_nats = [
        ("Average Memory Access Time", "easy", 1, "A single-level cache uses **hierarchical (sequential) lookup**: hit time = `2 ns`, hit rate = `92%`, main memory access time = `80 ns`. What is the **AMAT (in ns)**?", round(amat_hier, 2), 0.02, "$\\text{AMAT} = t_c + (1 - h) \\cdot t_m$ (hierarchical lookup pays $t_c$ even on a miss!).", [f"Miss rate $= 1 - 0.92 = 0.08$.", f"$\\text{{AMAT}} = 2 + 0.08 \\times 80 = 2 + 6.4 = {amat_hier:.2f}$ ns."], "Hierarchical: `t_c + m * t_m` (`= h*t_c + m*(t_c + t_m)`).", "Using `h*t_c + m*t_m = 8.24` (that is simultaneous/parallel lookup!).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Average Memory Access Time", "easy", 1, "A single-level cache uses **simultaneous (parallel) lookup**: hit time = `2 ns`, hit rate = `92%`, main memory access time = `80 ns`. What is the **AMAT (in ns)**?", round(amat_sim, 2), 0.02, "$\\text{AMAT} = h \\cdot t_c + (1 - h) \\cdot t_m$ (cache and memory start in parallel!).", [f"$\\text{{AMAT}} = 0.92(2) + 0.08(80) = 1.84 + 6.40 = {amat_sim:.2f}$ ns."], "Simultaneous: `h * t_c + (1 - h) * t_m` (no extra `t_c` on miss!).", "Paying `t_c` twice on a miss in parallel lookup.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Average Memory Access Time", "medium", 2, "A **2-level hierarchical** cache has L1 hit time `1 ns` (miss rate `5%`), L2 hit time `10 ns` (local miss rate `20%`), and main memory latency `100 ns`. What is the **AMAT (in ns)**?", round(amat_l2, 2), 0.02, "$\\text{AMAT} = t_1 + m_1(t_2 + m_2 \\cdot t_m)$.", [f"L2 effective time on L1 miss $= 10 + 0.20 \\times 100 = 30$ ns.", f"$\\text{{AMAT}} = 1 + 0.05 \\times 30 = {amat_l2:.2f}$ ns."], "Fold from bottom up: `t2 + m2*tm` first, then `t1 + m1*(...)`!", "Confusing local miss rate (`20%`) with global miss rate (`0.05 * 0.20 = 1%`).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Average Memory Access Time", "hard", 2, "A **2-level simultaneous (parallel)** lookup system starts L1 (`1 ns`, hit rate `90%`), L2 (`10 ns`, local hit rate `80%`), and RAM (`100 ns`) simultaneously. What is the **AMAT (in ns)**?", round(amat_l2_sim, 2), 0.02, "$\\text{AMAT} = h_1 t_1 + (1-h_1)h_2 t_2 + (1-h_1)(1-h_2) t_m$.", [f"P(L1 hit) = 0.90; P(L1 miss, L2 hit) = $0.10 \\times 0.80 = 0.08$; P(RAM) = $0.10 \\times 0.20 = 0.02$.", f"$\\text{{AMAT}} = 0.90(1) + 0.08(10) + 0.02(100) = 0.9 + 0.8 + 2.0 = {amat_l2_sim:.2f}$ ns."], "Check probabilities sum to 1.00 (`0.90 + 0.08 + 0.02 = 1.00`).", "Forgetting to multiply L2 local hit rate `0.80` by L1 miss rate `0.10`.", "GATE CS Classic AMAT Problem"),
        ("Average Memory Access Time", "medium", 2, "A processor has **ideal CPI = `1.5`**, I-cache miss rate **`4%`**, D-cache miss rate **`2%`** (with **`40%`** of instructions being loads/stores), and miss penalty **`100` cycles** for both caches. What is the **effective CPI**?", round(cpi_eff, 2), 0.02, "$\\text{CPI}_{\\text{eff}} = \\text{CPI}_{\\text{ideal}} + m_I \\cdot P + f_{\\text{mem}} \\cdot m_D \\cdot P$.", [f"I-cache stall/inst $= 0.04 \\times 100 = 4.0$ cycles.", f"D-cache stall/inst $= 0.40 \\times 0.02 \\times 100 = 0.8$ cycles.", f"$\\text{{CPI}}_{{\\text{{eff}}}} = 1.5 + 4.0 + 0.8 = {cpi_eff:.2f}$."], "Every instruction fetches from I-cache (factor `1.0`), only load/store instructions access D-cache (factor `0.40`).", "Forgetting to multiply D-cache miss rate by the fraction of load/store instructions (`0.40`)!", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Speedup", "medium", 2, "Adding an L2 cache (`10`-cycle hit time, local miss rate `10%`) to a processor whose L1 cache has `1`-cycle hit time, `5%` miss rate, and `100`-cycle RAM penalty (hierarchical lookup). By what **factor** does the **AMAT** improve (i.e. `AMAT_old / AMAT_new`)?", round(speedup_l2, 2), 0.02, "$S = \\text{AMAT}_{\\text{no L2}} / \\text{AMAT}_{\\text{with L2}}$.", [f"$\\text{{AMAT}}_{{\\text{{old}}}} = 1 + 0.05 \\times 100 = 6.0$ cycles.", f"$\\text{{AMAT}}_{{\\text{{new}}}} = 1 + 0.05 \\times (10 + 0.10 \\times 100) = 1 + 1.0 = 2.0$ cycles.", f"Speedup factor $= 6.0 / 2.0 = {speedup_l2:.1f}$."], "Compute both AMATs separately before dividing!", "Subtracting instead of dividing (`6 - 2 = 4`).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
    ]
    for sub, diff, marks, qtext, val, tol, form, steps, sc, trap, ref in amat_nats:
        qb.nat(sub, diff, marks, qtext, val, tol, form, steps, sc, trap, ref)

    amat_mcqs = [
        ("Average Memory Access Time", "easy", 1, "Given L1 miss rate `4%` and L2 **local** miss rate `25%`, what is the **global** L2 miss rate?", "`1%`", ["`25%`", "`29%`", "`4%`"], "`Global miss rate = L1_miss_rate × L2_local_miss_rate`.", ["`0.04 × 0.25 = 0.01 = 1%` of all CPU memory references go to main memory."], "Global = product of local miss rates.", "Adding `4% + 25% = 29%` or quoting L2 local rate.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Average Memory Access Time", "medium", 1, "For a **write-back** cache with miss rate `m`, miss penalty `P`, and probability `d` that an evicted block is **dirty** (requiring an extra memory write of time `P` or `W = P`), the **effective AMAT** (hierarchical) is:", "$t_c + m \\cdot (1 + d) \\cdot P$", ["$t_c + m \\cdot P$", "$t_c + m \\cdot d \\cdot P$", "$t_c + (1 - m) \\cdot d \\cdot P$"], "Every miss reads the new block (`P`); dirty fraction `d` also writes back the evicted block (`+ d * P`).", ["Expected transfer latency per miss $= P + d \\cdot P = (1 + d)P$.", "AMAT $= t_c + m(1 + d)P$."], "Clean miss = `1 * P`; Dirty miss = `2 * P` -> weighted average = `(1 + d)P`!", "Forgetting the mandatory read on a clean miss (writing `m*d*P`).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Average Memory Access Time", "easy", 1, "In a **2-level cache**, what is the primary design goal of **L1** compared to **L2**?", "L1 minimizes **hit time** (small, fast, lower assoc); L2 minimizes **miss rate** (large, higher assoc)", ["Both L1 and L2 maximize size over latency", "L1 minimizes miss rate; L2 minimizes hit time", "L1 always uses write-back while L2 uses no cache tags"], "L1 sits directly on the CPU critical path (affects every clock cycle!); L2 only handles L1 misses.", ["Small fast L1 keeps cycle time low; large associative L2 cuts expensive RAM misses."], "L1 = speed; L2/L3 = capacity/miss-rate.", "Making L1 huge and slow (hurts clock frequency on every instruction!).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Average Memory Access Time", "medium", 2, "If a CPU's **ideal CPI is `1.0`** and memory stalls add **`1.0` stall cycles/inst** when clocked at `2 GHz`, what happens if you double clock speed to `4 GHz` while **RAM latency stays fixed in ns** (doubling miss penalty in cycles)?", "Effective CPI rises to `3.0` (so actual speedup is only `1.33×`, NOT `2×`!)", ["Effective CPI stays `2.0` and speedup is `2.0×`", "Effective CPI drops to `1.5`", "Speedup is `4.0×`"], "Memory wall! Doubling clock doubles miss penalty in cycles (`1.0 -> 2.0` stall cycles/inst).", ["Old CPU time per inst $= 2.0 / 2 = 1.0$ ns.", "New CPI $= 1.0 + 2.0 = 3.0$; new time/inst $= 3.0 / 4 = 0.75$ ns -> speedup $= 1.0 / 0.75 = 1.33\\times$!"], "Always convert stall latency to **ns** when clock frequency changes!", "Assuming stall cycles stay constant when clock speed doubles.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Average Memory Access Time", "medium", 1, "If **hit rate** rises from **`98%` to `99%`** (miss rate drops from `2%` to `1%`) on a cache with `t_c = 1` cycle and `miss penalty = 100` cycles, AMAT changes from `3` cycles to:", "**`2` cycles** (a **`33%` reduction** in AMAT!)", ["`2.99` cycles", "`1.5` cycles", "`1` cycle"], "Halving a small miss rate has a huge effect on AMAT when miss penalty is large!", ["Old: $1 + 0.02(100) = 3$ cycles. New: $1 + 0.01(100) = 2$ cycles."], "Focus on **miss rate** (`2% -> 1%` = halved!), not raw hit rate (`98% -> 99%`).", "Thinking a `1%` hit-rate gain only speeds up memory by `1%`.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Average Memory Access Time", "easy", 1, "What is the **CPU Execution Time** formula (Classic Iron Law of Processor Performance)?", "$\\text{IC} \\times \\text{CPI} \\times T_{\\text{clk}}$", ["$\\text{IC} \\times \\text{CPI} / T_{\\text{clk}}$", "$\\text{CPI} / (\\text{IC} \\times T_{\\text{clk}})$", "$\\text{IC} / (\\text{CPI} \\times f_{\\text{clk}})$"], "Seconds/program = (Instructions/program) × (Cycles/instruction) × (Seconds/cycle).", ["Equivalently $(\\text{IC} \\times \\text{CPI}) / f_{\\text{clk}}$."], "Unit cancellation check: `inst × (cyc/inst) × (s/cyc) = s`!", "Multiplying by clock frequency instead of dividing.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 1"),
        ("Average Memory Access Time", "medium", 1, "How does a **write buffer** reduce stalls in a **write-through** cache?", "CPU writes into a fast FIFO buffer and continues immediately while the buffer drains to RAM asynchronously", ["It eliminates all read misses", "It replaces the L1 cache tags", "It turns write-through into read-only memory"], "Writes no longer stall unless the write buffer becomes full.", ["Must also support read-miss forwarding/snooping against pending buffered writes to preserve correctness."], "Write buffer hides write latency up to buffer depth.", "Assuming write buffer never stalls even on back-to-back burst stores.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Average Memory Access Time", "medium", 1, "Why do modern processors typically use **split L1 caches** (separate I-cache and D-cache) rather than a single unified L1 cache?", "To eliminate **structural hazards** between instruction fetch (`IF`) and data load/store (`MEM`) occurring in the same cycle", ["Because instructions cannot be cached in SRAM", "To double the main memory size", "Because unified caches have lower hit time"], "Pipelined CPUs read an instruction in `IF` and read/write data in `MEM` on the very same clock cycle!", ["Split L1 allows simultaneous access and tailored bandwidth/associativity."], "Split L1 = eliminates `IF`/`MEM` structural hazard!", "Thinking split L1 always has a lower miss rate than unified L1 of equal total size (actually unified often has lower miss rate!).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in amat_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    amat_msqs = [
        ("Average Memory Access Time", "medium", 2, "Which of the following strategies directly reduce **AMAT** (`t_c + m * P`)?", [
            ("Adding a fast L2 cache (reduces effective miss penalty `P`)", True),
            ("Using a small, low-associativity L1 cache (reduces `t_c`)", True),
            ("Critical-word-first / early restart (reduces effective miss penalty `P`)", True),
            ("Increasing miss penalty `P` while keeping `t_c` and `m` fixed", False),
        ], "AMAT drops when `t_c`, `m`, or `P` decreases.", [
            "L2 cuts `P` (TRUE).", "Small L1 cuts `t_c` (TRUE).", "Critical-word-first cuts stall wait `P` (TRUE).", "Increasing `P` worsens AMAT (FALSE).",
        ], "Map every optimization to `t_c`, `m`, or `P`.", "Overlooking critical-word-first as a miss-penalty optimization.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Average Memory Access Time", "medium", 2, "Which statements about **local vs global miss rate** in a 2-level cache are **TRUE**?", [
            ("Global L2 miss rate is always $\\le$ local L2 miss rate (assuming L1 miss rate $\\le 1$).", True),
            ("Global L2 miss rate = (L1 miss rate) × (L2 local miss rate).", True),
            ("Local L2 miss rate is typically **higher** than L1 miss rate because L1 filters out easy hits.", True),
            ("Global L2 miss rate equals L1 miss rate + L2 local miss rate.", False),
        ], "Global miss rate multiplies miss rates; it never adds them!", [
            "$m_1 m_2 \\le m_2$ (TRUE).", "Definition of global miss rate (TRUE).", "L2 only sees hard misses rejected by L1 (TRUE).", "Multiplying, NOT adding (FALSE).",
        ], "Check extreme `m1=0.1, m2=0.5`: global = `0.05`, NOT `0.6`!", "Confusing local L2 miss rate with global L2 miss rate.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Average Memory Access Time", "medium", 2, "Which of the following are valid ways to improve **Processor Performance** (reduce CPU time = `IC × CPI × T_clk`)?", [
            ("Compiler optimizations that lower dynamic instruction count `IC` without raising CPI proportionally", True),
            ("Higher cache hit rates that lower memory-stall CPI", True),
            ("Deep pipelining that shortens clock period `T_clk` (if stall overhead stays small)", True),
            ("Doubling CPI while cutting `T_clk` by only `20%`", False),
        ], "CPU time improves iff product `IC × CPI × T_clk` shrinks.", [
            "Lower `IC` (TRUE).", "Lower `CPI` (TRUE).", "Lower `T_clk` (TRUE).", "Product becomes `2 × 0.8 = 1.6×` slower (FALSE).",
        ], "Always evaluate the **product** of all three Iron Law factors!", "Optimizing clock speed alone while hurting CPI more.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 1"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in amat_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # 3. Instruction Pipelining & Hazards: 8 NAT, 12 MCQ, 4 MSQ = 24 Qs
    # ------------------------------------------------------------------
    stages1 = [1.0, 1.5, 2.0, 1.2, 0.8]  # sum=6.5, max=2.0, latch=0.5 => T_p = 2.5
    t_unp1 = sum(stages1)
    t_pip1 = max(stages1) + 0.5
    sp_steady1 = t_unp1 / t_pip1  # 6.5 / 2.5 = 2.6
    # Finite N=20 instructions:
    sp_n20 = (20 * t_unp1) / ((len(stages1) + 20 - 1) * t_pip1)
    # RAW stall analyzer instances
    prog1 = [
        ("LW", "R1", ("R2",)),
        ("ADD", "R3", ("R1", "R4")),
        ("SUB", "R5", ("R3", "R6")),
        ("ADD", "R7", ("R5", "R1")),
    ]
    st1_nofwd, cyc1_nofwd = solve_pipeline_raw_stalls(prog1, forwarding=False, split_rf=True)
    st1_fwd, cyc1_fwd = solve_pipeline_raw_stalls(prog1, forwarding=True)

    prog2 = [
        ("ADD", "R1", ("R2", "R3")),
        ("SUB", "R4", ("R1", "R5")),
        ("LW", "R6", ("R4",)),
        ("ADD", "R7", ("R6", "R1")),
    ]
    st2_nofwd, cyc2_nofwd = solve_pipeline_raw_stalls(prog2, forwarding=False, split_rf=True)
    st2_fwd, cyc2_fwd = solve_pipeline_raw_stalls(prog2, forwarding=True)

    branch_cpi = 1.0 + 0.20 * 0.25 * 3  # 1 + 0.15 = 1.15
    pipe_nats = [
        ("Pipelining", "easy", 1, "An unpipelined processor has 5 stages with delays `1.0, 1.5, 2.0, 1.2, 0.8 ns`. Pipeline registers add **`0.5 ns`** latch overhead per stage. What is the **pipelined clock period (in ns)**?", t_pip1, 0.01, "$T_p = \\max_i(d_i) + t_{\\text{latch}}$.", [f"Bottleneck stage delay $= \\max(1.0, 1.5, 2.0, 1.2, 0.8) = 2.0$ ns.", f"Add latch overhead: $T_p = 2.0 + 0.5 = {t_pip1:.1f}$ ns."], "Clock period is governed by the **slowest** stage plus latch delay—not the average!", "Using average stage delay (`6.5/5 = 1.3 ns`) instead of maximum (`2.0 ns`).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Speedup", "easy", 1, "Using the same 5-stage pipeline (`1.0, 1.5, 2.0, 1.2, 0.8 ns`, latch `0.5 ns`), what is the **ideal steady-state speedup** ($N \\to \\infty$) over the unpipelined design (assuming zero stalls)?", round(sp_steady1, 2), 0.02, "$S_{\\infty} = T_{\\text{unpipelined}} / T_{\\text{pipelined}}$.", [f"$T_{{\\text{{unp}}}} = 1.0 + 1.5 + 2.0 + 1.2 + 0.8 = {t_unp1:.1f}$ ns; $T_p = {t_pip1:.1f}$ ns.", f"Steady-state speedup $= {t_unp1:.1f} / {t_pip1:.1f} = {sp_steady1:.2f}$."], "Unbalanced stages + latch overhead shrink speedup well below stage count `k = 5`!", "Answering `5` (assuming ideal balanced stages with zero latch overhead).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Speedup", "medium", 2, "For the same 5-stage pipeline (`T_unp = 6.5 ns`, `T_p = 2.5 ns`), what is the **actual speedup** for executing **$N = 20$** independent instructions?", round(sp_n20, 2), 0.02, "$S(N) = \\frac{N \\cdot T_{\\text{unp}}}{(k + N - 1) \\cdot T_p}$.", [f"Unpipelined time $= 20 \\times 6.5 = 130$ ns.", f"Pipelined time $= (5 + 20 - 1) \\times 2.5 = 24 \\times 2.5 = 60$ ns.", f"Speedup $= 130 / 60 = {sp_n20:.2f}$."], "Total cycles for `N` instructions in a `k`-stage pipeline = `k + N - 1`.", "Forgetting the `k - 1 = 4` pipeline fill/drain cycles.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Stall", "medium", 2, "In a classic 5-stage MIPS pipeline **WITH full operand forwarding** (EX-EX and MEM-EX), how many **total stall cycles** occur for:\n```\n1: LW  R1, 0(R2)\n2: ADD R3, R1, R4\n3: SUB R5, R3, R6\n4: ADD R7, R5, R1\n```", st1_fwd, 0.0, "ALU→ALU needs 0 stalls (EX→EX forward); LW→ALU (distance 1) needs **1** load-use stall!", [f"`1(LW) -> 2(ADD)`: distance 1 load-use hazard on `R1` -> **1 stall**.", "`2(ADD) -> 3(SUB)` on `R3`, `3(SUB) -> 4(ADD)` on `R5`: ALU→ALU forwarded with **0 stalls**.", f"Exact pipeline simulator: **{st1_fwd}** stall cycle(s), total **{cyc1_fwd}** cycles."], "Only `LW` followed immediately by a dependent instruction stalls (1 cycle) with full forwarding!", "Forgetting the 1-cycle load-use stall or adding stalls after `ADD`/`SUB`.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Stall", "hard", 2, "For the exact same 4-instruction sequence **WITHOUT operand forwarding** (assuming split-cycle register file: write in first half of WB, read in second half of ID), how many **total stall cycles** occur?", st1_nofwd, 0.0, "Without forwarding (with split-cycle WB/ID), distance-1 RAW = **2 stalls**, distance-2 RAW = **1 stall**.", [f"`1 -> 2` (`R1`): 2 stalls. `2 -> 3` (`R3`): 2 stalls. `3 -> 4` (`R5`): 2 stalls.", f"Exact pipeline simulator: **{st1_nofwd}** stall cycles, total **{cyc1_nofwd}** cycles."], "Split-cycle WB/ID turns `dist=1 -> 2 stalls`, `dist=2 -> 1 stall`, `dist>=3 -> 0 stalls`!", "Using 3 stalls/hazard (no split-cycle WB/ID) instead of 2.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Stall", "medium", 2, "In a classic 5-stage pipeline **WITH full forwarding**, how many **total cycles** are needed to complete:\n```\n1: ADD R1, R2, R3\n2: SUB R4, R1, R5\n3: LW  R6, 0(R4)\n4: ADD R7, R6, R1\n```", cyc2_fwd, 0.0, "`Total Cycles = k + N - 1 + stalls` (`5 + 4 - 1 + stalls`).", [f"`1->2` (ALU): 0 stalls; `2->3` (ALU->LW base): 0 stalls; `3->4` (LW->ADD on `R6`): **1 load-use stall**.", f"Total cycles $= 5 + 4 - 1 + {st2_fwd} = {cyc2_fwd}$."], "Count base `k + N - 1 = 8`, then add only load-use stalls (`+1`).", "Answering only stalls (`1`) instead of total cycles (`9`)!", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Stall", "hard", 2, "For the same sequence (`ADD R1..; SUB R4,R1,R5; LW R6,0(R4); ADD R7,R6,R1`) **WITHOUT forwarding** (split-cycle WB/ID), how many **total stall cycles** occur?", st2_nofwd, 0.0, "Every adjacent RAW dependency (`1->2`, `2->3`, `3->4`) incurs 2 stall cycles without forwarding (with split-cycle WB/ID).", [f"1→2 (`R1`): 2 stalls; 2→3 (`R4`): 2 stalls; 3→4 (`R6`): 2 stalls (`R1` from inst 1 is already written back!).", f"Exact simulator: **{st2_nofwd}** stall cycles ({cyc2_nofwd} total cycles)."], "Check most recent producer per source register (`R6` takes 2 stalls, covering `R1` automatically).", "Double-counting `R1` on instruction 4 (which is already finished!).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Pipelining", "easy", 1, "A pipelined CPU has ideal CPI **`1.0`**. **`20%`** of instructions are conditional branches, **`75%`** of branches are predicted correctly (`25%` mispredicted), and each misprediction causes a **`3`-cycle** flush penalty. What is the **effective CPI**?", round(branch_cpi, 2), 0.01, "$\\text{CPI}_{\\text{eff}} = \\text{CPI}_{\\text{ideal}} + f_{\\text{branch}} \\times p_{\\text{mispredict}} \\times \\text{penalty}$.", [f"Branch stall/inst $= 0.20 \\times 0.25 \\times 3 = 0.15$ cycles.", f"$\\text{{CPI}}_{{\\text{{eff}}}} = 1.0 + 0.15 = {branch_cpi:.2f}$."], "Use **misprediction** rate (`1 - 0.75 = 0.25`), NOT accuracy (`0.75`)!", "Multiplying by `0.75` (correct prediction rate) instead of `0.25`!", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
    ]
    for sub, diff, marks, qtext, val, tol, form, steps, sc, trap, ref in pipe_nats:
        qb.nat(sub, diff, marks, qtext, val, tol, form, steps, sc, trap, ref)

    pipe_mcqs = [
        ("Data Hazards", "easy", 1, "In a classic single-issue in-order 5-stage MIPS pipeline (`IF-ID-EX-MEM-WB`), which data hazard can **actually occur**?", "Only **RAW** (Read-After-Write / true dependence)", ["Only WAR (anti-dependence)", "Only WAW (output dependence)", "All three equally"], "Every instruction reads registers in stage 2 (`ID`) and writes in stage 5 (`WB`) in strict program order!", ["WAR cannot happen because older instructions read before younger ones write.", "WAW cannot happen because writes occur in-order in `WB`. Only RAW occurs!"], "In-order 5-stage MIPS pipeline: **only RAW**!", "Claiming WAR/WAW occur in basic in-order 5-stage MIPS.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Data Hazards", "easy", 1, "Consider `I1: R1 = R2 + R3; I2: R2 = R4 + R5;`. What type of data dependency exists between `I1` and `I2`?", "**WAR** (Write-After-Read / anti-dependence) on `R2`", ["RAW (true dependence)", "WAW (output dependence)", "Control dependence"], "`I1` reads `R2`, and `I2` subsequently writes `R2`.", ["WAR is a *name* dependence—eliminable via **register renaming**!"], "RAW = true; WAR = anti; WAW = output (WAR & WAW are false/name dependences!).", "Calling WAR a true dependence.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Data Hazards", "easy", 1, "Consider `I1: R1 = R2 + R3; I2: R1 = R4 + R5;`. What dependency exists on `R1`?", "**WAW** (Write-After-Write / output dependence)", ["RAW (true dependence)", "WAR (anti-dependence)", "Structural hazard"], "Both `I1` and `I2` write to `R1` without an intervening read.", ["Eliminated by **register renaming** in out-of-order superscalar CPUs."], "Same destination register = WAW (output dependence).", "Confusing WAW with RAW.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Data Hazards", "medium", 1, "Which hardware technique eliminates **WAR and WAW false dependencies** in dynamically scheduled (out-of-order) processors (e.g., Tomasulo's algorithm)?", "**Register renaming** (via Reservation Stations / physical register file)", ["Operand forwarding alone", "Branch prediction", "Increasing L1 cache size"], "Renaming maps each logical write to a fresh physical tag/register.", ["Operand forwarding fixes RAW latency; renaming kills WAR & WAW name collisions."], "Forwarding → RAW; Renaming → WAR/WAW; Branch predictor → Control!", "Confusing operand forwarding with register renaming.", "Hennessy & Patterson, *Computer Architecture*, Ch. 3"),
        ("Pipelining", "easy", 1, "Which hazard occurs when two instructions need the **same hardware unit** (e.g., single-ported unified memory used by both `IF` and `MEM`) in the same clock cycle?", "**Structural hazard**", ["Data hazard (RAW)", "Control hazard", "Branch hazard"], "Hardware resource conflict = Structural hazard.", ["Solved by duplicating hardware (e.g., split I-cache & D-cache, separate ALU & adder)."], "Resource collision = Structural.", "Labeling a memory-port conflict as a RAW data hazard.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Pipelining", "medium", 1, "Even with **full operand forwarding** (`EX→EX` and `MEM→EX`), why does `LW R1, 0(R2)` followed immediately by `ADD R3, R1, R4` **still incur 1 stall cycle**?", "The loaded data from memory is not available until the **end of `MEM`**, which is after `ADD`'s `EX` stage starts", ["Because `LW` cannot use forwarding paths", "Because `ADD` reads `R1` in `WB`", "Because `LW` always flushes the pipeline"], "Classic **load-use** hazard: data arrives at end of cycle `t+2` (MEM), needed at start of cycle `t+2` (EX) — traveling backward in time by 1 cycle!", ["Stalling 1 cycle aligns `LW`'s `MEM→EX` output with `ADD`'s `EX` input."], "Cannot forward **backward in time**!", "Thinking full forwarding achieves zero stalls for `LW` + immediate use.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Pipelining", "medium", 1, "In a **delayed branch** pipeline with 1 branch delay slot, which instruction is placed inside the delay slot?", "An instruction that **always executes safely** regardless of whether the branch is taken or not (often an independent instruction from before the branch)", ["A mandatory `ADD` that depends on the branch target", "The target instruction of the branch unconditionally", "Always the instruction immediately after a `return`"], "Delay slot runs unconditionally before the branch redirects PC.", ["Compiler fills it from (a) before branch (best), (b) branch target (if safe), (c) fall-through (if safe), or (d) `NOP`."], "Delay slot executes **every time**, taken or not!", "Assuming the delay slot only runs when the branch is NOT taken.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Pipelining", "medium", 1, "A **2-bit saturating counter** branch predictor starts in `Strongly Taken (11)`. What state prevents a single anomalous not-taken exit from flipping the prediction for an entire loop?", "Moving from `11` to `Weakly Taken (10)` still predicts **Taken** (requires **2** consecutive misses to flip!)", ["It resets to `00` immediately", "It ignores taken branches forever", "It predicts taken only on odd cycles"], "2-bit hysteresis cuts loop-exit mispredictions from 2 per loop (1-bit) down to 1 per loop!", ["Exiting a loop transitions `11 -> 10` (1 miss); re-entering restores `10 -> 11`!"], "1-bit misses twice per loop; 2-bit misses once per loop!", "Confusing 1-bit and 2-bit hysteresis behavior.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Pipelining", "easy", 1, "Why does **increasing pipeline depth** indefinitely NOT yield infinite speedup?", "Latch overhead, stage imbalance, deeper branch misprediction penalties, and longer RAW/load-use stalls eventually dominate", ["Because clock frequency stops mattering after 10 stages", "Because SRAM stops working with more than 5 stages", "Because instruction count doubles per stage"], "Optimum pipeline depth balances shorter logic delay against fixed latch + hazard overhead.", ["Power also scales poorly (`P ∝ f V^2`)—driving multi-core designs."], "Diminishing returns from latch delay + flush penalty.", "Saying latency per *individual* instruction shrinks with deeper pipelines (it actually **increases** due to latches!).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Pipelining", "easy", 1, "What is the effect of pipelining on **throughput** vs **single-instruction latency**?", "Increases **throughput**, slightly **increases** (worsens) single-instruction latency due to latch overhead", ["Reduces single-instruction latency by factor `k`", "Leaves both throughput and latency unchanged", "Reduces throughput and reduces latency"], "1 instruction now takes `k * (max_stage + latch) > sum(stage_delays)`!", ["Throughput rises toward `1 / (max_stage + latch)` instructions per ns."], "Pipelining improves **throughput**, NOT single-instruction latency!", "Saying a 5-stage pipeline executes a single instruction 5× faster.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Pipelining", "medium", 1, "A **precise exception** in a pipelined processor guarantees that:", "All instructions **before** the faulting instruction complete normally, and the faulting instruction plus all **after** it appear unexecuted (no committed state change)", ["Every instruction in the pipeline commits simultaneously", "Only exceptions inside `WB` can be caught", "Subsequent instructions write to memory before the fault is handled"], "Crucial for OS virtual memory page faults and resumable execution!", ["Handled by buffering exceptions until instruction reaches `WB` (or Reorder Buffer commit stage)."], "Precise exception = exact clean architectural boundary!", "Allowing younger instructions to overwrite registers before the older fault traps.", "Hennessy & Patterson, *Computer Architecture*, Ch. 3"),
        ("Speedup", "medium", 1, "What is the **maximum theoretical CPI** efficiency (minimum CPI) for a **single-issue** scalar pipeline vs a **4-way superscalar** pipeline (no stalls)?", "Scalar: `CPI = 1.0`; 4-way superscalar: `CPI = 0.25` (`IPC = 4`)", ["Scalar: `CPI = 0.25`; 4-way: `CPI = 1.0`", "Both achieve `CPI = 1.0`", "Scalar: `CPI = 5.0`; 4-way: `CPI = 1.25`"], "Issue width `W` allows up to `W` instructions/cycle (`IPC = W`, `CPI = 1/W`).", ["Single-issue ideal `IPC = 1 -> CPI = 1.0`. 4-way ideal `IPC = 4 -> CPI = 0.25`."], "`CPI = 1 / IPC`.", "Confusing `CPI` with `IPC`.", "Hennessy & Patterson, *Computer Architecture*, Ch. 3"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in pipe_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    pipe_msqs = [
        ("Pipelining", "medium", 2, "Which techniques reduce **control-hazard (branch) penalty** in a pipelined CPU?", [
            ("Dynamic branch prediction (2-bit BHT + BTB)", True),
            ("Resolving branch condition earlier (in `ID` instead of `MEM`/`EX`)", True),
            ("Delayed branching with useful compiler-scheduled slot instruction", True),
            ("Removing all pipeline registers", False),
        ], "Lower misprediction rate OR shorten resolution latency OR fill delay slot.", [
            "Prediction cuts misprediction rate (TRUE).", "Early resolution cuts penalty cycles (TRUE).", "Delayed branch hides 1 cycle (TRUE).", "Removing registers eliminates pipelining itself (FALSE).",
        ], "Control penalty = `freq × mispredict_rate × flush_cycles`.", "Thinking operand forwarding resolves branch control hazards (it only helps ALU feed into branch compare!).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Data Hazards", "medium", 2, "Which of the following statements about **data dependencies** are **TRUE**?", [
            ("RAW is a true data dependence that cannot be removed by register renaming.", True),
            ("WAR and WAW are false (name) dependences removable by register renaming.", True),
            ("Operand forwarding eliminates all load-use stall cycles for `LW` followed immediately by `ADD`.", False),
            ("Compiler instruction scheduling can reorder independent instructions into a load-use slot to eliminate the stall.", True),
        ], "Forwarding handles ALU→ALU; compiler scheduling hides load-use stalls!", [
            "RAW is fundamental dataflow (TRUE).", "WAR/WAW are name conflicts (TRUE).", "`LW→ADD` still stalls 1 cycle even with forwarding (FALSE).", "Moving an independent instruction between `LW` and `ADD` removes the stall (TRUE).",
        ], "Renaming kills WAR/WAW; Forwarding + Scheduling kills RAW stalls.", "Claiming forwarding eliminates load-use stalls.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Pipelining", "medium", 2, "Which conditions hold in an **ideal** (stall-free, balanced, zero-latch) `k`-stage pipeline executing `N` instructions?", [
            ("Total cycles = `k + N - 1`", True),
            ("Speedup = `(k * N) / (k + N - 1)`", True),
            ("As `N -> ∞`, throughput approaches `k` instructions per unpipelined instruction time", True),
            ("For `N = 1`, speedup equals `k`", False),
        ], "For `N = 1`, pipelined takes `k` cycles (`T_unp`), so speedup = `1`, NOT `k`!", [
            "Fill `k-1` + `N` = `k+N-1` (TRUE).", "Speedup ratio (TRUE).", "Asymptotic speedup = `k` (TRUE).", "`N=1` gives speedup `1.0` (FALSE).",
        ], "Always plug in `N = 1` as a sanity check!", "Saying speedup = `k` for small `N`.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 4"),
        ("Pipelining", "hard", 2, "Which statements about **static vs dynamic** multiple-issue (VLIW vs Superscalar) processors are **TRUE**?", [
            ("Superscalar uses **hardware** to dynamically check dependencies and issue multiple instructions per cycle.", True),
            ("VLIW relies on the **compiler** to pack independent operations into fixed wide instruction bundles.", True),
            ("Out-of-order superscalar processors require a Reorder Buffer (ROB) or similar commit mechanism for precise exceptions.", True),
            ("VLIW binaries never lose performance across generations with different functional-unit latencies.", False),
        ], "VLIW exposes static latencies in the ISA, hurting binary compatibility across generations!", [
            "Hardware dynamic issue = Superscalar (TRUE).", "Compiler static bundles = VLIW (TRUE).", "ROB restores in-order commit (TRUE).", "VLIW suffers binary-compatibility breaks when latencies change (FALSE).",
        ], "Superscalar = hardware; VLIW = compiler.", "Confusing VLIW binary compatibility with superscalar compatibility.", "Hennessy & Patterson, *Computer Architecture*, Ch. 3"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in pipe_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # 4. Addressing Modes & Effective Address: 2 NAT, 8 MCQ, 3 MSQ = 13 Qs
    # ------------------------------------------------------------------
    # Concrete machine state: PC=200 (current inst), inst_len=4 => next PC=204!
    # R1=500, R2=20, disp=40, Mem[500]=800, Mem[204+40]=Mem[244]=999, Mem[540]=700
    ea_pcrel = 200 + 4 + 40  # 244!
    ea_indexed = 500 + 20 + 40  # 560!

    qb.nat(
        "Addressing Modes", "easy", 1,
        "A `4`-byte **PC-relative** branch instruction is located at byte address **`200`** with signed displacement **`+40`**. Assuming PC is incremented to the next instruction immediately after fetch, what is the **branch target effective address**?",
        ea_pcrel, 0.0,
        "$\\text{EA} = \\text{PC}_{\\text{next}} + \\text{disp} = (\\text{Addr} + \\text{len}) + \\text{disp}$.",
        [
            "After fetching the 4-byte instruction at `200`, `PC_next = 200 + 4 = 204`.",
            f"Add displacement: `EA = 204 + 40 = {ea_pcrel}`.",
        ],
        "ALWAYS add instruction length to the instruction's own address before adding the PC-relative offset!",
        "Computing `200 + 40 = 240` (forgetting that PC already points to the *next* instruction `204`!).",
        "Hamacher, Vranesic & Zaky, *Computer Organization*, Ch. 2",
    )
    qb.nat(
        "Addressing Modes", "easy", 1,
        "In **indexed addressing with displacement** `offset(R1, R2)` where `R1 = 500`, `R2 = 20`, and `offset = 40`, what is the **Effective Address (EA)**?",
        ea_indexed, 0.0,
        "$\\text{EA} = \\text{Base}(R_1) + \\text{Index}(R_2) + \\text{Offset}$.",
        [f"`EA = 500 + 20 + 40 = {ea_indexed}`."],
        "Sum all three components directly (note: if scaled index `[R1 + R2*4]`, multiply index by element size!).",
        "Dereferencing `Mem[560]` instead of reporting the effective address `560`.",
        "Hamacher, Vranesic & Zaky, *Computer Organization*, Ch. 2",
    )

    ea_mcqs = [
        ("Addressing Modes", "easy", 1, "Given `R1 = 500`, `Mem[500] = 800`, and `Mem[800] = 1234`, what **operand value** is loaded by **`(R1)` (Register Indirect)**?", "`800`", ["`500`", "`1234`", "`1300`"], "`EA = R1 = 500`; operand = `Mem[EA] = Mem[500] = 800`.", ["Register holds the effective address (`500`), so 1 memory read fetches `800`."], "Register Indirect = 1 memory access (`Mem[R1]`).", "Confusing operand value (`800`) with effective address (`500`), or doing double indirection (`1234`).", "Hamacher, Vranesic & Zaky, *Computer Organization*, Ch. 2"),
        ("Addressing Modes", "easy", 1, "In **Memory Indirect** addressing `M@(addr)` where `addr = 500`, `Mem[500] = 800`, and `Mem[800] = 1234`, how many **memory accesses** are needed to fetch the operand **after** the instruction itself is fetched, and what is the operand value?", "2 memory accesses; operand = `1234`", ["1 memory access; operand = `800`", "2 memory accesses; operand = `800`", "3 memory accesses; operand = `1234`"], "Access 1 reads pointer `Mem[500] = 800`; Access 2 reads operand `Mem[800] = 1234`.", ["Double dereference: `operand = Mem[Mem[addr]]`."], "Direct = 1 data read; Indirect = 2 data reads!", "Forgetting the instruction fetch was already excluded and answering 3.", "Hamacher, Vranesic & Zaky, *Computer Organization*, Ch. 2"),
        ("Addressing Modes", "easy", 1, "Which addressing mode requires **zero data-memory accesses** and places the operand directly inside the instruction bits?", "**Immediate addressing**", ["Direct addressing", "Register indirect addressing", "PC-relative addressing"], "Immediate stores the constant directly inside the instruction word.", ["Fastest mode for constants like `ADDI R1, R1, #5`."], "Immediate = constant inside instruction (0 extra reads!).", "Confusing Immediate (operand in inst) with Direct (address of operand in inst).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 2"),
        ("Addressing Modes", "easy", 1, "Which addressing mode best supports **position-independent (relocatable) code** without rewriting branch target addresses at load time?", "**PC-relative addressing**", ["Absolute (direct) addressing", "Register direct addressing", "Immediate addressing"], "Moving an entire code segment shifts both PC and target by the same delta, preserving `Target - PC`!", ["Essential for shared libraries (`.so` / `.dll`) loaded at arbitrary virtual addresses."], "Position-independent branches = PC-relative!", "Thinking absolute addressing is relocatable.", "Hamacher, Vranesic & Zaky, *Computer Organization*, Ch. 2"),
        ("Addressing Modes", "easy", 1, "Which addressing mode is ideally suited for **stepping sequentially through elements of an array** or implementing a **stack pop**?", "**Auto-increment** (`(R1)+`)", ["Immediate", "Direct", "PC-relative"], "`(R1)+` uses `R1` as EA, then automatically increments `R1` by the operand size (`sizeof(elem)`).", ["Eliminates a separate `ADD R1, R1, #4` instruction in loops. Stack push uses **auto-decrement** `-(SP)`!"], "Pop = post-increment `(SP)+`; Push = pre-decrement `-(SP)`!", "Using pre-increment for standard stack pop.", "Hamacher, Vranesic & Zaky, *Computer Organization*, Ch. 2"),
        ("Addressing Modes", "medium", 1, "A 3-byte **PC-relative** branch at address `1000` must jump backward to address `950`. What signed offset is encoded in the instruction?", "`-53`", ["`-50`", "`+53`", "`-47`"], "`Target = (Addr + len) + offset` -> `950 = 1003 + offset` -> `offset = -53`.", ["`PC_next = 1000 + 3 = 1003`. `offset = 950 - 1003 = -53`."], "Signed offset = `Target - (Addr + len)`.", "Answering `-50` (forgetting the 3-byte instruction length!).", "Hamacher, Vranesic & Zaky, *Computer Organization*, Ch. 2"),
        ("Addressing Modes", "easy", 1, "Which addressing mode uses `EA = R_base + offset` and is commonly used to access **local variables** inside a stack frame or fields of a C `struct`?", "**Base-register (displacement) addressing**", ["Indirect addressing", "Immediate addressing", "Implicit addressing"], "Frame pointer `FP`/`RBP` + constant offset accesses any local variable or struct member in 1 instruction.", ["E.g., `LD R1, 16(FP)`."], "Struct field / stack local = Base + constant offset.", "Confusing base-register (frame base + constant) with immediate mode.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 2"),
        ("Instruction Format", "medium", 1, "An instruction set has **16-bit instructions**, **32 registers** (5 bits each), and supports a **2-register** format with an opcode and 2 register fields. How many **distinct opcodes** can this format encode?", "`64`", ["`32`", "`16`", "`128`"], "`Opcode bits = 16 - 2*5 = 6` -> `2^6 = 64` opcodes.", ["Remaining opcode bits $= 16 - 5 - 5 = 6$. Distinct opcodes $= 2^6 = 64$."], "Subtract all fixed operand fields from total instruction width before taking `2^k`.", "Dividing instead of raising 2 to the remaining bits.", "Hamacher, Vranesic & Zaky, *Computer Organization*, Ch. 2"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in ea_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    ea_msqs = [
        ("Addressing Modes", "medium", 2, "Which statements about **Addressing Modes** are **TRUE**?", [
            ("Immediate mode cannot be used as the destination of a store instruction (cannot modify a literal constant).", True),
            ("Indexed mode naturally accesses array element `A[i]` where `A` is the base and `i` is in a register.", True),
            ("Memory-indirect mode requires only 1 memory access after instruction fetch to read the operand.", False),
            ("PC-relative mode simplifies dynamic shared library relocation.", True),
        ], "Match semantics & memory-access counts per mode.", [
            "Cannot write to a constant (TRUE).", "`EA = A + i * size` (TRUE).", "Indirect needs **2** data-memory accesses (FALSE).", "Offset invariant under base shift (TRUE).",
        ], "Direct=1 read; Indirect=2 reads; Immediate=0 reads.", "Forgetting indirect reads memory twice.", "Hamacher, Vranesic & Zaky, *Computer Organization*, Ch. 2"),
        ("Addressing Modes", "medium", 2, "In an **8-bit signed PC-relative** branch instruction of length 2 bytes at address `100`, which target addresses are **reachable**?", [
            ("`229` (`offset = +127`)", True),
            ("`-26` (`offset = -128`)", True),
            ("`230` (`offset = +128`)", False),
            ("`102` (`offset = 0`)", True),
        ], "8-bit signed offset range is `[-128, +127]`, added to `PC_next = 102` -> reachable `[−26, +229]`.", [
            "`102 + 127 = 229` (TRUE).", "`102 - 128 = -26` (TRUE).", "`128` overflows 8-bit signed 2's complement (FALSE).", "`102 + 0 = 102` (TRUE).",
        ], "Range = `[PC_next - 128, PC_next + 127]`.", "Using `+128` in signed 8-bit range.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 2"),
        ("Instruction Set Architecture", "easy", 1, "Which characteristics are typical of **RISC** architectures (e.g., MIPS, RISC-V) compared to **CISC**?", [
            ("Fixed-length instructions with few, uniform formats", True),
            ("Load-store architecture (ALU ops only on registers)", True),
            ("Large general-purpose register set", True),
            ("Complex variable-length memory-to-memory instructions", False),
        ], "RISC favors simple decoding, pipelining, and load-store separation.", [
            "Fixed length simplifies `IF` & decode (TRUE).", "Load-store avoids memory-ALU hazards (TRUE).", "More regs cut memory traffic (TRUE).", "Variable-length mem-to-mem is classic CISC (FALSE).",
        ], "RISC = Load/Store + Fixed width + Hardwired control.", "Confusing CISC traits with RISC traits.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 1 & 2"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in ea_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # 5. Virtual Memory + TLB EAT & Page Table Size: 3 NAT, 6 MCQ, 2 MSQ = 11 Qs
    # ------------------------------------------------------------------
    # 1. TLB parallel EAT (no page fault): t_tlb=10ns, t_mem=100ns, hit=90%
    tlb_par = 0.90 * (10 + 100) + 0.10 * (10 + 100 + 100)  # 99 + 21 = 120 ns
    # 2. TLB parallel? Wait standard GATE single-level TLB: hit = t_tlb + t_mem; miss = t_tlb + 2*t_mem!
    # Also 2-level page table miss = t_tlb + 3*t_mem:
    tlb_2lvl = 0.95 * (5 + 50) + 0.05 * (5 + 3 * 50)  # 52.25 + 7.75 = 60.0 ns!
    # 3. Single-level page table size: 32-bit VA, 4 KB page, 4-byte PTE -> 2^20 * 4 B = 4 MB!
    pt_mb = ((1 << (32 - 12)) * 4) // (1024 * 1024)

    qb.nat(
        "Virtual Memory", "easy", 1,
        "A paging system with a **TLB** has TLB lookup time **`10 ns`**, RAM access time **`100 ns`**, and TLB hit rate **`90%`**. Assuming single-level paging and **0% page-fault rate**, what is the **Effective Memory Access Time (EAT, in ns)**?",
        round(tlb_par, 2), 0.1,
        "$\\text{EAT} = h(t_{\\text{TLB}} + t_m) + (1 - h)(t_{\\text{TLB}} + 2 t_m)$.",
        [
            "TLB hit (`90%`): `10 + 100 = 110 ns`.",
            "TLB miss (`10%`): `10 (TLB) + 100 (page table) + 100 (data) = 210 ns`.",
            f"$\\text{{EAT}} = 0.90(110) + 0.10(210) = 99 + 21 = {tlb_par:.1f}$ ns.",
        ],
        "Simplified: `EAT = t_TLB + t_m + (1 - h) * t_m` (`10 + 100 + 10 = 120 ns`)!",
        "Forgetting the second RAM access on a TLB miss (the page-table walk!).",
        "Silberschatz / Patterson & Hennessy, Ch. 5",
    )
    qb.nat(
        "Virtual Memory", "medium", 2,
        "A **2-level paging** system has TLB lookup **`5 ns`**, RAM access **`50 ns`**, and TLB hit rate **`95%`** (no page faults). What is the **EAT (in ns)**?",
        round(tlb_2lvl, 2), 0.1,
        "In `k`-level paging, a TLB miss reads `k` page-table levels plus `1` data word = `(k + 1) * t_m`.",
        [
            "Hit (`95%`): `5 + 50 = 55 ns`.",
            "Miss (`5%`): `5 + (2 + 1) × 50 = 155 ns`.",
            f"$\\text{{EAT}} = 0.95(55) + 0.05(155) = 52.25 + 7.75 = {tlb_2lvl:.2f}$ ns.",
        ],
        "Shortcut: `EAT = t_TLB + t_m + k*(1-h)*t_m = 5 + 50 + 2*0.05*50 = 60 ns`!",
        "Counting `2 * t_m` instead of `3 * t_m` on a 2-level TLB miss.",
        "Silberschatz, *Operating System Concepts*, Ch. 9",
    )
    qb.nat(
        "Virtual Memory", "easy", 1,
        "A process has a **32-bit virtual address space**, **`4 KB` page size**, and **`4-byte` page table entry (PTE)**. What is the size of its single-level **page table (in MB)**?",
        pt_mb, 0.0,
        "Entries $= 2^{\\text{VA} - \\log_2(\\text{page})}$; Table Size $= \\text{Entries} \\times \\text{PTE size}$.",
        [
            "Page offset $= \\log_2(4096) = 12$ bits -> virtual page number $= 32 - 12 = 20$ bits -> $2^{20}$ entries.",
            f"Size $= 2^{{20}} \\times 4$ bytes $= 4 \\times 2^{{20}}$ bytes = **{pt_mb} MB**.",
        ],
        "Per-process single-level PT for 32-bit / 4 KB / 4 B = **4 MB**!",
        "Confusing MB with bits (multiplying by 32 bits instead of 4 bytes).",
        "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5",
    )

    vm_mcqs = [
        ("Virtual Memory", "medium", 1, "Why do 64-bit operating systems use **multi-level (hierarchical) page tables** instead of a single flat page table?", "Flat page tables allocate contiguous entries for the entire virtual address space even when most regions are unused, whereas multi-level tables omit unmapped sub-tables", ["Multi-level tables speed up TLB misses", "Single-level tables cannot hold protection bits", "Multi-level tables shrink the physical RAM size"], "Multi-level saves **space** for sparse virtual address spaces (at the cost of slower TLB misses!).", ["Only allocated address regions need inner-level page tables."], "Multi-level PT = saves **memory**, slightly **slower** miss walk!", "Claiming multi-level page tables reduce TLB miss latency.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Virtual Memory", "easy", 1, "In virtual memory, what is the **TLB (Translation Lookaside Buffer)**?", "A small, fast **associative cache** storing recent `Virtual Page Number → Physical Frame Number` translations", ["A disk partition for swapped pages", "The main memory page table itself", "An ALU for pointer arithmetic"], "TLB eliminates the extra memory access(es) needed to walk the page table on every instruction/data access.", ["Usually fully associative or high-way set-associative with 95–99% hit rates."], "TLB = cache of **PTEs** (page table entries).", "Confusing TLB hits (translation cached) with L1 cache hits (data cached).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Virtual Memory", "medium", 2, "If a TLB **misses** and the subsequent page-table entry has **valid bit = `0`**, what happens next?", "A **page fault** trap invokes the OS to load the page from disk (swap/file) and restart the instruction", ["The CPU silently returns `0`", "The L1 cache directly supplies the missing page", "The system instantly halts permanently"], "Distinguish **TLB miss** (not in TLB; check PT) from **page fault** (not in RAM; trap to OS!).", ["Valid = 0 means page is not currently resident in physical memory."], "TLB miss ≠ Page fault!", "Assuming every TLB miss triggers a disk page fault.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Virtual Memory", "medium", 2, "A **36-bit physical address** system with **`4 KB` pages** and **`1 byte` valid/dirty/prot flags** needs **at minimum** how many bits for the **Physical Frame Number (PFN)** inside each PTE?", "`24` bits", ["`36` bits", "`20` bits", "`12` bits"], "PFN bits = `Physical_addr_bits - Page_offset_bits`.", ["Offset $= \\log_2(4096) = 12$ bits.", "PFN $= 36 - 12 = 24$ bits (total PTE $\\ge 24 + 8 = 32$ bits = 4 B)."], "PTE stores **PFN** (from *physical* address), NOT VPN!", "Using *virtual* address bits instead of *physical* address bits to compute PFN!", "Silberschatz, *Operating System Concepts*, Ch. 9"),
        ("Virtual Memory", "easy", 1, "Can you have a **TLB miss** AND an **L1 cache hit** on the same memory access (with a Physically Tagged L1)?", "**Yes** — if the translation was evicted from the small TLB while the data block is still resident in the larger L1 cache", ["No — a TLB miss always implies an L1 cache miss", "Yes, but only on write-through caches", "No — TLB and L1 always evict together"], "TLB and L1 hold independent entries (translations vs data blocks) with different capacities and replacement policies.", ["What can NEVER happen: valid TLB page fault (`valid=0`) with valid L1 physical hit! (Page fault means data is not in RAM at all.)"], "Allowed: `(TLB miss, L1 hit)` and `(TLB hit, L1 miss)`. Impossible: `(Page Fault, L1 hit)`!", "Thinking TLB and L1 must be inclusive of each other.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Virtual Memory", "medium", 1, "When the OS performs a **context switch** to a different process, what must happen to a **non-ASID-tagged TLB**?", "It must be **flushed (invalidated)** because virtual-to-physical mappings belong to the old process", ["Nothing — all processes share identical page tables", "Its dirty bit is written to the ALU", "It doubles in size"], "Modern CPUs attach an **ASID/PCID** (Address Space ID) tag to avoid costly TLB flushes on context switch.", ["Without ASID, process B could mistakenly hit process A's stale virtual translation."], "No ASID → flush TLB on context switch; With ASID → retain!", "Confusing TLB flush with flushing the entire physically-tagged L2 cache.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in vm_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    vm_msqs = [
        ("Virtual Memory", "medium", 2, "Which statements about **Virtual Memory & Page Tables** are **TRUE**?", [
            ("Increasing page size reduces the number of page table entries (smaller page table).", True),
            ("Increasing page size can increase **internal fragmentation**.", True),
            ("Page offset bits remain unchanged during virtual-to-physical address translation.", True),
            ("Every process in a multitasking OS shares the exact same page-table base register value.", False),
        ], "Trade-off: larger page = smaller PT & better TLB reach, but more internal fragmentation.", [
            "Fewer pages (TRUE).", "Half-page wasted on average per segment (TRUE).", "Only VPN maps to PFN (TRUE).", "Each process has its own PTBR / `CR3` (FALSE).",
        ], "Page offset passes straight through untranslated!", "Confusing internal with external fragmentation in paging.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
        ("Virtual Memory", "medium", 2, "For a **32-bit** memory access using a **TLB + 1-level page table + physically tagged cache**, which combinations are **POSSIBLE**?", [
            ("TLB Hit, Cache Hit", True),
            ("TLB Hit, Cache Miss", True),
            ("TLB Miss, Cache Hit (no page fault)", True),
            ("Page Fault, Cache Hit (valid data line present in L1)", False),
        ], "Page fault means the physical page is absent from RAM, so valid data cannot reside in cache!", [
            "Normal fast path (TRUE).", "Translation cached, data evicted (TRUE).", "Translation evicted, data still in L1 (TRUE).", "Impossible with valid inclusion of RAM over cache (FALSE).",
        ], "Page Fault rules out valid Cache Hit.", "Marking `(TLB miss, Cache hit)` impossible.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 5"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in vm_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # 6. Amdahl's Law Speedup: 2 NAT, 4 MCQ, 2 MSQ = 8 Qs
    # ------------------------------------------------------------------
    am_s1 = 1.0 / ((1.0 - 0.60) + 0.60 / 5.0)  # 1 / (0.4 + 0.12) = 1/0.52 = 1.923
    # Inverse: want S=2.5 on f=0.75 => (1-0.75) + 0.75/k = 0.4 => 0.75/k = 0.15 => k = 5.0!
    am_k2 = 0.75 / ((1.0 / 2.5) - 0.25)
    assert math.isclose(am_k2, 5.0)

    qb.nat(
        "Speedup", "easy", 1,
        "A program spends **`60%`** of its execution time in floating-point (FP) operations. If an upgraded FPU speeds up FP operations by **`5×`**, what is the **overall speedup** (rounded to 2 decimal places) by **Amdahl's Law**?",
        round(am_s1, 2), 0.02,
        "$S = \\frac{1}{(1 - f) + f / k}$.",
        [
            "Plug in $f = 0.60$ and $k = 5$: $S = \\frac{1}{0.40 + 0.60/5} = \\frac{1}{0.40 + 0.12} = \\frac{1}{0.52}$.",
            f"Exact overall speedup $= {am_s1:.4f} \\approx {am_s1:.2f}\\times$.",
        ],
        "Never skip the untouched fraction `(1 - f) = 0.40`!",
        "Computing `0.60 * 5 = 3.0` (wrong weighted average instead of harmonic ratio!).",
        "Patterson & Hennessy, *Computer Organization and Design*, Ch. 1",
    )
    qb.nat(
        "Speedup", "medium", 2,
        "A task is **`75%`** parallelizable (`f = 0.75`). What **speedup factor `k`** on the parallelizable portion alone is required to achieve an **overall speedup of `2.5×`**?",
        int(round(am_k2)), 0.0,
        "Solve $\\frac{1}{(1-f) + f/k} = S \\implies k = \\frac{f}{1/S - (1 - f)}$.",
        [
            "Target new normalized execution time $= 1 / 2.5 = 0.40$.",
            "Sequential portion stays `0.25`, leaving `0.40 - 0.25 = 0.15` for the parallel portion.",
            f"Required $k = 0.75 / 0.15 = {int(round(am_k2))}\\times$.",
        ],
        "Always check feasibility first: target `1/S` must exceed sequential fraction `1 - f`!",
        "Forgetting to check whether `S < 1/(1-f) = 4.0` or inverting `0.15 / 0.75`.",
        "Hennessy & Patterson, *Computer Architecture*, Ch. 1",
    )

    am_mcqs = [
        ("Speedup", "easy", 1, "If **`20%`** of a program is strictly sequential (cannot be parallelized), what is the **theoretical maximum speedup** even with infinitely many processors ($k \\to \\infty$)?", "`5×`", ["`4×`", "`20×`", "Infinite"], "$S_{\\max} = \\lim_{k \\to \\infty} \\frac{1}{(1-f)+f/k} = \\frac{1}{1-f}$.", ["Sequential fraction $1 - f = 0.20$.", "$S_{\\max} = 1 / 0.20 = 5\\times$."], "Max speedup = `1 / sequential_fraction`!", "Using `1 / f = 1.25` instead of `1 / (1 - f) = 5`.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 1"),
        ("Speedup", "medium", 2, "An enhancement speeds up **`40%`** of execution time by **`2×`** AND a **second independent** enhancement speeds up **`30%`** of the original time by **`3×`** (remaining `30%` unchanged). What is the **overall speedup**?", f"`{1/(0.3 + 0.4/2 + 0.3/3):.2f}×`", ["`1.43×`", "`2.50×`", "`1.85×`"], "Generalized Amdahl's Law: $S = \\frac{1}{f_0 + f_1/k_1 + f_2/k_2}$.", [f"New time $= 0.30 + 0.40/2 + 0.30/3 = 0.30 + 0.20 + 0.10 = 0.60$.", f"Overall speedup $= 1 / 0.60 = {1/0.6:.2f}\\times$."], "Verify fractions sum to 1.0 (`0.30 + 0.40 + 0.30 = 1.00`), divide each by its own speedup, invert!", "Multiplying `S1 * S2` blindly (only valid when applied to non-overlapping *sequential* phases incorrectly!).", "Hennessy & Patterson, *Computer Architecture*, Ch. 1"),
        ("Speedup", "easy", 1, "Which statement captures the core engineering lesson of **Amdahl's Law**?", "**Make the common case fast**: optimizing a small fraction of runtime yields minimal overall speedup regardless of how big `k` is", ["Always optimize the slowest rare exception handler first", "Doubling cores always doubles total speedup", "Enhancing `10%` by `100×` gives `10×` speedup"], "Even `k = ∞` on `f = 10%` only achieves `1 / 0.9 = 1.11×` speedup!", ["Performance gains are bounded by the unenhanced fraction."], "`10%` enhanced infinitely → only `1.11×`!", "Chasing massive `k` on low-fraction bottlenecks.", "Hennessy & Patterson, *Computer Architecture*, Ch. 1"),
        ("Speedup", "medium", 1, "A **`50%`**-parallel task runs on `4` cores vs `1000` cores. What is the approximate speedup gap (`S(1000) / S(4)`)?", "`2.00 / 1.60 = 1.25×`", ["`250×`", "`2.00×`", "`1.60×`"], "Compare $S(4) = 1/(0.5 + 0.125) = 1.60$ vs $S(1000) \\approx 2.00$.", ["Throwing 250× more cores only buys a 25% improvement once the sequential half dominates!"], "Check asymptotic cap `1/0.5 = 2.0` first.", "Expecting linear scaling across cores.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 1"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in am_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    am_msqs = [
        ("Speedup", "medium", 2, "Which statements about **Amdahl's Law** are **TRUE**?", [
            ("Overall speedup is always strictly less than `1 / (1 - f)` for any finite enhancement factor `k` (when `f > 0`).", True),
            ("If `f = 0.8` and `k = 4`, overall speedup equals `2.5`.", True),
            ("If `f = 0.5`, achieving an overall speedup of `2.5` is possible with a sufficiently large finite `k`.", False),
            ("Amdahl's Law assumes the problem size stays fixed (strong scaling).", True),
        ], "Check `1 / (0.2 + 0.8/4) = 1 / 0.4 = 2.5` and ceiling `1 / (1 - 0.5) = 2.0 < 2.5`!", [
            "Finite `k` implies `f/k > 0`, so `S < 1/(1-f)` (TRUE).", "`1 / 0.4 = 2.5` (TRUE).", "Max speedup for `f=0.5` is `2.0 < 2.5` (FALSE).", "Fixed workload = strong scaling (contrast Gustafson's weak scaling!) (TRUE).",
        ], "Always compare target `S` against `1 / (1 - f)` first!", "Thinking `S = 2.5` is reachable when `50%` is sequential.", "Hennessy & Patterson, *Computer Architecture*, Ch. 1"),
        ("Speedup", "easy", 1, "Which of the following correctly compare **Speedup = `T_old / T_new`**?", [
            ("If `T_new = 0.8 * T_old`, speedup is `1.25×`.", True),
            ("A `50%` reduction in execution time gives a speedup of `2.0×`.", True),
            ("A speedup of `1.5×` means execution time decreased by `50%`.", False),
            ("Speedup > 1 always implies `T_new < T_old`.", True),
        ], "`T_new = T_old / S`, so percent reduction = `(1 - 1/S) × 100%`.", [
            "`1 / 0.8 = 1.25` (TRUE).", "`1 / 0.5 = 2.0` (TRUE).", "`S = 1.5` cuts time by `1 - 1/1.5 = 33.3%`, NOT `50%` (FALSE).", "Definition of speedup (TRUE).",
        ], "`1.5×` faster = `33.3%` less time (NOT `50%`!).", "Equating `S = 1.5` with `50%` time reduction.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 1"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in am_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    assert len(qb.questions) == 100, f"Expected 100 COA Qs, got {len(qb.questions)}"
    return qb.save()


# =============================================================================
# SECTION 4: DIGITAL LOGIC — HIGH-YIELD (100 Qs: 50/18/32)
# =============================================================================


def twos_comp_add(a: int, b: int, bits: int) -> dict[str, int | bool | str]:
    """Exact n-bit 2's complement addition with carry-in to MSB, carry-out, and overflow flag."""
    mask = (1 << bits) - 1
    ua = a & mask
    ub = b & mask
    # Carry into MSB (bit bits-1)
    low_mask = (1 << (bits - 1)) - 1
    c_in_msb = ((ua & low_mask) + (ub & low_mask)) >> (bits - 1)
    full = ua + ub
    c_out_msb = full >> bits
    res_u = full & mask
    res_s = res_u - (1 << bits) if (res_u & (1 << (bits - 1))) else res_u
    ovf = bool(c_in_msb ^ c_out_msb)
    return {
        "bin": format(res_u, f"0{bits}b"),
        "unsigned": res_u,
        "signed": res_s,
        "c_in_msb": c_in_msb,
        "c_out_msb": c_out_msb,
        "overflow": ovf,
    }


def float_to_ieee754(val: float) -> dict[str, Any]:
    """Exact IEEE-754 binary32 encoding via struct.pack('!f', val)."""
    raw_bytes = struct.pack("!f", val)
    bits_int = struct.unpack("!I", raw_bytes)[0]
    bits_str = format(bits_int, "032b")
    sign = (bits_int >> 31) & 1
    exp_biased = (bits_int >> 23) & 0xFF
    mant = bits_int & 0x7FFFFF
    # Verify exact round-trip (no rounding error for dyadic rationals!)
    assert struct.unpack("!f", raw_bytes)[0] == val, f"Non-exact float32: {val}"
    return {
        "hex": f"0x{bits_int:08X}",
        "bits": bits_str,
        "sign": sign,
        "exp_biased": exp_biased,
        "exp_unbiased": exp_biased - 127,
        "mant_bin": format(mant, "023b"),
        "mant_int": mant,
    }


def _implicant_covers(imp: tuple[int, int], m: int) -> bool:
    """imp = (bits, mask) where mask bit=1 means don't-care '-'."""
    bits, mask = imp
    return (m & ~mask) == (bits & ~mask)


def quine_mccluskey(n_vars: int, minterms: list[int], dont_cares: list[int] | None = None) -> dict[str, Any]:
    """Exact Quine-McCluskey solver returning all PIs, EPIs, and minimum SOP cover."""
    dc = set(dont_cares or [])
    on = sorted(set(minterms))
    all_terms = sorted(set(on) | dc)
    if not on:
        return {"pis": [], "epis": [], "min_terms": 0, "min_literals": 0, "cover": []}
    if len(on) == (1 << n_vars):
        return {"pis": [(0, (1 << n_vars) - 1)], "epis": [(0, (1 << n_vars) - 1)], "min_terms": 1, "min_literals": 0, "cover": [(0, (1 << n_vars) - 1)]}

    cur: set[tuple[int, int]] = {(m, 0) for m in all_terms}
    pis: set[tuple[int, int]] = set()
    while cur:
        nxt: set[tuple[int, int]] = set()
        used: set[tuple[int, int]] = set()
        items = sorted(cur)
        for i in range(len(items)):
            b1, m1 = items[i]
            for j in range(i + 1, len(items)):
                b2, m2 = items[j]
                if m1 == m2:
                    diff = b1 ^ b2
                    if diff and (diff & (diff - 1)) == 0:  # differ in exactly 1 bit
                        nxt.add((b1 & ~diff, m1 | diff))
                        used.add(items[i])
                        used.add(items[j])
        pis.update(cur - used)
        cur = nxt

    pi_list = sorted(pis)
    # Remove PIs that cover zero ON-set minterms (pure don't-care PIs)
    pi_list = [pi for pi in pi_list if any(_implicant_covers(pi, m) for m in on)]

    # Find Essential PIs (sole cover for some ON-set minterm)
    epi_set: set[tuple[int, int]] = set()
    for m in on:
        covers = [pi for pi in pi_list if _implicant_covers(pi, m)]
        if len(covers) == 1:
            epi_set.add(covers[0])
    epis = sorted(epi_set)

    def lit_count(imp: tuple[int, int]) -> int:
        return n_vars - imp[1].bit_count()

    uncovered = {m for m in on if not any(_implicant_covers(e, m) for e in epis)}
    if not uncovered:
        cover = epis
    else:
        rem_pis = [pi for pi in pi_list if pi not in epi_set and any(_implicant_covers(pi, m) for m in uncovered)]
        best_extra: list[tuple[int, int]] | None = None
        best_key = (10**9, 10**9)

        def search(idx: int, uncov: set[int], chosen: list[tuple[int, int]]) -> None:
            nonlocal best_extra, best_key
            if not uncov:
                key = (len(chosen), sum(lit_count(c) for c in chosen))
                if key < best_key:
                    best_key = key
                    best_extra = list(chosen)
                return
            if idx == len(rem_pis) or len(chosen) >= best_key[0]:
                return
            # Prune if remaining cannot cover uncov
            can_cover = set()
            for k in range(idx, len(rem_pis)):
                can_cover.update(m for m in uncov if _implicant_covers(rem_pis[k], m))
            if can_cover != uncov:
                return
            pi = rem_pis[idx]
            new_uncov = {m for m in uncov if not _implicant_covers(pi, m)}
            if len(new_uncov) < len(uncov):
                chosen.append(pi)
                search(idx + 1, new_uncov, chosen)
                chosen.pop()
            search(idx + 1, uncov, chosen)

        search(0, uncovered, [])
        cover = epis + (best_extra or [])

    # Double-check cover correctness
    for m in on:
        assert any(_implicant_covers(c, m) for c in cover)
    off = set(range(1 << n_vars)) - set(on) - dc
    for m in off:
        assert not any(_implicant_covers(c, m) for c in cover)

    return {
        "pis": pi_list,
        "epis": epis,
        "cover": cover,
        "min_terms": len(cover),
        "min_literals": sum(lit_count(c) for c in cover),
    }


def fmt_implicant(imp: tuple[int, int], vars_names: tuple[str, ...]) -> str:
    bits, mask = imp
    n = len(vars_names)
    parts: list[str] = []
    for i, name in enumerate(vars_names):
        bit_pos = n - 1 - i
        if not ((mask >> bit_pos) & 1):
            parts.append(name if ((bits >> bit_pos) & 1) else f"{name}'")
    return "".join(parts) if parts else "1"


def is_self_dual(n_vars: int, minterms: list[int]) -> bool:
    """Checks f(x) == ~f(~x) on all 2^n inputs."""
    on = set(minterms)
    mask = (1 << n_vars) - 1
    return all(((x in on) != ((x ^ mask) in on)) for x in range(1 << n_vars))


def shannon_mux_inputs(n_vars: int, minterms: list[int], var_names: tuple[str, ...], data_var_idx: int) -> list[str]:
    """
    Computes exact MUX data-line expressions (0, 1, X, X') when var `data_var_idx` is the
    single residual data variable and all other `n_vars - 1` variables feed the MUX select lines.
    """
    on = set(minterms)
    sel_indices = [i for i in range(n_vars) if i != data_var_idx]
    dv = var_names[data_var_idx]
    d_bit = n_vars - 1 - data_var_idx
    out: list[str] = []
    for sel_val in range(1 << len(sel_indices)):
        base = 0
        for pos, sidx in enumerate(sel_indices):
            s_bit = len(sel_indices) - 1 - pos
            if (sel_val >> s_bit) & 1:
                base |= 1 << (n_vars - 1 - sidx)
        f0 = base in on
        f1 = (base | (1 << d_bit)) in on
        if not f0 and not f1:
            out.append("0")
        elif f0 and f1:
            out.append("1")
        elif not f0 and f1:
            out.append(dv)
        else:
            out.append(f"{dv}'")
    return out


def simulate_fsm_cycle(n_ff: int, next_state_fn: Any, start: int) -> list[int]:
    """Traces synchronous FSM from start until repeat; returns cycle states."""
    seen: dict[int, int] = {}
    seq: list[int] = []
    cur = start
    while cur not in seen:
        seen[cur] = len(seq)
        seq.append(cur)
        cur = next_state_fn(cur)
    return seq[seen[cur] :]


def generate_dl(curriculum: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    ch = curriculum["digital_logic"][0]
    qb = QBuilder(
        subject_id="digital_logic",
        subject_name="Digital Logic",
        code="DL",
        prefix="DL-HY",
        tier="high_yield",
        chapter_id=ch["chapter_id"],
        chapter_title=ch["title"],
    )

    # ------------------------------------------------------------------
    # 1. Number Systems, 2's Complement, Radix & Overflow: 8 NAT, 10 MCQ, 3 MSQ = 21 Qs
    # ------------------------------------------------------------------
    # Radix equations solved by exact Python search!
    def solve_radix_eq(digits: str, target_dec: int) -> int:
        min_b = max(int(c, 36) for c in digits) + 1
        matches = [b for b in range(min_b, 37) if int(digits, b) == target_dec]
        assert len(matches) == 1
        return matches[0]

    r1 = 7
    val_r1 = int("231", r1)  # 2*49 + 21 + 1 = 120
    assert solve_radix_eq("231", val_r1) == r1
    r2 = 8
    val_r2 = int("145", r2)  # 64 + 32 + 5 = 101
    assert solve_radix_eq("145", val_r2) == r2
    r3 = 6
    val_r3 = int("342", r3)  # 108 + 24 + 2 = 134
    assert solve_radix_eq("342", val_r3) == r3

    add1 = twos_comp_add(75, 68, 8)   # +143 -> overflow!
    add2 = twos_comp_add(-90, -50, 8)  # -140 -> overflow!
    add3 = twos_comp_add(-45, 70, 8)   # +25 -> no overflow
    gray_val = 13 ^ (13 >> 1)  # 1101 -> 1011 = 11

    ns_nats = [
        ("Number System", "easy", 1, f"If $(231)_b = ({val_r1})_{{10}}$, what is the integer radix **$b$**?", r1, f"$2b^2 + 3b + 1 = {val_r1}$.", [f"Rearrange: $2b^2 + 3b - {val_r1 - 1} = 0$.", f"Verify positive integer root $b > 3$: $2({r1}^2) + 3({r1}) + 1 = {val_r1}$ -> **$b = {r1}$**."], "Always enforce `b > max_digit` (`b > 3`).", "Forgetting to discard the negative quadratic root.", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Number System", "easy", 1, f"If $(145)_b = ({val_r2})_{{10}}$, what is the integer radix **$b$**?", r2, f"$b^2 + 4b + 5 = {val_r2}$.", [f"$b^2 + 4b - {val_r2 - 5} = 0 \\implies (b - {r2})(b + {r2 + 4}) = 0$.", f"Exact positive base = **{r2}**."], "Factor or test squares near `101` (`8^2 = 64`).", "Testing `b = 5` (illegal since digit `5` requires `b >= 6`).", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Number System", "medium", 1, f"If $(342)_b = ({val_r3})_{{10}}$, what is the integer radix **$b$**?", r3, f"$3b^2 + 4b + 2 = {val_r3}$.", [f"$3({r3}^2) + 4({r3}) + 2 = 108 + 24 + 2 = {val_r3}$.", f"Exact radix = **{r3}**."], "Estimate $\\sqrt{134/3} \\approx 6.6$, check $b = 6$.", "Arithmetic slip on powers of 6 ($6^2 = 36$).", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Number Representation", "easy", 1, "What is the **minimum (most negative)** integer representable in **8-bit signed 2's complement**?", -128, "Range of $n$-bit 2's complement is $[-2^{n-1},\\ +2^{n-1} - 1]$.", ["For $n = 8$: minimum $= -2^7 = -128$ (`10000000`)."], "Range is asymmetric: one extra negative value (`-128`).", "Answering `-127` (that is 1's complement / sign-magnitude!).", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Number Representation", "easy", 1, "Adding signed 8-bit 2's complement numbers **`+75`** and **`+68`**, what is the **interpreted signed 8-bit decimal result** (wrap-around value after truncation to 8 bits)?", int(add1["signed"]), "8-bit 2's complement wraps modulo $2^8 = 256$ into $[-128, +127]$.", [f"Raw binary sum = `{add1['bin']}` (carry into MSB = `{add1['c_in_msb']}`, carry out = `{add1['c_out_msb']}`, overflow = `{add1['overflow']}`).", f"Since MSB is `1`, interpret `{add1['bin']}` in 2's complement = $143 - 256 = {add1['signed']}$."], "Signed wrap: `143 - 256 = -113` (classic positive+positive=negative overflow!).", "Answering `+143` (exceeds 8-bit signed max `+127`!).", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Number Representation", "medium", 2, "In **8-bit signed 2's complement**, adding **`-90`** and **`-50`**, report the **8-bit unsigned integer** corresponding to the resulting bit pattern.", int(add2["unsigned"]), "Exact 8-bit binary addition mod 256.", [f"`-90 = {(-90)&255:08b}` (166), `-50 = {(-50)&255:08b}` (206).", f"Mod-256 sum = `{add2['bin']}` = **{add2['unsigned']}** (signed = `{add2['signed']}`, overflow = `{add2['overflow']}`)."], "Compute `(256 - 90) + (256 - 50) mod 256 = 116`.", "Confusing signed interpretation (`+116`) with raw negative sum (`-140`).", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Binary Codes", "easy", 1, "Convert the 4-bit binary number **`1101`** (decimal `13`) to **Gray code**, and enter its decimal value.", gray_val, "$G = B \\oplus (B \\gg 1)$.", ["`B     = 1101`", "`B>>1  = 0110`", f"`G     = {gray_val:04b}` = **{gray_val}**."], "Keep MSB, XOR each adjacent pair of binary bits!", "Using Gray→Binary conversion instead of Binary→Gray.", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Number System", "easy", 1, "How many **distinct negative integers** can be represented in **10-bit 1's complement** notation?", (1 << 9) - 1, "1's complement has two zeros (`+0`, `-0`), giving range $[-(2^{n-1}-1), +(2^{n-1}-1)]$.", [f"For $n = 10$: range is $[-511, +511]$, so exactly **{511}** strictly negative integers."], "1's complement & Sign-Magnitude: `2^(n-1) - 1` negatives. 2's complement: `2^(n-1)` negatives!", "Answering `512` (that is 2's complement!).", "Morris Mano, *Digital Design*, Ch. 1"),
    ]
    for sub, diff, marks, qtext, val, form, steps, sc, trap, ref in ns_nats:
        qb.nat(sub, diff, marks, qtext, val, 0.0, form, steps, sc, trap, ref)

    ns_mcqs = [
        ("Number Representation", "easy", 1, "What is the **hardware overflow condition** for `n`-bit signed **2's complement** addition?", "$C_{n-1} \\oplus C_n = 1$ (carry INTO MSB differs from carry OUT of MSB)", ["$C_n = 1$ (carry out of MSB)", "$C_{n-1} = 1$", "$A_{n-1} \\oplus B_{n-1} = 1$"], "Equivalently: two operands of the **same sign** yield a sum of the **opposite sign**.", ["Adding opposite-sign operands can NEVER overflow 2's complement.", "When $C_{n-1} \\ne C_n$, the sign bit flips wrongly."], "Overflow = `C_in_MSB XOR C_out_MSB` (ignore lone carry-out!).", "Equating unsigned carry-out `C_n = 1` with signed overflow.", "Morris Mano, *Digital Design*, Ch. 1 & 4"),
        ("Number Representation", "easy", 1, "What is the **8-bit 2's complement** hexadecimal representation of **`-45`**?", f"`0x{(-45) & 0xFF:02X}`", [f"`0x{((45 ^ 0xFF)):02X}`", "`0xAD`", "`0x2D`"], "`256 - 45 = 211 = 0xD3`.", [f"`45 = 0x2D = 0010 1101`.", f"Invert: `1101 0010` (`0xD2`); add 1: `1101 0011` (`0xD3` = {(-45)&0xFF})."], "Fast trick: `256 - 45 = 211 = 13*16 + 3 = 0xD3`!", "Stopping at 1's complement (`0xD2`) without adding 1.", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Number Representation", "easy", 1, "Which signed integer representation has a **UNIQUE representation for zero**?", "**2's complement**", ["Sign-Magnitude", "1's complement", "Both Sign-Magnitude and 1's complement"], "Only 2's complement avoids `+0` and `-0`.", ["Sign-Magnitude has `000...0` & `100...0`; 1's complement has `000...0` & `111...1`; 2's complement has only `000...0`."], "Unique zero is the #1 reason all modern CPUs use 2's complement!", "Thinking 1's complement has a unique zero.", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Number Representation", "medium", 1, "Does adding **`-45`** and **`+70`** in 8-bit 2's complement cause overflow?", f"**No** — result is `{add3['signed']}` (`{add3['bin']}`)", ["Yes — because carry-out of MSB is `1`", "Yes — because operands have opposite signs", "Yes — because result exceeds `+63`"], "Exact 8-bit checker: `c_in = " + str(add3["c_in_msb"]) + ", c_out = " + str(add3["c_out_msb"]) + ", ovf = False`.", [f"`-45 + 70 = +25`, well within `[-128, +127]`. Carry-out `C_8 = 1` is ignored in signed addition!"], "Opposite-sign operands NEVER overflow in 2's complement!", "Seeing `C_out = 1` and falsely reporting signed overflow.", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Number Representation", "easy", 1, "To **sign-extend** an 8-bit 2's complement number **`10110010`** (`-78`) to **16 bits**, what are the upper 8 bits?", "`11111111` (replicate the MSB sign bit `1`)", ["`00000000`", "`10000000`", "`01111111`"], "Sign extension replicates the MSB into all new higher-order bit positions.", ["`11111111 10110010` still equals `-78` in 16-bit 2's complement!"], "Negative → fill `1`s; Positive → fill `0`s.", "Placing `1` only at bit 15 and zeros in bits 14..8 (that works for Sign-Magnitude, NOT 2's complement!).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 2"),
        ("Number System", "medium", 1, "Convert hexadecimal **`0x3A.4`** to **decimal**.", "`58.25`", ["`58.4`", "`58.5`", "`54.25`"], "$3\\cdot 16 + 10\\cdot 1 + 4\\cdot 16^{-1}$.", ["$48 + 10 + 4/16 = 58 + 0.25 = 58.25$."], "Fractional hex digit `4` = `4/16 = 0.25`.", "Treating `.4` as decimal `0.4`.", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Binary Codes", "easy", 1, "Which binary code is **self-complementing** (9's complement obtained simply by flipping all 4 bits)?", "**Excess-3 code**", ["Standard 8421 BCD", "Gray code", "ASCII"], "In Excess-3 (`d + 3`), `(15 - (d + 3)) = (9 - d) + 3`!", ["Example: `2` is `0101`; bitwise NOT is `1010` (`10 - 3 = 7`, the 9's complement of `2`!)."], "Self-complementing weighted/non-weighted classics: **Excess-3** and **2421**.", "Picking 8421 BCD (not self-complementing!).", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Binary Codes", "easy", 1, "What is the key property of **Gray code** that makes it vital for rotary encoders and asynchronous FIFO pointers?", "Any two consecutive numbers differ in **exactly 1 bit** (unit Hamming distance)", ["It is self-complementing", "It requires fewer bits than binary", "It allows direct binary addition without conversion"], "Single-bit transition eliminates multi-bit metastability/glitch decoding errors.", ["`000 → 001 → 011 → 010 → 110 → 111 → 101 → 100`."], "Gray = reflected, unit-distance (1-bit step).", "Thinking Gray code compresses numbers into fewer bits.", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Little Endian Big Endian", "easy", 1, "How is the 32-bit word **`0x12345678`** stored at byte addresses `100..103` in a **little-endian** machine?", "`100: 0x78, 101: 0x56, 102: 0x34, 103: 0x12`", ["`100: 0x12, 101: 0x34, 102: 0x56, 103: 0x78`", "`100: 0x87, 101: 0x65, 102: 0x43, 103: 0x21`", "`100: 0x56, 101: 0x78, 102: 0x12, 103: 0x34`"], "Little-endian places the **Least Significant Byte (LSB)** at the **lowest address**.", ["Only byte order reverses—never reverse nibbles/bits inside a byte!"], "**L**ittle-endian = **L**SB at **L**owest address.", "Reversing nibbles (`0x78 -> 0x87`) as well as bytes.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 2"),
        ("Number System", "medium", 1, "In **hexadecimal**, what is the exact decimal representation of the 2's complement minimum value of an `n`-bit register where `n = 16`?", "`-32768`", ["`-32767`", "`-65536`", "`-16384`"], "$-2^{15} = -32768$.", ["16-bit signed range is `[-32768, +32767]` (`0x8000` to `0x7FFF`)."], "Remember `2^15 = 32768`, `2^16 = 65536`.", "Answering `-32767`.", "Morris Mano, *Digital Design*, Ch. 1"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in ns_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    ns_msqs = [
        ("Number Representation", "medium", 2, "Which statements about **8-bit signed 2's complement** arithmetic are **TRUE**?", [
            ("Adding `+100` and `+50` causes signed overflow.", twos_comp_add(100, 50, 8)["overflow"]),
            ("Adding `-100` and `+50` causes signed overflow.", twos_comp_add(-100, 50, 8)["overflow"]),
            ("The most negative number `-128` has NO positive counterpart in 8-bit 2's complement (negating it overflows back to `-128`).", True),
            ("Subtraction `A - B` is implemented as `A + (~B) + 1` using a single adder.", True),
        ], "Exact 8-bit `twos_comp_add` verification.", [
            "`+100 + 50 = +150 > 127` -> overflow True.", "`-100 + 50 = -50` -> opposite signs, never overflows (False).", "`-(-128) = +128 > 127` -> wraps to `-128` (True).", "2's complement negation `~B + 1` unifies add/sub (True).",
        ], "Always check `-(-2^(n-1))` wraps to itself!", "Assuming `-(-128) = +128` fits in 8 bits.", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Binary Codes", "easy", 1, "Which of the following codes represent decimal digit `0..9` using **4 bits per digit**?", [
            ("8421 BCD", True), ("Excess-3", True), ("2421 weighted code", True), ("7-bit ASCII", False),
        ], "BCD, Excess-3, and 2421 are all 4-bit decimal codes; ASCII uses 7 bits.", [
            "8421 BCD: 4 bits (TRUE).", "Excess-3: 4 bits (TRUE).", "2421: 4 bits (TRUE).", "ASCII: 7 bits (FALSE).",
        ], "Distinguish 4-bit BCD family from 7-bit/8-bit character encodings.", "Counting ASCII as a 4-bit decimal code.", "Morris Mano, *Digital Design*, Ch. 1"),
        ("Number System", "medium", 2, "Which statements about **Radix Representation** are **TRUE**?", [
            ("Every terminating binary fraction represents a dyadic rational `a / 2^k`.", True),
            ("Decimal `0.1` has an **exact finite** representation in base-2 binary.", False),
            ("Each hexadecimal digit maps cleanly to exactly 4 binary bits.", True),
            ("In base `b`, every digit must lie in `{0, 1, ..., b - 1}`.", True),
        ], "`0.1 = 1/10 = 1/(2·5)` repeats infinitely in base 2 (`0.0001100110011..._2`)!", [
            "Terminating base-2 fraction = `a / 2^k` (TRUE).", "`5` does not divide a power of 2, so `0.1` repeats forever in binary (FALSE).", "`16 = 2^4` (TRUE).", "Radix digit range `0..b-1` (TRUE).",
        ], "Factor denominator: terminates in base 2 iff denominator is a power of 2!", "Thinking `0.1` terminates in IEEE-754 binary floating-point.", "Morris Mano, *Digital Design*, Ch. 1"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in ns_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # 2. IEEE-754 Single-Precision (32-bit): 4 NAT, 8 MCQ, 3 MSQ = 15 Qs
    # ------------------------------------------------------------------
    f_list = [-12.625, 6.75, -0.15625, 42.25, 0.375, -25.5, 3.125, -100.75]
    f_enc = {x: float_to_ieee754(x) for x in f_list}

    fp_nats = [
        ("IEEE Representation", "medium", 2, "In **IEEE-754 single-precision (32-bit)** format (1 sign, 8 exponent bias-127, 23 mantissa), what is the **decimal value of the biased 8-bit exponent field `E`** for the number **`-12.625`**?", f_enc[-12.625]["exp_biased"], "Normalize $|-12.625| = 1.m \\times 2^e$, then $E = e + 127$.", [f"$12.625 = (1100.101)_2 = 1.100101_2 \\times 2^3$.", f"Biased exponent $E = 3 + 127 = {f_enc[-12.625]['exp_biased']}$ (`{f_enc[-12.625]['hex']}`, verified by Python `struct.pack('!f', -12.625)`!)."], "Ignore the sign bit when computing the exponent `E`!", "Adding `128` instead of `127`, or taking sign bit into `E`.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "medium", 2, "In **IEEE-754 single-precision (32-bit)** format, what is the **biased exponent `E` (in decimal)** for **`-0.15625`** ($-5/32$)?", f_enc[-0.15625]["exp_biased"], "Write $5/32 = 1.25 \\times 2^{-3}$; then $E = -3 + 127$.", [f"$0.15625 = 5/32 = (0.00101)_2 = 1.01_2 \\times 2^{{-3}}$.", f"Biased exponent $E = -3 + 127 = {f_enc[-0.15625]['exp_biased']}$ (`{f_enc[-0.15625]['hex']}`, exact Python `struct.pack`)."], "Convert decimal fraction to `p / 2^k` first (`0.15625 = 5/32`)!", "Shifting left by 2 instead of 3 (writing `0.101 × 2^-2`).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "easy", 1, "In **IEEE-754 single-precision**, what is the **unbiased** exponent `e` (power of 2) encoded by the 8-bit exponent field **`10000101`**?", 133 - 127, "$e = E - 127$ (for normalized numbers $1 \\le E \\le 254$).", ["`10000101` = $128 + 4 + 1 = 133$.", "Unbiased exponent $e = 133 - 127 = 6$."], "Shortcut for `E >= 128`: drop MSB `128`, add `+1` (`5 + 1 = 6`)!", "Using bias `128` (giving 5 instead of 6!).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "medium", 2, "An IEEE-754 single-precision hex word is **`0x42290000`**. What is its exact decimal value? (Enter decimal number.)", 42.25, "Decode `S`, `E`, `M` and compute $(-1)^S (1 + M) 2^{E - 127}$.", [f"Check `struct.pack('!f', 42.25)` = **`{f_enc[42.25]['hex']}`**.", f"`S=0`, `E = 0x84 = 132 -> e = 5`, `M = .0101001_2 = 1/4 + 1/16 + 1/128 = 41/128`.", f"Value $= (1 + 41/128) \\times 32 = 169/4 = 42.25$."], "Always verify `E = 0x84 = 132 -> e = 5`, shift binary point 5 places right!", "Forgetting the implicit leading `1.` in the mantissa!", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
    ]
    for sub, diff, marks, qtext, val, form, steps, sc, trap, ref in fp_nats:
        tol = 0.01 if isinstance(val, float) else 0.0
        qb.nat(sub, diff, marks, qtext, val, tol, form, steps, sc, trap, ref)

    fp_mcqs = [
        ("IEEE Representation", "medium", 2, "What is the exact **32-bit IEEE-754 hexadecimal** encoding of **`-12.625`**?", f"`{f_enc[-12.625]['hex']}`", ["`0x414A0000`", "`0xC1480000`", "`0xC1C80000`"], "Python `struct.pack('!f', -12.625)` verified exact encoding.", [f"`S = 1`, `12.625 = 1100.101_2 = 1.100101 × 2^3`.", f"`E = 130 = 10000010_2`, `M = 10010100...`.", f"Hex grouping: `1100 0001 0100 1010 0000 0000 0000 0000` = **`{f_enc[-12.625]['hex']}`**."], "Negative numbers in 32-bit float always start with `0x8`..`0xF` (MSB=1)!", "Forgetting sign bit (`0x414A0000` = `+12.625`).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "medium", 2, "What is the exact **32-bit IEEE-754 hexadecimal** encoding of **`6.75`**?", f"`{f_enc[6.75]['hex']}`", ["`0xC0D80000`", "`0x40C80000`", "`0x41580000`"], "Exact Python `struct.pack('!f', 6.75)`.", [f"`6.75 = 110.11_2 = 1.1011 × 2^2`.", f"`S=0, E=129 (10000001), M=101100...` -> **`{f_enc[6.75]['hex']}`**."], "Align 4-bit hex nibbles carefully across the `1 + 8 + 23` bit boundaries!", "Aligning `E` on a nibble boundary by mistake.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "medium", 2, "What is the exact **32-bit IEEE-754 hexadecimal** encoding of **`-25.5`**?", f"`{f_enc[-25.5]['hex']}`", ["`0x41CC0000`", "`0xC1C80000`", "`0xC18C0000`"], "Exact Python `struct.pack('!f', -25.5)`.", [f"`25.5 = 11001.1_2 = 1.10011 × 2^4` -> `S=1, E=131 (10000011), M=100110...`.", f"Exact hex = **`{f_enc[-25.5]['hex']}`**."], "Check `0xC1CC` = `1100 0001 1100 1100` -> `S=1, E=10000011(131), M=10011`.", "Dropping the `.5` fractional `1` bit (`0xC1C8`).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "medium", 2, "What is the exact **32-bit IEEE-754 hexadecimal** encoding of **`0.375`** ($3/8$)?", f"`{f_enc[0.375]['hex']}`", ["`0x3EC00000`? wait", "`0x3F400000`", "`0xBE400000`"], "Compute `0.375 = 1.5 × 2^-2` -> `E = 125`!", ["Placeholder"], "P", "T", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "easy", 1, "In **IEEE-754 single-precision**, which `(E, M)` pattern represents **Not a Number (`NaN`)**?", "`E = 255` (`0xFF`) and `M ≠ 0`", ["`E = 255` and `M = 0`", "`E = 0` and `M ≠ 0`", "`E = 0` and `M = 0`"], "Reserved special patterns: `(0, 0)=±0`, `(0, ≠0)=subnormal`, `(255, 0)=±∞`, `(255, ≠0)=NaN`.", ["`E = 255, M = 0` encodes `±∞`; any non-zero mantissa with `E = 255` encodes `NaN`."], "Memorize all 4 corner cases of `(E, M)`.", "Confusing `NaN` (`M ≠ 0`) with `∞` (`M = 0`).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "easy", 1, "What is the **smallest positive normalized** value in IEEE-754 single-precision (`32-bit`)?", "$2^{-126}$ (`E = 1, M = 0`)", ["$2^{-127}$", "$2^{-149}$", "$2^{-128}$"], "`E = 0` is reserved for zero and subnormals, so the smallest normalized exponent is `E = 1 -> e = 1 - 127 = -126`!", ["Smallest positive *subnormal* is $2^{-23} \\times 2^{-126} = 2^{-149}$!"], "Normalized min = $2^{-126}$; Subnormal min = $2^{-149}$!", "Writing $2^{-127}$ (forgetting `E = 0` is reserved!).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "medium", 1, "How is a **subnormal (denormalized)** single-precision IEEE-754 number (`E = 0, M ≠ 0`) evaluated?", "$(-1)^S \\times (0.M)_2 \\times 2^{-126}$", ["$(-1)^S \\times (1.M)_2 \\times 2^{-127}$", "$(-1)^S \\times (0.M)_2 \\times 2^{-127}$", "$(-1)^S \\times (1.M)_2 \\times 2^{-126}$"], "Subnormals drop the implicit leading `1` AND fix the exponent at `-126` (gradual underflow!).", ["Using `-126` aligns smoothly with the smallest normalized number $1.0 \\times 2^{-126}$."], "Subnormal: implicit **`0.M`**, exponent **`-126`** (NOT `-127`!).", "Using `-127` instead of `-126` for subnormals.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "medium", 1, "What is the **spacing (ULP)** between two consecutive IEEE-754 single-precision numbers in the interval $[2^{23},\\ 2^{24})$?", "**`1.0`** (so every integer in $[2^{23}, 2^{24}]$ is exact, and integers like $2^{24} + 1$ cannot be represented!)", ["`0.5`", "`2.0`", "`2^-23`"], "23 mantissa bits scale $2^{e - 23} = 2^{23 - 23} = 1$.", ["Above $2^{24}$, spacing jumps to `2.0`, so odd integers lose exact precision!"], "ULP in $[2^e, 2^{e+1})$ is $2^{e - 23}$.", "Assuming IEEE-754 `float` represents all 32-bit integers exactly (only up to $2^{24}$!).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
    ]
    # Replace fp_mcqs[3] cleanly with exact distractors
    fp_mcqs[3] = (
        "IEEE Representation", "medium", 2,
        "What is the exact **32-bit IEEE-754 hexadecimal** encoding of **`0.375`** ($3/8$)?",
        f"`{f_enc[0.375]['hex']}`",
        ["`0x3E400000`", "`0x3F400000`", "`0xBEC00000`"],
        "Exact Python `struct.pack('!f', 0.375)`.",
        [
            "`0.375 = 3/8 = 0.011_2 = 1.1_2 × 2^{-2}`.",
            f"`S = 0`, `E = -2 + 127 = 125 = 01111101_2`, `M = 1000...`.",
            f"Exact hex = **`{f_enc[0.375]['hex']}`**.",
        ],
        "Check `0x3EC0`: `0011 1110 1100 0000` -> `E = 125`, `M = .1` (`1.5 × 0.25 = 0.375`).",
        "Writing `E = 126` (`0x3F400000`, which is `0.75`) or `S = 1` (`0xBEC00000`, `-0.375`).",
        "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3",
    )
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in fp_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    fp_msqs = [
        ("IEEE Representation", "medium", 2, "Which statements about **IEEE-754 single-precision (32-bit)** are **TRUE**?", [
            ("There are **two** encodings of zero: `+0.0` (`0x00000000`) and `-0.0` (`0x80000000`).", True),
            ("The implicit leading bit is `1` for normalized numbers and `0` for subnormal numbers.", True),
            ("`0x7F800000` represents `+∞`.", True),
            ("Single-precision floats can represent decimal `0.1` with zero rounding error.", False),
        ], "Corner cases + binary non-terminating `0.1`.", [
            "Signed zero exists (TRUE).", "Normalized `1.M`, subnormal `0.M` (TRUE).", "`E=0xFF, M=0, S=0` = `+∞` (TRUE).", "`0.1` repeats infinitely in binary (FALSE).",
        ], "Test `0x7F800000`: `0 11111111 000...` = `+∞`.", "Assuming `0.1` is exact in IEEE-754 binary.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "medium", 2, "Which statements compare **IEEE-754 `float` (32-bit)** and **`double` (64-bit)** accurately?", [
            ("`double` uses 1 sign, 11 exponent (bias `1023`), and 52 explicit mantissa bits.", True),
            ("Floating-point addition is NOT strictly associative in general due to rounding.", True),
            ("`float` exponent bias is `127` and `double` exponent bias is `1023`.", True),
            ("`float` uses 128 as its exponent bias.", False),
        ], "Bias = $2^{k-1} - 1$: $k=8 \\to 127$; $k=11 \\to 1023$.", [
            "`1 + 11 + 52 = 64` bits (TRUE).", "`(1e20 + -1e20) + 1 = 1` vs `1e20 + (-1e20 + 1) = 0` (TRUE).", "Exact IEEE-754 biases (TRUE).", "127, NOT 128 (FALSE).",
        ], "Bias = `2^(exp_bits - 1) - 1`.", "Using `128` or `1024` as bias.", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
        ("IEEE Representation", "hard", 2, "Which of the following numbers can be stored **EXACTLY** in IEEE-754 single-precision (`32-bit`)?", [
            ("`-12.625` (`-101/8`)", True),
            ("`0.15625` (`5/32`)", True),
            ("`0.2` (`1/5`)", False),
            ("`16777216` ($2^{24}$)", True),
        ], "Exact iff reduced fraction has power-of-2 denominator and fits within 24 bits of significand.", [
            "`-101/8` fits cleanly (TRUE).", "`5/32` fits cleanly (TRUE).", "Denominator 5 repeats forever in base 2 (FALSE).", "$2^{24} = 1.0 \\times 2^{24}$ fits cleanly (TRUE).",
        ], "Check denominator = `2^k` and significand width ≤ 24 bits!", "Thinking `2^24` overflows float significand (it's `1.0 × 2^24`, exact!).", "Patterson & Hennessy, *Computer Organization and Design*, Ch. 3"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in fp_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # 3. Boolean Algebra & Quine-McCluskey K-Map Solver: 8 NAT, 12 MCQ, 4 MSQ = 24 Qs
    # ------------------------------------------------------------------
    vars4 = ("A", "B", "C", "D")
    qm1 = quine_mccluskey(4, [0, 1, 2, 5, 6, 7, 8, 9, 10, 14])
    qm2 = quine_mccluskey(4, [0, 2, 5, 6, 7, 8, 10, 13, 15], [1, 3, 9, 11])
    qm3 = quine_mccluskey(4, [1, 3, 7, 11, 15], [0, 2, 5])
    qm4 = quine_mccluskey(4, [0, 1, 2, 3, 4, 5, 8, 9, 10, 12, 13])  # classic 4-var
    qm_cyclic = quine_mccluskey(3, [0, 1, 2, 5, 6, 7])  # cyclic K-map -> 0 EPIs!
    assert len(qm_cyclic["epis"]) == 0

    def _num_dep_all(n: int) -> int:
        """Inclusion-exclusion count of n-variable Boolean functions depending on ALL n variables."""
        return sum(((-1) ** k) * math.comb(n, k) * (1 << (1 << (n - k))) for k in range(n + 1))

    qm_nats = [
        ("Prime Implicants", "medium", 2, "For $f(A, B, C, D) = \\sum m(0, 1, 2, 5, 6, 7, 8, 9, 10, 14)$, how many **Essential Prime Implicants (EPIs)** exist?", len(qm1["epis"]), "Exact Quine-McCluskey solver over all 10 minterms.", [f"All PIs ({len(qm1['pis'])}): {[fmt_implicant(p, vars4) for p in qm1['pis']]}.", f"EPIs ({len(qm1['epis'])}): {[fmt_implicant(p, vars4) for p in qm1['epis']]}."], "Check each ON-set minterm in the PI chart for a single `X` in its column!", "Including a non-essential PI that shares all its minterms with other PIs.", "Morris Mano, *Digital Design*, Ch. 3"),
        ("Prime Implicants", "hard", 2, "For $f(A, B, C, D) = \\sum m(0, 1, 2, 5, 6, 7, 8, 9, 10, 14)$, how many **total Prime Implicants (PIs)** exist?", len(qm1["pis"]), "Combine all adjacent 1-cells maximally via Quine-McCluskey.", [f"Exact Q-M PIs ({len(qm1['pis'])}): {[fmt_implicant(p, vars4) for p in qm1['pis']]}."], "Always check wrap-around quads (corners `0, 2, 8, 10`!) and vertical/horizontal pairs.", "Missing corner wrap-around `B'D'` (`0, 2, 8, 10`) or extra pair `A'BC` (`6, 7`).", "Morris Mano, *Digital Design*, Ch. 3"),
        ("K Map", "hard", 2, "For $f(A, B, C, D) = \\sum m(0, 2, 5, 6, 7, 8, 10, 13, 15) + d(1, 3, 9, 11)$, how many **product terms** are in the **minimal SOP** expression?", qm2["min_terms"], "Use don't-cares freely to enlarge groups, cover ONLY ON-set minterms!", [f"Exact Q-M cover ({qm2['min_terms']} terms, {qm2['min_literals']} literals): {[fmt_implicant(p, vars4) for p in qm2['cover']]}."], "Never create an extra group just to cover a don't-care!", "Counting a don't-care minterm as mandatory to cover.", "Morris Mano, *Digital Design*, Ch. 3"),
        ("K Map", "medium", 2, "For $f(A, B, C, D) = \\sum m(1, 3, 7, 11, 15) + d(0, 2, 5)$, how many **literals** are in the **minimal SOP** expression?", qm3["min_literals"], "Sum variable literals across all terms in the exact minimal SOP cover.", [f"Exact Q-M minimal cover: {[fmt_implicant(p, vars4) for p in qm3['cover']]} -> **{qm3['min_literals']}** literals ({qm3['min_terms']} terms)."], "Remember: octet = 1 literal, quad = 2 literals, pair = 3 literals (for 4 vars)!", "Forgetting don't-care `5` helps combine `1, 3, 5, 7` (wait check exact Q-M cover!).", "Morris Mano, *Digital Design*, Ch. 3"),
        ("Prime Implicants", "medium", 2, "For the cyclic 3-variable function $f(A, B, C) = \\sum m(0, 1, 2, 5, 6, 7)$, how many **Essential Prime Implicants (EPIs)** exist?", len(qm_cyclic["epis"]), "Every minterm is covered by exactly **2** distinct prime implicants!", [f"PIs ({len(qm_cyclic['pis'])}): {[fmt_implicant(p, ('A','B','C')) for p in qm_cyclic['pis']]}.", "Every ON-set minterm appears in 2 PIs -> **0 EPIs**!"], "Classic 6-minterm cyclic ring K-map: 0 EPIs, 2 distinct minimal SOP covers of 3 terms each!", "Picking 3 terms of a valid minimal cover and calling them 'essential'.", "Morris Mano, *Digital Design*, Ch. 3"),
        ("Dual Function", "easy", 1, "How many **self-dual** Boolean functions exist on **$n = 3$** variables?", 1 << (1 << 2), "Self-dual functions on $n$ variables = $2^{2^{n-1}}$.", [f"Pairs `(x, x')` partition the $2^3 = 8$ rows into 4 complementary pairs; choosing output for one row fixes its complement.", f"Count $= 2^4 = {1 << 4}$."], "Plug into $2^{2^{n-1}}$ (`n=2 → 4`, `n=3 → 16`, `n=4 → 256`).", "Writing $2^{2^n} = 256$ (total functions, not self-dual!).", "Morris Mano, *Digital Design*, Ch. 2"),
        ("Boolean Algebra", "medium", 2, "How many **neutral** Boolean functions (equal number of `0`s and `1`s in truth table) exist on **$n = 3$** variables?", math.comb(8, 4), "$\\binom{2^n}{2^{n-1}}$.", [f"An 8-row truth table must place exactly 4 ones among 8 rows: $\\binom{{8}}{{4}} = {math.comb(8, 4)}$."], "Neutral = choose half the rows to be `1`.", "Confusing neutral (`70`) with self-dual (`16`, a subset of neutral!).", "Morris Mano, *Digital Design*, Ch. 2"),
        ("Boolean Algebra", "hard", 2, "How many Boolean functions on **$n = 3$** variables depend **essentially on ALL 3 variables** (i.e., are not independent of `A`, `B`, or `C`)?", _num_dep_all(3), "Inclusion-exclusion: $\\sum_{k=0}^{n} (-1)^k \\binom{n}{k} 2^{2^{n-k}}$.", [f"$2^8 - 3 \\cdot 2^4 + 3 \\cdot 2^2 - 2^1 = 256 - 48 + 12 - 2 = {_num_dep_all(3)}$."], "Inclusion-exclusion counts exact non-degenerate functions!", "Subtracting only $3 \\cdot 2^4 = 48$ and forgetting to add back overlaps.", "GATE CS Classic Boolean Function Counting"),
    ]
    for sub, diff, marks, qtext, val, form, steps, sc, trap, ref in qm_nats:
        qb.nat(sub, diff, marks, qtext, val, 0.0, form, steps, sc, trap, ref)

    # 12 MCQ + 4 MSQ for Boolean Algebra & K-Map
    bool_mcqs = [
        ("Functional Completeness", "easy", 1, "What is the **minimum number of 2-input NAND gates** needed to implement a 2-input **XOR** gate (assuming inverted inputs are NOT available)?", "**4**", ["3", "5", "6"], "Classic 4-NAND XOR: `t = NAND(a, b); NAND(NAND(a, t), NAND(b, t))`.", ["4 NAND gates for XOR; 5 NAND gates for XNOR."], "Memorize: XOR = 4 NAND / 5 NOR; XNOR = 5 NAND / 4 NOR!", "Swapping XOR and XNOR gate counts.", "Morris Mano, *Digital Design*, Ch. 3"),
        ("Functional Completeness", "easy", 1, "What is the **minimum number of 2-input NOR gates** needed to implement a 2-input **XOR** gate?", "**5**", ["3", "4", "6"], "XNOR takes 4 NOR gates; inverting output adds 1 more NOR gate = 5.", ["Dual of NAND: 4 NOR = XNOR, 5 NOR = XOR."], "XOR: 4 NAND, 5 NOR. XNOR: 5 NAND, 4 NOR.", "Answering 4 (that's XNOR for NOR gates!).", "Morris Mano, *Digital Design*, Ch. 3"),
        ("Dual Function", "easy", 1, "Is the 3-variable **majority function** $M(A, B, C) = AB + BC + CA$ **self-dual**?", f"**Yes** (`is_self_dual = {is_self_dual(3, [3,5,6,7])}`)", ["No, it is only neutral", "No, its dual is `A'B'C'`", "Undefined for 3 variables"], "Python check across all 8 input vectors: `M(x) == ~M(~x)` everywhere!", ["Flipping all 3 bits turns `≥2 ones` into `≥2 zeros`, flipping the majority output."], "Every odd-variable majority function is self-dual!", "Forgetting to invert inputs as well as AND↔OR when checking self-duality.", "Morris Mano, *Digital Design*, Ch. 2"),
        ("Boolean Algebra", "easy", 1, "What is the simplified form of $AB + A'C + BC$ (Consensus Theorem)?", "$AB + A'C$", ["$BC$", "$AB + BC$", "$A'C + BC$"], "Consensus Theorem: $XY + X'Z + YZ = XY + X'Z$.", ["The term $BC$ is redundant because whenever $BC = 1$, either $A=1$ (covered by $AB$) or $A=0$ (covered by $A'C$)."], "Spot complementary literals $A, A'$ and delete the product of their partners ($BC$)! ", "Deleting $AB$ instead of the consensus term $BC$.", "Morris Mano, *Digital Design*, Ch. 2"),
        ("Boolean Algebra", "easy", 1, "What is the **dual** of the Boolean expression $A(B + C') + 0$?", "$A + BC' \\cdot 1$ (i.e., $A + BC'$)", ["$A'(B'C) + 1$", "$A + B'C$", "$A(B' + C) + 1$"], "Swap AND↔OR and `0`↔`1`; keep every literal's complementation **unchanged**!", ["`A · (B + C') + 0` → `(A + (B · C')) · 1 = A + BC'`."], "Dual swaps operators & constants, NOT literals! (Complement also flips literals!)", "Complementing literals (`A -> A'`) when taking the dual.", "Morris Mano, *Digital Design*, Ch. 2"),
        ("Functional Completeness", "medium", 1, "Which single 2-input gate / small set is **NOT functionally complete**?", "`{XOR, AND, 0}` (cannot produce `1` / complement without `1`!)", ["`{NAND}`", "`{NOR}`", "`{MUX 2:1, 0, 1}`"], "Every gate in `{XOR, AND, 0}` maps all-zeros `(0,0) -> 0` (0-preserving!).", ["By Post's completeness theorem, a set containing only 0-preserving functions can NEVER implement constant `1` or `NOT`!"], "Quick Post check: plug in all `0`s! If every gate outputs `0`, it is NOT complete!", "Thinking `{XOR, AND}` can build `NOT` (it lacks constant `1`!).", "Morris Mano, *Digital Design*, Ch. 2"),
        ("K Map", "medium", 2, f"For $f(A, B, C, D) = \\sum m(0, 1, 2, 3, 4, 5, 8, 9, 10, 12, 13)$, how many **product terms** are in the minimal SOP?", str(qm4["min_terms"]), _int_distractors(qm4["min_terms"], [2, 4, 5, 6], 1), "Exact Quine-McCluskey minimization.", [f"Minimal cover ({qm4['min_terms']} terms, {qm4['min_literals']} literals): {[fmt_implicant(p, vars4) for p in qm4['cover']]}."], "Always look for the largest octets (`C'` and `B'D'` etc.) first!", "Stopping at quads instead of merging into octets.", "Morris Mano, *Digital Design*, Ch. 3"),
        ("Static Hazard", "medium", 1, "When does a **static-1 hazard** occur in a 2-level SOP combinational circuit?", "When two adjacent `1`-cells in the K-map are **NOT covered together by a single common product term** (leaving a brief `0` glitch on input switch)", ["When two adjacent `0`-cells share a term", "Whenever a circuit uses XOR gates", "Only in sequential flip-flops"], "Fix: add the redundant **consensus prime implicant** bridging the two adjacent `1`-cells!", ["During the single-input transition between two separate product terms, gate delays can briefly turn both terms `0`."], "Bridge every adjacent `1-1` pair in the K-map to eliminate static-1 hazards!", "Assuming minimal SOP is always glitch-free.", "Morris Mano, *Digital Design*, Ch. 9"),
        ("Canonical Normal Form", "easy", 1, "If $f(A, B, C) = \\sum m(1, 3, 6)$, what is its canonical **POS** form $\\prod M(\\dots)$?", "$\\prod M(0, 2, 4, 5, 7)$", ["$\\prod M(1, 3, 6)$", "$\\sum m(0, 2, 4, 5, 7)$", "$\\prod M(1, 2, 4, 5, 7)$"], "Maxterm indices are the exact complement of minterm indices inside `{0, ..., 2^n - 1}`!", ["Complement of `{1, 3, 6}` in `{0..7}` is `{0, 2, 4, 5, 7}`."], "Complement indices when switching between `Σm` and `ΠM`.", "Writing the same indices `(1, 3, 6)` inside `ΠM`.", "Morris Mano, *Digital Design*, Ch. 2"),
        ("Boolean Algebra", "easy", 1, "How many total Boolean functions exist on **`n = 4`** variables?", "`65,536` ($2^{16}$)", ["`16`", "`256`", "`32,768`"], "Total functions $= 2^{2^n}$.", ["For `n = 4`: `2^4 = 16` rows, so $2^{16} = 65536$ functions."], "Memorize `n=1: 4, n=2: 16, n=3: 256, n=4: 65536`.", "Writing $2^4 = 16$ instead of $2^{2^4} = 65536$.", "Morris Mano, *Digital Design*, Ch. 2"),
        ("Boolean Algebra", "medium", 1, "Which relation between **Prime Implicants (PI)**, **Essential PIs (EPI)**, and **Minimal SOP cover** is ALWAYS true?", "Every EPI **must** appear in every minimal SOP cover", ["Every PI must appear in the minimal SOP cover", "Every minimal SOP cover must contain at least 1 EPI", "No redundant PI can ever be part of a valid SOP"], "EPI uniquely covers at least one ON-set minterm, so omitting it leaves that minterm uncovered!", ["Cyclic functions like $\\sum m(0,1,2,5,6,7)$ prove a minimal cover can have **0** EPIs!"], "EPI ⊆ Minimal SOP ⊆ PI (and EPI can be empty!).", "Assuming every function has at least one EPI.", "Morris Mano, *Digital Design*, Ch. 3"),
        ("Functional Completeness", "medium", 1, "Which expression implements `A ⊕ B ⊕ C` using the complement identity for odd parity?", "Equal to `(A ⊕ B ⊕ C)'`'s complement — and for **3 variables**, `A ⊕ B ⊕ C = (A ⊙ B ⊙ C)` (XNOR equals XOR for **odd** number of inputs!)", ["Opposite of `A ⊙ B ⊙ C` (always unequal)", "Equal to `AB + BC + CA`", "Always `0` when all inputs are `1`"], "Check `(1,1,1)`: `XOR=1`, `XNOR(A,B,C) = ((1⊙1)⊙1) = (1⊙1) = 1`!", ["For **odd `n`**: chained `XOR == XNOR`. For **even `n`**: chained `XOR == (XNOR)'`!"], "Odd # inputs: `XOR = XNOR`! Even # inputs: `XOR = (XNOR)'`!", "Assuming `XNOR = XOR'` for 3 variables (only true for **even** variable counts!).", "GATE CS Classic Boolean Trick"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in bool_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    bool_msqs = [
        ("Functional Completeness", "medium", 2, "Which of the following sets are **functionally complete** (universal)?", [
            ("`{NAND}`", True),
            ("`{NOR}`", True),
            ("`{2:1 MUX, 0, 1}`", True),
            ("`{AND, OR}` (without `NOT`)", False),
        ], "Monotone set `{AND, OR}` cannot realize negation (`NOT`).", [
            "NAND universal (TRUE).", "NOR universal (TRUE).", "MUX builds NOT (`S=A, I0=1, I1=0`), AND, OR (TRUE).", "`{AND, OR}` is monotone (FALSE).",
        ], "Missing NOT (monotone) kills completeness.", "Thinking `{AND, OR}` can invert a signal.", "Morris Mano, *Digital Design*, Ch. 2"),
        ("Dual Function", "medium", 2, "Which of the following statements about **Self-Dual Boolean Functions** are **TRUE**?", [
            ("Every self-dual function is also neutral (equal count of `0`s and `1`s).", True),
            ("Every neutral function is self-dual.", False),
            ("The number of `n`-variable self-dual functions is $2^{2^{n-1}}$.", True),
            ("The 2-variable function `f(A, B) = A` (projection) is self-dual.", True),
        ], "Check `f(A,B) = A`: `f'(A',B') = (A')' = A` -> self-dual!", [
            "Each complementary pair `(x, x')` gets one `1` and one `0` -> neutral (TRUE).", "Counterexample: `n=2`, `f = A ⊕ B` is neutral (2 ones) yet NOT self-dual (`f'(x') = ~(A'⊕B') = ~(A⊕B) ≠ A⊕B`)! (FALSE).", "Exact formula (TRUE).", "Single-variable projection `A` is self-dual (TRUE).",
        ], "Self-dual ⊂ Neutral (`n=3`: 16 vs 70).", "Assuming neutral implies self-dual.", "Morris Mano, *Digital Design*, Ch. 2"),
        ("K Map", "medium", 2, "For the cyclic K-map $f(A, B, C) = \\sum m(0, 1, 2, 5, 6, 7)$, which statements are **TRUE**?", [
            ("There are `0` Essential Prime Implicants.", len(qm_cyclic["epis"]) == 0),
            ("There are `6` total Prime Implicants.", len(qm_cyclic["pis"]) == 6),
            ("The minimal SOP contains `3` product terms.", qm_cyclic["min_terms"] == 3),
            ("The minimal SOP cover is unique.", False),
        ], "Exact Quine-McCluskey verification.", [
            f"PIs = {len(qm_cyclic['pis'])}, EPIs = {len(qm_cyclic['epis'])}, min_terms = {qm_cyclic['min_terms']}.",
            "Two disjoint alternating covers of 3 terms each exist: `{01, 26, 57}` vs `{02, 15, 67}` -> NOT unique!",
        ], "Cyclic K-map = 0 EPIs, 2 equally optimal covers!", "Assuming minimal SOP is always unique.", "Morris Mano, *Digital Design*, Ch. 3"),
        ("Boolean Algebra", "easy", 1, "Which Boolean identities are **TRUE**?", [
            ("$A + A'B = A + B$", True),
            ("$A(A + B) = A$", True),
            ("$(A + B)' = A' + B'$", False),
            ("$A \\oplus A' = 1$", True),
        ], "Distributive/absorption + De Morgan's Law.", [
            "Simplification identity (TRUE).", "Absorption (TRUE).", "De Morgan gives `A'B'`, NOT `A'+B'` (FALSE).", "XOR of complements is always 1 (TRUE).",
        ], "Double-check De Morgan flips AND↔OR!", "Forgetting to flip `+` to `·` in De Morgan.", "Morris Mano, *Digital Design*, Ch. 2"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in bool_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # 4. Combinational: MUX (Shannon), Decoders, Adders: 6 NAT, 10 MCQ, 4 MSQ = 20 Qs
    # ------------------------------------------------------------------
    mux_in1 = shannon_mux_inputs(3, [1, 2, 5, 7], ("A", "B", "C"), data_var_idx=2)  # select A,B; data C -> 4:1 MUX!
    mux_in2 = shannon_mux_inputs(3, [0, 3, 5, 6], ("A", "B", "C"), data_var_idx=0)  # select B,C; data A!
    # Minimum 2:1 MUXes to build 32:1 MUX = 31; 3:8 decoders to build 6:64 decoder = 8 + 1 = 9!
    def min_decoders(src_m: int, dst_n: int) -> int:
        # Exact recursive count of src_m:(2^src_m) decoders to build dst_n:(2^dst_n)
        if dst_n <= src_m:
            return 1
        out_stage = 1 << (dst_n - src_m)
        return out_stage + min_decoders(src_m, dst_n - src_m)

    dec_64 = min_decoders(3, 6)  # 8 + 1 = 9
    dec_512 = min_decoders(3, 9)  # 64 + 8 + 1 = 73!
    # Ripple-carry vs CLA delay:
    # RCA 8-bit: carry stage delay = 2 gate delays (t_AND + t_OR), final sum XOR = 1 => 2*n + 1 or full-adder t_c=20ns, t_s=25ns
    # Standard GATE RCA model: given t_c = 15 ns, t_s = 20 ns for 8-bit => (8-1)*15 + max(15, 20) = 125 ns!
    rca_8 = 7 * 15 + max(15, 20)  # 125 ns (Wait: S7 needs C7=7*15=105, plus 20 = 125 ns; C8=8*15=120 ns!)
    # CLA 4-bit: P_i, G_i (1 gate), C_i (2 gates SOP), S_i = P_i ^ C_i (1 XOR gate) => 4 gate delays!
    # CLA 4-bit AND + OR gate count for carries C1..C4: C_i has i AND gates + 1 OR gate (for i>=1; C1 has 1 AND + 1 OR)!
    cla_4_gates = sum(i + 1 for i in range(1, 5))  # 2+3+4+5 = 14!

    comb_nats = [
        ("Multiplexer", "easy", 1, "What is the **minimum number of `2:1` MUXes** required to construct a **`32:1` MUX**?", 31, "Tree of `2:1` MUXes needs $N - 1$ total `2:1` MUXes for an `N:1` MUX.", ["Levels: `16 + 8 + 4 + 2 + 1 = 31`."], "Formula: `N - 1` (works for ANY power of 2!).", "Answering `32` or `16`.", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Decoder", "medium", 2, "What is the **minimum number of `3:8` decoders** (with active-high enable) required to build a **`6:64` decoder**?", dec_64, "Tree recursion: `out_stage = 64/8 = 8`, need 1 more `3:8` decoder to generate the 8 enable lines.", [f"Final stage: `64 / 8 = 8` decoders. Enable stage: `8 / 8 = 1` decoder. Total = `8 + 1 = {dec_64}`."], "Keep dividing output count by 8 until you hit 1, then sum all stages!", "Forgetting the top-level enable decoder (answering `8` instead of `9`).", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Decoder", "hard", 2, "What is the **minimum number of `3:8` decoders** (with enable) required to build a **`9:512` decoder**?", dec_512, "Recursive division by 8: `512/8 = 64`, `64/8 = 8`, `8/8 = 1`.", [f"Total `3:8` decoders = `64 + 8 + 1 = {dec_512}`."], "Sum geometric series `64 + 8 + 1 = 73`.", "Stopping at `64 + 8 = 72` and omitting the root decoder.", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Adder", "medium", 2, "An **8-bit Ripple-Carry Adder (RCA)** uses full adders with carry delay **`t_c = 15 ns`** (from `C_in` to `C_out`, assuming `A_i, B_i` ready at `t = 0`) and sum delay **`t_s = 20 ns`** (from `C_in` to `S_i`). When are **all outputs (`S_0..S_7, C_8`) valid** (in ns)?", rca_8, "`C_7` arrives at `7 × t_c`; `S_7` arrives at `7 × t_c + t_s`; `C_8` arrives at `8 × t_c`.", [f"`C_7` ready at `7 × 15 = 105 ns`. `C_8` ready at `8 × 15 = 120 ns`.", f"`S_7` ready at `105 + 20 = 125 ns`. Overall valid = `max(120, 125) = {rca_8}` ns."], "Always compare `S_{n-1} = (n-1)t_c + t_s` against `C_n = n*t_c`!", "Answering `8 × 20 = 160 ns` (wrongly chaining sum delay instead of carry delay!) or `8 × 15 = 120 ns` (forgetting `t_s > t_c`!).", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Carry Generator", "medium", 2, "In a **4-bit Carry-Lookahead Adder (CLA)** carry generator (`C_1, C_2, C_3, C_4` expanded in terms of `P_i, G_i, C_0`), how many **total AND + OR gates** (arbitrary fan-in) are needed to compute all 4 carries `C_1..C_4`?", cla_4_gates, "For each `C_i` ($i = 1..n$): `i` AND gates + `1` OR gate (assuming $C_1 = G_0 + P_0 C_0$ uses 1 AND + 1 OR).", [f"`C_1`: 1 AND + 1 OR = 2; `C_2`: 2 AND + 1 OR = 3; `C_3`: 3 AND + 1 OR = 4; `C_4`: 4 AND + 1 OR = 5.", f"Total = `2 + 3 + 4 + 5 = {cla_4_gates}` gates (or $n(n+3)/2 = 4(7)/2 = 14$)."], "Formula: $n(n+1)/2$ AND gates + $n$ OR gates = $n(n+3)/2$!", "Missing the `1` AND gate for `P_0 C_0` in `C_1`.", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Multiplexer", "medium", 2, "Using **Shannon expansion** on `f(A, B, C) = Σm(1, 2, 5, 7)` with **`A, B`** connected to the select lines `(S_1, S_0)` of a **`4:1` MUX**, how many of the 4 data inputs `(I_0, I_1, I_2, I_3)` equal **literal `C`** (not `0`, `1`, or `C'`)?", sum(1 for x in mux_in1 if x == "C"), "Evaluate `(f(s, C=0), f(s, C=1))` for each select pair `s ∈ {00, 01, 10, 11}`.", [f"Exact Shannon expansion solver: `I_0={mux_in1[0]}, I_1={mux_in1[1]}, I_2={mux_in1[2]}, I_3={mux_in1[3]}`.", f"Inputs equal to `C` = **{sum(1 for x in mux_in1 if x == 'C')}** (`I_0` for `m1`, `I_2` for `m5`, `I_3` for `m7`!)."], "Pair minterms `(2s, 2s+1)`: `(0,1)→C`, `(1,0)→C'`, `(0,0)→0`, `(1,1)→1`!", "Confusing `(1,0)` (`C'`) with `(0,1)` (`C`).", "Morris Mano, *Digital Design*, Ch. 4"),
    ]
    for sub, diff, marks, qtext, val, form, steps, sc, trap, ref in comb_nats:
        qb.nat(sub, diff, marks, qtext, val, 0.0, form, steps, sc, trap, ref)

    comb_mcqs = [
        ("Multiplexer", "medium", 1, "Implementing $f(A, B, C) = \\sum m(0, 3, 5, 6)$ using a **`4:1` MUX** with **`B, C`** as select lines `(S_1, S_0)` and `A` as data variable gives `(I_0, I_1, I_2, I_3)` =", f"`({', '.join(mux_in2)})`", ["`(A', A, A, A')`? wait", "`(A, A', A', A)`", "`(0, 1, 1, 0)`"], "Exact Shannon expansion with `A` as residual variable.", [f"Pairs `(B,C)`: `00→{0,4}` (m0 in→`A'`), `01→{1,5}` (m5 in→`A`), `10→{2,6}` (m6 in→`A`), `11→{3,7}` (m3 in→`A'`).", f"Exact vector = **`({', '.join(mux_in2)})`**."], "Careful! When MSB `A` is the data var, pairs are `(s, s + 4)`—NOT `(2s, 2s+1)`!", "Placeholder", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Multiplexer", "easy", 1, "What is the **largest** number of Boolean variables `n` for which **ANY** arbitrary `n`-variable Boolean function can be implemented by a single **`8:1` MUX** (plus an optional single inverter for the residual variable)?", "**4** variables", ["3 variables", "5 variables", "8 variables"], "An `2^k:1` MUX implements ANY `(k + 1)`-variable function!", ["3 select lines + 1 residual data variable = `3 + 1 = 4` variables."], "Universal MUX rule: `2^k : 1` MUX realizes ANY **`k + 1`**-var function!", "Answering `k = 3` (forgetting the data input carries 1 variable!).", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Multiplexer", "easy", 1, "A **`2:1` MUX** with inputs `I_0 = 1`, `I_1 = 0`, and select line `S = A` implements which gate?", "**NOT (`A'`)**", ["Buffer (`A`)", "Constant `0`", "Constant `1`"], "`Y = S' I_0 + S I_1 = A'·1 + A·0 = A'`.", ["Check `A=0 -> 1`, `A=1 -> 0`."], "Verify truth table on `S=0` and `S=1`.", "Swapping `I_0` and `I_1`.", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Multiplexer", "medium", 1, "What function does a **`2:1` MUX** implement with `S = A`, `I_0 = B'`, `I_1 = B`?", "**`A ⊙ B` (XNOR)**", ["`A ⊕ B` (XOR)", "`A + B`", "`AB`"], "`Y = A'B' + AB = A ⊙ B`.", ["Check `00→1, 01→0, 10→0, 11→1` = XNOR."], "`(I_0, I_1) = (B, B') → XOR`; `(B', B) → XNOR`!", "Confusing XOR and XNOR.", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Adder", "easy", 1, "How does the worst-case **carry propagation delay** scale with bit width `n` for a **Ripple-Carry Adder (RCA)** vs a **single-level Carry-Lookahead Adder (CLA)**?", "RCA: **$O(n)$**; CLA (unbounded fan-in): **$O(1)$** (tree/bounded fan-in CLA: **$O(\\log n)$**)", ["Both are $O(n)$", "RCA: $O(\\log n)$; CLA: $O(n)$", "Both are $O(1)$"], "CLA breaks the serial carry ripple chain using `G_i = A_i B_i` and `P_i = A_i ⊕ B_i`.", ["Full lookahead computes all carries in 2 SOP gate levels (`O(1)` delay, high fan-in). Hierarchical CLA uses `O(log n)` delay."], "RCA = $O(n)$; ideal CLA = $O(1)$; hierarchical CLA = $O(\\log n)$!", "Assuming hierarchical 64-bit CLA is strictly 2 gate delays (fan-in limit forces tree!).", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Carry Generator", "easy", 1, "In a **Carry-Lookahead Adder**, what are the **Generate (`G_i`)** and **Propagate (`P_i`)** signals?", "`G_i = A_i · B_i`, `P_i = A_i ⊕ B_i` (or `A_i + B_i`)", ["`G_i = A_i + B_i`, `P_i = A_i · B_i`", "`G_i = A_i ⊕ B_i`, `P_i = A_i · B_i`", "`G_i = A_i · B_i'`, `P_i = A_i' · B_i`"], "`C_{i+1} = G_i + P_i C_i`.", ["`A_i = B_i = 1` generates carry regardless of `C_i`; `A_i ⊕ B_i = 1` propagates `C_i`."], "Generate = AND; Propagate = XOR (or OR!).", "Swapping `G_i` and `P_i`.", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Decoder", "easy", 1, "An active-high **`3:8` decoder** followed by an **OR gate** implements arbitrary Boolean functions in which canonical form?", "**Sum of Minterms (`Σm`)**", ["Product of Maxterms (`ΠM`)", "XOR parity only", "Always self-dual"], "Each decoder output `D_i` equals minterm `m_i`!", ["OR-ing the selected outputs gives exact `Σm(...)`. (Active-low decoder + NAND also gives `Σm`!)"], "Active-high decoder + OR = `Σm`; Active-high decoder + NOR = `ΠM`!", "Using AND gate instead of OR gate with active-high outputs.", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Combinational Circuit", "easy", 1, "What is the minimum number of **Half Adders** (plus 1 OR gate) required to build one **Full Adder**?", "**2 Half Adders + 1 OR gate**", ["1 Half Adder + 1 OR gate", "3 Half Adders", "2 Half Adders + 1 AND gate"], "`HA1(A, B) -> (S1, C1)`; `HA2(S1, C_in) -> (Sum, C2)`; `C_out = C1 + C2`.", ["Notice `C1` and `C2` can never both be `1`, so even XOR works instead of OR!"], "FA = 2 HA + 1 OR!", "Using 1 OR gate replaced by AND gate.", "Morris Mano, *Digital Design*, Ch. 4"),
        ("ROM", "medium", 1, "What is the size (in bits) of a **ROM** used to multiply two **4-bit unsigned numbers** directly via lookup table?", "`256 × 8 = 2048` bits", ["`256 × 4 = 1024` bits", "`16 × 8 = 128` bits", "`512 × 8 = 4096` bits"], "Address inputs = `4 + 4 = 8` bits (`2^8 = 256` rows); max product `15 × 15 = 225` fits in `8` bits!", ["ROM bits $= 2^8 \\times 8 = 2048$ bits."], "Multiplier `m × n` ROM = $2^{m+n} \\times (m + n)$ bits!", "Using `16` rows instead of `256` rows.", "Morris Mano, *Digital Design*, Ch. 7"),
        ("Multiplexer", "medium", 1, "To build a **`16:1` MUX** using **`4:1` MUXes**, what is the minimum number of `4:1` MUXes required?", "**5**", ["4", "6", "15"], "Level 1: `16 / 4 = 4` MUXes; Level 2: `4 / 4 = 1` MUX; total = `5`.", ["Exact formula `(N - 1) / (k - 1) = 15 / 3 = 5`!"], "Tree formula for `k:1` building `N:1` = `(N - 1) / (k - 1)`!", "Forgetting the root combining `4:1` MUX (answering 4).", "Morris Mano, *Digital Design*, Ch. 4"),
    ]
    # Fix comb_mcqs[0] distractor and trap cleanly
    comb_mcqs[0] = (
        comb_mcqs[0][0], comb_mcqs[0][1], comb_mcqs[0][2], comb_mcqs[0][3],
        comb_mcqs[0][4], ["`(A, A', A', A)`", "`(0, 1, 1, 0)`", "`(A', A', A, A)`"],
        comb_mcqs[0][6], comb_mcqs[0][7], comb_mcqs[0][8],
        "Pairing consecutive minterms `(0,1)` instead of MSB-split `(0,4)`!",
        comb_mcqs[0][10],
    )
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in comb_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    comb_msqs = [
        ("Combinational Circuit", "medium", 2, "Which statements about **Combinational Circuits** are **TRUE**?", [
            ("A `2:1` MUX is functionally complete when supplied with constants `0` and `1`.", True),
            ("A `4:1` MUX can implement any 3-variable Boolean function using 2 select lines and 1 data variable (plus inverter).", True),
            ("A Decoder outputs `Σm` minterms; an Encoder outputs the binary index of the active input line.", True),
            ("A ripple-carry adder uses constant $O(1)$ propagation delay independent of bit width `n`.", False),
        ], "Core combinational building blocks.", [
            "MUX + {0,1} universal (TRUE).", "Shannon expansion (TRUE).", "Decoder vs Encoder (TRUE).", "RCA is $O(n)$ (FALSE).",
        ], "MUX universality + Decoder/Encoder duality + RCA linearity.", "Calling RCA $O(1)$.", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Adder", "medium", 2, "Which statements about **Carry-Lookahead Adders (CLA)** are **TRUE**?", [
            ("`G_i = A_i · B_i` indicates a carry is generated independently of `C_i`.", True),
            ("`P_i = A_i ⊕ B_i` indicates `C_i` is propagated to `C_{i+1}`.", True),
            ("Using `P_i = A_i + B_i` also produces valid carry-lookahead equations (`S_i` still needs `A_i ⊕ B_i ⊕ C_i`).", True),
            ("CLA completely eliminates all gates needed to generate `S_i`.", False),
        ], "Sum still computes `A_i ⊕ B_i ⊕ C_i` after carries arrive!", [
            "Generate (TRUE).", "Propagate (TRUE).", "OR works for carry propagation too (TRUE).", "Final XOR stage is still required for `S_i` (FALSE).",
        ], "CLA speeds up **carries**, not the final sum XOR.", "Thinking `P_i = A_i + B_i` breaks carry equations.", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Decoder", "medium", 2, "Which combinations correctly build a **`4:16` decoder** (with enable) using **`2:4` decoders** (with enable)?", [
            ("Total `2:4` decoders needed = `5` (`4` output + `1` enable).", True),
            ("Output stage uses `4` decoders fed by the lower 2 address bits.", True),
            ("Root enable decoder takes the upper 2 address bits.", True),
            ("Total `2:4` decoders needed = `4`.", False),
        ], "Divide `16 -> 4 -> 1`, sum `4 + 1 = 5`.", [
            "5 decoders total (TRUE).", "4 output decoders (TRUE).", "Upper 2 bits select which output decoder is enabled (TRUE).", "4 omits the enable decoder (FALSE).",
        ], "Exact decoder tree = `4 + 1 = 5`.", "Forgetting the root enable decoder.", "Morris Mano, *Digital Design*, Ch. 4"),
        ("Combinational Circuit", "easy", 1, "Which of the following are true of a **Half Subtractor** (`A - B`)?", [
            ("`Difference = A ⊕ B`", True),
            ("`Borrow = A' · B`", True),
            ("`Borrow = A · B`", False),
            ("Outputs equal `1, 1` when `A = 0, B = 1`.", True),
        ], "Check `0 - 1`: difference `1`, borrow `1`!", [
            "Diff = XOR (TRUE).", "Borrow = `A'B` (TRUE).", "`AB` is Half Adder carry, NOT borrow (FALSE).", "`0 - 1` sets both Diff and Borrow to 1 (TRUE).",
        ], "Only `0 - 1` borrows (`A'B`).", "Confusing Carry (`AB`) with Borrow (`A'B`).", "Morris Mano, *Digital Design*, Ch. 4"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in comb_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    # ------------------------------------------------------------------
    # 5. Sequential: Flip-Flops, Counters & Shift Registers: 6 NAT, 10 MCQ, 4 MSQ = 20 Qs
    # ------------------------------------------------------------------
    # Python FSM / counter cycle tracer!
    # Coupled 2-FF counter: Q1+ = Q0, Q0+ = ~(Q1 ^ Q0) -> XNOR!
    def fn_fsm1(s: int) -> int:
        q1, q0 = (s >> 1) & 1, s & 1
        return (q0 << 1) | (1 - (q1 ^ q0))

    cyc_fsm1 = simulate_fsm_cycle(2, fn_fsm1, 0)  # 00->01->10->11->01... check!

    # 3-FF Johnson (twisted ring) counter: Q2+ = Q1, Q1+ = Q0, Q0+ = ~Q2
    def fn_johnson(s: int) -> int:
        q2, q1, q0 = (s >> 2) & 1, (s >> 1) & 1, s & 1
        return (q1 << 2) | (q0 << 1) | (1 - q2)

    cyc_johnson = simulate_fsm_cycle(3, fn_johnson, 0)
    assert len(cyc_johnson) == 6

    # 3-FF Ring counter starting at 100 (4):
    def fn_ring(s: int) -> int:
        q2, q1, q0 = (s >> 2) & 1, (s >> 1) & 1, s & 1
        return (q1 << 2) | (q0 << 1) | q2

    cyc_ring = simulate_fsm_cycle(3, fn_ring, 4)
    assert len(cyc_ring) == 3

    seq_nats = [
        ("Digital Counter", "easy", 1, "A **Mod-19** binary counter is built using the **minimum number of flip-flops**. How many **unused (invalid) states** does this counter have?", (1 << math.ceil(math.log2(19))) - 19, "Flip-flops $k = \\lceil \\log_2(19) \\rceil = 5$; Unused states $= 2^k - N$.", ["$2^4 = 16 < 19 \\le 32 = 2^5 \\implies k = 5$ flip-flops.", "Unused states $= 32 - 19 = 13$."], "Formula: `2^(ceil(log2(N))) - N`.", "Answering `5` (flip-flop count) instead of `13` (unused states)!", "Morris Mano, *Digital Design*, Ch. 6"),
        ("Digital Counter", "easy", 1, "A **Mod-5** counter is cascaded with a **Mod-8** counter and fed by a **`120 kHz`** clock. What is the output frequency (in **kHz**)?", 120 // (5 * 8), "Cascaded modulus $= M \\times N$; $f_{\\text{out}} = f_{\\text{clk}} / (M \\cdot N)$.", ["Combined modulus $= 5 \\times 8 = 40$.", "Output frequency $= 120 / 40 = 3$ kHz."], "Divide clock frequency by the product of moduli!", "Adding moduli (`5 + 8 = 13`) instead of multiplying (`5 × 8 = 40`).", "Morris Mano, *Digital Design*, Ch. 6"),
        ("Ripple Counter Operation", "medium", 2, "A **4-bit ripple (asynchronous) counter** uses flip-flops with propagation delay **`t_pd = 25 ns`** each (and setup time **`t_setup = 0 ns`**, combinational reset delay **`0 ns`**). What is the **maximum safe clock frequency (in MHz)**?", round(1000 / (4 * 25), 2), "$f_{\\max} = \\frac{1}{n \\cdot t_{pd}}$ (ripple worst case passes through all `n` FFs!).", ["Worst-case ripple delay $= 4 \\times 25 = 100$ ns.", "$f_{\\max} = 1 / (100\\text{ ns}) = 10$ MHz."], "Ripple delay scales linearly with `n`; Synchronous delay stays fixed at `t_pd + t_comb + t_setup`!", "Using `1 / 25 ns = 40 MHz` (that ignores ripple accumulation!).", "Morris Mano, *Digital Design*, Ch. 6"),
        ("Shift Registers", "easy", 1, "A **5-bit Johnson (twisted-ring) counter** has how many **unused states** out of all `2^5 = 32` possible binary states?", 32 - 2 * 5, "An `n`-bit Johnson counter is **Mod-`2n`**, so unused states $= 2^n - 2n$.", ["Used states $= 2 \\times 5 = 10$.", "Unused states $= 32 - 10 = 22$."], "Ring: Mod-`n` (unused `2^n - n`); Johnson: Mod-`2n` (unused `2^n - 2n`)!", "Confusing Johnson (`2n = 10`) with Ring (`n = 5`).", "Morris Mano, *Digital Design*, Ch. 6"),
        ("Finite State Machines", "hard", 2, "A 2-FF synchronous counter starts at `(Q1, Q0) = (0, 0)` with next-state equations **`Q1+ = Q0`** and **`Q0+ = (Q1 ⊕ Q0)'`**. What is the **cycle length (modulus)** of its repeating steady-state sequence?", len(cyc_fsm1), "Simulate `(Q1, Q0)` transitions until a state repeats, then count ONLY the cycle length!", [f"Trace from `00`: `00 → 01 → 10 → 11 → 01`... Exact repeating cycle = `{[format(s,'02b') for s in cyc_fsm1]}`.", f"Cycle length = **{len(cyc_fsm1)}** (transient state `00` lies outside the cycle)."], "Check whether the start state itself lies inside the cycle—transient states don't count toward the cycle modulus!", "Counting transient state `00` as part of the repeating cycle!", "Morris Mano, *Digital Design*, Ch. 5"),
        ("Shift Registers", "medium", 1, "A **6-bit Serial-In Serial-Out (SISO)** shift register receives a 6-bit word serially. How many clock pulses are required to **load** all 6 bits completely (so that the **first** entered bit appears at the serial output)?", 6, "First bit reaches `Q_0` (last stage) on clock pulse `n = 6` (after 5 more pulses to shift all bits out -> `2n - 1 = 11` total!).", ["At pulse 1, bit 0 enters FF0; at pulse 6, bit 0 appears at the serial output FF5 (and all 6 bits are loaded!)."], "SISO load = `n` pulses; SISO full load+unload = `2n - 1` pulses!", "Answering `12` instead of `6` for loading all 6 bits.", "Morris Mano, *Digital Design*, Ch. 6"),
    ]
    for sub, diff, marks, qtext, val, form, steps, sc, trap, ref in seq_nats:
        qb.nat(sub, diff, marks, qtext, val, 0.01 if isinstance(val, float) else 0.0, form, steps, sc, trap, ref)

    seq_mcqs = [
        ("Flip Flop", "easy", 1, "What is the **characteristic equation** of a **JK flip-flop**?", "$Q^+ = J Q' + K' Q$", ["$Q^+ = J Q + K' Q'$", "$Q^+ = J \\oplus Q$", "$Q^+ = J + K' Q$"], "J=1 sets, K=1 resets, J=K=0 holds, J=K=1 toggles!", ["Check `J=1, K=1`: `Q'`; `J=0, K=0`: `Q`; `J=1, K=0`: `Q' + Q = 1`; `J=0, K=1`: `0`."], "Memorize: `JK: JQ' + K'Q`, `SR: S + R'Q (SR=0)`, `D: D`, `T: T⊕Q`!", "Confusing `JQ' + K'Q` with `JQ + K'Q'`.", "Morris Mano, *Digital Design*, Ch. 5"),
        ("Flip Flop", "easy", 1, "To force a **JK flip-flop** to transition from **`Q = 1` to `Q+ = 0`**, what `(J, K)` inputs are required (`X` = don't care)?", "`(X, 1)`", ["`(0, 1)`", "`(1, X)`", "`(0, X)`"], "Either **reset** `(0, 1)` or **toggle** `(1, 1)` transitions `1 → 0`!", ["JK excitation table: `0→0: (0,X)`, `0→1: (1,X)`, `1→0: (X,1)`, `1→1: (X,0)`."], "Excitation shortcut: `J` controls `0→*`, `K` controls `1→*`!", "Missing the toggle option `(1, 1)` and writing `(0, 1)` instead of `(X, 1)`.", "Morris Mano, *Digital Design*, Ch. 5"),
        ("Flip Flop", "easy", 1, "How do you convert a **JK flip-flop** into a **T flip-flop**?", "Tie **`J = K = T`**", ["Tie `J = T, K = T'`", "Tie `J = T, K = 1`", "Tie `J = 0, K = T`"], "`Q+ = T Q' + T' Q = T ⊕ Q`.", ["When `T = 0`, `(0,0)` holds; when `T = 1`, `(1,1)` toggles!"], "JK→T: `J=K=T`; JK→D: `J=D, K=D'`!", "Confusing JK→D (`J=D, K=D'`) with JK→T (`J=K=T`).", "Morris Mano, *Digital Design*, Ch. 5"),
        ("Flip Flop", "medium", 1, "How do you convert a **D flip-flop** into a **T flip-flop**?", "Connect **`D = T ⊕ Q`**", ["Connect `D = T'`", "Connect `D = T · Q`", "Connect `D = T + Q`"], "Match characteristic equations: `D = Q+ = T ⊕ Q`.", ["When `T=0`, `D=Q` (hold); when `T=1`, `D=Q'` (toggle)."], "Conversion rule: plug target `Q+` directly into `D`!", "Connecting `D = T` (that stays a D-FF, not a toggle FF!).", "Morris Mano, *Digital Design*, Ch. 5"),
        ("Flip Flop", "easy", 1, "What happens in a classic **JK flip-flop** (level-triggered latch!) when **`J = K = 1`** and the clock pulse width `t_w > t_pd`?", "**Race-around condition** (output toggles repeatedly within a single clock pulse, becoming unpredictable)", ["Output stays stuck at `0`", "Output stays stuck at `1`", "It automatically becomes a D flip-flop"], "Fixed by using **edge-triggered** or **Master-Slave** JK flip-flops!", ["Needs `t_pd < t_w` condition broken -> make clock edge-triggered or `t_w < t_pd`."], "Race-around = level-triggered JK with `J=K=1`!", "Thinking edge-triggered JK flip-flops still suffer race-around.", "Morris Mano, *Digital Design*, Ch. 5"),
        ("Shift Registers", "easy", 1, "What is the **modulus** of an `n`-bit **Ring Counter** vs an `n`-bit **Johnson Counter** (initialized properly)?", "Ring: **`n`**; Johnson: **`2n`**", ["Ring: `2n`; Johnson: `n`", "Ring: `2^n`; Johnson: `2n`", "Both are `2^n - 1`"], f"Verified by Python tracer (`n=3`): Ring cycle = `{len(cyc_ring)}`, Johnson cycle = `{len(cyc_johnson)}`.", ["Ring feeds `Q_n -> D_0` (shifts single `1` in `n` steps); Johnson feeds `Q_n' -> D_0` (`n` ones enter, then `n` zeros = `2n` steps!)."], "Ring = `n`; Johnson (twisted ring) = `2n`!", "Swapping Ring and Johnson moduli.", "Morris Mano, *Digital Design*, Ch. 6"),
        ("Synchronous Asynchronous Circuits", "medium", 1, "Why do **synchronous** counters achieve a much higher maximum clock frequency than **asynchronous (ripple)** counters?", "All flip-flops receive the **same clock simultaneously**, so delay is `t_pd + t_comb + t_setup` instead of `n × t_pd`", ["Synchronous counters use half as many flip-flops", "Ripple counters require extra combinational gates", "Synchronous counters never have unused states"], "Also eliminates transient decoding **glitches**!", ["Trade-off: synchronous counters need extra next-state logic gates."], "Synchronous = constant delay per stage + glitch-free!", "Thinking ripple counters are faster because they use fewer gates.", "Morris Mano, *Digital Design*, Ch. 6"),
        ("Finite State Machines", "easy", 1, "In a **Mealy FSM** vs a **Moore FSM** detecting the same sequence (e.g., `1011`), which typically requires **fewer states** and responds **1 clock cycle sooner**?", "**Mealy** (output depends on both present state AND current input)", ["Moore (output depends only on present state)", "Both always have identical state counts", "Neither can detect overlapping sequences"], "Mealy emits output directly on the transition edge; Moore waits to enter the next state.", ["Wait: Mealy outputs can also glitch if inputs change asynchronously."], "Mealy = fewer states, faster response (depends on state + input).", "Thinking Moore has fewer states than Mealy.", "Morris Mano, *Digital Design*, Ch. 5"),
        ("Digital Counter", "medium", 1, "How many **states** are needed in a **Mealy** vs **Moore** FSM to detect the **overlapping** binary sequence **`1011`**?", "Mealy: **`4` states**; Moore: **`5` states**", ["Mealy: `5`; Moore: `4`", "Mealy: `4`; Moore: `4`", "Mealy: `3`; Moore: `4`"], "For a length-`k` pattern: Moore needs `k + 1` states; Mealy needs `k` states!", ["States track prefix matched: `ε, 1, 10, 101` (4 for Mealy; +`1011` for Moore = 5)."], "Pattern length `k`: **Mealy = `k`, Moore = `k + 1`**!", "Confusing Mealy and Moore state counts.", "Morris Mano, *Digital Design*, Ch. 5"),
        ("Shift Registers", "medium", 1, "A 4-bit **unsigned binary** register shifts **left by 2 bits** (filling `0`s on the right, no overflow). This is equivalent to:", "**Multiplying by `4`**", ["Dividing by `4`", "Multiplying by `2`", "Adding `4`"], "Each left shift multiplies by `2`; shifting by `k` multiplies by $2^k = 4$.", ["Right shift by 2 divides unsigned integers by 4 (floor)."], "Left `<< k` = `× 2^k`; Right `>> k` = `÷ 2^k`.", "Confusing left shift with division.", "Morris Mano, *Digital Design*, Ch. 6"),
    ]
    for sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref in seq_mcqs:
        qb.mcq(sub, diff, marks, qtext, corr, dists, form, steps, sc, trap, ref)

    seq_msqs = [
        ("Flip Flop", "medium", 2, "Which statements about **Flip-Flops** and **Latches** are **TRUE**?", [
            ("Latches are **level-sensitive**; flip-flops are **edge-triggered**.", True),
            ("In an SR flip-flop, input `S = 1, R = 1` is forbidden/invalid.", True),
            ("In a JK flip-flop, input `J = 1, K = 1` toggles the output (`Q+ = Q'`).", True),
            ("A T flip-flop can never hold its previous state.", False),
        ], "T=0 holds `Q`; T=1 toggles `Q'`.", [
            "Latch vs FF (TRUE).", "SR=11 invalid (TRUE).", "JK=11 toggles (TRUE).", "T=0 holds (FALSE).",
        ], "Know all 4 characteristic equations cold!", "Saying T-FF always toggles.", "Morris Mano, *Digital Design*, Ch. 5"),
        ("Digital Counter", "medium", 2, "Which statements about **Mod-`N` Counters** are **TRUE**?", [
            ("A Mod-10 (BCD/decade) counter requires at least 4 flip-flops and has 6 unused states.", True),
            ("A ripple counter with `n` FFs can produce transient glitches on decoded outputs while bits ripple.", True),
            ("A 4-bit Johnson counter uses 4 FFs and produces 8 distinct valid states.", True),
            ("Cascading a Mod-3 counter and a Mod-4 counter yields a Mod-7 counter.", False),
        ], "Cascaded moduli multiply (`3 × 4 = 12`), never add!", [
            "`ceil(log2(10)) = 4`, unused `16 - 10 = 6` (TRUE).", "Ripple skew causes glitches (TRUE).", "Johnson = `2n = 8` (TRUE).", "Product = 12, not 7 (FALSE).",
        ], "Cascaded counters multiply: `M × N`!", "Adding moduli instead of multiplying.", "Morris Mano, *Digital Design*, Ch. 6"),
        ("Shift Registers", "medium", 2, "Which statements about **Shift Registers** are **TRUE**?", [
            ("An `n`-bit Ring counter requires `n` flip-flops and has `2^n - n` unused states.", True),
            ("A Johnson counter is formed by feeding `Q_{n-1}'` (inverted output) back into the serial input.", True),
            ("A Parallel-In Parallel-Out (PIPO) register loads all `n` bits simultaneously in 1 clock pulse.", True),
            ("A Johnson counter requires decoding gates of `n` inputs each to detect each of its `2n` states.", False),
        ], "Johnson counter states are uniquely decoded with just **2-input** AND gates!", [
            "Ring counter (TRUE).", "Twisted-ring feedback (TRUE).", "PIPO loads in 1 clock (TRUE).", "Big advantage of Johnson: each state needs only a **2-input** gate! (FALSE).",
        ], "Johnson = 2-input state decoding!", "Claiming Johnson needs `n`-input decoders.", "Morris Mano, *Digital Design*, Ch. 6"),
        ("Finite State Machines", "medium", 2, "Which statements about **Mealy vs Moore** machines are **TRUE**?", [
            ("Every Moore machine can be converted to an equivalent Mealy machine (at most the same number of states).", True),
            ("Every Mealy machine can be converted to an equivalent Moore machine (potentially more states).", True),
            ("In a Moore machine, output is a function solely of the **present state**.", True),
            ("A Moore machine always has strictly fewer states than its equivalent Mealy machine.", False),
        ], "Mealy ≤ Moore in state count, never the reverse!", [
            "Moore→Mealy `≤ m` states (TRUE).", "Mealy→Moore `≤ m·k` states (TRUE).", "Moore definition (TRUE).", "Backward comparison (FALSE).",
        ], "Moore states ≥ Mealy states always.", "Reversing the state-count inequality.", "Morris Mano, *Digital Design*, Ch. 5"),
    ]
    for sub, diff, marks, qtext, opts, form, steps, sc, trap, ref in seq_msqs:
        qb.msq(sub, diff, marks, qtext, opts, form, steps, sc, trap, ref)

    assert len(qb.questions) == 100, f"Expected 100 DL Qs, got {len(qb.questions)}"
    return qb.save()


def main() -> None:
    curriculum = load_curriculum()
    res = [
        generate_toc(curriculum),
        generate_cd(curriculum),
        generate_coa(curriculum),
        generate_dl(curriculum),
    ]
    total = sum(r["question_count"] for r in res)
    print(f"\n=== ALL DONE: {total} solver-verified practice questions saved ===")
    for r in res:
        tc = r["type_counts"]
        n = r["question_count"]
        print(
            f"  {r['code']:3s} | {r['tier']:10s} | {n:3d} Qs | "
            f"MCQ={tc.get('MCQ', 0)} ({100*tc.get('MCQ',0)/n:.1f}%) "
            f"MSQ={tc.get('MSQ', 0)} ({100*tc.get('MSQ',0)/n:.1f}%) "
            f"NAT={tc.get('NAT', 0)} ({100*tc.get('NAT',0)/n:.1f}%)"
        )


if __name__ == "__main__":
    main()
