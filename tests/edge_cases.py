"""The sixteen hand-made edge cases the brief lists, with brute-force answers."""

import itertools
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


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


def cases():
    out = []
    # 1. N = 0 with W = 0
    out.append((0, []))
    # 2. N = 0 with W > 0
    out.append((10, []))
    # 3. W = 0 with items
    out.append((0, [(1, 5), (2, 7)]))
    # 4. every item too heavy
    out.append((5, [(6, 10), (7, 20), (100, 1000)]))
    # 5. one item that fits exactly
    out.append((7, [(7, 11), (8, 12)]))
    # 6. values of 0
    out.append((10, [(1, 0), (2, 0), (3, 0)]))
    # 7. four equal items
    out.append((10, [(5, 10)] * 4))
    # 8. best value per weight first loses
    out.append((10, [(6, 7), (5, 6), (5, 6)]))
    # 9. taking one item twice would win
    out.append((10, [(6, 10), (5, 9), (4, 8)]))
    # 10. W = 10^18 with every item fitting
    out.append((10 ** 18, [(10 ** 12, 10 ** 9), (10 ** 12, 10 ** 9), (1, 1)]))
    # 11. weights of 10^12 with values of 10^9
    out.append((3 * 10 ** 12, [(10 ** 12, 10 ** 9), (10 ** 12, 10 ** 9), (10 ** 12, 10 ** 9)]))
    # 12. small value-kind case
    out.append((100, [(10, 1), (20, 2), (30, 3), (40, 4), (50, 5)]))
    # 13. small meet-in-the-middle kind
    out.append((1000, [(100, 3), (200, 5), (300, 7), (400, 11), (500, 13), (600, 17)]))
    # 14. one item, fits
    out.append((5, [(5, 9)]))
    # 15. one item, too heavy
    out.append((4, [(5, 9)]))
    # 16. all zero weights
    out.append((0, [(0, 3), (0, 4)]))
    return out


def main():
    cs = cases()
    tmp = tempfile.mkdtemp(prefix="edge_")
    in_dir = os.path.join(tmp, "in")
    out_dir = os.path.join(tmp, "out")
    os.makedirs(in_dir)
    os.makedirs(out_dir)
    lines = [str(len(cs))]
    for W, items in cs:
        lines.append("%d %d" % (len(items), W))
        for w, v in items:
            lines.append("%d %d" % (w, v))
    with open(os.path.join(in_dir, "edge.in"), "w", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    proc = subprocess.run([sys.executable, os.path.join(ROOT, "main.py"), in_dir, out_dir],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        print("CRASH", proc.stderr[-500:])
        return 1
    got = [int(x) for x in open(os.path.join(out_dir, "edge.out")).read().split()]
    want = [brute(W, items) for W, items in cs]
    ok = True
    for i, (a, b) in enumerate(zip(got, want)):
        if a != b:
            print("case %d: got %d want %d  %r" % (i + 1, a, b, cs[i]))
            ok = False
    print("EDGE OK (%d cases)" % len(cs) if ok else "EDGE FAILURES")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
