#!/bin/bash
# Reproduces every computation of the paper and compares each output with the expected
# files in logs/, tables/, witnesses/ and referee/.
#
#   ./code/reproduce.sh                      default run, about 2 minutes on one core
#   MCKAY=/dir ./code/reproduce.sh           also canonises McKay's catalogue of (4,4)-graphs
#                                            (files r44_8.g6 ... r44_17.g6 in /dir, uncompressed;
#                                            from https://users.cecs.anu.edu.au/~bdm/data/ramsey.html),
#                                            about 1 more minute
#   NAUTY=/dir ./code/reproduce.sh           also builds nauty's geng with the prune44 hook from a
#                                            configured nauty source directory and regenerates all
#                                            (4,4)-graphs with it, about 25 more minutes
#   REFEREE_SAT=1 ./code/reproduce.sh        also repeats the referee's SAT computation; needs the
#                                            python packages python-sat and numpy (if python3 cannot
#                                            import them, "uv run --with python-sat --with numpy" is
#                                            used; or set PYSAT to a suitable python command),
#                                            about 25 more minutes
#
# Requirements: a C compiler (cc) and python3 (standard library only).
# Output goes to out/ (binaries to build/).  Every step runs alone, at low priority.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
BUILD="build"; OUT="out"
mkdir -p "$BUILD" "$OUT/witnesses"
NICE="nice -n 15"
fail=0
check() {  # check NAME OUTPUT EXPECTED
  if cmp -s "$2" "$3"; then echo "  ok        $1"; else echo "  MISMATCH  $1 ($2 vs $3)"; fail=1; fi
}
SECONDS=0

echo "build"
cc -O3 -o "$BUILD/gen44" code/gen44.c
cc -O3 -o "$BUILD/classify6" code/classify6.c
cc -O3 -o "$BUILD/classify7" code/classify7.c

echo "1. generate all (4,4)-graphs (orders 1..18) and the tables, own canonical form, no nauty"
GEN44_DUMP="$OUT/all44.g6" $NICE "$BUILD/gen44" gen 18 > "$OUT/gen44.log" 2> "$OUT/gen44.err"
check gen44.log "$OUT/gen44.log" logs/gen44.log
check gen44.err "$OUT/gen44.err" logs/gen44.err

echo "2. second classifier on the generated graphs"
$NICE "$BUILD/classify6" < "$OUT/all44.g6" > "$OUT/classify6.log" 2>/dev/null
$NICE "$BUILD/classify7" < "$OUT/all44.g6" > "$OUT/classify7.log" 2>/dev/null
check classify6.log "$OUT/classify6.log" logs/classify6.log
check classify7.log "$OUT/classify7.log" logs/classify7.log

echo "3. tables and witnesses"
$NICE python3 -I code/tables.py "$OUT/gen44.log" "$OUT" "$OUT/witnesses"
for f in table6.tsv table7.tsv; do check "$f" "$OUT/$f" "tables/$f"; done
for f in witnesses6.g6 witnesses6.txt witnesses7.g6 witnesses7.txt; do check "$f" "$OUT/witnesses/$f" "witnesses/$f"; done

echo "4. brute-force check of the 168 witnesses (lower bounds)"
$NICE python3 -I code/check_witnesses.py "$OUT/gen44.log" > "$OUT/check_witnesses.log"
check check_witnesses.log "$OUT/check_witnesses.log" logs/check_witnesses.log

echo "5. P17 and the report's list of 104 types"
$NICE python3 -I code/p17.py > "$OUT/p17.log"
check p17.log "$OUT/p17.log" logs/p17.log

echo "6. named graphs P13, P17, P17-v, b16 and the types they induce"
$NICE python3 -I code/named_graphs.py "$BUILD/gen44" "$OUT/all44.g6" > "$OUT/witnesses/named_graphs.g6"
check named_graphs.g6 "$OUT/witnesses/named_graphs.g6" witnesses/named_graphs.g6
$NICE "$BUILD/gen44" types < "$OUT/witnesses/named_graphs.g6" > "$OUT/types_named_graphs.log"
check types_named_graphs.log "$OUT/types_named_graphs.log" logs/types_named_graphs.log

