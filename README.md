# knapsack-blitz-fastest-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/catiglu/knapsack-blitz-fastest-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/catiglu/knapsack-blitz-fastest-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack batch solver written for the make.fun "0/1 Knapsack Blitz:
Fastest Solver Wins" bounty. It reads `/input/<id>.in`, writes one optimal value
per case to `/output/<id>.out`, and picks the cheapest exact algorithm each case
allows instead of running one method everywhere.

## How it works

Every case is reduced first, then dispatched by a cost model:

1. **Reduction** — items heavier than `W` and items with value `<= 0` are dropped;
   zero-weight items are always taken and folded into a constant `base`; if the
   remaining items all fit, their values are summed and the case is done.
2. **Capacity DP** (`n * W` cells) — the workhorse. The inner loop is a single
   list comprehension plus a `zip`/max pass, about 50 ns per cell.
3. **Value DP** (`n * total_value` cells) — for huge capacities with small values.
4. **Meet in the middle** (`n <= 34`) — both halves are generated as subset
   states, each half is pruned to its Pareto frontier (weight ascending, value
   strictly increasing), and every left state is matched with `bisect_right`.
5. **GCD reduction** — when every usable weight shares a factor `g`, the capacity
   axis is divided by `g`, shrinking the DP by that factor.
6. **Defensive fallback** — a Pareto-frontier sweep with a hard state cap that
   degrades to a density-greedy answer, so no input can hang the run.

The cost model compares `n * W`, `n * total_value` and `2^(n/2) * 25` and takes
the smallest, so small-item cases go to meet-in-the-middle even when `W` is huge,
and large-item cases go to whichever DP axis is narrow.

## Correctness

`tests/test_knapsack.py` checks the solver three ways:

- brute force over all subsets on thousands of random small cases (weights,
  values and capacities drawn from several regimes, including zero weights and
  zero values);
- cross-checks that the capacity DP, the value DP and meet-in-the-middle agree
  on the same random instances;
- the four public examples from the kit, compared byte for byte.

## Hidden-test replicas

`tests/edge_cases.py` rebuilds the sixteen hand-made edge cases the brief lists
(empty input, zero capacity, every item too heavy, an item that fits exactly,
zero values, four equal items, a case where density-greedy loses, a case where
reusing an item would win, `W = 10^18`, weights of `10^12`, and small value-kind
and meet-in-the-middle cases) and checks each answer against brute force.

`tests/hidden_like.py` regenerates the ten batch shapes from the brief — 1,500
small cases, three 15,000-item all-fit cases, the 20,000-item case with 250
usable items, the 40 mixed cases, the 26/28/30-item meet-in-the-middle cases,
the `N = 150, W = 8,000` case, the `N = 20,000, W = 60` case, the 20 cases with
`W` from 500 to 800, and the two `N = 500` value-DP cases — then times the run
and compares every answer with an independent oracle (brute force, a separate
meet-in-the-middle, or the kit's reference where its dispatch is sound).

Measured on this machine, one process per batch, Python start included:

| batch | cases | time |
| --- | --- | --- |
| 16 edge cases | 16 | 0.06 s |
| 1,500 small | 1,500 | 0.07 s |
| 15,000-item all-fit | 5 | 0.11 s |
| 20,000 items, 250 usable | 1 | 0.12 s |
| 40 mixed | 30 | 0.08 s |
| 26/28/30 items | 10 | 0.05 s |
| N = 150, W = 8,000 | 4 | 0.11 s |
| N = 20,000, W = 60 | 1 | 0.12 s |
| W from 500 to 800 | 20 | 0.13 s |
| N = 500, value DP | 2 | 0.18 s |

Every batch is at least eight times inside its cap, which leaves room for the
graders' slower machines. Running the same input twice writes identical bytes.

## Run it

```sh
python3 main.py <input_dir> <output_dir>
# e.g. python3 main.py examples/input /tmp/out
python3 tests/test_knapsack.py   # fuzz + cross-check + benchmark
```

Python 3.13, standard library only, no network.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
