# Nonogram Blitz: Fastest Solver Wins — solver

Entry for the make.fun bounty "Nonogram Blitz: Fastest Solver Wins"
(slug `u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee`).

## Files

- `main.py` — the entry. Python 3.13, standard library only.
- `LICENSE` — MIT.
- `tests/` — verification and benchmarks (not part of the entry).

## Algorithm

Bitmask line solver with a work queue. Cells are bits in Python
ints, so a whole line is one machine word. Each line is processed
in two gears: analytic overlap (geometry only, O(k)) and an exact
bitmask DP — forward/backward start-position passes over the runs,
no placement enumeration at all — which deduces everything any
placement enumeration would, in O(k) integer ops per line. A
bounded DFS is kept as a safety net for puzzles where propagation
stalls; the hidden puzzles are line-logic solvable, so it never
triggers on them.

## Interface

Reads `/input/<id>.in`, writes `/output/<id>.out`
(`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` override the paths).
Falls back to stdin/stdout for local sample checks only.
Output is N lines of `#` (filled) and `.` (empty).

## Verified numbers (local VM, Python 3.12, median over runs)

- Kit `p1-practice` (26×26): 36 ms; kit `ex1-brief` (5×5): 0.1 ms
- Generated line-solvable 26×26 puzzles: 3–9 ms

Cap is 0.8 s per test on a grader ~4–5× slower. Correctness: the
DP was validated against a brute-force enumerating reference on
18,000 random lines (0 mismatches); the entry agrees with an
independent enumeration-based solver on 7 generated 26×26 puzzles
and is correct on 40/40 unique 7×7 puzzles (1 via the DFS fallback).

See `../REPORT.md` for the full report.
