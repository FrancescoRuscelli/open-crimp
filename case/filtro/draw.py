from PIL import Image, ImageDraw, ImageFont
from layout import N, COMP, BRIDGES, WIRES, check
check()
f=lambda n,b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',int(n*0.92))
BG,INK,CY,DIM='#0e2f55','#eaf3ff','#8fd8ff','#9fb8d6'
NC={'A0':'#ffb86b','A1':'#ff8fb1','SP':'#ffe08a','SM':'#d9b3ff','EP':'#8ff0b0','V':'#ff7b7b','G':'#9fb8d6'}
W,H=1900,1240; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
for x in range(0,W,40): d.line((x,0,x,H),fill='#123866')
for y in range(0,H,40): d.line((0,y,W,y),fill='#123866')
d.text((50,30),'OPEN-CRIMP · FILTRO D’INGRESSO',font=f(44,True),fill=INK)
d.text((50,88),'Copia del filtro Crimpdeq V4 · millefori 5 × 5 fori, passo 2,54 · componenti SMD 1206 tra due piazzole · vista dal lato rame',font=f(24),fill=DIM)
# --- vista dall'alto
s=36; P=2.54*s; ox,oy=330,250            # centro piazzola (0,0)
c=lambda rc:(ox+rc[1]*P, oy+rc[0]*P)
x0,y0=ox-P/2,oy-P/2; x1,y1=x0+5*P,y0+5*P
d.rectangle((x0,y0,x1,y1),outline=INK,width=4,fill='#163d6b')
for a,b in BRIDGES:
    (ax,ay),(bx,by)=c(a),c(b); d.line((ax,ay,bx,by),fill='#d8dde3',width=int(1.3*s))
for p,n in N.items():
    x,y=c(p); r=0.9*s; d.ellipse((x-r,y-r,x+r,y+r),fill=NC[n],outline=INK,width=2)
    r=0.5*s; d.ellipse((x-r,y-r,x+r,y+r),fill=BG)
for r_ in range(5):
    for c_ in range(5):
        if (r_,c_) not in N:
            x,y=c((r_,c_)); d.ellipse((x-.9*s,y-.9*s,x+.9*s,y+.9*s),outline='#5e7ea6',width=2); d.ellipse((x-.5*s,y-.5*s,x+.5*s,y+.5*s),fill=BG,outline='#5e7ea6')
for sig,val,a,b,_ in COMP:
    (ax,ay),(bx,by)=c(a),c(b); mx,my=(ax+bx)/2,(ay+by)/2; L,Wd=3.2*s/2,1.6*s/2
    box=(mx-L,my-Wd,mx+L,my+Wd) if ay==by else (mx-Wd,my-L,mx+Wd,my+L)
    d.rectangle(box,fill='#f4f1e8',outline='#1b1b1b',width=2)
    t=(box[0],box[1],box[0]+ (0.5*s if ay==by else 2*Wd), box[1]+(2*Wd if ay==by else 0.5*s))
    d.rectangle(t,fill='#b9b9b9'); t2=(box[2]-(0.5*s if ay==by else 2*Wd),box[3]-(2*Wd if ay==by else 0.5*s),box[2],box[3]); d.rectangle(t2,fill='#b9b9b9')
    d.text((mx,my),sig,font=f(22,True),fill='#14243a',anchor='mm')
# fili
for p,lab in WIRES.items():
    x,y=c(p); d.ellipse((x-9,y-9,x+9,y+9),fill=INK)
    if p[1]==0: tx,anc=x0-60,'rm'
    elif p[1]==4: tx,anc=x1+60,'lm'
    else: tx,anc=None,None
    if tx is None:   # pad interni: etichetta verso il bordo più vicino
        if p==(2,3): tx,ty,anc=x1+60,y,'lm'
        else: tx,ty,anc=x0-60,y+P*0.55,'rm'
    else: ty=y
    d.line((x,y,tx+(10 if anc=='rm' else -10),ty),fill=CY,width=3)
    d.multiline_text((tx,ty),lab,font=f(23,True),fill=CY,anchor=anc,align='right' if anc=='rm' else 'left')
# quote
def dim_h(xa,xb,y,txt):
    d.line((xa,y,xb,y),fill=INK,width=2)
    for x in (xa,xb): d.line((x,y-14,x,y+14),fill=INK,width=2)
    d.text(((xa+xb)/2,y-10),txt,font=f(22),fill=INK,anchor='mb')
