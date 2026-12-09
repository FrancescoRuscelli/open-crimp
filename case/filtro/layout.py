# Filtro d'ingresso (come Crimpdeq V4) su millefori 5x5, componenti SMD 1206 a cavallo di due piazzole.
# Una sola fonte di verità: il disegno e il controllo usano questi dati.
N = {  # (riga, colonna) -> nodo
 (0,0):'A0',(0,1):'A0',(0,2):'A0',(0,3):'SP',(0,4):'SP',
 (1,0):'G', (1,1):'G', (1,2):'A0',
 (2,0):'G', (2,1):'A1',(2,2):'A1',(2,3):'A1',
 (3,0):'G', (3,1):'EP',(3,2):'A1',(3,3):'SM',(3,4):'SM',
 (4,0):'G', (4,1):'EP',(4,2):'EP',(4,3):'V', (4,4):'V'}
COMP = [  # sigla, valore, piazzola a, piazzola b, nodi attesi
 ('R1','1 kΩ',(0,2),(0,3),{'A0','SP'}),
 ('Ca','1 nF + 22 pF',(0,1),(1,1),{'A0','G'}),
 ('C1','10 nF',(1,2),(2,2),{'A0','A1'}),
 ('Cb','1 nF + 22 pF',(2,1),(2,0),{'A1','G'}),
 ('R2','1 kΩ',(3,2),(3,3),{'A1','SM'}),
 ('C2','1 µF',(4,0),(4,1),{'G','EP'}),
 ('R3','10 Ω',(4,2),(4,3),{'EP','V'})]
BRIDGES = [((0,0),(0,1)),((0,1),(0,2)),((0,2),(1,2)),((0,3),(0,4)),
 ((1,0),(1,1)),((1,0),(2,0)),((2,0),(3,0)),((3,0),(4,0)),
 ((2,1),(2,2)),((2,2),(2,3)),((2,2),(3,2)),((3,3),(3,4)),
 ((3,1),(4,1)),((4,1),(4,2)),((4,3),(4,4))]
WIRES = {(0,0):'→ AIN0',(0,4):'S+ cella',(2,3):'→ AIN1',(3,0):'→ GND',
 (3,1):'E+ cella\ne filo → REFP0',(3,4):'S− cella',(4,4):'← 3V3'}

def check():
    adj=lambda a,b: abs(a[0]-b[0])+abs(a[1]-b[1])==1
    used={}
    for s,v,a,b,nodes in COMP:
        assert adj(a,b),s; assert {N[a],N[b]}==nodes,s
        for p in (a,b): assert p not in used,(s,p,used.get(p)); used[p]=s
        assert frozenset((a,b)) not in {frozenset(x) for x in BRIDGES},s
    for w in WIRES: assert w not in used,('filo su piazzola con componente',w)
    for a,b in BRIDGES: assert adj(a,b) and N[a]==N[b],(a,b)
    for n in set(N.values()):   # ogni nodo connesso dai ponticelli
        pads=[p for p in N if N[p]==n]; seen={pads[0]}; st=[pads[0]]
        while st:
            p=st.pop()
            for a,b in BRIDGES:
                for x,y in ((a,b),(b,a)):
                    if x==p and y not in seen: seen.add(y); st.append(y)
        assert seen==set(pads),(n,set(pads)-seen)
    for n in ['A0','A1','SP','SM','EP','V','G']: assert any(N[w]==n for w in WIRES),n
    # piazzole adiacenti di nodi diversi senza componente: nessun ponticello (già garantito), solo segnalate
    return used
if __name__=='__main__': check(); print('layout OK')
