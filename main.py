#!/usr/bin/env python3
"""0/1 Knapsack Blitz: exact solver (pure Python 3.13, stdlib only).

Reads a batch of 0/1 knapsack cases and writes the exact maximum total
value per case (or 0), one integer per line.

Grading mode (per the competition rules): reads the single batch file in
/input/<id>.in and writes /output/<id>.out. Standard input is closed and
standard output is not read in grading, so file mode takes precedence
whenever /input holds a *.in file.
Free-sample mode: with no /input/*.in file present, reads the batch from
standard input and prints the answers to standard output (the listing's
`python3 main.py < sample.txt` check).

Input format: first line T (number of cases); then for each case a line
"N W", then N lines "weight value". 0 <= N <= 20000, 0 <= W <= 10^18,
1 <= weight <= 10^12, 0 <= value <= 10^9.

Method (per case, chosen by the cheapest bound the case meets):
  * usable items only (weight <= W and value > 0); a value-0 item can
    never belong to an optimal solution, and an item heavier than W can
    never be taken.
  * if every usable item fits (total usable weight <= W): the answer is
    their total value.
  * else a DP over capacities when n*W <= 2,000,000, a DP over values
    when n*(total usable value) <= 2,000,000, or meet-in-the-middle when
    n <= 30. The rules guarantee every case meets at least one bound; a
    Pareto-frontier search is kept as a safety fallback.
The two DPs run their inner update as a list comprehension over zipped
slices (inline comparison, no per-element function call), which is what
keeps them inside the per-test caps on a grader that runs Python several
times slower than a laptop. Everything is deterministic:
no randomness, no time, no network, no I/O beyond the batch file.
"""

import glob
import os
import sys
from bisect import bisect_right
from itertools import accumulate

CAP_LIMIT = 2_000_000
INF = 10 ** 30


def cap_dp(items, W):
    """Max value with total weight <= W, by DP over capacities.

    dp[c] is the best value with weight at most c. For each item the
    update dp[w:] = max(dp[w:], dp[:-w] + v) is done elementwise with a
    list comprehension over zipped slices; the slices are copies of the
    old dp (evaluated before the assignment), so each item is used at
    most once.
    """
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [a if a >= b else b
                  for a, b in zip(dp[w:], (x + v for x in dp[: W + 1 - w]))]
    return dp[W]


def val_dp(items, W, total_v):
    """Max value with total weight <= W, by DP over values.

    dp[v] is the least weight achieving value exactly v (INF when
    unreachable). Same zipped-slice comprehension as cap_dp, with min.
    The answer is the largest v whose suffix-min weight (least weight
    for value >= v) fits in W, found by bisect on the suffix minima.
    """
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b else b
                  for a, b in zip(dp[v:], (x + w for x in dp[: total_v + 1 - v]))]
    suf = list(accumulate(dp[::-1], min))[::-1]
    return bisect_right(suf, W) - 1


def mitm(items, W):
    """Exact answer by meet in the middle (n <= 30).

    Split into two halves, list every subset sum of each half, prune
    the second half to its Pareto frontier (increasing weight, strictly
    increasing best value), then binary-search the best partner for
    every subset of the first half.
    """
    half = len(items) // 2
    first = items[:half]
    second = items[half:]
    sums_a = [(0, 0)]
    for w, v in first:
        sums_a += [(sw + w, sv + v) for sw, sv in sums_a]
    sums_b = [(0, 0)]
    for w, v in second:
        sums_b += [(sw + w, sv + v) for sw, sv in sums_b]
    sums_b.sort()
    bw = []
    bv = []
    best = -1
    for w, v in sums_b:
        if v > best:
            best = v
            bw.append(w)
            bv.append(v)
    ans = 0
    for w, v in sums_a:
        if w > W:
            continue
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            tot = v + bv[i]
            if tot > ans:
                ans = tot
    return ans


def pareto(items, W):
    """Exact answer by Pareto frontier (safety fallback).

    Keeps the list of (weight, value) pairs no other pair beats,
    sorted by weight with strictly increasing values. Correct for any
    input, used only if a case met none of the four bounds.
    """
    frontier = [(0, 0)]
    for w, v in items:
        new = [(fw + w, fv + v) for fw, fv in frontier if fw + w <= W]
        merged = []
        i = j = 0
        nf = len(frontier)
        nn = len(new)
        while i < nf or j < nn:
            if j >= nn or (i < nf and frontier[i][0] < new[j][0]):
                cand = frontier[i]
                i += 1
            elif i >= nf or (j < nn and new[j][0] < frontier[i][0]):
                cand = new[j]
                j += 1
            else:
                cand = frontier[i] if frontier[i][1] >= new[j][1] else new[j]
                i += 1
                j += 1
            if not merged or cand[1] > merged[-1][1]:
                merged.append(cand)
        frontier = merged
    return frontier[-1][1] if frontier else 0


def solve_case(items, W):
    """Exact maximum total value for one case."""
    usable = [(w, v) for (w, v) in items if w <= W and v > 0]
    n = len(usable)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    cap_work = None
    val_work = None
    if n * W <= CAP_LIMIT:
        cap_work = n * W
    if n * total_v <= CAP_LIMIT:
        val_work = n * total_v
    mitm_work = None
    if n <= 30:
        mitm_work = (1 << ((n + 1) // 2)) * 8
    best = None
    if cap_work is not None:
        best = ("cap", cap_work)
    if val_work is not None and (best is None or val_work < best[1]):
        best = ("val", val_work)
    if mitm_work is not None and (best is None or mitm_work < best[1]):
        best = ("mitm", mitm_work)
    if best is None:
        return pareto(usable, W)
    if best[0] == "cap":
        return cap_dp(usable, W)
    if best[0] == "val":
        return val_dp(usable, W, total_v)
    return mitm(usable, W)


def solve_all(data):
    """Solve every case in one batch; data is the raw input bytes."""
    nums = list(map(int, data.split()))
    if not nums:
        return []
    it = iter(nums)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            n = next(it)
            w = next(it)
        except StopIteration:
            break
        items = [(next(it), next(it)) for _ in range(n)]
        out.append(solve_case(items, w))
    return out


def main():
    in_files = sorted(glob.glob("/input/*.in"))
    if in_files:
        os.makedirs("/output", exist_ok=True)
        for path in in_files:
            with open(path, "rb") as fh:
                data = fh.read()
            answers = solve_all(data)
            stem = os.path.basename(path)[:-3]
            with open("/output/%s.out" % stem, "w", encoding="utf-8") as fh:
                fh.write("\n".join(map(str, answers)) + "\n")
    else:
        answers = solve_all(sys.stdin.buffer.read())
        sys.stdout.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