def dim_v(x,ya,yb,txt):
    d.line((x,ya,x,yb),fill=INK,width=2)
    for y in (ya,yb): d.line((x-14,y,x+14,y),fill=INK,width=2)
    d.text((x+16,(ya+yb)/2),txt,font=f(22),fill=INK,anchor='lm')
dim_h(x0,x1,y0-40,'12,7 × 12,7 mm (5 × 5 fori)')
dim_h(ox,ox+P,y1+45,'passo 2,54')
d.text((x0,y1+80),'Piazzole: grigio = massa (GND); stesso colore = stesso nodo.\nStriscia chiara = ponticello di stagno. Pallino bianco = filo.',font=f(21),fill=DIM)
# --- vista laterale
sx,sy,sk=1080,250,24   # mm -> px
d.text((sx,sy-70),'VISTA LATERALE (sotto l’ADS1220)',font=f(28,True),fill=INK)
base=sy+380
def rect_mm(xa,za,xb,zb,**kw): d.rectangle((sx+xa*sk,base-zb*sk,sx+xb*sk,base-za*sk),**kw)
rect_mm(-2,-0.6,27,0,fill='#2b5287'); d.text((sx-2*sk,base+14),'piano stampato',font=f(20),fill=DIM,anchor='lt')
for xa in (0,11.2): rect_mm(xa,0,xa+1.5,1.0,fill='#2b5287',outline=INK)
rect_mm(0,1.0,12.7,2.6,fill='#1f6b4a',outline=INK,width=2)
rect_mm(1.0,2.6,4.2,3.7,fill='#f4f1e8'); rect_mm(5,2.6,8.2,3.7,fill='#f4f1e8'); rect_mm(5.3,3.7,7.9,4.6,fill='#f4f1e8',outline='#1b1b1b')
rect_mm(9,2.6,12.2,4.2,fill='#f4f1e8')
rect_mm(-1,7.0,19,8.6,fill='#6b3fa0',outline=INK,width=2); d.text((sx+9*sk,base-7.8*sk),'ADS1220 (rialzato 7 mm)',font=f(20,True),fill='white',anchor='mm')
def zdim(x,za,zb,t):
    X=sx+x*sk; d.line((X,base-za*sk,X,base-zb*sk),fill=CY,width=2)
    for z in (za,zb): d.line((X-10,base-z*sk,X+10,base-z*sk),fill=CY,width=2)
    d.text((X+14,base-(za+zb)/2*sk),t,font=f(20),fill=CY,anchor='lm')
zdim(21.5,0,1.0,'piedini 1,0'); zdim(21.5,1.0,2.6,'basetta 1,6'); zdim(21.5,2.6,4.6,'componenti ≤ 2,0')
zdim(-3,0,7.0,'7,0\nlibero'); 
d.text((sx+5*sk,base-5.2*sk),'22 pF sopra 1 nF',font=f(18),fill=DIM,anchor='mm')
d.text((sx,base+60),'Totale filtro: circa 4,6 mm su 7 disponibili (prima previsto fino a 6,6).',font=f(22),fill=INK)
# --- distinta e note
bx,by=1020,780
d.text((bx,by),'COMPONENTI (tutti 1206)',font=f(26,True),fill=INK)
rows=[('R1, R2','1 kΩ','resistenza, qualsiasi'),('R3','10 Ω','resistenza, qualsiasi'),('C1','10 nF','C0G / NP0'),('Ca, Cb','1 nF + 22 pF impilati','C0G / NP0, 22 pF sopra'),('C2','1 µF','X7R o X5R, ≥ 10 V'),('—','millefori 5 × 5 fori','rame su un lato')]
for i,(a,b,cc) in enumerate(rows):
    y=by+45+i*36; d.text((bx,y),a,font=f(21,True),fill=CY); d.text((bx+130,y),b,font=f(21),fill=INK); d.text((bx+420,y),cc,font=f(21),fill=DIM)
d.text((50,1050),'CON IL FILTRO IL CABLAGGIO CAMBIA',font=f(26,True),fill='#ffd27f')
d.multiline_text((50,1092),'S+, S−, E+ della cella vanno al filtro, non all’ADS1220.  E− resta su AIN3, con il ponticello REFN0 – AIN3.\n'
 'NON montare il ponticello AVDD → REFP0: REFP0 riceve il filo dal filtro (piazzola E+). Così i 10 Ω non vengono scavalcati.',font=f(22),fill=INK,spacing=8)
import os; im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','filtro-blueprint.png'),optimize=True)
