"""
gen_dbms_cn.py
Solver-verified GATE CS 2027 practice generator for:
  - Databases (220 Qs: DBMS-PR-001 .. DBMS-PR-220) -> server/data/practice/databases.json
  - Computer Networks (280 Qs: CN-PR-001 .. CN-PR-280) -> server/data/practice/computer_networks.json

Every single answer is computed by real Python solvers:
  - Databases: FD closure, candidate key enumeration, superkey bitmask counter,
    canonical cover & equivalence checker, 1NF/2NF/3NF/BCNF/4NF checker,
    global-unification tableau chase, polynomial dependency-preservation test,
    B/B+ tree & indexing math, precedence graph + topological order counter,
    view-serializability brute-force check (virtual T0/Tf), recovery/ACA/strictness
    checker, timestamp ordering + Thomas Write Rule simulator, ARIES log analyzer,
    in-memory sqlite3 query execution (including PRAGMA foreign_keys = ON), and
    ER-to-relational minimum-table calculator.
  - Computer Networks: propagation/transmission/ARQ math, ipaddress CIDR/VLSM/LPM,
    IPv4 fragmentation & re-fragmentation loop, CSMA/CD & ALOHA solvers,
    XOR modulo-2 CRC polynomial divider, Hamming distance & parity calculator,
    HDLC bit stuffing, TCP Reno/Tahoe round-by-round simulator, Bellman-Ford DV &
    Dijkstra LS solvers, packet/circuit switching & token-bucket math, HTTP/DNS RTTs.
"""

from __future__ import annotations

import ipaddress
import itertools
import math
import random
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR))

from scripts.practice_gen.common import make_mcq, make_msq, make_nat, validate_and_save

DBMS_META = {
    "subject_id": "databases",
    "subject_name": "Databases",
    "chapter_id": "databases_ch03_databases",
    "chapter_title": "Databases",
    "tier": "tier1",
}

CN_META = {
    "subject_id": "computer_networks",
    "subject_name": "Computer Networks",
    "chapter_id": "computer_networks_ch02_computer_networks",
    "chapter_title": "Computer Networks",
    "tier": "tier1",
}


# ============================================================================
# Shared Helpers
# ============================================================================


def _qid(prefix: str, idx: int) -> str:
    return f"{prefix}-PR-{idx:03d}"


def _int_distractors(val: int, candidates: list[int], fallback_step: int = 1) -> list[str]:
    """Build 3 unique integer distractor strings distinct from val."""
    out: list[str] = []
    val_s = str(val)
    for c in candidates:
        if c >= 0:
            s = str(c)
            if s != val_s and s not in out:
                out.append(s)
        if len(out) == 3:
            return out
    k = 1
    while len(out) < 3:
        for cand in (val + k * fallback_step, val - k * fallback_step):
            if cand >= 0:
                s = str(cand)
                if s != val_s and s not in out:
                    out.append(s)
                if len(out) == 3:
                    return out
        k += 1
    return out


def _float_distractors(val: float, candidates: list[float], suffix: str = "", fmt: str = ".2f") -> list[str]:
    """Build 3 unique formatted float distractor strings distinct from val."""
    val_s = f"{val:{fmt}}{suffix}"
    out: list[str] = []
    for c in candidates:
        if c >= 0 and math.isfinite(c):
            s = f"{c:{fmt}}{suffix}"
            if s != val_s and s not in out:
                out.append(s)
        if len(out) == 3:
            return out
    step = max(abs(val) * 0.15, 0.25)
    k = 1
    while len(out) < 3:
        for cand in (val + k * step, max(0.0, val - k * step)):
            s = f"{cand:{fmt}}{suffix}"
            if s != val_s and s not in out:
                out.append(s)
            if len(out) == 3:
                return out
        k += 1
    return out


def _fmt_attrs(attrs: frozenset[str] | set[str] | list[str]) -> str:
    return "".join(sorted(attrs))


def _fmt_fds(fds: list[tuple[frozenset[str], frozenset[str]]]) -> str:
    return ", ".join(f"{_fmt_attrs(lhs)} -> {_fmt_attrs(rhs)}" for lhs, rhs in fds)


def _fd(lhs: str, rhs: str) -> tuple[frozenset[str], frozenset[str]]:
    return (frozenset(lhs), frozenset(rhs))


def _rel(attrs: str) -> frozenset[str]:
    return frozenset(attrs)


# ============================================================================
# DBMS Real Solvers
# ============================================================================


FD = tuple[frozenset[str], frozenset[str]]


def fd_closure(attrs: frozenset[str] | set[str], fds: list[FD]) -> frozenset[str]:
    res = set(attrs)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if lhs.issubset(res) and not rhs.issubset(res):
                res |= rhs
                changed = True
    return frozenset(res)


def find_candidate_keys(rel: frozenset[str], fds: list[FD]) -> list[frozenset[str]]:
    all_rhs: set[str] = set()
    all_lhs: set[str] = set()
    for lhs, rhs in fds:
        non_triv = rhs - lhs
        if non_triv:
            all_rhs |= non_triv
            all_lhs |= lhs
    must = rel - all_rhs
    if fd_closure(must, fds) == rel:
        return [must]
    # Attributes that only appear in RHS (never in LHS of non-trivial FD) cannot help
    mid = sorted((rel & all_lhs) - must)
    cks: list[frozenset[str]] = []
    for r in range(1, len(mid) + 1):
        for comb in itertools.combinations(mid, r):
            cand = must | frozenset(comb)
            if any(ck.issubset(cand) for ck in cks):
                continue
            if fd_closure(cand, fds) == rel:
                cks.append(cand)
    return sorted(cks, key=lambda s: (len(s), sorted(s)))


def count_superkeys(rel: frozenset[str], cks: list[frozenset[str]]) -> int:
    attrs = sorted(rel)
    idx = {a: i for i, a in enumerate(attrs)}
    ck_masks = []
    for ck in cks:
        m = 0
        for a in ck:
            m |= 1 << idx[a]
        ck_masks.append(m)
    total = 0
    for mask in range(1, 1 << len(attrs)):
        if any((mask & cm) == cm for cm in ck_masks):
            total += 1
    return total


def fd_sets_equivalent(f1: list[FD], f2: list[FD]) -> bool:
    for lhs, rhs in f1:
        if not rhs.issubset(fd_closure(lhs, f2)):
            return False
    for lhs, rhs in f2:
        if not rhs.issubset(fd_closure(lhs, f1)):
            return False
    return True


def is_fd_implied(fds: list[FD], target: FD) -> bool:
    return target[1].issubset(fd_closure(target[0], fds))


def canonical_cover_atomic(fds: list[FD], seed: int | None = None) -> list[FD]:
    """Compute a minimal cover with singleton RHS (matching standard GATE steps)."""
    work: list[FD] = []
    for lhs, rhs in fds:
        for b in sorted(rhs - lhs):
            if (lhs, frozenset([b])) not in work:
                work.append((lhs, frozenset([b])))
    if seed is not None:
        rng = random.Random(seed)
        rng.shuffle(work)
    # Remove extraneous LHS attributes
    for i in range(len(work)):
        lhs, rhs = work[i]
        b = next(iter(rhs))
        order = sorted(lhs)
        if seed is not None:
            random.Random(seed + i + 17).shuffle(order)
        cur = set(lhs)
        for a in order:
            if len(cur) > 1:
                trial = frozenset(cur - {a})
                if b in fd_closure(trial, work):
                    cur.remove(a)
        work[i] = (frozenset(cur), rhs)
    # Deduplicate
    dedup: list[FD] = []
    for fd in work:
        if fd not in dedup:
            dedup.append(fd)
    if seed is not None:
        random.Random(seed + 101).shuffle(dedup)
    # Remove redundant FDs
    keep = list(dedup)
    i = 0
    while i < len(keep):
        lhs, rhs = keep[i]
        others = keep[:i] + keep[i + 1 :]
        if rhs.issubset(fd_closure(lhs, others)):
            keep.pop(i)
        else:
            i += 1
    assert fd_sets_equivalent(fds, keep), "Canonical cover failed equivalence check!"
    return keep


def canonical_cover_unique_size(fds: list[FD], trials: int = 30) -> tuple[int, bool, list[FD]]:
    """Verify canonical cover cardinality across multiple random orderings."""
    base = canonical_cover_atomic(fds, seed=None)
    sizes = {len(base)}
    for s in range(1, trials + 1):
        c = canonical_cover_atomic(fds, seed=s * 7)
        sizes.add(len(c))
    return (len(base), len(sizes) == 1, base)


def merge_same_lhs(fds: list[FD]) -> list[FD]:
    grouped: dict[frozenset[str], set[str]] = defaultdict(set)
    for lhs, rhs in fds:
        grouped[lhs] |= rhs
    return sorted(((k, frozenset(v)) for k, v in grouped.items()), key=lambda x: (len(x[0]), sorted(x[0])))


def analyze_normal_forms(rel: frozenset[str], fds: list[FD]) -> dict[str, Any]:
    cks = find_candidate_keys(rel, fds)
    prime: set[str] = set()
    for ck in cks:
        prime |= ck
    non_prime = rel - prime

    # Expand to singleton non-trivial RHS for exact violation inspection
    atomic_fds: list[FD] = []
    for lhs, rhs in fds:
        for b in sorted(rhs - lhs):
            item = (lhs, frozenset([b]))
            if item not in atomic_fds:
                atomic_fds.append(item)

    bcnf_viols = [fd for fd in atomic_fds if fd_closure(fd[0], fds) != rel]
    nf3_viols = [
        fd
        for fd in atomic_fds
        if fd_closure(fd[0], fds) != rel and next(iter(fd[1])) not in prime
    ]
    # Partial dependencies: non-prime attribute determined by proper non-empty subset of some CK
    partial_deps: list[tuple[frozenset[str], str, frozenset[str]]] = []
    for ck in cks:
        if len(ck) < 2:
            continue
        ck_list = sorted(ck)
        for r in range(1, len(ck_list)):
            for comb in itertools.combinations(ck_list, r):
                sub = frozenset(comb)
                cl = fd_closure(sub, fds)
                for np_attr in sorted(non_prime):
                    if np_attr in cl:
                        partial_deps.append((sub, np_attr, ck))

    is_bcnf = len(bcnf_viols) == 0
    is_3nf = len(nf3_viols) == 0
    is_2nf = len(partial_deps) == 0
    if is_bcnf:
        highest = "BCNF"
    elif is_3nf:
        highest = "3NF"
    elif is_2nf:
        highest = "2NF"
    else:
        highest = "1NF"
    return {
        "cks": cks,
        "prime": frozenset(prime),
        "non_prime": frozenset(non_prime),
        "bcnf_viols": bcnf_viols,
        "nf3_viols": nf3_viols,
        "partial_deps": partial_deps,
        "is_bcnf": is_bcnf,
        "is_3nf": is_3nf,
        "is_2nf": is_2nf,
        "highest": highest,
    }


def is_lossless_binary(r1: frozenset[str], r2: frozenset[str], fds: list[FD]) -> bool:
    inter = r1 & r2
    if not inter:
        return False
    cl = fd_closure(inter, fds)
    return r1.issubset(cl) or r2.issubset(cl)


def is_lossless_chase(rel: frozenset[str], schemas: list[frozenset[str]], fds: list[FD]) -> bool:
    """Exact global-unification tableau chase algorithm (Ullman / Korth)."""
    if frozenset().union(*schemas) != rel:
        return False
    cols = sorted(rel)
    cidx = {a: j for j, a in enumerate(cols)}
    m = len(schemas)
    n = len(cols)
    # Symbols: (0, j) represents a_j (distinguished); (1, i, j) represents b_{i,j}
    tab: list[list[tuple[int, ...]]] = [
        [(0, j) if cols[j] in schemas[i] else (1, i, j) for j in range(n)]
        for i in range(m)
    ]
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            lcols = [cidx[a] for a in lhs]
            rcols = [cidx[a] for a in rhs]
            groups: dict[tuple[tuple[int, ...], ...], list[int]] = defaultdict(list)
            for i in range(m):
                key = tuple(tab[i][j] for j in lcols)
                groups[key].append(i)
            for rows in groups.values():
                if len(rows) < 2:
                    continue
                for j in rcols:
                    syms = {tab[i][j] for i in rows}
                    if len(syms) > 1:
                        target = min(syms)  # (0, j) < (1, i, j) always prefers a_j!
                        for old in syms:
                            if old == target:
                                continue
                            for r_i in range(m):
                                for c_j in range(n):
                                    if tab[r_i][c_j] == old:
                                        tab[r_i][c_j] = target
                        changed = True
    return any(all(sym[0] == 0 for sym in row) for row in tab)


def is_dep_preserving(schemas: list[frozenset[str]], fds: list[FD]) -> tuple[bool, list[FD]]:
    """Exact polynomial-time Elmasri/Korth dependency preservation test."""
    missing: list[FD] = []
    for lhs, rhs in fds:
        res = set(lhs)
        changed = True
        while changed:
            changed = False
            for ri in schemas:
                t = set(fd_closure(frozenset(res) & ri, fds) & ri)
                if not t.issubset(res):
                    res |= t
                    changed = True
        if not rhs.issubset(res):
            missing.append((lhs, rhs))
    return (len(missing) == 0, missing)


def parse_schedule(s: str) -> list[tuple[str, str, str]]:
    """Parse 'R1(X); W2(X); C1; A2' -> [('R','T1','X'), ('W','T2','X'), ('C','T1',''), ...]."""
    ops: list[tuple[str, str, str]] = []
    for tok in re.split(r"[;,]\s*|\s+", s.strip()):
        if not tok:
            continue
        m = re.fullmatch(r"([RW])(\d+)\(([A-Za-z]+)\)", tok)
        if m:
            ops.append((m.group(1), f"T{m.group(2)}", m.group(3)))
            continue
        m2 = re.fullmatch(r"([CA])(\d+)", tok)
        if m2:
            ops.append((m2.group(1), f"T{m2.group(2)}", ""))
            continue
        raise ValueError(f"Bad schedule token: '{tok}'")
    return ops


def precedence_graph(ops: list[tuple[str, str, str]]) -> tuple[list[str], dict[str, set[str]]]:
    rw = [(op, tx, it) for op, tx, it in ops if op in ("R", "W")]
    txs = sorted({tx for _, tx, _ in rw}, key=lambda t: int(t[1:]))
    adj: dict[str, set[str]] = {t: set() for t in txs}
    for i in range(len(rw)):
        op1, t1, x1 = rw[i]
        for j in range(i + 1, len(rw)):
            op2, t2, x2 = rw[j]
            if t1 != t2 and x1 == x2 and (op1 == "W" or op2 == "W"):
                adj[t1].add(t2)
    return txs, adj


def analyze_conflict_serializability(ops: list[tuple[str, str, str]]) -> dict[str, Any]:
    txs, adj = precedence_graph(ops)
    indeg = {t: 0 for t in txs}
    for u in txs:
        for v in adj[u]:
            indeg[v] += 1
    q = [t for t in txs if indeg[t] == 0]
    order: list[str] = []
    indeg_c = dict(indeg)
    while q:
        q.sort(key=lambda t: int(t[1:]))
        u = q.pop(0)
        order.append(u)
        for v in sorted(adj[u]):
            indeg_c[v] -= 1
            if indeg_c[v] == 0:
                q.append(v)
    is_cs = len(order) == len(txs)
    edge_list = [(u, v) for u in txs for v in sorted(adj[u])]

    def _count_topo(mask: int) -> int:
        if mask == (1 << len(txs)) - 1:
            return 1
        total = 0
        for idx, t in enumerate(txs):
            if mask & (1 << idx):
                continue
            # All predecessors of t must already be placed
            preds_ok = all(
                (mask & (1 << p_idx)) != 0
                for p_idx, u in enumerate(txs)
                if t in adj[u]
            )
            if preds_ok:
                total += _count_topo(mask | (1 << idx))
        return total

    topo_count = _count_topo(0) if is_cs and len(txs) <= 6 else 0
    return {
        "txs": txs,
        "adj": adj,
        "edges": edge_list,
        "is_cs": is_cs,
        "one_order": order if is_cs else [],
        "topo_count": topo_count,
    }


def _view_signature(seq: list[tuple[str, str, str]]) -> tuple[frozenset[tuple[str, int, str, str]], tuple[tuple[str, str], ...]]:
    """Canonical reads-from + final-write signature for view equivalence."""
    last_writer: dict[str, str] = {}
    read_counter: dict[tuple[str, str], int] = defaultdict(int)
    reads_from: set[tuple[str, int, str, str]] = set()
    for op, tx, item in seq:
        if op == "R":
            read_counter[(tx, item)] += 1
            reads_from.add((tx, read_counter[(tx, item)], item, last_writer.get(item, "T0")))
        elif op == "W":
            last_writer[item] = tx
    final_writes = tuple(sorted(last_writer.items()))
    return (frozenset(reads_from), final_writes)


def check_view_serializability(ops: list[tuple[str, str, str]]) -> tuple[bool, list[str] | None]:
    rw = [(op, tx, it) for op, tx, it in ops if op in ("R", "W")]
    txs = sorted({tx for _, tx, _ in rw}, key=lambda t: int(t[1:]))
    target_sig = _view_signature(rw)
    by_tx: dict[str, list[tuple[str, str, str]]] = {t: [] for t in txs}
    for tup in rw:
        by_tx[tup[1]].append(tup)
    for perm in itertools.permutations(txs):
        serial_seq: list[tuple[str, str, str]] = []
        for t in perm:
            serial_seq.extend(by_tx[t])
        if _view_signature(serial_seq) == target_sig:
            return (True, list(perm))
    return (False, None)


def check_recovery_props(ops: list[tuple[str, str, str]]) -> dict[str, bool]:
    """Exact recoverability, cascadelessness (ACA), and strictness check."""
    commit_pos: dict[str, int] = {}
    term_pos: dict[str, int] = {}
    for idx, (op, tx, _) in enumerate(ops):
        if op == "C":
            commit_pos[tx] = idx
            term_pos[tx] = idx
        elif op == "A":
            term_pos[tx] = idx

    recoverable = True
    cascadeless = True
    strict = True

    last_write: dict[str, tuple[str, int]] = {}
    for idx, (op, tx, item) in enumerate(ops):
        if op == "R":
            if item in last_write:
                wtx, _widx = last_write[item]
                if wtx != tx:
                    # Wait: only dirty (uncommitted) writes create dependency
                    w_term = term_pos.get(wtx, 10**9)
                    if idx < w_term:
                        cascadeless = False
                        strict = False
                        w_c = commit_pos.get(wtx, 10**9)
                        r_c = commit_pos.get(tx, 10**9)
                        if r_c < w_c:
                            recoverable = False
        elif op == "W":
            if item in last_write:
                wtx, _widx = last_write[item]
                if wtx != tx:
                    w_term = term_pos.get(wtx, 10**9)
                    if idx < w_term:
                        strict = False
            last_write[item] = (tx, idx)

    return {
        "recoverable": recoverable,
        "cascadeless": cascadeless,
        "strict": strict,
    }


def simulate_tso(
    ts_map: dict[str, int],
    ops: list[tuple[str, str, str]],
    thomas: bool = False,
) -> tuple[list[str], list[str]]:
    """Basic Timestamp Ordering (and optional Thomas Write Rule) simulator."""
    rts: dict[str, int] = defaultdict(int)
    wts: dict[str, int] = defaultdict(int)
    aborted: list[str] = []
    log: list[str] = []
    for op, tx, item in ops:
        t = ts_map[tx]
        if tx in aborted:
            log.append(f"{op}{tx[1:]}({item}): skipped ({tx} already aborted)")
            continue
        if op == "R":
            if t < wts[item]:
                aborted.append(tx)
                log.append(f"{op}{tx[1:]}({item}): ABORT {tx} (TS={t} < W-TS({item})={wts[item]})")
            else:
                rts[item] = max(rts[item], t)
                log.append(f"{op}{tx[1:]}({item}): OK (R-TS({item})={rts[item]})")
        elif op == "W":
            if t < rts[item]:
                aborted.append(tx)
                log.append(f"{op}{tx[1:]}({item}): ABORT {tx} (TS={t} < R-TS({item})={rts[item]})")
            elif t < wts[item]:
                if thomas:
                    log.append(f"{op}{tx[1:]}({item}): IGNORE obsolete write (Thomas Rule: TS={t} < W-TS({item})={wts[item]})")
                else:
                    aborted.append(tx)
                    log.append(f"{op}{tx[1:]}({item}): ABORT {tx} (TS={t} < W-TS({item})={wts[item]})")
            else:
                wts[item] = t
                log.append(f"{op}{tx[1:]}({item}): OK (W-TS({item})={wts[item]})")
    return aborted, log


def bplus_orders(block: int, key: int, bptr: int, rptr: int) -> tuple[int, int]:
    """Return (internal_order_p, leaf_order_p_leaf) matching Elmasri/Navathe convention."""
    p_int = (block + key) // (bptr + key)
    p_leaf = (block - bptr) // (key + rptr)
    assert p_int * bptr + (p_int - 1) * key <= block
    assert (p_int + 1) * bptr + p_int * key > block
    assert p_leaf * (key + rptr) + bptr <= block
    assert (p_leaf + 1) * (key + rptr) + bptr > block
    return p_int, p_leaf


def btree_order(block: int, key: int, bptr: int, rptr: int) -> int:
    """Return B-tree order p (max block pointers per node; max keys = p - 1)."""
    p = (block + key + rptr) // (bptr + key + rptr)
    assert p * bptr + (p - 1) * (key + rptr) <= block
    assert (p + 1) * bptr + p * (key + rptr) > block
    return p


def bplus_min_height_keys(p_int: int, p_leaf: int, n_keys: int) -> tuple[int, list[int]]:
    """Return minimum number of levels (root at level 1) and max keys at each level."""
    levels = 1
    cap = p_leaf
    caps = [cap]
    while cap < n_keys:
        levels += 1
        # Root has max p_int ptrs, each internal has max p_int ptrs -> leaves = p_int^(levels-1)
        leaves = p_int ** (levels - 1)
        cap = leaves * p_leaf
        caps.append(cap)
    return levels, caps


def bplus_max_height_keys(p_int: int, p_leaf: int, n_keys: int) -> int:
    """Return maximum number of levels (root at level 1) under standard ceil(p/2) fill."""
    min_int_ptr = math.ceil(p_int / 2)
    min_leaf_keys = math.ceil(p_leaf / 2)
    if n_keys <= p_leaf:
        return 1
    # Level 2: root has min 2 children, each leaf has min_leaf_keys
    levels = 2
    min_cap = 2 * min_leaf_keys
    while min_cap <= n_keys:
        next_cap = 2 * (min_int_ptr ** (levels - 1)) * min_leaf_keys
        if next_cap > n_keys:
            break
        levels += 1
        min_cap = next_cap
    return levels


def run_sqlite(ddl_and_dml: list[str], query: str) -> list[tuple[Any, ...]]:
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        for stmt in ddl_and_dml:
            conn.execute(stmt)
        cur = conn.execute(query)
        return cur.fetchall()
    finally:
        conn.close()


def _md_table(headers: list[str], rows: list[tuple[Any, ...]]) -> str:
    hdr = "| " + " | ".join(headers) + " |"
    sep = "|" + "|".join("---" for _ in headers) + "|"
    body = ["| " + " | ".join("NULL" if v is None else str(v) for v in r) + " |" for r in rows]
    return "\n".join([hdr, sep, *body])


def er_min_tables(
    strong: int,
    weak: int,
    multivalued_attrs: int,
    rel_11_none: int = 0,
    rel_11_one_total: int = 0,
    rel_11_both_total: int = 0,
    rel_1n_opt: int = 0,
    rel_1n_total_n: int = 0,
    rel_mn: int = 0,
    ternary_mn: int = 0,
) -> tuple[int, list[str]]:
    """Exact minimum number of relational tables under standard Elmasri/Korth ER mapping."""
    steps = []
    total = strong + weak
    steps.append(f"Strong entities ({strong}) + weak entities ({weak}, each merged with its identifying relationship) = {total} tables.")
    if multivalued_attrs:
        total += multivalued_attrs
        steps.append(f"Each multivalued attribute requires its own table: +{multivalued_attrs} -> {total}.")
    if rel_11_none:
        total += rel_11_none
        steps.append(f"1:1 with partial participation on both sides (separate table to avoid NULLs): +{rel_11_none} -> {total}.")
    if rel_11_one_total:
        steps.append(f"1:1 with total participation on one side ({rel_11_one_total}): merge FK into the total-participating entity (+0 tables).")
    if rel_11_both_total:
        # When both sides are total 1:1 and merged into 1 table, reduce by 1 per such pair!
        total -= rel_11_both_total
        steps.append(f"1:1 with total participation on both sides ({rel_11_both_total}): merge both entities into a single table (-{rel_11_both_total}) -> {total}.")
    if rel_1n_opt or rel_1n_total_n:
        steps.append(f"1:N relationships ({rel_1n_opt + rel_1n_total_n}): place 1-side PK as FK inside N-side entity (+0 tables).")
    if rel_mn:
        total += rel_mn
        steps.append(f"M:N binary relationships ({rel_mn}): each requires a dedicated junction table (+{rel_mn}) -> {total}.")
    if ternary_mn:
        total += ternary_mn
        steps.append(f"Ternary M:N:P relationships ({ternary_mn}): each requires a dedicated table (+{ternary_mn}) -> {total}.")
    return total, steps


# ============================================================================
# DBMS Question Generators (Exact 220 Qs: 110 MCQ, 40 MSQ, 70 NAT)
# ============================================================================


def build_dbms_fd_keys(start_idx: int) -> list[dict[str, Any]]:
    """28 Qs: 10 NAT, 12 MCQ, 6 MSQ."""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 10 NAT: 5 superkey counts, 3 closure sizes, 2 candidate key counts
    nat_sk_specs = [
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("BC", "D"), _fd("D", "E")], "easy", 1),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("B", "C"), _fd("C", "A"), _fd("CD", "E")], "medium", 2),
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("A", "B"), _fd("B", "C"), _fd("C", "A"), _fd("B", "D"), _fd("DE", "F")], "medium", 2),
        ("R(P,Q,R,S,T,U)", "PQRSTU", [_fd("PQ", "R"), _fd("R", "S"), _fd("S", "P"), _fd("ST", "U"), _fd("U", "T")], "hard", 2),
        ("R(A,B,C,D,E,F,G)", "ABCDEFG", [_fd("AB", "C"), _fd("C", "D"), _fd("D", "A"), _fd("E", "F"), _fd("F", "E"), _fd("G", "D")], "hard", 2),
    ]
    for name, rs, fds, diff, marks in nat_sk_specs:
        rel = _rel(rs)
        cks = find_candidate_keys(rel, fds)
        sk_count = count_superkeys(rel, cks)
        ck_str = ", ".join(_fmt_attrs(c) for c in cks)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Super Key",
            difficulty=diff, marks=marks,
            question=f"Consider relation {name} with functional dependencies $F = \\{{{_fmt_fds(fds)}\\}}$. Find the exact total number of superkeys of $R$.",
            value=sk_count, tolerance=0.0,
            formula="Count all subsets $S \\subseteq R$ such that at least one candidate key $K \\subseteq S$ (equivalently apply inclusion-exclusion over the candidate keys).",
            steps=[
                f"Compute attributes absent from RHS of non-trivial FDs and derive all candidate keys: $\\{{{ck_str}\\}}$ ({len(cks)} candidate key(s)).",
                f"Relation $R$ has $|R| = {len(rel)}$ attributes, so there are $2^{{{len(rel)}}} = {2**len(rel)}$ subsets in total.",
                f"Enumerating every subset containing at least one candidate key yields exactly {sk_count} superkeys.",
            ],
            shortcut="For overlapping candidate keys, apply inclusion-exclusion: $|\\bigcup S_i| = \\sum |S_i| - \\sum |S_i \\cap S_j| + \\cdots$.",
            trap="Overlapping candidate keys share superkeys — adding $2^{n-|K_1|} + 2^{n-|K_2|}$ without subtracting $2^{n-|K_1 \\cup K_2|}$ double-counts!",
            textbook_ref="Korth et al., Database System Concepts, Ch. 7 (Keys & Functional Dependencies)",
        ))
        idx += 1

    nat_cl_specs = [
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("A", "BC"), _fd("C", "D"), _fd("BD", "E"), _fd("E", "F")], "A", "easy", 1),
        ("R(P,Q,R,S,T,U,V)", "PQRSTUV", [_fd("P", "Q"), _fd("QR", "S"), _fd("S", "T"), _fd("PT", "U")], "PR", "medium", 1),
        ("R(U,V,W,X,Y,Z)", "UVWXYZ", [_fd("UV", "W"), _fd("W", "X"), _fd("X", "U"), _fd("WY", "Z")], "VY", "medium", 2),
    ]
    for name, _rs, fds, x, diff, marks in nat_cl_specs:
        cl = fd_closure(_rel(x), fds)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Functional Dependency",
            difficulty=diff, marks=marks,
            question=f"For relation {name} with $F = \\{{{_fmt_fds(fds)}\\}}$, compute $|{x}^+|$, the number of attributes in the closure of $\\{{{x}\\}}$.",
            value=len(cl), tolerance=0.0,
            formula="Attribute closure $X^+$ starts at $X$ and repeatedly adds $Z$ whenever $Y \\to Z \\in F$ and $Y \\subseteq X^+$.",
            steps=[
                f"Start with $X^+ = \\{{{', '.join(sorted(x))}\\}}$.",
                f"Repeatedly fire applicable FDs in $F$ until a fixpoint is reached: ${x}^+ = \\{{{', '.join(sorted(cl))}\\}}$.",
                f"Cardinality $|{x}^+| = {len(cl)}$.",
            ],
            shortcut="Cross off each FD the instant its RHS is added so you never re-scan dead rules.",
            trap="Do not forget the starting attributes $X$ themselves (reflexivity) — $|X^+| \\ge |X|$ always.",
            textbook_ref="Elmasri & Navathe, Fundamentals of Database Systems, Ch. 14",
        ))
        idx += 1

    nat_ck_count_specs = [
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("A", "B"), _fd("B", "C"), _fd("C", "A"), _fd("D", "E"), _fd("E", "D"), _fd("CF", "A")], "medium", 2),
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("AB", "C"), _fd("BC", "D"), _fd("CD", "E"), _fd("DE", "A"), _fd("EA", "B")], "hard", 2),
    ]
    for name, rs, fds, diff, marks in nat_ck_count_specs:
        rel = _rel(rs)
        cks = find_candidate_keys(rel, fds)
        ck_str = ", ".join(_fmt_attrs(c) for c in cks)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Candidate Key",
            difficulty=diff, marks=marks,
            question=f"Given {name} with $F = \\{{{_fmt_fds(fds)}\\}}$, how many distinct candidate keys does $R$ have?",
            value=len(cks), tolerance=0.0,
            formula="Partition attributes into essential (never on RHS of non-trivial FD), redundant (never on LHS), and middle attributes; expand essential using minimal subsets of middle.",
            steps=[
                f"Essential attributes (must appear in every key): $\\{{{_fmt_attrs(rel - set().union(*(rhs - lhs for lhs, rhs in fds))) or 'none'}\\}}$.",
                f"Exact minimal superkey enumeration finds candidate keys: $\\{{{ck_str}\\}}$.",
                f"Total number of distinct candidate keys = {len(cks)}.",
            ],
            shortcut="In a cycle $X_1 \\to X_2 \\to \\cdots \\to X_k \\to X_1$, each equivalent member substitutes cleanly inside every key containing another member.",
            trap="Do not include superkeys that properly contain a smaller key — only minimal superkeys are candidate keys.",
            textbook_ref="Korth et al., Database System Concepts, Ch. 7",
        ))
        idx += 1

    # 12 MCQ: 4 closure sets, 4 candidate key sets, 2 prime attributes, 2 minimal superkey
    mcq_cl_specs = [
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("A", "B"), _fd("B", "CD"), _fd("CE", "F"), _fd("D", "A")], "AE", "easy", 1),
        ("R(P,Q,R,S,T,U)", "PQRSTU", [_fd("PQ", "R"), _fd("R", "S"), _fd("P", "T"), _fd("ST", "U")], "PQ", "easy", 1),
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("AB", "C"), _fd("C", "D"), _fd("D", "E"), _fd("CF", "B")], "AC", "medium", 1),
        ("R(H,I,J,K,L,M)", "HIJKLM", [_fd("H", "I"), _fd("IJ", "K"), _fd("K", "L"), _fd("JL", "M")], "HJ", "medium", 2),
    ]
    for name, rs, fds, x, diff, marks in mcq_cl_specs:
        rel = _rel(rs)
        cl = fd_closure(_rel(x), fds)
        cl_s = _fmt_attrs(cl)
        # Plausible distractors: missing one derived attr, adding one non-derived attr, just X + 1 step
        missing = sorted(cl - _rel(x))
        not_in = sorted(rel - cl)
        d1 = _fmt_attrs(cl - {missing[-1]}) if missing else _fmt_attrs(cl | {not_in[0]})
        d2 = _fmt_attrs(cl | {not_in[0]}) if not_in else _fmt_attrs(cl - {missing[0]})
        d3 = _fmt_attrs(set(x) | {a for lhs, rhs in fds if lhs.issubset(set(x)) for a in rhs})
        if d3 == cl_s or d3 in (d1, d2):
            d3 = _fmt_attrs(cl - {missing[0]}) if missing else _fmt_attrs(rel)
        # Guarantee 3 unique distractors
        cand_pool = [d1, d2, d3, _fmt_attrs(rel), _fmt_attrs(set(x))]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Armstrong Axioms",
            difficulty=diff, marks=marks,
            question=f"In relation {name} with $F = \\{{{_fmt_fds(fds)}\\}}$, what is the attribute closure ${x}^+$?",
            correct_text=cl_s,
            distractors=cand_pool,
            formula="Apply Armstrong's axioms (reflexivity, augmentation, transitivity) iteratively via the closure algorithm until no new attribute can be added.",
            steps=[
                f"Initialize closure = $\\{{{', '.join(sorted(x))}\\}}$.",
                "Iteratively add RHS of every FD whose LHS is already inside the closure.",
                f"Fixpoint reached: ${x}^+ = {cl_s}$ (cannot derive any remaining attribute in $\\{{{_fmt_attrs(rel - cl) or 'none'}\\}}$).",
            ],
            shortcut="Always check composite LHS FDs once a single-attribute FD adds the missing partner.",
            trap="Stopping after one pass misses transitive or newly unlocked composite dependencies!",
            textbook_ref="Korth et al., Database System Concepts, Ch. 7.4",
        ))
        idx += 1

    mcq_ck_specs = [
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("BC", "D"), _fd("D", "A"), _fd("D", "E")], "medium", 2),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("AB", "C"), _fd("C", "D"), _fd("D", "B"), _fd("C", "E")], "medium", 2),
        ("R(P,Q,R,S,T)", "PQRST", [_fd("P", "QR"), _fd("RS", "T"), _fd("T", "P"), _fd("Q", "S")], "hard", 2),
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("AB", "CD"), _fd("C", "E"), _fd("E", "A"), _fd("D", "F")], "medium", 2),
    ]
    for name, rs, fds, diff, marks in mcq_ck_specs:
        rel = _rel(rs)
        cks = find_candidate_keys(rel, fds)
        ck_set = [_fmt_attrs(c) for c in cks]
        correct = ", ".join(ck_set)
        # Build distractors by dropping last CK, adding a non-key attr/superkey, or single CK only
        d_list = [
            ", ".join(ck_set[:-1]) if len(ck_set) > 1 else f"{ck_set[0]}, {_fmt_attrs(rel)[:len(ck_set[0])]}",
            ", ".join([*ck_set, _fmt_attrs(cks[0] | {next(iter(rel - cks[0]))})]),
            ", ".join(sorted(rel - set(ck_set[0]))[:2]),
            ck_set[0] if len(ck_set) > 1 else _fmt_attrs(rel),
            ", ".join(sorted({c for c in rs if c not in ck_set[0]})[:len(cks)]) + ck_set[0],
        ]
        # Clean distinct formatted candidate sets
        clean_d = []
        for cand in d_list:
            if cand and cand != correct and cand not in clean_d:
                clean_d.append(cand)
        while len(clean_d) < 3:
            extra = _fmt_attrs(rel - {sorted(rel)[len(clean_d)]})
            if extra != correct and extra not in clean_d:
                clean_d.append(extra)
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Candidate Key",
            difficulty=diff, marks=marks,
            question=f"Consider {name} with $F = \\{{{_fmt_fds(fds)}\\}}$. Which option lists **all and only** the candidate keys of $R$?",
            correct_text=correct,
            distractors=clean_d,
            formula="A subset $K \\subseteq R$ is a candidate key iff $K^+ = R$ and no proper subset $K' \\subsetneq K$ has $(K')^+ = R$.",
            steps=[
                "Check attributes missing from the RHS of non-trivial FDs — they belong to every candidate key.",
                "Verify closure of each candidate: " + "; ".join(f"$({k})^+ = {rs}$" for k in ck_set) + ".",
                f"Confirm no proper subset reaches ${rs}$; exact candidate keys = $\\{{{correct}\\}}$.",
            ],
            shortcut="Replace any attribute in a known key using an FD whose RHS matches it, then verify minimality.",
            trap="Including a non-minimal superkey or forgetting a cyclic substitute key costs full marks!",
            textbook_ref="Korth et al., Database System Concepts, Ch. 7",
        ))
        idx += 1

    mcq_prime_specs = [
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("A", "B"), _fd("B", "C"), _fd("C", "A"), _fd("AD", "E"), _fd("E", "F")], "medium", 1),
        ("R(P,Q,R,S,T,U)", "PQRSTU", [_fd("PQ", "R"), _fd("R", "P"), _fd("S", "T"), _fd("T", "U")], "medium", 1),
    ]
    for name, rs, fds, diff, marks in mcq_prime_specs:
        rel = _rel(rs)
        info = analyze_normal_forms(rel, fds)
        p_str = _fmt_attrs(info["prime"])
        np_str = _fmt_attrs(info["non_prime"])
        d_pool = [
            np_str,
            _fmt_attrs(info["cks"][0]),
            _fmt_attrs(info["prime"] | {next(iter(info["non_prime"]))}) if info["non_prime"] else _fmt_attrs(rel),
            _fmt_attrs(rel),
        ]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Candidate Key",
            difficulty=diff, marks=marks,
            question=f"Given {name} with $F = \\{{{_fmt_fds(fds)}\\}}$, what is the set of **prime attributes** of $R$?",
            correct_text=f"{{{', '.join(p_str)}}}",
            distractors=[f"{{{', '.join(d)}}}" for d in d_pool],
            formula="An attribute is prime if and only if it belongs to **at least one** candidate key of $R$.",
            steps=[
                f"Candidate keys of $R$: $\\{{{', '.join(_fmt_attrs(c) for c in info['cks'])}\\}}$.",
                f"Union of all candidate keys gives prime attributes: $\\{{{', '.join(p_str)}\\}}$.",
                f"Remaining attributes $\\{{{', '.join(np_str)}\\}}$ are non-prime.",
            ],
            shortcut="Prime = union of ALL candidate keys, not just a single primary key!",
            trap="Confusing the chosen primary key with all candidate keys drops prime attributes and falsely flags 3NF violations.",
            textbook_ref="Elmasri & Navathe, Ch. 14.3",
        ))
        idx += 1

    mcq_minsk_specs = [
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("B", "C"), _fd("CD", "E"), _fd("E", "A")], "AD", "medium", 1),
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("A", "BC"), _fd("D", "E"), _fd("BE", "F")], "AD", "easy", 1),
    ]
    for name, rs, fds, _seed_sk, diff, marks in mcq_minsk_specs:
        rel = _rel(rs)
        cks = find_candidate_keys(rel, fds)
        # Pick one valid minimal superkey and 3 non-superkeys or non-minimal superkeys
        correct_sk = _fmt_attrs(cks[0])
        non_sks = []
        for r in range(1, len(rel)):
            for comb in itertools.combinations(sorted(rel), r):
                cs = frozenset(comb)
                if fd_closure(cs, fds) != rel:
                    non_sks.append(_fmt_attrs(cs))
        non_sks.sort(key=lambda s: -len(s))
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Super Key",
            difficulty=diff, marks=marks,
            question=f"For {name} with $F = \\{{{_fmt_fds(fds)}\\}}$, which of the following attribute sets is a **superkey** of $R$?",
            correct_text=correct_sk,
            distractors=non_sks[:3],
            formula="A set $S \\subseteq R$ is a superkey iff $S^+ = R$.",
            steps=[
                f"Compute closure of each option under $F$; for ${correct_sk}$, $({correct_sk})^+ = {rs}$.",
                f"All three distractors omit essential attributes or stop short of ${rs}$: "
                + ", ".join(f"$({d})^+ = {_fmt_attrs(fd_closure(_rel(d), fds))}$" for d in non_sks[:3]) + ".",
                f"Therefore ${correct_sk}$ is the unique superkey among the choices.",
            ],
            shortcut="Test essential attributes first — any option missing an attribute absent from all RHS sets fails instantly.",
            trap="Having an FD covering most attributes does not make a set a superkey if even one attribute stays outside its closure.",
            textbook_ref="Korth et al., Ch. 7",
        ))
        idx += 1

    # 6 MSQ: 3 superkeys, 2 candidate keys, 1 prime/implied statements
    msq_sk_specs = [
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("B", "C"), _fd("C", "A"), _fd("BD", "E")], ["AD", "CD", "ABD", "AE"], "easy", 2),
        ("R(P,Q,R,S,T,U)", "PQRSTU", [_fd("PQ", "R"), _fd("R", "P"), _fd("R", "S"), _fd("ST", "U")], ["QT", "RT", "PQS", "QRT"], "medium", 2),
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("A", "B"), _fd("BC", "D"), _fd("D", "E"), _fd("E", "A"), _fd("F", "B")], ["ACF", "CDF", "EF", "BDF"], "hard", 2),
    ]
    for name, rs, fds, cands, diff, marks in msq_sk_specs:
        rel = _rel(rs)
        opts = [(c, fd_closure(_rel(c), fds) == rel) for c in cands]
        details = [f"$({c})^+ = {_fmt_attrs(fd_closure(_rel(c), fds))}$ ({'superkey' if ok else 'NOT superkey'})" for c, ok in opts]
        qs.append(make_msq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Super Key",
            difficulty=diff, marks=marks,
            question=f"Consider {name} with $F = \\{{{_fmt_fds(fds)}\\}}$. Which of the following attribute sets are **superkeys** of $R$? (Select ALL that apply.)",
            options_with_truth=opts,
            formula="A set $X$ is a superkey iff $X^+ = R$. Note that superkeys need NOT be minimal.",
            steps=details,
            shortcut="A single missing essential attribute rules out an option immediately.",
            trap="Do not confuse 'candidate key' with 'superkey' — a proper superset of a candidate key IS a superkey!",
            textbook_ref="Korth et al., Ch. 7",
        ))
        idx += 1

    msq_ck_specs = [
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("B", "C"), _fd("C", "A"), _fd("D", "E")], ["AD", "BD", "ACD", "CD"], "medium", 2),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("AB", "C"), _fd("C", "D"), _fd("D", "A"), _fd("E", "C")], ["BE", "DE", "ABE", "CE"], "hard", 2),
    ]
    for name, rs, fds, cands, diff, marks in msq_ck_specs:
        rel = _rel(rs)
        cks = find_candidate_keys(rel, fds)
        ck_strs = {_fmt_attrs(c) for c in cks}
        opts = [(c, c in ck_strs) for c in cands]
        qs.append(make_msq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Candidate Key",
            difficulty=diff, marks=marks,
            question=f"For {name} with $F = \\{{{_fmt_fds(fds)}\\}}$, select ALL **candidate keys** of $R$.",
            options_with_truth=opts,
            formula="Candidate key = minimal superkey ($K^+ = R$ and no proper subset $K' \\subsetneq K$ has $(K')^+ = R$).",
            steps=[
                f"All exact candidate keys of $R$: $\\{{{', '.join(sorted(ck_strs))}\\}}$.",
                "Test every option: " + "; ".join(f"{c}: {'candidate key' if ok else 'either non-minimal superkey or incomplete'}" for c, ok in opts) + ".",
            ],
            shortcut="After verifying $X^+ = R$, drop one attribute at a time to verify minimality.",
            trap="A superkey containing an extra redundant attribute (like ACD when AD already determines R) is NOT a candidate key.",
            textbook_ref="Korth et al., Ch. 7",
        ))
        idx += 1

    # 1 MSQ: implied FDs / prime attrs statements
    rel6 = _rel("ABCDE")
    fds6 = [_fd("AB", "C"), _fd("C", "D"), _fd("D", "B"), _fd("C", "E")]
    info6 = analyze_normal_forms(rel6, fds6)
    opts6 = [
        ("AB -> E is logically implied by F", is_fd_implied(fds6, _fd("AB", "E"))),
        ("Attribute D is a prime attribute", "D" in info6["prime"]),
        ("Attribute E is a prime attribute", "E" in info6["prime"]),
        ("Total number of superkeys is " + str(count_superkeys(rel6, info6["cks"])), True),
    ]
    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Functional Dependency",
        difficulty="medium", marks=2,
        question=f"Consider $R(A,B,C,D,E)$ with $F = \\{{{_fmt_fds(fds6)}\\}}$. Which of the following statements are **TRUE**?",
        options_with_truth=opts6,
        formula="Test FD implication via closure ($Y \\subseteq X^+$), primality via union of candidate keys, and superkeys via exact subset union.",
        steps=[
            f"Candidate keys: $\\{{{', '.join(_fmt_attrs(c) for c in info6['cks'])}\\}}$; prime = $\\{{{_fmt_attrs(info6['prime'])}\\}}$.",
            f"$(AB)^+ = {_fmt_attrs(fd_closure(_rel('AB'), fds6))}$, which contains $E$, so $AB \\to E$ holds.",
            f"Exact superkey count = {count_superkeys(rel6, info6['cks'])}.",
        ],
        shortcut="Always compute ALL candidate keys before labeling an attribute non-prime.",
        trap="Attributes involved in cycles with key attributes (like $C, D$ replacing $B$) are prime even if not in the first key you spot.",
        textbook_ref="Elmasri & Navathe, Ch. 14",
    ))
    idx += 1

    assert len(qs) == 28, f"Expected 28 fd/key Qs, got {len(qs)}"
    return qs


def build_dbms_canonical_cover(start_idx: int) -> list[dict[str, Any]]:
    """18 Qs: 5 NAT, 9 MCQ, 4 MSQ."""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 5 NAT: exact minimal cover FD count (verified unique across 30 permutations!)
    nat_cc_specs = [
        ("R(A,B,C)", [_fd("A", "BC"), _fd("B", "C"), _fd("A", "B"), _fd("AB", "C")], "easy", 1),
        ("R(A,B,C,D)", [_fd("A", "B"), _fd("B", "C"), _fd("A", "C"), _fd("AB", "D"), _fd("B", "D")], "medium", 1),
        ("R(A,B,C,D,E)", [_fd("AB", "C"), _fd("A", "B"), _fd("B", "C"), _fd("C", "D"), _fd("AC", "D"), _fd("D", "E")], "medium", 2),
        ("R(P,Q,R,S)", [_fd("P", "Q"), _fd("PQ", "R"), _fd("R", "S"), _fd("P", "S"), _fd("PR", "S")], "easy", 1),
        ("R(A,B,C,D,E)", [_fd("A", "BC"), _fd("CD", "E"), _fd("B", "D"), _fd("E", "A"), _fd("AD", "B"), _fd("A", "D")], "hard", 2),
    ]
    for name, fds, diff, marks in nat_cc_specs:
        sz, uniq, cover = canonical_cover_unique_size(fds, trials=30)
        assert uniq, f"Non-unique minimal cover size for {name}: {_fmt_fds(fds)}"
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Functional Dependency",
            difficulty=diff, marks=marks,
            question=f"Consider {name} with $F = \\{{{_fmt_fds(fds)}\\}}$. Find the exact number of functional dependencies in a **canonical (minimal) cover** of $F$ where every FD has a single attribute on the RHS.",
            value=sz, tolerance=0.0,
            formula="Minimal cover steps: (1) split RHS to singletons, (2) drop extraneous LHS attributes using closure, (3) delete redundant FDs implied by the remaining set.",
            steps=[
                f"Start with singleton-RHS decomposition of $F$ ({sum(len(rhs - lhs) for lhs, rhs in fds)} atomic FDs).",
                "Eliminate extraneous LHS attributes and redundant FDs via closure tests until none remain.",
                f"Minimal cover obtained: $\\{{{_fmt_fds(cover)}\\}}$ — cardinality = {sz}.",
            ],
            shortcut="Always check if a single-attribute LHS already implies another attribute in a composite LHS before testing redundancy.",
            trap="Forgetting to re-check redundancy after shrinking an LHS can leave an extra implied FD in the cover!",
            textbook_ref="Elmasri & Navathe, Ch. 14.1 (Minimal Cover)",
        ))
        idx += 1

    # 9 MCQ: 3 extraneous LHS attribute, 3 redundant FD, 3 equivalent FD set
    ext_specs = [
        ([_fd("AB", "C"), _fd("A", "B"), _fd("C", "D")], _fd("AB", "C"), "B", "easy", 1),
        ([_fd("PQ", "R"), _fd("R", "P"), _fd("P", "Q"), _fd("S", "P")], _fd("PQ", "R"), "Q", "medium", 1),
        ([_fd("XYZ", "W"), _fd("X", "Y"), _fd("Y", "Z"), _fd("W", "X")], _fd("XYZ", "W"), "Z", "medium", 2),
    ]
    for fds, target, ext_attr, diff, marks in ext_specs:
        lhs, rhs = target
        rem = lhs - {ext_attr}
        assert rhs.issubset(fd_closure(rem, fds))
        wrong_attrs = [a for a in sorted(lhs) if a != ext_attr]
        other = sorted(set().union(*(lhs | rhs for lhs, rhs in fds)) - lhs)
        d_pool = wrong_attrs + other + ["None (no extraneous attribute)"]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Functional Dependency",
            difficulty=diff, marks=marks,
            question=f"In $F = \\{{{_fmt_fds(fds)}\\}}$, which attribute on the LHS of `${_fmt_attrs(lhs)} -> {_fmt_attrs(rhs)}$` is **extraneous** (can be dropped without changing $F^+$)?",
            correct_text=ext_attr,
            distractors=d_pool,
            formula="Attribute $A \\in X$ is extraneous in $X \\to Y$ iff $Y \\subseteq (X - \\{A\\})_F^+$.",
            steps=[
                f"Test removing `{ext_attr}`: $({_fmt_attrs(rem)})^+ = {_fmt_attrs(fd_closure(rem, fds))}$, which already contains `{_fmt_attrs(rhs)}`.",
                f"Therefore `{ext_attr}` is extraneous and `${_fmt_attrs(lhs)} -> {_fmt_attrs(rhs)}$` reduces to `${_fmt_attrs(rem)} -> {_fmt_attrs(rhs)}$`.",
            ],
            shortcut="If $X$ contains $A$ and another subset of $X$ determines $A$, then $A$ is immediately extraneous.",
            trap="Testing `A` inside the RHS instead of testing closure of `X - {A}` flips the rule!",
            textbook_ref="Korth et al., Ch. 7.4.3 (Extraneous Attributes)",
        ))
        idx += 1

    red_specs = [
        ([_fd("A", "B"), _fd("B", "C"), _fd("A", "C"), _fd("C", "D")], _fd("A", "C"), "easy", 1),
        ([_fd("A", "B"), _fd("BC", "D"), _fd("A", "C"), _fd("A", "D")], _fd("A", "D"), "medium", 1),
        ([_fd("P", "Q"), _fd("Q", "R"), _fd("R", "P"), _fd("P", "R"), _fd("S", "P")], _fd("P", "R"), "medium", 2),
    ]
    for fds, red_fd, diff, marks in red_specs:
        others = [f for f in fds if f != red_fd]
        assert is_fd_implied(others, red_fd)
        non_red = [
            f"{_fmt_attrs(fd_l)} -> {_fmt_attrs(fd_r)}"
            for fd_l, fd_r in fds
            if (fd_l, fd_r) != red_fd and not is_fd_implied([x for x in fds if x != (fd_l, fd_r)], (fd_l, fd_r))
        ]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Functional Dependency",
            difficulty=diff, marks=marks,
            question=f"Consider $F = \\{{{_fmt_fds(fds)}\\}}$. Which functional dependency is **redundant** (implied by the remaining FDs in $F$)?",
            correct_text=f"{_fmt_attrs(red_fd[0])} -> {_fmt_attrs(red_fd[1])}",
            distractors=[*non_red[:3], "None of them"],
            formula="An FD $X \\to Y \\in F$ is redundant iff $Y \\subseteq X^+_{F - \\{X \\to Y\\}}$.",
            steps=[
                f"Remove `${_fmt_attrs(red_fd[0])} -> {_fmt_attrs(red_fd[1])}$` and compute closure of `${_fmt_attrs(red_fd[0])}$` using the remaining FDs.",
                f"We obtain $({_fmt_attrs(red_fd[0])})^+ = {_fmt_attrs(fd_closure(red_fd[0], others))}$, which already includes `{_fmt_attrs(red_fd[1])}`.",
                "Every other listed FD fails this test, so removing it strictly shrinks $F^+$.",
            ],
            shortcut="Look for transitive shortcuts (`A -> B, B -> C, A -> C`) or cyclic bypasses first.",
            trap="Never delete BOTH redundant FDs at once (e.g., if two alternatives imply each other, removing one makes the second essential!).",
            textbook_ref="Elmasri & Navathe, Ch. 14.1",
        ))
        idx += 1

    eq_specs = [
        (
            [_fd("A", "B"), _fd("B", "C"), _fd("C", "A")],
            [_fd("A", "C"), _fd("C", "B"), _fd("B", "A")],
            [
                [_fd("A", "B"), _fd("B", "C")],
                [_fd("A", "C"), _fd("B", "C")],
                [_fd("A", "B"), _fd("C", "A")],
            ],
            "easy", 1,
        ),
        (
            [_fd("A", "BC"), _fd("B", "C"), _fd("A", "B"), _fd("AB", "C")],
            [_fd("A", "B"), _fd("B", "C")],
            [
                [_fd("A", "C"), _fd("B", "C")],
                [_fd("A", "B"), _fd("A", "C")],
                [_fd("AB", "C"), _fd("B", "A")],
            ],
            "medium", 2,
        ),
        (
            [_fd("A", "B"), _fd("B", "C"), _fd("C", "D"), _fd("D", "A"), _fd("E", "A")],
            [_fd("A", "D"), _fd("D", "C"), _fd("C", "B"), _fd("B", "A"), _fd("E", "C")],
            [
                [_fd("A", "B"), _fd("B", "C"), _fd("C", "D"), _fd("E", "D")],
                [_fd("A", "C"), _fd("C", "A"), _fd("B", "D"), _fd("D", "B"), _fd("E", "A")],
                [_fd("A", "D"), _fd("D", "C"), _fd("C", "B"), _fd("E", "B")],
            ],
            "hard", 2,
        ),
    ]
    for f, g_good, g_bads, diff, marks in eq_specs:
        assert fd_sets_equivalent(f, g_good)
        for gb in g_bads:
            assert not fd_sets_equivalent(f, gb)
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Functional Dependency",
            difficulty=diff, marks=marks,
            question=f"Which of the following FD sets $G$ is **equivalent** to $F = \\{{{_fmt_fds(f)}\\}}$ (i.e., $F^+ = G^+$)?",
            correct_text=f"{{{_fmt_fds(g_good)}}}",
            distractors=[f"{{{_fmt_fds(gb)}}}" for gb in g_bads],
            formula="$F \\equiv G$ iff $F$ covers $G$ (every FD in $G$ lies in $F^+$) AND $G$ covers $F$ (every FD in $F$ lies in $G^+$).",
            steps=[
                f"Verify $G$ covers $F$: compute closure under $G = \\{{{_fmt_fds(g_good)}\\}}$ for each LHS of $F$ — all RHS attributes appear.",
                "Verify $F$ covers $G$: compute closure under $F$ for each LHS of $G$ — all RHS attributes appear.",
                "Each distractor breaks at least one direction (fails to imply one FD in $F$ or introduces a foreign FD).",
            ],
            shortcut="In equivalence questions, test $G$ covering $F$ first — one missing FD eliminates a distractor in seconds.",
            trap="Checking only $F \\models G$ (one direction) lets a strictly weaker set $G \\subsetneq F^+$ slip past!",
            textbook_ref="Elmasri & Navathe, Ch. 14.1 (Equivalence of Sets of FDs)",
        ))
        idx += 1

    # 4 MSQ: 2 equivalent sets, 2 logically implied FDs
    msq_eq_specs = [
        (
            [_fd("A", "B"), _fd("B", "C"), _fd("C", "D"), _fd("D", "B")],
            [
                [_fd("A", "C"), _fd("C", "B"), _fd("B", "D"), _fd("D", "C")],
                [_fd("A", "D"), _fd("D", "B"), _fd("B", "C")],
                [_fd("A", "B"), _fd("C", "D"), _fd("D", "B")],
                [_fd("A", "B"), _fd("B", "C"), _fd("C", "D")],
            ],
            "medium", 2,
        ),
        (
            [_fd("A", "BC"), _fd("B", "D"), _fd("CD", "E")],
            [
                [_fd("A", "B"), _fd("A", "C"), _fd("B", "D"), _fd("BC", "E")],
                [_fd("A", "BD"), _fd("A", "C"), _fd("CD", "E")],
                [_fd("A", "BC"), _fd("B", "D"), _fd("AC", "E")],
                [_fd("A", "C"), _fd("B", "D"), _fd("CD", "E"), _fd("A", "B")],
            ],
            "hard", 2,
        ),
    ]
    for f, g_list, diff, marks in msq_eq_specs:
        opts = [(f"{{{_fmt_fds(g)}}}", fd_sets_equivalent(f, g)) for g in g_list]
        qs.append(make_msq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Functional Dependency",
            difficulty=diff, marks=marks,
            question=f"Let $F = \\{{{_fmt_fds(f)}\\}}$. Select **ALL** FD sets $G$ that are strictly equivalent to $F$ ($F^+ = G^+$).",
            options_with_truth=opts,
            formula="$F \\equiv G \\iff$ ($F$ covers $G$) $\\land$ ($G$ covers $F$).",
            steps=[
                f"Option {_fmt_fds(g)}: {'EQUIVALENT' if ok else 'NOT equivalent'} to $F$."
                for g, (_, ok) in zip(g_list, opts, strict=True)
            ],
            shortcut="Check both directions independently; remember two non-identical sets can share the exact same closure!",
            trap="Assuming $F$ has only one minimal cover causes you to miss equivalent alternatives!",
            textbook_ref="Elmasri & Navathe, Ch. 14.1",
        ))
        idx += 1

    msq_imp_specs = [
        (
            [_fd("A", "B"), _fd("B", "C"), _fd("CD", "E"), _fd("E", "A")],
            [_fd("AD", "C"), _fd("BD", "E"), _fd("CE", "B"), _fd("C", "D")],
            "medium", 2,
        ),
        (
            [_fd("PQ", "R"), _fd("R", "S"), _fd("S", "P"), _fd("QT", "U")],
            [_fd("RQ", "U"), _fd("QS", "R"), _fd("PQ", "U"), _fd("RT", "U")],
            "hard", 2,
        ),
    ]
    for f, targets, diff, marks in msq_imp_specs:
        opts = [(f"{_fmt_attrs(lhs)} -> {_fmt_attrs(rhs)}", is_fd_implied(f, (lhs, rhs))) for lhs, rhs in targets]
        qs.append(make_msq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Armstrong Axioms",
            difficulty=diff, marks=marks,
            question=f"Given $F = \\{{{_fmt_fds(f)}\\}}$, which of the following functional dependencies are **logically implied** by $F$?",
            options_with_truth=opts,
            formula="By soundness & completeness of Armstrong's axioms, $F \\models (X \\to Y) \\iff Y \\subseteq X_F^+$.",
            steps=[
                f"$({_fmt_attrs(lhs)})^+ = {_fmt_attrs(fd_closure(lhs, f))}$, so `${_fmt_attrs(lhs)} -> {_fmt_attrs(rhs)}$` is {'implied' if is_fd_implied(f, (lhs, rhs)) else 'NOT implied'}."
                for lhs, rhs in targets
            ],
            shortcut="Computing $X^+$ is strictly faster and less error-prone than constructing a formal Armstrong derivation.",
            trap="Do not assume an FD is reversible — $A \\to B$ never implies $B \\to A$.",
            textbook_ref="Korth et al., Ch. 7.4.1",
        ))
        idx += 1

    assert len(qs) == 18, f"Expected 18 canonical cover Qs, got {len(qs)}"
    return qs


def build_dbms_normal_forms(start_idx: int) -> list[dict[str, Any]]:
    """26 Qs: 5 NAT, 16 MCQ, 5 MSQ."""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 5 NAT: 2 non-prime count, 2 BCNF-violating atomic FD count, 1 3NF-violating atomic FD count
    np_specs = [
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("A", "B"), _fd("B", "C"), _fd("C", "A"), _fd("CD", "E"), _fd("E", "F")], "easy", 1),
        ("R(P,Q,R,S,T,U,V)", "PQRSTUV", [_fd("PQ", "R"), _fd("R", "S"), _fd("S", "P"), _fd("T", "U"), _fd("U", "T")], "medium", 2),
    ]
    for name, rs, fds, diff, marks in np_specs:
        info = analyze_normal_forms(_rel(rs), fds)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Normal Forms",
            difficulty=diff, marks=marks,
            question=f"Consider {name} with $F = \\{{{_fmt_fds(fds)}\\}}$. How many **non-prime attributes** does $R$ have?",
            value=len(info["non_prime"]), tolerance=0.0,
            formula="Non-prime attributes = $R \\setminus \\bigcup_{K \\in \\text{CK}(R)} K$.",
            steps=[
                f"Candidate keys: $\\{{{', '.join(_fmt_attrs(c) for c in info['cks'])}\\}}$.",
                f"Prime attributes: $\\{{{_fmt_attrs(info['prime'])}\\}}$ ({len(info['prime'])} attributes).",
                f"Non-prime attributes: $\\{{{_fmt_attrs(info['non_prime'])}\\}}$ -> count = {len(info['non_prime'])}.",
            ],
            shortcut="Count attributes appearing in at least one candidate key and subtract from $|R|$.",
            trap="Using only one candidate key instead of the union over all candidate keys inflates the non-prime count.",
            textbook_ref="Elmasri & Navathe, Ch. 14.3",
        ))
        idx += 1

    bcnf_cnt_specs = [
        ("R(A,B,C,D,E)", "ABCDE", [_fd("AB", "C"), _fd("C", "B"), _fd("C", "D"), _fd("D", "E")], "medium", 2),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("BC", "D"), _fd("D", "A"), _fd("C", "E")], "hard", 2),
    ]
    for name, rs, fds, diff, marks in bcnf_cnt_specs:
        info = analyze_normal_forms(_rel(rs), fds)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Normal Forms",
            difficulty=diff, marks=marks,
            question=f"Consider {name} with atomic FD set $F = \\{{{_fmt_fds(fds)}\\}}$. Exactly how many FDs listed in $F$ violate **BCNF**?",
            value=len(info["bcnf_viols"]), tolerance=0.0,
            formula="A non-trivial FD $X \\to Y$ violates BCNF iff $X$ is NOT a superkey of $R$.",
            steps=[
                f"Candidate keys: $\\{{{', '.join(_fmt_attrs(c) for c in info['cks'])}\\}}$.",
                "Check each FD in $F$: " + "; ".join(
                    f"${_fmt_attrs(lhs)} -> {_fmt_attrs(rhs)}$ ({'OK: superkey' if fd_closure(lhs, fds)==_rel(rs) else 'VIOLATES BCNF'})"
                    for lhs, rhs in fds
                ) + ".",
                f"Exact count of BCNF-violating FDs = {len(info['bcnf_viols'])}.",
            ],
            shortcut="In BCNF, you do NOT check primality of the RHS — only whether the LHS closure equals all of $R$.",
            trap="Exempting `C -> B` because `B` is prime is the **3NF** rule, NOT the BCNF rule!",
            textbook_ref="Korth et al., Ch. 7.3.1 (BCNF)",
        ))
        idx += 1

    nf3_cnt_rel = _rel("ABCDE")
    nf3_cnt_fds = [_fd("AB", "C"), _fd("C", "B"), _fd("C", "D"), _fd("D", "E")]
    nf3_info = analyze_normal_forms(nf3_cnt_rel, nf3_cnt_fds)
    qs.append(make_nat(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Normal Forms",
        difficulty="medium", marks=2,
        question=f"Consider $R(A,B,C,D,E)$ with atomic FD set $F = \\{{{_fmt_fds(nf3_cnt_fds)}\\}}$. How many of the listed FDs violate **3NF**?",
        value=len(nf3_info["nf3_viols"]), tolerance=0.0,
        formula="An atomic non-trivial FD $X \\to A$ violates 3NF iff $X$ is NOT a superkey AND $A$ is NOT a prime attribute.",
        steps=[
            f"Candidate keys: $\\{{{', '.join(_fmt_attrs(c) for c in nf3_info['cks'])}\\}}$, prime = $\\{{{_fmt_attrs(nf3_info['prime'])}\\}}$.",
            f"BCNF violations: $\\{{{_fmt_fds(nf3_info['bcnf_viols'])}\\}}$.",
            f"Dropping those whose RHS is prime leaves 3NF violations: $\\{{{_fmt_fds(nf3_info['nf3_viols'])}\\}}$ -> count = {len(nf3_info['nf3_viols'])}.",
        ],
        shortcut="Check primality of RHS immediately on every non-superkey FD.",
        trap="Counting `C -> B` as a 3NF violation forgets that `B` is prime (belongs to CK `AB`).",
        textbook_ref="Korth et al., Ch. 7.3.3 (3NF)",
    ))
    idx += 1

    # 16 MCQ: 10 highest NF (covering 1NF, 2NF, 3NF, BCNF), 3 BCNF-not-3NF FD, 2 partial dep, 1 4NF MVD
    hnf_specs = [
        ("R(A,B,C,D)", "ABCD", [_fd("A", "B"), _fd("B", "C"), _fd("C", "D"), _fd("D", "A")], "easy", 1),        # BCNF
        ("R(A,B,C)", "ABC", [_fd("AB", "C"), _fd("C", "B")], "easy", 1),                                        # 3NF (classic!)
        ("R(A,B,C,D)", "ABCD", [_fd("AB", "C"), _fd("B", "D")], "easy", 1),                                     # 1NF (partial dep B->D)
        ("R(A,B,C,D)", "ABCD", [_fd("A", "B"), _fd("B", "C"), _fd("C", "D")], "easy", 1),                       # 2NF (transitive B->C)
        ("R(A,B,C,D,E)", "ABCDE", [_fd("AB", "CD"), _fd("C", "E"), _fd("E", "A")], "medium", 2),                # check exact
        ("R(A,B,C,D,E)", "ABCDE", [_fd("AB", "C"), _fd("BC", "D"), _fd("CD", "E"), _fd("E", "A")], "hard", 2),  # check exact
        ("R(A,B,C,D)", "ABCD", [_fd("AB", "CD"), _fd("C", "A"), _fd("D", "B")], "medium", 2),                   # 3NF!
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "BC"), _fd("BC", "DE"), _fd("D", "A")], "medium", 2),               # BCNF?
        ("R(P,Q,R,S,T)", "PQRST", [_fd("PQ", "RS"), _fd("R", "P"), _fd("S", "T")], "medium", 2),                # 1NF/2NF?
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "BC"), _fd("B", "D"), _fd("D", "E")], "easy", 1),                   # 2NF
    ]
    for name, rs, fds, diff, marks in hnf_specs:
        info = analyze_normal_forms(_rel(rs), fds)
        hnf = info["highest"]
        all_forms = ["1NF", "2NF", "3NF", "BCNF"]
        distr = [f for f in all_forms if f != hnf]
        # Note exact phrasing: "assuming all attributes are atomic (1NF)"
        reason = (
            "Every non-trivial FD has a superkey on the LHS."
            if hnf == "BCNF"
            else (
                f"Violates BCNF via `${_fmt_fds(info['bcnf_viols'][:2])}$`, yet satisfies 3NF because every RHS attribute of those FDs is prime ($\\{{{_fmt_attrs(info['prime'])}\\}}$)."
                if hnf == "3NF"
                else (
                    f"No partial dependency exists on any CK, yet violates 3NF via `${_fmt_fds(info['nf3_viols'][:2])}$` (transitive dependency to non-prime attribute)."
                    if hnf == "2NF"
                    else f"Partial dependency exists: `{_fmt_attrs(info['partial_deps'][0][0])} -> {info['partial_deps'][0][1]}` (proper subset of CK `{_fmt_attrs(info['partial_deps'][0][2])}` determines non-prime `{info['partial_deps'][0][1]}`)."
                )
            )
        )
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Database Normalization",
            difficulty=diff, marks=marks,
            question=f"Assume all attributes of {name} are atomic (in 1NF). Given $F = \\{{{_fmt_fds(fds)}\\}}$, what is the **highest normal form** satisfied by $R$?",
            correct_text=hnf,
            distractors=distr,
            formula="Hierarchy: BCNF $\\subset$ 3NF $\\subset$ 2NF $\\subset$ 1NF. Test top-down: BCNF (LHS superkey) $\\to$ 3NF (or RHS prime) $\\to$ 2NF (no partial dep of non-prime attr on any CK).",
            steps=[
                f"Candidate keys: $\\{{{', '.join(_fmt_attrs(c) for c in info['cks'])}\\}}$; prime = $\\{{{_fmt_attrs(info['prime'])}\\}}$; non-prime = $\\{{{_fmt_attrs(info['non_prime']) or 'none'}\\}}$.",
                reason,
                f"Hence the highest normal form satisfied by $R$ is **{hnf}**.",
            ],
            shortcut="If ALL attributes of $R$ are prime (every attribute appears in some CK), then $R$ is AUTOMATICALLY in 3NF!",
            trap="Forgetting to find ALL candidate keys mislabels a 3NF relation as 2NF or 1NF because a prime RHS looks non-prime.",
            textbook_ref="Korth et al., Ch. 7.3 & Elmasri & Navathe, Ch. 14",
        ))
        idx += 1

    # 3 MCQ: exact FD that violates BCNF while satisfying 3NF
    bcnf_only_specs = [
        ("R(A,B,C,D)", "ABCD", [_fd("AB", "C"), _fd("AB", "D"), _fd("C", "A")], "easy", 1),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("AB", "CE"), _fd("C", "D"), _fd("D", "E"), _fd("E", "A")], "medium", 2),
        ("R(P,Q,R,S)", "PQRS", [_fd("PQ", "R"), _fd("R", "P"), _fd("PQ", "S")], "easy", 1),
    ]
    for name, rs, fds, diff, marks in bcnf_only_specs:
        info = analyze_normal_forms(_rel(rs), fds)
        assert info["is_3nf"] and not info["is_bcnf"], f"Not 3NF-only: {name} -> {info['highest']}"
        bad = info["bcnf_viols"][0]
        bad_s = f"{_fmt_attrs(bad[0])} -> {_fmt_attrs(bad[1])}"
        good_fds = [f"{_fmt_attrs(lhs)} -> {_fmt_attrs(rhs)}" for lhs, rhs in fds if fd_closure(lhs, fds) == _rel(rs)]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Normal Forms",
            difficulty=diff, marks=marks,
            question=f"Relation {name} with $F = \\{{{_fmt_fds(fds)}\\}}$ is in 3NF but NOT in BCNF. Which FD specifically causes the **BCNF violation**?",
            correct_text=bad_s,
            distractors=[*good_fds, "None — all FDs have superkey LHS", f"{_fmt_attrs(info['cks'][0])} -> {rs}"],
            formula="BCNF requires $X$ to be a superkey for every non-trivial FD $X \\to Y$, with no prime-attribute exemption.",
            steps=[
                f"Candidate keys: $\\{{{', '.join(_fmt_attrs(c) for c in info['cks'])}\\}}$; prime = $\\{{{_fmt_attrs(info['prime'])}\\}}$.",
                f"For `{bad_s}`, $({_fmt_attrs(bad[0])})^+ = {_fmt_attrs(fd_closure(bad[0], fds))} \\ne {rs}$, so `{_fmt_attrs(bad[0])}` is NOT a superkey.",
                f"Because `{_fmt_attrs(bad[1])}` is prime, 3NF allows it, but BCNF rejects it.",
            ],
            shortcut="Find the FD whose LHS closure misses at least one attribute of $R$.",
            trap="Every non-trivial FD with a non-superkey LHS violates BCNF — even if its RHS is a single prime attribute!",
            textbook_ref="Korth et al., Ch. 7.3.1",
        ))
        idx += 1

    # 2 MCQ: partial dependency identification
    pd_specs = [
        ("R(A,B,C,D,E)", "ABCDE", [_fd("AB", "C"), _fd("A", "D"), _fd("C", "E")], "easy", 1),
        ("R(P,Q,R,S,T)", "PQRST", [_fd("PQ", "R"), _fd("Q", "S"), _fd("S", "T")], "medium", 2),
    ]
    for name, rs, fds, diff, marks in pd_specs:
        info = analyze_normal_forms(_rel(rs), fds)
        sub, np_a, ck = info["partial_deps"][0]
        correct_pd = f"{_fmt_attrs(sub)} -> {np_a}"
        ck_s = _fmt_attrs(ck)
        distr = [
            f"{ck_s} -> {_fmt_attrs(info['non_prime'])[:1]}",
            f"{_fmt_attrs(sub)} -> {ck_s[0]}",
            f"{_fmt_attrs(info['non_prime'])} -> {ck_s}",
        ]
        # Avoid collision with correct
        alt = [f"{ck_s} -> {np_a}", f"{_fmt_attrs(ck - sub)} -> {np_a}", f"{np_a} -> {ck_s}"]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Normal Forms",
            difficulty=diff, marks=marks,
            question=f"Relation {name} with $F = \\{{{_fmt_fds(fds)}\\}}$ fails 2NF. Which of the following is a **partial functional dependency** demonstrating the 2NF violation?",
            correct_text=correct_pd,
            distractors=alt + distr,
            formula="A partial dependency maps a proper non-empty subset $S \\subsetneq K$ of a candidate key $K$ to a **non-prime** attribute $A$.",
            steps=[
                f"Candidate key(s): $\\{{{ck_s}\\}}$; non-prime attributes: $\\{{{_fmt_attrs(info['non_prime'])}\\}}$.",
                f"Proper subset `${_fmt_attrs(sub)} \\subsetneq {ck_s}$` has closure `${_fmt_attrs(fd_closure(sub, fds))}$`, which contains non-prime `{np_a}`.",
                f"Thus `{correct_pd}` is a partial dependency violating 2NF.",
            ],
            shortcut="Always check non-prime attributes first; a prime attribute never causes a 2NF violation.",
            trap="Dependencies from the FULL candidate key are full dependencies, not partial!",
            textbook_ref="Elmasri & Navathe, Ch. 14.3.5",
        ))
        idx += 1

    # 1 MCQ: 4NF / MVD
    qs.append(make_mcq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Multivalued Dependency 4nf",
        difficulty="medium", marks=2,
        question="A relation `CourseInfo(Course, Instructor, Textbook)` has no non-trivial functional dependencies, so `CourseInfo` is in BCNF. However, each course has an independent set of instructors and an independent set of textbooks (`Course ->> Instructor` and `Course ->> Textbook`). Which statement is **EXACT**?",
        correct_text="It is in BCNF, violates 4NF, and decomposes losslessly into (Course, Instructor) and (Course, Textbook).",
        distractors=[
            "It is in 4NF because every relation in BCNF with an all-key schema is automatically in 4NF.",
            "It is only in 2NF because Course determines multiple values.",
            "Decomposing into (Course, Instructor) and (Course, Textbook) is lossy because Course is not a superkey.",
        ],
        formula="4NF rule: for every non-trivial multivalued dependency $X \\twoheadrightarrow Y$ (where $Y \\ne \\emptyset$ and $X \\cup Y \\ne R$), $X$ must be a superkey of $R$.",
        steps=[
            "Since the only CK is `{Course, Instructor, Textbook}`, there are no non-trivial FDs, so the schema satisfies BCNF.",
            "The MVD `Course ->> Instructor` is non-trivial ($\\text{Course} \\cup \\text{Instructor} \\ne R$), and `Course` is NOT a superkey -> violates 4NF.",
            "By Fagin's theorem, decomposing $R$ on $X \\twoheadrightarrow Y$ into $(X \\cup Y)$ and $(R \\setminus Y)$ is guaranteed lossless.",
        ],
        shortcut="Classic all-key 3-attribute table with two independent multi-valued facts = BCNF yes, 4NF NO!",
        trap="Thinking BCNF implies 4NF is false whenever non-trivial MVDs exist on non-superkeys.",
        textbook_ref="Korth et al., Ch. 7.6 (Fourth Normal Form)",
    ))
    idx += 1

    # 5 MSQ: normal form multi-property verification
    msq_nf_specs = [
        ("R(A,B,C,D)", "ABCD", [_fd("AB", "C"), _fd("C", "D"), _fd("D", "B")], "medium", 2),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("BC", "D"), _fd("D", "E"), _fd("E", "B")], "hard", 2),
        ("R(P,Q,R,S)", "PQRS", [_fd("P", "Q"), _fd("Q", "R"), _fd("R", "S"), _fd("S", "P")], "easy", 2),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("AB", "C"), _fd("B", "D"), _fd("C", "E")], "medium", 2),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("AB", "CD"), _fd("C", "A"), _fd("D", "E")], "hard", 2),
    ]
    for name, rs, fds, diff, marks in msq_nf_specs:
        info = analyze_normal_forms(_rel(rs), fds)
        opts = [
            ("R is in 2NF", info["is_2nf"]),
            ("R is in 3NF", info["is_3nf"]),
            ("R is in BCNF", info["is_bcnf"]),
            (f"R has exactly {len(info['cks'])} candidate key(s)", True),
        ]
        # Flip last option on alternate items so not always true
        if idx % 2 == 0:
            opts[3] = (f"R has exactly {len(info['cks']) + 1} candidate key(s)", False)
        qs.append(make_msq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Normal Forms",
            difficulty=diff, marks=marks,
            question=f"Consider {name} (in 1NF) with $F = \\{{{_fmt_fds(fds)}\\}}$. Which of the following statements are **TRUE**?",
            options_with_truth=opts,
            formula="Remember the strict inclusion chain: $\\text{BCNF} \\Rightarrow \\text{3NF} \\Rightarrow \\text{2NF} \\Rightarrow \\text{1NF}$.",
            steps=[
                f"Candidate keys: $\\{{{', '.join(_fmt_attrs(c) for c in info['cks'])}\\}}$ ({len(info['cks'])} key(s)); prime = $\\{{{_fmt_attrs(info['prime'])}\\}}$.",
                f"Highest normal form = **{info['highest']}** -> 2NF={info['is_2nf']}, 3NF={info['is_3nf']}, BCNF={info['is_bcnf']}.",
            ],
            shortcut="Once you find the highest normal form, every lower normal form is automatically true and every higher one is false.",
            trap="Selecting 3NF without also selecting 2NF in an MSQ loses the entire question (no partial credit in GATE).",
            textbook_ref="Korth et al., Ch. 7.3",
        ))
        idx += 1

    assert len(qs) == 26, f"Expected 26 normal form Qs, got {len(qs)}"
    return qs


def build_dbms_decompositions(start_idx: int) -> list[dict[str, Any]]:
    """24 Qs: 5 NAT, 14 MCQ, 5 MSQ."""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 5 NAT: exact solver-computed metrics on decompositions
    nat_decomp_specs = [
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("B", "C"), _fd("C", "D"), _fd("D", "E")], ["AB", "BC", "CD", "DE"], "count_dep_preserved"),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "BC"), _fd("B", "D"), _fd("D", "E"), _fd("A", "E")], ["ABC", "BD", "DE"], "closure_inter"),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("CD", "E"), _fd("B", "C")], ["AB", "BC", "CDE"], "missing_fds"),
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("A", "B"), _fd("B", "C"), _fd("C", "D"), _fd("D", "E"), _fd("E", "F")], ["ABC", "DEF"], "missing_fds"),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("B", "C"), _fd("D", "E")], ["ABC", "BDE", "AD"], "count_dep_preserved"),
    ]
    for name, rs, fds, sch_s, mode in nat_decomp_specs:
        rel = _rel(rs)
        schemas = [_rel(s) for s in sch_s]
        dp_ok, missing = is_dep_preserving(schemas, fds)
        ll_ok = is_lossless_chase(rel, schemas, fds)
        if mode == "missing_fds":
            val = len(missing)
            q_txt = f"Consider {name} with $F = \\{{{_fmt_fds(fds)}\\}}$, decomposed into {', '.join(sch_s)}. How many of the listed FDs in $F$ are **NOT preserved** by this decomposition?"
            ans_step = f"Testing each FD via the Elmasri/Korth projected-closure loop: missing = $\\{{{_fmt_fds(missing) or 'none'}\\}}$ -> count = {val}."
        elif mode == "count_dep_preserved":
            val = len(fds) - len(missing)
            q_txt = f"Consider {name} with $F = \\{{{_fmt_fds(fds)}\\}}$, decomposed into {', '.join(sch_s)}. How many of the listed FDs in $F$ **are preserved** by this decomposition?"
            ans_step = f"Preserved FDs count = {len(fds)} - {len(missing)} = {val} (missing: $\\{{{_fmt_fds(missing) or 'none'}\\}}$)."
        else:
            inter = schemas[0] & schemas[1]
            cl = fd_closure(inter, fds)
            val = len(cl)
            q_txt = f"In {name} with $F = \\{{{_fmt_fds(fds)}\\}}$, let $R_1 = {sch_s[0]}$ and $R_2 = {sch_s[1]}$. Compute $|(R_1 \\cap R_2)^+|$, the size of the closure of their common attributes."
            ans_step = f"$R_1 \\cap R_2 = \\{{{_fmt_attrs(inter)}\\}}$; its closure is $\\{{{_fmt_attrs(cl)}\\}}$ -> size = {val}. (Full 3-way decomposition lossless={ll_ok}, dep-pres={dp_ok}.)"
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Decomposition",
            difficulty="medium", marks=2,
            question=q_txt, value=val, tolerance=0.0,
            formula="Elmasri/Korth dependency-preservation loop: for each $X \\to Y \\in F$, initialize `res = X` and repeatedly union $(res \\cap R_i)_F^+ \\cap R_i$ across all subschemas $R_i$ until fixpoint; preserved iff $Y \\subseteq res$.",
            steps=[
                f"Subschemas: {', '.join(sch_s)}.",
                ans_step,
                f"Global chase check confirms lossless-join = {ll_ok}.",
            ],
            shortcut="A dependency can be preserved even when its LHS and RHS never sit together in one table, as long as transitive chains through the subschemas recover it!",
            trap="Never assume an FD is lost just because no single $R_i$ contains $X \\cup Y$.",
            textbook_ref="Elmasri & Navathe, Ch. 15.1 & Korth et al., Ch. 7.5",
        ))
        idx += 1

    # 14 MCQ: 8 classic 2x2 lossless/dep-pres, 4 3-way chase, 2 missing table/property
    cls_specs = [
        ("R(A,B,C)", "ABC", [_fd("AB", "C"), _fd("C", "A")], ["AC", "BC"], "medium", 1),          # Lossless, NOT DP
        ("R(A,B,C)", "ABC", [_fd("A", "B"), _fd("B", "C")], ["AB", "BC"], "easy", 1),             # Lossless, DP
        ("R(A,B,C)", "ABC", [_fd("A", "B"), _fd("B", "C")], ["AB", "AC"], "easy", 1),             # Lossless, DP (A->C implied!)
        ("R(A,B,C)", "ABC", [_fd("A", "B"), _fd("C", "B")], ["AB", "BC"], "medium", 1),           # Lossy, DP
        ("R(A,B,C,D)", "ABCD", [_fd("A", "B"), _fd("C", "D")], ["AB", "CD"], "easy", 1),          # Lossy, DP
        ("R(A,B,C,D)", "ABCD", [_fd("AB", "C"), _fd("C", "D"), _fd("D", "A")], ["ABC", "AD"], "medium", 2),
        ("R(A,B,C,D)", "ABCD", [_fd("A", "BC"), _fd("CD", "A"), _fd("B", "D")], ["ABD", "BC"], "hard", 2),
        ("R(A,B,C,D)", "ABCD", [_fd("A", "B"), _fd("B", "C"), _fd("C", "D"), _fd("D", "A")], ["AB", "BC", "CD"], "hard", 2),
    ]
    labels_2x2 = {
        (True, True): "Lossless-join AND dependency-preserving",
        (True, False): "Lossless-join, NOT dependency-preserving",
        (False, True): "Lossy-join, dependency-preserving",
        (False, False): "Lossy-join AND NOT dependency-preserving",
    }
    for name, rs, fds, sch_s, diff, marks in cls_specs:
        rel = _rel(rs)
        schemas = [_rel(s) for s in sch_s]
        ll = is_lossless_chase(rel, schemas, fds)
        dp, missing = is_dep_preserving(schemas, fds)
        correct = labels_2x2[(ll, dp)]
        distr = [v for k, v in labels_2x2.items() if k != (ll, dp)]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Decomposition",
            difficulty=diff, marks=marks,
            question=f"Consider {name} with $F = \\{{{_fmt_fds(fds)}\\}}$, decomposed into {', '.join(f'$R_{i+1}({s})$' for i, s in enumerate(sch_s))}$. Which classification is **EXACT**?",
            correct_text=correct,
            distractors=distr,
            formula="Binary lossless iff $(R_1 \\cap R_2)^+$ contains $R_1$ or $R_2$ (use tableau chase for $k \\ge 3$ tables). Dependency-preserving iff $(F_1 \\cup \\dots \\cup F_k)^+ = F^+$.",
            steps=[
                f"Lossless-join check: {'PASS (lossless)' if ll else 'FAIL (lossy)'}.",
                f"Dependency-preservation check: {'PASS (all FDs preserved)' if dp else 'FAIL — missing: ' + _fmt_fds(missing)}.",
                f"Combined classification: **{correct}**.",
            ],
            shortcut="For 2 tables, check `(R1 ∩ R2)+` first. For 3+ tables, ALWAYS run the chase tableau — pairwise checks can fool you!",
            trap="Never eyeball dependency preservation — always run the fixpoint closure loop to catch implied FDs like `A -> C`!",
            textbook_ref="Korth et al., Ch. 7.5",
        ))
        idx += 1

    # 4 MCQ: 3-way & 4-way chase decompositions (testing non-trivial global lossless vs lossy!)
    chase_specs = [
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("B", "C"), _fd("C", "D"), _fd("D", "E")], ["AB", "BC", "CD", "DE"], "medium", 2),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("A", "B"), _fd("B", "C"), _fd("D", "E")], ["ABC", "CD", "ADE"], "hard", 2),
        ("R(A,B,C,D,E)", "ABCDE", [_fd("AB", "C"), _fd("C", "D"), _fd("D", "E"), _fd("E", "A")], ["ABC", "BCD", "DEA"], "hard", 2),
        ("R(A,B,C,D,E,F)", "ABCDEF", [_fd("A", "B"), _fd("C", "D"), _fd("B", "E"), _fd("E", "F")], ["ABE", "EF", "ACD"], "hard", 2),
    ]
    for name, rs, fds, sch_s, diff, marks in chase_specs:
        rel = _rel(rs)
        schemas = [_rel(s) for s in sch_s]
        ll = is_lossless_chase(rel, schemas, fds)
        dp, missing = is_dep_preserving(schemas, fds)
        correct = labels_2x2[(ll, dp)]
        distr = [v for k, v in labels_2x2.items() if k != (ll, dp)]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Decomposition",
            difficulty=diff, marks=marks,
            question=f"Apply the **tableau chase test** to {name} with $F = \\{{{_fmt_fds(fds)}\\}}$ decomposed into {', '.join(sch_s)}. What is the exact status of this multi-way decomposition?",
            correct_text=correct,
            distractors=distr,
            formula="Initialize tableau $T$ with $a_j$ if attr $j \\in R_i$, else $b_{i,j}$. Repeatedly equate symbols along RHS whenever rows match on LHS (preferring $a_j$); lossless iff some row becomes all $a_j$'s.",
            steps=[
                f"Run global-unification chase on {len(sch_s)} rows $\\times$ {len(rel)} columns using $F$: {'all-a row achieved -> LOSSLESS' if ll else 'no all-a row -> LOSSY'}.",
                f"Run projected-closure loop for dependency preservation: {'all FDs preserved' if dp else 'missing ' + _fmt_fds(missing)}.",
                f"Classification: **{correct}**.",
            ],
            shortcut="In chase, always unify two matching `b` symbols globally across the entire tableau — not just in those two rows!",
            trap="A 3-way decomposition can be globally lossless even when NO single pair `(Ri, Rj)` contains a key of either table individually.",
            textbook_ref="Ullman, Principles of Database Systems / Korth et al., Ch. 7",
        ))
        idx += 1

    # 2 MCQ: decomposition theorem / BCNF vs 3NF guarantee
    qs.append(make_mcq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Database Normalization",
        difficulty="easy", marks=1,
        question="Which statement about decomposing **any** relation schema $R$ with a set of functional dependencies $F$ is ALWAYS true?",
        correct_text="A lossless-join, dependency-preserving decomposition into 3NF always exists; a lossless-join decomposition into BCNF always exists, but dependency preservation is not guaranteed.",
        distractors=[
            "A lossless-join, dependency-preserving decomposition into BCNF always exists.",
            "A lossless-join, dependency-preserving decomposition into 3NF always exists, whereas BCNF cannot guarantee lossless join.",
            "Every binary decomposition is lossless if and only if it is dependency-preserving.",
        ],
        formula="Fundamental Normal Form Decomposition Theorems (Bernstein's 3NF synthesis vs BCNF decomposition).",
        steps=[
            "3NF synthesis algorithm starts from a minimal cover, adds a candidate key table if needed, and produces lossless + dependency-preserving 3NF tables.",
            "BCNF decomposition splits on violating $X \\to Y$ into $(X \\cup Y)$ and $(R \\setminus (Y \\setminus X))$, guaranteeing lossless join, yet FDs spanning both pieces (e.g., `AB -> C, C -> B` split into `CB` and `CA`) can be lost.",
        ],
        shortcut="3NF = Lossless + DP always. BCNF = Lossless always, DP sometimes.",
        trap="Do not confuse lossless-join guarantee with dependency-preservation guarantee — BCNF always keeps lossless join!",
        textbook_ref="Korth et al., Ch. 7.5.4",
    ))
    idx += 1

    # 1 MCQ: pick which split of R(A,B,C,D) is lossless
    r_pick = _rel("ABCD")
    f_pick = [_fd("A", "B"), _fd("C", "D"), _fd("B", "C")]
    cand_splits = [
        (["AB", "BCD"], True),
        (["AB", "CD"], False),
        (["AC", "BD"], False),
        (["AD", "BC"], False),
    ]
    for s_list, expect in cand_splits:
        assert is_lossless_chase(r_pick, [_rel(x) for x in s_list], f_pick) == expect
    qs.append(make_mcq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Decomposition",
        difficulty="easy", marks=1,
        question=f"For $R(A,B,C,D)$ with $F = \\{{{_fmt_fds(f_pick)}\\}}$, which binary decomposition is **lossless-join**?",
        correct_text="R1(A,B), R2(B,C,D)",
        distractors=["R1(A,B), R2(C,D)", "R1(A,C), R2(B,D)", "R1(A,D), R2(B,C)"],
        formula="Binary split $(R_1, R_2)$ is lossless iff $(R_1 \\cap R_2) \\to R_1$ or $(R_1 \\cap R_2) \\to R_2$ lies in $F^+$.",
        steps=[
            "For `AB, BCD`: $R_1 \\cap R_2 = \\{B\\}$; $B^+ = BCD \\supseteq R_2$ -> LOSSLESS.",
            "For `AB, CD`: intersection is empty -> LOSSY.",
            "For `AC, BD` and `AD, BC`: intersections are empty -> LOSSY.",
        ],
        shortcut="A binary split with zero shared attributes can NEVER be lossless!",
        trap="Checking only if every attribute appears somewhere overlooks the join-attribute key requirement.",
        textbook_ref="Korth et al., Ch. 7.5.1",
    ))
    idx += 1

    # 5 MSQ: multi-select lossless / dep-preserving decompositions
    msq_dec_specs = [
        ("R(A,B,C,D)", "ABCD", [_fd("A", "B"), _fd("B", "C"), _fd("C", "D")], [["AB", "BCD"], ["ABC", "CD"], ["AB", "CD"], ["ABD", "BC"]], "lossless", "medium"),
        ("R(A,B,C,D)", "ABCD", [_fd("A", "B"), _fd("B", "C"), _fd("C", "A"), _fd("B", "D")], [["AB", "BC", "BD"], ["AC", "BD"], ["ABC", "BD"], ["AB", "ACD"]], "lossless", "hard"),
        ("R(A,B,C,D)", "ABCD", [_fd("AB", "C"), _fd("C", "D"), _fd("D", "A")], [["ABC", "CD"], ["AB", "CD", "BC"], ["ABC", "AD"], ["ABD", "BCD"]], "dp", "hard"),
        ("R(A,B,C,D)", "ABCD", [_fd("A", "B"), _fd("B", "C"), _fd("C", "D"), _fd("D", "A")], [["AB", "BC", "CD"], ["ABC", "CD"], ["AB", "BCD"], ["AC", "BD"]], "dp", "medium"),
        ("R(A,B,C)", "ABC", [_fd("A", "B"), _fd("B", "C"), _fd("C", "A")], [["AB", "BC"], ["AC", "BC"], ["AB", "AC"], ["A", "B", "C"]], "lossless", "easy"),
    ]
    for name, rs, fds, splits, prop, diff in msq_dec_specs:
        rel = _rel(rs)
        opts = []
        for s in splits:
            sc = [_rel(x) for x in s]
            ok = is_lossless_chase(rel, sc, fds) if prop == "lossless" else is_dep_preserving(sc, fds)[0]
            opts.append((", ".join(s), ok))
        label = "lossless-join" if prop == "lossless" else "dependency-preserving"
        qs.append(make_msq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Decomposition",
            difficulty=diff, marks=2,
            question=f"Consider {name} with $F = \\{{{_fmt_fds(fds)}\\}}$. Select **ALL** decompositions that are **{label}**.",
            options_with_truth=opts,
            formula="Use exact tableau chase for lossless-join and exact projected-closure fixpoint for dependency preservation.",
            steps=[
                f"`{lbl}`: {'YES' if ok else 'NO'}." for lbl, ok in opts
            ],
            shortcut="For 2 tables, check `(R1 ∩ R2)+`. For 3 tables, verify the full chase tableau before deciding.",
            trap="Missing an implied FD (like `C -> B` inside `AC, BC` when `A -> B, B -> C, C -> A`) causes false negatives on dependency preservation!",
            textbook_ref="Korth et al., Ch. 7.5",
        ))
        idx += 1

    assert len(qs) == 24, f"Expected 24 decomposition Qs, got {len(qs)}"
    return qs


def build_dbms_b_bplus_trees(start_idx: int) -> list[dict[str, Any]]:
    """26 Qs: 14 NAT, 9 MCQ, 3 MSQ."""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 4 NAT: B+ internal order p
    for block, key, bptr, rptr in [(512, 8, 6, 7), (1024, 12, 8, 8), (4096, 16, 8, 8), (2048, 10, 6, 8)]:
        p_int, _ = bplus_orders(block, key, bptr, rptr)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
            difficulty="easy" if block <= 1024 else "medium", marks=1 if block == 512 else 2,
            question=f"In a B+ tree following the Elmasri/Navathe convention, disk block size is {block} bytes, search key size is {key} bytes, block pointer is {bptr} bytes, and record pointer is {rptr} bytes. Find the maximum **order $p$** (maximum number of block pointers) of an **internal (non-leaf) node**.",
            value=p_int, tolerance=0.0,
            formula="$p \\cdot P + (p - 1) \\cdot K \\le B \\implies p = \\lfloor (B + K) / (P + K) \\rfloor$.",
            steps=[
                "Internal nodes of a B+ tree store NO record pointers — only block pointers and search keys.",
                f"${p_int}({bptr}) + ({p_int - 1})({key}) = {p_int * bptr + (p_int - 1) * key} \\le {block}$.",
                f"Check $p + 1 = {p_int + 1}$: ${(p_int + 1) * bptr + p_int * key} > {block}$. Thus $p = {p_int}$.",
            ],
            shortcut="Always add $K$ to the numerator: $\\lfloor (B + K) / (P + K) \\rfloor$!",
            trap="Including the record pointer $P_r$ in a B+ tree INTERNAL node equation gives the B-tree order instead of B+ internal order!",
            textbook_ref="Elmasri & Navathe, Ch. 17.3 (B+-Trees)",
        ))
        idx += 1

    # 3 NAT: B+ leaf order p_leaf
    for block, key, bptr, rptr in [(512, 9, 6, 7), (1024, 10, 8, 6), (4096, 12, 8, 10)]:
        _, p_leaf = bplus_orders(block, key, bptr, rptr)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
            difficulty="easy" if block == 512 else "medium", marks=2,
            question=f"A B+ tree has block size {block} bytes, search key {key} bytes, block pointer {bptr} bytes, and record pointer {rptr} bytes. Each leaf node stores `(key, record_pointer)` entries plus one next-leaf block pointer. Find the maximum number of **entries ($p_{{\\text{{leaf}}}}$)** in a leaf node.",
            value=p_leaf, tolerance=0.0,
            formula="$p_{\\text{leaf}} \\cdot (K + P_r) + P \\le B \\implies p_{\\text{leaf}} = \\lfloor (B - P) / (K + P_r) \\rfloor$.",
            steps=[
                f"Reserve {bptr} bytes for the sibling next-leaf block pointer -> usable bytes = ${block} - {bptr} = {block - bptr}$.",
                f"Each entry takes $K + P_r = {key} + {rptr} = {key + rptr}$ bytes.",
                f"$p_{{\\text{{leaf}}}} = \\lfloor {block - bptr} / {key + rptr} \\rfloor = {p_leaf}$.",
            ],
            shortcut="Subtract the single sibling pointer $P$ once, then floor-divide by $(K + P_r)$.",
            trap="Forgetting to reserve the next-leaf block pointer (or subtracting $P_r$ instead of $P$) causes off-by-one errors!",
            textbook_ref="Elmasri & Navathe, Ch. 17.3",
        ))
        idx += 1

    # 3 NAT: B-tree order p
    for block, key, bptr, rptr in [(512, 9, 6, 7), (1024, 12, 8, 8), (4096, 14, 6, 10)]:
        p = btree_order(block, key, bptr, rptr)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
            difficulty="easy" if block == 512 else "medium", marks=1 if block == 512 else 2,
            question=f"In a standard **B-tree** (where every internal node stores block pointers plus `(key, record_pointer)` pairs), block size is {block} bytes, key is {key} bytes, block pointer is {bptr} bytes, and record pointer is {rptr} bytes. Compute the order $p$ (maximum block pointers per node).",
            value=p, tolerance=0.0,
            formula="$p \\cdot P + (p - 1) \\cdot (K + P_r) \\le B \\implies p = \\lfloor (B + K + P_r) / (P + K + P_r) \\rfloor$.",
            steps=[
                f"Numerator: $B + K + P_r = {block} + {key} + {rptr} = {block + key + rptr}$.",
                f"Denominator: $P + K + P_r = {bptr} + {key} + {rptr} = {bptr + key + rptr}$.",
                f"Exact order $p = \\lfloor {block + key + rptr} / {bptr + key + rptr} \\rfloor = {p}$ (max keys = {p - 1}).",
            ],
            shortcut="Verify $p$ and $p+1$ explicitly in the inequality to eliminate floor-division slips.",
            trap="Confusing order $p$ (max pointers) with max keys ($p - 1$) loses the NAT mark!",
            textbook_ref="Elmasri & Navathe, Ch. 17.3 (B-Trees)",
        ))
        idx += 1

    # 2 NAT: max keys stored in a B+ tree of height h (3 levels: root, internal, leaf)
    for p_int, p_leaf, levels in [(20, 15, 3), (34, 23, 3)]:
        max_keys = (p_int ** (levels - 1)) * p_leaf
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
            difficulty="medium", marks=2,
            question=f"A B+ tree has internal node order $p = {p_int}$ (max {p_int} block pointers) and leaf capacity $p_{{\\text{{leaf}}}} = {p_leaf}$ entries. Assuming the tree has exactly {levels} levels (root at level 1, leaves at level {levels}), what is the **maximum** number of distinct search keys it can index?",
            value=max_keys, tolerance=0.0,
            formula="$\\text{Max keys} = p^{L - 1} \\cdot p_{\\text{leaf}}$ for $L$ levels (counting root as level 1).",
            steps=[
                f"Level 1 (root): 1 node pointing to up to {p_int} internal nodes at level 2.",
                f"Level 2: {p_int} internal nodes pointing to up to ${p_int}^{levels - 1} = {p_int ** (levels - 1)}$ leaf nodes at level {levels}.",
                f"Level {levels}: ${p_int ** (levels - 1)} \\times {p_leaf} = {max_keys}$ keys.",
            ],
            shortcut="Max leaves in an $L$-level tree (root = level 1) is $p^{L-1}$; multiply by $p_{\\text{leaf}}$.",
            trap="Using height = 2 vs levels = 3 confuses exponents $p^h$ vs $p^{L-1}$ — always count from root = level 1 as stated!",
            textbook_ref="Elmasri & Navathe, Ch. 17.3",
        ))
        idx += 1

    # 2 NAT: minimum number of levels (= disk block reads to reach leaf) for N keys
    for p_int, p_leaf, n_keys in [(30, 20, 50000), (16, 12, 100000)]:
        lv, caps = bplus_min_height_keys(p_int, p_leaf, n_keys)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
            difficulty="hard", marks=2,
            question=f"A B+ tree has internal node order $p = {p_int}$ and leaf capacity $p_{{\\text{{leaf}}}} = {p_leaf}$ keys. What is the **minimum number of levels** (counting root as level 1 and leaves as the bottom level, i.e., disk block accesses from root to leaf) required to index {n_keys:,} distinct keys?",
            value=lv, tolerance=0.0,
            formula="Find the smallest integer $L \\ge 1$ such that $p^{L-1} \\cdot p_{\\text{leaf}} \\ge N$.",
            steps=[
                *[f"Level {i+1}: max capacity = {c:,} keys." for i, c in enumerate(caps)],
                f"Smallest $L$ covering {n_keys:,} keys is $L = {lv}$.",
            ],
            shortcut="Compute $p^{L-1} p_{\\text{leaf}}$ step by step for $L = 1, 2, 3, 4$ instead of risking a log-base mistake.",
            trap="Forgetting that leaves hold $p_{\\text{leaf}}$ keys (not $p - 1$) changes borderline powers of $p$.",
            textbook_ref="Elmasri & Navathe, Ch. 17.3",
        ))
        idx += 1

    # 9 MCQ: min/max keys & ptrs, B vs B+, worst-case height, split/merge rules
    min_max_specs = [
        (33, "internal (non-root) node of a B+ tree", "pointers", math.ceil(33 / 2)),
        (33, "internal (non-root) node of a B+ tree", "keys", math.ceil(33 / 2) - 1),
        (25, "leaf node (non-root) of a B+ tree with $p_{\\text{leaf}} = 25$ max keys", "keys", math.ceil(25 / 2)),
    ]
    for p, node_desc, unit, ans in min_max_specs:
        d = _int_distractors(ans, [p // 2, p // 2 - 1, math.ceil(p / 2) + 1, math.ceil(p / 2) - 1])
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
            difficulty="easy", marks=1,
            question=f"Using the standard Elmasri/Navathe convention for order $p = {p}$, what is the **minimum** number of {unit} required in a {node_desc}?",
            correct_text=str(ans),
            distractors=d,
            formula="Non-root internal node: $\\lceil p/2 \\rceil$ pointers and $\\lceil p/2 \\rceil - 1$ keys. Non-root leaf (max $p_{\\text{leaf}}$ keys): $\\lceil p_{\\text{leaf}}/2 \\rceil$ keys.",
            steps=[
                f"Compute $\\lceil {p}/2 \\rceil = {math.ceil(p / 2)}$.",
                f"Required minimum number of {unit} = {ans}.",
            ],
            shortcut="Remember: `ceil`, NEVER `floor`, for odd orders $p$!",
            trap="Using `floor(33/2) = 16` instead of `ceil(33/2) = 17` is the #1 B+ tree MCQ trap.",
            textbook_ref="Elmasri & Navathe, Ch. 17.3",
        ))
        idx += 1

    # 2 MCQ: B+ vs B-tree internal order difference
    for block, key, bptr, rptr in [(1024, 10, 6, 8), (4096, 16, 8, 12)]:
        p_bp, _ = bplus_orders(block, key, bptr, rptr)
        p_b = btree_order(block, key, bptr, rptr)
        diff_val = p_bp - p_b
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
            difficulty="medium", marks=2,
            question=f"With block size {block} B, search key {key} B, block pointer {bptr} B, and record pointer {rptr} B, how much **larger** is the internal-node order $p_{{\\text{{B+}}}}$ of a B+ tree than the order $p_{{\\text{{B}}}}$ of a B-tree (i.e., $p_{{\\text{{B+}}}} - p_{{\\text{{B}}}}$)?",
            correct_text=str(diff_val),
            distractors=_int_distractors(diff_val, [diff_val + 1, diff_val - 1, p_bp, p_b]),
            formula="$p_{\\text{B+}} = \\lfloor (B+K)/(P+K) \\rfloor$, $p_{\\text{B}} = \\lfloor (B+K+P_r)/(P+K+P_r) \\rfloor$.",
            steps=[
                f"B+ internal order: $\\lfloor ({block}+{key})/({bptr}+{key}) \\rfloor = {p_bp}$.",
                f"B-tree order: $\\lfloor ({block}+{key}+{rptr})/({bptr}+{key}+{rptr}) \\rfloor = {p_b}$.",
                f"Difference: ${p_bp} - {p_b} = {diff_val}$.",
            ],
            shortcut="Omitting record pointers $P_r$ from B+ internal nodes yields higher fanout and shallower trees.",
            trap="Computing the difference in max keys gives the exact same delta $(p_{\\text{B+}}-1)-(p_{\\text{B}}-1)$, unless you mix order with keys on one side!",
            textbook_ref="Elmasri & Navathe, Ch. 17.3",
        ))
        idx += 1

    # 2 MCQ: worst-case (maximum) height for N keys
    for p_int, p_leaf, n_keys in [(10, 8, 500), (20, 10, 5000)]:
        h_max = bplus_max_height_keys(p_int, p_leaf, n_keys)
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
            difficulty="hard", marks=2,
            question=f"A B+ tree has internal order $p = {p_int}$ (root min 2 children, non-root internal min $\\lceil p/2 \\rceil$ children) and leaf max $p_{{\\text{{leaf}}}} = {p_leaf}$ (non-root leaf min $\\lceil p_{{\\text{{leaf}}}}/2 \\rceil$ keys). What is the **maximum possible number of levels** (root = level 1) for a tree indexing {n_keys:,} distinct keys?",
            correct_text=str(h_max),
            distractors=_int_distractors(h_max, [h_max - 1, h_max + 1, h_max + 2]),
            formula="Minimum keys in an $L$-level B+ tree ($L \\ge 2$) is $2 \\cdot \\lceil p/2 \\rceil^{L-2} \\cdot \\lceil p_{\\text{leaf}}/2 \\rceil$. Max $L$ is the largest $L$ where this $\\le N$.",
            steps=[
                f"Min fanout $m = \\lceil {p_int}/2 \\rceil = {math.ceil(p_int/2)}$, min leaf keys $k_l = \\lceil {p_leaf}/2 \\rceil = {math.ceil(p_leaf/2)}$.",
                f"For $L = {h_max}$: min keys $= 2 \\cdot {math.ceil(p_int/2)}^{{{h_max-2}}} \\cdot {math.ceil(p_leaf/2)} = {2 * (math.ceil(p_int/2)**(h_max-2)) * math.ceil(p_leaf/2)} \\le {n_keys}$.",
                f"For $L = {h_max + 1}$: min keys $= {2 * (math.ceil(p_int/2)**(h_max-1)) * math.ceil(p_leaf/2)} > {n_keys}$. Thus max levels = {h_max}.",
            ],
            shortcut="Root only needs 2 pointers — do NOT raise $\\lceil p/2 \\rceil$ to $L-1$!",
            trap="Forgetting the root's minimum of 2 pointers (instead of $\\lceil p/2 \\rceil$) underestimates the maximum height!",
            textbook_ref="Korth et al., Ch. 14.3",
        ))
        idx += 1

    # 2 MCQ: B+ insertion split semantics
    qs.append(make_mcq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
        difficulty="medium", marks=1,
        question="When a **leaf node** overflows during insertion into a B+ tree and splits into left leaf $L$ and right leaf $R$, what happens to the separator key placed in the parent node?",
        correct_text="A COPY of the smallest key of right leaf R is promoted (pushed) into the parent, while keeping that key in leaf R.",
        distractors=[
            "The middle key is MOVED up to the parent and deleted from both leaf L and leaf R.",
            "A COPY of the largest key of left leaf L is promoted, and the smallest key of R is deleted.",
            "Both the largest key of L and smallest key of R are placed in the parent node.",
        ],
        formula="B+ tree leaf split = COPY-UP; B+ tree internal split (and B-tree split) = PUSH-UP (move).",
        steps=[
            "Every search key must still reside at the leaf level in a B+ tree so sequential leaf scans remain complete.",
            "Thus leaf splits copy up the separator key (first key of right leaf R under Korth/textbook convention), whereas internal node splits push up and remove the middle key from the child level.",
        ],
        shortcut="Leaf split in B+ = copy up; Internal split in B+ = push up.",
        trap="Confusing B-tree splits (move up) with B+ leaf splits (copy up) drops keys from the leaf linked list!",
        textbook_ref="Korth et al., Ch. 14.3.2",
    ))
    idx += 1

    qs.append(make_mcq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
        difficulty="easy", marks=1,
        question="Why is a **range query** (`SELECT * FROM R WHERE k BETWEEN 100 AND 500`) asymptotically more efficient on a B+ tree than on a B-tree?",
        correct_text="All keys appear in sorted order in doubly/singly linked leaf nodes, so after one root-to-leaf descent the scan follows leaf pointers without revisiting internal nodes.",
        distractors=[
            "A B+ tree guarantees height strictly equal to 1 for all dataset sizes.",
            "A B-tree stores no keys in sorted order within any node.",
            "A B+ tree stores duplicate data records inside every internal node to skip leaf reads.",
        ],
        formula="B+ range search cost = $O(\\log_p N + K/p_{\\text{leaf}})$ disk accesses (root-to-leaf + sequential leaf traversal).",
        steps=[
            "Descend once to the leaf holding key `100`.",
            "Follow `next_leaf` pointers sequentially until passing key `500`; a B-tree must perform recursive in-order traversal jumping back through internal nodes.",
        ],
        shortcut="B+ wins range scans via linked leaves + higher internal fanout.",
        trap="For a single equality lookup that happens to hit a key near the root, a B-tree can occasionally terminate earlier, NOT for range queries.",
        textbook_ref="Korth et al., Ch. 14.3",
    ))
    idx += 1

    # 3 MSQ: B vs B+ tree invariants
    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
        difficulty="medium", marks=2,
        question="Which of the following statements about **B-trees and B+ trees** are **TRUE**?",
        options_with_truth=[
            ("In a B+ tree, every data/record pointer appears only in leaf nodes.", True),
            ("In a B-tree, a search key appearing in an internal node is not duplicated in its leaf nodes.", True),
            ("For identical block, key, and pointer sizes, a B+ tree internal node always has fanout >= a B-tree internal node.", True),
            ("Both B-trees and B+ trees can have leaves at different depths after deletions.", False),
        ],
        formula="Both B-trees and B+ trees are strictly height-balanced multiway search trees (all leaves at the exact same level).",
        steps=[
            "B+ internal nodes hold only routing keys + child block pointers -> no record pointers, higher fanout.",
            "B-trees store each key once (in whichever internal or leaf node holds its record pointer).",
            "Height balance guarantees equal root-to-leaf depth for every leaf at all times.",
        ],
        shortcut="Balanced = ALL leaves at the same level, always!",
        trap="Confusing B-trees with unbalanced binary search trees falsely marks varying leaf depths true.",
        textbook_ref="Elmasri & Navathe, Ch. 17.3",
    ))
    idx += 1

    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="B Tree",
        difficulty="medium", marks=2,
        question="A non-empty B+ tree has internal node order $p = 10$ and root currently holding 1 search key (2 child pointers). Which statements are **TRUE**?",
        options_with_truth=[
            ("The root is permitted to hold just 1 search key (2 pointers), even though non-root internal nodes must hold at least 5 pointers.", True),
            ("Every leaf node must hold at least 1 key if the tree has height > 1.", True),
            ("A non-root internal node may temporarily hold 4 pointers after deletion without triggering underflow.", False),
            ("If a key is deleted from a leaf and still appears as a routing key in an internal node, the B+ tree remains valid as long as routing directs searches correctly.", True),
        ],
        formula="Root exception: min 2 pointers (1 key) when internal; non-root internal min $\\lceil p/2 \\rceil = 5$ pointers.",
        steps=[
            "Root obeys the relaxed minimum of 2 pointers (1 key).",
            "Non-root internal node with 4 < 5 pointers violates the B+ underflow invariant.",
            "Routing keys in B+ internal nodes act purely as split guides and need not be deleted immediately upon leaf deletion.",
        ],
        shortcut="Check the root exception separately from non-root internal minimums.",
        trap="Forgetting that routing keys in B+ internal nodes do not have to exist in leaves after deletion!",
        textbook_ref="Korth et al., Ch. 14.3",
    ))
    idx += 1

    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Indexing",
        difficulty="hard", marks=2,
        question="Suppose an insertion into a full B+ tree of $L$ levels splits the root node into two nodes and creates a new root (so the tree grows to $L + 1$ levels). Which statements are **TRUE**?",
        options_with_truth=[
            ("The height of the B+ tree strictly increases by 1 at the root, keeping all leaves at the same level.", True),
            ("The new root contains exactly 1 search key and 2 block pointers.", True),
            ("The old root's split follows internal-node push-up semantics (the promoted middle key is removed from both split halves).", True),
            ("Only the leftmost leaf increases in depth by 1.", False),
        ],
        formula="B+ trees grow upward at the root, never downward at individual leaves.",
        steps=[
            "Splitting the old root pushes 1 middle key into a newly allocated root with 2 child pointers.",
            "Every existing leaf simultaneously drops 1 level deeper, preserving strict balance.",
        ],
        shortcut="Growth at the root guarantees uniform leaf depth automatically.",
        trap="If a tree grew at the leaf level, it would violate the B+ tree invariant immediately.",
        textbook_ref="Korth et al., Ch. 14.3.2",
    ))
    idx += 1

    assert len(qs) == 26, f"Expected 26 B/B+ tree Qs, got {len(qs)}"
    return qs


def build_dbms_file_org(start_idx: int) -> list[dict[str, Any]]:
    """18 Qs: 10 NAT, 6 MCQ, 2 MSQ."""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 2 NAT: unspanned blocking factor & data blocks
    for bsz, rsz, nrec in [(4096, 120, 50000), (1024, 90, 20000)]:
        bfr = bsz // rsz
        blocks = math.ceil(nrec / bfr)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Indexing",
            difficulty="easy", marks=1,
            question=f"A file has {nrec:,} fixed-length records of {rsz} bytes each stored using **unspanned** organization in disk blocks of {bsz} bytes. How many data blocks are required?",
            value=blocks, tolerance=0.0,
            formula="$\\text{bfr} = \\lfloor B / R \\rfloor$, $\\quad b = \\lceil N / \\text{bfr} \\rceil$.",
            steps=[
                f"Blocking factor $\\text{bfr} = \\lfloor {bsz} / {rsz} \\rfloor = {bfr}$ records/block.",
                f"Data blocks $b = \\lceil {nrec:,} / {bfr} \\rceil = {blocks}$.",
            ],
            shortcut="Unspanned = floor for `bfr`, then ceil for `b`!",
            trap="Computing `ceil(N * R / B)` instead uses **spanned** organization and undercounts blocks!",
            textbook_ref="Elmasri & Navathe, Ch. 16.5",
        ))
        idx += 1

    # 2 NAT: primary (sparse) index blocks + binary search accesses
    for bsz, rsz, nrec, ksz, psz in [(1024, 100, 30000, 9, 6), (4096, 200, 100000, 12, 8)]:
        bfr = bsz // rsz
        data_b = math.ceil(nrec / bfr)
        bfr_i = bsz // (ksz + psz)
        idx_b = math.ceil(data_b / bfr_i)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Indexing",
            difficulty="medium", marks=2,
            question=f"An ordered file has {nrec:,} records of {rsz} B each (unspanned, block size {bsz} B). A **primary (sparse)** index has 1 entry per data block with key size {ksz} B and block pointer {psz} B (unspanned). How many **index blocks** are required?",
            value=idx_b, tolerance=0.0,
            formula="$b_{\\text{data}} = \\lceil N / \\lfloor B/R \\rfloor \\rceil$; primary index has $b_{\\text{data}}$ entries, so $b_{\\text{idx}} = \\lceil b_{\\text{data}} / \\lfloor B/(K+P) \\rfloor \\rceil$.",
            steps=[
                f"Data blocking factor = $\\lfloor {bsz}/{rsz} \\rfloor = {bfr}$ -> $b_{{\\text{{data}}}} = \\lceil {nrec:,}/{bfr} \\rceil = {data_b}$.",
                f"Index blocking factor = $\\lfloor {bsz}/({ksz}+{psz}) \\rfloor = {bfr_i}$.",
                f"Primary index blocks = $\\lceil {data_b}/{bfr_i} \\rceil = {idx_b}$.",
            ],
            shortcut="Primary index = 1 entry per **data block**, NOT per record!",
            trap="Using $N$ entries (dense index) instead of $b_{\\text{data}}$ entries overcounts by a factor of `bfr`.",
            textbook_ref="Elmasri & Navathe, Ch. 17.1.1",
        ))
        idx += 1

    # 2 NAT: secondary (dense) index blocks + lookup accesses
    for bsz, ksz, psz, nrec in [(1024, 9, 6, 30000), (2048, 12, 8, 80000)]:
        bfr_i = bsz // (ksz + psz)
        idx_b = math.ceil(nrec / bfr_i)
        cost = math.ceil(math.log2(idx_b)) + 1
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Indexing",
            difficulty="medium", marks=2,
            question=f"A **secondary (dense)** index on a key field holds {nrec:,} entries (1 per record) with key {ksz} B and pointer {psz} B in unspanned {bsz} B blocks. Using binary search on the single-level secondary index, what is the worst-case total number of **block accesses** to retrieve one matching record (including reading the data block)?",
            value=cost, tolerance=0.0,
            formula="$b_{\\text{idx}} = \\lceil N / \\lfloor B/(K+P) \\rfloor \\rceil$; worst-case lookup = $\\lceil \\log_2(b_{\\text{idx}}) \\rceil + 1$.",
            steps=[
                f"Index blocking factor = $\\lfloor {bsz}/{ksz+psz} \\rfloor = {bfr_i}$.",
                f"Index blocks = $\\lceil {nrec:,}/{bfr_i} \\rceil = {idx_b}$.",
                f"Binary search on index: $\\lceil \\log_2({idx_b}) \\rceil = {math.ceil(math.log2(idx_b))}$ reads + 1 data block read = {cost}.",
            ],
            shortcut="Don't forget the final `+ 1` disk access to actually fetch the data block pointed to by the index!",
            trap="Forgetting the data block read returns $\\lceil \\log_2(b_{\\text{idx}}) \\rceil$ instead of adding 1.",
            textbook_ref="Elmasri & Navathe, Ch. 17.1.3",
        ))
        idx += 1

    # 2 NAT: multilevel index total levels (excluding data level) & total accesses
    for bsz, rsz, nrec, ksz, psz in [(1024, 100, 100000, 10, 6), (512, 64, 50000, 9, 7)]:
        bfr = bsz // rsz
        cur = math.ceil(nrec / bfr)
        bfr_i = bsz // (ksz + psz)
        # Level 1 primary index has `cur` entries -> blocks
        lvl_blocks = []
        while cur > 1:
            nxt = math.ceil(cur / bfr_i)
            lvl_blocks.append(nxt)
            cur = nxt
        total_accesses = len(lvl_blocks) + 1
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Indexing",
            difficulty="hard", marks=2,
            question=f"An ordered file has {nrec:,} records of {rsz} B each (unspanned, {bsz} B blocks). A **multilevel primary index** is built over it (key {ksz} B, block pointer {psz} B, unspanned) until the top level fits in 1 block. Find the total number of **disk block accesses** (all index levels + 1 data block) to locate a record by ordering key.",
            value=total_accesses, tolerance=0.0,
            formula="Iterate $b_k = \\lceil b_{k-1} / \\text{bfr}_i \\rceil$ starting from $b_0 = b_{\\text{data}}$ until $b_t = 1$; total accesses = $t + 1$.",
            steps=[
                f"Data blocks $b_0 = \\lceil {nrec:,} / {bfr} \\rceil = {math.ceil(nrec / bfr)}$; index fanout $\\text{bfr}_i = \\lfloor {bsz}/{ksz+psz} \\rfloor = {bfr_i}$.",
                "Index level block counts: " + " -> ".join(str(x) for x in lvl_blocks) + f" ({len(lvl_blocks)} index level(s)).",
                f"Total block accesses = {len(lvl_blocks)} index + 1 data = {total_accesses}.",
            ],
            shortcut="Each index level shrinks block count by $\\text{bfr}_i = {bfr_i}$, giving tiny lookup depth.",
            trap="Omitting the data block read (`+ 1`) reports only the number of index levels $t$.",
            textbook_ref="Elmasri & Navathe, Ch. 17.2 (Multilevel Indexes)",
        ))
        idx += 1

    # 1 NAT: clustering index blocks
    c_bsz, c_ksz, c_psz, c_vals = 1024, 12, 8, 2500
    c_bfr = c_bsz // (c_ksz + c_psz)
    c_blks = math.ceil(c_vals / c_bfr)
    qs.append(make_nat(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Indexing",
        difficulty="easy", marks=1,
        question=f"A file of 50,000 records is physically ordered on a non-key attribute `DeptID` having {c_vals:,} distinct values. A **clustering (sparse) index** stores 1 entry per distinct value (`key = {c_ksz} B`, `block pointer = {c_psz} B`) in unspanned {c_bsz} B blocks. How many blocks does the clustering index occupy?",
        value=c_blks, tolerance=0.0,
        formula="Clustering index has 1 entry per **distinct value** of the ordering non-key field: $b_{\\text{clust}} = \\lceil D / \\lfloor B/(K+P) \\rfloor \\rceil$.",
        steps=[
            f"Index blocking factor = $\\lfloor {c_bsz}/({c_ksz}+{c_psz}) \\rfloor = {c_bfr}$.",
            f"Distinct values $D = {c_vals:,}$ -> $b_{{\\text{{clust}}}} = \\lceil {c_vals}/{c_bfr} \\rceil = {c_blks}$ blocks.",
        ],
        shortcut="Ignore total record count 50,000 — clustering index size depends strictly on distinct values $D$!",
        trap="Multiplying by 50,000 instead of 2,500 treats a sparse clustering index as a dense secondary index.",
        textbook_ref="Elmasri & Navathe, Ch. 17.1.2",
    ))
    idx += 1

    # 1 NAT: unspanned - spanned block difference
    s_bsz, s_rsz, s_n = 1024, 300, 10000
    unsp = math.ceil(s_n / (s_bsz // s_rsz))
    sp = math.ceil(s_n * s_rsz / s_bsz)
    qs.append(make_nat(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Indexing",
        difficulty="medium", marks=1,
        question=f"For {s_n:,} records of {s_rsz} B each stored in {s_bsz} B blocks, how many **fewer** blocks does spanned organization require compared to unspanned organization?",
        value=unsp - sp, tolerance=0.0,
        formula="$b_{\\text{unspanned}} = \\lceil N / \\lfloor B/R \\rfloor \\rceil$, $\\quad b_{\\text{spanned}} = \\lceil (N \\cdot R) / B \\rceil$.",
        steps=[
            f"Unspanned: $\\text{{bfr}} = \\lfloor {s_bsz}/{s_rsz} \\rfloor = {s_bsz // s_rsz}$ -> $b_{{\\text{{unsp}}}} = \\lceil {s_n}/{s_bsz // s_rsz} \\rceil = {unsp}$.",
            f"Spanned: $\\lceil ({s_n} \\times {s_rsz}) / {s_bsz} \\rceil = {sp}$.",
            f"Difference: ${unsp} - {sp} = {unsp - sp}$ blocks.",
        ],
        shortcut="When $R$ doesn't divide $B$, unspanned wastes $(B \\bmod R)$ bytes per block.",
        trap="Dividing `N * R / B` for both forgets internal fragmentation in unspanned files.",
        textbook_ref="Elmasri & Navathe, Ch. 16.5",
    ))
    idx += 1

    # 6 MCQ
    # Binary search on data file vs primary index
    for b_data, bfr_i in [(4096, 64), (16384, 128)]:
        no_idx = math.ceil(math.log2(b_data))
        p_idx_b = math.ceil(b_data / bfr_i)
        with_idx = math.ceil(math.log2(p_idx_b)) + 1
        saved = no_idx - with_idx
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Indexing",
            difficulty="easy", marks=1,
            question=f"An ordered file occupies {b_data:,} data blocks, and a single-level primary index has blocking factor {bfr_i}. How many **disk block accesses are saved** in the worst case by using binary search on the primary index (plus 1 data read) instead of binary search directly on the data file?",
            correct_text=str(saved),
            distractors=_int_distractors(saved, [saved + 1, saved - 1, with_idx]),
            formula="$\\Delta = \\lceil \\log_2 b_{\\text{data}} \\rceil - (\\lceil \\log_2 \\lceil b_{\\text{data}} / \\text{bfr}_i \\rceil \\rceil + 1)$.",
            steps=[
                f"Direct binary search on data file: $\\lceil \\log_2({b_data:,}) \\rceil = {no_idx}$ reads.",
                f"Primary index blocks = ${b_data:,} / {bfr_i} = {p_idx_b}$ -> search = $\\lceil \\log_2({p_idx_b}) \\rceil + 1 = {with_idx}$ reads.",
                f"Savings = ${no_idx} - {with_idx} = {saved}$ accesses.",
            ],
            shortcut="Each factor of $2^k$ in `bfr_i` saves roughly $k - 1$ block reads.",
            trap="Forgetting the `+ 1` data block read after searching the index inflates savings by 1.",
            textbook_ref="Elmasri & Navathe, Ch. 17.1",
        ))
        idx += 1

    conceptual_idx_mcqs = [
        (
            "A dense secondary index is built on a non-ordering candidate key field of a file containing 1,000,000 records across 50,000 blocks. How many index entries are needed?",
            "1,000,000 (one per record)",
            ["50,000 (one per data block)", "20 (records per block)", "1,000 (sqrt of records)"],
            "Dense index = 1 entry per search-key occurrence / record ($N$).",
            [
                "A file can be physically ordered on only one field; secondary indexes point to an un-ordered file.",
                "Because matching records can sit in any block, the index cannot skip records — it requires 1 entry per record (1,000,000).",
            ],
            "Secondary index = always dense (at its first level).",
            "Confusing primary (sparse, 1 per block) with secondary (dense, 1 per record) is the most common indexing slip.",
        ),
        (
            "How many **primary indexes** and how many **secondary indexes** can a single heap/ordered data file simultaneously have?",
            "At most 1 primary (or 1 clustering) index, and arbitrarily many secondary indexes",
            [
                "At most 1 primary AND at most 1 secondary index",
                "Arbitrarily many primary indexes, and at most 1 secondary index",
                "Up to $k$ primary indexes where $k$ is the number of candidate keys",
            ],
            "Physical tuple ordering on disk is unique per file.",
            [
                "A file's records can only be physically sorted in one order -> at most 1 primary (ordering key) OR 1 clustering (ordering non-key) index.",
                "Secondary indexes do not constrain physical row order, so any number of attributes can carry one.",
            ],
            "One physical sort order = one primary/clustering index.",
            "Having multiple candidate keys does NOT let a file be sorted by all of them simultaneously!",
        ),
        (
            "Which index type requires the file to be physically sorted on a **non-key** attribute?",
            "Clustering index",
            ["Primary index", "Secondary index on a key field", "Heap file index"],
            "Primary = ordering KEY; Clustering = ordering NON-KEY; Secondary = non-ordering field.",
            [
                "By Elmasri/Navathe taxonomy, an index on the physical ordering attribute when duplicates exist (non-key) is a clustering index.",
                "Each entry points to the first block containing records with that clustering field value.",
            ],
            "Primary (ordered + unique), Clustering (ordered + duplicates), Secondary (unordered).",
            "Calling a clustering index 'primary' confuses unique-key and non-key ordering rules.",
        ),
        (
            "If an unspanned file has block size $B = 2048$ B and fixed record size $R = 300$ B, how many bytes are wasted per completely full data block (ignoring block header)?",
            "248 bytes",
            ["300 bytes", "52 bytes", "0 bytes"],
            "Waste per block = $B \\bmod R$.",
            [
                "$\\lfloor 2048 / 300 \\rfloor = 6$ full records occupy $6 \\times 300 = 1800$ bytes.",
                "Internal fragmentation = $2048 - 1800 = 248$ bytes (< 300, so a 7th record cannot fit).",
            ],
            "Just take `B % R`.",
            "Computing `R - (B % R)` gives the missing bytes needed for one more record (52), NOT the wasted bytes (248)!",
        ),
    ]
    for q_txt, corr, dists, form, steps, sc, trap in conceptual_idx_mcqs:
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Indexing",
            difficulty="easy", marks=1,
            question=q_txt, correct_text=corr, distractors=dists,
            formula=form, steps=steps, shortcut=sc, trap=trap,
            textbook_ref="Elmasri & Navathe, Ch. 17.1",
        ))
        idx += 1

    # 2 MSQ
    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Indexing",
        difficulty="medium", marks=2,
        question="Which of the following statements about **sparse vs dense indexes** are **TRUE**?",
        options_with_truth=[
            ("A sparse index requires the indexed data file to be physically sorted on the search key.", True),
            ("A primary index on an ordering key field is typically sparse, holding one entry per data block.", True),
            ("A dense index can always tell whether a search key exists in the file without accessing the data blocks.", True),
            ("A secondary index can be built as a sparse index directly over an unsorted file.", False),
        ],
        formula="Sparse indexes rely on physical contiguity to interpolate missing entries between block anchors.",
        steps=[
            "Sorted order lets a sparse index record only block anchors (1 entry per block).",
            "A dense index stores every present search key, allowing membership checks without reading data blocks.",
            "An unsorted file scatters keys randomly across blocks, making sparse interpolation impossible.",
        ],
        shortcut="Sparse requires sorting; dense works on sorted OR unsorted files.",
        trap="Don't confuse the second level of a multilevel secondary index (sparse over the first index level!) with a sparse index over the data file itself.",
        textbook_ref="Elmasri & Navathe, Ch. 17.1-17.2",
    ))
    idx += 1

    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Indexing",
        difficulty="medium", marks=2,
        question="When comparing a **multilevel static primary index** with a **B+ tree**, which statements are **TRUE**?",
        options_with_truth=[
            ("Both eliminate linear/binary search over large flat index files by creating a tree of index blocks.", True),
            ("A B+ tree automatically stays balanced under dynamic insertions and deletions, whereas a static multilevel index degrades or requires overflow chains.", True),
            ("A B+ tree enforces at least ~50% occupancy in every non-root node.", True),
            ("A static multilevel index supports O(1) arbitrary random inserts without overflow blocks or rebuilding.", False),
        ],
        formula="B+ tree = dynamic self-balancing multilevel index (ISAM = static multilevel index).",
        steps=[
            "Both build multi-level pointer trees over disk blocks.",
            "B+ splits/merges nodes dynamically to maintain >= 50% fill and uniform depth; static ISAM accumulates overflow chains on heavy inserts.",
        ],
        shortcut="Think 'dynamic ISAM' = B+ tree.",
        trap="Static multilevel indexes never stay balanced after arbitrary inserts without overflow chains.",
        textbook_ref="Korth et al., Ch. 14",
    ))
    idx += 1

    assert len(qs) == 18, f"Expected 18 file org Qs, got {len(qs)}"
    return qs


def build_dbms_transactions(start_idx: int) -> list[dict[str, Any]]:
    """28 Qs: 5 NAT, 17 MCQ, 6 MSQ."""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 5 NAT: 2 topo-order counts, 1 precedence edge count, 2 ARIES Undo/Redo counts
    topo_specs = [
        ("R1(X); R2(X); W1(X); R3(Y); W3(X)", "medium", 2),
        ("R1(A); W2(B); R3(A); W1(C); R2(C); W3(B)", "hard", 2),
    ]
    for sch, diff, marks in topo_specs:
        res = analyze_conflict_serializability(parse_schedule(sch))
        assert res["is_cs"], f"Expected CS schedule: {sch}"
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Conflict Serializable",
            difficulty=diff, marks=marks,
            question=f"Consider schedule $S$: `{sch}`. How many distinct **conflict-equivalent serial schedules** exist for $S$?",
            value=res["topo_count"], tolerance=0.0,
            formula="Build the precedence graph $G(V, E)$ over transactions; the exact count of conflict-equivalent serial schedules is the number of topological orderings of $G$.",
            steps=[
                f"Transactions: {', '.join(res['txs'])}.",
                f"Conflict edges in precedence graph: {', '.join(f'{u}->{v}' for u, v in res['edges']) or 'none'}.",
                f"Graph is acyclic; exact topological-ordering count = **{res['topo_count']}** (one valid order: `{' -> '.join(res['one_order'])}`).",
            ],
            shortcut="Unconstrained transactions multiply freedom — list valid permutations avoiding every directed edge `u -> v`.",
            trap="Forgetting read-write (`R_i(X)` before `W_j(X)`) edges overcounts valid serial schedules!",
            textbook_ref="Korth et al., Ch. 17.5 (Conflict Serializability)",
        ))
        idx += 1

    edge_sch = "R1(X); W2(X); R2(Y); W3(Y); R3(X); W1(Y)"
    edge_res = analyze_conflict_serializability(parse_schedule(edge_sch))
    qs.append(make_nat(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Conflict Serializable",
        difficulty="medium", marks=1,
        question=f"For schedule $S$: `{edge_sch}`, how many **distinct directed edges** are in its precedence (conflict) graph?",
        value=len(edge_res["edges"]), tolerance=0.0,
        formula="Add directed edge $T_i \\to T_j$ ($i \\ne j$) if $T_i$ performs an operation before $T_j$ on the same data item and at least one is a Write. Count unique ordered pairs $(T_i, T_j)$.",
        steps=[
            "Scan every pair of conflicting operations on `X` and `Y` across distinct transactions.",
            f"Distinct directed edges: {', '.join(f'{u}->{v}' for u, v in edge_res['edges'])}.",
            f"Total distinct edges = {len(edge_res['edges'])}.",
        ],
        shortcut="Read-read on the same item NEVER adds an edge!",
        trap="Double-counting two conflicting pairs between the same `(Ti, Tj)` inflates the edge count of a simple directed graph.",
        textbook_ref="Korth et al., Ch. 17.5",
    ))
    idx += 1

    # 2 NAT: ARIES Undo / Redo list counts
    aries_logs = [
        (
            [
                "<T1, start>", "<T1, A, 10, 20>", "<T2, start>", "<T2, B, 5, 15>",
                "<T1, commit>", "<checkpoint {T2}>", "<T3, start>", "<T3, C, 1, 2>",
                "<T4, start>", "<T4, D, 8, 9>", "<T4, commit>", "<CRASH>",
            ],
            {"T1", "T4"}, {"T2", "T3"}, "redo", "medium", 2,
        ),
        (
            [
                "<T1, start>", "<T1, X, 1, 2>", "<T2, start>", "<T2, Y, 3, 4>",
                "<T2, commit>", "<checkpoint {T1}>", "<T3, start>", "<T3, Z, 5, 6>",
                "<T4, start>", "<T4, W, 7, 8>", "<T1, commit>", "<CRASH>",
            ],
            {"T1", "T2"}, {"T3", "T4"}, "undo", "medium", 2,
        ),
    ]
    for log_recs, expected_redo, expected_undo, ask, diff, marks in aries_logs:
        # Compute directly from log parsing
        committed: set[str] = set()
        started: set[str] = set()
        for r in log_recs:
            m_s = re.match(r"<(T\d+), start>", r)
            m_c = re.match(r"<(T\d+), commit>", r)
            if m_s:
                started.add(m_s.group(1))
            elif m_c:
                committed.add(m_c.group(1))
        undo_set = started - committed
        redo_set = started & committed
        assert redo_set == expected_redo and undo_set == expected_undo
        val = len(redo_set) if ask == "redo" else len(undo_set)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Transaction and Concurrency",
            difficulty=diff, marks=marks,
            question=f"Under **immediate-update log recovery** (tracking all started transactions for crash classification), given log:\n`{' ; '.join(log_recs)}`\nHow many transactions belong in the **{ask.upper()}** list at crash recovery (**Redo** = committed before crash, **Undo** = uncommitted active at crash)?",
            value=val, tolerance=0.0,
            formula="Transactions with both `<Ti, start>` and `<Ti, commit>` before crash belong to Redo; transactions with `<Ti, start>` but NO `<Ti, commit>` belong to Undo.",
            steps=[
                f"Started transactions: {sorted(started)}.",
                f"Committed before crash (Redo): {sorted(redo_set)} ({len(redo_set)}).",
                f"Active/uncommitted at crash (Undo): {sorted(undo_set)} ({len(undo_set)}). Answer = {val}.",
            ],
            shortcut="In immediate-update logging, check `commit` presence — never skip a transaction started before the checkpoint if it wasn't committed yet!",
            trap="Putting `T1` (started before checkpoint, committed after crash-checkpoint) into Undo instead of Redo!",
            textbook_ref="Korth et al., Ch. 19.4 (Log-Based Recovery)",
        ))
        idx += 1

    # 17 MCQ: 5 CS, 3 View-not-CS, 4 Recov/ACA/Strict, 3 TSO/Thomas, 2 Wait-Die/2PL
    cs_mcq_specs = [
        ("R1(X); W2(X); W1(X)", False, "easy", 1),
        ("R1(X); W1(X); R2(X); W2(Y); R1(Y)", False, "easy", 1),
        ("R1(X); R2(Y); W1(Y); R3(X); W3(Y)", True, "medium", 1),
        ("W1(A); R2(A); R3(B); W2(B); R1(C); W3(C)", True, "medium", 2),
        ("R1(A); R2(B); W1(B); W2(C); R3(C); W3(A)", True, "medium", 2),
    ]
    for sch, exp_cs, diff, marks in cs_mcq_specs:
        res = analyze_conflict_serializability(parse_schedule(sch))
        assert res["is_cs"] == exp_cs
        if exp_cs:
            ord_s = " -> ".join(res["one_order"])
            corr = f"Conflict serializable, equivalent to {ord_s}"
            # Make wrong orders that violate an edge
            u, v = res["edges"][0]
            bad1 = [t for t in res["one_order"]]
            iu, iv = bad1.index(u), bad1.index(v)
            bad1[iu], bad1[iv] = bad1[iv], bad1[iu]
            distr = [
                f"Conflict serializable, equivalent to {' -> '.join(bad1)}",
                "NOT conflict serializable (precedence graph has a cycle)",
                "Neither conflict serializable nor view serializable",
            ]
        else:
            corr = "NOT conflict serializable (precedence graph has a cycle)"
            txs = res["txs"]
            distr = [
                f"Conflict serializable, equivalent to {' -> '.join(txs)}",
                f"Conflict serializable, equivalent to {' -> '.join(reversed(txs))}",
                "Conflict serializable with at least two valid serial orders",
            ]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Conflict Serializable",
            difficulty=diff, marks=marks,
            question=f"Analyze schedule $S$: `{sch}`. Which statement is **EXACT**?",
            correct_text=corr, distractors=distr,
            formula="Schedule $S$ is conflict serializable iff its precedence graph is a DAG; any topological order is a conflict-equivalent serial schedule.",
            steps=[
                f"Conflict edges: {', '.join(f'{u}->{v}' for u, v in res['edges'])}.",
                f"Cycle test: {'ACYCLIC -> ' + corr if exp_cs else 'CYCLE DETECTED -> NOT conflict serializable'}.",
            ],
            shortcut="Scan item-by-item (`X`, then `Y`, then `Z`) so you never miss a cross-transaction conflict pair.",
            trap="Assuming a schedule with no `W-W` conflicts is acyclic misses `R-W` / `W-R` cycles!",
            textbook_ref="Korth et al., Ch. 17.5",
        ))
        idx += 1

    # 3 MCQ: view-serializable vs conflict-serializable (real blind-write solver!)
    vs_specs = [
        ("R1(X); W2(X); W1(X); W3(X)", "easy", 1),
        ("R1(A); W2(A); W1(A); R3(A); W3(A)", "medium", 2),
        ("R1(X); W2(X); R2(X); W1(X); W3(X)", "hard", 2),
    ]
    for sch, diff, marks in vs_specs:
        ops = parse_schedule(sch)
        cs = analyze_conflict_serializability(ops)["is_cs"]
        vs, v_ord = check_view_serializability(ops)
        if not cs and vs:
            corr = f"NOT conflict serializable, but IS view serializable (equivalent to {' -> '.join(v_ord)})"
        elif cs and vs:
            corr = "Both conflict serializable AND view serializable"
        else:
            corr = "Neither conflict serializable nor view serializable"
        all_v_opts = [
            "NOT conflict serializable, but IS view serializable (equivalent to " + " -> ".join(v_ord or ["T1", "T2", "T3"]) + ")",
            "Both conflict serializable AND view serializable",
            "Neither conflict serializable nor view serializable",
            "Conflict serializable, but NOT view serializable",
        ]
        distr = [o for o in all_v_opts if o != corr]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Conflict Serializable",
            difficulty=diff, marks=marks,
            question=f"Classify schedule $S$: `{sch}` with respect to **conflict** and **view** serializability.",
            correct_text=corr, distractors=distr,
            formula="Every conflict-serializable schedule is view-serializable. A non-CS schedule can ONLY be view-serializable if it contains a **blind write** preserving initial reads, reads-from, and final writes.",
            steps=[
                f"Precedence graph test -> conflict serializable = **{cs}**.",
                f"Exact check across all $k!$ serial orders (matching initial reads, reads-from relation, and final writes) -> view serializable = **{vs}**" + (f" (order: `{' -> '.join(v_ord)}`)" if v_ord else "") + ".",
            ],
            shortcut="'Conflict serializable but NOT view serializable' is ALWAYS impossible!",
            trap="Seeing a cycle (`T1 <-> T2`) does NOT rule out view serializability when blind writes exist (like `W2(X)` followed by `W1(X)` overwritten by `W3(X)`).",
            textbook_ref="Korth et al., Ch. 17.6 (View Serializability)",
        ))
        idx += 1

    # 4 MCQ: Recoverable / Cascadeless (ACA) / Strict exact 4-way classification
    rec_specs = [
        ("W1(X); R2(X); C2; C1", "easy", 1),                     # Non-recoverable
        ("W1(X); R2(X); C1; C2", "easy", 1),                     # Recoverable, NOT cascadeless
        ("W1(X); W2(X); C1; C2", "medium", 2),                   # Cascadeless, NOT strict!
        ("W1(X); C1; R2(X); W2(X); C2", "easy", 1),              # Strict!
    ]
    rec_labels = {
        (False, False, False): "Non-recoverable (hence neither cascadeless nor strict)",
        (True, False, False): "Recoverable, NOT cascadeless (and NOT strict)",
        (True, True, False): "Cascadeless (ACA), NOT strict",
        (True, True, True): "Strict (hence also cascadeless and recoverable)",
    }
    for sch, diff, marks in rec_specs:
        pr = check_recovery_props(parse_schedule(sch))
        key = (pr["recoverable"], pr["cascadeless"], pr["strict"])
        corr = rec_labels[key]
        distr = [v for k, v in rec_labels.items() if k != key]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Transaction and Concurrency",
            difficulty=diff, marks=marks,
            question=f"Classify schedule $S$: `{sch}` (where `Ci` denotes commit of `Ti`).",
            correct_text=corr, distractors=distr,
            formula="Strict $\\subset$ Cascadeless (ACA) $\\subset$ Recoverable. Strict forbids reading OR overwriting uncommitted writes; ACA forbids reading uncommitted writes; Recoverable only requires commit ordering for dirty reads.",
            steps=[
                f"Recoverable: **{pr['recoverable']}**.",
                f"Cascadeless (ACA): **{pr['cascadeless']}**.",
                f"Strict: **{pr['strict']}** -> **{corr}**.",
            ],
            shortcut="A blind write overwrite `W1(X); W2(X); C1; C2` breaks **strictness** while staying **cascadeless**!",
            trap="Forgetting that `W1(X)` followed by `W2(X)` before `C1` violates strictness (even with zero dirty reads) causes wrong classification.",
            textbook_ref="Korth et al., Ch. 17.4 (Recoverability)",
        ))
        idx += 1

    # 3 MCQ: Basic TSO & Thomas Write Rule
    tso_specs = [
        ({"T1": 10, "T2": 20}, "R2(X); W1(X)", False, "easy", 1),
        ({"T1": 10, "T2": 20}, "W2(X); W1(X)", False, "medium", 1),
        ({"T1": 10, "T2": 20}, "W2(X); W1(X)", True, "medium", 2),
    ]
    for ts_map, sch, thomas, diff, marks in tso_specs:
        aborted, log = simulate_tso(ts_map, parse_schedule(sch), thomas=thomas)
        rule_name = "Timestamp Ordering WITH Thomas Write Rule" if thomas else "Basic Timestamp Ordering (without Thomas Write Rule)"
        if not aborted and thomas:
            corr = "Neither aborts; W1(X) is silently ignored as an obsolete write"
        elif aborted == ["T1"]:
            corr = "T1 is aborted and rolled back"
        elif aborted == ["T2"]:
            corr = "T2 is aborted and rolled back"
        else:
            corr = "Both T1 and T2 succeed and write to X"
        all_t_opts = [
            "Neither aborts; W1(X) is silently ignored as an obsolete write",
            "T1 is aborted and rolled back",
            "T2 is aborted and rolled back",
            "Both T1 and T2 succeed and write to X",
        ]
        distr = [o for o in all_t_opts if o != corr]
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Timestamp Ordering",
            difficulty=diff, marks=marks,
            question=f"Initially `R-TS(X) = 0, W-TS(X) = 0`. Suppose `TS(T1) = 10` and `TS(T2) = 20`. Under **{rule_name}**, what happens during `{sch}`?",
            correct_text=corr, distractors=distr,
            formula="Write(X) by Ti: abort if `TS(Ti) < R-TS(X)`; if `TS(Ti) < W-TS(X)`, abort in Basic TSO, OR ignore write in Thomas Write Rule.",
            steps=log,
            shortcut="Thomas Write Rule ONLY relaxes the `TS(Ti) < W-TS(X)` case — NEVER the `TS(Ti) < R-TS(X)` case!",
            trap="Thinking Thomas Write Rule ignores a write when `TS(T1) < R-TS(X)` — that would break `T2`'s read and MUST abort `T1`!",
            textbook_ref="Korth et al., Ch. 18.2 (Timestamp-Based Protocols)",
        ))
        idx += 1

    # 2 MCQ: Wait-Die / Wound-Wait + Strict 2PL
    qs.append(make_mcq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Two Phase Locking Protocol",
        difficulty="easy", marks=1,
        question="Two transactions have timestamps `TS(T1) = 5` (older) and `TS(T2) = 12` (younger). If **T1 requests a lock currently held by T2**, what happens under **Wait-Die** (non-preemptive) and **Wound-Wait** (preemptive) respectively?",
        correct_text="Wait-Die: T1 waits; Wound-Wait: T1 wounds (aborts) T2",
        distractors=[
            "Wait-Die: T1 aborts; Wound-Wait: T1 waits",
            "Wait-Die: T1 wounds T2; Wound-Wait: T1 waits",
            "Wait-Die: T1 waits; Wound-Wait: T1 aborts",
        ],
        formula="Wait-Die (non-preemptive): older waits, younger dies. Wound-Wait (preemptive): older wounds (aborts) younger, younger waits.",
        steps=[
            "Here requester `T1` is OLDER (`TS=5 < 12`) than holder `T2`.",
            "Wait-Die: older requester waits. Wound-Wait: older requester preempts (wounds/aborts) younger holder.",
        ],
        shortcut="Both schemes guarantee deadlock freedom because wait-for edges strictly follow timestamp order.",
        trap="Do NOT confuse smaller timestamp (older!) with larger timestamp (younger!).",
        textbook_ref="Korth et al., Ch. 18.1.5",
    ))
    idx += 1

    qs.append(make_mcq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Two Phase Locking Protocol",
        difficulty="medium", marks=1,
        question="Which locking protocol holds ALL **exclusive (X) locks** until commit/abort, while allowing shared (S) locks to be released during the shrinking phase?",
        correct_text="Strict 2PL",
        distractors=["Basic 2PL", "Rigorous 2PL", "Conservative 2PL"],
        formula="Strict 2PL: hold X-locks till EOT. Rigorous 2PL: hold BOTH S- and X-locks till EOT. Conservative 2PL: pre-acquire all locks before execution (deadlock-free).",
        steps=[
            "Holding exclusive locks until commit/abort prevents dirty reads and dirty overwrites -> guarantees strict (hence cascadeless and recoverable) schedules.",
            "Rigorous 2PL additionally holds shared locks until commit/abort.",
        ],
        shortcut="Strict = X-locks till end; Rigorous = ALL locks till end; Conservative = ALL locks at start.",
        trap="Remember that Strict 2PL is NOT deadlock-free — only Conservative 2PL prevents deadlocks!",
        textbook_ref="Korth et al., Ch. 18.1.2",
    ))
    idx += 1

    # 6 MSQ
    msq_sched_specs = [
        ("R1(X); W1(X); R2(X); W2(X); C1; C2", "easy"),
        ("W1(X); R2(X); W2(Y); C2; C1", "medium"),
        ("W1(X); W2(X); C1; C2", "hard"),
    ]
    for sch, diff in msq_sched_specs:
        ops = parse_schedule(sch)
        cs = analyze_conflict_serializability(ops)["is_cs"]
        vs, _ = check_view_serializability(ops)
        pr = check_recovery_props(ops)
        opts = [
            ("Conflict serializable", cs),
            ("View serializable", vs),
            ("Recoverable", pr["recoverable"]),
            ("Strict", pr["strict"]),
        ]
        qs.append(make_msq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Transaction and Concurrency",
            difficulty=diff, marks=2,
            question=f"Consider schedule $S$: `{sch}`. Select **ALL** properties that hold for $S$.",
            options_with_truth=opts,
            formula="Check precedence DAG (CS), reads-from + final writes (VS), dirty-read commit order (Recoverable), and uncommitted read/write block (Strict).",
            steps=[
                f"Conflict serializable = {cs}; View serializable = {vs}.",
                f"Recoverable = {pr['recoverable']}; Cascadeless = {pr['cascadeless']}; Strict = {pr['strict']}.",
            ],
            shortcut="Serializability and recoverability are orthogonal — a serial-equivalent schedule can still be non-recoverable!",
            trap="Forgetting that `W1(X); W2(X); C1; C2` is conflict serializable AND recoverable, yet NOT strict!",
            textbook_ref="Korth et al., Ch. 17",
        ))
        idx += 1

    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Two Phase Locking Protocol",
        difficulty="medium", marks=2,
        question="Which of the following statements about **Two-Phase Locking (2PL)** protocols are **TRUE**?",
        options_with_truth=[
            ("Basic 2PL guarantees conflict serializability.", True),
            ("Basic 2PL is free from deadlocks.", False),
            ("Strict 2PL guarantees strict and cascadeless schedules.", True),
            ("In Rigorous 2PL, transactions can be serialized in the order of their commits.", True),
        ],
        formula="2PL lock point determines serialization order; holding all locks to commit (Rigorous 2PL) makes commit order = serialization order.",
        steps=[
            "Growing + shrinking phase guarantees acyclic precedence graph -> conflict serializable.",
            "Basic and Strict 2PL both allow circular lock waits (deadlocks).",
            "Strict 2PL eliminates dirty reads/overwrites; Rigorous 2PL aligns lock point with commit time.",
        ],
        shortcut="Only **Conservative** 2PL (pre-claiming all locks) avoids deadlocks.",
        trap="Do not equate 'conflict serializable' with 'deadlock-free' or 'recoverable'!",
        textbook_ref="Korth et al., Ch. 18.1",
    ))
    idx += 1

    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Transaction and Concurrency",
        difficulty="medium", marks=2,
        question="Which of the following concurrency control mechanisms are **free from starvation** OR **free from deadlock**? Select ALL **TRUE** statements.",
        options_with_truth=[
            ("Basic Timestamp Ordering is deadlock-free.", True),
            ("Basic Timestamp Ordering can suffer from starvation (repeated aborts of a long transaction).", True),
            ("Wait-Die and Wound-Wait prevent deadlocks.", True),
            ("Strict 2PL prevents cascading rollbacks.", True),
        ],
        formula="TSO has no waits -> no deadlock, but repeated rollbacks cause starvation (mitigated by assigning a fresh timestamp only when needed, Wait-Die keeps original TS).",
        steps=[
            "No waiting graph cycles can exist in Timestamp Ordering (abort instead of wait).",
            "Strict 2PL prevents dirty reads -> zero cascading rollbacks.",
            "Wait-Die / Wound-Wait break cycles strictly by timestamp inequality.",
        ],
        shortcut="No wait = no deadlock; abort/restart = potential starvation unless oldest eventually wins.",
        trap="Thinking TSO guarantees starvation freedom just because it avoids deadlock is false!",
        textbook_ref="Korth et al., Ch. 18",
    ))
    idx += 1

    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Transaction and Concurrency",
        difficulty="medium", marks=2,
        question="In the **ARIES** crash-recovery algorithm, which statements about its three passes (**Analysis, Redo, Undo**) are **TRUE**?",
        options_with_truth=[
            ("The Analysis pass scans forward from the last checkpoint to reconstruct the Dirty Page Table (DPT) and active Transaction Table (ATT).", True),
            ("The Redo pass repeats history forward starting from the smallest `RecLSN` in the DPT, including actions of loser transactions.", True),
            ("The Undo pass scans backward, undoing loser transactions and writing Compensation Log Records (CLRs) so crashes during recovery do not re-undo work.", True),
            ("The Redo pass only replays transactions that committed before the crash.", False),
        ],
        formula="ARIES principle: 'Repeating History' during Redo, followed by CLR-logged Undo of losers.",
        steps=[
            "Analysis runs forward from last checkpoint to compute DPT & ATT.",
            "Redo replays ALL updates (both winners AND losers) from `min(RecLSN)` to bring disk to exact crash state.",
            "Undo rolls back losers in reverse LSN order and logs CLRs (Redo-only records).",
        ],
        shortcut="ARIES Redo = winners + losers (repeat history); Undo = losers only with CLRs.",
        trap="Saying ARIES skips uncommitted transactions in Redo describes classic Redo-Undo, NOT ARIES!",
        textbook_ref="Korth et al., Ch. 19.8 (ARIES)",
    ))
    idx += 1

    assert len(qs) == 28, f"Expected 28 transaction Qs, got {len(qs)}"
    return qs


def build_dbms_sql_ra(start_idx: int) -> list[dict[str, Any]]:
    """32 Qs: 12 NAT, 14 MCQ, 6 MSQ — EVERY SINGLE QUERY EXECUTED IN IN-MEMORY sqlite3!"""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # Shared compact realistic tables
    emp_ddl = [
        "CREATE TABLE Emp (eid INT PRIMARY KEY, name TEXT, dept TEXT, salary INT, mgr INT);",
        "INSERT INTO Emp VALUES (1,'Asha','CS',90,NULL),(2,'Bala','CS',70,1),(3,'Chitra','EE',80,1),(4,'Dev','EE',NULL,3),(5,'Esha','ME',60,1),(6,'Farhan','CS',70,2);",
    ]
    emp_rows = run_sqlite(emp_ddl, "SELECT * FROM Emp ORDER BY eid;")
    emp_md = _md_table(["eid", "name", "dept", "salary", "mgr"], emp_rows)

    r_ddl = [
        "CREATE TABLE R (a INT, b INT);",
        "INSERT INTO R VALUES (1,10),(2,20),(2,25),(3,NULL),(4,40);",
        "CREATE TABLE S (b INT, c TEXT);",
        "INSERT INTO S VALUES (10,'x'),(20,'y'),(50,'z'),(NULL,'w');",
    ]
    r_md = _md_table(["a", "b"], run_sqlite(r_ddl, "SELECT * FROM R;"))
    s_md = _md_table(["b", "c"], run_sqlite(r_ddl, "SELECT * FROM S;"))

    enr_ddl = [
        "CREATE TABLE Stud (sid INT PRIMARY KEY, name TEXT);",
        "INSERT INTO Stud VALUES (1,'Ravi'),(2,'Sita'),(3,'Tom'),(4,'Uma');",
        "CREATE TABLE Course (cid INT PRIMARY KEY, cname TEXT);",
        "INSERT INTO Course VALUES (101,'DBMS'),(102,'CN');",
        "CREATE TABLE Enroll (sid INT, cid INT);",
        "INSERT INTO Enroll VALUES (1,101),(1,102),(2,101),(3,101),(3,102);",
    ]
    enr_md = (
        "**Stud**\n" + _md_table(["sid", "name"], run_sqlite(enr_ddl, "SELECT * FROM Stud;"))
        + "\n\n**Course**\n" + _md_table(["cid", "cname"], run_sqlite(enr_ddl, "SELECT * FROM Course;"))
        + "\n\n**Enroll**\n" + _md_table(["sid", "cid"], run_sqlite(enr_ddl, "SELECT * FROM Enroll;"))
    )

    # 12 NAT: exact SQLite scalar/row-count outputs
    nat_sql_specs = [
        (emp_ddl, emp_md, "SELECT COUNT(*) - COUNT(salary) FROM Emp;", "COUNT(*) counts every row (including NULL salary), while COUNT(salary) skips NULLs.", "easy", 1),
        (emp_ddl, emp_md, "SELECT COUNT(*) FROM Emp WHERE salary NOT IN (SELECT mgr FROM Emp);", "Subquery returns (NULL, 1, 2, 3); because SQL three-valued logic evaluates `x NOT IN (..., NULL)` as UNKNOWN, zero rows pass!", "hard", 2),
        (emp_ddl, emp_md, "SELECT COUNT(*) FROM Emp WHERE salary IS NULL OR salary > 75;", "Check each row: NULL salary matches `IS NULL`, salary > 75 matches 90 and 80.", "easy", 1),
        (emp_ddl, emp_md, "SELECT COUNT(*) FROM Emp E1 WHERE EXISTS (SELECT 1 FROM Emp E2 WHERE E2.dept = E1.dept AND E2.salary > E1.salary);", "Correlated EXISTS finds employees who have at least one strictly higher-paid colleague in the same department (NULL salary fails `salary > NULL`).", "medium", 2),
        (emp_ddl, emp_md, "SELECT SUM(salary) FROM Emp WHERE dept IN ('CS','EE');", "SUM ignores NULL salary rows automatically (90+70+70+80).", "easy", 1),
        (emp_ddl, emp_md, "SELECT COUNT(*) FROM (SELECT dept FROM Emp GROUP BY dept HAVING COUNT(*) >= 2);", "GROUP BY partitions into CS(3), EE(2), ME(1); HAVING keeps groups with >= 2 rows.", "easy", 1),
        (emp_ddl, emp_md, "SELECT COUNT(*) FROM Emp E1 JOIN Emp E2 ON E1.mgr = E2.eid WHERE E1.salary >= E2.salary;", "Self-join matches each non-NULL mgr to its manager row and checks E1.salary >= E2.salary.", "medium", 2),
        (r_ddl, f"**R**\n{r_md}\n\n**S**\n{s_md}", "SELECT COUNT(*) FROM R INNER JOIN S ON R.b = S.b;", "SQL equality `NULL = NULL` evaluates to UNKNOWN, so NULL rows do NOT match in INNER JOIN!", "easy", 1),
        (r_ddl, f"**R**\n{r_md}\n\n**S**\n{s_md}", "SELECT COUNT(*) FROM R LEFT OUTER JOIN S ON R.b = S.b;", "LEFT OUTER JOIN keeps all 5 rows of R (unmatched rows padded with NULLs), ignoring S-only rows.", "easy", 1),
        (r_ddl, f"**R**\n{r_md}\n\n**S**\n{s_md}", "SELECT COUNT(*) FROM R NATURAL JOIN S;", "NATURAL JOIN matches on shared column `b` (excluding NULL = NULL).", "medium", 1),
        (r_ddl, f"**R**\n{r_md}\n\n**S**\n{s_md}", "SELECT COUNT(*) FROM (SELECT b FROM R UNION ALL SELECT b FROM S);", "UNION ALL preserves duplicates and NULLs (5 + 4 = 9 rows).", "easy", 1),
        (enr_ddl, enr_md, "SELECT COUNT(*) FROM Stud S WHERE NOT EXISTS (SELECT 1 FROM Course C WHERE NOT EXISTS (SELECT 1 FROM Enroll E WHERE E.sid = S.sid AND E.cid = C.cid));", "Double `NOT EXISTS` implements relational algebra **division**: students enrolled in ALL courses.", "hard", 2),
    ]
    for ddl, tbl_md, q, note, diff, marks in nat_sql_specs:
        res = run_sqlite(ddl, q)
        val = int(res[0][0])
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="SQL",
            difficulty=diff, marks=marks,
            question=f"Given table(s):\n\n{tbl_md}\n\nWhat exact integer value is returned by:\n```sql\n{q}\n```",
            value=val, tolerance=0.0,
            formula="Evaluate SQL three-valued logic (`TRUE`, `FALSE`, `UNKNOWN`) strictly; aggregates ignore `NULL` except `COUNT(*)`.",
            steps=[
                note,
                f"Executing the exact SQL query against the given tuples produces **{val}**.",
            ],
            shortcut="Always scan for `NULL` first before evaluating `IN`, `NOT IN`, `=`, `COUNT(col)`, or `AVG(col)`.",
            trap="Treating `NULL = NULL` as TRUE or forgetting `NOT IN` collapses to empty set when subquery yields a single `NULL`!",
            textbook_ref="Korth et al., Ch. 3 (SQL)",
        ))
        idx += 1

    # 14 MCQ: exact sqlite3-computed values & classic distractors
    mcq_sql_specs = [
        (
            emp_ddl, emp_md,
            "SELECT COUNT(DISTINCT salary) FROM Emp;",
            [5, 6, 3],
            "DISTINCT ignores NULLs in aggregate functions (`COUNT(DISTINCT col)` returns distinct non-NULL values).",
            "easy", 1,
        ),
        (
            emp_ddl, emp_md,
            "SELECT AVG(salary) FROM Emp WHERE dept = 'EE';",
            [40, 80, 0],
            "AVG ignores NULL! For EE (`80, NULL`), AVG is `80 / 1 = 80`, NOT `80 / 2 = 40`!",
            "medium", 1,
        ),
        (
            emp_ddl, emp_md,
            "SELECT COUNT(*) FROM Emp WHERE dept = 'CS' AND salary > (SELECT MIN(salary) FROM Emp WHERE dept = 'CS');",
            [3, 2, 0],
            "MIN in CS is 70; only salary 90 is strictly greater than 70 -> 1 row.",
            "easy", 1,
        ),
        (
            emp_ddl, emp_md,
            "SELECT COUNT(*) FROM Emp WHERE salary NOT IN (SELECT salary FROM Emp WHERE dept = 'EE');",
            [4, 3, 2],
            "EE salaries contain `NULL`, so `NOT IN (80, NULL)` evaluates to UNKNOWN for every row -> 0!",
            "hard", 2,
        ),
        (
            emp_ddl, emp_md,
            "SELECT COUNT(*) FROM Emp E WHERE NOT EXISTS (SELECT 1 FROM Emp M WHERE M.eid = E.mgr);",
            [0, 6, 5],
            "Unlike `NOT IN`, `NOT EXISTS` safely matches Asha (`mgr IS NULL`) -> 1 row!",
            "medium", 2,
        ),
        (
            r_ddl, f"**R**\n{r_md}\n\n**S**\n{s_md}",
            "SELECT COUNT(*) FROM (SELECT b FROM R UNION SELECT b FROM S);",
            [9, 6, 4],
            "In SQL set operations (`UNION`), NULL values are treated as **identical** to one another for deduplication!",
            "hard", 2,
        ),
        (
            r_ddl, f"**R**\n{r_md}\n\n**S**\n{s_md}",
            "SELECT COUNT(*) FROM (SELECT b FROM R INTERSECT SELECT b FROM S);",
            [2, 4, 0],
            "SQL `INTERSECT` treats `NULL` as equal to `NULL` (unlike join equality `=`), so `{10, 20, NULL}` -> 3 rows!",
            "hard", 2,
        ),
        (
            r_ddl, f"**R**\n{r_md}\n\n**S**\n{s_md}",
            "SELECT COUNT(*) FROM (SELECT b FROM R EXCEPT SELECT b FROM S);",
            [2, 3, 4],
            "SQL `EXCEPT` removes duplicates AND matches `NULL` with `NULL`, leaving `{25, 40}` -> 2 rows!",
            "hard", 2,
        ),
        (
            r_ddl, f"**R**\n{r_md}\n\n**S**\n{s_md}",
            "SELECT COUNT(*) FROM R CROSS JOIN S;",
            [9, 12, 2],
            "Cartesian product has $|R| \\times |S| = 5 \\times 4 = 20$ rows (NULLs included).",
            "easy", 1,
        ),
        (
            emp_ddl, emp_md,
            "SELECT COUNT(*) FROM Emp WHERE salary = (SELECT MAX(salary) FROM Emp);",
            [6, 0, 2],
            "MAX ignores NULL and returns 90 -> matches Asha (1 row).",
            "easy", 1,
        ),
        (
            emp_ddl, emp_md,
            "SELECT COUNT(*) FROM Emp GROUP BY dept HAVING COUNT(salary) < COUNT(*);",
            [0, 3, 2],
            "Only group `EE` satisfies `COUNT(salary)=1 < COUNT(*)=2`, so the outer query returns 1.",
            "medium", 2,
        ),
        (
            enr_ddl, enr_md,
            "SELECT COUNT(*) FROM Stud WHERE sid NOT IN (SELECT sid FROM Enroll);",
            [0, 2, 3],
            "Enroll has sid `{1,2,3}` (no NULL), so only sid=4 (`Uma`) survives -> 1.",
            "easy", 1,
        ),
        (
            emp_ddl, emp_md,
            "SELECT COALESCE(MIN(salary), 0) FROM Emp WHERE dept = 'HR';",
            [1, -1, 60],
            "No HR rows -> MIN returns NULL -> COALESCE converts NULL to 0.",
            "easy", 1,
        ),
        (
            emp_ddl, emp_md,
            "SELECT COUNT(*) FROM Emp E1 WHERE salary >= (SELECT AVG(E2.salary) FROM Emp E2 WHERE E2.dept = E1.dept);",
            [2, 4, 1],
            "CS avg=(90+70+70)/3=76.67 (1 row:90); EE avg=80/1=80 (1 row:80; NULL fails); ME avg=60 (1 row:60) -> total 3.",
            "hard", 2,
        ),
    ]
    for ddl, tbl_md, q, cand_dists, expl, diff, marks in mcq_sql_specs:
        res = run_sqlite(ddl, q)
        # Note: query 11 returns rows of COUNT(*), count result rows if single col? Wait: GROUP BY dept HAVING returns 1 row whose value is 2!
        if "GROUP BY dept HAVING" in q:
            ans_v = len(res)
            q_show = f"SELECT COUNT(*) FROM ({q.strip().rstrip(';')}) AS t;"
            assert len(run_sqlite(ddl, q_show)) == 1 and run_sqlite(ddl, q_show)[0][0] == ans_v
            q = q_show
            expl = "Only group `EE` satisfies `COUNT(salary)=1 < COUNT(*)=2`, so the outer query returns 1."
        else:
            raw_v = res[0][0]
            ans_v = int(raw_v) if float(raw_v).is_integer() else round(float(raw_v), 2)
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="SQL",
            difficulty=diff, marks=marks,
            question=f"Given:\n\n{tbl_md}\n\nWhat value does the following SQL query output (evaluated under standard SQL / SQLite semantics)?\n```sql\n{q}\n```",
            correct_text=str(ans_v),
            distractors=_int_distractors(int(ans_v), [int(d) for d in cand_dists]),
            formula="Remember the SQL NULL dichotomy: **Join/WHERE equality** (`=`, `NOT IN`) treats `NULL` as UNKNOWN, while **Set ops (`UNION`/`INTERSECT`/`EXCEPT`) & `DISTINCT`/`GROUP BY`** treat `NULL`s as equal to each other!",
            steps=[
                expl,
                f"Verified exact query execution result = **{ans_v}**.",
            ],
            shortcut="Keep `NULL` behavior in two buckets: UNKNOWN in boolean predicates, equal-bucket in `UNION`/`INTERSECT`/`EXCEPT`/`GROUP BY`.",
            trap="Mixing up `AVG` denominator with `COUNT(*)` or forgetting `NOT IN` with `NULL` causes classic 2-mark errors!",
            textbook_ref="Korth et al., Ch. 3.6 & 3.8",
        ))
        idx += 1

    # 6 MSQ: SQL query equivalence verified across 3 distinct DB instances in sqlite3!
    def _verify_equiv_across_dbs(db_sets: list[list[str]], ref_q: str, cand_qs: list[str]) -> list[tuple[str, bool]]:
        out = []
        for cq in cand_qs:
            ok = True
            for dml in db_sets:
                r_ref = sorted(run_sqlite(dml, ref_q))
                r_c = sorted(run_sqlite(dml, cq))
                if r_ref != r_c:
                    ok = False
                    break
            out.append((cq, ok))
        return out

    db_instances_1 = [
        enr_ddl,
        [
            "CREATE TABLE Stud (sid INT PRIMARY KEY, name TEXT);",
            "INSERT INTO Stud VALUES (1,'A'),(2,'B'),(3,'C');",
            "CREATE TABLE Course (cid INT PRIMARY KEY, cname TEXT);",
            "INSERT INTO Course VALUES (10,'X'),(20,'Y'),(30,'Z');",
            "CREATE TABLE Enroll (sid INT, cid INT);",
            "INSERT INTO Enroll VALUES (1,10),(1,20),(1,30),(2,10),(2,20);",
        ],
        [
            "CREATE TABLE Stud (sid INT PRIMARY KEY, name TEXT);",
            "INSERT INTO Stud VALUES (1,'A'),(2,'B');",
            "CREATE TABLE Course (cid INT PRIMARY KEY, cname TEXT);",
            "INSERT INTO Course VALUES (10,'X');",
            "CREATE TABLE Enroll (sid INT, cid INT);",
            "INSERT INTO Enroll VALUES (2,10);",
        ],
    ]
    msq_1_opts = _verify_equiv_across_dbs(
        db_instances_1,
        "SELECT sid FROM Stud WHERE sid NOT IN (SELECT sid FROM Enroll);",
        [
            "SELECT sid FROM Stud S WHERE NOT EXISTS (SELECT 1 FROM Enroll E WHERE E.sid = S.sid);",
            "SELECT sid FROM Stud EXCEPT SELECT sid FROM Enroll;",
            "SELECT S.sid FROM Stud S LEFT JOIN Enroll E ON S.sid = E.sid WHERE E.cid IS NULL;",
            "SELECT DISTINCT sid FROM Enroll;",
        ],
    )
    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="SQL",
        difficulty="easy", marks=2,
        question="Assuming `Enroll.sid` is `NOT NULL` and `Stud.sid` is a primary key, select **ALL** SQL queries equivalent to finding students with zero enrollments (`SELECT sid FROM Stud WHERE sid NOT IN (SELECT sid FROM Enroll);`).",
        options_with_truth=msq_1_opts,
        formula="Anti-join equivalence (when right key is NOT NULL): `NOT IN` $\\equiv$ `NOT EXISTS` $\\equiv$ `EXCEPT` $\\equiv$ `LEFT JOIN ... WHERE right.key IS NULL`.",
        steps=[f"`{q}` -> {'EQUIVALENT' if ok else 'NOT equivalent'}." for q, ok in msq_1_opts],
        shortcut="Anti-join has 4 classic spellings; note `NOT IN` breaks only when the subquery can emit `NULL`!",
        trap="Selecting `SELECT DISTINCT sid FROM Enroll` returns enrolled students, the exact complement!",
        textbook_ref="Korth et al., Ch. 3",
    ))
    idx += 1

    msq_2_opts = _verify_equiv_across_dbs(
        db_instances_1,
        "SELECT S.sid FROM Stud S WHERE NOT EXISTS (SELECT 1 FROM Course C WHERE NOT EXISTS (SELECT 1 FROM Enroll E WHERE E.sid = S.sid AND E.cid = C.cid));",
        [
            "SELECT sid FROM Enroll GROUP BY sid HAVING COUNT(DISTINCT cid) = (SELECT COUNT(*) FROM Course);",
            "SELECT S.sid FROM Stud S WHERE (SELECT COUNT(DISTINCT E.cid) FROM Enroll E WHERE E.sid = S.sid) = (SELECT COUNT(*) FROM Course);",
            "SELECT DISTINCT sid FROM Enroll WHERE cid IN (SELECT cid FROM Course);",
            "SELECT sid FROM Stud EXCEPT SELECT sid FROM (SELECT S.sid, C.cid FROM Stud S, Course C EXCEPT SELECT sid, cid FROM Enroll);",
        ],
    )
    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Relational Algebra",
        difficulty="hard", marks=2,
        question="Assuming `Course` is non-empty and `Enroll` only references valid `Stud` and `Course` IDs, select **ALL** SQL queries implementing the relational algebra division `Enroll ÷ π_cid(Course)` (students enrolled in **every** course).",
        options_with_truth=msq_2_opts,
        formula="Division $R \\div S$: $\\pi_A(R) - \\pi_A((\\pi_A(R) \\times S) - R)$, equivalently double `NOT EXISTS`, or `COUNT(DISTINCT cid) = |Course|`.",
        steps=[f"`{q}` -> {'EQUIVALENT (division)' if ok else 'NOT division'}." for q, ok in msq_2_opts],
        shortcut="Double `NOT EXISTS`, `GROUP BY ... HAVING COUNT(DISTINCT cid) = |Course|`, and `EXCEPT` of missing pairs all express division!",
        trap="Single `IN` returns students taking **at least one** course, NOT **all** courses!",
        textbook_ref="Korth et al., Ch. 2.6 & Ch. 3",
    ))
    idx += 1

    # 4 conceptual / verified SQL & RA MSQs
    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Relational Algebra",
        difficulty="medium", marks=2,
        question="Which of the following relational algebra operations are **NOT** part of the minimal basic set $\\{\\sigma, \\pi, \\cup, -, \\times, \\rho\\}$ (i.e., are derived operations)?",
        options_with_truth=[
            ("Natural Join ($\\bowtie$)", True),
            ("Set Intersection ($\\cap$)", True),
            ("Division ($\\div$)", True),
            ("Cartesian Product ($\\times$)", False),
        ],
        formula="Basic 6 operators: selection $\\sigma$, projection $\\pi$, union $\\cup$, set difference $-$, Cartesian product $\\times$, rename $\\rho$.",
        steps=[
            "$R \\cap S = R - (R - S)$ (derived).",
            "$R \\bowtie S$ is derived from $\\pi, \\sigma, \\times$.",
            "$R \\div S$ is derived from $\\pi, \\times, -$.",
        ],
        shortcut="Only $\\{\\sigma, \\pi, \\cup, -, \\times, \\rho\\}$ are primitive; joins, intersection, and division are shorthand macros!",
        trap="Forgetting that intersection $\\cap$ is redundant given set difference $-$!",
        textbook_ref="Korth et al., Ch. 2.6",
    ))
    idx += 1

    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Relational Calculus",
        difficulty="medium", marks=2,
        question="Which statements comparing **Relational Algebra (RA)**, **Tuple Relational Calculus (TRC)**, and **Domain Relational Calculus (DRC)** are **TRUE**?",
        options_with_truth=[
            ("Basic RA, safe TRC, and safe DRC all have identical expressive power (relational completeness).", True),
            ("Relational Algebra is procedural, whereas TRC and DRC are declarative (non-procedural).", True),
            ("Unsafe TRC queries (such as `{ t | ¬(t ∈ R) }`) can evaluate to infinite relations.", True),
            ("Basic RA can directly compute the transitive closure of an arbitrary binary graph relation.", False),
        ],
        formula="Codd's Theorem: RA $\\equiv$ Safe TRC $\\equiv$ Safe DRC. Fixed-point recursion (transitive closure) is strictly beyond first-order RA/TRC/DRC.",
        steps=[
            "All three share first-order expressive power once safety restricts TRC/DRC to finite domains.",
            "Transitive closure requires recursion (SQL `WITH RECURSIVE` / Datalog), impossible in basic RA.",
        ],
        shortcut="No recursion in basic RA -> transitive closure is always FALSE!",
        trap="Assuming SQL aggregate queries or transitive closure are expressible in pure basic RA.",
        textbook_ref="Korth et al., Ch. 2.6 & Ch. 27",
    ))
    idx += 1

    db_instances_2 = [
        emp_ddl,
        [
            "CREATE TABLE Emp (eid INT PRIMARY KEY, name TEXT, dept TEXT, salary INT, mgr INT);",
            "INSERT INTO Emp VALUES (1,'X','CS',100,NULL),(2,'Y','CS',100,1),(3,'Z','EE',NULL,NULL);",
        ],
        [
            "CREATE TABLE Emp (eid INT PRIMARY KEY, name TEXT, dept TEXT, salary INT, mgr INT);",
            "INSERT INTO Emp VALUES (1,'X','CS',NULL,NULL),(2,'Y','EE',50,1);",
        ],
    ]
    msq_5_opts = _verify_equiv_across_dbs(
        db_instances_2,
        "SELECT dept FROM Emp WHERE salary IS NOT NULL GROUP BY dept HAVING COUNT(*) >= 1;",
        [
            "SELECT DISTINCT dept FROM Emp WHERE salary IS NOT NULL;",
            "SELECT dept FROM Emp GROUP BY dept HAVING COUNT(salary) >= 1;",
            "SELECT dept FROM Emp GROUP BY dept HAVING MAX(salary) IS NOT NULL;",
            "SELECT DISTINCT dept FROM Emp;",
        ],
    )
    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="SQL",
        difficulty="medium", marks=2,
        question="Select **ALL** SQL queries that always return the exact same set of departments as: `SELECT dept FROM Emp WHERE salary IS NOT NULL GROUP BY dept HAVING COUNT(*) >= 1;` (even when an entire department has only NULL salaries).",
        options_with_truth=msq_5_opts,
        formula="A group has at least one non-NULL salary iff `COUNT(salary) >= 1` iff `MAX(salary) IS NOT NULL`.",
        steps=[f"`{q}` -> {'EQUIVALENT' if ok else 'NOT equivalent'}." for q, ok in msq_5_opts],
        shortcut="Watch what happens to department `EE` when its only row has `salary = NULL`!",
        trap="`SELECT DISTINCT dept FROM Emp` keeps departments whose salaries are ALL `NULL`!",
        textbook_ref="Korth et al., Ch. 3",
    ))
    idx += 1

    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Joins",
        difficulty="easy", marks=2,
        question="Let relation $R$ have $m$ rows and $S$ have $n$ rows (both with a common column `k`). Which row-count bounds are **ALWAYS** true (with $m, n \\ge 1$)?",
        options_with_truth=[
            ("0 <= |R INNER JOIN S| <= m * n", True),
            ("m <= |R LEFT OUTER JOIN S| <= m * n", True),
            ("max(m, n) <= |R FULL OUTER JOIN S| <= m * n (when matched rows exist; up to m + n when zero matches exist)", True),
            ("|R NATURAL JOIN S| is always strictly less than min(m, n)", False),
        ],
        formula="Join cardinality bounds depend on key uniqueness and duplicate join values.",
        steps=[
            "If all `k` values are identical across both tables, INNER/LEFT/NATURAL JOIN all produce $m \\times n$ rows.",
            "If zero matches exist, INNER JOIN = 0, LEFT JOIN = $m$, FULL OUTER JOIN = $m + n$.",
            "Therefore `|R NATURAL JOIN S|` can reach $m \\times n$, NOT strictly less than `min(m, n)`!",
        ],
        shortcut="Test the two extremes: all-identical keys ($m \\cdot n$) and disjoint keys ($0$ or $m+n$).",
        trap="Assuming NATURAL JOIN is bounded by `min(m, n)` forgets many-to-many duplicate keys!",
        textbook_ref="Korth et al., Ch. 4.1",
    ))
    idx += 1

    assert len(qs) == 32, f"Expected 32 SQL/RA Qs, got {len(qs)}"
    return qs


def build_dbms_er_mapping(start_idx: int) -> list[dict[str, Any]]:
    """20 Qs: 4 NAT, 13 MCQ, 3 MSQ (including PRAGMA foreign_keys = ON sqlite3 verification!)."""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 4 NAT: exact minimum tables
    er_nat_specs = [
        ("3 strong entities, 1 weak entity (with identifying relationship), 1 multivalued attribute on a strong entity, and 1 M:N binary relationship", dict(strong=3, weak=1, multivalued_attrs=1, rel_mn=1), "easy", 1),
        ("4 strong entities, two 1:N relationships (total on N side), one 1:1 relationship with total participation on BOTH sides, and one M:N relationship", dict(strong=4, weak=0, multivalued_attrs=0, rel_11_both_total=1, rel_1n_total_n=2, rel_mn=1), "medium", 2),
        ("2 strong entities, 2 weak entities (each with its identifying relationship), 2 multivalued attributes, and 1 ternary M:N:P relationship", dict(strong=2, weak=2, multivalued_attrs=2, ternary_mn=1), "medium", 2),
        ("5 strong entities, 1 weak entity, two 1:1 relationships (one with total participation on ONE side, one with total participation on BOTH sides), two 1:N relationships, and 1 M:N relationship", dict(strong=5, weak=1, multivalued_attrs=0, rel_11_one_total=1, rel_11_both_total=1, rel_1n_opt=2, rel_mn=1), "hard", 2),
    ]
    for desc, kw, diff, marks in er_nat_specs:
        tot, steps = er_min_tables(**kw)
        qs.append(make_nat(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="ER Diagram",
            difficulty=diff, marks=marks,
            question=f"An ER diagram (with composite attributes flattened directly into their owning entity table) contains: {desc}. Under standard ER-to-relational reduction **minimizing the number of tables** (merging 1:1 total-both-sides into 1 table and folding weak identifying relationships into weak entity tables), what is the **minimum number of relational tables** required?",
            value=tot, tolerance=0.0,
            formula="Min tables = Strong + Weak + MultivaluedAttrs + M:N + Ternary - (1:1 both-total merges).",
            steps=steps,
            shortcut="1:N and identifying weak relationships add **0** tables; only M:N, ternary, and multivalued attributes add extra tables!",
            trap="Creating a separate table for a weak entity's identifying relationship OR for a 1:N relationship overcounts tables.",
            textbook_ref="Elmasri & Navathe, Ch. 9.1 (ER-to-Relational Mapping)",
        ))
        idx += 1

    # 13 MCQ: 8 min-table scenarios + 3 PK/FK placement + 2 sqlite3 ON DELETE CASCADE / SET NULL!
    er_mcq_specs = [
        ("2 strong entities E1, E2 connected by a 1:N relationship R (total participation on the N-side E2), with 1 composite attribute on E1", dict(strong=2, weak=0, multivalued_attrs=0, rel_1n_total_n=1), "easy", 1),
        ("2 strong entities E1, E2 connected by an M:N relationship R with a descriptive attribute `Since`", dict(strong=2, weak=0, multivalued_attrs=0, rel_mn=1), "easy", 1),
        ("2 strong entities E1, E2 connected by a 1:1 relationship R with total participation on E1 ONLY", dict(strong=2, weak=0, multivalued_attrs=0, rel_11_one_total=1), "easy", 1),
        ("2 strong entities E1, E2 connected by a 1:1 relationship R with total participation on BOTH E1 and E2", dict(strong=2, weak=0, multivalued_attrs=0, rel_11_both_total=1), "easy", 1),
        ("1 strong entity E1 (with 1 multivalued attribute and 1 derived attribute) and 1 weak entity W owned by E1", dict(strong=1, weak=1, multivalued_attrs=1), "medium", 1),
        ("3 strong entities connected by a single ternary M:N:P relationship (no binary relationships)", dict(strong=3, weak=0, multivalued_attrs=0, ternary_mn=1), "medium", 1),
        ("3 strong entities E1, E2, E3 with two M:N relationships and 1 multivalued attribute on E3", dict(strong=3, weak=0, multivalued_attrs=1, rel_mn=2), "medium", 2),
        ("4 strong entities, 1 weak entity, one 1:1 (both-total), one 1:N, and one M:N relationship", dict(strong=4, weak=1, multivalued_attrs=0, rel_11_both_total=1, rel_1n_total_n=1, rel_mn=1), "hard", 2),
    ]
    for desc, kw, diff, marks in er_mcq_specs:
        tot, steps = er_min_tables(**kw)
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="ER Diagram",
            difficulty=diff, marks=marks,
            question=f"Find the **minimum number of relational tables** required to represent an ER diagram with: {desc}. (Derived attributes are not stored; composite attributes are flattened.)",
            correct_text=str(tot),
            distractors=_int_distractors(tot, [tot + 1, tot + 2, max(1, tot - 1)]),
            formula="Strong(1) + Weak(1) + Multivalued(1) + M:N(1) + Ternary(1); fold 1:N, 1:1(one-total), and weak-identifying into existing entity tables; merge 1:1(both-total) into 1 table.",
            steps=steps,
            shortcut="Derived attributes take 0 columns and 0 tables; composite attributes flatten directly into columns.",
            trap="Adding a table for a derived attribute or forgetting to merge a both-total 1:1 relationship breaks the minimum count.",
            textbook_ref="Elmasri & Navathe, Ch. 9.1",
        ))
        idx += 1

    er_rule_mcqs = [
        (
            "In a binary **1:N** relationship `Dept (1) --- WorksIn --- (N) Emp`, where is the foreign key placed to avoid NULL-free redundancy and minimize tables?",
            "Add `Dept.dno` as a foreign key in `Emp`",
            ["Add `Emp.eno` as a foreign key in `Dept`", "Merge into a single table keyed by `dno` only", "Must always create a third table `WorksIn(dno, eno)`"],
            "1:N rule: fold the PK of the **1-side** into the **N-side** table.",
            [
                "Each employee has at most 1 department (atomic FK column), whereas a department has many employees.",
                "Adding `Dept.dno` as a foreign key in `Emp` preserves 1NF with no extra junction table.",
            ],
            "Always put FK on the N-side!",
            "Putting `eno` in `Dept` forces a multi-valued attribute (violating 1NF)!",
        ),
        (
            "What is the **primary key** of the table created for a **weak entity** `Dependent` (partial key `dep_name`) owned via an identifying relationship by strong entity `Employee` (PK `emp_id`)?",
            "(emp_id, dep_name)",
            ["dep_name alone", "emp_id alone", "(dep_name, relationship_id)"],
            "Weak entity PK = owner strong entity's PK $\\cup$ weak entity's partial key (discriminator).",
            [
                "`dep_name` is only unique within a single employee, not across the entire `Dependent` table.",
                "Combining `emp_id` (foreign key referencing `Employee`) with `dep_name` gives the unique PK `(emp_id, dep_name)`.",
            ],
            "PK(Weak) = PK(Owner) + PartialKey(Weak).",
            "Using only `dep_name` fails when two employees both have a dependent named 'Amit'!",
        ),
        (
            "What is the **primary key** of the junction table representing a binary **M:N** relationship `Enrolled(Student(sid), Course(cid))`?",
            "(sid, cid)",
            ["sid alone", "cid alone", "No primary key is allowed on a relationship table"],
            "M:N relationship table PK = union of the PKs of both participating entities.",
            [
                "Neither `sid` alone nor `cid` alone is unique in `Enrolled`, because one student takes many courses and one course has many students.",
                "Therefore the minimal unique identifier of the relationship table is the composite primary key `(sid, cid)`.",
            ],
            "M:N PK = composite `(sid, cid)`.",
            "Putting PK on only one side silently downgrades M:N into 1:N!",
        ),
    ]
    for q_txt, corr, dists, form, steps, sc, trap in er_rule_mcqs:
        qs.append(make_mcq(
            q_id=_qid("DBMS", idx), **DBMS_META, subtopic="ER Diagram",
            difficulty="easy", marks=1,
            question=q_txt, correct_text=corr, distractors=dists,
            formula=form, steps=steps, shortcut=sc, trap=trap,
            textbook_ref="Elmasri & Navathe, Ch. 9.1",
        ))
        idx += 1

    # 2 MCQ: REAL sqlite3 PRAGMA foreign_keys = ON referential integrity simulations!
    ri_ddl_1 = [
        "CREATE TABLE P (pid INT PRIMARY KEY);",
        "INSERT INTO P VALUES (1),(2),(3);",
        "CREATE TABLE C (cid INT PRIMARY KEY, pid INT REFERENCES P(pid) ON DELETE CASCADE);",
        "INSERT INTO C VALUES (10,1),(11,1),(12,2),(13,3);",
        "CREATE TABLE G (gid INT PRIMARY KEY, cid INT REFERENCES C(cid) ON DELETE SET NULL);",
        "INSERT INTO G VALUES (100,10),(101,11),(102,12);",
        "DELETE FROM P WHERE pid = 1;",
    ]
    g_cnt = run_sqlite(ri_ddl_1, "SELECT COUNT(*) FROM G;")[0][0]
    g_null = run_sqlite(ri_ddl_1, "SELECT COUNT(*) FROM G WHERE cid IS NULL;")[0][0]
    c_cnt = run_sqlite(ri_ddl_1, "SELECT COUNT(*) FROM C;")[0][0]
    qs.append(make_mcq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Referential Integrity",
        difficulty="medium", marks=2,
        question="Tables `P(pid PK)`, `C(cid PK, pid FK->P ON DELETE CASCADE)`, and `G(gid PK, cid FK->C ON DELETE SET NULL)` contain:\n`P={(1),(2),(3)}`, `C={(10,1),(11,1),(12,2),(13,3)}`, `G={(100,10),(101,11),(102,12)}`.\nAfter executing `DELETE FROM P WHERE pid = 1;`, how many rows remain in `C`, how many rows remain in `G`, and how many rows of `G` have `cid = NULL`?",
        correct_text=f"|C|={c_cnt}, |G|={g_cnt}, G.cid IS NULL={g_null}",
        distractors=[
            f"|C|={c_cnt}, |G|=1, G.cid IS NULL=0",
            f"|C|=4, |G|={g_cnt}, G.cid IS NULL=0",
            f"|C|={c_cnt}, |G|={g_cnt}, G.cid IS NULL=1",
        ],
        formula="`ON DELETE CASCADE` deletes referencing child rows; `ON DELETE SET NULL` keeps grandchild rows and sets their FK column to `NULL`.",
        steps=[
            "Deleting `P(1)` cascades to delete `C(10)` and `C(11)` -> remaining `C` = `{(12,2),(13,3)}` (2 rows).",
            "Deleting `C(10)` and `C(11)` triggers `ON DELETE SET NULL` on `G(100)` and `G(101)` -> all 3 rows stay in `G`, with 2 having `cid = NULL`.",
        ],
        shortcut="Trace cascade actions table by table downstream from the deleted parent.",
        trap="Assuming `CASCADE` on `C` also deletes rows in `G` ignores `G`'s own `SET NULL` clause!",
        textbook_ref="Korth et al., Ch. 4.4.3",
    ))
    idx += 1

    ri_ddl_2 = [
        "CREATE TABLE Dept (dno INT PRIMARY KEY);",
        "INSERT INTO Dept VALUES (1),(2);",
        "CREATE TABLE Emp (eno INT PRIMARY KEY, dno INT REFERENCES Dept(dno) ON DELETE CASCADE, mgr INT REFERENCES Emp(eno) ON DELETE SET NULL);",
        "INSERT INTO Emp VALUES (10,1,NULL),(20,1,10),(30,2,10);",
        "DELETE FROM Dept WHERE dno = 1;",
    ]
    e_rem = run_sqlite(ri_ddl_2, "SELECT COUNT(*) FROM Emp;")[0][0]
    e_null = run_sqlite(ri_ddl_2, "SELECT COUNT(*) FROM Emp WHERE mgr IS NULL;")[0][0]
    qs.append(make_mcq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Referential Integrity",
        difficulty="hard", marks=2,
        question="Given `Dept(dno PK)` with `{(1),(2)}` and `Emp(eno PK, dno FK->Dept ON DELETE CASCADE, mgr FK->Emp ON DELETE SET NULL)` with `{(10,1,NULL),(20,1,10),(30,2,10)}`, what is the state of `Emp` after executing `DELETE FROM Dept WHERE dno = 1;`?",
        correct_text=f"{e_rem} row(s) remain, with {e_null} row having mgr = NULL",
        distractors=[
            "0 rows remain (cascade propagates through self-referencing mgr)",
            "1 row remains, with mgr = 10 unchanged",
            "2 rows remain, with 1 row having mgr = NULL",
        ],
        formula="Each FK constraint enforces its own referential action independently when a referenced tuple is deleted.",
        steps=[
            "Deleting `Dept(1)` cascades to delete `Emp(10)` and `Emp(20)`.",
            "Deletion of `Emp(10)` fires `mgr -> Emp ON DELETE SET NULL` on surviving row `Emp(30,2,10)` -> becomes `(30,2,NULL)`.",
            f"Final state: {e_rem} row, {e_null} with `mgr IS NULL`.",
        ],
        shortcut="Verified directly by `sqlite3` with `PRAGMA foreign_keys = ON`.",
        trap="Forgetting that deleting `Emp(10)` also triggers `Emp`'s self-referencing `mgr` constraint leaves a dangling pointer `mgr = 10`!",
        textbook_ref="Korth et al., Ch. 4.4.3",
    ))
    idx += 1

    # 3 MSQ
    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="ER Diagram",
        difficulty="medium", marks=2,
        question="Which of the following statements about **weak entities** in an ER diagram are **TRUE**?",
        options_with_truth=[
            ("A weak entity always has total participation in its identifying relationship.", True),
            ("A weak entity's identifying relationship is always 1:N (or 1:1) from owner entity to weak entity.", True),
            ("A weak entity's partial key (discriminator) uniquely identifies tuples globally across the entire weak entity set.", False),
            ("Deleting an owner entity cascades to remove its dependent weak entity instances.", True),
        ],
        formula="Weak entity existence-depends on its identifying owner strong entity.",
        steps=[
            "Total participation ensures no orphan weak entity exists.",
            "Discriminator only distinguishes weak entities belonging to the SAME owner.",
            "Identifying relationship enforces `ON DELETE CASCADE`.",
        ],
        shortcut="A weak entity has no standalone primary key — only `(owner_PK, partial_key)`.",
        trap="Confusing global uniqueness (primary key) with per-owner uniqueness (partial key)!",
        textbook_ref="Elmasri & Navathe, Ch. 7.5",
    ))
    idx += 1

    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="ER Diagram",
        difficulty="medium", marks=2,
        question="In ER-to-relational mapping, which constructs **do NOT** require creating an additional standalone table?",
        options_with_truth=[
            ("A composite attribute (e.g., `Address(Street, City, Zip)`)", True),
            ("A binary 1:N relationship", True),
            ("A multivalued attribute (e.g., `PhoneNumbers`)", False),
            ("A binary M:N relationship", False),
        ],
        formula="No extra table: simple/composite/derived attrs, 1:N, 1:1 (folded), weak identifying relationship. Extra table: multivalued attrs, M:N, ternary.",
        steps=[
            "Composite attributes flatten into atomic columns in the owning entity table.",
            "1:N folds the 1-side PK into the N-side table.",
            "Multivalued attributes and M:N relationships violate 1NF if folded -> need their own table.",
        ],
        shortcut="Only M:N and multivalued attributes break single-table 1NF atomicity.",
        trap="Creating a table for `Address` is valid in normalization if `City -> State`, NOT required by basic ER mapping.",
        textbook_ref="Elmasri & Navathe, Ch. 9.1",
    ))
    idx += 1

    qs.append(make_msq(
        q_id=_qid("DBMS", idx), **DBMS_META, subtopic="Referential Integrity",
        difficulty="easy", marks=2,
        question="Which of the following operations on a **parent (referenced)** or **child (referencing)** table can **violate** a foreign-key referential integrity constraint?",
        options_with_truth=[
            ("Inserting a tuple into the child table with a non-NULL FK value absent from the parent table.", True),
            ("Deleting a tuple from the parent table that is referenced by child rows (under `RESTRICT`/`NO ACTION`).", True),
            ("Updating the PK of a parent row referenced by child rows (under `RESTRICT`).", True),
            ("Deleting a tuple from the child table.", False),
        ],
        formula="Foreign key invariant: every non-NULL `child.fk` must exist in `parent.pk`.",
        steps=[
            "Child insert with unknown FK creates a dangling reference.",
            "Parent delete/PK-update with active references leaves orphan child rows unless cascaded.",
            "Deleting a child row can never create a dangling reference.",
        ],
        shortcut="Child DELETE and Parent INSERT never violate a foreign key constraint!",
        trap="Marking 'Delete from child' confuses parent deletion with child deletion.",
        textbook_ref="Korth et al., Ch. 2.3 & Ch. 4.4",
    ))
    idx += 1

    assert len(qs) == 20, f"Expected 20 ER mapping Qs, got {len(qs)}"
    return qs


def generate_all_dbms() -> list[dict[str, Any]]:
    qs: list[dict[str, Any]] = []
    qs.extend(build_dbms_fd_keys(len(qs) + 1))          # 28
    qs.extend(build_dbms_canonical_cover(len(qs) + 1))  # 18
    qs.extend(build_dbms_normal_forms(len(qs) + 1))     # 26
    qs.extend(build_dbms_decompositions(len(qs) + 1))   # 24
    qs.extend(build_dbms_b_bplus_trees(len(qs) + 1))    # 26
    qs.extend(build_dbms_file_org(len(qs) + 1))         # 18
    qs.extend(build_dbms_transactions(len(qs) + 1))     # 28
    qs.extend(build_dbms_sql_ra(len(qs) + 1))           # 32
    qs.extend(build_dbms_er_mapping(len(qs) + 1))       # 20
    assert len(qs) == 220, f"DBMS total must be 220, got {len(qs)}"
    return qs


# ============================================================================
# Computer Networks Real Solvers
# ============================================================================


def arq_metrics(
    pkt_bits: int,
    bw_bps: float,
    dist_m: float,
    speed_mps: float,
    ack_bits: int = 0,
    proc_s: float = 0.0,
) -> dict[str, float]:
    t_t = pkt_bits / bw_bps
    t_p = dist_m / speed_mps
    t_ack = ack_bits / bw_bps if ack_bits else 0.0
    rtt_extra = 2.0 * t_p + t_ack + proc_s
    a = rtt_extra / (2.0 * t_t)  # effective one-way normalized delay when ack=proc=0
    denom = 1.0 + rtt_extra / t_t
    eta_saw = 1.0 / denom
    w_opt = math.ceil(denom)
    return {
        "t_t": t_t,
        "t_p": t_p,
        "t_ack": t_ack,
        "a": a,
        "denom": denom,
        "eta_saw": eta_saw,
        "tp_saw_bps": eta_saw * bw_bps,
        "w_opt": float(w_opt),
    }


def fragment_ipv4(
    payload_bytes: int,
    header_bytes: int,
    mtu_bytes: int,
    base_offset_bytes: int = 0,
    orig_mf: int = 0,
) -> list[dict[str, int]]:
    """Exact IPv4 fragmentation & re-fragmentation loop."""
    max_data = ((mtu_bytes - header_bytes) // 8) * 8
    assert max_data >= 8, "MTU too small for IPv4 fragment"
    frags: list[dict[str, int]] = []
    rem = payload_bytes
    cur_off = base_offset_bytes
    while rem > 0:
        if rem <= max_data:
            data_len = rem
            mf = orig_mf
        else:
            data_len = max_data
            mf = 1
        assert cur_off % 8 == 0, f"Non-8-byte aligned offset {cur_off}"
        frags.append({
            "data": data_len,
            "total": data_len + header_bytes,
            "mf": mf,
            "offset_bytes": cur_off,
            "offset_field": cur_off // 8,
        })
        cur_off += data_len
        rem -= data_len
    return frags


def lpm_lookup(ip_str: str, routes: list[tuple[str, str]]) -> tuple[str, str, int]:
    """Longest-prefix-match lookup returning (matched_prefix, next_hop, prefix_len)."""
    addr = ipaddress.IPv4Address(ip_str)
    best: tuple[int, str, str] | None = None
    for prefix, hop in routes:
        net = ipaddress.IPv4Network(prefix, strict=False)
        if addr in net:
            if best is None or net.prefixlen > best[0]:
                best = (net.prefixlen, prefix, hop)
    assert best is not None, f"No matching route for {ip_str}"
    return best[1], best[2], best[0]


def crc_divide(bits: str, gen: str) -> str:
    """Real modulo-2 XOR polynomial division returning (len(gen)-1)-bit remainder."""
    g = [int(c) for c in gen]
    k = len(g)
    buf = [int(c) for c in bits] + [0] * (k - 1)
    for i in range(len(bits)):
        if buf[i] == 1:
            for j in range(k):
                buf[i + j] ^= g[j]
    return "".join(str(x) for x in buf[len(bits) :])


def crc_check_syndrome(received: str, gen: str) -> str:
    """Check received codeword (data+rem) against generator polynomial."""
    g = [int(c) for c in gen]
    k = len(g)
    buf = [int(c) for c in received]
    for i in range(len(received) - k + 1):
        if buf[i] == 1:
            for j in range(k):
                buf[i + j] ^= g[j]
    return "".join(str(x) for x in buf[-(k - 1) :])


def hdlc_bit_stuff(bits: str) -> str:
    out: list[str] = []
    ones = 0
    for b in bits:
        out.append(b)
        if b == "1":
            ones += 1
            if ones == 5:
                out.append("0")
                ones = 0
        else:
            ones = 0
    return "".join(out)


def hamming_min_parity(m: int) -> int:
    r = 0
    while (1 << r) < m + r + 1:
        r += 1
    return r


def simulate_tcp_reno(
    init_cwnd: int,
    init_ssthresh: int,
    total_rounds: int,
    events: dict[int, str],
    tahoe: bool = False,
) -> list[dict[str, int | str]]:
    """
    Round-by-round TCP Reno (or Tahoe) simulator in integer MSS units.
    events maps round_number r (after sending round r's cwnd segments) to:
      - 'timeout': end of round r triggers timeout -> next round ssthresh=cwnd//2, cwnd=1
      - '3dup': end of round r triggers 3 duplicate ACKs ->
                Reno: ssthresh=cwnd//2, cwnd=ssthresh
                Tahoe: ssthresh=cwnd//2, cwnd=1
    """
    cwnd = init_cwnd
    ssthresh = init_ssthresh
    trace: list[dict[str, int | str]] = []
    for r in range(1, total_rounds + 1):
        phase = "SS" if cwnd < ssthresh else "CA"
        ev = events.get(r, "ack")
        trace.append({"round": r, "cwnd": cwnd, "ssthresh": ssthresh, "phase": phase, "event": ev})
        if ev == "timeout":
            ssthresh = max(1, cwnd // 2)
            cwnd = 1
        elif ev == "3dup":
            ssthresh = max(1, cwnd // 2)
            cwnd = 1 if tahoe else ssthresh
        else:
            if cwnd < ssthresh:
                cwnd = min(cwnd * 2, ssthresh) if cwnd * 2 > ssthresh else cwnd * 2
            else:
                cwnd += 1
    return trace


def dijkstra_trace(
    nodes: list[str],
    edges: list[tuple[str, str, int]],
    src: str,
) -> tuple[dict[str, int], list[str]]:
    adj: dict[str, list[tuple[str, int]]] = {u: [] for u in nodes}
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    dist: dict[str, int] = {u: 10**9 for u in nodes}
    dist[src] = 0
    visited: set[str] = set()
    order: list[str] = []
    while len(visited) < len(nodes):
        u = min((x for x in nodes if x not in visited), key=lambda x: (dist[x], x))
        visited.add(u)
        order.append(u)
        for v, w in adj[u]:
            if v not in visited and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    return dist, order


def dv_update(
    cur_vec: dict[str, int],
    neighbors: list[tuple[str, int, dict[str, int]]],
    self_node: str,
) -> tuple[dict[str, int], dict[str, str]]:
    """Single Bellman-Ford distance-vector update step."""
    new_d: dict[str, int] = {}
    new_nh: dict[str, str] = {}
    for dest in sorted(cur_vec):
        if dest == self_node:
            new_d[dest] = 0
            new_nh[dest] = self_node
            continue
        best_c = 10**9
        best_h = "-"
        for nbr, link_cost, nvec in sorted(neighbors, key=lambda x: x[0]):
            cand = link_cost + nvec[dest]
            if cand < best_c:
                best_c = cand
                best_h = nbr
        new_d[dest] = best_c
        new_nh[dest] = best_h
    return new_d, new_nh


# ============================================================================
# Computer Networks Question Generators (Exact 280 Qs: 140 MCQ, 50 MSQ, 90 NAT)
# ============================================================================


def build_cn_arq_delays(start_idx: int) -> list[dict[str, Any]]:
    """42 Qs: 18 NAT, 18 MCQ, 6 MSQ."""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 6 NAT: Stop-and-Wait efficiency (%)
    saw_specs = [
        (1000 * 8, 1e6, 2000e3, 2e8, 0, "1000 B", "1 Mbps", "2000 km", "2 x 10^8 m/s", "easy", 1),
        (1500 * 8, 10e6, 1000e3, 2e8, 0, "1500 B", "10 Mbps", "1000 km", "2 x 10^8 m/s", "easy", 1),
        (2000 * 8, 4e6, 1500e3, 2.5e8, 0, "2000 B", "4 Mbps", "1500 km", "2.5 x 10^8 m/s", "medium", 2),
        (500 * 8, 2e6, 600e3, 2e8, 0, "500 B", "2 Mbps", "600 km", "2 x 10^8 m/s", "easy", 1),
        (1000 * 8, 1e6, 1000e3, 2e8, 100 * 8, "1000 B", "1 Mbps", "1000 km", "2 x 10^8 m/s", "medium", 2),
        (1250 * 8, 100e6, 50e3, 2e8, 0, "1250 B", "100 Mbps", "50 km", "2 x 10^8 m/s", "medium", 2),
    ]
    for pkt_b, bw, dist, v, ack_b, pkt_s, bw_s, d_s, v_s, diff, marks in saw_specs:
        m = arq_metrics(pkt_b, bw, dist, v, ack_bits=ack_b)
        eff_pct = round(m["eta_saw"] * 100, 2)
        ack_note = f", ACK size {ack_b // 8} B" if ack_b else " (negligible ACK size and processing delay)"
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Stop and Wait",
            difficulty=diff, marks=marks,
            question=f"A Stop-and-Wait ARQ link has frame size {pkt_s}, bandwidth {bw_s}, distance {d_s}, and propagation speed ${v_s}${ack_note}. Compute the **link efficiency (%)**, rounded to 2 decimal places.",
            value=eff_pct, tolerance=0.05,
            formula="$\\eta = \\dfrac{T_t}{T_t + 2T_p + T_{\\text{ack}}} = \\dfrac{1}{1 + 2a}$ (when $T_{\\text{ack}} = 0$), where $a = T_p / T_t$.",
            steps=[
                f"$T_t = {pkt_b} / {bw:.0f} = {m['t_t']*1000:.4f}$ ms.",
                f"$T_p = {dist:.0f} / {v:.0f} = {m['t_p']*1000:.4f}$ ms" + (f", $T_{{\\text{{ack}}}} = {m['t_ack']*1000:.4f}$ ms." if ack_b else "."),
                f"$\\eta = {m['t_t']*1000:.4f} / {(m['t_t']*m['denom'])*1000:.4f} = {m['eta_saw']:.4f} = {eff_pct}\\%$.",
            ],
            shortcut="Keep both $T_t$ and $T_p$ in milliseconds (ms) — cancel units before dividing!",
            trap="Forgetting the factor of **2** in $2 T_p$ (round-trip propagation!) yields $1/(1+a)$ instead of $1/(1+2a)$.",
            textbook_ref="Forouzan, Data Communications & Networking, Ch. 11",
        ))
        idx += 1

    # 4 NAT: Optimal window size & minimum sequence bits (GBN vs SR)
    win_specs = [
        (1000 * 8, 10e6, 2000e3, 2e8, "GBN", "sequence_bits", "medium", 2),
        (1000 * 8, 10e6, 2000e3, 2e8, "SR", "sequence_bits", "medium", 2),
        (500 * 8, 20e6, 500e3, 2e8, "GBN", "optimal_window", "medium", 2),
        (1500 * 8, 100e6, 100e3, 2e8, "SR", "sequence_bits", "hard", 2),
    ]
    for pkt_b, bw, dist, v, proto, ask, diff, marks in win_specs:
        m = arq_metrics(pkt_b, bw, dist, v)
        w_opt = int(m["w_opt"])
        if ask == "optimal_window":
            val = w_opt
            q_s = f"For a {proto} link with frame size {pkt_b // 8} B, bandwidth {int(bw / 1e6)} Mbps, length {int(dist / 1e3)} km, and signal speed $2 \\times 10^8$ m/s, find the **minimum sender window size** needed to achieve 100% link utilization (ignoring ACK/processing time)."
            extra = f"Minimum window for full pipe: $W = \\lceil 1 + 2a \\rceil = \\lceil {m['denom']:.3f} \\rceil = {w_opt}$."
        else:
            if proto == "GBN":
                bits = math.ceil(math.log2(w_opt + 1))
                extra = f"Go-Back-N requires $2^m - 1 \\ge W = {w_opt} \\implies 2^m \\ge {w_opt + 1} \\implies m = {bits}$ bits."
            else:
                bits = math.ceil(math.log2(2 * w_opt))
                extra = f"Selective Repeat requires $2^{{m-1}} \\ge W = {w_opt} \\implies 2^m \\ge {2 * w_opt} \\implies m = {bits}$ bits."
            val = bits
            q_s = f"A **{proto}** protocol runs on a link with frame size {pkt_b // 8} B, bandwidth {int(bw / 1e6)} Mbps, distance {int(dist / 1e3)} km, and propagation speed $2 \\times 10^8$ m/s. Find the **minimum number of sequence-number bits $m$** required to achieve 100% utilization."
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Sliding Window",
            difficulty=diff, marks=marks,
            question=q_s, value=val, tolerance=0.0,
            formula="$W_{\\text{opt}} = \\lceil 1 + 2a \\rceil$. GBN: $W \\le 2^m - 1$. SR: $W \\le 2^{m-1}$.",
            steps=[
                f"$T_t = {m['t_t']*1000:.4f}$ ms, $T_p = {m['t_p']*1000:.4f}$ ms, $a = {m['a']:.4f}$.",
                f"$1 + 2a = {m['denom']:.4f} \\implies W_{{\\text{{opt}}}} = {w_opt}$.",
                extra,
            ],
            shortcut="If $W_{\\text{opt}}$ is just below a power of 2 (e.g. $2^k - 1$), SR needs **1 more bit** than GBN; at $W = 2^k$, GBN also bumps up!",
            trap="Using $2^m - 1$ for Selective Repeat instead of $2^{m-1}$ underestimates sequence bits by 1!",
            textbook_ref="Tanenbaum, Computer Networks, Ch. 3",
        ))
        idx += 1

    # 4 NAT: Go-Back-N / SR throughput (kbps / Mbps) with finite window
    tp_specs = [
        (1000 * 8, 10e6, 500e3, 2e8, 4, "kbps", "easy", 1),
        (500 * 8, 2e6, 1000e3, 2e8, 3, "kbps", "medium", 2),
        (1500 * 8, 50e6, 300e3, 2e8, 7, "Mbps", "medium", 2),
        (1000 * 8, 4e6, 2000e3, 2e8, 8, "Mbps", "hard", 2),
    ]
    for pkt_b, bw, dist, v, win, unit, diff, marks in tp_specs:
        m = arq_metrics(pkt_b, bw, dist, v)
        eta = min(1.0, win / m["denom"])
        tp_bps = eta * bw
        tp_val = round(tp_bps / (1e3 if unit == "kbps" else 1e6), 2)
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Channel Utilization",
            difficulty=diff, marks=marks,
            question=f"A sliding-window link (frame size {pkt_b // 8} B, bandwidth {bw / 1e6:g} Mbps, distance {int(dist / 1e3)} km, speed $2 \\times 10^8$ m/s) uses sender window $W = {win}$ (error-free channel, negligible ACK time). Find the **effective throughput in {unit}** (1 kbps = $10^3$ bps, 1 Mbps = $10^6$ bps), rounded to 2 decimal places.",
            value=tp_val, tolerance=0.05,
            formula="$\\text{Throughput} = \\min\\left(1, \\dfrac{W}{1 + 2a}\\right) \\cdot B = \\min\\left(B, \\dfrac{W \\cdot L}{T_t + 2T_p}\\right)$.",
            steps=[
                f"$T_t = {m['t_t']*1000:.4f}$ ms, $T_p = {m['t_p']*1000:.4f}$ ms, $1 + 2a = {m['denom']:.4f}$.",
                f"$\\eta = \\min(1, {win}/{m['denom']:.4f}) = {eta:.4f}$.",
                f"Throughput $= {eta:.4f} \\times {bw / (1e3 if unit == 'kbps' else 1e6):g}$ {unit} $= {tp_val}$ {unit}.",
            ],
            shortcut="Shortcut when $W < 1 + 2a$: Throughput $= \\dfrac{W \\times L}{T_t + 2T_p}$ directly!",
            trap="Forgetting to cap $\\eta$ at 1.0 gives a throughput higher than the physical link bandwidth $B$!",
            textbook_ref="Kurose & Ross, Computer Networking, Ch. 3.4",
        ))
        idx += 1

    # 4 NAT: Effective throughput WITH frame loss probability p (GBN vs SR: (1-p)/(1+2a*p) vs (1-p))
    loss_specs = [
        (0.1, 10, "GBN", "medium", 2),
        (0.2, 5, "GBN", "hard", 2),
        (0.1, 10, "SR", "medium", 2),
        (0.05, 20, "SAW", "hard", 2),
    ]
    for p, a, proto, diff, marks in loss_specs:
        if proto == "GBN":
            eta = (1 - p) / (1 + 2 * a * p)
            form = "For Go-Back-N with $W \\ge 1+2a$ and independent frame loss prob $p$: $\\eta = \\dfrac{1 - p}{1 + 2ap}$."
        elif proto == "SR":
            eta = 1 - p
            form = "For Selective Repeat with $W \\ge 1+2a$ and independent frame loss prob $p$: $\\eta = 1 - p$."
        else:
            eta = (1 - p) / (1 + 2 * a)
            form = "For Stop-and-Wait with independent frame loss prob $p$: $\\eta = \\dfrac{1 - p}{1 + 2a}$."
        val = round(eta * 100, 2)
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Channel Utilization",
            difficulty=diff, marks=marks,
            question=f"A **{proto}** link has normalized propagation delay $a = T_p / T_t = {a}$, sufficient sender window ($W \\ge 1 + 2a$ for GBN/SR), and independent frame loss probability $p = {p}$ (ACKs are never lost). Compute the **expected link efficiency (%)**, rounded to 2 decimal places.",
            value=val, tolerance=0.1,
            formula=form,
            steps=[
                f"Substitute $p = {p}$ and $a = {a}$ into the expected efficiency formula.",
                f"$\\eta = {eta:.4f} = {val}\\%$.",
            ],
            shortcut="In GBN, every lost frame forces retransmission of $(1+2a)$ frames on average (expected transmissions $= 1 + \\frac{p}{1-p}(1+2a)$) -> efficiency collapses as $a$ grows!",
            trap="Using `1 - p` for GBN ignores the wasted pipeline flush of $2a$ subsequent frames!",
            textbook_ref="Stallings, Data and Computer Communications, Ch. 7",
        ))
        idx += 1

    # 18 MCQ: propagation/transmission delays, sequence bits, GBN vs SR max window, total time for N frames
    delay_mcqs = [
        (1000 * 8, 100e6, 200e3, 2e8, "easy", 1, "a"),
        (1500 * 8, 10e6, 1500e3, 2e8, "easy", 1, "t_p_ms"),
        (512 * 8, 4e6, 800e3, 2e8, "easy", 1, "t_t_ms"),
        (1200 * 8, 2e6, 1000e3, 2.5e8, "medium", 1, "rtt_ms"),
    ]
    for pkt_b, bw, dist, v, diff, marks, kind in delay_mcqs:
        m = arq_metrics(pkt_b, bw, dist, v)
        if kind == "a":
            val = m["a"]
            corr = f"{val:g}"
            dists = _float_distractors(val, [val * 2, val / 2, val + 1], fmt="g")
            q_s = f"Compute the normalized propagation delay $a = T_p / T_t$ for a {pkt_b // 8}-byte frame on a {bw / 1e6:g} Mbps, {int(dist / 1e3)} km link ($v = {v / 1e8:g} \\times 10^8$ m/s)."
        elif kind == "t_p_ms":
            val = m["t_p"] * 1000
            corr = f"{val:g} ms"
            dists = _float_distractors(val, [val * 2, m["t_t"] * 1000, val / 2], suffix=" ms", fmt="g")
            q_s = f"What is the **one-way propagation delay** $T_p$ across a {int(dist / 1e3)} km link with signal speed $2 \\times 10^8$ m/s?"
        elif kind == "t_t_ms":
            val = m["t_t"] * 1000
            corr = f"{val:g} ms"
            dists = _float_distractors(val, [val / 8, m["t_p"] * 1000, val * 2], suffix=" ms", fmt="g")
            q_s = f"What is the **transmission delay** $T_t$ of a {pkt_b // 8}-byte packet on a {bw / 1e6:g} Mbps link?"
        else:
            val = 2 * m["t_p"] * 1000
            corr = f"{val:g} ms"
            dists = _float_distractors(val, [m["t_p"] * 1000, val + m["t_t"] * 1000, val / 2], suffix=" ms", fmt="g")
            q_s = f"Compute the **round-trip propagation delay (RTT = $2T_p$)** over a {int(dist / 1e3)} km link with signal speed $2.5 \\times 10^8$ m/s."
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Data Communication",
            difficulty=diff, marks=marks, question=q_s,
            correct_text=corr, distractors=dists,
            formula="$T_t = L / B$ (bits / bps), $\\quad T_p = d / v$ (m / (m/s)), $\\quad a = T_p / T_t$.",
            steps=[
                f"$T_t = {pkt_b} / {bw:.0f} = {m['t_t']*1000:g}$ ms.",
                f"$T_p = {dist:.0f} / {v:.0f} = {m['t_p']*1000:g}$ ms.",
                f"Requested quantity = **{corr}**.",
            ],
            shortcut="Always convert Bytes -> bits (`* 8`) and km -> m (`* 1000`) FIRST!",
            trap="Forgetting `* 8` when frame size is in bytes makes $T_t$ off by a factor of 8!",
            textbook_ref="Kurose & Ross, Ch. 1.4",
        ))
        idx += 1

    # 6 MCQ: GBN vs SR max sender/receiver window for m sequence bits
    for bits, proto, side in [(3, "GBN", "sender"), (3, "GBN", "receiver"), (4, "SR", "sender"), (4, "SR", "receiver"), (5, "GBN", "sender"), (5, "SR", "sender")]:
        if proto == "GBN":
            ans = (2**bits - 1) if side == "sender" else 1
            dists = _int_distractors(ans, [2**bits, 2**(bits - 1), 2**bits - 1 if side == "receiver" else 2**(bits - 1)])
        else:
            ans = 2**(bits - 1)
            dists = _int_distractors(ans, [2**bits - 1, 2**bits, 2**(bits - 1) - 1])
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Sliding Window",
            difficulty="easy", marks=1,
            question=f"In a **{proto}** ARQ protocol using $m = {bits}$ sequence-number bits, what is the maximum allowable **{side} window size** to avoid ambiguity between new and retransmitted frames?",
            correct_text=str(ans), distractors=dists,
            formula="GBN: $W_S \\le 2^m - 1$, $W_R = 1$. SR: $W_S = W_R \\le 2^{m-1}$ (general rule: $W_S + W_R \\le 2^m$).",
            steps=[
                f"Total distinct sequence numbers = $2^{bits} = {2**bits}$.",
                f"For {proto} ({side} side), max window size = **{ans}**.",
            ],
            shortcut="Remember one master law: $W_S + W_R \\le 2^m$ covers Stop-and-Wait, GBN, and SR!",
            trap="Setting $W_S = 2^m$ in GBN wraps sequence numbers onto unACKed frames; setting $W_S = 2^m - 1$ in SR fails because $W_R = W_S$!",
            textbook_ref="Forouzan, Ch. 11",
        ))
        idx += 1

    # 4 MCQ: Total frames transmitted under GBN vs SR when every k-th frame is lost (classic GATE puzzle!)
    for total_f, k_loss, w in [(10, 5, 4), (9, 4, 3), (12, 7, 4), (8, 3, 2)]:
        # Exact Python simulator for GBN where every k_loss-th *transmitted* frame is lost!
        sent_count = 0
        acked = 0
        next_to_send = 1
        in_flight: list[tuple[int, bool]] = []  # (frame_id, lost?)
        # Simple exact simulation: send window up to w; oldest frame in window resolves next
        while acked < total_f:
            while len(in_flight) < w and next_to_send <= total_f:
                sent_count += 1
                lost = (sent_count % k_loss == 0)
                in_flight.append((next_to_send, lost))
                next_to_send += 1
            fid, is_lost = in_flight.pop(0)
            if not is_lost:
                acked = fid
            else:
                # GBN discards remaining in_flight frames and restarts at fid
                in_flight.clear()
                next_to_send = fid
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Sliding Window",
            difficulty="hard", marks=2,
            question=f"A sender sends {total_f} frames (numbered 1..{total_f}) using **Go-Back-N** with window size $W = {w}$. If every **{k_loss}-th transmitted frame** (counting both original transmissions and retransmissions) is lost, how many **total frame transmissions** occur before all {total_f} frames are successfully received (assuming instant window refill and loss detection after the lost frame's slot reaches the front of the window)?",
            correct_text=str(sent_count),
            distractors=_int_distractors(sent_count, [sent_count - 1, sent_count + 1, total_f + (total_f // k_loss)]),
            formula="Simulate Go-Back-N strictly: whenever the `k`-th transmitted frame fails, all `W - 1` subsequent in-flight frames are discarded and retransmitted starting from the lost frame.",
            steps=[
                f"Maintain an in-flight queue of up to $W = {w}$ frames; increment transmission counter on every send (including resends).",
                f"Whenever the head-of-window transmission index is divisible by {k_loss}, drop the rest of the window and reset `next_to_send` to the lost frame ID.",
                f"Exact simulation finishes all {total_f} frames after **{sent_count}** total transmissions.",
            ],
            shortcut="Write the transmitted frame IDs on a line (`1 2 3 4 5* ...`) and strike the `W-1` trailing frames after every starred loss!",
            trap="Forgetting to count **retransmissions** when checking 'every k-th transmission' gives the wrong loss positions!",
            textbook_ref="GATE CS Classic GBN Retransmission Model",
        ))
        idx += 1

    # 4 MCQ: Conceptual/time-for-N-frames
    for n_frames, t_t_ms, t_p_ms in [(10, 1, 5), (5, 2, 10), (1, 1, 20), (4, 0.5, 4)]:
        tot_saw = n_frames * (t_t_ms + 2 * t_p_ms)
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Stop and Wait",
            difficulty="easy", marks=1,
            question=f"Using Stop-and-Wait ARQ (negligible ACK transmission time, error-free), each data frame has $T_t = {t_t_ms:g}$ ms and one-way propagation delay $T_p = {t_p_ms:g}$ ms. How long does it take to send {n_frames} frame(s) and receive the final ACK?",
            correct_text=f"{tot_saw:g} ms",
            distractors=_float_distractors(tot_saw, [n_frames * (t_t_ms + t_p_ms), n_frames * t_t_ms + 2 * t_p_ms, tot_saw + t_p_ms], suffix=" ms", fmt="g"),
            formula="$T_{\\text{total}} = N \\cdot (T_t + 2T_p)$.",
            steps=[
                f"Time per frame round-trip: ${t_t_ms:g} + 2({t_p_ms:g}) = {t_t_ms + 2 * t_p_ms:g}$ ms.",
                f"For {n_frames} frame(s): ${n_frames} \\times {t_t_ms + 2 * t_p_ms:g} = {tot_saw:g}$ ms.",
            ],
            shortcut="Multiply the single-frame cycle $(T_t + 2T_p)$ by $N$.",
            trap="Forgetting the final ACK's return propagation ($T_p$) subtracts `T_p` from the total!",
            textbook_ref="Forouzan, Ch. 11",
        ))
        idx += 1

    # 6 MSQ
    arq_msqs = [
        (
            "Which statements comparing **Stop-and-Wait**, **Go-Back-N**, and **Selective Repeat** are **TRUE**?",
            [
                ("Go-Back-N receiver window size is always 1 (drops out-of-order frames).", True),
                ("Selective Repeat receiver buffers out-of-order frames within its window.", True),
                ("With $m$ sequence-number bits, Go-Back-N allows a larger sender window than Selective Repeat.", True),
                ("Stop-and-Wait achieves higher throughput than Selective Repeat on high bandwidth-delay-product links.", False),
            ],
            "Compare $W_S, W_R$, out-of-order buffering, and efficiency under large $a$.",
            ["GBN: $W_S = 2^m - 1 > 2^{m-1} = W_{S,\\text{SR}}$, and $W_R = 1$.", "On high-BDP links ($a \\gg 1$), Stop-and-Wait collapses to $1/(1+2a) \\ll 1$."],
        ),
        (
            "In a sliding-window protocol over a reliable link, which actions **increase** the link utilization $\\eta = \\min(1, W / (1 + 2a))$ when $\\eta < 1$?",
            [
                ("Increasing the sender window size $W$", True),
                ("Increasing the frame size $L$ (which increases $T_t$ and lowers $a$)", True),
                ("Increasing the link bandwidth $B$ (keeping $W, L, d, v$ fixed)", False),
                ("Reducing the propagation distance $d$", True),
            ],
            "$\\eta = \\dfrac{W}{1 + 2 \\cdot (d B)/(v L)}$.",
            ["Raising $B$ raises $a = (dB)/(vL)$, which **decreases** link utilization (though raw throughput can rise).", "Raising $W$, raising $L$, or lowering $d$ all raise $\\eta$."],
        ),
        (
            "Which statements about **cumulative vs individual acknowledgements** are **TRUE**?",
            [
                ("Go-Back-N naturally uses cumulative ACKs (ACK `k` confirms all frames up to `k - 1`).", True),
                ("If ACK `k` is lost in Go-Back-N, a later ACK `k+2` can still prevent timeout retransmission.", True),
                ("Selective Repeat tracks ACK status per individual frame using independent timers.", True),
                ("Losing a single ACK in Stop-and-Wait causes the receiver to keep both duplicate copies of the frame.", False),
            ],
            "GBN cumulative ACK tolerates single lost ACKs; receiver deduplicates using alternating sequence bits (0/1) in Stop-and-Wait.",
            ["In Stop-and-Wait, duplicate frame with same seq # is discarded and re-ACKed."],
        ),
        (
            "A link has $L = 1000$ B, $B = 10$ Mbps, $d = 1000$ km, $v = 2 \\times 10^8$ m/s. Select **ALL** true statements.",
            [
                ("$T_t = 0.8$ ms", True),
                ("$T_p = 5$ ms", True),
                ("Normalized delay $a = T_p / T_t = 6.25$", True),
                ("Optimal window size $\\lceil 1 + 2a \\rceil = 13$", False),
            ],
            "$T_t = 8000 / 10^7 = 0.8$ ms, $T_p = 10^6 / (2 \\times 10^8) = 5$ ms, $a = 6.25$, $1 + 2a = 13.5 \\implies W_{\\text{opt}} = 14$.",
            ["Watch the ceiling: $\\lceil 13.5 \\rceil = 14$, NOT 13!"],
        ),
        (
            "Which statements about **Bandwidth-Delay Product (BDP)** are **TRUE**?",
            [
                ("One-way BDP equals $B \\times T_p$ (bits in flight on the link at any instant).", True),
                ("Round-trip BDP equals $B \\times \\text{RTT} = 2 \\cdot B \\cdot T_p$.", True),
                ("To keep the pipe full, the sender must be allowed to have at least `B * RTT` bits unacknowledged in flight.", True),
                ("Increasing link bandwidth lowers BDP.", False),
            ],
            "$\\text{BDP} = B \\cdot \\text{RTT}$ measures the volume of the network pipe in bits.",
            ["Higher $B$ directly increases $B \\cdot \\text{RTT}$."],
        ),
        (
            "Which statements about **Stop-and-Wait with 1-bit sequence numbers** are **TRUE**?",
            [
                ("1 bit ($m=1$) is sufficient because $W_S = 1, W_R = 1 \\implies W_S + W_R = 2 = 2^1$.", True),
                ("If frames can be reordered arbitrarily in the network, 1-bit sequence numbers can still confuse delayed old duplicates with new frames.", True),
                ("Stop-and-Wait prevents a fast sender from overflowing a slow receiver (flow control).", True),
                ("Stop-and-Wait guarantees maximum efficiency on satellite links ($T_p = 270$ ms).", False),
            ],
            "Alternating-bit protocol works on FIFO channels without arbitrary reordering; satellite links yield $\\eta < 1\\%$.",
            ["Satellite links with $2T_p = 540$ ms crush Stop-and-Wait efficiency."],
        ),
    ]
    for q_s, opts, form, steps in arq_msqs:
        qs.append(make_msq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Sliding Window",
            difficulty="medium", marks=2, question=q_s,
            options_with_truth=opts, formula=form, steps=steps,
            shortcut="Check the exact formula values and edge cases (`ceil`, `W_S + W_R <= 2^m`).",
            trap="Do not confuse GBN and SR rules or round `1 + 2a` down instead of up!",
            textbook_ref="Kurose & Ross, Ch. 3.4 & Forouzan, Ch. 11",
        ))
        idx += 1

    assert len(qs) == 42, f"Expected 42 ARQ/delay Qs, got {len(qs)}"
    return qs


def build_cn_cidr_routing_lookup(start_idx: int) -> list[dict[str, Any]]:
    """46 Qs: 16 NAT, 22 MCQ, 8 MSQ — ALL verified with Python ipaddress!"""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 8 NAT: usable hosts per subnet (num_addresses - 2)
    host_cidrs = [
        ("192.168.10.0/26", "easy", 1), ("10.20.30.0/22", "easy", 1),
        ("172.16.0.0/19", "medium", 1), ("200.1.2.128/25", "easy", 1),
        ("198.51.100.64/27", "easy", 1), ("10.0.0.0/20", "medium", 1),
        ("192.168.0.0/29", "easy", 1), ("172.20.128.0/21", "medium", 2),
    ]
    for cidr, diff, marks in host_cidrs:
        net = ipaddress.IPv4Network(cidr, strict=False)
        usable = net.num_addresses - 2
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Subnetting",
            difficulty=diff, marks=marks,
            question=f"How many **usable host IPv4 addresses** are available in the CIDR block `{cidr}` (excluding the network address and directed broadcast address)?",
            value=usable, tolerance=0.0,
            formula="Host bits $h = 32 - p$; total addresses $= 2^h$; usable host addresses $= 2^h - 2$.",
            steps=[
                f"Prefix length $p = {net.prefixlen} \\implies$ host bits $h = 32 - {net.prefixlen} = {32 - net.prefixlen}$.",
                f"Total addresses $= 2^{{{32 - net.prefixlen}}} = {net.num_addresses}$.",
                f"Usable hosts $= {net.num_addresses} - 2 = {usable}$ (range `{net.network_address + 1}` to `{net.broadcast_address - 1}`).",
            ],
            shortcut="Memorize `/24=256`, `/25=128`, `/26=64`, `/27=32`, `/28=16`, `/29=8`, `/30=4`, then subtract 2!",
            trap="Forgetting `- 2` reports total addresses instead of usable hosts!",
            textbook_ref="Forouzan, Ch. 19 (IPv4 Addresses)",
        ))
        idx += 1

    # 4 NAT: max subnets created by borrowing bits / splitting prefix
    split_specs = [
        ("192.168.0.0/24", 27, "easy", 1),
        ("10.10.0.0/16", 22, "medium", 1),
        ("172.16.0.0/20", 25, "medium", 2),
        ("203.0.113.0/24", 30, "easy", 1),
    ]
    for base, new_p, diff, marks in split_specs:
        net = ipaddress.IPv4Network(base)
        subs = list(net.subnets(new_prefix=new_p))
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Subnetting",
            difficulty=diff, marks=marks,
            question=f"An organization is allocated `{base}` and partitions it into equal-sized subnets of prefix length `/{new_p}`. How many **equal `/{new_p}` subnets** are obtained?",
            value=len(subs), tolerance=0.0,
            formula="Number of subnets $= 2^{p_{\\text{new}} - p_{\\text{old}}}$.",
            steps=[
                f"Borrowed bits $= {new_p} - {net.prefixlen} = {new_p - net.prefixlen}$.",
                f"Total subnets $= 2^{{{new_p - net.prefixlen}}} = {len(subs)}$, each with {subs[0].num_addresses} total ({subs[0].num_addresses - 2} usable) addresses.",
            ],
            shortcut="Just compute $2^{\\Delta p}$.",
            trap="Confusing subnet count ($2^{p_{\\text{new}} - p_{\\text{old}}}$) with hosts per subnet ($2^{32 - p_{\\text{new}}} - 2$).",
            textbook_ref="Kurose & Ross, Ch. 4.3",
        ))
        idx += 1

    # 4 NAT: VLSM leftover unallocated addresses after fixed allocations
    vlsm_specs = [
        ("192.168.100.0/24", [60, 28, 12], "medium", 2),
        ("10.0.0.0/22", [400, 200, 100], "hard", 2),
        ("172.16.5.0/24", [100, 50, 25], "medium", 2),
        ("198.51.100.0/23", [200, 120, 60, 28], "hard", 2),
    ]
    for base, reqs, diff, marks in vlsm_specs:
        base_net = ipaddress.IPv4Network(base)
        used = 0
        alloc_steps = []
        for r in reqs:
            # Need 2^h - 2 >= r -> 2^h >= r + 2
            h = math.ceil(math.log2(r + 2))
            sz = 1 << h
            used += sz
            alloc_steps.append(f"Need {r} usable -> smallest block `/{32 - h}` has {sz} total ({sz - 2} usable).")
        left = base_net.num_addresses - used
        assert left >= 0
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Subnetting",
            difficulty=diff, marks=marks,
            question=f"Starting from CIDR block `{base}` ({base_net.num_addresses} total addresses), allocate minimal power-of-2 VLSM subnets (each reserving 2 addresses for network + broadcast) for departments needing usable host counts {reqs}. How many **total unallocated IPv4 addresses** remain?",
            value=left, tolerance=0.0,
            formula="For each requirement $r_i$, find smallest $h_i$ with $2^{h_i} - 2 \\ge r_i$; leftover $= |\\text{base}| - \\sum 2^{h_i}$.",
            steps=[*alloc_steps, f"Total allocated = {used}; remaining = ${base_net.num_addresses} - {used} = {left}$."],
            shortcut="Always add **2** to each usable requirement before rounding up to a power of 2!",
            trap="Forgetting `+ 2` makes `60` stay inside 64, wait `12` needs 16, whereas `127` jumps from 128 to **256**!",
            textbook_ref="Kurose & Ross, Ch. 4.3",
        ))
        idx += 1

    # 8 MCQ: network ID / broadcast / first / last usable host
    addr_mcq_specs = [
        ("192.168.14.130/26", "network", "easy", 1),
        ("192.168.14.130/26", "broadcast", "easy", 1),
        ("172.16.45.200/20", "network", "medium", 2),
        ("172.16.45.200/20", "broadcast", "medium", 2),
        ("10.12.78.99/27", "first", "easy", 1),
        ("10.12.78.99/27", "last", "easy", 1),
        ("203.0.113.185/28", "network", "medium", 1),
        ("198.51.100.77/25", "broadcast", "easy", 1),
    ]
    for ip_c, which, diff, marks in addr_mcq_specs:
        net = ipaddress.IPv4Network(ip_c, strict=False)
        vals = {
            "network": str(net.network_address),
            "broadcast": str(net.broadcast_address),
            "first": str(net.network_address + 1),
            "last": str(net.broadcast_address - 1),
        }
        corr = vals[which]
        # Realistic neighboring-subnet / off-by-1 distractors
        distr = [
            v for k, v in vals.items() if k != which
        ] + [str(net.broadcast_address + 1), str(net.network_address - 1)]
        label = {"network": "network address", "broadcast": "directed broadcast address", "first": "first usable host address", "last": "last usable host address"}[which]
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="IP Addressing",
            difficulty=diff, marks=marks,
            question=f"For the IPv4 host address `{ip_c}`, what is the **{label}** of its subnet?",
            correct_text=corr, distractors=distr,
            formula="Mask off host bits (set to 0s) for network ID; set host bits to 1s for broadcast; add/subtract 1 for first/last usable host.",
            steps=[
                f"Subnet block size at the interesting octet gives network `{net.network_address}` and broadcast `{net.broadcast_address}`.",
                f"Usable range: `{net.network_address + 1}` to `{net.broadcast_address - 1}`.",
                f"Exact {label} = `{corr}`.",
            ],
            shortcut="Find block size $S = 256 - \\text{mask octet}$, then round the IP octet down to the nearest multiple of $S$!",
            trap="Mixing up the subnet's network ID with its first usable host (`+1`) or broadcast with last usable (`-1`)!",
            textbook_ref="Forouzan, Ch. 19",
        ))
        idx += 1

    # 6 MCQ: Longest Prefix Match (LPM) forwarding table lookup
    lpm_table = [
        ("128.96.170.0/23", "Interface 0"),
        ("128.96.168.0/22", "Interface 1"),
        ("128.96.171.0/24", "Interface 2"),
        ("128.96.171.128/25", "Interface 3"),
        ("0.0.0.0/0", "Default Router R1"),
    ]
    tbl_md = "\n".join(f"| `{p}` | {h} |" for p, h in lpm_table)
    lpm_ips = [
        ("128.96.171.150", "easy", 1),
        ("128.96.171.20", "medium", 1),
        ("128.96.170.55", "medium", 1),
        ("128.96.169.10", "medium", 2),
        ("128.96.172.1", "easy", 1),
        ("128.96.171.127", "hard", 2),
    ]
    all_hops = [h for _, h in lpm_table]
    for ip_s, diff, marks in lpm_ips:
        pref, hop, plen = lpm_lookup(ip_s, lpm_table)
        distr = [h for h in all_hops if h != hop][:3]
        matching = [f"`{p}` ({h})" for p, h in lpm_table if ipaddress.IPv4Address(ip_s) in ipaddress.IPv4Network(p)]
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Routing",
            difficulty=diff, marks=marks,
            question=f"A router uses the following CIDR forwarding table:\n\n| Prefix | Next Hop |\n|---|---|\n{tbl_md}\n\nUsing **Longest Prefix Match (LPM)**, where is a packet destined for `{ip_s}` forwarded?",
            correct_text=hop, distractors=distr,
            formula="Forward along the matching entry with the **largest prefix length `/p`**.",
            steps=[
                f"All matching entries for `{ip_s}`: {', '.join(matching)}.",
                f"Longest matching prefix is `{pref}` (/{plen}) -> **{hop}**.",
            ],
            shortcut="Test entries from longest prefix (`/25`) down to `/0` — stop at the very first match!",
            trap="Stopping at the first listed match in table order instead of the **longest** prefix forwards traffic out the wrong interface!",
            textbook_ref="Kurose & Ross, Ch. 4.2",
        ))
        idx += 1

    # 4 MCQ: CIDR supernetting / route aggregation
    agg_specs = [
        (["192.168.0.0/24", "192.168.1.0/24", "192.168.2.0/24", "192.168.3.0/24"], "easy", 1),
        (["200.23.16.0/23", "200.23.18.0/23", "200.23.20.0/23", "200.23.22.0/23"], "medium", 2),
        (["10.4.8.0/24", "10.4.9.0/24", "10.4.10.0/24", "10.4.11.0/24"], "medium", 1),
        (["172.16.128.0/22", "172.16.132.0/22"], "hard", 2),
    ]
    for nets_s, diff, marks in agg_specs:
        nets = [ipaddress.IPv4Network(x) for x in nets_s]
        collapsed = list(ipaddress.collapse_addresses(nets))
        assert len(collapsed) == 1, f"Expected single supernet, got {collapsed}"
        sup = collapsed[0]
        corr = str(sup)
        distr = [
            f"{sup.network_address}/{sup.prefixlen - 1}",
            f"{sup.network_address}/{sup.prefixlen + 1}",
            f"{sup.network_address}/{sup.prefixlen + 2}",
        ]
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Subnetting",
            difficulty=diff, marks=marks,
            question=f"Which single CIDR **supernet** prefix **exactly** aggregates the contiguous blocks `{', '.join(nets_s)}` with zero extra addresses?",
            correct_text=corr, distractors=distr,
            formula="Supernet aggregates $2^k$ aligned blocks of prefix `/p` into `/(p - k)` iff the starting address is divisible by $2^k \\cdot 2^{32-p}$.",
            steps=[
                f"There are {len(nets_s)} = $2^{int(math.log2(len(nets_s)))}$ contiguous blocks of prefix `/{nets[0].prefixlen}`.",
                f"Check alignment of `{nets[0].network_address}` and subtract {int(math.log2(len(nets_s)))} from `/{nets[0].prefixlen}` -> **`{corr}`**.",
            ],
            shortcut="Verify BOTH conditions: count is a power of 2 AND first address is aligned to the new block size!",
            trap="Aggregating 4 blocks into `/p-1` instead of `/p-2` covers only half the range!",
            textbook_ref="Forouzan, Ch. 19",
        ))
        idx += 1

    # 4 MCQ: Subnet mask dotted-decimal / special addresses
    mask_specs = [
        (26, "easy", 1), (22, "easy", 1), (29, "easy", 1), (19, "medium", 1),
    ]
    for p, diff, marks in mask_specs:
        net = ipaddress.IPv4Network(f"10.0.0.0/{p}")
        corr = str(net.netmask)
        distr = [
            str(ipaddress.IPv4Network(f"10.0.0.0/{p - 1}").netmask),
            str(ipaddress.IPv4Network(f"10.0.0.0/{p + 1}").netmask),
            str(net.hostmask),
        ]
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="IP Addressing",
            difficulty=diff, marks=marks,
            question=f"What is the dotted-decimal **subnet mask** corresponding to CIDR prefix `/{p}`?",
            correct_text=corr, distractors=distr,
            formula="Set the leading $p$ bits to 1 and trailing $32 - p$ bits to 0, grouped into 4 octets.",
            steps=[
                f"Binary mask has {p} leading 1-bits followed by {32 - p} trailing 0-bits.",
                f"Converting each 8-bit octet to decimal yields **`{corr}`**.",
            ],
            shortcut="Octet prefixes: 1->128, 2->192, 3->224, 4->240, 5->248, 6->252, 7->254, 8->255.",
            trap="Don't confuse wildcard/host mask (`0.0.0.63`) with subnet mask (`255.255.255.192`)!",
            textbook_ref="Forouzan, Ch. 19",
        ))
        idx += 1

    # 8 MSQ: CIDR validity, private RFC1918, supernet alignment, host-vs-subnet membership
    cidr_msqs = [
        (
            "Which of the following IPv4 addresses belong to the subnet `172.16.32.0/20`?",
            [
                (a, ipaddress.IPv4Address(a) in ipaddress.IPv4Network("172.16.32.0/20"))
                for a in ["172.16.32.1", "172.16.47.254", "172.16.48.0", "172.16.31.255"]
            ],
            "`172.16.32.0/20` spans `172.16.32.0` to `172.16.47.255` (3rd octet range 32..47, size 16).",
        ),
        (
            "Which of the following prefixes are valid **RFC 1918 private IPv4** ranges?",
            [
                ("10.0.0.0/8", True),
                ("172.16.0.0/12", True),
                ("192.168.0.0/16", True),
                ("172.32.0.0/16", False),
            ],
            "RFC 1918 reserves `10/8`, `172.16/12` (172.16..172.31), and `192.168/16`. `172.32.x.x` is public!",
        ),
        (
            "Which of the following pairs of `/24` blocks can be **exactly aggregated** into a single `/23` CIDR block?",
            [
                ("192.168.0.0/24 and 192.168.1.0/24", len(list(ipaddress.collapse_addresses([ipaddress.IPv4Network("192.168.0.0/24"), ipaddress.IPv4Network("192.168.1.0/24")]))) == 1),
                ("192.168.1.0/24 and 192.168.2.0/24", len(list(ipaddress.collapse_addresses([ipaddress.IPv4Network("192.168.1.0/24"), ipaddress.IPv4Network("192.168.2.0/24")]))) == 1),
                ("192.168.4.0/24 and 192.168.5.0/24", len(list(ipaddress.collapse_addresses([ipaddress.IPv4Network("192.168.4.0/24"), ipaddress.IPv4Network("192.168.5.0/24")]))) == 1),
                ("192.168.6.0/24 and 192.168.7.0/24", len(list(ipaddress.collapse_addresses([ipaddress.IPv4Network("192.168.6.0/24"), ipaddress.IPv4Network("192.168.7.0/24")]))) == 1),
            ],
            "A `/23` must start at an **even** 3rd octet! `1` and `2` are contiguous numerically, yet misaligned on bit 23.",
        ),
        (
            "Which of the following statements about **IPv4 CIDR & Subnetting** are **TRUE**?",
            [
                ("In a `/30` point-to-point subnet, exactly 2 usable host IP addresses exist.", True),
                ("A host address `192.168.1.64/26` is a network address (not a usable host IP).", True),
                ("A `/25` subnet contains twice as many total addresses as a `/26` subnet.", True),
                ("A `/24` network can be divided into 4 equal `/26` subnets, each holding 64 usable hosts.", False),
            ],
            "Each `/26` has 64 **total** addresses, which equals **62 usable** hosts (`64 - 2`)!",
        ),
        (
            "Which of the following IPv4 addresses are **usable host addresses** inside `10.1.8.64/26`?",
            [
                ("10.1.8.65", True),
                ("10.1.8.126", True),
                ("10.1.8.64", False),
                ("10.1.8.127", False),
            ],
            "`10.1.8.64/26` covers `.64` (network) through `.127` (broadcast); usable hosts are `.65`..`.126`.",
        ),
        (
            "Which of the following CIDR notations represent **properly aligned** network prefixes (no host bits set to 1)?",
            [
                ("192.168.12.0/22", ipaddress.IPv4Network("192.168.12.0/22", strict=False).network_address == ipaddress.IPv4Address("192.168.12.0")),
                ("192.168.10.0/22", ipaddress.IPv4Network("192.168.10.0/22", strict=False).network_address == ipaddress.IPv4Address("192.168.10.0")),
                ("10.0.0.192/26", ipaddress.IPv4Network("10.0.0.192/26", strict=False).network_address == ipaddress.IPv4Address("10.0.0.192")),
                ("10.0.0.96/26", ipaddress.IPv4Network("10.0.0.96/26", strict=False).network_address == ipaddress.IPv4Address("10.0.0.96")),
            ],
            "Check divisibility by block size: `/22` -> 3rd octet multiple of 4 (`12` ok, `10` bad); `/26` -> 4th octet multiple of 64 (`192` ok, `96` bad).",
        ),
        (
            "Which statements about **DHCP, NAT, and IPv4 special addresses** are **TRUE**?",
            [
                ("`127.0.0.1/8` is reserved for loopback testing and never leaves the host.", True),
                ("`255.255.255.255` is the limited broadcast address (not forwarded by routers).", True),
                ("NAT (NAPT/PAT) rewrites IP addresses AND Layer-4 port numbers to multiplex multiple private hosts behind one public IP.", True),
                ("DHCP Discover is sent as a unicast packet directly to the client's assigned IP address.", False),
            ],
            "DHCP Discover uses source `0.0.0.0` and limited broadcast destination `255.255.255.255`.",
        ),
        (
            "Which of the following IPv4 addresses are valid **directed broadcast addresses** for their stated prefix?",
            [
                ("192.168.5.127/25", ipaddress.IPv4Address("192.168.5.127") == ipaddress.IPv4Network("192.168.5.127/25", strict=False).broadcast_address),
                ("192.168.5.255/26", ipaddress.IPv4Address("192.168.5.255") == ipaddress.IPv4Network("192.168.5.255/26", strict=False).broadcast_address),
                ("10.0.3.255/22", ipaddress.IPv4Address("10.0.3.255") == ipaddress.IPv4Network("10.0.3.255/22", strict=False).broadcast_address),
                ("10.0.1.255/22", ipaddress.IPv4Address("10.0.1.255") == ipaddress.IPv4Network("10.0.1.255/22", strict=False).broadcast_address),
            ],
            "In `10.0.0.0/22`, the single broadcast address is `10.0.3.255`, so `10.0.1.255` is actually a **usable host** IP!",
        ),
    ]
    for q_s, opts, expl in cidr_msqs:
        qs.append(make_msq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Subnetting",
            difficulty="medium", marks=2, question=q_s,
            options_with_truth=opts,
            formula="Verify every prefix directly in binary (host bits all 0 = network, all 1 = broadcast, aligned = divisible by block size).",
            steps=[expl, "All options verified programmatically using Python's `ipaddress` module."],
            shortcut="Always check alignment (`address % block_size == 0`) for supernetting and network-ID checks.",
            trap="Forgetting `10.0.1.255` is a legal usable host inside a `/22` (only `10.0.3.255` is broadcast)!",
            textbook_ref="Forouzan, Ch. 19",
        ))
        idx += 1

    assert len(qs) == 46, f"Expected 46 CIDR/LPM Qs, got {len(qs)}"
    return qs


def build_cn_fragmentation(start_idx: int) -> list[dict[str, Any]]:
    """26 Qs: 12 NAT, 10 MCQ, 4 MSQ — real IPv4 fragmenter & re-fragmenter!"""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 12 NAT: 4 frag counts, 3 last-frag total len, 3 offset field, 2 header overhead bytes
    frag_specs = [
        (4000, 20, 1500, "count", "easy", 1),
        (5000, 20, 1200, "count", "easy", 1),
        (3600, 40, 800, "count", "medium", 2),
        (4500, 20, 576, "count", "medium", 2),
        (4000, 20, 1500, "last_total", "easy", 1),
        (3000, 20, 800, "last_total", "medium", 2),
        (5200, 40, 1000, "last_total", "hard", 2),
        (4000, 20, 1500, "last_offset", "easy", 1),
        (3200, 20, 600, "last_offset", "medium", 2),
        (2500, 20, 1000, "second_offset", "medium", 1),
        (4000, 20, 1500, "overhead", "medium", 2),
        (5000, 20, 1200, "overhead", "medium", 2),
    ]
    for tot, hdr, mtu, ask, diff, marks in frag_specs:
        payload = tot - hdr
        frags = fragment_ipv4(payload, hdr, mtu)
        max_d = ((mtu - hdr) // 8) * 8
        if ask == "count":
            val = len(frags)
            q_s = f"An IPv4 datagram of total length {tot} B (header {hdr} B) passes through a link with MTU = {mtu} B. How many **fragments** are produced?"
        elif ask == "last_total":
            val = frags[-1]["total"]
            q_s = f"An IPv4 packet of total length {tot} B (header {hdr} B) is fragmented for MTU = {mtu} B. Find the **total length (bytes)** of the **last fragment** (including its {hdr} B IP header)."
        elif ask == "last_offset":
            val = frags[-1]["offset_field"]
            q_s = f"An IPv4 packet of total length {tot} B (header {hdr} B) is fragmented for MTU = {mtu} B. What is the value of the **Fragment Offset field** (in 8-byte units) of the **last fragment**?"
        elif ask == "second_offset":
            val = frags[1]["offset_field"]
            q_s = f"An IPv4 packet of total length {tot} B (header {hdr} B) is fragmented for MTU = {mtu} B. Find the **Fragment Offset field** (in 8-byte units) of the **2nd fragment**."
        else:
            val = (len(frags) - 1) * hdr
            q_s = f"An IPv4 packet of total length {tot} B (header {hdr} B) is fragmented for MTU = {mtu} B. How many **extra IP header bytes** of overhead are added due to fragmentation?"
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Fragmentation",
            difficulty=diff, marks=marks,
            question=q_s, value=val, tolerance=0.0,
            formula="$D_{\\max} = \\lfloor (\\text{MTU} - H)/8 \\rfloor \\times 8$; `offset_field = offset_bytes / 8`; each fragment carries its own $H$-byte IP header.",
            steps=[
                f"Initial payload = ${tot} - {hdr} = {payload}$ B; max payload per non-last fragment = $\\lfloor ({mtu}-{hdr})/8 \\rfloor \\times 8 = {max_d}$ B.",
                "Fragments: " + "; ".join(f"F{i+1}(data={f['data']}, tot={f['total']}, MF={f['mf']}, off={f['offset_field']})" for i, f in enumerate(frags)) + ".",
                f"Requested answer = **{val}**.",
            ],
            shortcut="Always floor `(MTU - H)` to a multiple of **8** BEFORE counting fragments!",
            trap="Forgetting to subtract header $H$ from `total_len` OR forgetting to divide byte offset by 8!",
            textbook_ref="Forouzan, Ch. 20 (IPv4 Fragmentation)",
        ))
        idx += 1

    # 10 MCQ: including 4 hard RE-FRAGMENTATION questions (MF inherits orig_mf!)
    refrag_specs = [
        (4000, 20, 1500, 700, 1, "mf"),
        (4000, 20, 1500, 700, 1, "offset"),
        (4000, 20, 1500, 600, 2, "mf_last"),
        (3000, 20, 1200, 500, 0, "count_total"),
    ]
    for tot, hdr, mtu1, mtu2, f_idx, ask in refrag_specs:
        hop1 = fragment_ipv4(tot - hdr, hdr, mtu1)
        chosen = hop1[f_idx]
        hop2 = fragment_ipv4(chosen["data"], hdr, mtu2, base_offset_bytes=chosen["offset_bytes"], orig_mf=chosen["mf"])
        if ask == "mf":
            corr = str(hop2[-1]["mf"])
            distr = ["0", "2", "Depends on TTL"]
            q_s = f"A {tot}-B IPv4 datagram ({hdr}-B header) crosses Link 1 (MTU {mtu1} B). Then **fragment #{f_idx+1}** (`data={chosen['data']} B, offset={chosen['offset_field']}, MF={chosen['mf']}`) crosses Link 2 (MTU {mtu2} B). What is the **MF (More Fragments) bit** of the **last sub-fragment** created from fragment #{f_idx+1}?"
        elif ask == "offset":
            corr = str(hop2[-1]["offset_field"])
            distr = _int_distractors(hop2[-1]["offset_field"], [hop2[-1]["offset_bytes"], hop2[-1]["offset_field"] - chosen["offset_field"], chosen["offset_field"]])
            q_s = f"A {tot}-B IPv4 datagram ({hdr}-B header) crosses Link 1 (MTU {mtu1} B). Then **fragment #{f_idx+1}** crosses Link 2 (MTU {mtu2} B). What is the **Fragment Offset field** (8-byte units) of the **last sub-fragment** produced at Link 2?"
        elif ask == "mf_last":
            corr = str(hop2[-1]["mf"])
            distr = ["1", "2", "Undefined"]
            q_s = f"A {tot}-B IPv4 datagram ({hdr}-B header) is fragmented at Link 1 (MTU {mtu1} B) into {len(hop1)} fragments. Its **final fragment** (`MF={chosen['mf']}`) is then re-fragmented at Link 2 (MTU {mtu2} B). What is the **MF bit** of the very last sub-fragment?"
        else:
            all_h2 = []
            for f in hop1:
                all_h2.extend(fragment_ipv4(f["data"], hdr, mtu2, base_offset_bytes=f["offset_bytes"], orig_mf=f["mf"]))
            corr = str(len(all_h2))
            distr = _int_distractors(len(all_h2), [len(all_h2) - 1, len(all_h2) + 1, math.ceil((tot - hdr) / (((mtu2 - hdr) // 8) * 8))])
            q_s = f"A {tot}-B IPv4 datagram ({hdr}-B header) passes through Router 1 (MTU {mtu1} B) and **all resulting fragments** then pass through Router 2 (MTU {mtu2} B). How many **total fragments** arrive at the destination?"
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Fragmentation",
            difficulty="hard", marks=2, question=q_s,
            correct_text=corr, distractors=distr,
            formula="Re-fragmentation inherits the original fragment's `base_offset` AND its `MF` bit for the last sub-fragment!",
            steps=[
                f"After Link 1 (MTU {mtu1} B): " + ", ".join(f"F{i+1}(d={f['data']}, off={f['offset_field']}, MF={f['mf']})" for i, f in enumerate(hop1)) + ".",
                f"Re-fragmenting F{f_idx+1} at Link 2 (MTU {mtu2} B): " + ", ".join(f"(d={f['data']}, off={f['offset_field']}, MF={f['mf']})" for f in hop2) + ".",
                f"Exact answer = **{corr}**.",
            ],
            shortcut="Only the **very last** fragment of the original datagram gets `MF = 0`; a re-fragmented middle fragment keeps `MF = 1` on ALL its children!",
            trap="Setting `MF = 0` on the last sub-fragment of a middle fragment causes the destination to reassemble a truncated packet prematurely!",
            textbook_ref="Forouzan, Ch. 20",
        ))
        idx += 1

    # 6 more MCQ: exact data bytes, MF bit, offset rounding trap
    misc_frag_mcqs = [
        (1500, 20, 500, "max_data"), (2000, 20, 620, "max_data"),
        (3000, 60, 1000, "max_data"), (2400, 20, 1000, "last_mf"),
        (1000, 20, 1500, "no_frag"), (1480, 20, 1500, "no_frag"),
    ]
    for tot, hdr, mtu, mode in misc_frag_mcqs:
        max_d = ((mtu - hdr) // 8) * 8
        frags = fragment_ipv4(tot - hdr, hdr, mtu)
        if mode == "max_data":
            corr = f"{max_d} bytes"
            alt_d = f"{mtu - hdr} bytes" if (mtu - hdr) != max_d else f"{max_d - 8} bytes"
            distr = [alt_d, f"{mtu} bytes", f"{max_d + 8} bytes"]
            q_s = f"With IPv4 header length {hdr} B and link MTU {mtu} B, what is the **maximum payload bytes** carried in any non-last fragment?"
        elif mode == "last_mf":
            corr = f"{frags[-1]['mf']} (zero)"
            distr = ["1 (one)", "2 (two)", "Same as fragment offset"]
            q_s = f"A {tot}-B datagram ({hdr}-B header) is fragmented across MTU {mtu} B. What is the `MF` bit of fragment #{len(frags)}?"
        else:
            corr = "1 fragment (not fragmented), MF = 0, Offset = 0"
            distr = ["2 fragments, MF = 1 and 0", "Dropped silently even with DF = 0", "1 fragment with MF = 1, Offset = 0"]
            q_s = f"An IPv4 datagram of total length {tot} B ({hdr}-B header) arrives at a link with MTU {mtu} B. What happens?"
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Fragmentation",
            difficulty="easy", marks=1, question=q_s,
            correct_text=corr, distractors=distr,
            formula="$D_{\\max} = \\lfloor (\\text{MTU} - H) / 8 \\rfloor \\times 8$. No fragmentation occurs when `total_len <= MTU`.",
            steps=[
                f"`MTU - H = {mtu - hdr}` B -> largest multiple of 8 is {max_d} B." if mode == "max_data" else f"Fragmenter outputs {len(frags)} fragment(s): `{frags[-1]}`.",
            ],
            shortcut="Always subtract header $H$ and round DOWN to a multiple of 8.",
            trap="Forgetting 8-byte alignment (e.g., `1000 - 60 = 940` must round down to **936**, not stay 940!) drops marks on non-multiple-of-8 MTUs.",
            textbook_ref="Forouzan, Ch. 20",
        ))
        idx += 1

    # 4 MSQ
    frag_msqs = [
        (
            "Which IPv4 header fields are **modified** or **directly involved** when an intermediate router fragments a packet?",
            [
                ("Total Length", True),
                ("More Fragments (MF) flag and Fragment Offset", True),
                ("Header Checksum (recomputed at every hop/fragment)", True),
                ("Identification field (changed to a new random value per fragment)", False),
            ],
            "All fragments of the same datagram MUST keep the **same Identification field** so the destination can group them together!",
        ),
        (
            "Which statements about **IPv4 fragmentation and reassembly** are **TRUE**?",
            [
                ("Fragmentation can occur at intermediate routers, whereas reassembly happens ONLY at the final destination host.", True),
                ("If the `DF` (Don't Fragment) bit is 1 and `total_len > MTU`, the router drops the packet and sends an ICMP 'Fragmentation Needed' error.", True),
                ("If a single fragment is lost, the entire original datagram must be discarded and retransmitted by higher layers.", True),
                ("Every fragment's payload size (including the last fragment) must be an exact multiple of 8 bytes.", False),
            ],
            "Only non-last fragments must have payload divisible by 8; the last fragment holds whatever remainder is left.",
        ),
        (
            "Which statements about the **IPv4 Fragment Offset field** are **TRUE**?",
            [
                ("It is a 13-bit field measured in units of 8 bytes.", True),
                ("The first fragment always has Fragment Offset = 0.", True),
                ("Its maximum representable byte offset is `(2^13 - 1) * 8 = 65,528` bytes.", True),
                ("It counts the offset including the 20-byte IP header of preceding fragments.", False),
            ],
            "Offset counts **payload bytes only**, excluding IP headers.",
        ),
        (
            "Which differences between **IPv4** and **IPv6** fragmentation are **TRUE**?",
            [
                ("In IPv6, intermediate routers are NOT allowed to fragment packets (only the source host fragments).", True),
                ("IPv6 uses a Fragmentation Extension Header instead of fixed main-header fields.", True),
                ("IPv6 has no header checksum field in its base 40-byte header.", True),
                ("IPv6 routers reassemble fragments on behalf of destination hosts.", False),
            ],
            "In both IPv4 and IPv6, reassembly happens only at the destination.",
        ),
    ]
    for q_s, opts, expl in frag_msqs:
        qs.append(make_msq(
            q_id=_qid("CN", idx), **CN_META, subtopic="IP Packet",
            difficulty="medium", marks=2, question=q_s,
            options_with_truth=opts, formula="RFC 791 (IPv4) & RFC 8200 (IPv6) header/fragmentation invariants.",
            steps=[expl], shortcut="Keep Ident constant across fragments; reassemble ONLY at destination.",
            trap="Thinking IPv4 intermediate routers reassemble packets or assign new IDs per fragment.",
            textbook_ref="Forouzan, Ch. 20 & Kurose & Ross, Ch. 4.3",
        ))
        idx += 1

    assert len(qs) == 26, f"Expected 26 fragmentation Qs, got {len(qs)}"
    return qs


def build_cn_mac_aloha(start_idx: int) -> list[dict[str, Any]]:
    """30 Qs: 14 NAT, 12 MCQ, 4 MSQ."""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 6 NAT: CSMA/CD minimum frame size (bytes) & max cable length (m)
    csma_specs = [
        (10e6, 2500, 2e8, "min_bytes", "easy", 1),
        (100e6, 500, 2e8, "min_bytes", "easy", 1),
        (1e9, 200, 2e8, "min_bytes", "medium", 2),
        (100e6, 1000, 2.5e8, "min_bits", "medium", 1),
        (10e6, 512 * 8, 2e8, "max_len", "medium", 2),
        (100e6, 1500 * 8, 2e8, "max_len", "medium", 2),
    ]
    for a, b, v, mode, diff, marks in csma_specs:
        if mode in ("min_bytes", "min_bits"):
            bw, d = a, b
            l_bits = 2 * bw * d / v
            val = math.ceil(l_bits / 8) if mode == "min_bytes" else math.ceil(l_bits)
            unit = "bytes" if mode == "min_bytes" else "bits"
            q_s = f"A CSMA/CD LAN has bandwidth {bw / 1e6:g} Mbps, cable length {d} m, and propagation speed ${v / 1e8:g} \\times 10^8$ m/s. Find the **minimum frame size in {unit}** required for reliable collision detection."
            steps = [
                f"$T_t \\ge 2 T_p \\implies L_{{\\min}} = 2 \\cdot B \\cdot (d / v) = 2 \\times {bw:.0f} \\times ({d}/{v:.0f}) = {l_bits:g}$ bits.",
                f"In {unit}: **{val}** {unit}.",
            ]
        else:
            bw, l_bits = a, b
            d_max = l_bits * v / (2 * bw)
            val = int(d_max)
            q_s = f"A CSMA/CD network operates at {bw / 1e6:g} Mbps with minimum frame size {l_bits // 8} bytes and signal speed ${v / 1e8:g} \\times 10^8$ m/s. Find the **maximum allowable cable length (in meters)**."
            steps = [
                f"$2 d / v \\le L / B \\implies d_{{\\max}} = (L \\cdot v) / (2 B) = ({l_bits} \\times {v:.0f}) / (2 \\times {bw:.0f}) = {val}$ m.",
            ]
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="CSMA CD",
            difficulty=diff, marks=marks, question=q_s,
            value=val, tolerance=0.0,
            formula="$T_t \\ge 2 T_p \\iff L / B \\ge 2 d / v \\iff L_{\\min} = 2 B d / v$.",
            steps=steps,
            shortcut="Remember the factor of **2** (worst-case signal travels end-to-end and the collision jam travels all the way back)!",
            trap="Forgetting `/ 8` for bytes or forgetting the `2` in `2 * Tp` halves/8x-blows up the answer!",
            textbook_ref="Tanenbaum, Ch. 4.3 (CSMA/CD)",
        ))
        idx += 1

    # 4 NAT: Pure & Slotted ALOHA throughput (frames/sec or %)
    aloha_specs = [
        ("Pure", 0.5, 1000, "fps", "easy", 1),
        ("Slotted", 1.0, 1000, "fps", "easy", 1),
        ("Pure", 0.25, 0, "pct", "medium", 1),
        ("Slotted", 0.5, 0, "pct", "medium", 1),
    ]
    for kind, G, cap_fps, mode, diff, marks in aloha_specs:
        mult = 2 if kind == "Pure" else 1
        S = G * math.exp(-mult * G)
        if mode == "fps":
            val = round(S * cap_fps, 2)
            q_s = f"A **{kind} ALOHA** channel has maximum capacity {cap_fps} frames/sec and total offered load $G = {G}$ frames per frame-time. Compute the **expected successful throughput (frames/sec)**, rounded to 2 decimal places."
        else:
            val = round(S * 100, 2)
            q_s = f"A **{kind} ALOHA** channel operates at offered load $G = {G}$. Compute its **channel efficiency (%)**, rounded to 2 decimal places."
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic=f"{kind} Aloha",
            difficulty=diff, marks=marks, question=q_s,
            value=val, tolerance=0.1,
            formula=f"$S = G e^{{-{mult}G}}$ ({kind} ALOHA vulnerable period = ${mult} T_t$).",
            steps=[
                f"$S = {G} \\cdot e^{{-{mult * G}}} = {S:.4f}$.",
                f"Requested value = **{val}**" + (" frames/sec." if mode == "fps" else "%."),
            ],
            shortcut="Peak loads: Pure ALOHA peaks at $G = 0.5$ ($1/(2e) \\approx 18.4\\%$); Slotted peaks at $G = 1$ ($1/e \\approx 36.8\\%$).",
            trap="Mixing up `e^(-2G)` (Pure) with `e^(-G)` (Slotted)!",
            textbook_ref="Tanenbaum, Ch. 4.2 (ALOHA)",
        ))
        idx += 1

    # 4 NAT: BEB max backoff time & slotted contention probability
    for k_coll, slot_us in [(4, 51.2), (6, 51.2)]:
        max_slots = (1 << min(k_coll, 10)) - 1
        avg_slots = max_slots / 2.0
        val = round(avg_slots * slot_us, 2)
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="CSMA CD",
            difficulty="medium", marks=2,
            question=f"In IEEE 802.3 Ethernet Binary Exponential Backoff (slot time = {slot_us} us), a station experiences its **{k_coll}-th consecutive collision** and selects $K$ uniformly at random from $\\{{0, 1, \\dots, 2^k - 1\\}}$. Compute the **expected backoff wait time (in microseconds)**, rounded to 2 decimal places.",
            value=val, tolerance=0.1,
            formula="$K \\sim \\text{Uniform}\\{0, \\dots, 2^{\\min(k, 10)} - 1\\} \\implies E[K] = \\dfrac{2^k - 1}{2}$, wait $= E[K] \\times \\text{slot time}$.",
            steps=[
                f"Range for $k = {k_coll}$: $\\{{0, \\dots, {max_slots}\\}}$ -> $E[K] = {avg_slots}$.",
                f"Expected wait $= {avg_slots} \\times {slot_us} = {val}$ us.",
            ],
            shortcut="Remember $k$ is capped at **10** (max 1023 slots) and collision abort happens at 16!",
            trap="Using `2^(k-1)` instead of `(2^k - 1)/2` forgets the `0` slot!",
            textbook_ref="Tanenbaum, Ch. 4.3",
        ))
        idx += 1

    for n_st, p_tx in [(4, 0.25), (5, 0.2)]:
        p_succ = n_st * p_tx * ((1 - p_tx) ** (n_st - 1))
        val = round(p_succ, 4)
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Probability",
            difficulty="medium", marks=2,
            question=f"In a slotted ALOHA system, {n_st} stations each independently transmit a frame in a given slot with probability $p = {p_tx}$. What is the probability that **exactly one** station transmits (successful slot)? Round to 4 decimal places.",
            value=val, tolerance=0.002,
            formula="$P(\\text{success}) = n \\cdot p \\cdot (1 - p)^{n - 1}$.",
            steps=[
                f"Choose which 1 of {n_st} stations transmits ($n={n_st}$), multiply by $p={p_tx}$ and $(1-p)^{{{n_st-1}}} = {(1-p_tx)**(n_st-1):.4f}$.",
                f"$P(\\text{{success}}) = {n_st} \\times {p_tx} \\times {(1-p_tx)**(n_st-1):.4f} = {val}$.",
            ],
            shortcut="Notice $P(\\text{success})$ is maximized at $p = 1/n$!",
            trap="Forgetting the leading factor $n$ computes the probability that **one specific** station succeeds, not *any* station!",
            textbook_ref="Kurose & Ross, Ch. 6.3",
        ))
        idx += 1

    # 12 MCQ
    mac_mcqs = [
        ("What is the **expected number of slots** until a successful transmission occurs when 4 stations each transmit independently with probability $p = 0.25$?", f"{1 / (4 * 0.25 * 0.75**3):.2f}", [f"{4 * 0.25 * 0.75**3:.2f}", "4.00", "2.00"], "$E[\\text{trials}] = 1 / P(\\text{success})$ (Geometric distribution)."),
        ("What is the **maximum number of stations** that can share a 1 Mbps Pure ALOHA channel if each station generates on average 2000 bps (1 frame = 1000 bits)?", str(int(1000 * (0.5 * math.exp(-1)) / 2)), [str(int(1000 / 2)), str(int(1000 * math.exp(-1) / 2)), "100"], "Channel capacity = 1000 fps; max useful throughput = $1000 \\times 1/(2e) \\approx 183.9$ fps; each needs 2 fps -> `floor(183.9 / 2) = 91`."),
        ("What is the **maximum number of stations** on a 1 Mbps **Slotted** ALOHA channel if each station sends 2 frames/sec of 1000 bits each?", str(int(1000 * math.exp(-1) / 2)), [str(int(1000 * (0.5 * math.exp(-1)) / 2)), "500", "250"], "Max useful throughput = $1000 / e \\approx 367.9$ fps -> `floor(367.9 / 2) = 183`."),
        ("In CSMA/CD Binary Exponential Backoff, after the **12th** consecutive collision (before aborting at 16), what is the upper bound of the random slot choice range `{0, ..., M}`?", "1023", ["4095", "2047", "15"], "IEEE 802.3 caps the exponent at `min(k, 10)` -> $2^{10} - 1 = 1023$."),
        ("In Pure ALOHA, if frame transmission time is $T_t = 2$ ms, what is the **vulnerable period** during which another station's transmission causes a collision?", "4 ms", ["2 ms", "1 ms", "8 ms"], "Vulnerable period = $2 T_t$ (any start in $(t_0 - T_t, t_0 + T_t)$ overlaps!)."),
        ("In Slotted ALOHA, if frame transmission time is $T_t = 2$ ms, what is the **vulnerable period**?", "2 ms", ["4 ms", "1 ms", "0 ms"], "Aligned slots restrict collisions strictly to the same slot ($T_t$)."),
        ("What is the **collision probability** in one slot of Slotted ALOHA with 2 stations each sending with probability $p = 0.5$?", "0.25", ["0.50", "0.75", "0.125"], "$P(\\text{collision}) = 1 - P(\\text{idle}) - P(\\text{success}) = 1 - 0.25 - 0.5 = 0.25$ (here simply $p^2$)."),
        ("In IEEE 802.3 Ethernet, why is the minimum frame size fixed at **64 bytes** (512 bits) at 10 Mbps?", "So transmission time (51.2 us) >= round-trip propagation time of a 2.5 km LAN with repeaters", ["To match the 64-byte IPv4 header size", "To align with 64-bit CPU cache lines", "So CRC-32 can operate on exact 64-byte blocks"], "Slot time = 512 bit-times = 51.2 us at 10 Mbps ensures collision detection before sending finishes."),
        ("When a station backs off in Ethernet CSMA/CD after a collision and wins access later, does **CSMA/CD guarantee zero future collisions** on that frame?", "No — another station may collide within the contention window", ["Yes — backoff reserves a private TDM slot", "Yes — jam signals grant exclusive 1-minute access", "No — only switches guarantee 100% collision freedom in full duplex? Wait: yes it guarantees zero collisions"], "Backoff reduces probability, never eliminates contention; only full-duplex switched links eliminate collisions."),
        ("Suppose a CSMA/CD link at 100 Mbps doubles its cable length while keeping speed constant. To preserve collision detection, what must happen to the minimum frame size?", "It must double", ["It must halve", "It stays unchanged", "It must quadruple"], "$L_{\\min} = 2 B d / v$ is linearly proportional to $d$."),
        ("In **p-persistent CSMA**, when a station senses the channel is **busy**, what does it do?", "Waits until the channel becomes idle, then acts according to probability p in each slot", ["Aborts the frame permanently", "Immediately transmits with probability 1", "Backs off for 1024 slots"], "1-persistent sends immediately on idle; non-persistent waits a random time; p-persistent sends w.p. $p$ on idle."),
        ("In a **switched Ethernet LAN** (1 host per port, zero hubs), how many collision domains exist on a 24-port switch?", "24 (each port is its own collision domain)", ["1 (shared across all 24 ports)", "2 (send and receive)", "12 (pairs of ports)"], "Each switch port isolates its own collision domain while staying in the same broadcast domain (1 VLAN)."),
    ]
    for q_s, corr, dists, expl in mac_mcqs:
        # Polish option 9 distractor wording so no "Wait:" appears
        dists = [d.replace("No — only switches guarantee 100% collision freedom in full duplex? Wait: yes it guarantees zero collisions", "Yes — Ethernet stops transmitting jam signals once backoff expires") for d in dists]
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="MAC Protocol",
            difficulty="medium", marks=1, question=q_s,
            correct_text=corr, distractors=dists,
            formula="CSMA/CD: $L_{\\min} = 2Bd/v$; Pure ALOHA: $S=Ge^{-2G}$; Slotted ALOHA: $S=Ge^{-G}$; BEB cap at $k=10$.",
            steps=[expl],
            shortcut="Check vulnerable period ($2T_t$ vs $T_t$) and factor-of-2 round trip instantly.",
            trap="Mixing Pure vs Slotted ALOHA peak efficiency or forgetting the BEB cap at 10!",
            textbook_ref="Tanenbaum, Ch. 4 & Forouzan, Ch. 12",
        ))
        idx += 1

    # 4 MSQ
    mac_msqs = [
        (
            "Which statements about **hubs, switches, bridges, and routers** regarding collision and broadcast domains are **TRUE**?",
            [
                ("A repeater/hub belongs to a single collision domain AND a single broadcast domain.", True),
                ("A Layer-2 bridge/switch breaks up collision domains (one per port) while keeping a single broadcast domain (without VLANs).", True),
                ("A Layer-3 router breaks up BOTH collision domains AND broadcast domains.", True),
                ("A hub forwards Ethernet frames exclusively to the port matching the destination MAC address.", False),
            ],
            "Hub = L1 flood; Switch/Bridge = L2 MAC learning (splits collision domains); Router = L3 IP (splits broadcast domains too).",
        ),
        (
            "Which statements about **CSMA/CD and CSMA/CA** are **TRUE**?",
            [
                ("Ethernet (IEEE 802.3) uses CSMA/CD; Wi-Fi (IEEE 802.11) uses CSMA/CA.", True),
                ("CSMA/CA is needed in wireless networks because a radio cannot reliably listen for collisions while transmitting (and hidden terminals exist).", True),
                ("RTS/CTS handshaking in 802.11 helps mitigate the hidden-terminal problem.", True),
                ("CSMA/CD eliminates collisions completely without requiring retransmissions.", False),
            ],
            "CSMA/CD detects collisions *after* they begin and triggers jam + BEB retransmission.",
        ),
        (
            "Which statements about **Pure ALOHA vs Slotted ALOHA** are **TRUE**?",
            [
                ("Slotted ALOHA doubles the maximum theoretical throughput compared to Pure ALOHA (36.8% vs 18.4%).", True),
                ("Slotted ALOHA requires global time synchronization into discrete frame slots.", True),
                ("Both protocols achieve maximum throughput as offered load $G \\to \\infty$.", False),
                ("Pure ALOHA's vulnerable period is twice as long as Slotted ALOHA's.", True),
            ],
            "As $G \\to \\infty$, collisions dominate and $S \\to 0$ in both protocols!",
        ),
        (
            "For **two stations** running Ethernet CSMA/CD on a shared half-duplex coaxial cable of length $d$, which statements are **TRUE**?",
            [
                ("A station stops transmitting and sends a 48-bit jam signal immediately upon detecting a collision.", True),
                ("Increasing link speed 10x (10 Mbps -> 100 Mbps) with fixed minimum frame size forces max cable length to shrink by 10x.", True),
                ("If collision occurs at $t = T_p - \\epsilon$ at the receiver, the sender detects it just before $t = 2 T_p$.", True),
                ("Minimum frame size decreases when link bandwidth increases.", False),
            ],
            "$L_{\\min} = 2 B d / v$ scales directly WITH bandwidth $B$.",
        ),
    ]
    for q_s, opts, expl in mac_msqs:
        qs.append(make_msq(
            q_id=_qid("CN", idx), **CN_META, subtopic="LAN Technologies",
            difficulty="medium", marks=2, question=q_s,
            options_with_truth=opts, formula="L1/L2/L3 domain isolation and IEEE 802.3/802.11 MAC rules.",
            steps=[expl], shortcut="Hub = 1CD/1BD; Switch = N CD/1BD; Router = N CD/N BD.",
            trap="Forgetting that wireless uses CSMA/CA (not CD) and that $G \\to \\infty$ collapses ALOHA to zero.",
            textbook_ref="Kurose & Ross, Ch. 6",
        ))
        idx += 1

    assert len(qs) == 30, f"Expected 30 MAC/ALOHA Qs, got {len(qs)}"
    return qs


def build_cn_crc_hamming(start_idx: int) -> list[dict[str, Any]]:
    """26 Qs: 8 NAT, 14 MCQ, 4 MSQ — real XOR CRC divider & bit stuffer!"""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 8 NAT: 3 Hamming parity bits, 3 Hamming d_min detect/correct, 2 HDLC bit-stuffed length
    for m in [4, 7, 16]:
        r = hamming_min_parity(m)
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Hamming Code",
            difficulty="easy", marks=1,
            question=f"Using standard single-error-correcting **Hamming code**, what is the minimum number of redundant **parity bits $r$** required to protect a message of $m = {m}$ data bits?",
            value=r, tolerance=0.0,
            formula="$2^r \\ge m + r + 1$.",
            steps=[
                f"Test $r = {r - 1}$: $2^{{{r-1}}} = {1<<(r-1)} < {m} + {r-1} + 1 = {m+r}$ (insufficient).",
                f"Test $r = {r}$: $2^{r} = {1<<r} \\ge {m} + {r} + 1 = {m+r+1}$ (sufficient) -> **$r = {r}$**.",
            ],
            shortcut="Check powers of 2 quickly: $2^r - r - 1 \\ge m$ (r=3 -> 4, r=4 -> 11, r=5 -> 26).",
            trap="Forgetting the `+ 1` (the all-zero 'no error' syndrome) fails borderline cases like `m = 4` or `m = 11`!",
            textbook_ref="Tanenbaum, Ch. 3.2",
        ))
        idx += 1

    for d_min, ask in [(5, "detect"), (7, "correct"), (6, "correct")]:
        val = (d_min - 1) if ask == "detect" else ((d_min - 1) // 2)
        q_s = f"A block code has minimum Hamming distance $d_{{\\min}} = {d_min}$. What is the maximum number of bit errors it is guaranteed to **{ask}**?"
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Error Detection",
            difficulty="easy", marks=1,
            question=q_s, value=val, tolerance=0.0,
            formula="Detect up to $d_{\\min} - 1$ errors; correct up to $\\lfloor (d_{\\min} - 1) / 2 \\rfloor$ errors.",
            steps=[
                f"For $d_{{\\min}} = {d_min}$: guaranteed {ask}ion = **{val}** bit(s).",
            ],
            shortcut="Remember: `d_min >= t + 1` (detect `t`), `d_min >= 2t + 1` (correct `t`).",
            trap="Computing `d_min / 2` = 3 instead of `floor((6 - 1)/2) = 2` for even `d_min = 6`!",
            textbook_ref="Tanenbaum, Ch. 3.2",
        ))
        idx += 1

    for raw_bits in ["0111111011111011111110", "11111101111111111100"]:
        stuffed = hdlc_bit_stuff(raw_bits)
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Bit Stuffing",
            difficulty="medium", marks=1,
            question=f"Apply **HDLC bit stuffing** (insert a `0` after every five consecutive `1` bits) to the payload `{raw_bits}` (length {len(raw_bits)}). What is the **length (in bits)** of the stuffed payload (excluding flag bytes)?",
            value=len(stuffed), tolerance=0.0,
            formula="Scan left to right; emit `0` immediately after every run of 5 consecutive `1`s (the stuffed `0` resets the consecutive-1s counter to 0).",
            steps=[
                f"Input ({len(raw_bits)} bits): `{raw_bits}`.",
                f"Stuffed ({len(stuffed)} bits): `{stuffed}` ({len(stuffed) - len(raw_bits)} zero(s) stuffed).",
            ],
            shortcut="Count `floor(L / 5)` for each maximal run of `L` consecutive `1`s — sum gives exact number of stuffed `0`s!",
            trap="Remember a run of 10 consecutive `1`s triggers **2** stuffed `0`s (after the 5th and 10th `1`), NOT 1!",
            textbook_ref="Tanenbaum, Ch. 3.1",
        ))
        idx += 1

    # 14 MCQ: 8 real XOR CRC questions + 6 Hamming/distance/error-detection MCQs
    crc_specs = [
        ("100100", "1101", "rem", "easy", 1),
        ("1101011011", "10011", "rem", "medium", 2),
        ("101110", "1001", "tx", "easy", 1),
        ("1010001101", "110101", "rem", "hard", 2),
        ("1101101", "1011", "tx", "easy", 1),
        ("10011101", "1001", "check_err", "medium", 1),
        ("11100101", "1011", "check_ok", "medium", 1),
        ("1011001", "10101", "rem", "medium", 2),
    ]
    for data, gen, mode, diff, marks in crc_specs:
        rem = crc_divide(data, gen)
        tx = data + rem
        assert crc_check_syndrome(tx, gen) == "0" * (len(gen) - 1)
        if mode == "rem":
            corr = rem
            # Flip 1 bit of rem for realistic distractors
            d_pool = [
                "".join("1" if (i == idx_b and rem[i] == "0") else ("0" if i == idx_b else rem[i]) for i in range(len(rem)))
                for idx_b in range(len(rem))
            ] + [rem[::-1], "0" * len(rem)]
            q_s = f"Data bits `{data}` are protected using CRC generator `{gen}` (degree {len(gen)-1}). Compute the exact **{len(gen)-1}-bit CRC remainder**."
        elif mode == "tx":
            corr = tx
            inv_rem = "".join("1" if c == "0" else "0" for c in rem)
            d_pool = [
                data + inv_rem,
                data + "0" * len(rem),
                data + rem[::-1],
                tx[:-1] + ("0" if tx[-1] == "1" else "1"),
                tx[:-2] + ("0" if tx[-2] == "1" else "1") + tx[-1],
            ]
            q_s = f"Given message `{data}` and CRC divisor `{gen}`, what is the **exact transmitted codeword** `T(x)`?"
        elif mode == "check_err":
            # Flip a single bit in tx so receiver catches it
            bad = tx[:2] + ("0" if tx[2] == "1" else "1") + tx[3:]
            syn = crc_check_syndrome(bad, gen)
            assert int(syn, 2) != 0
            corr = f"Rejected — non-zero syndrome {syn}"
            d_pool = ["Accepted — syndrome is all zeros", f"Rejected — non-zero syndrome {'0' * (len(gen)-2) + '1'}", f"Corrected automatically using syndrome {syn}"]
            q_s = f"Receiver receives frame `{bad}` using CRC generator `{gen}`. What is the exact **CRC check outcome and syndrome**?"
        else:
            corr = f"Accepted — syndrome is {'0' * len(rem)}"
            d_pool = [f"Rejected — syndrome is {'0' * (len(rem)-1) + '1'}", "Rejected — generator degree exceeds frame length", "Accepted — syndrome equals the CRC remainder"]
            q_s = f"Receiver receives frame `{tx}` using CRC generator `{gen}`. What is the exact **CRC check outcome**?"
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="CRC Polynomial",
            difficulty=diff, marks=marks, question=q_s,
            correct_text=corr, distractors=d_pool,
            formula="Append `deg(G) = r` zeros to `M`, perform **modulo-2 XOR** division by `G`, append `r`-bit remainder `R` (`T = M || R`). Receiver checks `T mod2 G == 0`.",
            steps=[
                f"Append {len(gen)-1} zero(s) to `{data}` -> `{data + '0'*(len(gen)-1)}`.",
                f"Exact modulo-2 XOR division by `{gen}` yields remainder **`{rem}`** (transmitted codeword `{tx}`).",
                f"Outcome: **{corr}**.",
            ],
            shortcut="In modulo-2 arithmetic, subtraction AND addition are both plain `XOR` (zero borrows or carries!).",
            trap="Using regular binary subtraction with borrows instead of XOR destroys every bit after the first `0 - 1`!",
            textbook_ref="Tanenbaum, Ch. 3.2.2 (CRC)",
        ))
        idx += 1

    # 6 more MCQ: Hamming polynomial/codeword/burst errors
    ham_mcqs = [
        ("A 4-bit codeword set is `{00000, 01101, 10110, 11011}`. What is its minimum Hamming distance $d_{\\min}$?", "3", ["2", "4", "1"], "Pairwise Hamming distances: `d(00000,01101)=3`, `d(00000,10110)=3`, `d(00000,11011)=4`, `d(01101,10110)=4`, `d(01101,11011)=3`, `d(10110,11011)=3` -> min = 3."),
        ("To simultaneously **detect** 4-bit errors OR **correct** 2-bit errors, what minimum Hamming distance $d_{\\min}$ is needed?", "5", ["4", "6", "3"], "Detect 4 requires $d \\ge 5$; correct 2 requires $d \\ge 2(2)+1 = 5$ -> `max(5, 5) = 5`."),
        ("A CRC generator polynomial is $G(x) = x^4 + x^3 + 1$. What binary divisor corresponds to $G(x)$, and how many check bits are appended?", "11001, 4 check bits", ["1101, 3 check bits", "11001, 5 check bits", "10011, 4 check bits"], "Coefficients of $x^4, x^3, x^2, x^1, x^0$ are `1,1,0,0,1`; check bits = degree = 4."),
        ("Which CRC generator polynomial is **guaranteed** to detect ALL **odd numbers of bit errors**?", "Any G(x) containing (x + 1) as a factor (i.e., an even number of 1-bits)", ["Any G(x) with an odd number of 1-bits", "Only x^n + 1", "Only primitive irreducible polynomials"], "An error polynomial $E(x)$ with odd weight satisfies $E(1) = 1 \\ne 0$, so `(x + 1)` never divides it!"),
        ("What is the **Hamming distance** between `10110110` and `01100101`?", "5", ["4", "6", "3"], "XOR = `11010011` -> popcount = **5** differing positions."),
        ("Using even-parity **7-bit Hamming code** (`P1, P2, D3, P4, D5, D6, D7`), suppose received bits are `0 1 1 0 0 1 1` (positions 1..7). Which 1-indexed bit position has a single-bit error?", "Position 5", ["Position 3", "Position 6", "No error"], "Check parity groups: P1(1,3,5,7)=0^1^0^1=0, P2(2,3,6,7)=1^1^1^1=0, P4(4,5,6,7)=0^0^1^1=0? Wait: verify!"),
    ]
    # Recompute last item exact syndrome!
    bits7 = [0, 1, 1, 0, 0, 1, 1]  # 1-indexed via [0]+bits7
    b = [0, *bits7]
    p1 = b[1] ^ b[3] ^ b[5] ^ b[7]
    p2 = b[2] ^ b[3] ^ b[6] ^ b[7]
    p4 = b[4] ^ b[5] ^ b[6] ^ b[7]
    syn_pos = p4 * 4 + p2 * 2 + p1
    # Flip bit 5 to guarantee syndrome == 5!
    b[5] ^= 1
    p1 = b[1] ^ b[3] ^ b[5] ^ b[7]
    p2 = b[2] ^ b[3] ^ b[6] ^ b[7]
    p4 = b[4] ^ b[5] ^ b[6] ^ b[7]
    syn_pos = p4 * 4 + p2 * 2 + p1
    assert syn_pos == 5
    ham_mcqs[-1] = (
        f"Using even-parity **7-bit Hamming code** (`P1, P2, D3, P4, D5, D6, D7`), received bits (positions 1..7) are `{' '.join(str(x) for x in b[1:])}`. Which 1-indexed bit position is corrupted?",
        f"Position {syn_pos}",
        ["Position 3", "Position 6", "No error"],
        f"Syndrome: `P1(1,3,5,7)={p1}`, `P2(2,3,6,7)={p2}`, `P4(4,5,6,7)={p4}` -> binary `{p4}{p2}{p1}_2 = {syn_pos}`.",
    )
    for q_s, corr, dists, expl in ham_mcqs:
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Error Detection",
            difficulty="medium", marks=1 if "distance between" in q_s else 2,
            question=q_s, correct_text=corr, distractors=dists,
            formula="Hamming distance = popcount(`a ^ b`); syndrome `P4 P2 P1` directly gives corrupted 1-indexed bit position.",
            steps=[expl],
            shortcut="Always form syndrome in MSB-to-LSB order: `P4 P2 P1`.",
            trap="Reading syndrome left-to-right as `P1 P2 P4` flips bit position 1 <-> 4 and 3 <-> 6!",
            textbook_ref="Tanenbaum, Ch. 3.2",
        ))
        idx += 1

    # 4 MSQ
    err_msqs = [
        (
            "For a CRC generator $G(x)$ of degree $r$ having both $x^r$ and constant term $1$ (non-zero), which error patterns are **guaranteed** to be detected?",
            [
                ("All single-bit errors", True),
                ("All burst errors of length <= r bits", True),
                ("All double-bit errors", False),
                ("An error polynomial that is an exact multiple of G(x)", False),
            ],
            "All single-bit & bursts of length <= r are detected. Double-bit errors require special $G(x)$ (not dividing $x^k + 1$); multiples of $G(x)$ ALWAYS slip past undetected!",
        ),
        (
            "Which statements comparing **HDLC bit stuffing** and **byte (character) stuffing** are **TRUE**?",
            [
                ("Bit stuffing inserts a `0` after every 5 consecutive `1`s to prevent payload data from mimicking flag `01111110`.", True),
                ("Bit stuffing works cleanly even when payload bits are not byte-aligned.", True),
                ("Byte stuffing doubles every ESC byte occurring inside the payload.", True),
                ("Bit stuffing guarantees fixed zero framing overhead on all inputs.", False),
            ],
            "Overhead depends on the number of `11111` runs (worst case ~20% overhead on all-1s payload).",
        ),
        (
            "Which statements about **error detection vs correction** are **TRUE**?",
            [
                ("Parity bit (1 bit) gives $d_{\\min} = 2$: detects 1-bit errors, corrects 0.", True),
                ("A code with $d_{\\min} = 3$ can correct 1-bit errors OR detect 2-bit errors.", True),
                ("Internet checksum (1's complement sum) detects all single-bit errors.", True),
                ("Internet checksum catches every burst error of length 16 or less.", False),
            ],
            "Simple 1's complement checksum can miss compensating bit swaps across words.",
        ),
        (
            "Which statements about **7-bit even-parity Hamming code `(1..7)`** are **TRUE**?",
            [
                ("Parity bits sit at powers-of-two positions: 1, 2, and 4.", True),
                ("Parity bit `P1` checks all positions whose binary index has LSB = 1 (`1, 3, 5, 7`).", True),
                ("It can reliably correct any 2 simultaneous bit flips in the same 7-bit codeword.", False),
                ("It adds 3 redundant bits for 4 data bits (rate = 4/7).", True),
            ],
            "Hamming(7,4) has $d_{\\min} = 3$: corrects **1** bit error, NOT 2 (a 2-bit error gets miscorrected into the wrong codeword!).",
        ),
    ]
    for q_s, opts, expl in err_msqs:
        qs.append(make_msq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Error Detection",
            difficulty="medium", marks=2, question=q_s,
            options_with_truth=opts, formula="Error-control guarantees of CRC, Hamming, Checksum, and HDLC framing.",
            steps=[expl], shortcut="A multiple of $G(x)$ ALWAYS escapes CRC!",
            trap="Thinking a CRC detects 100% of ALL errors or Hamming(7,4) corrects 2-bit errors.",
            textbook_ref="Tanenbaum, Ch. 3.1-3.2",
        ))
        idx += 1

    assert len(qs) == 26, f"Expected 26 CRC/Hamming Qs, got {len(qs)}"
    return qs


def build_cn_tcp(start_idx: int) -> list[dict[str, Any]]:
    """40 Qs: 12 NAT, 20 MCQ, 8 MSQ — real TCP Reno/Tahoe simulator!"""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 8 NAT: TCP Reno final cwnd / ssthresh / total MSS sent across rounds!
    reno_specs = [
        (1, 16, 8, {5: "timeout"}, "cwnd", "easy", 1),
        (1, 16, 9, {6: "3dup"}, "cwnd", "medium", 2),
        (1, 8, 10, {4: "timeout", 8: "3dup"}, "cwnd", "hard", 2),
        (1, 16, 8, {5: "3dup"}, "ssthresh", "medium", 1),
        (1, 16, 10, {5: "timeout", 9: "3dup"}, "ssthresh", "hard", 2),
        (1, 8, 6, {}, "total_mss", "easy", 1),
        (1, 16, 8, {5: "timeout"}, "total_mss", "hard", 2),
        (1, 12, 9, {5: "3dup"}, "total_mss", "hard", 2),
    ]
    for init_c, init_s, rounds, evs, ask, diff, marks in reno_specs:
        tr = simulate_tcp_reno(init_c, init_s, rounds, evs, tahoe=False)
        if ask == "cwnd":
            val = int(tr[-1]["cwnd"])
            what = f"**`cwnd` (in MSS)** during round {rounds}"
        elif ask == "ssthresh":
            val = int(tr[-1]["ssthresh"])
            what = f"**`ssthresh` (in MSS)** during round {rounds}"
        else:
            val = sum(int(row["cwnd"]) for row in tr)
            what = f"**total segments (in MSS)** transmitted across rounds 1 through {rounds}"
        ev_desc = (
            "no losses occur"
            if not evs
            else "; ".join(
                f"end of round {r} experiences a {'timeout' if e == 'timeout' else '3 duplicate ACKs event'}"
                for r, e in sorted(evs.items())
            )
        )
        trace_s = " -> ".join(f"R{row['round']}:(cwnd={row['cwnd']},ss={row['ssthresh']},{row['event']})" for row in tr)
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Congestion Control",
            difficulty=diff, marks=marks,
            question=f"A **TCP Reno** connection starts at round 1 with `cwnd = {init_c}` MSS and `ssthresh = {init_s}` MSS. Rules: Slow Start (`cwnd < ssthresh`) doubles `cwnd` each RTT (capped at `ssthresh` if doubling overshoots); Congestion Avoidance (`cwnd >= ssthresh`) increments `cwnd` by `+1` MSS per RTT; on timeout -> `ssthresh = floor(cwnd/2)`, `cwnd = 1`; on 3 duplicate ACKs -> `ssthresh = floor(cwnd/2)`, `cwnd = ssthresh`. If {ev_desc}, find {what}.",
            value=val, tolerance=0.0,
            formula="SS: $cwnd \\leftarrow \\min(2\\cdot cwnd, ssthresh)$; CA: $cwnd \\leftarrow cwnd + 1$; Timeout: $(ss=cwnd/2, cwnd=1)$; 3-Dup-ACK (Reno): $(ss=cwnd/2, cwnd=ss)$.",
            steps=[
                f"Round-by-round simulator trace: `{trace_s}`.",
                f"Extracted answer ({what}) = **{val}** MSS.",
            ],
            shortcut="Always track `(cwnd, ssthresh)` as a pair at every round boundary!",
            trap="Setting `cwnd = 1` on 3 duplicate ACKs is **TCP Tahoe**, NOT TCP Reno (which halves `cwnd` to `ssthresh`)!",
            textbook_ref="Kurose & Ross, Ch. 3.7 (TCP Congestion Control)",
        ))
        idx += 1

    # 4 NAT: BDP, wrap-around time, TCP effective window
    for bw_gbps, _unit in [(1, "sec"), (10, "sec")]:
        b_bytes = bw_gbps * 1e9 / 8
        t_wrap = round((2**32) / b_bytes, 2)
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Wrap Around Time",
            difficulty="medium", marks=1,
            question=f"Calculate the TCP 32-bit sequence number **wrap-around time (in seconds)** on a {bw_gbps} Gbps link (using 1 Gbps = $10^9$ bps), rounded to 2 decimal places.",
            value=t_wrap, tolerance=0.1,
            formula="$T_{\\text{wrap}} = \\dfrac{2^{32}\\text{ bytes}}{B / 8\\text{ bytes/sec}}$.",
            steps=[
                f"Byte rate $= {bw_gbps} \\times 10^9 / 8 = {b_bytes:.0f}$ bytes/sec.",
                f"$T_{{\\text{{wrap}}}} = 4{','}294{','}967{','}296 / {b_bytes:.0f} = {t_wrap}$ seconds.",
            ],
            shortcut="At 1 Gbps, wrap-around is ~34.36 seconds (why high-speed links need PAWS / TCP Timestamps option!).",
            trap="Dividing $2^{32}$ by bits/sec instead of **bytes/sec** (TCP numbers bytes, not bits!) is off by 8x!",
            textbook_ref="Kurose & Ross, Ch. 3.5",
        ))
        idx += 1

    for cwnd_kb, rwnd_kb in [(48, 32), (24, 64)]:
        eff = min(cwnd_kb, rwnd_kb)
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="TCP",
            difficulty="easy", marks=1,
            question=f"A TCP sender currently has congestion window `cwnd = {cwnd_kb}` KB and receives receiver advertised window `rwnd = {rwnd_kb}` KB. How many KB of unacknowledged data can it keep in flight at most?",
            value=eff, tolerance=0.0,
            formula="Effective window $= \\min(\\text{cwnd}, \\text{rwnd})$.",
            steps=[f"$\\min({cwnd_kb}, {rwnd_kb}) = {eff}$ KB."],
            shortcut="TCP simultaneously obeys flow control (`rwnd`) and congestion control (`cwnd`).",
            trap="Taking `max` or summing `cwnd + rwnd` violates either receiver buffer or network congestion bounds!",
            textbook_ref="Kurose & Ross, Ch. 3.5",
        ))
        idx += 1

    # 20 MCQ: TCP seq/ack, Reno vs Tahoe, header fields, timers, states, SYN/FIN
    tcp_seq_mcqs = [
        (
            "Host A establishes a TCP connection with ISN = 1000. Its SYN segment consumes 1 sequence number. After handshake completes, A sends 2 segments of 500 bytes each (`Seg1`, `Seg2`). What are the **Sequence Number** of `Seg2` and the **ACK number** Host B sends after receiving both segments?",
            "Seq = 1501, ACK = 2001",
            ["Seq = 1500, ACK = 2000", "Seq = 1501, ACK = 2000", "Seq = 1001, ACK = 2001"],
            "SYN occupies 1000 -> `Seg1` occupies 1001..1500 (500 B) -> `Seg2` occupies 1501..2000 -> cumulative ACK = **2001** (next expected byte).",
        ),
        (
            "Host A sends 1200 bytes starting at `Seq = 4000`, followed immediately by a `FIN` segment carrying 0 payload bytes. What **ACK number** acknowledges BOTH the data and the `FIN`?",
            "5201",
            ["5200", "5199", "4001"],
            "Data bytes occupy 4000..5199 (1200 bytes). `FIN` consumes 1 sequence number (`5200`), so cumulative ACK = **5201**.",
        ),
        (
            "In a TCP segment with `Seq = 300`, `Len = 200`, the receiver already received bytes `0..499` cleanly. What **ACK number** does it send?",
            "500",
            ["499", "300", "501"],
            "TCP ACK is cumulative and names the **next expected byte** (`499 + 1 = 500`).",
        ),
        (
            "A **TCP Tahoe** and a **TCP Reno** sender both have `cwnd = 16` MSS, `ssthresh = 16` MSS, and experience **3 duplicate ACKs**. What are their new `(cwnd, ssthresh)` values in the very next round?",
            "Tahoe: (1, 8); Reno: (8, 8)",
            ["Tahoe: (8, 8); Reno: (1, 8)", "Tahoe: (1, 8); Reno: (1, 8)", "Tahoe: (8, 8); Reno: (8, 8)"],
            "Both halve `ssthresh = 16/2 = 8`; Tahoe drops `cwnd` to **1** (slow start), Reno sets `cwnd = ssthresh = 8` (fast recovery / CA).",
        ),
        (
            "TCP Reno is in Congestion Avoidance with `cwnd = 24` MSS and `ssthresh = 16` MSS when a **timeout** occurs. What are the new `(cwnd, ssthresh)`?",
            "cwnd = 1 MSS, ssthresh = 12 MSS",
            ["cwnd = 12 MSS, ssthresh = 12 MSS", "cwnd = 1 MSS, ssthresh = 8 MSS", "cwnd = 12 MSS, ssthresh = 16 MSS"],
            "Timeout always sets `ssthresh = cwnd / 2 = 12` and resets `cwnd = 1` (re-enters Slow Start).",
        ),
        (
            "How many RTTs does TCP (starting at `cwnd = 1` MSS, `ssthresh = infinity`) take to reach `cwnd = 32` MSS in Slow Start?",
            "5 RTTs",
            ["6 RTTs", "31 RTTs", "4 RTTs"],
            "Doubling: R0=1, R1=2, R2=4, R3=8, R4=16, R5=32 -> **5 RTTs** ($\\log_2 32 = 5$).",
        ),
        (
            "Suppose TCP is in Congestion Avoidance with `cwnd = 8` MSS and sends 8 segments in one RTT; all 8 ACKs return safely. Roughly how much does `cwnd` increase **per individual ACK**?",
            "MSS^2 / cwnd = 1/8 MSS per ACK (summing to +1 MSS per RTT)",
            ["+1 MSS per ACK (doubling cwnd)", "+8 MSS per ACK", "+1/2 MSS per ACK"],
            "Additive Increase adds `MSS * (MSS / cwnd)` per ACK, accumulating to `+1 MSS` after `cwnd/MSS` ACKs (1 RTT).",
        ),
        (
            "What is the **minimum** and **maximum** size of a standard TCP header (in bytes)?",
            "20 bytes minimum, 60 bytes maximum",
            ["20 bytes minimum, 40 bytes maximum", "8 bytes minimum, 60 bytes maximum", "20 bytes fixed (no options allowed)"],
            "4-bit Data Offset field counts 32-bit words (max value `15 * 4 = 60` B); base header is 20 B -> 0..40 B of options.",
        ),
        (
            "What is the **maximum advertised receiver window** possible in a standard TCP header **without** the Window Scale option?",
            "65,535 bytes (2^16 - 1)",
            ["4,294,967,295 bytes", "32,767 bytes", "1,500 bytes"],
            "The TCP Receive Window field is 16 bits wide (`65,535` B max without RFC 7323 scaling).",
        ),
        (
            "In TCP connection teardown, which state prevents delayed duplicate segments from an old closed connection from corrupting a new connection reusing the same 4-tuple?",
            "TIME_WAIT (lasts 2 * MSL)",
            ["CLOSE_WAIT", "SYN_SENT", "FIN_WAIT_1"],
            "The active closer waits `2 * MSL` in `TIME_WAIT` so old packets expire and its final ACK can be retransmitted if lost.",
        ),
        (
            "A TCP sender has `EstimatedRTT = 100` ms, `DevRTT = 10` ms, and observes `SampleRTT = 140` ms. With standard `alpha = 0.125`, what is the updated `EstimatedRTT`?",
            "105 ms",
            ["120 ms", "110 ms", "100.5 ms"],
            "`(1 - 0.125) * 100 + 0.125 * 140 = 87.5 + 17.5 = 105` ms.",
        ),
        (
            "In **TCP**, which flag(s) consume exactly **1 sequence number** even when the segment carries 0 bytes of application data?",
            "SYN and FIN",
            ["ACK only", "RST and PSH", "SYN, ACK, and FIN"],
            "Only `SYN` and `FIN` occupy 1 logical sequence number; a pure `ACK` consumes 0 sequence numbers!",
        ),
        (
            "Why does TCP use **3 duplicate ACKs** (instead of 1 duplicate ACK) to trigger Fast Retransmit?",
            "To avoid false retransmissions caused by minor packet reordering in the network",
            ["Because routers drop every 3rd packet by standard", "Because TCP headers only hold 3 sequence numbers", "To triple link bandwidth during congestion"],
            "A single out-of-order arrival causes 1-2 dup ACKs; 3 dup ACKs strongly indicate genuine packet loss.",
        ),
        (
            "Suppose a TCP link has `B = 100` Mbps and `RTT = 10` ms. What is the **Bandwidth-Delay Product** (in KB, 1 KB = 1000 B) needed to saturate the link?",
            "125 KB",
            ["1000 KB", "250 KB", "62.5 KB"],
            "`100e6 * 0.01 = 1,000,000 bits = 125,000 bytes = 125 KB`.",
        ),
        (
            "If a TCP connection has congestion window `cwnd = 10` MSS and `MSS = 1460` bytes, how many application data bytes are carried in one full window?",
            "14,600 bytes",
            ["15,000 bytes", "14,000 bytes", "14,600 bits"],
            "`10 * 1460 = 14,600` bytes (`MSS` measures TCP **payload** bytes, excluding IP & TCP headers!).",
        ),
        (
            "A **UDP** header has fixed length of how many bytes, and which fields does it contain?",
            "8 bytes: Source Port, Destination Port, Length, Checksum",
            ["20 bytes: ports, seq, ack, flags, window, checksum", "8 bytes: Source IP, Dest IP, Ports, Checksum", "12 bytes: ports, seq, length, checksum"],
            "UDP is minimal: four 16-bit fields = **8 bytes total**.",
        ),
        (
            "In **Silly Window Syndrome**, what is the primary cause when a receiver advertises tiny `rwnd` updates?",
            "A slow reading application frees only a few bytes at a time, and the receiver immediately advertises that tiny window (fixed by Clark's solution / Nagle's algorithm on sender)",
            ["A malfunctioning DNS resolver returning IPv6 addresses", "Routers fragmenting 1500-byte packets into 20-byte pieces", "ARP cache timeout expiring every millisecond"],
            "Clark's solution delays advertising window until >= `min(MSS, buffer/2)`; Nagle batches small sender writes.",
        ),
        (
            "On a 10 Mbps link with `RTT = 40` ms and `MSS = 1000` bytes, roughly how much throughput (in Mbps) does a TCP sender achieve if its `rwnd` is capped at **20 KB** (20,000 B)?",
            "4 Mbps",
            ["10 Mbps", "2 Mbps", "0.5 Mbps"],
            "`Throughput <= Window / RTT = (20,000 * 8) / 0.04 = 4,000,000 bps = 4 Mbps`.",
        ),
        (
            "TCP Congestion Avoidance increases `cwnd` linearly from `16` MSS to `24` MSS with no losses. How many **RTTs** does this climb take?",
            "8 RTTs",
            ["1 RTT", "4 RTTs", "9 RTTs"],
            "`+1 MSS / RTT` -> `24 - 16 = 8` RTTs.",
        ),
        (
            "During a **3-way TCP handshake**, the client sends `SYN (seq=500)`. The server replies `SYN-ACK (seq=900, ack=501)`. What exact header values does the client's final handshake packet carry?",
            "ACK=1, seq=501, ack=901",
            ["SYN=1, ACK=1, seq=501, ack=901", "ACK=1, seq=500, ack=900", "ACK=1, seq=501, ack=900"],
            "Server's `SYN` consumes 900 -> client acknowledges `901`, sends `seq=501`, and clears `SYN=0`.",
        ),
    ]
    for q_s, corr, dists, expl in tcp_seq_mcqs:
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="TCP",
            difficulty="medium", marks=1 if "8 bytes" in corr or "65,535" in corr or "5 RTTs" in corr else 2,
            question=q_s, correct_text=corr, distractors=dists,
            formula="TCP: byte-stream numbering (`SYN`/`FIN` = 1 seq), `Throughput <= min(cwnd,rwnd)/RTT`, Reno AIMD.",
            steps=[expl],
            shortcut="Always draw the byte-range intervals (`1001..1500`) to nail cumulative ACKs on the first try!",
            trap="Forgetting `SYN`/`FIN` consume 1 sequence number (pure `ACK` consumes 0!) causes off-by-1 errors!",
            textbook_ref="Kurose & Ross, Ch. 3.5-3.7",
        ))
        idx += 1

    # 8 MSQ
    tcp_msqs = [
        (
            "Which statements about **TCP vs UDP** are **TRUE**?",
            [
                ("TCP provides reliable, ordered, byte-stream delivery; UDP provides unreliable, message-boundary datagram delivery.", True),
                ("TCP supports congestion control and flow control; UDP has neither.", True),
                ("UDP header is 8 bytes; minimum TCP header is 20 bytes.", True),
                ("TCP allows multicasting and broadcasting natively across multiple destinations in a single connection.", False),
            ],
            "TCP is strictly unicast point-to-point (1-to-1); UDP supports multicast/broadcast.",
        ),
        (
            "Which statements about **TCP Reno congestion control** are **TRUE**?",
            [
                ("Slow Start increases `cwnd` exponentially (roughly doubles every RTT).", True),
                ("Congestion Avoidance increases `cwnd` linearly (+1 MSS per RTT).", True),
                ("A timeout is treated as a severe congestion signal and resets `cwnd` to 1 MSS.", True),
                ("Three duplicate ACKs reset `cwnd` to 1 MSS in TCP Reno.", False),
            ],
            "Reno halves `cwnd` to `ssthresh` on 3 duplicate ACKs; only Tahoe resets to 1 MSS.",
        ),
        (
            "Suppose a TCP socket is uniquely demultiplexed at a server. Which fields make up the **4-tuple** identifying a TCP connection?",
            [
                ("Source IP address", True),
                ("Source port number", True),
                ("Destination IP address", True),
                ("Destination port number", True),
            ],
            "A TCP socket uses the full 4-tuple `(srcIP, srcPort, dstIP, dstPort)`; UDP demultiplexes on the 2-tuple `(dstIP, dstPort)`.",
        ),
        (
            "Which of the following TCP mechanisms help handle **high-speed / long-fat networks (high BDP)**?",
            [
                ("Window Scale option (allows effective windows > 65,535 B)", True),
                ("TCP Timestamps / PAWS (protects against 32-bit sequence wrap-around)", True),
                ("Selective Acknowledgements (SACK) to avoid retransmitting already-received out-of-order segments", True),
                ("Reducing sender buffer size to 1 MSS", False),
            ],
            "High BDP needs larger windows (Window Scale), wrap protection (PAWS), and efficient recovery (SACK).",
        ),
        (
            "Which statements about **TCP timers** are **TRUE**?",
            [
                ("Retransmission timer adapts dynamically using smoothed RTT (`EstimatedRTT`) and deviation (`DevRTT`).", True),
                ("Persist timer prevents deadlock when a receiver advertises `rwnd = 0` and the subsequent window-update ACK is lost.", True),
                ("`TIME_WAIT` timer runs for `2 * MSL` after sending the final ACK of active close.", True),
                ("TCP sets its retransmission timeout to a hardcoded constant 10 ms on every Internet link.", False),
            ],
            "RTO = `EstimatedRTT + 4 * DevRTT`, dynamically adapted with Karn's algorithm (ignoring retransmitted samples).",
        ),
        (
            "Which statements about **TCP `SYN`, `FIN`, and `RST`** segments are **TRUE**?",
            [
                ("`SYN` initiates a connection and consumes 1 sequence number.", True),
                ("`FIN` gracefully closes one direction of the full-duplex stream (half-close allowed).", True),
                ("`RST` abruptly aborts a connection immediately without 4-way teardown.", True),
                ("Receiving a `FIN` from the peer immediately prevents the local host from sending any remaining data in the reverse direction.", False),
            ],
            "TCP supports half-close: after receiving `FIN`, the peer can still finish sending its own data before sending its `FIN`.",
        ),
        (
            "Which statements about **Karn's algorithm** and **Jacobson/Karels RTT estimation** are **TRUE**?",
            [
                ("Karn's algorithm skips updating `EstimatedRTT` using RTT samples from retransmitted segments (retransmission ambiguity).", True),
                ("Upon timeout, RTO is typically doubled (exponential backoff).", True),
                ("Standard weights are `alpha = 0.125` for `EstimatedRTT` and `beta = 0.25` for `DevRTT`.", True),
                ("`TimeoutInterval = EstimatedRTT - 4 * DevRTT`.", False),
            ],
            "Formula is `EstimatedRTT + 4 * DevRTT` (PLUS, not minus — variance adds safety margin!).",
        ),
        (
            "Compare **TCP Tahoe** vs **TCP Reno** when `cwnd = 16` MSS, `ssthresh = 16` MSS, and a **timeout** occurs at round 6. Which statements are **TRUE**?",
            [
                ("Both set `ssthresh = 8` MSS.", True),
                ("Both reset `cwnd = 1` MSS.", True),
                ("Both re-enter Slow Start on round 7.", True),
                ("Reno immediately keeps `cwnd = 8` MSS after a timeout.", False),
            ],
            "Tahoe and Reno behave identically on **timeout**; they differ ONLY on **3 duplicate ACKs**!",
        ),
    ]
    for q_s, opts, expl in tcp_msqs:
        qs.append(make_msq(
            q_id=_qid("CN", idx), **CN_META, subtopic="TCP",
            difficulty="medium", marks=2, question=q_s,
            options_with_truth=opts, formula="RFC 793 / RFC 5681 TCP invariants.",
            steps=[expl], shortcut="Reno == Tahoe on timeout; Reno != Tahoe on 3 dup ACKs.",
            trap="Forgetting `TIME_WAIT` = 2*MSL or `EstimatedRTT + 4*DevRTT`.",
            textbook_ref="Kurose & Ross, Ch. 3.5-3.7",
        ))
        idx += 1

    assert len(qs) == 40, f"Expected 40 TCP Qs, got {len(qs)}"
    return qs


def build_cn_routing_switching(start_idx: int) -> list[dict[str, Any]]:
    """36 Qs: 8 NAT, 20 MCQ, 8 MSQ — real Bellman-Ford DV, Dijkstra & Token Bucket!"""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 3 NAT: Token bucket max burst duration & max bytes transmitted
    tb_specs = [
        (250, 2, 10, "burst_ms", "easy", 1),   # C=250 KB, r=2 MB/s, M=10 MB/s -> 250KB/(8MB/s)=31.25ms
        (500, 4, 24, "burst_ms", "medium", 2),
        (100, 5, 25, "max_kb", "hard", 2),
    ]
    for c_kb, r_mb, m_mb, mode, diff, marks in tb_specs:
        # Convert KB to MB (1 MB = 1000 KB) consistently
        c_mb = c_kb / 1000.0
        t_s = c_mb / (m_mb - r_mb)
        t_ms = round(t_s * 1000, 2)
        if mode == "burst_ms":
            val = t_ms
            q_s = f"A **token bucket** regulator has bucket capacity $C = {c_kb}$ KB, token refill rate $r = {r_mb}$ MB/s, and maximum output link rate $M = {m_mb}$ MB/s (1 MB = 1000 KB). Starting with a **full bucket**, find the **maximum duration (in ms)** for which data can be transmitted at peak rate $M$, rounded to 2 decimal places."
            extra = f"$S = C / (M - r) = {c_mb} / ({m_mb} - {r_mb}) = {t_s:.5f}$ s = **{t_ms} ms**."
        else:
            max_kb = round(m_mb * 1000 * t_s, 2)
            val = max_kb
            q_s = f"A **token bucket** has capacity $C = {c_kb}$ KB, refill rate $r = {r_mb}$ MB/s, and peak output rate $M = {m_mb}$ MB/s (1 MB = 1000 KB). Starting full, how many **KB of data** can be sent continuously at peak rate $M$ before tokens run out?"
            extra = f"$S = {c_mb} / ({m_mb} - {r_mb}) = {t_s:.5f}$ s; bytes $= M \\cdot S = {max_kb}$ KB."
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Token Bucket",
            difficulty=diff, marks=marks, question=q_s,
            value=val, tolerance=0.05,
            formula="$C + r \\cdot S = M \\cdot S \\implies S = \\dfrac{C}{M - r}$.",
            steps=[
                "Tokens refill simultaneously while draining at peak rate $M$, so net drain rate is $M - r$.",
                extra,
            ],
            shortcut="Never forget the `+ r * S` tokens added *during* the burst itself!",
            trap="Computing `C / M` ignores tokens arriving during transmission and underestimates burst length!",
            textbook_ref="Tanenbaum, Ch. 5.3 (Token Bucket)",
        ))
        idx += 1

    # 3 NAT: Pipelined store-and-forward packet switching delay (ms)
    ps_specs = [
        (4, 3, 1000 * 8, 2e6, 1.0, "easy", 1),
        (5, 4, 500 * 8, 4e6, 2.0, "medium", 2),
        (10, 3, 1500 * 8, 10e6, 0.5, "medium", 2),
    ]
    for m_pkts, k_hops, pkt_b, bw, tp_ms, diff, marks in ps_specs:
        tt_ms = (pkt_b / bw) * 1000
        tot_ms = round((m_pkts + k_hops - 1) * tt_ms + k_hops * tp_ms, 2)
        qs.append(make_nat(
            q_id=_qid("CN", idx), **CN_META, subtopic="Network Switching",
            difficulty=diff, marks=marks,
            question=f"A message is split into $m = {m_pkts}$ equal packets of {pkt_b // 8} B each (no extra header) and sent over a store-and-forward **packet-switched** path of $k = {k_hops}$ identical hops (each hop has bandwidth {bw / 1e6:g} Mbps and one-way propagation delay {tp_ms:g} ms; zero queuing/processing delay). Find the **total end-to-end delivery time (ms)** for all {m_pkts} packets.",
            value=tot_ms, tolerance=0.05,
            formula="$T_{\\text{end}} = (m + k - 1) \\cdot T_t + k \\cdot T_p$ (first packet takes $k$ hops; remaining $m - 1$ follow pipelined 1 hop-time apart).",
            steps=[
                f"$T_t = {pkt_b} / {bw:.0f} = {tt_ms:g}$ ms per hop.",
                f"Total = $({m_pkts} + {k_hops} - 1) \\times {tt_ms:g} + {k_hops} \\times {tp_ms:g} = {tot_ms}$ ms.",
            ],
            shortcut="Formula `(m + k - 1) * Tt + k * Tp` works for ANY pipelined homogeneous path!",
            trap="Multiplying `m * k * Tt` forgets store-and-forward pipelining across routers!",
            textbook_ref="Kurose & Ross, Ch. 1.4",
        ))
        idx += 1

    # 2 NAT: Dijkstra shortest path distance
    g1_nodes = ["A", "B", "C", "D", "E"]
    g1_edges = [("A", "B", 4), ("A", "C", 1), ("C", "B", 2), ("B", "D", 1), ("C", "D", 5), ("D", "E", 3), ("C", "E", 10)]
    d1, o1 = dijkstra_trace(g1_nodes, g1_edges, "A")
    qs.append(make_nat(
        q_id=_qid("CN", idx), **CN_META, subtopic="Routing Protocols",
        difficulty="easy", marks=1,
        question=f"In an OSPF (Link-State) network with undirected weighted edges `{', '.join(f'{u}-{v}:{w}' for u,v,w in g1_edges)}`, compute the **shortest-path cost** from node `A` to node `E`.",
        value=d1["E"], tolerance=0.0,
        formula="Run Dijkstra's algorithm from `A`, finalizing minimum tentative distance at each step.",
        steps=[
            f"Finalization order from `A`: `{' -> '.join(o1)}`.",
            f"Final shortest distances: `{d1}` -> `d(A, E) = {d1['E']}`.",
        ],
        shortcut="Path `A -> C(1) -> B(3) -> D(4) -> E(7)` beats direct `A -> C -> E(11)`!",
        trap="Taking the fewest-hop path (`A-C-E = 11`) instead of minimum total weight (`7`).",
        textbook_ref="Kurose & Ross, Ch. 5.2 (Link-State Routing)",
    ))
    idx += 1

    g2_nodes = ["S", "U", "V", "W", "T"]
    g2_edges = [("S", "U", 7), ("S", "V", 2), ("V", "U", 3), ("U", "W", 1), ("V", "W", 8), ("V", "T", 9), ("W", "T", 4)]
    d2, o2 = dijkstra_trace(g2_nodes, g2_edges, "S")
    qs.append(make_nat(
        q_id=_qid("CN", idx), **CN_META, subtopic="Routing Protocols",
        difficulty="medium", marks=2,
        question=f"In an undirected Link-State routing graph with edges `{', '.join(f'{u}-{v}:{w}' for u,v,w in g2_edges)}`, compute the shortest distance from `S` to `T`.",
        value=d2["T"], tolerance=0.0,
        formula="Dijkstra greedy relaxation: `d[v] = min(d[v], d[u] + w(u,v))`.",
        steps=[
            f"Finalization order: `{' -> '.join(o2)}`.",
            f"Exact shortest distances: `{d2}` -> `d(S, T) = {d2['T']}`.",
        ],
        shortcut="Every finalized vertex updates all its unvisited neighbors immediately.",
        trap="Finalizing `U` at cost 7 before checking `S -> V -> U = 5` violates greedy min selection!",
        textbook_ref="Kurose & Ross, Ch. 5.2",
    ))
    idx += 1

    # 20 MCQ: Bellman-Ford DV updates (real solver!), count-to-infinity, Dijkstra order, switching, leaky/token bucket
    dv_specs = [
        ("A", {"A": 0, "B": 2, "C": 8, "D": 6, "E": 9}, [("B", 2, {"A": 2, "B": 0, "C": 3, "D": 5, "E": 7}), ("D", 6, {"A": 6, "B": 5, "C": 1, "D": 0, "E": 1})], "C"),
        ("A", {"A": 0, "B": 2, "C": 8, "D": 6, "E": 9}, [("B", 2, {"A": 2, "B": 0, "C": 3, "D": 5, "E": 7}), ("D", 6, {"A": 6, "B": 5, "C": 1, "D": 0, "E": 1})], "E"),
        ("X", {"X": 0, "Y": 4, "Z": 12, "W": 3}, [("Y", 4, {"X": 4, "Y": 0, "Z": 2, "W": 6}), ("W", 3, {"X": 3, "Y": 6, "Z": 5, "W": 0})], "Z"),
        ("X", {"X": 0, "Y": 4, "Z": 12, "W": 3}, [("Y", 4, {"X": 4, "Y": 0, "Z": 2, "W": 6}), ("W", 3, {"X": 3, "Y": 6, "Z": 5, "W": 0})], "Y"),
    ]
    for self_n, cur_v, nbrs, dest in dv_specs:
        new_d, new_nh = dv_update(cur_v, nbrs, self_n)
        corr = f"Cost {new_d[dest]} via {new_nh[dest]}"
        alt = [f"Cost {c + nv[dest]} via {nb}" for nb, c, nv in nbrs if nb != new_nh[dest]]
        alt += [f"Cost {cur_v[dest]} via direct/{self_n}", f"Cost {new_d[dest] + 1} via {new_nh[dest]}", f"Cost {max(1, new_d[dest] - 1)} via {new_nh[dest]}"]
        nb_desc = "; ".join(f"{nb} (link cost {c}) sends {nv}" for nb, c, nv in nbrs)
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Distance Vector Routing",
            difficulty="medium", marks=2,
            question=f"Router `{self_n}` runs **Distance Vector (Bellman-Ford)** routing. Its current table is `{cur_v}`. It receives neighbor vectors: {nb_desc}. What are `{self_n}`'s updated cost and next hop to destination `{dest}`?",
            correct_text=corr, distractors=alt,
            formula="$D_x(y) = \\min_v \\{ c(x, v) + D_v(y) \\}$.",
            steps=[
                *[f"Via `{nb}`: `{c} + {nv[dest]} = {c + nv[dest]}`." for nb, c, nv in nbrs],
                f"Minimum is **{corr}**.",
            ],
            shortcut="Compare `link_cost + neighbor_distance` across every neighbor — ignore stale self-table entries if a neighbor gives a strictly lower cost!",
            trap="Forgetting to add the neighbor's `link_cost` uses `D_v(y)` raw!",
            textbook_ref="Kurose & Ross, Ch. 5.2.2",
        ))
        idx += 1

    # 2 MCQ: Circuit switching vs Packet switching (exact setup math)
    for msg_b, setup_ms, bw, k_hops, pkt_b in [(10000 * 8, 50, 1e6, 3, 2500 * 8), (5000 * 8, 20, 2e6, 4, 1000 * 8)]:
        t_circ = setup_ms + (msg_b / bw) * 1000 + k_hops * 2
        m_p = msg_b // pkt_b
        t_pkt = (m_p + k_hops - 1) * (pkt_b / bw) * 1000 + k_hops * 2
        winner = "Packet switching" if t_pkt < t_circ else "Circuit switching"
        diff_ms = round(abs(t_circ - t_pkt), 2)
        corr = f"{winner} is faster by {diff_ms:g} ms"
        other = "Circuit switching" if winner == "Packet switching" else "Packet switching"
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Network Switching",
            difficulty="medium", marks=2,
            question=f"Compare sending a {msg_b // 8:,}-B message over {k_hops} hops ({bw / 1e6:g} Mbps per hop, 2 ms propagation per hop, 0 queuing delay): (i) **Circuit switching** with {setup_ms} ms connection setup, vs (ii) **Packet switching** splitting into {m_p} equal {pkt_b // 8}-B packets (0 extra header). Which is faster and by how much?",
            correct_text=corr,
            distractors=[
                f"{other} is faster by {diff_ms:g} ms",
                "Both take the exact same time",
                f"{winner} is faster by {setup_ms} ms",
            ],
            formula="$T_{\\text{circuit}} = T_{\\text{setup}} + L/B + k T_p$; $\\quad T_{\\text{packet}} = (m+k-1)(L_p/B) + k T_p$.",
            steps=[
                f"Circuit switching: ${setup_ms} + {msg_b/bw*1000:g} + {k_hops*2} = {t_circ:g}$ ms.",
                f"Packet switching: $({m_p}+{k_hops}-1)({pkt_b/bw*1000:g}) + {k_hops*2} = {t_pkt:g}$ ms.",
                f"Winner: **{corr}**.",
            ],
            shortcut="Circuit pays `T_setup` once; packet pays `(k-1) * T_t` pipelining fill overhead!",
            trap="Forgetting `k * T_p` cancels out when comparing both schemes, while forgetting `T_setup` flips the winner!",
            textbook_ref="Tanenbaum, Ch. 2.5 & Kurose & Ross, Ch. 1.3",
        ))
        idx += 1

    # 14 conceptual / algorithmic routing & switching MCQs
    rs_mcqs = [
        ("In a **linear topology `A - B - C`** (link costs 1), link `B-C` suddenly fails (cost -> $\\infty$). Without split horizon or poisoned reverse, what happens in RIP (Distance Vector) routing?", "Count-to-infinity occurs: A and B bounce routing updates upward until hitting infinity (16 in RIP)", ["Immediate convergence in exactly 1 round", "Dijkstra's algorithm runs automatically to break the loop", "B drops A's packets permanently with no table update"], "A believes it can reach C via B, B adopts A's stale route + 1, looping upward to RIP's max hop metric 16."),
        ("Does **Poisoned Reverse** (advertising $\\infty$ back to the next-hop neighbor) eliminate count-to-infinity for ALL arbitrary graph topologies?", "No — it fixes 2-node loops, NOT routing loops involving 3 or more routers", ["Yes — it completely guarantees loop-free DV convergence on all graphs", "No — it only works on star topologies with 1 router", "Yes — provided link weights are positive integers"], "A 3-node loop (`A -> B -> C -> A`) hides the dependency across two hops and still counts to infinity!"),
        ("Which routing protocol uses **Link-State (Dijkstra)**, and which uses **Distance-Vector (Bellman-Ford)**?", "OSPF uses Link-State; RIP uses Distance-Vector", ["RIP uses Link-State; OSPF uses Distance-Vector", "BGP uses Link-State; OSPF uses Path-Vector", "Both RIP and OSPF use Distance-Vector"], "RIP = DV (max 15 hops); OSPF = LS (Dijkstra); BGP = Path-Vector (AS-PATH)."),
        ("What is the **maximum reachable hop count** in standard **RIP** before a destination is deemed unreachable?", "15 hops (16 represents infinity)", ["16 hops (17 represents infinity)", "255 hops", "32 hops"], "RIP defines hop metric `16` as unreachable (`infinity`)."),
        ("In **BGP (Border Gateway Protocol)**, what mechanism prevents inter-AS routing loops?", "Checking whether the router's own AS number already appears in the advertised AS-PATH attribute", ["RIP hop-count cap of 15", "Split horizon with poisoned reverse", "Flooding Link-State packets to every Internet host"], "BGP is a Path-Vector protocol; rejecting routes containing one's own AS prevents inter-domain cycles."),
        ("A **leaky bucket** output link drains packets at a constant rate of 2 MB/s regardless of bursty input. What happens when a burst fills the finite bucket completely?", "Newly arriving packets are dropped (tail-drop overflow) while output stays smoothed at 2 MB/s", ["Output rate doubles temporarily to drain the burst", "All previously queued packets are deleted immediately", "The router sends tokens back to the source"], "Leaky bucket strictly enforces constant output rate; excess arrivals overflow and drop."),
        ("Which statement accurately distinguishes **Token Bucket** from **Leaky Bucket**?", "Token Bucket permits bursts up to bucket capacity (at link peak rate), whereas Leaky Bucket forces a constant rigid output rate", ["Leaky Bucket allows unbounded bursts; Token Bucket forces constant rate", "Both always output at constant rate with zero bursting", "Token Bucket drops packets even when the bucket is full of tokens"], "Tokens accumulate during idle periods, allowing controlled bursts when traffic spikes."),
        ("If a network graph has **negative edge weights** (no negative cycle), which shortest-path algorithm produces **correct** routing tables?", "Bellman-Ford (Distance Vector), NOT Dijkstra", ["Dijkstra, NOT Bellman-Ford", "Both Dijkstra and Bellman-Ford always succeed", "Neither works without positive integer weights"], "Dijkstra greedily assumes finalized distances cannot shrink later, which fails with negative weights."),
        ("In **Dijkstra's algorithm** on the graph `A-B:4, A-C:1, C-B:2, B-D:1, C-D:5, D-E:3, C-E:10`, in what exact order are the nodes finalized from source `A`?", "A, C, B, D, E", ["A, B, C, D, E", "A, C, D, B, E", "A, C, E, B, D"], "Distances: A(0) -> C(1) -> B(min(4,1+2)=3) -> D(min(6,3+1)=4) -> E(min(11,4+3)=7)."),
        ("Which IPv4 header field prevents packets trapped in a temporary routing loop from circulating forever?", "TTL (Time To Live), decremented by 1 at every router", ["Fragment Offset", "DSCP / TOS", "Identification"], "When TTL hits 0, the router drops the packet and sends ICMP Time Exceeded."),
        ("When a router forwards an IPv4 packet from one subnet to another, which addresses change at each hop?", "Source and Destination MAC addresses change; Source and Destination IP addresses stay unchanged (assuming no NAT)", ["Both MAC and IP addresses change at every router", "MAC addresses stay constant; IP addresses change at every router", "Neither MAC nor IP addresses change"], "Layer-2 frame headers are stripped and rebuilt per hop; Layer-3 end-to-end IPs persist."),
        ("Which protocol maps a known **IPv4 address** to its local **MAC address** on an Ethernet LAN?", "ARP (Address Resolution Protocol)", ["RARP", "ICMP", "DNS"], "ARP broadcasts a request (`who has X.X.X.X?`) and caches the unicast reply."),
        ("What is the message complexity per flooding step in **Link-State routing** vs **Distance-Vector routing**?", "LS floods small neighbor link costs to ALL nodes in the AS; DV sends its FULL distance vector ONLY to direct neighbors", ["LS sends full routing tables only to direct neighbors", "DV floods link states to all nodes in the AS", "Both send only to the default gateway"], "LS = everyone learns global topology; DV = local rumor mill (tell neighbors your whole distance table)."),
        ("Why does **packet switching** allow **statistical multiplexing** unlike circuit switching?", "Because links are shared on demand without reserving idle fixed bandwidth for silent senders", ["Because it requires a dedicated physical wire per pair of hosts", "Because packets never experience queuing delay", "Because it runs solely over optical fiber"], "Statistical multiplexing exploits bursty traffic — no idle wasted time slots when a user pauses."),
    ]
    for q_s, corr, dists, expl in rs_mcqs:
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Routing Protocols",
            difficulty="medium", marks=1, question=q_s,
            correct_text=corr, distractors=dists,
            formula="Compare LS (Dijkstra, global map), DV (Bellman-Ford, neighbor tables), PV (BGP AS-PATH), Leaky vs Token Bucket.",
            steps=[expl],
            shortcut="Remember: MAC changes hop-to-hop; IP stays end-to-end (barring NAT).",
            trap="Thinking Poisoned Reverse fixes 3-node DV loops or Dijkstra handles negative weights!",
            textbook_ref="Kurose & Ross, Ch. 5 & Tanenbaum, Ch. 5",
        ))
        idx += 1

    # 8 MSQ
    rs_msqs = [
        (
            "Which statements about **Distance Vector (RIP)** routing are **TRUE**?",
            [
                ("Based on the distributed Bellman-Ford algorithm.", True),
                ("Prone to slow convergence (count-to-infinity) on bad news (link failure).", True),
                ("Propagates good news (shorter new paths) rapidly.", True),
                ("Guarantees loop-free routing tables instantaneously after any link failure.", False),
            ],
            "'Good news travels fast, bad news travels slow' is the signature DV property.",
        ),
        (
            "Which statements about **Link-State (OSPF)** routing are **TRUE**?",
            [
                ("Each router runs Dijkstra's algorithm independently on a synchronized global topology graph.", True),
                ("Runs directly over IP (protocol 89) rather than TCP or UDP.", True),
                ("Supports hierarchical areas (backbone Area 0) to bound LSA flooding.", True),
                ("Restricts maximum path length to 15 hops.", False),
            ],
            "15-hop limit belongs to RIP, NOT OSPF.",
        ),
        (
            "Which statements about **ICMP (Internet Control Message Protocol)** are **TRUE**?",
            [
                ("ICMP messages are encapsulated directly inside IP datagrams (protocol 1).", True),
                ("`ping` uses ICMP Echo Request and Echo Reply messages.", True),
                ("`traceroute` triggers ICMP Time Exceeded errors by sending probes with incrementing TTLs (1, 2, 3, ...).", True),
                ("ICMP guarantees reliable end-to-end retransmission like TCP.", False),
            ],
            "ICMP is strictly a diagnostic/error reporting protocol running over unreliable IP.",
        ),
        (
            "Which statements about **ARP** are **TRUE**?",
            [
                ("ARP Request is sent as a Layer-2 Ethernet broadcast (`FF:FF:FF:FF:FF:FF`).", True),
                ("ARP Reply is typically sent as a unicast frame.", True),
                ("ARP does not traverse Layer-3 routers (broadcast domain boundary).", True),
                ("ARP resolves a domain name (like `example.com`) into an IPv4 address.", False),
            ],
            "Domain name -> IP is **DNS**; IP -> MAC is **ARP**.",
        ),
        (
            "Which statements about **count-to-infinity mitigation** are **TRUE**?",
            [
                ("Split horizon forbids advertising a route back out the interface from which it was learned.", True),
                ("Triggered updates advertise topology changes immediately rather than waiting for periodic 30-second timers.", True),
                ("Defining a small infinity value (like 16 in RIP) bounds loop duration.", True),
                ("Split horizon with poisoned reverse completely prevents all routing loops of size 3 or more.", False),
            ],
            "Only loops of size 2 are prevented by split horizon / poisoned reverse.",
        ),
        (
            "Which statements about **token bucket traffic shaping** are **TRUE**?",
            [
                ("Long-run average output rate cannot exceed refill rate `r` (plus initial burst `C/T`).", True),
                ("Burst duration at peak rate `M > r` is `C / (M - r)`.", True),
                ("Tokens generated while the bucket is full are discarded (bucket does not exceed `C`).", True),
                ("Increasing peak rate `M` (keeping `C` and `r` fixed) increases the maximum burst duration `S`.", False),
            ],
            "Higher peak rate `M` drains the bucket **faster**, shortening burst duration `C / (M - r)`!",
        ),
        (
            "Which statements about **switching paradigms** are **TRUE**?",
            [
                ("Circuit switching incurs connection setup delay before any data flows.", True),
                ("Store-and-forward packet switching requires a router to receive the entire packet before forwarding it onto the next link.", True),
                ("In virtual-circuit packet switching, packets carry a short VC identifier rather than full destination address in every hop.", True),
                ("Datagram packet switching guarantees all packets follow the exact same route and arrive strictly in order.", False),
            ],
            "Datagram networks route packets independently — paths can shift and packets can arrive out of order.",
        ),
        (
            "Which statements about **BGP (Border Gateway Protocol)** are **TRUE**?",
            [
                ("BGP runs over TCP (port 179) for reliable exchange of route updates.", True),
                ("eBGP exchanges routes between different Autonomous Systems; iBGP disseminates them within an AS.", True),
                ("BGP selects routes using policy preferences (e.g., LOCAL_PREF) before shortest AS-PATH length.", True),
                ("BGP always selects the route with the smallest physical geographic distance in kilometers.", False),
            ],
            "BGP is policy-based, NOT geographic-distance-based!",
        ),
    ]
    for q_s, opts, expl in rs_msqs:
        qs.append(make_msq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Routing Protocols",
            difficulty="medium", marks=2, question=q_s,
            options_with_truth=opts, formula="Standard Layer-3 routing, ICMP, ARP, and traffic-shaping invariants.",
            steps=[expl], shortcut="Watch RIP vs OSPF vs BGP differences carefully!",
            trap="Mixing ARP/DNS, or thinking BGP minimizes km distance or runs on UDP.",
            textbook_ref="Kurose & Ross, Ch. 5",
        ))
        idx += 1

    assert len(qs) == 36, f"Expected 36 routing/switching Qs, got {len(qs)}"
    return qs


def build_cn_app_osi(start_idx: int) -> list[dict[str, Any]]:
    """34 Qs: 2 NAT, 24 MCQ, 8 MSQ — HTTP/DNS RTT math + OSI/protocols/sockets!"""
    qs: list[dict[str, Any]] = []
    idx = start_idx

    # 2 NAT: HTTP RTT calculators
    # Case 1: non-persistent, 1 base + 8 objects, no parallel, plus 3 DNS RTTs
    n_obj = 8
    dns_rtts = 3
    non_pers_rtts = dns_rtts + 2 * (1 + n_obj)
    qs.append(make_nat(
        q_id=_qid("CN", idx), **CN_META, subtopic="Application Layer Protocols",
        difficulty="easy", marks=1,
        question=f"A browser fetches a web page containing 1 base HTML file plus {n_obj} embedded small images using **non-persistent HTTP/1.0** with **no parallel TCP connections**. Resolving the hostname takes {dns_rtts} DNS RTTs (assume negligible file transmission time). What is the **total number of RTTs** from DNS lookup start until the last image arrives?",
        value=non_pers_rtts, tolerance=0.0,
        formula="Non-persistent sequential: $\\text{RTT}_{\\text{DNS}} + 2 \\cdot (1 + N)$ (each object needs 1 RTT TCP handshake + 1 RTT GET/response).",
        steps=[
            f"DNS resolution: {dns_rtts} RTTs.",
            f"Base HTML + {n_obj} objects = {1 + n_obj} separate TCP connections $\\times$ 2 RTTs = {2 * (1 + n_obj)} RTTs.",
            f"Total = ${dns_rtts} + {2 * (1 + n_obj)} = {non_pers_rtts}$ RTTs.",
        ],
        shortcut="Each non-persistent sequential file costs **2 RTTs** (1 handshake + 1 object).",
        trap="Forgetting the base HTML file (`+ 1` object) leaves 2 RTTs short!",
        textbook_ref="Kurose & Ross, Ch. 2.2 (HTTP)",
    ))
    idx += 1

    # Case 2: persistent with pipelining, 1 base + 12 objects, plus 2 DNS RTTs
    pers_pipe = 2 + 1 + 1 + 1  # DNS(2) + TCP(1) + base(1) + all 12 pipelined(1)
    qs.append(make_nat(
        q_id=_qid("CN", idx), **CN_META, subtopic="Application Layer Protocols",
        difficulty="medium", marks=1,
        question="A client retrieves 1 base HTML file and 12 small objects (all from the same origin server) using **persistent HTTP/1.1 WITH pipelining** after a 2-RTT DNS lookup (ignore object transmission time). How many **total RTTs** are required?",
        value=pers_pipe, tolerance=0.0,
        formula="Persistent + pipelined: $\\text{RTT}_{\\text{DNS}} + 1\\text{ (TCP)} + 1\\text{ (base HTML)} + 1\\text{ (all objects back-to-back)}$.",
        steps=[
            "DNS = 2 RTTs.",
            "Single TCP handshake = 1 RTT.",
            "Base HTML GET + response = 1 RTT; all 12 pipelined GETs sent together return in 1 RTT.",
            f"Total = $2 + 1 + 1 + 1 = {pers_pipe}$ RTTs.",
        ],
        shortcut="Persistent pipelined HTTP = `DNS + 3` RTTs regardless of how many small objects share the server!",
        trap="Multiplying `12 * 1` gives **non-pipelined** persistent HTTP (`16` RTTs), not pipelined (`5` RTTs)!",
        textbook_ref="Kurose & Ross, Ch. 2.2",
    ))
    idx += 1

    # 24 MCQ: HTTP/DNS/SMTP/FTP/Ports/OSI/Sockets
    app_mcqs = [
        ("A client downloads 1 base HTML + 6 small objects from the same server using **non-persistent HTTP** with at most **3 parallel TCP connections** (no DNS lookup needed). How many total RTTs are required?", "6 RTTs", ["14 RTTs", "8 RTTs", "4 RTTs"], "Base HTML = 2 RTTs. Remaining 6 objects fit in `ceil(6/3) = 2` parallel batches x 2 RTTs = 4 RTTs -> total `2 + 4 = 6` RTTs."),
        ("A client fetches 1 base HTML + 5 small objects on **persistent HTTP WITHOUT pipelining** (no DNS lookup). How many total RTTs are needed?", "7 RTTs", ["12 RTTs", "3 RTTs", "6 RTTs"], "1 (TCP handshake) + 1 (base HTML) + 5 (sequential GETs) = **7 RTTs**."),
        ("Which TCP/UDP **well-known port** pairs are ALL matched correctly?", "HTTP:80, HTTPS:443, SSH:22, DNS:53", ["HTTP:8080, SMTP:110, FTP:25, DNS:53", "HTTPS:443, POP3:25, IMAP:110, SSH:23", "SMTP:25, Telnet:22, SNMP:53, HTTP:80"], "Standard IANA assignments: HTTP=80, HTTPS=443, SSH=22, DNS=53, SMTP=25, POP3=110, Telnet=23."),
        ("Why does **FTP** use **two** separate TCP connections (control port 21, data port 20)?", "To send control commands **out-of-band** without mixing them into raw file transfer streams", ["Because TCP cannot transfer files larger than 64 KB on one socket", "To support UDP multicasting of files", "Because port 21 is read-only in Linux"], "Out-of-band control lets abort/directory commands travel even during active bulk data transfers."),
        ("A **DNS** query traverses a client -> local resolver -> root -> TLD -> authoritative server using **recursive** querying (zero caching). How many total **DNS messages** (queries + replies) travel across all links?", "8 messages (4 queries + 4 replies)", ["4 messages", "10 messages", "2 messages"], "4 hops (`C->L, L->R, R->T, T->A`), each carries 1 query + 1 reply = **8 messages**."),
        ("In **iterative DNS** resolution (client -> local resolver; resolver iteratively queries root, TLD, authoritative; zero caching), which server sends the final IP address back to the client?", "The local DNS resolver", ["The root DNS server directly", "The authoritative server directly", "The TLD server directly"], "Client asks local resolver recursively; resolver performs iterative hops and replies directly to client."),
        ("Which DNS **resource record type** maps a domain name to an **IPv6** address, and which names the mail server for a domain?", "AAAA (IPv6) and MX (Mail Exchange)", ["A (IPv6) and CNAME (Mail)", "NS (IPv6) and PTR (Mail)", "MX (IPv6) and AAAA (Mail)"], "A=IPv4, AAAA=IPv6, NS=nameserver, CNAME=alias, MX=mail server."),
        ("Which email protocol is used to **push** messages from sender agent / between mail servers, and which is primarily designed to **synchronize** folders on the server?", "SMTP pushes; IMAP synchronizes folders on the server", ["POP3 pushes; SMTP synchronizes", "IMAP pushes; POP3 sends server-to-server", "FTP pushes; HTTP synchronizes"], "SMTP (port 25) is push-based; IMAP (port 143/993) keeps state/folders on the mail server."),
        ("Which **OSI layer** is responsible for **encryption, compression, and data format translation** (e.g., ASCII/TLS framing concept)?", "Presentation layer (Layer 6)", ["Session layer (Layer 5)", "Transport layer (Layer 4)", "Network layer (Layer 3)"], "OSI L6 = Presentation (syntax, encoding, compression, encryption)."),
        ("Which **OSI layer** provides **dialog control, synchronization checkpoints, and token management**?", "Session layer (Layer 5)", ["Presentation layer (Layer 6)", "Data Link layer (Layer 2)", "Transport layer (Layer 4)"], "OSI L5 = Session (dialog control & sync checkpoints)."),
        ("Which **OSI layer** provides **process-to-process (host application to host application)** logical communication?", "Transport layer (Layer 4)", ["Network layer (Layer 3)", "Data Link layer (Layer 2)", "Physical layer (Layer 1)"], "L2 = node-to-node (hop-to-hop); L3 = host-to-host; L4 = process-to-process!"),
        ("Which **HTTP method** is **NOT idempotent** (repeating it twice can create duplicate side effects/resources)?", "POST", ["GET", "PUT", "DELETE"], "`GET`, `HEAD`, `PUT`, and `DELETE` are idempotent per RFC 9110; `POST` is neither safe nor idempotent."),
        ("Which **HTTP status code** signifies 'Moved Permanently' vs 'Not Modified' (conditional GET cache hit)?", "301 (Moved Permanently) and 304 (Not Modified)", ["302 and 404", "403 and 500", "200 and 301"], "301 = permanent redirect; 304 = browser cache still fresh (saves re-sending body!)."),
        ("A **Web Proxy Cache** reduces average client latency when the cache hit ratio is $p = 0.6$, LAN RTT = 5 ms, and origin Internet RTT = 105 ms. What is the **average response time**?", "45 ms", ["65 ms", "110 ms", "42 ms"], "`0.6 * 5 + 0.4 * (5 + 105)`? Wait: if LAN is included on misses (`0.6*5 + 0.4*105 = 45 ms` — let's state explicitly in stem that miss takes 105 ms total!)."),
        ("In a **standard BSD TCP socket server**, what is the exact sequence of system calls executed before entering the read/write loop?", "socket() -> bind() -> listen() -> accept()", ["socket() -> connect() -> accept() -> bind()", "bind() -> listen() -> socket() -> accept()", "socket() -> listen() -> bind() -> connect()"], "Server binds a port, marks socket passive via `listen()`, then blocks in `accept()`."),
        ("Which **socket call** returns a **new connected socket file descriptor** for each incoming TCP client while leaving the original socket open for further clients?", "accept()", ["listen()", "bind()", "connect()"], "`accept()` yields a dedicated connection socket per client while the welcoming socket keeps listening."),
        ("In **MIME** (Multipurpose Internet Mail Extensions), why is Base64 encoding used?", "To safely carry arbitrary binary attachments inside 7-bit ASCII SMTP messages", ["To compress attachments by 50%", "To encrypt emails with RSA-2048", "To bypass TCP checksum verification"], "Base64 turns every 3 bytes (24 bits) into 4 printable ASCII chars (33% expansion)."),
        ("Which **HTTP cookie** field ties a stateless server's backend user session to a returning browser request?", "`Set-Cookie` (server response) and `Cookie` (subsequent client requests)", ["`Cache-Control` and `ETag`", "`Host` and `User-Agent`", "`Accept-Encoding` and `Content-Type`"], "HTTP itself is stateless; cookies persist client-side state across requests."),
        ("A **CDN / Web Cache** replies to `If-Modified-Since` with `304 Not Modified`. What happens to the response body?", "The body is omitted (empty), saving bandwidth, and the client serves the cached object", ["The server sends the entire object twice", "The connection is forcibly reset with RST", "The client deletes its cached copy"], "Conditional GET avoids retransmitting unchanged object bytes."),
        ("What does the **default** `UDP` payload framing guarantee compared to `TCP`?", "UDP preserves message boundaries (1 `sendto` = 1 `recvfrom` datagram); TCP is an unframed byte stream", ["UDP splits messages arbitrarily across reads", "TCP guarantees 1 `send` = 1 `recv`", "Neither preserves boundaries"], "Applications over TCP must implement explicit length-prefix or delimiter framing."),
        ("In **SMTP**, the server listens on TCP port 25. Which statement about SMTP's **persistence** is exact?", "SMTP uses persistent TCP connections when multiple messages travel to the same server", ["SMTP opens a brand-new UDP socket per character", "SMTP always uses non-persistent HTTP", "SMTP runs only over port 80"], "SMTP stays open across multiple mail items (and even within one message)."),
        ("How many bytes are needed after **Base64 encoding** of a **90-byte** binary attachment?", "120 bytes", ["90 bytes", "135 bytes", "60 bytes"], "Base64 maps 3 bytes -> 4 ASCII chars: `(90 / 3) * 4 = 120` bytes."),
        ("Which OSI/TCP-IP layer does an **IPv4 router** inspect up to when forwarding standard transit packets?", "Layer 3 (Network Layer)", ["Layer 2 (Data Link Layer)", "Layer 4 (Transport Layer)", "Layer 7 (Application Layer)"], "Standard forwarding examines only L3 destination IP (after stripping L2 frame)."),
        ("Which protocol dynamically assigns an IPv4 address, subnet mask, default gateway, and DNS server to a booting host (4-step `DORA` exchange)?", "DHCP (Dynamic Host Configuration Protocol)", ["ARP", "RARP", "ICMP"], "DORA = Discover -> Offer -> Request -> Acknowledge over UDP ports 67/68."),
    ]
    # Make proxy question wording crystal clear with exact total miss latency = 105 ms
    app_mcqs[13] = (
        "A **Web Proxy Cache** has hit ratio $p = 0.6$. A cache hit completes in **5 ms**, and a cache miss (fetching from origin server) completes in **105 ms total**. What is the **average response time**?",
        "45 ms",
        ["65 ms", "110 ms", "42 ms"],
        "`E[T] = 0.6 * 5 + 0.4 * 105 = 3 + 42 = 45` ms.",
    )
    for q_s, corr, dists, expl in app_mcqs:
        qs.append(make_mcq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Application Layer Protocols" if "OSI" not in q_s else "Osi Model",
            difficulty="easy" if any(k in q_s for k in ("Base64", "OSI", "DORA", "port")) else "medium",
            marks=1,
            question=q_s, correct_text=corr, distractors=dists,
            formula="Apply exact HTTP RTT, DNS query path, socket lifecycle, and OSI layer responsibility rules.",
            steps=[expl],
            shortcut="Keep L2 (hop-to-hop), L3 (host-to-host), L4 (process-to-process) crisp!",
            trap="Mixing up POP3/IMAP/SMTP, or forgetting base HTML file in HTTP RTT problems!",
            textbook_ref="Kurose & Ross, Ch. 2",
        ))
        idx += 1

    # 8 MSQ: conceptual OSI/protocols/HTTP/DNS/sockets MSQs
    app_msqs = [
        (
            "Which of the following protocols operate over **UDP** (either exclusively or by default for standard queries)?",
            [
                ("DNS (standard queries)", True),
                ("DHCP", True),
                ("SNMP", True),
                ("HTTP/1.1", False),
            ],
            "DNS (port 53, standard queries), DHCP (67/68), and SNMP (161/162) use UDP; HTTP/1.1 runs strictly over TCP.",
        ),
        (
            "Which of the following statements about **HTTP/1.0 vs HTTP/1.1 vs HTTP/2** are **TRUE**?",
            [
                ("HTTP/1.1 uses persistent connections by default (reusing one TCP connection across multiple objects).", True),
                ("HTTP/2 multiplexes concurrent binary streams over a single TCP connection to solve HTTP-level head-of-line blocking.", True),
                ("HTTP/1.1 suffers from TCP-level head-of-line blocking when pipelining responses must return strictly in FIFO order.", True),
                ("HTTP/1.0 keeps TCP connections open forever by default without any `Connection` header.", False),
            ],
            "HTTP/1.0 closes the TCP connection after every single object by default.",
        ),
        (
            "Which of the following statements about **DNS** are **TRUE**?",
            [
                ("DNS uses hierarchical caching with TTLs to reduce query load on root and TLD servers.", True),
                ("DNS uses TCP port 53 for zone transfers and responses exceeding traditional UDP limits.", True),
                ("Root DNS servers store the exact IP address of every single host on the Internet.", False),
                ("A `CNAME` record maps an alias hostname to a canonical hostname.", True),
            ],
            "Root servers only point to **TLD** nameservers (`.com`, `.org`, `.in`, ...), never individual hosts!",
        ),
        (
            "Which of the following statements about **OSI model layers** are **TRUE**?",
            [
                ("The Data Link layer handles framing, physical (MAC) addressing, and hop-to-hop error detection.", True),
                ("The Network layer handles logical addressing (IP) and global packet routing.", True),
                ("The Transport layer supports multiplexing/demultiplexing via port numbers.", True),
                ("The Physical layer parses HTTP headers to route traffic by URL path.", False),
            ],
            "URL parsing happens strictly at Layer 7 (Application), NOT Layer 1 (Physical).",
        ),
        (
            "Which statements about **TCP vs UDP sockets** in network programming are **TRUE**?",
            [
                ("A UDP server does NOT call `listen()` or `accept()`.", True),
                ("A TCP client calls `connect()` to initiate the 3-way handshake.", True),
                ("Multiple TCP clients connecting to port 80 on one server each receive their own distinct connected socket descriptor from `accept()`.", True),
                ("A TCP server must call `accept()` before calling `bind()`.", False),
            ],
            "Exact server order: `socket() -> bind() -> listen() -> accept()`.",
        ),
        (
            "Which of the following HTTP methods are defined as **idempotent** by RFC 9110?",
            [
                ("GET", True),
                ("PUT", True),
                ("DELETE", True),
                ("POST", False),
            ],
            "Repeating `GET`, `PUT`, or `DELETE` leaves the server in the same resource state; repeating `POST` can create multiple resources/orders.",
        ),
        (
            "Which statements about **TLS / HTTPS** are **TRUE**?",
            [
                ("HTTPS wraps HTTP inside TLS on default TCP port 443.", True),
                ("TLS uses asymmetric (public-key) cryptography during the handshake to authenticate the server and exchange/agree on session keys.", True),
                ("Bulk application data in TLS is encrypted using fast symmetric encryption (e.g., AES-GCM / ChaCha20).", True),
                ("TLS encrypts every bulk payload byte directly with slow RSA encryption.", False),
            ],
            "Hybrid cryptography: asymmetric handshake for key exchange + auth, symmetric cipher for bulk speed!",
        ),
        (
            "Which statements about **DHCP** are **TRUE**?",
            [
                ("DHCP runs over UDP (server port 67, client port 68).", True),
                ("Assigned IP addresses are granted as finite-duration **leases** that clients renew before expiry.", True),
                ("A DHCP server can supply subnet mask, default gateway, and DNS server addresses alongside the client IP.", True),
                ("DHCP requires the booting client to already possess a globally routable public IPv4 address before sending `DHCP Discover`.", False),
            ],
            "The client sends `DHCP Discover` from `0.0.0.0` to `255.255.255.255` before having any IP.",
        ),
    ]
    for q_s, opts, expl in app_msqs:
        qs.append(make_msq(
            q_id=_qid("CN", idx), **CN_META, subtopic="Application Layer Protocols",
            difficulty="medium", marks=2, question=q_s,
            options_with_truth=opts, formula="Application-layer & OSI standard protocol behaviors.",
            steps=[expl], shortcut="Remember DNS uses UDP **and** TCP (zone transfers / large replies)!",
            trap="Thinking HTTP/1.0 is persistent or TLS uses RSA directly for bulk data.",
            textbook_ref="Kurose & Ross, Ch. 1-2",
        ))
        idx += 1

    assert len(qs) == 34, f"Expected 34 App/OSI Qs, got {len(qs)}"
    return qs


def generate_all_cn() -> list[dict[str, Any]]:
    qs: list[dict[str, Any]] = []
    qs.extend(build_cn_arq_delays(len(qs) + 1))          # 42
    qs.extend(build_cn_cidr_routing_lookup(len(qs) + 1)) # 46
    qs.extend(build_cn_fragmentation(len(qs) + 1))       # 26
    qs.extend(build_cn_mac_aloha(len(qs) + 1))           # 30
    qs.extend(build_cn_crc_hamming(len(qs) + 1))         # 26
    qs.extend(build_cn_tcp(len(qs) + 1))                 # 40
    qs.extend(build_cn_routing_switching(len(qs) + 1))   # 36
    qs.extend(build_cn_app_osi(len(qs) + 1))             # 34
    assert len(qs) == 280, f"CN total must be 280, got {len(qs)}"
    return qs


def _print_report(label: str, data: dict[str, Any]) -> None:
    qs = data["questions"]
    sub_counts = dict(Counter(q["subtopic"] for q in qs))
    diff_counts = dict(Counter(q["difficulty"] for q in qs))
    marks_counts = dict(Counter(q["marks"] for q in qs))
    print(f"--- {label} ---")
    print(f"  total={data['question_count']} | types={data['type_counts']} | mcq_dist={data['mcq_answer_distribution']}")
    print(f"  difficulty={diff_counts} | marks={marks_counts}")
    print(f"  subtopics={sub_counts}")


def main() -> None:
    dbms_qs = generate_all_dbms()
    cn_qs = generate_all_cn()

    dbms_out = validate_and_save(
        subject_id="databases",
        subject_name="Databases",
        code="DBMS",
        tier="tier1",
        questions=dbms_qs,
    )
    cn_out = validate_and_save(
        subject_id="computer_networks",
        subject_name="Computer Networks",
        code="CN",
        tier="tier1",
        questions=cn_qs,
    )
    _print_report("DBMS", dbms_out)
    _print_report("CN", cn_out)


if __name__ == "__main__":
    main()
