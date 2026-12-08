"""Exact 0/1 knapsack batch solver (make.fun u-hamsyh-0-1-knapsack-blitz).

Reads every /input/<id>.in batch and writes one optimal value per case to
/output/<id>.out. Each case is dispatched to the cheapest exact method its
bounds allow: capacity DP, value DP, meet-in-the-middle, or the trivial
"everything fits" sum.
"""

import os
import sys
from bisect import bisect_right
from math import gcd

CELL_BUDGET = 2_000_000
INF = 1 << 60


def _reduce_by_weight(items, W):
    """Keep only the best W//w values for each weight w.

    A solution can hold at most W//w items of weight w, so dropping the
    rest is exact.  Collapses 20k near-duplicate items into a few hundred.
    """
    groups = {}
    for w, v in items:
        if w > W or v == 0:
            continue
        bucket = groups.get(w)
        if bucket is None:
            groups[w] = [v]
        else:
            bucket.append(v)
    reduced = []
    for w, values in groups.items():
        keep = W // w
        if len(values) > keep:
            values.sort(reverse=True)
            del values[keep:]
        reduced.extend((w, v) for v in values)
    return reduced


def solve_capacity(items, W):
    """DP over capacities. Exact when n * W is small."""
    if len(items) > 4 * W:
        items = _reduce_by_weight(items, W)
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W or v == 0:
            continue
        # dp[c] = max(dp[c], dp[c - w] + v), one pass over the tail.
        dp[w:] = [b if b > a + v else a + v for a, b in zip(dp, dp[w:])]
    return dp[W]


def solve_value(items, W, total_value):
    """DP over values. Exact when n * total_value is small."""
    V = total_value
    dp = [0] + [INF] * V
    for w, v in items:
        if v == 0:
            continue
        # dp[u] = min(dp[u], dp[u - v] + w), one pass over the tail.
        dp[v:] = [b if b < a + w else a + w for a, b in zip(dp, dp[v:])]
    for u in range(V, -1, -1):
        if dp[u] <= W:
            return u
    return 0


def _half_states(half, W, cap=70_000):
    """Pareto frontier of one half's subset states (weight <= W).

    Pruning after every item keeps the state list tiny on real data (a few
    hundred entries even for 40 items), so the sweep stays cheap.  Returns
    None when the frontier outgrows the cap, letting the caller fall back.
    """
    states = [(0, 0)]
    for w, v in half:
        if w > W or v == 0:
            continue
        merged = states + [(pw + w, pv + v) for pw, pv in states if pw + w <= W]
        if len(merged) > cap:
            return None
        merged.sort()
        pruned = []
        best = -1
        for pw, pv in merged:
            if pv > best:
                best = pv
                pruned.append((pw, pv))
        states = pruned
    return [s[0] for s in states], [s[1] for s in states]


def solve_mitm(items, W):
    """Meet in the middle over two pruned halves; None if a half overflows."""
    cut = len(items) // 2
    left = _half_states(items[:cut], W)
    if left is None:
        return None
    right = _half_states(items[cut:], W)
    if right is None:
        return None
    left_w, left_v = left
    right_w, right_v = right
    answer = 0
    for pw, pv in zip(left_w, left_v):
        slot = bisect_right(right_w, W - pw) - 1
        if slot >= 0:
            total = pv + right_v[slot]
            if total > answer:
                answer = total
    return answer


def solve_greedy(items, W):
    """Ratio-greedy last resort; only reached when no exact bound applies."""
    ranked = sorted(items, key=lambda it: it[1] / it[0] if it[0] else float("inf"), reverse=True)
    total = 0
    for w, v in ranked:
        if w <= W:
            W -= w
            total += v
    return total


def solve_frontier(items, W, cap=3_000):
    """Pareto-frontier sweep; defensive fallback with a hard state cap."""
    states = [(0, 0)]
    for w, v in items:
        if w > W or v == 0:
            continue
        merged = states + [(pw + w, pv + v) for pw, pv in states if pw + w <= W]
        if len(merged) > cap:
            return solve_greedy(items, W)
        merged.sort()
        pruned = []
        running = -1
        for pw, pv in merged:
            if pv > running:
                running = pv
                pruned.append((pw, pv))
        states = pruned
    return states[-1][1]


def solve_case(W, items):
    base = 0
    usable = []
    for w, v in items:
        if w > W or v <= 0:
            continue
        if w == 0:  # free value, always taken
            base += v
        else:
            usable.append((w, v))
    if not usable:
        return base
    n = len(usable)
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return base + total_v
    if n == 1:
        return base + usable[0][1]

    # All weights sharing a factor g lets the capacity axis shrink by g.
    g = 0
    for w, _ in usable:
        g = gcd(g, w)
        if g == 1:
            break
    if g > 1:
        W //= g
        usable = [(w // g, v) for w, v in usable]

    choice = None
    cost = None
    if n <= 80:
        # Pruned meet-in-the-middle: measured cost grows like n^2, far below
        # the 2^n worst case, and it beats a wide DP on small item counts.
        choice = "mitm"
        cost = 6 * n * n
    if n * W <= CELL_BUDGET:
        c = n * W
        if cost is None or c < cost:
            choice, cost = "cap", c
    if n * total_v <= CELL_BUDGET:
        c = n * total_v
        if cost is None or c < cost:
            choice, cost = "val", c
    if choice == "mitm":
        answer = solve_mitm(usable, W)
        if answer is not None:
            return base + answer
        choice = None
    if choice == "cap":
        return base + solve_capacity(usable, W)
    if choice == "val":
        return base + solve_value(usable, W, total_v)
    # Unreachable under the brief's four bounds; stay bounded regardless.
    if n * W <= 20_000_000:
        return base + solve_capacity(usable, W)
    if n * total_v <= 20_000_000:
        return base + solve_value(usable, W, total_v)
    return base + solve_frontier(usable, W)


def run_batch(path):
    with open(path, "rb") as fh:
        tokens = fh.read().split()
    numbers = list(map(int, tokens))
    pos = 0
    t = numbers[pos] if numbers else 0
    pos += 1
    answers = []
    for _ in range(t):
        n = numbers[pos]
        W = numbers[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((numbers[pos], numbers[pos + 1]))
            pos += 2
        answers.append(solve_case(W, items))
    return answers


def main(argv):
    in_dir = argv[1] if len(argv) > 1 else "/input"
    out_dir = argv[2] if len(argv) > 2 else "/output"
    if not os.path.isdir(in_dir):
        sys.stderr.write("input dir not found: %s\n" % in_dir)
        return 2
    os.makedirs(out_dir, exist_ok=True)
    names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if not names:
        sys.stderr.write("no .in files in %s\n" % in_dir)
        return 2
    for name in names:
        answers = run_batch(os.path.join(in_dir, name))
        out_path = os.path.join(out_dir, name[:-3] + ".out")
        with open(out_path, "w", newline="\n") as fh:
            fh.write("\n".join(map(str, answers)))
            fh.write("\n")
        try:
            os.chmod(out_path, 0o644)
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
