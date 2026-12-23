# Referee: an independent recomputation by SAT

A separate referee agent recomputed the table with a different method. It did not use the generator, the canonical form or the classifiers in `../code/`. Its programs and outputs are in this directory.

**Changes from the referee's originals.**
- Comments, identifiers and printed messages have been translated into English.
- Two large arrays in the C programs are now declared `static`.
- `p13.py` now reads Table 1 of the paper instead of the referee's copy of our internal notes.
- `sbtest.log`, `test_lex.log` and the other small logs were regenerated with the translated programs; their numbers are the referee's.
- `res6.tsv`, `res7.tsv`, `run6.log` and `run7.log` are the referee's original outputs.

The logic of the programs is otherwise unchanged.

## Method

For a class H and an order n, the question is whether some (4,4)-graph on n vertices has no induced H.

**Variables and clauses.**
- One variable per pair of vertices.
- Two clauses per 4-set, forbidding K4 and the independent 4-set.
- One clause per labelled copy of H on every k-subset.

**Symmetry breaking.** The constraint sb_ℓ of Codish, Miller, Prosser and Stuckey: for i < j, row i without columns i and j is lexicographically at most row j without those columns.

**Solver.** CaDiCaL 1.9.5, through python-sat.

**Six-vertex classes (52).** These are the classes realised by P17. For each one, the full encoding is solved for n = 12, 13, … until the first UNSAT. The last SAT model is the witness on T−1 vertices, and the UNSAT is the upper bound T. Each UNSAT took 1.5 to 37 s.

**Seven-vertex classes (116).** This uses lazy SAT (CEGAR):
- start from the (4,4) and sb_ℓ clauses;
- after each model, add the anti-H clauses of the copies of H found in it.

Every added clause belongs to the full encoding. So a model without copies of H is a witness, and UNSAT is a proof of impossibility.

**The other classes.** The remaining classes (104 and 928) are those omitted by P17, so T = 18 for them (Lemma 3 of the paper).

## Files

| File | What it does |
|---|---|
| `classes.py` | isomorphism classes on k vertices, with the encoding of the report (bit 0 = pair 01, code = least mask) |
| `p17.py` | P17 from scratch: no K4 and no independent 4-set; realises 52 six-vertex classes and omits 104; SHA-256 of the omitted list; code of C6; writes `realised_p17_6.txt` |
| `p17k7.c` | the 1044 seven-vertex classes and the 116 realised by P17 (`realised_p17_7.txt`) |
| `satth.py` | the full CNF encoding and the call to the solver |
| `lazy.py` | the lazy (CEGAR) version |
| `run6.py`, `run7.py` | the drivers for the 52 and the 116 classes; they write `res6.tsv` and `res7.tsv` |
| `res6.tsv`, `res7.tsv` | results: code, T, witness on T−1 vertices (graph6), and the solver log as "n:result:time" ("n:result:iterations:time" for 7 vertices) |
| `run6.log`, `run7.log` | the standard output of the two runs; same content as `res6.tsv` and `res7.tsv` |
| `verif.py` | the referee's own brute-force witness checker |
| `test_lex.py` | validates sb_ℓ: for n = 5 and 6, the number of SAT models equals the brute-force count of labelled (4,4)-graphs satisfying sb_ℓ (`test_lex.log`) |
| `sbtest.c` | checks over all graphs from geng with 5 ≤ n ≤ 9 that every class has a labelled copy satisfying sb_ℓ (`sbtest.log`) |
| `types67.c` | numbers of six- and seven-vertex classes induced by a graph. Used to check that the referee's 16-vertex witness for the four seven-vertex classes with T = 17 induces the same classes as b16 (76 and 240), while P17−v induces 52 and 116 (`types67.log`) |
| `p13.py` | the classes realised by P13, compared with the P13 column of Table 1 of the paper (`p13.log`) |
| `names.py` | codes of some named graphs and whether P17 realises them (`names.log`) |

## Findings

**Agreement.** All 52 + 116 values agree with the paper. The referee's checker accepts its own 168 witnesses and ours, and our checker accepts the referee's (`../logs/check_referee.log`). Lemmas 1–4 were checked.

**Two minor issues, both fixed.**
1. A column of an internal table was transcribed wrongly. Table 1 of the paper was always generated from the data and is correct; `p13.log` shows 0 discrepancies.
2. The survey of Radziszowski was cited in an outdated revision; it is now revision 18.

**Limits.**
- The UNSAT results rely on CaDiCaL and on the soundness of sb_ℓ. sb_ℓ is checked here for n ≤ 9; for larger n it rests on the theorem of Codish et al.
- No DRAT certificates were produced.
- Not checked by the referee: the column #ext (number of extremal graphs), the uniqueness of extremal graphs and related structural statements, and the internal count "982 of 1044". The paper marks these as coming from one method only.

## Running

- **Quick checks.** `../code/reproduce.sh` runs `p17.py`, `p17k7.c`, `p13.py`, `names.py` and `types67.c` (standard library and a C compiler only), and compares their outputs with the logs here.
- **The SAT computation.** `REFEREE_SAT=1 ../code/reproduce.sh` repeats it (`test_lex.py`, `run6.py`, `run7.py`) and checks that the values agree, in about 25 minutes. It needs python-sat and numpy; if they are not installed, the script uses `uv run --with python-sat --with numpy`.
