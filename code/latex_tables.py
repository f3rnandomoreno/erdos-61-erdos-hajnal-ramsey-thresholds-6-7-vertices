"""Print the LaTeX tables of the paper from the data files (standard library only).

usage: python3 latex_tables.py tables/table6.tsv tables/table7.tsv logs/named6.log \
           logs/types_named_graphs.log > tables.tex

The tables in paper.tex were produced by this script and pasted in unchanged.
"""
import itertools
import sys

PAIRS6 = [(i, j) for i in range(6) for j in range(i + 1, 6)]
IDX6 = {p: b for b, p in enumerate(PAIRS6)}


def code6(mask):
    best = None
    for p in itertools.permutations(range(6)):
        m = 0
        for b, (i, j) in enumerate(PAIRS6):
            if mask >> b & 1:
                m |= 1 << IDX6[tuple(sorted((p[i], p[j])))]
        best = m if best is None or m < best else best
    return best


def complement_code(c):
    return "%04x" % code6(int(c, 16) ^ ((1 << 15) - 1))


def read_tsv(path):
    rows = []
    for line in open(path):
        f = line.rstrip("\n").split("\t")
        if f[0] == "code":
            continue
        rows.append(dict(code=f[0], T=int(f[1]), e=int(f[2]), w=int(f[3]), a=int(f[4]),
                         edges=f[5], ext=f[6], wit=f[7]))
    return rows


TEXNAME = {
    "P6": "$P_6$", "C6": "$C_6$", "P5+K1": "$P_5+K_1$", "P4+K2": "$P_4+K_2$", "2P3": "$2P_3$",
    "3K2": "$3K_2$", "C5+K1": "$C_5+K_1$", "C4+K2": "$C_4+K_2$", "2K3": "$2K_3$",
    "K3,3": "$K_{3,3}$", "prism K3xK2": "prism $K_3\\square K_2$",
    "E = spider S(1,2,2)": "$E$ (spider $S_{1,2,2}$)",
    "Bird (bull + pendant at a horn)": "Bird", "bull+K1": "bull${}+K_1$",
    "net (triangle with 3 pendants)": "net", "C5 + pendant": "$C_5$ + pendant",
    "domino": "domino", "W5 (5-wheel)": "wheel $W_5$", "K_{1,5}": "$K_{1,5}$",
    "claw+K2": "claw${}+K_2$", "house+K1": "house${}+K_1$",
    "C4 with pendants at adjacent vertices": "$C_4$ + 2 adjacent pendants",
    "C4 with a hanging P3": "$C_4$ + hanging $P_3$",
    "bowtie + pendant at a non-centre vertex": "bowtie + pendant",
    "diamond + pendants at adjacent deg-3/deg-2": "diamond + 2 pendants$^\\dagger$",
    "house + pendant at a base vertex": "house + pendant",
}


def main():
    t6, t7 = read_tsv(sys.argv[1]), read_tsv(sys.argv[2])
    names, comp = {}, {}
    for line in open(sys.argv[3]):
        name = line[:42].strip()
        f = line[42:].split()
        c, cc = f[1], f[4]
        names[c] = TEXNAME[name]
        comp[c] = cc
        comp[cc] = c
    for c, cc in list(comp.items()):
        if c not in names and cc in names:
            names[c] = "co-(" + names[cc] + ")" if (" " in names[cc] or "+" in names[cc]) else "co-" + names[cc]
    lines = [ln.split() for ln in open(sys.argv[4])]
    in13 = set(lines[0][lines[0].index("six") + 2:lines[0].index("seven")])

    print("% Table: the 52 six-vertex types with T < 18")
    print("\\begin{longtable}{@{}rlllcrcl@{}}")
    print("\\caption{The 52 graphs $H$ on six vertices with $T_H(4)<18$ (the graphs induced in $P_{17}$). "
          "Edges $ij$ join vertices $i$ and $j$. \\#ext is the number of $H$-free $(4,4)$-graphs on "
          "$T_H(4)-1$ vertices, up to isomorphism (from our enumeration only; not checked independently); $P_{13}$ says whether $H$ is induced in $P_{13}$; "
          "the last column is the code of $\\overline{H}$; co-$X$ denotes the complement of $X$. "
          "$^\\dagger$Pendant edges at a vertex of degree 3 and at an adjacent vertex of degree 2 of the diamond.}\\label{tab:six}\\\\")
    hdr = ("$T$ & code & edges & name & $\\omega,\\alpha$ & \\#ext & $P_{13}$ & $\\overline H$\\\\ \\hline")
    print(hdr)
    print("\\endfirsthead")
    print(hdr)
    print("\\endhead")
    for r in t6:
        if r["T"] >= 18:
            continue
        print("%d & \\texttt{%s} & \\texttt{%s} & %s & %d,%d & %s & %s & \\texttt{%s}\\\\" % (
            r["T"], r["code"], r["edges"], names.get(r["code"], ""), r["w"], r["a"], r["ext"],
            "yes" if r["code"] in in13 else "no", complement_code(r["code"])))
    print("\\end{longtable}")
    print()
    print("% Table: the 104 six-vertex types with T = 18, by (omega, alpha)")
    groups = {}
    for r in t6:
        if r["T"] == 18:
            groups.setdefault((r["w"], r["a"]), []).append(r["code"])
    print("\\begin{longtable}{@{}c>{\\raggedright\\arraybackslash}p{0.84\\textwidth}@{}}")
    print("\\caption{The 104 graphs $H$ on six vertices with $T_H(4)=18$ (the graphs not induced in "
          "$P_{17}$), grouped by $(\\omega(H),\\alpha(H))$. The 32 codes in bold have "
          "$\\omega,\\alpha\\le 3$; the other 72 contain $K_4$ or $\\overline{K_4}$.}\\label{tab:eighteen}\\\\")
    print("$(\\omega,\\alpha)$ & codes\\\\ \\hline")
    print("\\endfirsthead")
    print("$(\\omega,\\alpha)$ & codes\\\\ \\hline")
    print("\\endhead")
    for key in sorted(groups):
        bold = max(key) <= 3
        codes = ["\\textbf{\\texttt{%s}}" % c if bold else "\\texttt{%s}" % c for c in sorted(groups[key])]
        print("(%d,%d) & %s\\\\" % (key[0], key[1], " ".join(codes)))
    print("\\end{longtable}")
    print()
    print("% Table: the 116 seven-vertex types with T < 18, by T")
    by = {}
    for r in t7:
        if r["T"] < 18:
            by.setdefault(r["T"], []).append(r["code"])
    print("\\begin{longtable}{@{}c>{\\raggedright\\arraybackslash}p{0.86\\textwidth}@{}}")
    print("\\caption{The 116 graphs $H$ on seven vertices with $T_H(4)<18$ (six-digit codes, bit 0 = pair "
          "01, pairs in the order $01,02,\\dots,06,12,\\dots,56$). The other 928 have $T_H(4)=18$.}"
          "\\label{tab:seven}\\\\")
    print("$T$ & codes\\\\ \\hline")
    print("\\endfirsthead")
    print("$T$ & codes\\\\ \\hline")
    print("\\endhead")
    for T in sorted(by):
        print("%d & %s\\\\" % (T, " ".join("\\texttt{%s}" % c for c in sorted(by[T]))))
    print("\\end{longtable}")


if __name__ == "__main__":
    main()
