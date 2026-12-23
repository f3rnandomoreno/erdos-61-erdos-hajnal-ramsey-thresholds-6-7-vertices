"""Write the four named (4,4)-graphs used in the paper, in graph6, in a fixed order:

    1. P13, the Paley graph of order 13;
    2. P17, the Paley graph of order 17;
    3. P17 - v (vertex 0 deleted);
    4. b16, the (4,4)-graph on 16 vertices that is not isomorphic to P17 - v.

usage: python3 named_graphs.py GEN44_BINARY ALL_GRAPHS_G6 > named_graphs.g6

ALL_GRAPHS_G6 is any graph6 file that contains the (4,4)-graphs on 16 vertices (for example
the dump written by "gen44 gen 17" with GEN44_DUMP set).  The script checks that there are
exactly two of them and that exactly one is isomorphic to P17 - v (canonical forms from
"gen44 cg6").  Standard library only.
"""
import subprocess
import sys


def paley(q):
    Q = {(x * x) % q for x in range(1, q)}
    return [[(x - y) % q in Q for y in range(q)] for x in range(q)]


def g6(adj):
    n = len(adj)
    bits = [adj[i][j] for j in range(1, n) for i in range(j)]
    bits += [False] * (-len(bits) % 6)
    return chr(63 + n) + "".join(chr(63 + int("".join("1" if b else "0" for b in bits[k:k + 6]), 2))
                                 for k in range(0, len(bits), 6))


def canon(binary, graphs):
    r = subprocess.run([binary, "cg6"], input="\n".join(graphs) + "\n",
                       capture_output=True, text=True, check=True)
    return r.stdout.split()


def main():
    binary, allg = sys.argv[1], sys.argv[2]
    sixteen = [ln.strip() for ln in open(allg) if ln[:1] == chr(63 + 16)]
    assert len(sixteen) == 2, "expected exactly two (4,4)-graphs on 16 vertices"
    p13, p17 = paley(13), paley(17)
    p17v = [row[1:] for row in p17[1:]]
    c = canon(binary, [g6(p17v)] + sixteen)
    match = [s for s, cs in zip(sixteen, c[1:]) if cs == c[0]]
    other = [s for s, cs in zip(sixteen, c[1:]) if cs != c[0]]
    assert len(match) == 1 and len(other) == 1, "exactly one 16-vertex graph must be P17 - v"
    for s in (g6(p13), g6(p17), g6(p17v), other[0]):
        print(s)


if __name__ == "__main__":
    main()
