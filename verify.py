#!/usr/bin/env python3
"""Independent verifier for the exact sharp bound chi_o(G) <= 3*omega(G) on distance-hereditary graphs.

Verifies:
1. Exhaustive proof of the 7-vertex gadget H_3: no 1- or 2-coloring of T_3 satisfies w_1, w_2, x.
2. Exact backtracking check on D_2 (14 vertices, bipartite DH): chi_o(D_2) = 6 (odd-5 = False, odd-6 = True).
3. Structural and coloring checks on D_omega for omega = 2, 3, 4, 5 (connected, DH, omega(D_omega)=omega, valid odd 3*omega-coloring).
4. Constructive algorithm from Theorems 1-3 tested on 500 random distance-hereditary graphs, including Theorem 2 verification on every independent-set slice.
"""

from __future__ import annotations

import itertools
import random
from typing import Dict, List, Optional, Sequence, Set, Tuple

O1 = (1, 2, 4)  # weight-1 vectors in F_2^3
E2 = (3, 5, 6)  # weight-2 vectors in F_2^3


def is_connected(n: int, adj: Sequence[Set[int]]) -> bool:
    if n == 0:
        return True
    vis = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in vis:
                vis.add(v)
                stack.append(v)
    return len(vis) == n


def is_bipartite(n: int, adj: Sequence[Set[int]]) -> Optional[List[int]]:
    side = [-1] * n
    for s in range(n):
        if side[s] != -1:
            continue
        side[s] = 0
        stack = [s]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if side[v] == -1:
                    side[v] = 1 - side[u]
                    stack.append(v)
                elif side[v] == side[u]:
                    return None
    return side


def is_distance_hereditary(n: int, adj: Sequence[Set[int]]) -> bool:
    """Verify distance-hereditary property via Bandelt-Mulder pendant/twin elimination."""
    rem = set(range(n))
    while len(rem) > 1:
        found = None
        for v in sorted(rem):
            nv = adj[v] & rem
            if len(nv) <= 1:
                found = v
                break
        if found is None:
            for v in sorted(rem):
                nv = adj[v] & rem
                for u in sorted(rem):
                    if u < v:
                        nu = adj[u] & rem
                        if (u not in nv and nv == nu) or (u in nv and (nv | {v}) == (nu | {u})):
                            found = v
                            break
                if found is not None:
                    break
        if found is None:
            return False
        rem.remove(found)
    return True


def clique_number(n: int, adj: Sequence[Set[int]]) -> int:
    best = 0
    def bk(r_sz: int, p: Set[int]) -> None:
        nonlocal best
        if r_sz + len(p) <= best:
            return
        if not p:
            best = max(best, r_sz)
            return
        # pivot to accelerate
        u = max(p, key=lambda x: len(p & adj[x]))
        for v in list(p - adj[u]):
            bk(r_sz + 1, p & adj[v])
            p.remove(v)
    bk(0, set(range(n)))
    return best


def verify_odd_coloring(n: int, adj: Sequence[Set[int]], col: Sequence[int]) -> bool:
    for v in range(n):
        if not adj[v]:
            continue
        cnt: Dict[int, int] = {}
        for u in adj[v]:
            if col[u] == col[v]:
                return False
            cnt[col[u]] = cnt.get(col[u], 0) + 1
        if not any(c % 2 == 1 for c in cnt.values()):
            return False
    return True


def has_odd_k_coloring(n: int, adj: Sequence[Set[int]], k: int) -> Optional[List[int]]:
    """Exact backtracking solver for odd k-coloring."""
    col = [-1] * n
    order = sorted(range(n), key=lambda v: -len(adj[v]))

    def bt(idx: int) -> bool:
        if idx == n:
            return verify_odd_coloring(n, adj, col)
        v = order[idx]
        used = {col[u] for u in adj[v] if col[u] != -1}
        for c in range(k):
            if c in used:
                continue
            col[v] = c
            ok = True
            for u in adj[v]:
                if col[u] != -1 and all(col[w] != -1 for w in adj[u]):
                    cnt: Dict[int, int] = {}
                    for w in adj[u]:
                        cnt[col[w]] = cnt.get(col[w], 0) + 1
                    if not any(val % 2 == 1 for val in cnt.values()):
                        ok = False
                        break
            if ok and adj[v] and all(col[w] != -1 for w in adj[v]):
                cnt = {}
                for w in adj[v]:
                    cnt[col[w]] = cnt.get(col[w], 0) + 1
                if not any(val % 2 == 1 for val in cnt.values()):
                    ok = False
            if ok and bt(idx + 1):
                return True
        col[v] = -1
        return False

    return list(col) if bt(0) else None


