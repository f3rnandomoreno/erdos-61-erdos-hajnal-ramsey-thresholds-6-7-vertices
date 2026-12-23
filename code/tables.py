"""Extract the full T_H(4) tables from the gen44 log into tab-separated files (standard library only).

usage: python3 tables.py GEN44_LOG TABLEDIR WITNESSDIR
writes TABLEDIR/table6.tsv and TABLEDIR/table7.tsv with columns:
code (least mask, bit 0 = pair 01, bits in the order 01,02,..), T_H(4), edges, omega, alpha,
edge list, number of H-free (4,4)-graphs on T_H(4)-1 vertices (only when T < 18), witness
(graph6, only when T < 18);
and WITNESSDIR/witnesses6.g6, witnesses7.g6 (the witnesses, one per line, in table order)
with WITNESSDIR/witnesses6.txt, witnesses7.txt giving "line code T order" for each.
"""
import itertools
import os
import sys


def info(code, k):
    P = [(i, j) for i in range(k) for j in range(i + 1, k)]
    E = [P[b] for b in range(len(P)) if code >> b & 1]
    S = set(E)

    def om(edgeset):
        return max(r for r in range(1, k + 1) for X in itertools.combinations(range(k), r)
                   if all(p in edgeset for p in itertools.combinations(X, 2)))
    comp = set(P) - S
    return E, om(S), om(comp)


def main():
    log, out, wdir = sys.argv[1], sys.argv[2], sys.argv[3]
    rows = {6: [], 7: []}
    for line in open(log):
        f = line.split()
        if f and f[0] in ("T6", "T7"):
            k = 6 if f[0] == "T6" else 7
            code, T, wit = int(f[1], 16), int(f[2]), f[4]
            if k == 6:
                n_free = int(f[6 + (T - 1) - 6]) if T < 18 else ""
            else:
                n_free = int(f[6]) if T < 18 else ""
            E, w, a = info(code, k)
            rows[k].append((code, T, len(E), w, a, E, n_free, wit if T < 18 else ""))
    for k in (6, 7):
        wg = open(os.path.join(wdir, "witnesses%d.g6" % k), "w")
        wi = open(os.path.join(wdir, "witnesses%d.txt" % k), "w")
        wi.write("line code T order\n")
        line = 0
        with open(os.path.join(out, "table%d.tsv" % k), "w") as fh:
            fh.write("code\tT\tedges\tomega\talpha\tedge_list\tfree_at_T-1\twitness_g6\n")
            for (code, T, e, w, a, E, nf, wit) in sorted(rows[k], key=lambda r: (r[1], r[2], r[0])):
                fh.write("%0*x\t%d\t%d\t%d\t%d\t%s\t%s\t%s\n" % (4 if k == 6 else 6, code, T, e, w, a,
                         " ".join("%d%d" % p for p in E), nf, wit))
                if wit:
                    line += 1
                    wg.write(wit + "\n")
                    wi.write("%d %0*x %d %d\n" % (line, 4 if k == 6 else 6, code, T, T - 1))
        wg.close()
        wi.close()


if __name__ == "__main__":
    main()
