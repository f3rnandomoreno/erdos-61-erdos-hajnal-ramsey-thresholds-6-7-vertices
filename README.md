# The Erdős–Hajnal Ramsey thresholds T_H(4) for all graphs on six and seven vertices

By Fernando Moreno Ruiz, 23 December 2026. The paper is `paper.tex`, also compiled as `paper.pdf`.

## Result

T_H(4) is the least N such that every graph on N vertices with no induced copy of H contains K4 or an independent set of size 4. It is a finite, level-four version of the Erdős–Hajnal conjecture (Erdős Problem #61).

The working report of *Erdős Problem a Day* (https://erdosproblemaday.com/report/61) gave values for only part of the six-vertex table:
- it showed T_H(4) = 18 for the 104 graphs H on six vertices that are not induced in the Paley graph P17;
- it gave no value for the other 52.

This work completes the six-vertex table and computes the seven-vertex one.

| T_H(4) | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|
| graphs on 6 vertices (156) | 8 | 34 | 4 | 6 | 0 | 104 |
| graphs on 7 vertices (1044) | 0 | 20 | 40 | 52 | 4 | 928 |

- **Theorem 6 (computation).** Gives the full tables:
  - `tables/table6.tsv` and `tables/table7.tsv`;
  - in the paper, Table 1 (the 52 six-vertex graphs with T < 18), Table 2 (the 104 with T = 18) and Table 3 (the 116 seven-vertex graphs with T < 18).
- **Lemma 3 (proved, any H).** T_H(4) = 18 if and only if H is not an induced subgraph of P17. So the 52 graphs to which the report gives no value are exactly the six-vertex graphs induced in P17.
- **Lemma 4 (proved, any H with at most 16 vertices induced in P17).** T_H(4) = 17 if and only if H is not induced in b16, the (4,4)-graph on 16 vertices that is not P17 minus a vertex.
- **Corollary 5.** No six-vertex graph has T = 17. Exactly four seven-vertex graphs do.
- **Independent verification.** A referee recomputed every value by SAT, with symmetry breaking, and checked Lemmas 1–4 (`referee/`, paper §5.8).

This is a finite table. It says nothing about the Erdős–Hajnal exponent.

### Encoding of the graphs

A graph H on vertices 0..5 has 15 bits, one per pair, in the order 01, 02, 03, 04, 05, 12, 13, 14, 15, 23, 24, 25, 34, 35, 45. **Bit 0 is the pair 01.** The code of an isomorphism type is the least such integer over all relabellings, written in hexadecimal. This is the encoding of the report. For example:
- C6 = `0758`;
- P6 = `02b4`.

Seven-vertex graphs are encoded in the same way, with 21 bits and six hex digits. Witnesses are given in graph6.

## What is proof and what is computation

| Claim | Status | Where |
|---|---|---|
| T_H(4) = 18 ⇔ H not induced in P17 | proved from R(4,4) = 18 and the uniqueness of the (4,4)-graph on 17 vertices (both classical, and both reproduced by the computation) | paper §3, Lemma 3 |
| T_H(4) = 17 ⇔ b16 omits H (H ⊆ P17, \|H\| ≤ 16) | proved, using vertex-transitivity of P17 | paper §3, Lemma 4 |
| All values of T_H(4) for 6 and 7 vertices | exhaustive computation | paper §4–5; `logs/gen44.log`, `logs/classify*.log` |
| Lower bounds T_H(4) ≥ value | an explicit witness for each of the 168 graphs with T < 18, checked by brute force | `witnesses/`, `logs/check_witnesses.log` |
| Upper bounds T_H(4) ≤ value | every (4,4)-graph of that order contains H; relies on the completeness of the generation | `logs/gen44.log`, cross-checks below |
| Agreement with the report (104 codes, 32 "extra" codes, SHA-256 of the list) | computed independently | `logs/p17.log` |
| All 52 + 116 values below 18, and Lemmas 1–4 | confirmed independently by the referee: SAT (CaDiCaL via python-sat) with the symmetry breaking of Codish et al., plus its own P17 and witness checker | `referee/`, `logs/check_referee.log` |
| Structural observations on P13 and b16 | computed; confirmed by the referee | paper §6, items 1–3; `logs/analysis.log` |
| Number of extremal graphs (#ext), their uniqueness and properties; "982 of 1044" | from our enumeration only; not checked independently | paper §6, item 4, and §5.6; `logs/extremal_witnesses.log` |

## How the computation was checked

1. **Own generator.** `code/gen44.c` generates all (4,4)-graphs, order by order, with its own canonical form. It uses neither nauty nor any catalogue. It produces 3,432,184 graphs on 1–17 vertices and none on 18. The counts equal McKay's published list.
2. **Same sets of graphs in three sources.** For every order, the count and an order-independent fingerprint of the canonical forms agree between:
   - our generation;
   - McKay's catalogue, orders 8–17 (`logs/canon_mckay.log`);
   - nauty's `geng` with the pruning hook `code/prune44.c`, orders 1–17, 23 minutes (`logs/canon_geng.log`, `logs/geng_n17.log`).
3. **Two classifiers.** `code/classify6.c` and `code/classify7.c` were written separately, for a pilot run over McKay's catalogue. They give the same tables as `gen44`.
4. **Witnesses.** `code/check_witnesses.py` checks every witness by brute force, without using the classifiers or the canonical form.
5. **Internal consistency.** The tables are invariant under complementation. They respect heredity between 6 and 7 vertices. The value 18 occurs exactly for the graphs not induced in P17.
6. **Referee (SAT).** All values agree with an independent SAT computation. The referee's witnesses pass our checker, and ours pass the referee's. See `referee/README.md`.

## Reproducing

Requirements: a C compiler (`cc`) and `python3` (standard library only).

```
./code/reproduce.sh                  # about 2 minutes on one core
MCKAY=/dir ./code/reproduce.sh       # also compares with McKay's catalogue (about 1 more minute)
NAUTY=/dir ./code/reproduce.sh       # also regenerates everything with geng (about 25 more minutes)
REFEREE_SAT=1 ./code/reproduce.sh    # also repeats the referee's SAT computation (about 25 more minutes)
```

- **What the script does.** It compiles into `build/` and writes into `out/`. It compares every output byte for byte with the files in `logs/`, `tables/` and `witnesses/`, prints `ok` or `MISMATCH` for each step, and ends with `ALL CHECKS PASSED` or `SOME CHECKS FAILED`.
- **The `MCKAY=` option.** `/dir` must contain McKay's uncompressed files `r44_8.g6` … `r44_17.g6`, from https://users.cecs.anu.edu.au/~bdm/data/ramsey.html.
- **The `NAUTY=` option.** `/dir` must be a configured nauty source directory, where `nauty.h` exists. The script builds `geng` with `-DPRUNE=prune44`.
- **The `REFEREE_SAT=1` option.** It needs the Python packages python-sat and numpy. If `python3` cannot import them, the script uses `uv run --with python-sat --with numpy`.
- **Without the options.** The default run does not need the catalogue, nauty or python-sat. It still checks the referee's stored results against our tables and runs the referee's quick checks (P17, P13, named graphs).

## Files

- `paper.tex`, `paper.pdf`: the paper. Its tables were produced by `code/latex_tables.py`; the output is `tables/tables.tex`.
- `code/`:
  - `gen44.c`: generator, canonical form and tables. It also has the modes `canon`, `cg6` and `types`.
  - `classify6.c`, `classify7.c`: the second classifier.
  - `prune44.c`: the hook for `geng`.
  - `tables.py`: writes the tables and witness files.
  - `check_witnesses.py`: the brute-force check of the witnesses.
  - `p17.py`: the report's six-vertex claims.
  - `named_graphs.py`: writes P13, P17, P17 − v and b16.
  - `analyze.py`: the cross-checks and structure.
  - `extremal_witnesses.py`: where the extremal graphs live.
  - `named6.py`: the values for named graphs.
  - `latex_tables.py`: the LaTeX tables.
  - `check_referee.py`: compares the referee's values with ours and checks its witnesses.
  - `reproduce.sh`: runs everything.
- `tables/`:
  - `table6.tsv`, `table7.tsv`. Columns: code, T, edges, ω, α, edge list, number of extremal graphs, witness.
  - `tables.tex`.
- `witnesses/`:
  - `witnesses6.g6`, `witnesses7.g6`: one witness per graph with T < 18, indexed by `witnesses6.txt` and `witnesses7.txt`;
  - `named_graphs.g6`: P13, P17, P17 − v and b16.
- `logs/`: the expected outputs.
- `referee/`: the referee's programs, results and logs, with its own README.

## How this was produced

This work was produced with AI agents: Claude Opus 5.5 (Anthropic) in Claude Code, coordinating Claude subagents. A separate referee agent recomputed the table by SAT. Details are in §8 of the paper. The human author chose to publish the result and did not check the proofs or the computations by hand.

## License

The text is under CC BY 4.0 and the code under the MIT License; see `LICENSE`.
