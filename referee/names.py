# Codes of some named six-vertex graphs and whether P17 realises them (uses realised_p17_6.txt).
from classes import classes
cl,P=classes(6); idx={p:i for i,p in enumerate(P)}
m2c={}
for c,orb in cl:
    for r in orb: m2c[r]=c
real=set(int(l,16) for l in open("realised_p17_6.txt"))
def code(E):
    m=0
    for a,b in E: m|=1<<idx[tuple(sorted((a,b)))]
    return m2c[m]
G={"C6":[(0,1),(1,2),(2,3),(3,4),(4,5),(5,0)],"prism":[(0,1),(1,2),(0,2),(3,4),(4,5),(3,5),(0,3),(1,4),(2,5)],
"3K2":[(0,1),(2,3),(4,5)],"C4+K2":[(0,1),(1,2),(2,3),(3,0),(4,5)],"2K3":[(0,1),(1,2),(0,2),(3,4),(4,5),(3,5)],
"K33":[(a,b) for a in range(3) for b in range(3,6)],"P6":[(i,i+1) for i in range(5)],"E":[(0,1),(0,2),(0,5),(1,4),(2,3)]}
for k,E in G.items(): c=code(E); print(k,"%04x"%c,"realised by P17" if c in real else "omitted by P17")
