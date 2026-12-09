"""Generate hidden-like 26x26 puzzles, verify the entry against the
independent enumeration reference, and benchmark."""
import importlib.util, random, sys, time
sys.path.insert(0, "tests")
from reference_solver import solve_puzzle_ref
spec = importlib.util.spec_from_file_location("m", "main.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def clues_of(grid):
    n = len(grid)
    def runs(line):
        out = []
        cur = 0
        for v in line:
            if v:
                cur += 1
            elif cur:
                out.append(cur); cur = 0
        if cur:
            out.append(cur)
        return tuple(out)
    rc = [runs(row) for row in grid]
    cc = [runs([grid[r][c] for r in range(n)]) for c in range(n)]
    return rc, cc

def puzzle_text(grid):
    n = len(grid)
    rc, cc = clues_of(grid)
    lines = [str(n)]
    for cl in rc:
        lines.append(" ".join(map(str, cl)))
    for cl in cc:
        lines.append(" ".join(map(str, cl)))
    return ("\n".join(lines) + "\n").encode()

def grid_text(grid):
    return "\n".join("".join("#" if v else "." for v in row) for row in grid) + "\n"

def rand_grid(n, density, rng):
    # random blobs: random rectangles / runs for realistic clue structure
    g = [[0]*n for _ in range(n)]
    for _ in range(rng.randint(8, 16)):
        r0 = rng.randrange(n); c0 = rng.randrange(n)
        h = rng.randint(1, 6); w = rng.randint(1, 8)
        for r in range(r0, min(n, r0+h)):
            for c in range(c0, min(n, c0+w)):
                if rng.random() < density:
                    g[r][c] = 1
    return g

def main():
    rng = random.Random(20261209)
    n = 26
    cases = []
    # 1. random 26x26 at ~52-56% fill (hidden band), keep only those the
    #    reference solves by line logic alone (unique + line-solvable)
    made = 0
    tries = 0
    while made < 12 and tries < 400:
        tries += 1
        g = rand_grid(n, 0.55, rng)
        data = puzzle_text(g)
        ref = solve_puzzle_ref(data)
        if ref is None:
            continue
        if grid_text(g) != "\n".join(ref) + "\n":
            print("REFERENCE disagrees with generator grid?!"); return
        cases.append((f"rand26-{made}", data, grid_text(g)))
        made += 1
    # 2. two empty rows + two empty cols (~46% filled shape)
    g = rand_grid(n, 0.55, rng)
    for r in (3, 17):
        g[r] = [0]*n
    for c in (5, 21):
        for r in range(n):
            g[r][c] = 0
    data = puzzle_text(g)
    ref = solve_puzzle_ref(data)
    if ref is not None and grid_text(g) == "\n".join(ref) + "\n":
        cases.append(("empty-rows-cols", data, grid_text(g)))
    # 3. long runs (~59% filled): wide horizontal bars
    g = [[0]*n for _ in range(n)]
    for r in range(n):
        if rng.random() < 0.8:
            c0 = rng.randrange(0, 6); w = rng.randint(14, 22)
            for c in range(c0, min(n, c0+w)):
                g[r][c] = 1
    data = puzzle_text(g)
    ref = solve_puzzle_ref(data)
    if ref is not None and grid_text(g) == "\n".join(ref) + "\n":
        cases.append(("long-runs", data, grid_text(g)))
    print(f"generated {len(cases)} line-solvable cases")
    ok = 0
    for name, data, want in cases:
        got = m.solve_puzzle(data)
        ref = solve_puzzle_ref(data)
        ref_txt = "\n".join(ref) + "\n" if ref else None
        good = got == want and got == ref_txt
        ok += good
        ts = []
        for _ in range(7):
            t0 = time.perf_counter(); m.solve_puzzle(data); ts.append((time.perf_counter()-t0)*1000)
        ts.sort()
        print(f"{name}: {'PASS' if good else 'FAIL'}  median={ts[3]:.1f}ms min={ts[0]:.1f}ms")
    print(f"{ok}/{len(cases)} PASS")

if __name__ == "__main__":
    main()