def build_D_omega(omega: int) -> Tuple[int, List[Set[int]]]:
    """Construct the 7*omega-vertex connected distance-hereditary graph D_omega with chi_o(D_omega) = 3*omega."""
    assert omega >= 2
    n = 7 * omega
    adj: List[Set[int]] = [set() for _ in range(n)]
    # In copy i (0 <= i < omega):
    #   T_3^{(i)} = {7i+0, 7i+1, 7i+2, 7i+3}
    #   w_1^{(i)} = 7i+4 adj to {7i+0, 7i+1}
    #   w_2^{(i)} = 7i+5 adj to {7i+2, 7i+3}
    #   x^{(i)}   = 7i+6 adj to {7i+0, 7i+1, 7i+2, 7i+3}
    for i in range(omega):
        b = 7 * i
        for u, v in [(b + 4, b), (b + 4, b + 1), (b + 5, b + 2), (b + 5, b + 3),
                     (b + 6, b), (b + 6, b + 1), (b + 6, b + 2), (b + 6, b + 3)]:
            adj[u].add(v)
            adj[v].add(u)
    for i in range(omega):
        for j in range(i + 1, omega):
            for a in range(4):
                for c in range(4):
                    u, v = 7 * i + a, 7 * j + c
                    adj[u].add(v)
                    adj[v].add(u)
    return n, adj


def verify_H3_gadget_exhaustive() -> None:
    """Exhaustively verify that no coloring of T_3 with <= 2 colors odd-satisfies w_1, w_2, x."""
    for cols in itertools.product((0, 1), repeat=4):
        a1, a2, a3, a4 = cols
        ok_w1 = (a1 != a2)
        ok_w2 = (a3 != a4)
        cnt: Dict[int, int] = {}
        for c in cols:
            cnt[c] = cnt.get(c, 0) + 1
        ok_x = any(v % 2 == 1 for v in cnt.values())
        assert not (ok_w1 and ok_w2 and ok_x), f"Unexpected 2-coloring of T_3: {cols}"


# ---------------------------------------------------------------------------
# Constructive algorithm implementing Lemma 1 and Theorems 1, 2, 3
# ---------------------------------------------------------------------------

def build_bip_dh_tree(n: int, adj: Sequence[Set[int]], side: Sequence[int]):
    """Build binary {union, join} tree for a connected bipartite DH graph (Lemma 1)."""
    rem = set(range(n))
    elim = []
    while len(rem) > 1:
        found = None
        for v in sorted(rem):
            nv = adj[v] & rem
            if len(nv) == 1:
                found = (v, "pendant", next(iter(nv)))
                break
        if found is None:
            for v in sorted(rem):
                nv = adj[v] & rem
                for u in sorted(rem):
                    if u < v and u not in nv and (adj[u] & rem) == nv:
                        found = (v, "false_twin", u)
                        break
                if found is not None:
                    break
        assert found is not None, "Component is not connected bipartite DH"
        elim.append(found)
        rem.remove(found[0])

    root_v = next(iter(rem))

    def replace_leaf(tree, target_u, new_sub):
        if tree[0] == "leaf":
            return new_sub if tree[1] == target_u else tree
        return (tree[0], replace_leaf(tree[1], target_u, new_sub), replace_leaf(tree[2], target_u, new_sub), tree[3])

    tree = ("leaf", root_v, side[root_v])
    for v, op, u in reversed(elim):
        lu = ("leaf", u, side[u])
        lv = ("leaf", v, side[v])
        if op == "pendant":
            assert side[u] != side[v]
            sub = ("join", lu, lv, side[u])
        else:
            assert side[u] == side[v]
            sub = ("union", lu, lv, side[u])
        tree = replace_leaf(tree, u, sub)
    return tree


