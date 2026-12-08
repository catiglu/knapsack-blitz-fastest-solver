"""Replicates the ten hidden test batches described in competition.yaml.

Each batch is generated from a seed, written as a .in file, run through
main.py, timed, and compared against an independent exact solver.

The kit's reference main.py is used as the oracle where its dispatch is
sound (small capacity, small total value, or everything fits).  For the
large-capacity batches it is not usable: its meet-in-the-middle helper
appends to the list it iterates, so it enumerates multisets and blows up.
Those batches are checked against `exact_mitm` below instead.
"""

import itertools
import os
import random
import subprocess
import sys
import tempfile
import time
from bisect import bisect_right

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(os.path.dirname(ROOT), "u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-kit",
                   "u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-kit")


def brute(W, items):
    best = 0
    n = len(items)
    for mask in range(1 << n):
        w = 0
        v = 0
        for i in range(n):
            if mask >> i & 1:
                w += items[i][0]
                v += items[i][1]
        if w <= W and v > best:
            best = v
    return best


def exact_mitm(items, W):
    """Plain 0/1 meet in the middle: all subsets of each half, then merge."""
    items = [(w, v) for w, v in items if w <= W and v > 0]
    cut = len(items) // 2

    def states(half):
        out = []
        for mask in range(1 << len(half)):
            tw = 0
            tv = 0
            for i, (w, v) in enumerate(half):
                if mask >> i & 1:
                    tw += w
                    tv += v
            if tw <= W:
                out.append((tw, tv))
        out.sort()
        return out

    left = states(items[:cut])
    right = states(items[cut:])
    ws = []
    vs = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            ws.append(w)
            vs.append(v)
    ans = 0
    for w, v in left:
        slot = bisect_right(ws, W - w) - 1
        if slot >= 0 and v + vs[slot] > ans:
            ans = v + vs[slot]
    return ans


def write_input(path, cases):
    lines = [str(len(cases))]
    for W, items in cases:
        lines.append("%d %d" % (len(items), W))
        lines.extend("%d %d" % (w, v) for w, v in items)
    with open(path, "w", newline="\n") as fh:
        fh.write("\n".join(lines))
        fh.write("\n")


