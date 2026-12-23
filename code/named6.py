"""T_H(4) of some named graphs on 6 vertices, read from table6.tsv (standard library only).

usage: python3 named6.py table6.tsv
"""
import itertools
import sys

P = [(i, j) for i in range(6) for j in range(i + 1, 6)]
IDX = {p: b for b, p in enumerate(P)}


def code(edges, comp=False):
    E = {tuple(sorted(e)) for e in edges}
    if comp:
        E = set(P) - E
    best = None
    for p in itertools.permutations(range(6)):
        m = 0
        for (i, j) in E:
            m |= 1 << IDX[tuple(sorted((p[i], p[j])))]
        best = m if best is None else min(best, m)
    return best


def path(vs):
    return [(vs[i], vs[i + 1]) for i in range(len(vs) - 1)]


NAMED = {
    "P6": path(range(6)),
    "C6": path(range(6)) + [(5, 0)],
    "P5+K1": path(range(5)),
    "P4+K2": path(range(4)) + [(4, 5)],
    "2P3": path([0, 1, 2]) + path([3, 4, 5]),
    "3K2": [(0, 1), (2, 3), (4, 5)],
    "C5+K1": path(range(5)) + [(4, 0)],
    "C4+K2": path(range(4)) + [(3, 0), (4, 5)],
    "2K3": [(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5)],
    "K3,3": [(i, j) for i in range(3) for j in range(3, 6)],
    "prism K3xK2": [(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5), (0, 3), (1, 4), (2, 5)],
    "E = spider S(1,2,2)": [(0, 1), (1, 2), (0, 3), (3, 4), (0, 5)],
    "Bird (bull + pendant at a horn)": [(0, 1), (0, 2), (1, 2), (0, 3), (1, 4), (3, 5)],
    "bull+K1": [(0, 1), (0, 2), (1, 2), (0, 3), (1, 4)],
    "net (triangle with 3 pendants)": [(0, 1), (0, 2), (1, 2), (0, 3), (1, 4), (2, 5)],
    "C5 + pendant": path(range(5)) + [(4, 0), (0, 5)],
    "domino": [(0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5)],
    "W5 (5-wheel)": path(range(5)) + [(4, 0)] + [(i, 5) for i in range(5)],
    "K_{1,5}": [(0, i) for i in range(1, 6)],
    "claw+K2": [(0, 1), (0, 2), (0, 3), (4, 5)],
    "house+K1": path(range(5)) + [(4, 0), (1, 4)],
    "C4 with pendants at adjacent vertices": path(range(4)) + [(3, 0), (0, 4), (1, 5)],
    "C4 with a hanging P3": path(range(4)) + [(3, 0), (0, 4), (4, 5)],
    "bowtie + pendant at a non-centre vertex": [(0, 1), (0, 2), (1, 2), (0, 3), (0, 4), (3, 4), (1, 5)],
    "diamond + pendants at adjacent deg-3/deg-2": [(0, 1), (0, 2), (0, 3), (1, 2), (2, 3), (0, 5), (1, 4)],
    "house + pendant at a base vertex": [(0, 2), (2, 1), (1, 4), (4, 0), (1, 3), (2, 3), (0, 5)],
}


def main():
    T = {}
    for line in open(sys.argv[1]):
        f = line.rstrip("\n").split("\t")
        if f[0] != "code":
            T[int(f[0], 16)] = int(f[1])
    for name, E in NAMED.items():
        c, cc = code(E), code(E, comp=True)
        print("%-42s code %04x  T=%d   complement %04x T=%d" % (name, c, T[c], cc, T[cc]))


if __name__ == "__main__":
    main()