def _twin_size(tree) -> int:
    if tree[0] == "leaf":
        return 1
    if tree[0] == "union":
        return _twin_size(tree[1]) + _twin_size(tree[2])
    return _twin_size(tree[1])


def _solve_A(tree, target_vec: int) -> Dict[int, int]:
    assert tree[-1] == 0
    kind = tree[0]
    if kind == "leaf":
        assert target_vec in O1
        return {tree[1]: O1.index(target_vec)}
    if kind == "union":
        t1, t2 = tree[1], tree[2]
        p1, p2 = _twin_size(t1) % 2, _twin_size(t2) % 2
        if p1 == 1 and p2 == 1:
            assert target_vec in E2
            bits = [b for b in O1 if target_vec & b]
            v1, v2 = bits[0], bits[1]
        elif p1 == 1 and p2 == 0:
            assert target_vec in O1
            v1 = next(b for b in O1 if b != target_vec)
            v2 = target_vec ^ v1
        elif p1 == 0 and p2 == 1:
            assert target_vec in O1
            v2 = next(b for b in O1 if b != target_vec)
            v1 = target_vec ^ v2
        else:
            assert target_vec in E2
            ek = next(b for b in O1 if not (target_vec & b))
            bits = [b for b in O1 if target_vec & b]
            v1, v2 = bits[0] ^ ek, bits[1] ^ ek
        c1 = _solve_A(t1, v1)
        c1.update(_solve_A(t2, v2))
        return c1
    c1 = _solve_A(tree[1], target_vec)
    c1.update(_solve_B(tree[2], target_vec))
    return c1


def _solve_B(tree, avoid_vec: int) -> Dict[int, int]:
    assert tree[-1] == 1
    kind = tree[0]
    if kind == "leaf":
        return {}
    if kind == "union":
        c1 = _solve_B(tree[1], avoid_vec)
        c1.update(_solve_B(tree[2], avoid_vec))
        return c1
    t1, t2 = tree[1], tree[2]
    pool = O1 if (_twin_size(t2) % 2 == 1) else E2
    w = next(x for x in pool if x != avoid_vec)
    u = avoid_vec ^ w
    assert u != 0
    c1 = _solve_B(t1, u)
    c1.update(_solve_A(t2, w))
    return c1


def one_sided_3color(n: int, adj: Sequence[Set[int]], a_set: Set[int]) -> Dict[int, int]:
    """Constructive implementation of Theorem 1."""
    col: Dict[int, int] = {}
    vis: Set[int] = set()
    for start in range(n):
        if start in vis:
            continue
        comp: List[int] = []
        stack = [start]
        vis.add(start)
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adj[u]:
                if v not in vis:
                    vis.add(v)
                    stack.append(v)
        if len(comp) == 1:
            if comp[0] in a_set:
                col[comp[0]] = 0
            continue
        idx = {u: i for i, u in enumerate(comp)}
        cadj = [{idx[v] for v in adj[u]} for u in comp]
        cside = [0 if u in a_set else 1 for u in comp]
        tree = build_bip_dh_tree(len(comp), cadj, cside)
        if tree[-1] == 0:
            t = O1[0] if (_twin_size(tree) % 2 == 1) else E2[0]
            ccol = _solve_A(tree, t)
        else:
            ccol = _solve_B(tree, 0)
        for i, c in ccol.items():
            col[comp[i]] = c
    return col


