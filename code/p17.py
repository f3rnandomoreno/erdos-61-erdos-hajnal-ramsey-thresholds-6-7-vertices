"""Independent check of the six-vertex claims of the EPD report for Erdős #61 (standard library only).

* Builds the Paley graph P17, checks omega = alpha = 3.
* Lists the 6-vertex types it omits as induced subgraphs, with the report's encoding
  (bits in the order 01,02,03,04,05,12,13,14,15,23,24,25,34,35,45; code = least integer
  over the 720 labellings, printed as 4 hex digits).
* Compares with the 32 "extra" codes printed in the report and recomputes the SHA-256
  of the sorted, space-separated list of the 104 omitted codes.
* Prints omega/alpha of every type, the prime types, and the 52 realised codes.
"""
import hashlib
import itertools
import sys

PAIRS = [(i, j) for i in range(6) for j in range(i + 1, 6)]
PIDX = {p: k for k, p in enumerate(PAIRS)}
PERMS = list(itertools.permutations(range(6)))
PMAP = [[PIDX[tuple(sorted((p[i], p[j])))] for (i, j) in PAIRS] for p in PERMS]


def code(mask):
    best = None
    for pm in PMAP:
        m2 = 0
        for b in range(15):
            if mask >> b & 1:
                m2 |= 1 << pm[b]
        if best is None or m2 < best:
            best = m2
    return best


def main():
    # canonical code of every mask, by orbits
    canon = [-1] * (1 << 15)
    for m in range(1 << 15):
        if canon[m] >= 0:
            continue
        orbit = set()
        for pm in PMAP:
            m2 = 0
            for b in range(15):
                if m >> b & 1:
                    m2 |= 1 << pm[b]
            orbit.add(m2)
        c = min(orbit)
        for x in orbit:
            canon[x] = c
    types = sorted(set(canon))
    print("six-vertex types:", len(types))

    Q = {1, 2, 4, 8, 9, 13, 15, 16}
    adj = [[(x - y) % 17 in Q for y in range(17)] for x in range(17)]
    assert all(((x - y) % 17 in Q) == ((y - x) % 17 in Q) for x in range(17) for y in range(17))
    k4 = sum(all(adj[a][b] for a, b in itertools.combinations(S, 2)) for S in itertools.combinations(range(17), 4))
    i4 = sum(not any(adj[a][b] for a, b in itertools.combinations(S, 2)) for S in itertools.combinations(range(17), 4))
    print("P17: K4 =", k4, " independent 4-sets =", i4)

    realised = set()
    for S in itertools.combinations(range(17), 6):
        m = 0
        for k, (i, j) in enumerate(PAIRS):
            if adj[S[i]][S[j]]:
                m |= 1 << k
        realised.add(canon[m])
    omitted = sorted(set(types) - realised)
    print("realised:", len(realised), " omitted:", len(omitted))

    def edges(m):
        return [PAIRS[k] for k in range(15) if m >> k & 1]

    def omega(m):
        E = set(edges(m))
        best = 1
        for r in range(2, 7):
            for S in itertools.combinations(range(6), r):
                if all(p in E for p in itertools.combinations(S, 2)):
                    best = r
        return best

    def alpha(m):
        return omega(((1 << 15) - 1) ^ m)

    def prime(m):
        E = set(edges(m))
        adjm = lambda a, b: (min(a, b), max(a, b)) in E
        for r in range(2, 6):
            for M in itertools.combinations(range(6), r):
                if all(all(adjm(x, a) for a in M) or not any(adjm(x, a) for a in M)
                       for x in range(6) if x not in M):
                    return False
        return True

    auto = [c for c in omitted if max(omega(c), alpha(c)) >= 4]
    extra = [c for c in omitted if max(omega(c), alpha(c)) <= 3]
    print("automatic omissions:", len(auto), " extra omissions:", len(extra))
    report_extra = ("0268 0278 028f 0290 0296 029f 02ee 02f8 0398 0399 039f 03ba 03be 03fe "
                    "06cf 06d5 06df 06f4 0758 075b 07dc 07de 07fe 0fdc 0fdd 0fdf "
                    "1711 1713 1717 19fe 1bbc 3dfe").split()
    mine = ["%04x" % c for c in extra]
    print("extra codes equal to the report's list:", sorted(mine) == sorted(report_extra))
    lst = sorted("%04x" % c for c in omitted)
    target = "7be9cf4fd1b062c513a57507f3c17e24c2d463cb7df63d0848fac8ed0d63ba00"
    for name, s in [("space", " ".join(lst)), ("space+nl", " ".join(lst) + "\n"),
                    ("upper", " ".join(x.upper() for x in lst))]:
        h = hashlib.sha256(s.encode()).hexdigest()
        print("sha256(%s) = %s %s" % (name, h, "MATCH" if h == target else ""))
    print("prime omitted:", " ".join("%04x" % c for c in omitted if prime(c)))
    dist = {}
    for c in omitted:
        dist[(omega(c), alpha(c))] = dist.get((omega(c), alpha(c)), 0) + 1
    print("(omega,alpha) distribution of omitted:", sorted(dist.items()))
    print("realised codes (52):", " ".join("%04x" % c for c in sorted(realised)))
    for c in sorted(realised):
        print("R %04x e=%d omega=%d alpha=%d prime=%s edges=%s" % (c, bin(c).count("1"), omega(c), alpha(c), prime(c), edges(c)))


if __name__ == "__main__":
    sys.exit(main())
