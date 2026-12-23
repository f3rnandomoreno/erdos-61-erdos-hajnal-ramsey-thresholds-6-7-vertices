"""Cross-checks and structural data for the T_H(4) tables (standard library only).

usage: python3 analyze.py GEN44_LOG CLASSIFY6_LOG CLASSIFY7_LOG TYPES_LOG > analysis.log

  GEN44_LOG      output of "gen44 gen 17"
  CLASSIFY*_LOG  output of classify6 / classify7 run on all (4,4)-graphs (second classifier;
                 these print the least 15/21-bit mask of each type in decimal, the same code
                 as gen44)
  TYPES_LOG      output of "gen44 types" on named_graphs.g6 (P13, P17, P17-v, b16, in order)

* compares the 6- and 7-vertex tables of the two classifiers;
* checks that every table is invariant under complementation (T_H = T_{complement of H});
* checks monotonicity: if H (6 vertices) is induced in H' (7 vertices) then T_H <= T_H';
* checks T = 18 exactly for the types not induced in P17 (6 and 7 vertices);
* for every 6-vertex type with T < 18: edges, degrees, omega, alpha, complement code,
  number of H-free (4,4)-graphs of each order, and whether H is induced in P13, P17 - v, b16.
"""
import itertools
import sys


def pairs(k):
    return [(i, j) for i in range(k) for j in range(i + 1, k)]


def perm_tables(k):
    P = pairs(k)
    idx = {p: b for b, p in enumerate(P)}
    nb = len(P)
    chunks = [(s, min(7, nb - s)) for s in range(0, nb, 7)]
    tabs = []
    for p in itertools.permutations(range(k)):
        pm = [idx[tuple(sorted((p[i], p[j])))] for (i, j) in P]
        t = []
        for (s, w) in chunks:
            row = [0] * (1 << w)
            for x in range(1 << w):
                m = 0
                for b in range(w):
                    if x >> b & 1:
                        m |= 1 << pm[s + b]
                row[x] = m
            t.append(row)
        tabs.append(t)
    return chunks, tabs


def make_code(k):
    chunks, tabs = perm_tables(k)

    def code(mask):
        best = None
        parts = [(mask >> s) & ((1 << w) - 1) for (s, w) in chunks]
        for t in tabs:
            m = 0
            for c, x in enumerate(parts):
                m |= t[c][x]
            if best is None or m < best:
                best = m
        return best
    return code


def read_gen(path):
    T6, T7, info6 = {}, {}, {}
    for line in open(path):
        f = line.split()
        if f and f[0] == "T6":
            c = int(f[1], 16)
            T6[c] = int(f[2])
            info6[c] = (f[4], [int(x) for x in f[6:]])
        elif f and f[0] == "T7":
            T7[int(f[1], 16)] = int(f[2])
    return T6, T7, info6


def read_classifier(path):
    T = {}
    started = False
    for line in open(path):
        if line.startswith("type("):
            started = True
            continue
        if started:
            a, b = line.split()
            T[int(a)] = int(b)
    return T


