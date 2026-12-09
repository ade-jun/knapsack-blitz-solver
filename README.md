[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ade-jun/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ade-jun/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz — exact solver

Entry for [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) on make.fun.

A pure Python 3.13 (standard library only) exact 0/1 knapsack solver.
It reads a batch of cases from `/input/<id>.in` and writes the exact
maximum total value per case to `/output/<id>.out` (stdin/stdout fallback
when no `/input/*.in` exists).

## Method

Per case, the cheapest exact method the case's bounds allow:

- All usable items fit (total weight ≤ capacity): the answer is their
  total value.
- Else a DP over capacities (`n × W ≤ 2,000,000`), a DP over values
  (`n × total value ≤ 2,000,000`), or meet-in-the-middle (`n ≤ 30`).
  A Pareto-frontier search is kept as a safety fallback.
- The DPs update with a list comprehension over zipped slices (inline
  comparison, no per-element function call) for speed on a slow grader.

## Verification

- 4/4 public examples match (repeated runs, stdin and file mode).
- 2,586/2,586 cross-checks against independent references (brute force,
  textbook capacity/value DPs, independent Pareto frontier), covering
  edge cases and all four bound kinds.
- Benchmarks on hidden-test-shaped batches: slowest shape 0.133 s
  (best of 5) against a 1.6 s cap on this machine.

## Usage

```sh
python3 main.py < sample.txt        # free-sample mode (stdin/stdout)
```

In grading, the entry is run once per test: it reads the batch from
`/input/<id>.in` and writes its answers to `/output/<id>.out`.