echo "7. cross-checks and structure"
$NICE python3 -I code/analyze.py "$OUT/gen44.log" "$OUT/classify6.log" "$OUT/classify7.log" "$OUT/types_named_graphs.log" > "$OUT/analysis.log"
check analysis.log "$OUT/analysis.log" logs/analysis.log
$NICE python3 -I code/extremal_witnesses.py "$BUILD/gen44" "$OUT/gen44.log" "$OUT/witnesses/named_graphs.g6" > "$OUT/extremal_witnesses.log"
check extremal_witnesses.log "$OUT/extremal_witnesses.log" logs/extremal_witnesses.log
$NICE python3 -I code/named6.py "$OUT/table6.tsv" > "$OUT/named6.log"
check named6.log "$OUT/named6.log" logs/named6.log

$NICE python3 -I code/latex_tables.py "$OUT/table6.tsv" "$OUT/table7.tsv" "$OUT/named6.log" "$OUT/types_named_graphs.log" > "$OUT/tables.tex"
check tables.tex "$OUT/tables.tex" tables/tables.tex

# counts and set fingerprints of the generation, in the format of "gen44 canon"
grep "^n=" "$OUT/gen44.log" | grep -v "count=0 " | sed 's/ not44=0//' > "$OUT/gen44_sets.txt"