def g6_adj(s):
    n = ord(s[0]) - 63
    adj = [[False] * n for _ in range(n)]
    b = 0
    for j in range(1, n):
        for i in range(j):
            c = ord(s[1 + b // 6]) - 63
            if c >> (5 - b % 6) & 1:
                adj[i][j] = adj[j][i] = True
            b += 1
    return adj


def main():
    genlog, cl6, cl7, typlog = sys.argv[1:5]
    T6, T7, info6 = read_gen(genlog)
    P6, P7 = read_classifier(cl6), read_classifier(cl7)
    print("6-vertex types: gen44 %d, classify6 %d, identical tables: %s" % (len(T6), len(P6), T6 == P6))
    print("7-vertex types: gen44 %d, classify7 %d, identical tables: %s" % (len(T7), len(P7), T7 == P7))
    for name, T in (("6", T6), ("7", T7)):
        h = {}
        for v in T.values():
            h[v] = h.get(v, 0) + 1
        print("histogram %s-vertex:" % name, dict(sorted(h.items())))

    code6, code7 = make_code(6), make_code(7)
    full6, full7 = (1 << 15) - 1, (1 << 21) - 1
    bad6 = [c for c in T6 if T6[code6(c ^ full6)] != T6[c]]
    print("6-vertex table invariant under complement:", not bad6)
    bad7 = [c for c in T7 if T7[code7(c ^ full7)] != T7[c]]
    print("7-vertex table invariant under complement:", not bad7)

    P = pairs(6)

    def edges(c):
        return [P[b] for b in range(15) if c >> b & 1]

    def omega(c):
        E = set(edges(c))
        return max(r for r in range(1, 7) for S in itertools.combinations(range(6), r)
                   if all(p in E for p in itertools.combinations(S, 2)))

    graphs = []
    for line in open(typlog):
        f = line.split()
        i6 = f.index("six")
        i7 = f.index("seven")
        graphs.append((f[1], {int(x, 16) for x in f[i6 + 2:i7]}, {int(x, 16) for x in f[i7 + 2:]}))
    (_, in13, _), (_, in17, in17_7) = graphs[0], graphs[1]
    in16 = [g[1] for g in graphs[2:]]
    in16_7 = [g[2] for g in graphs[2:]]
    print("six-vertex types realised: P13 %d, P17 %d, P17-v %d, b16 %d"
          % (len(in13), len(in17), len(in16[0]), len(in16[1])))
    print("seven-vertex types realised: P17 %d, P17-v %d, b16 %d"
          % (len(in17_7), len(in16_7[0]), len(in16_7[1])))
    print("6: P17-v realises the same types as P17:", in16[0] == in17,
          "| b16 realises every type of P17:", in17 <= in16[1])
    print("7: P17-v realises the same types as P17:", in16_7[0] == in17_7,
          "| types of P17 missing in b16:", len(in17_7 - in16_7[1]))
    print("6: T=18 exactly for the types omitted by P17:",
          all((T6[c] == 18) == (c not in in17) for c in T6))
    print("7: T=18 exactly for the types omitted by P17:",
          all((T7[c] == 18) == (c not in in17_7) for c in T7))
    t17 = sorted(c for c in T7 if T7[c] == 17)
    print("7-vertex types with T=17:", " ".join("%06x" % c for c in t17),
          "| omitted by P17-v / b16:",
          [("y" if c not in in16_7[0] else "n") + ("y" if c not in in16_7[1] else "n") for c in t17])
    # monotonicity between the two tables
    P7 = pairs(7)
    idx6 = {p: b for b, p in enumerate(pairs(6))}
    viol, eq = 0, 0
    for c in T7:
        E = [P7[b] for b in range(21) if c >> b & 1]
        best = 0
        for v in range(7):
            rest = [u for u in range(7) if u != v]
            pos = {u: k for k, u in enumerate(rest)}
            m = 0
            for (i, j) in E:
                if v not in (i, j):
                    m |= 1 << idx6[(pos[i], pos[j])]
            best = max(best, T6[code6(m)])
        if T7[c] < best:
            viol += 1
        if T7[c] == best:
            eq += 1
    print("monotonicity T_H <= T_H' (H induced in H'): violations %d; T_H' = max over its 6-vertex subgraphs for %d of %d"
          % (viol, eq, len(T7)))
    low = sorted((c for c in T6 if T6[c] < 18), key=lambda c: (T6[c], bin(c).count("1"), c))
    print("6-vertex types with T<18 all realised by P17:", all(c in in17 for c in low),
          " every type realised by P17 has T<18:", all(T6[c] < 18 for c in in17))
    print("types with T=14 omitted by P13:", sum(1 for c in low if T6[c] == 14 and c not in in13),
          "of", sum(1 for c in low if T6[c] == 14))
    print("types with T<=13 omitted by P13:", sum(1 for c in low if T6[c] <= 13 and c not in in13))
    print("types with T>=15 omitted by P13:", sum(1 for c in low if T6[c] >= 15 and c not in in13))
    print()
    print("code T  e  degrees w a comp  inP13 in(P17-v,b16) #H-free (4,4)-graphs of order 6..17   witness")
    for c in low:
        E = edges(c)
        deg = sorted((sum(1 for e in E if v in e) for v in range(6)), reverse=True)
        comp = code6(c ^ full6)
        wit, cnt = info6[c]
        print("%04x %2d %2d %s %d %d %04x  %-5s %-10s %s %s" % (
            c, T6[c], len(E), "".join(map(str, deg)), omega(c), omega(c ^ full6), comp,
            c in in13, ",".join("y" if c in x else "n" for x in in16), cnt, wit))
    print()
    for c in low:
        print("%04x edges %s" % (c, " ".join("%d%d" % e for e in edges(c))))


if __name__ == "__main__":
    main()
