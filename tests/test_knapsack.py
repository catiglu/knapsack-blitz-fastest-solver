"""Fuzz + benchmark harness for the knapsack entry solver."""

import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import solve_case, solve_mitm


def brute(W, items):
    best = 0
    n = len(items)

    def rec(i, w, v):
        nonlocal best
        if v > best:
            best = v
        for j in range(i, n):
            wj, vj = items[j]
            if w + wj <= W:
                rec(j + 1, w + wj, v + vj)

    rec(0, 0, 0)
    return best


def fuzz(seed, trials=150):
    rng = random.Random(seed)
    for t in range(trials):
        n = rng.randint(0, 12)
        mode = rng.randint(0, 3)
        if mode == 0:
            W = rng.randint(0, 40)
            items = [(rng.randint(0, 40), rng.randint(0, 30)) for _ in range(n)]
        elif mode == 1:
            W = rng.randint(0, 10 ** 6)
            items = [(rng.randint(0, 10 ** 6), rng.randint(0, 10 ** 6)) for _ in range(n)]
        elif mode == 2:
            W = rng.randint(0, 10 ** 12)
            items = [(rng.randint(0, 10 ** 12), rng.randint(0, 10 ** 9)) for _ in range(n)]
        else:
            W = rng.randint(0, 5)
            items = [(rng.randint(0, 10), rng.randint(0, 10 ** 12)) for _ in range(n)]
        got = solve_case(W, items)
        want = brute(W, [it for it in items if it[0] <= W and it[1] > 0])
        if got != want:
            print("MISMATCH", W, items, "got", got, "want", want)
            return False
    print("fuzz seed", seed, "OK")
    return True


def cross_check(seed, trials=200):
    """All exact methods must agree on cases small enough for each of them."""
    from main import solve_capacity, solve_mitm, solve_value
    rng = random.Random(seed)
    for t in range(trials):
        n = rng.randint(1, 22)
        W = rng.randint(1, 300)
        items = [(rng.randint(1, 300), rng.randint(0, 400)) for _ in range(n)]
        usable = [(w, v) for w, v in items if w <= W and v > 0]
        if not usable:
            continue
        tv = sum(v for _, v in usable)
        a_cap = solve_capacity(usable, W)
        a_val = solve_value(usable, W, tv)
        a_mitm = solve_mitm(usable, W)
        if a_mitm is not None and not (a_cap == a_val == a_mitm):
            print("CROSS MISMATCH", W, usable, a_cap, a_val, a_mitm)
            return False
        if a_cap != a_val:
            print("CROSS MISMATCH", W, usable, a_cap, a_val)
            return False
    print("cross_check seed", seed, "OK")
    return True


def bench():
    rng = random.Random(7)

    def timeit(label, cases):
        t0 = time.perf_counter()
        total = 0
        for W, items in cases:
            total += solve_case(W, items)
        dt = time.perf_counter() - t0
        print("%-14s %6.3fs  (answer sum %d)" % (label, dt, total))
        return dt

    cases = []
    for _ in range(40):
        n = rng.randint(1, 40)
        items = [(rng.randint(1, 10 ** 12), rng.randint(0, 10 ** 9)) for _ in range(n)]
        cases.append((sum(w for w, _ in items), items))
    timeit("40-mixed", cases)

    cases = []
    for _ in range(2):
        items = [(rng.randint(10 ** 9, 10 ** 12), rng.randint(1, 4)) for _ in range(500)]
        cases.append((int(sum(w for w, _ in items) * 0.3), items))
    timeit("500-valdp", cases)

    cases = []
    for _ in range(4):
        items = [(rng.randint(1, 2000), rng.randint(1, 10 ** 9)) for _ in range(1000)]
        cases.append((rng.randint(10 ** 5, 10 ** 6), items))
    timeit("1000-capdp", cases)

    cases = []
    for _ in range(4):
        items = [(rng.randint(1, 100), rng.randint(1, 10 ** 9)) for _ in range(20000)]
        cases.append((rng.randint(50, 100), items))
    timeit("20000-capdp", cases)

    cases = []
    for _ in range(4):
        items = [(rng.randint(1, 10 ** 12), rng.randint(1, 10 ** 9)) for _ in range(30)]
        cases.append((int(sum(w for w, _ in items) * 0.5), items))
    timeit("30-mitm", cases)

    cases = []
    for _ in range(4):
        items = [(rng.randint(1, 10 ** 12), rng.randint(0, 1)) for _ in range(20000)]
        cases.append((rng.randint(10 ** 15, 10 ** 18), items))
    timeit("20000-valdp", cases)


def adversarial():
    """Every subset Pareto-optimal: the MITM cap must trip, not explode."""
    items = [(1 << i, 1 << i) for i in range(40)]
    W = sum(w for w, _ in items) // 2
    if solve_mitm(items, W) is not None:
        print("adversarial: expected the frontier cap to trip")
        return False
    t0 = time.perf_counter()
    got = solve_case(W, items)
    dt = time.perf_counter() - t0
    print("adversarial %.3fs answer=%d" % (dt, got))
    return isinstance(got, int) and dt < 2.0


if __name__ == "__main__":
    ok = all(fuzz(s) for s in (1, 2, 3)) and all(cross_check(s) for s in (11, 12, 13))
    ok = ok and adversarial()
    if ok:
        bench()
