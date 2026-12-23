"""Brute-force check of the lower-bound witnesses printed by gen44 (standard library only).

usage: python3 check_witnesses.py GEN44_LOG > check_witnesses.log

For every type H (6 or 7 vertices) with T_H < 18, the witness W printed by gen44 must
  * have T_H - 1 vertices,
  * contain no K4 and no independent 4-set (all 4-subsets are checked),
  * contain no induced copy of H: the orbit of H's code under all k! relabellings is built
    here from scratch, and every k-subset of W is tested against it.
This check does not use gen44's type tables or canonical form.
"""
import itertools
import sys


def g6_adj(s):
    n = ord(s[0]) - 63
    adj = [[False] * n for _ in range(n)]
    b = 0
    for j in range(1, n):
        for i in range(j):
            if (ord(s[1 + b // 6]) - 63) >> (5 - b % 6) & 1:
                adj[i][j] = adj[j][i] = True
            b += 1
    return adj


def orbit(code, k):
    P = [(i, j) for i in range(k) for j in range(i + 1, k)]
    E = [P[b] for b in range(len(P)) if code >> b & 1]
    idx = {p: b for b, p in enumerate(P)}
    out = set()
    for p in itertools.permutations(range(k)):
        m = 0
        for (i, j) in E:
            a, c = sorted((p[i], p[j]))
            m |= 1 << idx[(a, c)]
        out.add(m)
    return out


def main():
    rows = []
    for line in open(sys.argv[1]):
        f = line.split()
        if f and f[0] in ("T6", "T7") and int(f[2]) < 18:
            rows.append((6 if f[0] == "T6" else 7, int(f[1], 16), int(f[2]), f[4]))
    ok = 0
    for k, code, T, wit in rows:
        A = g6_adj(wit)
        n = len(A)
        good = n == T - 1
        for S in itertools.combinations(range(n), 4):
            e = sum(A[a][b] for a, b in itertools.combinations(S, 2))
            if e in (0, 6):
                good = False
                break
        orb = orbit(code, k)
        P = [(i, j) for i in range(k) for j in range(i + 1, k)]
        if good:
            for S in itertools.combinations(range(n), k):
                m = 0
                for b, (i, j) in enumerate(P):
                    if A[S[i]][S[j]]:
                        m |= 1 << b
                if m in orb:
                    good = False
                    break
        ok += good
        print("%d %0*x T=%d n=%d %s" % (k, 4 if k == 6 else 6, code, T, n, "OK" if good else "FAIL"))
    print("witnesses checked: %d, OK: %d" % (len(rows), ok))


if __name__ == "__main__":
    main()
