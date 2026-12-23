"""Where do the extremal witnesses of the 6-vertex table live?  (standard library only)

usage: python3 extremal_witnesses.py GEN44_BINARY GEN44_LOG NAMED_G6 > extremal_witnesses.log

NAMED_G6 is the output of named_graphs.py (P13, P17, P17-v, b16, in this order).
For every 6-vertex type H with 15 <= T_H <= 16 the witness printed by gen44 (a (4,4)-graph on
T_H - 1 vertices without induced H) is compared, up to isomorphism (canonical forms from
"gen44 cg6"), with all induced subgraphs of P17 and of b16 of the same order.  Also checks
that b16 is not P17 minus a vertex, and prints degree sequences.
"""
import itertools
import subprocess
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


def adj_g6(adj):
    n = len(adj)
    bits = [adj[i][j] for j in range(1, n) for i in range(j)]
    bits += [False] * (-len(bits) % 6)
    return chr(63 + n) + "".join(chr(63 + int("".join("1" if x else "0" for x in bits[k:k + 6]), 2))
                                 for k in range(0, len(bits), 6))


def canon_all(binary, g6s):
    out = subprocess.run([binary, "cg6"], input="\n".join(g6s) + "\n", capture_output=True, text=True, check=True)
    return out.stdout.split()


def deletions(adj, k):
    n = len(adj)
    for D in itertools.combinations(range(n), k):
        keep = [v for v in range(n) if v not in D]
        yield adj_g6([[adj[a][b] for b in keep] for a in keep])


def main():
    binary, genlog, named = sys.argv[1:4]
    G = [ln.strip() for ln in open(named) if ln.strip()]
    p13, p17, a16, b16 = G[0], G[1], G[2], G[3]   # a16 = P17 - v
    A17 = g6_adj(p17)
    c_a16, c_b16 = canon_all(binary, [a16, b16])
    c17m1 = set(canon_all(binary, list(deletions(A17, 1))))
    print("P17-v is P17 minus a vertex:", c_a16 in c17m1, "| b16 is P17 minus a vertex:", c_b16 in c17m1)
    for name, s in (("P13", p13), ("P17", p17), ("P17-v", a16), ("b16", b16)):
        A = g6_adj(s)
        print(name, "degrees", sorted((sum(r) for r in A), reverse=True), "edges", sum(map(sum, A)) // 2)
    B16 = g6_adj(b16)
    for line in open(genlog):
        f = line.split()
        if not f or f[0] != "T6":
            continue
        T = int(f[2])
        if not 15 <= T <= 16:
            continue
        wit = f[4]
        n = T - 1
        cw = canon_all(binary, [wit])[0]
        in17 = cw in set(canon_all(binary, list(deletions(A17, 17 - n))))
        inb = cw in set(canon_all(binary, list(deletions(B16, 16 - n))))
        W = g6_adj(wit)
        print("type %s T=%d witness %s degrees %s edges %d | induced in P17: %s, in b16: %s"
              % (f[1], T, wit, sorted((sum(r) for r in W), reverse=True),
                 sum(map(sum, W)) // 2, in17, inb))


if __name__ == "__main__":
    main()