echo "8. the referee's SAT results: same values as ours, and its witnesses pass our check"
$NICE python3 -I code/check_referee.py referee/res6.tsv referee/res7.tsv "$OUT/table6.tsv" "$OUT/table7.tsv" > "$OUT/check_referee.log"
check check_referee.log "$OUT/check_referee.log" logs/check_referee.log
RQ="$OUT/referee_quick"; rm -rf "$RQ"; mkdir -p "$RQ"
cp referee/*.py "$RQ/"
cc -O3 -o "$BUILD/p17k7" referee/p17k7.c
cc -O3 -o "$BUILD/types67" referee/types67.c
( cd "$RQ" && $NICE python3 p17.py > p17.log && $NICE python3 names.py > names.log \
    && $NICE python3 p13.py ../../tables/tables.tex > p13.log )
"$BUILD/p17k7" > "$RQ/realised_p17_7.txt" 2> /dev/null
( cat "$OUT/witnesses/named_graphs.g6"; awk -F'\t' '$2==17 {print $3}' referee/res7.tsv ) | $NICE "$BUILD/types67" > "$RQ/types67.log"
check "referee p17.log" "$RQ/p17.log" referee/p17.log
check "referee realised_p17_6.txt" "$RQ/realised_p17_6.txt" referee/realised_p17_6.txt
check "referee realised_p17_7.txt" "$RQ/realised_p17_7.txt" referee/realised_p17_7.txt
check "referee names.log" "$RQ/names.log" referee/names.log
check "referee p13.log" "$RQ/p13.log" referee/p13.log
check "referee types67.log" "$RQ/types67.log" referee/types67.log
if [ "$(sed -n 4p "$OUT/witnesses/named_graphs.g6" | "$BUILD/gen44" cg6)" = \
     "$(awk -F'\t' '$2==17 {print $3; exit}' referee/res7.tsv | "$BUILD/gen44" cg6)" ]; then
  echo "  ok        the referee's 16-vertex witness (value 17) is isomorphic to b16"
else echo "  MISMATCH  referee's 16-vertex witness vs b16"; fail=1; fi

if [ -n "${MCKAY:-}" ]; then
  echo "9. (optional) McKay's catalogue, orders 8..17: same sets of graphs?"
  for n in 8 9 10 11 12 13 14 15 16 17; do cat "$MCKAY/r44_$n.g6"; done | $NICE "$BUILD/gen44" canon > "$OUT/canon_mckay.log"
  check canon_mckay.log "$OUT/canon_mckay.log" logs/canon_mckay.log
  if diff <(grep -E "^n=(8|9|1[0-7]) " "$OUT/gen44_sets.txt") <(grep "^n=" "$OUT/canon_mckay.log") > /dev/null; then
    echo "  ok        catalogue = generated graphs (counts and fingerprints, n = 8..17)"
  else echo "  MISMATCH  catalogue vs generated graphs"; fail=1; fi
fi

if [ -n "${NAUTY:-}" ]; then
  echo "10. (optional) geng with the prune44 hook, orders 1..17: same sets of graphs?"
  N="$NAUTY"
  cc -O3 -o "$BUILD/geng44" -I"$N" -DMAXN=WORDSIZE -DWORDSIZE=32 -DPRUNE=prune44 "$N/geng.c" code/prune44.c \
     "$N/gtools.c" "$N/nauty.c" "$N/nautil.c" "$N/naugraph.c" "$N/schreier.c" "$N/naurng.c" 2> /dev/null
  rm -rf "$OUT/geng"; mkdir -p "$OUT/geng"
  ( cd "$OUT/geng" && LEVELS="$ROOT/$OUT/geng/r44_" $NICE "$ROOT/$BUILD/geng44" 17 > r44_17.g6 2> geng.err )
  for n in $(seq 1 17); do cat "$OUT/geng/r44_$n.g6"; done | $NICE "$BUILD/gen44" canon > "$OUT/canon_geng.log"
  check canon_geng.log "$OUT/canon_geng.log" logs/canon_geng.log
  if diff "$OUT/gen44_sets.txt" <(grep "^n=" "$OUT/canon_geng.log") > /dev/null; then
    echo "  ok        geng = generated graphs (counts and fingerprints, n = 1..17)"
  else echo "  MISMATCH  geng vs generated graphs"; fail=1; fi
fi

if [ "${REFEREE_SAT:-0}" = 1 ]; then
  echo "11. (optional) the referee's SAT computation (CaDiCaL via python-sat)"
  # PYSAT may be set to any command that runs a python with python-sat and numpy installed
  if [ -n "${PYSAT:-}" ]; then :
  elif python3 -c "import pysat, numpy" 2> /dev/null; then PYSAT="python3"
  elif command -v uv > /dev/null; then PYSAT="uv run --no-project --python 3.12 --with python-sat --with numpy python"
  else PYSAT=""; echo "  MISSING   python-sat and numpy (pip install python-sat numpy)"; fail=1; fi
  if [ -n "$PYSAT" ]; then
    RS="$OUT/referee_sat"; rm -rf "$RS"; mkdir -p "$RS"
    cp referee/*.py referee/realised_p17_6.txt referee/realised_p17_7.txt "$RS/"
    ( cd "$RS" && $NICE $PYSAT test_lex.py > test_lex.log && $NICE $PYSAT run6.py > /dev/null && $NICE $PYSAT run7.py > /dev/null )
    check "referee test_lex.log" "$RS/test_lex.log" referee/test_lex.log
    for k in 6 7; do
      if diff <(cut -f1,2 "$RS/res$k.tsv" | sort) <(cut -f1,2 "referee/res$k.tsv" | sort) > /dev/null; then
        echo "  ok        referee res$k.tsv: same classes and values"
      else echo "  MISMATCH  referee res$k.tsv"; fail=1; fi
    done
    $NICE python3 -I code/check_referee.py "$RS/res6.tsv" "$RS/res7.tsv" "$OUT/table6.tsv" "$OUT/table7.tsv" > "$RS/check.log"
    if grep -q "^problems: 0$" "$RS/check.log"; then echo "  ok        new SAT values = our tables, new witnesses pass our check"
    else echo "  MISMATCH  new SAT results"; fail=1; fi
  fi
fi

[ "${KEEP:-0}" = 1 ] || rm -f "$OUT/all44.g6"
echo "elapsed: ${SECONDS} s"
if [ $fail = 0 ]; then echo "ALL CHECKS PASSED"; else echo "SOME CHECKS FAILED"; exit 1; fi