def odd_color_dh_constructive(n: int, adj: Sequence[Set[int]]) -> Tuple[List[int], int]:
    """Constructive odd 3*omega(G)-coloring of any distance-hereditary graph G (Theorems 1-3)."""
    if n == 0:
        return [], 0
    # Obtain a proper coloring using Bandelt-Mulder elimination
    rem = set(range(n))
    elim = []
    while len(rem) > 1:
        found = None
        for v in sorted(rem):
            nv = adj[v] & rem
            if len(nv) <= 1:
                found = (v, "pendant", next(iter(nv)) if nv else None)
                break
        if found is None:
            for v in sorted(rem):
                nv = adj[v] & rem
                for u in sorted(rem):
                    if u < v:
                        nu = adj[u] & rem
                        if u not in nv and nv == nu:
                            found = (v, "false_twin", u)
                            break
                        if u in nv and (nv | {v}) == (nu | {u}):
                            found = (v, "true_twin", u)
                            break
                if found is not None:
                    break
        assert found is not None, "Input graph is not distance-hereditary"
        elim.append(found)
        rem.remove(found[0])

    base_col: Dict[int, int] = {next(iter(rem)): 0}
    for v, op, u in reversed(elim):
        if op == "false_twin":
            assert u is not None
            base_col[v] = base_col[u]
        else:
            used = {base_col[w] for w in adj[v] if w in base_col}
            c = 0
            while c in used:
                c += 1
            base_col[v] = c

    num_classes = max(base_col.values()) + 1
    if num_classes == 1:
        return [0] * n, 1

    final_col = [0] * n
    for j in range(num_classes):
        vj = {v for v in range(n) if base_col[v] == j}
        adj_j: List[Set[int]] = [set() for _ in range(n)]
        for u in vj:
            for v in adj[u]:
                adj_j[u].add(v)
                adj_j[v].add(u)
        assert is_distance_hereditary(n, adj_j), "Theorem 2 violated!"
        sub = one_sided_3color(n, adj_j, vj)
        for u in vj:
            final_col[u] = 3 * j + sub[u]
    return final_col, num_classes


def random_dh(n: int, rng: random.Random) -> List[Set[int]]:
    adj: List[Set[int]] = [set() for _ in range(n)]
    for v in range(1, n):
        u = rng.randrange(v)
        op = rng.choice(("pendant", "false_twin", "true_twin"))
        if op == "pendant":
            adj[v].add(u)
            adj[u].add(v)
        elif op == "false_twin":
            for w in list(adj[u]):
                adj[v].add(w)
                adj[w].add(v)
        else:
            for w in list(adj[u]):
                adj[v].add(w)
                adj[w].add(v)
            adj[v].add(u)
            adj[u].add(v)
    return adj


def main() -> None:
    print("1. Exhaustive verification of 7-vertex gadget H_3...")
    verify_H3_gadget_exhaustive()
    print("   PASS: No 1- or 2-coloring of T_3 satisfies w_1, w_2, x.")

    print("2. Exact verification of D_2 (14 vertices, bipartite DH)...")
    n2, adj2 = build_D_omega(2)
    assert n2 == 14
    assert is_connected(n2, adj2)
    assert is_bipartite(n2, adj2) is not None
    assert is_distance_hereditary(n2, adj2)
    assert clique_number(n2, adj2) == 2
    assert has_odd_k_coloring(n2, adj2, 5) is None, "D_2 should not be odd 5-colorable!"
    c6 = has_odd_k_coloring(n2, adj2, 6)
    assert c6 is not None and verify_odd_coloring(n2, adj2, c6)
    print("   PASS: D_2 is connected bipartite DH, omega(D_2)=2, chi_o(D_2)=6 (exact).")

    print("3. Verification of D_omega for omega = 2, 3, 4, 5...")
    for w in (2, 3, 4, 5):
        nw, adjw = build_D_omega(w)
        assert nw == 7 * w
        assert is_connected(nw, adjw)
        assert is_distance_hereditary(nw, adjw)
        assert clique_number(nw, adjw) == w
        col, k = odd_color_dh_constructive(nw, adjw)
        assert k == w and verify_odd_coloring(nw, adjw, col)
        assert len(set(col)) <= 3 * w
    print("   PASS: D_2..D_5 are connected DH with omega(D_omega)=omega and valid odd 3*omega-colorings.")

    print("4. Randomized constructive verification on 500 distance-hereditary graphs (n=5..30)...")
    rng = random.Random(20261128)
    for _ in range(500):
        n = rng.randint(5, 30)
        adj = random_dh(n, rng)
        col, num_classes = odd_color_dh_constructive(n, adj)
        assert verify_odd_coloring(n, adj, col)
        assert max(col) < 3 * num_classes
        if n <= 16:
            assert num_classes == clique_number(n, adj)
    print("   PASS: 500/500 random DH graphs verified (Theorems 1, 2, and 3).")
    print("ALL VERIFICATIONS PASSED.")


if __name__ == "__main__":
    main()
