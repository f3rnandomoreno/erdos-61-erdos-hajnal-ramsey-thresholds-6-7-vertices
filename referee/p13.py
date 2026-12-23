# The six-vertex classes realised by the Paley graph P13 = Cay(Z13, {1,3,4,9,10,12}), compared with
# the P13 column of Table 1 of the paper (tables/tables.tex).
import itertools, sys
from classes import classes
cl,P=classes(6); m2c={}
for c,orb in cl:
    for r in orb: m2c[r]=c
Q={1,3,4,9,10,12}
f=set()
for S in itertools.combinations(range(13),6):
    m=0
    for t,(a,b) in enumerate(P):
        if (S[a]-S[b])%13 in Q: m|=1<<t
    f.add("%04x"%m2c[m])
print("P13 realises",len(f))
bad=rows=0
for l in open(sys.argv[1] if len(sys.argv)>1 else "../tables/tables.tex"):
    p=[x.strip() for x in l.split("&")]
    if len(p)==8 and p[0].isdigit():
        rows+=1; code=p[1][len("\\texttt{"):len("\\texttt{")+4]
        if (p[6]=="yes")!=(code in f): bad+=1; print("disagrees",code)
print("rows",rows,"discrepancies in the P13 column:",bad)