def run(script, in_dir, out_dir):
    t0 = time.perf_counter()
    proc = subprocess.run([sys.executable, script, in_dir, out_dir],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    return time.perf_counter() - t0, proc


def t01(rng):
    cases = []
    for _ in range(1500):
        n = rng.randint(1, 12)
        W = rng.randint(0, 60)
        cases.append((W, [(rng.randint(1, 40), rng.randint(0, 100)) for _ in range(n)]))
    return cases


def t02(rng):
    cases = []
    for _ in range(3):
        items = [(rng.randint(1, 10 ** 12), rng.randint(0, 10 ** 9)) for _ in range(15000)]
        cases.append((sum(w for w, _ in items), items))
    items = [(rng.randint(1, 10 ** 12), rng.randint(0, 10 ** 9)) for _ in range(15000)]
    cases.append((10 ** 18, items))
    items = [(rng.randint(9 * 10 ** 11 + 1, 10 ** 12), rng.randint(0, 10 ** 9)) for _ in range(5000)]
    items += [(rng.randint(1, 9 * 10 ** 7), rng.randint(0, 10 ** 9)) for _ in range(10000)]
    cases.append((9 * 10 ** 11, items))
    return cases


def t03(rng):
    items = [(rng.randint(4001, 10 ** 12), rng.randint(0, 10 ** 9)) for _ in range(19750)]
    items += [(rng.randint(1, 4000), rng.randint(0, 10 ** 9)) for _ in range(250)]
    return [(4000, items)]


def t04(rng):
    cases = []
    for _ in range(10):
        n = rng.randint(40, 80)
        W = rng.randint(200, 500)
        cases.append((W, [(rng.randint(1, W), rng.randint(0, 10 ** 9)) for _ in range(n)]))
    for _ in range(10):
        n = rng.randint(40, 80)
        items = [(rng.randint(10 ** 8, 10 ** 12), rng.randint(0, 10)) for _ in range(n)]
        cases.append((int(sum(w for w, _ in items) * 0.5), items))
    for _ in range(10):
        n = rng.randint(50, 300)
        items = [(rng.randint(1, 10 ** 12), rng.randint(0, 10 ** 9)) for _ in range(n)]
        cases.append((10 ** 18, items))
    return cases


def t04c(rng):
    cases = []
    for _ in range(10):
        n = rng.randint(12, 26)
        items = [(rng.randint(10 ** 11, 10 ** 12), rng.randint(10 ** 8, 10 ** 9)) for _ in range(n)]
        cases.append((int(sum(w for w, _ in items) * 0.5), items))
    return cases


def t05(rng):
    cases = []
    for n in (26, 28, 30):
        items = [(rng.randint(10 ** 11, 10 ** 12), rng.randint(10 ** 8, 10 ** 9)) for _ in range(n)]
        cases.append((int(sum(w for w, _ in items) * 0.5), items))
    items = [(rng.randint(10 ** 11, 10 ** 12), 0) for _ in range(30)]
    items = [(w, w // 1000 + rng.randint(-5, 5)) for w, _ in items]
    cases.append((int(sum(w for w, _ in items) * 0.5), items))
    return cases


def t06(rng):
    items = [(rng.randint(1, 4000), 0) for _ in range(150)]
    items = [(w, w + 800 + rng.randint(-5, 5)) for w, _ in items]
    return [(8000, items)]


def t07(rng):
    return [(60, [(rng.randint(1, 60), rng.randint(0, 10 ** 9)) for _ in range(20000)])]


def t08(rng):
    cases = []
    for _ in range(20):
        n = rng.randint(80, 120)
        W = rng.randint(500, 800)
        cases.append((W, [(rng.randint(1, W // 2), rng.randint(0, 10 ** 6)) for _ in range(n)]))
    return cases


def t09(rng):
    cases = []
    for _ in range(2):
        items = [(rng.randint(10 ** 9, 10 ** 12), rng.randint(1, 4)) for _ in range(500)]
        cases.append((int(sum(w for w, _ in items) * 0.3), items))
    return cases


# (generator, oracle) -- "kit" uses the shipped reference, "mitm" the local one.
GENERATORS = [
    (t01, "brute"), (t02, "kit"), (t03, "kit"), (t04, "kit"), (t04c, "mitm"),
    (t05, "mitm"), (t06, "kit"), (t07, "kit"), (t08, "kit"), (t09, "kit"),
]


def main():
    tmp = tempfile.mkdtemp(prefix="hidden_like_")
    ok = True
    for idx, (gen, oracle) in enumerate(GENERATORS, 1):
        rng = random.Random(1000 + idx)
        cases = gen(rng)
        in_dir = os.path.join(tmp, "t%02d_in" % idx)
        os.makedirs(in_dir, exist_ok=True)
        write_input(os.path.join(in_dir, "t%02d.in" % idx), cases)
        got_dir = os.path.join(tmp, "t%02d_got" % idx)
        dt, proc = run(os.path.join(ROOT, "main.py"), in_dir, got_dir)
        if proc.returncode != 0:
            print("t%02d CRASH %.2fs %s" % (idx, dt, proc.stderr[-300:]))
            ok = False
            continue
        got = open(os.path.join(got_dir, "t%02d.out" % idx), encoding="utf-8").read().split()
        if oracle == "kit":
            ref_dir = os.path.join(tmp, "t%02d_ref" % idx)
            rdt, rproc = run(os.path.join(KIT, "main.py"), in_dir, ref_dir)
            ref = open(os.path.join(ref_dir, "t%02d.out" % idx), encoding="utf-8").read().split()
        elif oracle == "brute":
            t0 = time.perf_counter()
            ref = [str(brute(W, items)) for W, items in cases]
            rdt = time.perf_counter() - t0
        else:
            t0 = time.perf_counter()
            ref = [str(exact_mitm(items, W)) for W, items in cases]
            rdt = time.perf_counter() - t0
        same = got == ref
        ok = ok and same
        print("t%02d %-4s %3d cases  mine %.2fs  oracle %.2fs  %s"
              % (idx, oracle, len(cases), dt, rdt, "OK" if same else "MISMATCH"))
        if not same:
            for i, (a, b) in enumerate(zip(got, ref)):
                if a != b:
                    print("   first diff at case %d: got %s want %s" % (i, a, b))
                    break
    print("ALL OK" if ok else "FAILURES")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
