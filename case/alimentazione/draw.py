from PIL import Image, ImageDraw, ImageFont
f=lambda n,b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
W,H=1800,990; im=Image.new('RGB',(W,H),'#f4f7f6'); d=ImageDraw.Draw(im); ink='#193b40'
d.text((40,28),'Alimentazione · batteria, caricatore, interruttore, diodo',font=f(36,True),fill=ink)
d.text((40,80),'Da fare DOPO la prova al banco. Leggi le sigle stampate sulle tue schede: la posizione delle piazzole può cambiare.',font=f(21),fill=ink)
def box(x0,y0,x1,y1,fill,title,sub=None,tc='white'):
    d.rounded_rectangle((x0,y0,x1,y1),14,fill=fill,outline='#22343a',width=3)
    d.text(((x0+x1)/2,y0+28),title,font=f(24,True),fill=tc,anchor='mm')
    if sub: d.multiline_text(((x0+x1)/2,y0+62),sub,font=f(17),fill=tc,anchor='ma',align='center')
def pad(x,y,lab,side='r'):
    d.ellipse((x-11,y-11,x+11,y+11),fill='#e8c35a',outline='#7a5d10',width=2)
    d.text((x+(18 if side=='r' else -18),y),lab,font=f(20,True),fill='white',anchor='lm' if side=='r' else 'rm')
def wire(pts,c,w=7): d.line(pts,fill=c,width=w,joint='curve')
RED,BLK='#d23b33','#1d1d1d'
# LiPo
box(40,190,300,420,'#f2b263','LiPo 102530','700 mAh\nmax carica 1C = 0,7 A\nfili già presenti',tc='#4b2a05')
# TP4056
box(470,160,900,470,'#1e5aa8','TP4056 + protezione','')
d.rounded_rectangle((430,270,500,350),6,fill='#c8c8c8',outline='#444',width=2); d.text((465,310),'USB-C\nricarica',font=f(14,True),fill='#222',anchor='mm',align='center')
pB=(560,250); pBm=(560,390); pO=(840,250); pOm=(840,390)
pad(*pB,'B+'); pad(*pBm,'B−'); pad(*pO,'OUT+','l'); pad(*pOm,'OUT−','l')
d.rectangle((640,295,700,345),fill='#222'); d.text((670,320),'TP4056',font=f(13,True),fill='white',anchor='mm')
d.rectangle((710,300,736,316),fill='#c9a46a',outline='#5a4210'); d.text((723,290),'R3',font=f(15,True),fill='#ffd27f',anchor='mb')
d.text((685,440),'R3 (R_PROG): 1,2 kΩ “122” → 3,3 kΩ',font=f(17,True),fill='#ffd27f',anchor='mm')
# battery wires
wire([(300,260),(400,260),(400,250),(pB[0]-12,250)],RED); wire([(300,360),(400,360),(400,390),(pBm[0]-12,390)],BLK)
# KCD11
box(1010,150,1170,270,'#2e2e2e','KCD11','interruttore')
d.ellipse((1040,248,1056,264),fill='#e8c35a'); d.ellipse((1124,248,1140,264),fill='#e8c35a')
wire([(pO[0]+12,250),(950,250),(950,300),(1048,300),(1048,262)],RED)
# diode
dx,dy=1250,300
wire([(1132,262),(1132,300),(dx,300)],RED)
d.rectangle((dx,284,dx+110,316),fill='#222'); d.rectangle((dx+88,284,dx+100,316),fill='#ddd')
d.text((dx+55,262),'diodo 1N5819',font=f(18,True),fill=ink,anchor='mm')
d.text((dx+55,340),'riga verso la SuperMini',font=f(16),fill=ink,anchor='mm')
# SuperMini
box(1450,170,1760,520,'#111','SuperMini','vista lato pin')
pad(1490,290,'5V'); pad(1490,340,'G'); pad(1490,390,'3.3')
d.rounded_rectangle((1700,240,1780,320),6,fill='#c8c8c8',outline='#444',width=2); d.text((1740,280),'USB-C\ndati',font=f(14,True),fill='#222',anchor='mm',align='center')
wire([(dx+110,300),(1420,300),(1420,290),(1478,290)],RED)
wire([(pOm[0]+12,390),(1400,390),(1400,340),(1478,340)],BLK)
d.text((1170,410),'OUT− → G (non B−: la protezione resterebbe scavalcata)',font=f(17),fill=ink,anchor='mm')
d.text((1600,470),'da G e 3.3 partono anche\ni fili per l’ADS1220\n(schema prova al banco)',font=f(16),fill='white',anchor='mm',align='center')
# notes
y=580
notes=[('Perché il diodo','Sul SuperMini il piedino 5V è collegato direttamente alla presa USB. Senza diodo, con il cavo USB della SuperMini\ninserito e l’interruttore acceso, i 5 V finirebbero sull’uscita del caricatore e sulla batteria.'),
('Perché cambiare R3','Il TP4056 carica a 1 A; questa LiPo ammette al massimo 0,7 A (1C). Con 3,3 kΩ carica a circa 0,36 A.\nSi carica solo dalla presa del TP4056, con l’interruttore spento.'),
('Ordine delle saldature','1. R3 · 2. batteria su B+/B− (un filo alla volta) · 3. OUT+ e OUT− · 4. diodo e interruttore · 5. alla SuperMini per ultimi.')]
for t,s in notes:
    d.text((40,y),t,font=f(22,True),fill=ink); d.multiline_text((330,y),s,font=f(20),fill=ink,spacing=6); y+=110
d.text((40,y+10),'Mai mettere in corto i due fili della batteria: tagliali e saldali uno alla volta, ognuno con la sua guaina.',font=f(21,True),fill='#b3261e')
im.save('/home/francesco/open-crimp/case/cablaggio-alimentazione.png',optimize=True)
