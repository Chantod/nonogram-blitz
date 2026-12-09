"""Independent slow reference solver for verification only (NOT the entry).

Same propagation structure as the entry, but the exact line gear is
placement enumeration (generate all placements of a clue, filter by the
known cells, AND/OR the survivors) instead of the entry's bitmask DP.
It is deliberately simple and obviously correct; it agrees with the
entry on every puzzle we test, and it is far too slow to submit.
"""
from collections import deque
from functools import reduce
from operator import and_, or_


def _gen_placements(runs, n, fill=0, empty=0):
    k = len(runs)
    if k == 0:
        return [0] if fill == 0 else []
    span = [0] * (k + 1)
    for i in range(k - 1, -1, -1):
        span[i] = span[i + 1] + runs[i] + (1 if i < k - 1 else 0)
    runmask = [((1 << L) - 1) for L in runs]
    out = []

    def rec(i, pos, mask):
        if i == k:
            if not (fill & ~mask):
                out.append(mask)
            return
        L = runs[i]
        last = n - span[i]
        rm = runmask[i]
        for p in range(pos, last + 1):
            m = rm << p
            if m & empty:
                continue
            if pos < p and (fill >> pos) & ((1 << (p - pos)) - 1):
                continue
            rec(i + 1, p + L + 1, mask | m)

    rec(0, 0, 0)
    return out


class RefSolver:
    def __init__(self, n, row_clues, col_clues):
        self.n = n
        self.full = (1 << n) - 1
        self.row_clues = row_clues
        self.col_clues = col_clues
        self.rf = [0] * n
        self.re = [0] * n
        self.cf = [0] * n
        self.ce = [0] * n
        self.cache = {}

    def _line(self, clue, fill, empty):
        """Exact forced cells by enumeration; (None,None) on contradiction."""
        pls = self.cache.get(clue)
        if pls is None:
            pls = _gen_placements(clue, self.n)
            self.cache[clue] = pls
        pls = [p for p in pls if p & empty == 0 and p & fill == fill]
        if not pls:
            return None, None
        ff = reduce(and_, pls, self.full)
        fe = self.full ^ reduce(or_, pls, 0)
        return ff, fe

    def _apply_row(self, r, nf, ne, queue, in_q):
        if nf & self.re[r] or ne & self.rf[r] or nf & ne:
            return False
        df = nf & ~self.rf[r]
        de = ne & ~self.re[r]
        if not df and not de:
            return True
        self.rf[r] = nf
        self.re[r] = ne
        ch = df | de
        while ch:
            bit = ch & -ch
            c = bit.bit_length() - 1
            ch ^= bit
            if df & bit:
                self.cf[c] |= 1 << r
            else:
                self.ce[c] |= 1 << r
            if not in_q[self.n + c]:
                in_q[self.n + c] = 1
                queue.append(self.n + c)
        return True

    def _apply_col(self, c, nf, ne, queue, in_q):
        if nf & self.ce[c] or ne & self.cf[c] or nf & ne:
            return False
        df = nf & ~self.cf[c]
        de = ne & ~self.ce[c]
        if not df and not de:
            return True
        self.cf[c] = nf
        self.ce[c] = ne
        ch = df | de
        while ch:
            bit = ch & -ch
            r = bit.bit_length() - 1
            ch ^= bit
            if df & bit:
                self.rf[r] |= 1 << c
            else:
                self.re[r] |= 1 << c
            if not in_q[r]:
                in_q[r] = 1
                queue.append(r)
        return True

    def _process(self, lid, queue, in_q):
        n = self.n
        if lid < n:
            r = lid
            if self.rf[r] | self.re[r] == self.full:
                return True
            res = self._line(self.row_clues[r], self.rf[r], self.re[r])
            if res is None:
                return False
            ff, fe = res
            return self._apply_row(r, self.rf[r] | ff, self.re[r] | fe,
                                   queue, in_q)
        c = lid - n
        if self.cf[c] | self.ce[c] == self.full:
            return True
        res = self._line(self.col_clues[c], self.cf[c], self.ce[c])
        if res is None:
            return False
        ff, fe = res
        return self._apply_col(c, self.cf[c] | ff, self.ce[c] | fe,
                               queue, in_q)

    def propagate(self):
        n = self.n
        queue = deque(range(2 * n))
        in_q = bytearray(2 * n)
        for i in range(2 * n):
            in_q[i] = 1
        while queue:
            lid = queue.popleft()
            in_q[lid] = 0
            if not self._process(lid, queue, in_q):
                return False
        return True

    def solved(self):
        return all((self.rf[r] | self.re[r]) == self.full
                   for r in range(self.n))

    def solve(self):
        if not self.propagate():
            return None
        if not self.solved():
            return None  # reference has no search; None = needs search
        return ["".join("#" if (self.rf[r] >> c) & 1 else "."
                        for c in range(self.n))
                for r in range(self.n)]


def solve_puzzle_ref(data):
    lines = data.split(b"\n")
    n = int(lines[0].split()[0])
    rc = []
    cc = []
    for i in range(1, n + 1):
        line = lines[i].strip() if i < len(lines) else b""
        rc.append(tuple(map(int, line.split())) if line else ())
    for i in range(n + 1, 2 * n + 1):
        line = lines[i].strip() if i < len(lines) else b""
        cc.append(tuple(map(int, line.split())) if line else ())
    return RefSolver(n, rc, cc).solve()
