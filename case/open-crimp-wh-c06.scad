// open-crimp — BOZZA per la SECONDA bilancia: cella WH-C06 "BX" (vedi cella-wh-c06-quote.svg).
// Derivata da open-crimp-slitta.scad: stessi componenti, slitta, filtro, piano e viti; cambia solo il contatto con la cella.
// Base BX: altezza riservata lato fili 2,5 mm (non una misura); verificare il massimo reale prima di chiudere.
// Slitta su una torretta del piano, levetta in una nicchia sul fianco +Y, punta a filo della superficie.
// Unità mm. X lungo la cella (-X = lato fori Ø6, dove la scatola si aggancia), Y traverso, Z alto.
// Forma a onda: alta sopra batteria + KCD11, scende morbida verso la coda con le due USB-C.
// Fissata alla cella solo dal lato -X (perni nei fori Ø6 + passaggio stretto): la zona che flette resta libera.
//
// Fissaggio dei componenti come la Crimpdeq (nessun adesivo, nessun contatto con la cella):
// - un PIANO (vassoio da 1,5 mm, pezzo a parte) sta 3 mm sopra il metallo, appoggiato su perni della base che
//   passano dai fori Ø6 e dalle tacche senza toccare la piastra, e su due bordini lungo le pareti;
// - i componenti stanno in tasche del piano (battute stampate, anche contro la spinta del cavo USB);
// - il coperchio li stringe dall'alto: spugna da 1 mm su batteria e ADS1220, 0,1 mm sulle prese USB-C.
// La forza resta nella plastica e scarica sui perni del lato fisso: la cella non sente niente.
//
// part: "all"      scatola chiusa sulla cella
//       "ghost"    scatola trasparente con piano, componenti, fili e spugne
//       "section"  sezione (sec_y)
//       "base" / "deck" / "lid" / "rondelle"  pezzi da stampare (base e piano senza supporti; coperchio: apertura sul piatto, supporti dentro)
//       "check"    collisioni di componenti, fili e cella con scatola e piano: deve risultare VUOTO
//       "check_fili" fili contro componenti e cella: deve risultare VUOTO
//       "check_montaggio" il coperchio si cala dall'alto senza urtare niente: deve risultare VUOTO
//       "check_pezzi" base, piano, rondelle e coperchio non si compenetrano: deve risultare VUOTO
//       vincoli: python3 case/check_vincoli.py <file>: stima geometrica del gioco, non prova di tenuta
//       "coupon" o "prova": prova di stampa (coda + nicchia della slitta + torretta): stampala prima della scatola intera
part  = "all";
label = "open-crimp";
usb_label = ["DATA", "bolt"];    // SuperMini (firmware e dati), TP4056 (ricarica: "bolt" = fulmine disegnato)
usb_label_size = 2.2;               // piccolini
$fn = 32;

// --- cella WH-C06 "BX" (misurata, verificata col modello MakerWorld) ---
cell = [133, 45, 4]; flank = 125.3;
cell_sag = (cell.x - flank)/2;       // simmetria delle bombature solo per la vista
hole_d = 16.34; hole_c = 7 + hole_d/2; // dal bordo del foro alla punta bombata: 7; asse Y centrale (14,33 al fianco)
slot = [6, 24.5]; t1 = cell_sag + 45.66;
slot_c = [t1 + slot.x/2, t1 + 1.5*slot.x + 22.22]; // dal primo taglio e dal ponte, non dalle tacche esterne
small_d = 6.2; small_pitch = (31.2 + 18.82)/2;
small_c = [t1 - 14.5 - small_d/2, (cell.y - small_pitch)/2];
half_d = 7.7;                        // coordinate solo per la vista: la base non usa i mezzifori
notch_left = [cell_sag + 18.84 + half_d/2, slot_c[1] - slot.x/2 - 47.3 - half_d/2];
notch_right = [slot_c[0] + slot.x/2 + 45.47 + half_d/2, cell.x - cell_sag - 20.8 - half_d/2];
res_top = 2.5; res_bot = 0.5;        // sopra: inviluppo di progetto, misurati almeno 1,5; sotto: misurati 0,5
res_top_xy = [57, 34, 22]; res_bot_xy = [66, 12, 12]; // centro dalla punta, lungo, largo (stime)

// --- componenti (inserzioni e disegni quotati, vedi HANDOFF "Misure componenti") ---
battery   = [32, 25, 10]; bat_r = 2; // 102530 con protezione (fili verso +X)
supermini = [22.52, 18, 1.0];        // PCB
tp4056    = [28, 17.3, 1.2];         // PCB
ads1220   = [20, 22, 1.6];           // PCB
usbc      = [7.35, 8.94, 3.26]; usb_out = 1.9; // presa USB-C: lunga, larga, alta; sporge oltre il PCB
// interruttore a slitta SS12D00G3 (Amazon.it B0BBMQJZQH, disegno quotato nell'inserzione)
sw_body = [8.5, 3.5, 3.5];           // lungo la corsa (X), profondità (Y), alto (Z)
sw_lever = [1.5, 3, 2.0];            // levetta: lato, lunghezza (G3 = 3; con G4 metti 4: la slitta rientra e la punta resta a filo), corsa
sw_pins = [3, 2.5, 3.7];             // numero, passo, lunghezza

// --- scatola ---
wall = 2.5; clear = 0.5;            // pareti 2,5 (prima 2): oggetto da zaino
box_from = small_c.x - 6.5;          // conserva l'asse X delle spine del vecchio deck rispetto alla scocca
in_L = 64;
in_W0 = max(cell.y + 2, 48);         // zona componenti: almeno 48 (batteria 25 + ADS1220 22 + giochi)
side_gap = 2;                        // in più per lato: ci stanno le torrette delle viti accanto alla cella
in_W = in_W0 + 2*side_gap;
L = in_L + 2*wall; W = in_W + 2*wall;
X0 = -L/2; X1 = L/2; xi0 = X0 + wall; xi1 = X1 - wall;
cx0    = X0 - box_from;              // estremo cella lato fori Ø6
z_cell = wall + res_bot + clear;     // faccia inferiore cella (sotto c'è il quadratino di resina), sulle spalle dei perni
plate_top = z_cell + cell.z;         // faccia superiore della cella
z_l1   = plate_top + res_top + clear;    // sotto del piano: 0,5 mm sopra la resina
split  = z_l1;                       // base | coperchio, alla quota del piano: le due fessure della cella stanno tutte
                                     // nella base e il bordo del coperchio è continuo (si stampa piatto, senza ponti)

// --- piano e serraggio ---
deck_t = 1.5; zd = z_l1 + deck_t;    // piano 1,5 (prima 1: con batteria e spugna si fletteva ~0,6 mm, sopra la cella ci sono 0,5)
pocket_h = 2.2; rib = 0.8; gap = 0.2; // battute stampate sul piano
foam = 1.0; foam_c = 0.3;            // 0,7 mm a montaggio nominale; verificare lo spessore sul pezzo reale, non forzare la LiPo
// prese USB-C: anche qui spugna. Il soffitto del coperchio è stampato sui supporti (errore 0,2-0,3):
// i 0,1 mm di precarico della Crimpdeq (coperchio stampato capovolto) qui non sarebbero affidabili.
ads_so = 7.0;                        // ADS1220 rialzato: sotto ci sta la basetta del filtro d'ingresso
rib_t = 1.2;                         // battute dell'ADS1220: alte 5-9 mm, a 0,8 oscillano in stampa
// filtro d'ingresso come la Crimpdeq V4, su millefori sotto l'ADS1220: 2x 1 kΩ, 10 nF + 2x 1 nF + 2x 22 pF C0G, 10 Ω + 1 µF
filt = [12.7, 12.7, 1.6]; filt_feet = 1.0; filt_comp = 4.0;   // millefori 5x5 fori, piedini, componenti SMD 1206 (vedi filtro-blueprint.png)
sm_boss = 0.2;                       // rialzo sotto la SuperMini: le due prese USB-C alla stessa quota

// --- posizioni componenti ---
bat_p = [xi0 + clear, -in_W0/2 + 0.3, zd];
// ADS1220 all'estremo -X, lontano (~20 mm) dall'antenna della SuperMini; il KCD11 sta in mezzo.
// La Crimpdeq V4 documenta che il BLE disturba gli ingressi dell'ADC.
ads_x = xi0 + 2;                                  // fuori dallo spigolo tondo della pianta
ads_p = [ads_x, in_W0/2 - ads1220.y - 0.3, zd + ads_so];
filt_p = [ads_x + 3, ads_p.y + 1.0, zd + filt_feet];  // sotto l'ADS1220, lato cella, accanto al foro dei fili
kcd_x = ads_x + ads1220.x + 0.35;                 // inizio della zona libera dopo l'ADS1220 (nome storico)
sw_xc = -0.5;                                     // centro della slitta, tra ADS1220 e SuperMini
sw_face = W/2 - sw_lever.y;                       // faccia della slitta (lato levetta): la punta finisce a filo
sw_z = zd;                                        // la slitta appoggia sul piano
sw_lz = sw_z + sw_body.z/2;                       // quota della levetta
sw_slot = sw_lever[2] + sw_lever.x + 0.4;          // fessura della levetta nel coperchio
sm_p  = [xi1 - supermini.x - 0.1,  2.8, zd + sm_boss];   // 0,1 dalla parete
tp_p  = [xi1 - tp4056.x - 0.1, -2.8 - tp4056.y, zd];
usb_top = tp_p.z + tp4056.z + usbc.z;
bat_wire = 3.7;                                   // varco fili batteria (angolo -Y, lato +X)

H_hi = bat_p.z + battery.z + foam - foam_c + wall; // gobba: batteria + spugna schiacciata
H_lo = usb_top + foam - foam_c + wall;            // coda: spugna sulle prese USB-C
x_b  = xi0 + 33.5; wave = 22;        // dove inizia la discesa e quanto è lunga
rt_hi = 4.5; rt_lo = 4.5; rb = 1.5;  // raggi spigoli sopra (gobba -> coda) e sotto
Rp = 5; r0 = 3; r1 = 1.2;              // raggi: pianta, testa -X, coda +X (piccolo: faccia piana per le USB)

// --- viti (come Crimpdeq): 4 autofilettanti M2 a testa svasata, da sotto, nelle torrette del coperchio ---
screw = [2.0, 1.6, 2.4, 4.0, 14];    // BX: M2x14 svasata, 3,5 mm di presa a split=10,5
boss_d = 4.0; boss_len = 3.6; boss_top = split + 6.5;  // torretta allungata lungo la parete: 1,8 mm di plastica attorno al preforo lungo X
assert(screw[4] >= split + 3 && screw[4] <= boss_top - 0.8 - 0.5, "Lunghezza vite BX: presa insufficiente o fine foro");
scr_xy = [for (x = [-1, 1], y = [-1, 1]) [x*(X1 - Rp - 3), y*(in_W0/2 - 0.1 + boss_d/2)]];  // 0,2 dai componenti, oltre il bordo cella

assert(sm_p.z + supermini.z + usbc.z == usb_top, "prese USB-C a quote diverse");
echo(str("Scatola: ", L, " x ", W, " mm, alta ", H_hi, " (gobba) -> ", H_lo, " (coda)"));
echo(str("Antenna SuperMini -> ADS1220: ", sm_p.x - (ads_x + ads1220.x), " mm; piano sopra la cella: ", z_l1 - plate_top, " mm"));

// ================= forma =================
function sstep(t) = let(u = max(0, min(1, t))) u*u*u*(u*(6*u - 15) + 10);  // S senza scatti di curvatura
function tw(x)    = sstep((x - x_b) / wave);
function cut(d, r) = d >= r ? 0 : r - sqrt(r*r - (r - d)*(r - d));
// sezione a x per guscio (o=0) o cavità (o=wall): [larghezza, quota superiore, raggio sopra]
function sec(x, o) = let(a = x - (X0 + o), b = (X1 - o) - x)
  [ W - 2*o - 2*cut(min(a, b), Rp - o),
    H_hi + (H_lo - H_hi)*tw(x) - o - cut(a, r0 - o) - cut(b, r1 - o),
    max(rt_hi + (rt_lo - rt_hi)*tw(x) - o, 0.4) ];
function arc(cy, cz, r, a0, a1, n) = [for (i = [0:n]) let(a = a0 + (a1 - a0)*i/n) [cy + r*cos(a), cz + r*sin(a)]];
// spigoli sotto smussati a 45° (si stampano puliti sul piatto), sopra arrotondati
function ring(w, z0, z1, rt, rb, n = 6) = concat(
  [for (i = [0:n]) let(t = i/n) [w/2 - rb + t*rb, z0 + t*rb]], arc( w/2 - rt, z1 - rt, rt,   0,  90, n),
  arc(-w/2 + rt, z1 - rt, rt,  90, 180, n), [for (i = [0:n]) let(t = i/n) [-w/2 + t*rb, z0 + rb - t*rb]]);
function xs(x0, x1, R, step = 1, ne = 10) = concat(
  [for (i = [0:ne-1]) x0 + R*(1 - cos(90*i/ne))],
  [for (x = [x0 + R : step : x1 - R]) x],
  [for (i = [ne-1:-1:0]) x1 - R*(1 - cos(90*i/ne))]);

// solido spazzato lungo X: anelli arrotondati con larghezza/altezza/raggio che cambiano con x
module sweep(o, z0, rb_) {
  X = xs(X0 + o, X1 - o, Rp - o);
  R = [for (x = X) let(s = sec(x, o)) [for (p = ring(s[0], z0, s[1], s[2], rb_)) [x, p[0], p[1]]]];
  n = len(R); m = len(R[0]);
  polyhedron([for (r = R) each r], concat(
    [[for (j = [0:m-1]) j]],
    [[for (j = [m-1:-1:0]) (n-1)*m + j]],
    [for (i = [0:n-2], j = [0:m-1]) each let(a = i*m + j, b = i*m + (j+1)%m, c = a + m, d = b + m) [[a, c, d], [a, d, b]]]));
}

// la nicchia della slitta deve stare tutta sul fianco dritto
niche = [11, 4.6, 1.0];              // nicchia sul fianco: lunga, alta, profonda
assert(sec(sw_xc + niche.x/2, 0)[1] - sec(sw_xc + niche.x/2, 0)[2] >= sw_lz + niche.y/2 + 0.5, "nicchia della slitta sulla curva");
assert(sw_face + sw_lever.y >= W/2 - 0.2 && sw_face + sw_lever.y <= W/2 + 0.2, "punta della levetta non a filo");

// ================= base: perni, colonnine, bordini (tutto cresce verso l'alto: stampa senza supporti) =================
peg_xy   = [for (s = [-1, 1]) [cx0 + small_c.x, s*(cell.y/2 - small_c.y)]];
deck_xy = [for (s = [-1, 1]) [X0 + 6.5, s*12.6]]; // interfaccia del deck WH-C06 esistente
assert(abs(cx0 + small_c.x - deck_xy[0].x) < 0.001 && abs(small_pitch/2 - abs(deck_xy[0].y)) < 0.11, "Disallineamento spine deck BX");
slot_bar = [2.6, 6];                 // gioco nominale 1,7 per lato nei tagli da 6
notch_xy = [for (i = [0, 1], y = [12, 18.5]) [cx0 + slot_c[i], (i == 0 ? 1 : -1)*y]];  // due per taglio, verso il lato aperto (fuori dalla resina)
module base_feats() {
  for (p = peg_xy) translate([p.x, p.y, wall - 0.01]) {
    cylinder(d = small_d + 3, h = z_cell - wall + 0.01);       // spalla: regge la cella
    cylinder(d = small_d - 0.3, h = z_l1 - 0.3 - wall);         // perno nel foro Ø6 (si ferma sotto il piano)
  }
  for (p = deck_xy) translate([p.x, p.y, wall - 0.01]) cylinder(d = 3, h = zd - wall - 0.05);
  for (p = notch_xy) translate([p.x - slot_bar.x/2, p.y - slot_bar.y/2, wall - 0.01])   // listelli nei tagli: non toccano la piastra
    cube([slot_bar.x, slot_bar.y, z_l1 - wall + 0.01]);
  // bordini sotto il piano: smusso a 45° sotto (si stampano senza supporti), a 1 mm dal bordo della cella
  difference() {
    for (m = [0, 1]) mirror([0, m, 0]) translate([X0 + Rp, 0, 0]) rotate([90, 0, 90]) linear_extrude(L - 2*Rp)
      polygon([[in_W/2 + 0.01, z_l1 - (in_W/2 - in_W0/2) - 0.6], [in_W/2 + 0.01, z_l1], [in_W0/2, z_l1], [in_W0/2, z_l1 - 0.6]]);   // arriva al bordo della base (= quota del piano)
    for (p = scr_xy) hull() for (dx = [-boss_len/2, boss_len/2]) translate([p.x + dx, p.y, split - 0.02]) cylinder(d = boss_d + 0.6, h = 10);
  }
  for (p = scr_xy) hull() for (dx = [-boss_len/2, boss_len/2]) translate([p.x + dx, p.y, 0]) cylinder(d = boss_d, h = split);  // colonne delle viti nella base (allungate come le torrette)
}

// ================= piano (pezzo a parte, stampato piatto) =================
cw_hole = [-11, 11.5, 6];
cw_exit = [-17, -11.5];   // dove i fili lasciano la resina (stima dalla foto, lato -Y verso i fori piccoli)
cw_cross_x = -14;         // dove attraversano sotto il piano (prima del primo taglio, che inizia a x = -9)   // foro per i fili della cella: corrono piatti sulla piastra fuori dalla resina fino a qui
usb_tooth = usbc.y;                  // larghezza del dente (la U è larga usbc.y + 0,5)
// i fori delle spine attraversano anche rialzi e battute: prima alcuni ci passavano sopra (ponte su un foro, supporti)
module deck() difference() {
  deck_raw();
  translate([cw_hole.x, cw_hole.y, z_l1 - 1]) cylinder(d = cw_hole.z, h = 30);   // foro dei fili della cella libero fino in cima
  for (p = deck_xy)  translate([p.x, p.y, z_l1 - 1]) cylinder(d = 3.3, h = 30);
}
module deck_raw() {
  // sotto la torretta della slitta il piano arriva fino alla sua faccia (prima la torretta sporgeva 0,3 mm nel vuoto)
  translate([sw_xc - (sw_body.x + 2.3)/2, sw_face - 2, z_l1]) cube([sw_body.x + 2.3, 2, deck_t]);
  difference() {
    translate([0, 0, z_l1]) linear_extrude(deck_t)
      offset(r = Rp - wall - 0.3) square([in_L - 2*(Rp - wall), in_W0 + 2 - 2*(Rp - wall)], center = true);
    for (p = scr_xy) hull() for (dx = [-boss_len/2, boss_len/2]) translate([p.x + dx, p.y, z_l1 - 1]) cylinder(d = boss_d + 1.6, h = deck_t + 2);   // giro attorno alle viti
    for (p = deck_xy)  translate([p.x, p.y, z_l1 - 1]) cylinder(d = 3.3, h = deck_t + 2);
    translate([cw_hole.x, cw_hole.y, z_l1 - 1]) cylinder(d = cw_hole.z, h = deck_t + 2);
    // scanalatura sotto il piano per la piattina dei fili della cella: escono dalla resina sul lato -Y (foto della WH-C06 aperta),
    // attraversano sotto il piano prima del primo taglio e salgono dal foro accanto all'ADS1220 (lato +Y)
    translate([cw_exit.x - 1.5, cw_exit.y - 1.6, z_l1 - 1]) cube([cw_cross_x - cw_exit.x + 3.1, 3.2, 1.5]);
    translate([cw_cross_x - 1.6, cw_exit.y - 1.6, z_l1 - 1]) cube([3.2, 12.5 + 1.6 - cw_exit.y + 1.6, 1.5]);
    translate([cw_cross_x - 1.6, 12.5 - 1.6, z_l1 - 1]) cube([cw_hole.x - cw_cross_x + 1.6, 3.2, 1.5]);
  }
  translate([0, 0, zd - 0.01]) {
    // batteria: battuta +X (varco fili all'angolo -Y) e +Y oltre l'ADS1220; -X e -Y sono le pareti
    translate([bat_p.x + battery.x + gap, bat_p.y + bat_wire, 0]) cube([rib, battery.y - bat_wire, pocket_h]);
    translate([kcd_x, bat_p.y + battery.y + gap, 0]) cube([bat_p.x + battery.x - kcd_x, rib, pocket_h]);
    // ADS1220: due rialzi (sotto passano i fili) e battuta -X; al +X fa da battuta il KCD11
    for (x = [ads_x + 0.5, ads_x + ads1220.x - 2.5]) translate([x, ads_p.y + 13, 0]) cube([2, 6, ads_so + 0.01]);
    for (x = [ads_x + 0.5]) translate([x, ads_p.y + 3, 0]) cube([2, 6, ads_so + 0.01]);   // rialzi anche sul lato -Y (prima appoggiata solo per metà), lontano dal foro dei fili
    // filtro: piedini agli angoli e due guide sui lati lunghi
    for (x = [0, filt.x - 1.5], y = [0, filt.y - 1.5]) translate([filt_p.x + x, filt_p.y + y, 0]) cube([1.5, 1.5, filt_feet + 0.01]);
    for (y = [-gap - rib, filt.y + gap]) translate([filt_p.x + 2, filt_p.y + y, 0]) cube([filt.x - 4, rib, filt_feet + filt.z + 0.5]);
    for (x = [-gap - rib, filt.x + gap]) translate([filt_p.x + x, filt_p.y + 1, 0]) cube([rib, 2, filt_feet + 0.6*filt.z]);   // fermi in X, bassi, lontani dal foro dei fili
    translate([ads_x - gap - rib_t, ads_p.y, 0]) cube([rib_t, ads1220.y - 1, ads_so + ads1220.z + 0.5]);
    // dentini al posto delle pareti (che ora sono più in là): batteria lato -Y, ADS1220 lato +Y
    for (x = [bat_p.x + 11.5, bat_p.x + 24]) translate([x, bat_p.y - gap - rib, 0]) cube([4, rib, pocket_h]);
    translate([ads_x + 10, ads_p.y + ads1220.y + gap, 0]) cube([6, rib, ads_so + ads1220.z + 0.5]);
    // ADS1220: battuta +X (prima la faceva il KCD11), sopra il foro dei fili
    translate([ads_x + ads1220.x + gap, ads_p.y + 14, 0]) cube([rib_t, ads1220.y - 14, ads_so + ads1220.z + 0.5]);
    // slitta: torretta con tasca aperta verso la parete e fessura per i pin
    translate([sw_xc, 0, 0]) difference() {
      translate([-sw_body.x/2 - 0.15 - 1, sw_face - sw_body.y - 1.2, 0]) cube([sw_body.x + 2.3, sw_body.y + 1.2, sw_body.z + 0.01]);
      translate([-sw_body.x/2 - 0.15, sw_face - sw_body.y - 0.1, 0.01]) cube([sw_body.x + 0.3, sw_body.y + 1, sw_body.z + 1]);
      translate([-(sw_pins[0] - 1)*sw_pins[1]/2 - 0.6, sw_face - sw_body.y - 2, 1.0]) cube([(sw_pins[0] - 1)*sw_pins[1] + 1.2, 3, sw_body.z]);
    }
    // SuperMini: rialzo e battuta contro la spinta del cavo USB; TP4056: battuta
    translate([sm_p.x, sm_p.y, 0]) cube([supermini.x, supermini.y, sm_boss + 0.01]);
    translate([sm_p.x - gap - rib, sm_p.y, 0]) cube([rib, supermini.y, pocket_h]);
    translate([tp_p.x - gap - rib, tp_p.y, 0]) cube([rib, tp4056.y, pocket_h]);
    // schede in coda: fermi laterali sul retro, contro la rotazione attorno alla presa USB-C (prima mancavano).
    // Lato esterno alti come le battute; nel corridoio dei fili un solo blocco basso per entrambe: i fili passano sopra.
    translate([sm_p.x, sm_p.y + supermini.y + gap, 0]) cube([lat_x, rib, pocket_h]);
    translate([tp_p.x + 0.5, tp_p.y - gap - rib, 0]) cube([lat_x, rib, pocket_h]);
    translate([tp_p.x + 0.5, tp_p.y + tp4056.y + gap, 0]) cube([sm_p.x + lat_x - tp_p.x - 0.5, sm_p.y - tp_p.y - tp4056.y - 2*gap, lat_lo]);
  }
  // dente sotto ogni presa USB-C: passa nella U del coperchio, chiude il buco e regge la presa quando infili il cavo
  for (b = [[sm_p, supermini], [tp_p, tp4056]]) translate([0, b[0].y + b[1].y/2 - usb_tooth/2, 0]) {
    translate([in_L/2 - 0.4, 0, z_l1]) cube([wall + 0.1, usb_tooth, deck_t]);
    translate([xi1 + 0.05, 0, zd - 0.01]) cube([wall - 0.35, usb_tooth, b[0].z + b[1].z - zd + 0.01]);
  }
}

// rondelle stampate (strati da 0,1: con 0,2 verrebbero 0,4 o 0,6; una metallica da 10 mm non entra, tocca la parete): sulla piastra attorno ai perni, il piano le preme e stringe la piastra
// contro le spalle dei perni, solo al lato fisso (come vite + rondella della scocca originale)
module washers() translate([0, 0, plate_top]) difference() {   // rondella doppia: una piastrina con due fori
  intersection() {   // tagliata a filo della parete di testa (prima due anelli larghi 0,6 mm in quel punto)
    hull() for (p = peg_xy) translate([p.x, p.y, 0]) cylinder(d = small_d + 3, h = z_l1 - plate_top);
    translate([peg_xy[0].x - small_d/2 + 1, -50, -1]) cube([100, 100, 10]);   // aperta a U verso la parete: prima restavano 0,6 mm
  }
  for (p = peg_xy) translate([p.x, p.y, -1]) cylinder(d = small_d + 0.4, h = z_l1 - plate_top + 2);
}

// ================= coperchio =================
ads_comp_top = ads_p.z + ads1220.z + 1.2;
ads_press = [[1.5, ads1220.x - 1.5, 16], [1.5, 1.5, 6]];   // tamponi a barretta sopra le due file di rialzi: [da x, a x, y] sulla scheda
// schede in coda: fermi laterali e tamponi sul retro (prima le teneva solo la presa USB-C e ruotavano attorno a lei)
lat_x = 3; lat_lo = 0.7;             // lunghezza dei fermi laterali; altezza del blocco basso nel corridoio dei fili
sm_top = sm_p.z + supermini.z + 1.5; tp_top = tp_p.z + tp4056.z + 1.6;   // sopra dei componenti, come in components()
press = [[sm_p.x + 11, sm_p.y + supermini.y/2, sm_top], [tp_p.x + 9, tp_p.y + tp4056.y/2, tp_top]];  // sul chip: lontano da antenna, LED e fili
press_d = 5;
assert(ads_comp_top + foam - foam_c <= H_hi - wall, "ADS1220 troppo alto per la gobba");
module lid_feats() {
  for (b = ads_press) intersection() {   // tamponi che stringono l'ADS1220 (con spugna), sopra i rialzi
    sweep(wall, wall, 0.5);
    hull() for (x = [b[0], b[1]]) translate([ads_x + x, ads_p.y + b[2], ads_comp_top + foam - foam_c]) cylinder(d = 4, h = 40);
  }
  // slitta: due battute dalla parete fino al corpo, ai lati della levetta; tampone con spugna sopra
  for (s = [-1, 1]) translate([sw_xc + (s < 0 ? -sw_body.x/2 : sw_slot/2 + 0.2), sw_face + 0.1, sw_z + 0.3])
    cube([sw_body.x/2 - sw_slot/2 - 0.2, in_W/2 - sw_face - 0.1 + 0.5, sw_body.z - 0.6]);
  intersection() {
    sweep(wall, wall, 0.5);
    translate([sw_xc, sw_face - sw_body.y/2, sw_z + sw_body.z + foam - foam_c]) cylinder(d = 3, h = 40);
  }
  for (p = press) intersection() {   // tamponi sul retro di SuperMini e TP4056 (con spugna)
    sweep(wall, wall, 0.5);
    translate([p.x, p.y, p.z + foam - foam_c]) cylinder(d = press_d, h = 40);
  }
  intersection() {   // torrette delle viti, dentro il guscio
    sweep(0, 0, rb);
    for (p = scr_xy) hull() for (dx = [-boss_len/2, boss_len/2]) translate([p.x + dx, p.y, split - 0.01]) cylinder(d = boss_d, h = boss_top - split + 0.01);
  }
}

// incastro sui fianchi dritti: linguetta della base dentro il coperchio, con cordolo a scatto
tg = [0.8, 2.2]; fit = 0.3;          // bordino di centraggio (come Crimpdeq): niente scatto, tengono le viti
tg_x = X1 - Rp - 3 - boss_d/2 - 1.5; // si ferma prima delle torrette
module tongue(e = 0) difference() { tongue_full(e); translate([sw_xc, 0, 0]) cube([niche.x + 2, 2*W, 40], center = true); }   // niente bordino sotto la nicchia
module tongue_full(e = 0) for (m = [0, 1]) mirror([0, m, 0]) {
  hull() {   // smusso in cima sul lato esterno: invito per il coperchio
    translate([-tg_x, in_W/2 - e, split - 0.01]) cube([2*tg_x, tg.x + 2*e, tg.y - 0.4 + e + 0.01]);
    translate([-tg_x, in_W/2 - e, split - 0.01]) cube([2*tg_x, tg.x - 0.4 + 2*e, tg.y + e + 0.01]);
  }
}
module stadium(w, h) hull() for (s = [-1, 1]) translate([0, s*(w - h)/2, 0]) rotate([0, 90, 0]) cylinder(d = h, h = 2*wall + 2, center = true);
// LED rosso di alimentazione (PWR) della SuperMini, accanto alla USB-C: fa da spia "acceso" (il firmware non usa il LED blu).
// Posizione dal disegno dell'inserzione: DA VERIFICARE sulla scheda vera.
led_xy = [sm_p.x + supermini.x - 5.4, sm_p.y + supermini.y - 3.1];
module screw_holes() for (p = scr_xy) translate([p.x, p.y, 0]) {
  translate([0, 0, -1]) cylinder(d = screw[2], h = split + 1.01);                       // passante nella base
  translate([0, 0, -0.01]) cylinder(d1 = screw[3] + 0.2, d2 = screw[2], h = (screw[3] + 0.2 - screw[2])/2);  // svasatura
  translate([0, 0, split - 0.5]) cylinder(d = screw[1], h = boss_top - 0.8 - split + 0.5);   // preforo nel coperchio
}   // da allineare al LED vero della SuperMini
// fulmine (il font non ha il simbolo): zig-zag alto ~1,5 volte il testo, punta verso la parte alta
module usb_mark(t) {
  if (t == "bolt") scale(usb_label_size*1.5) polygon([[0.16, 0.5], [-0.24, -0.04], [0.0, -0.04], [-0.16, -0.5], [0.24, 0.06], [0.0, 0.06]]);
  else text(t, size = usb_label_size, font = "Liberation Sans:style=Bold", halign = "center", valign = "center");
}
chg_led_dx = [9.5, 15];
function top_min(x, r) = min([for (d = [-r : r/4 : r]) sec(x + d, 0)[1]]);   // quota più bassa del sopra tra x-r e x+r
module cuts() {
  // cella: stretta al lato fisso (-X), larga al lato libero (+X)
  translate([X0 - 1, -(cell.y + 0.4)/2, z_cell - 0.2]) cube([wall + 2, cell.y + 0.4, split - z_cell + 0.21]);   // aperta in alto: la chiude il coperchio
  translate([xi1 - 1, -(cell.y + 1)/2, z_cell - 0.5]) cube([wall + 2, cell.y + 1, max(cell.z + 1, split - z_cell + 0.5) + 0.01]);
  // USB-C SuperMini e TP4056 nella coda
  // aperte verso il basso (a U): il coperchio si cala dall'alto anche con le prese che entrano nella parete (come Crimpdeq)
  for (b = [[sm_p, supermini], [tp_p, tp4056]]) hull() for (z = [b[0].z + b[1].z + usbc.z/2, split - 1])
    translate([X1 - wall/2, b[0].y + b[1].y/2, z]) stadium(usbc.y + 0.5, usbc.z + 0.4);
  // slitta: fessura per la levetta (corsa + lato + gioco) e nicchia sul fianco +Y
  translate([sw_xc - (sw_lever[2] + sw_lever.x + 0.4)/2, in_W/2 - 1.5, sw_lz - (sw_lever.x + 0.4)/2]) cube([sw_lever[2] + sw_lever.x + 0.4, wall + 3, sw_lever.x + 0.4]);
  translate([sw_xc, W/2 - niche.z, sw_lz]) rotate([-90, 0, 0]) linear_extrude(niche.z + 2)
    hull() {   // aperta in basso fino al bordo del coperchio: sotto la nicchia restavano 0,45 mm di parete
      for (s = [-1, 1]) translate([s*(niche.x - niche.y)/2, 0]) circle(d = niche.y);
      translate([-niche.x/2, sw_lz - split + 0.01 - 0.02]) square([niche.x, 0.02]);
    }
  // LED: foro cieco, chiuso da 0,4 mm di plastica (come Crimpdeq: fuori magnesite e polvere; coperchio chiaro)
  translate([led_xy.x, led_xy.y, H_lo - wall - 1]) cylinder(d = 2.5, h = top_min(led_xy.x, 1.25) - 0.4 - (H_lo - wall - 1));
  // LED di carica del TP4056 (rosso in carica, l'altro a carica finita): lungo il lato di OUT+, a ~9,5 e ~15 mm dalla USB
  // (disegno quotato dell'inserzione: DA VERIFICARE). Fori ciechi come la spia.
  for (dx = chg_led_dx) translate([tp_p.x + tp4056.x - dx, tp_p.y + 2.6, usb_top - 0.5]) cylinder(d = 2.5, h = top_min(tp_p.x + tp4056.x - dx, 1.25) - 0.4 - (usb_top - 0.5));
  // scritta sulla gobba
  translate([(X0 + r0 + x_b)/2, 0, H_hi - 0.4]) linear_extrude(1)
    text(label, size = 4.2, font = "Liberation Sans:style=Bold", halign = "center", valign = "center");
  // nomi delle prese USB-C, sul piano della coda sopra ciascuna presa, leggibili guardando la coda
  for (b = [[sm_p, supermini, usb_label[0]], [tp_p, tp4056, usb_label[1]]])
    translate([X1 - 4.5, b[0].y + b[1].y/2, sec(X1 - 4.5, 0)[1] - 0.4]) rotate([0, 0, 90]) linear_extrude(1)
      usb_mark(b[2]);
}
module shell() difference() { sweep(0, 0, rb); sweep(wall, wall, 0.5); }
module below() translate([-100, -100, -1]) cube([200, 200, split + 1]);
// attorno alle viti lo spigolo sotto resta vivo (niente smusso): la sede della testa svasata è completa
module screw_pads() for (p = scr_xy) intersection() {
  translate([p.x - boss_len/2 - 4, p.y > 0 ? p.y - 4 : -W/2 - 1, 0]) cube([boss_len + 8, W/2 - abs(p.y) + 5, rb + 0.2]);
  translate([0, 0, 0]) linear_extrude(rb + 0.2) offset(r = Rp) square([L - 2*Rp, W - 2*Rp], center = true);
}
// colonne delle viti nella base: verso la cella restavano 0,5 mm attorno al foro passante (in stampa una passata sola).
// Aperte a C da quel lato, sopra la sede della testa: la vite passa soltanto, la chiusura la fa la torretta del coperchio.
module screw_slots() for (p = scr_xy) translate([p.x - screw[2]/2, p.y > 0 ? p.y - boss_d : p.y, 1.6]) cube([screw[2], boss_d, split]);
module base() difference() { union() { intersection() { shell(); below(); } tongue(); base_feats(); screw_pads(); } cuts(); screw_holes(); screw_slots(); }
module lid_only_cuts()   // la levetta entra dal basso mentre il coperchio scende
  translate([sw_xc - (sw_lever[2] + sw_lever.x + 0.4)/2, in_W/2 - 0.5, split - 1]) cube([sw_lever[2] + sw_lever.x + 0.4, wall + 2, sw_lz - split + 1]);
module lid()  difference() { union() { shell(); lid_feats(); } below(); tongue(fit); cuts(); screw_holes(); lid_only_cuts(); }

// ================= cella e componenti =================
cell_R = (pow(cell.y/2, 2) + pow(cell_sag, 2))/(2*cell_sag);   // raggio della bombatura
module plate() translate([cx0, 0, z_cell]) {
  color("silver") difference() {
    hull() {   // due calotte, non l'intersezione dei cerchi (tagliava anche le punte)
      for (x = [cell_R, cell.x-cell_R]) intersection() {
        translate([x, 0, 0]) cylinder(r = cell_R, h = cell.z, $fn = 360);
        translate([x == cell_R ? 0 : cell.x-cell_sag, -cell.y/2, 0]) cube([cell_sag, cell.y, cell.z]);
      }
    }
    for (x = [hole_c, cell.x - hole_c]) translate([x, 0, -1]) cylinder(d = hole_d, h = cell.z + 2, $fn = 64);
    for (s = [-1, 1]) translate([small_c.x, s*(cell.y/2 - small_c.y), -1]) cylinder(d = small_d, h = cell.z + 2);
    for (i = [0,1], x = [notch_left[i], notch_right[i]]) translate([x, (1-2*i)*cell.y/2, -1]) cylinder(d = half_d, h = cell.z + 2);
    for (i = [0, 1]) let(s = i == 0 ? 1 : -1) hull() for (y = [s*(cell.y/2 + 1), s*(cell.y/2 - slot.y + slot.x/2)])
      translate([slot_c[i], y, -1]) cylinder(d = slot.x, h = cell.z + 2);
  }
  color("white") {
    difference() {   // la resina sta sul pieno: non copre i tagli
      translate([res_top_xy[0], 0, cell.z]) scale([res_top_xy[1]/2, res_top_xy[2]/2, 1]) cylinder(r = 1, h = max(res_top, 0.05));   // disegnata anche se a filo
      for (i = [0, 1]) translate([slot_c[i] - slot.x/2, i == 0 ? cell.y/2 - slot.y : -cell.y/2, cell.z - 1]) cube([slot.x, slot.y, res_top + 2]);
    }
    translate([res_bot_xy[0] - res_bot_xy[1]/2, -res_bot_xy[2]/2, -max(res_bot, 0.05)]) cube([res_bot_xy[1], res_bot_xy[2], max(res_bot, 0.05)]);
  }
}
module shadow() hull() { children(); translate([0, 0, -30]) children(); }   // pezzo + la sua ombra verso il basso
$sh = false;                                                                      // vero solo dentro check_montaggio
module shd() if ($sh) shadow() children(); else children();                  // ombra solo nel controllo di montaggio
module rbox(s, r) hull() for (x = [r, s.x - r], y = [r, s.y - r]) translate([x, y, 0]) cylinder(r = r, h = s.z);
module board(p, pcb, comp, usb = true) translate(p) {
  shd() cube(pcb);
  shd() translate([1, 1, pcb.z]) cube([pcb.x - 2 - (usb ? usbc.x : 0), pcb.y - 2, comp]);
  uz = usbc.z;
  if (usb) shd() translate([pcb.x + usb_out - usbc.x, pcb.y/2, pcb.z + uz/2]) // presa a stadio, come quella vera
    hull() for (s = [-1, 1]) translate([0, s*(usbc.y - uz)/2, 0]) rotate([0, 90, 0]) cylinder(d = uz, h = usbc.x);
}
module kcd() translate([sw_xc, sw_face, sw_z]) {   // (nome storico) interruttore a slitta SS12D00
  shd() translate([-sw_body.x/2, -sw_body.y, 0]) cube(sw_body);
  shd() translate([-sw_lever[2]/2 - sw_lever.x/2, -0.01, sw_body.z/2 - sw_lever.x/2]) cube([sw_lever.x, sw_lever.y + 0.01, sw_lever.x]);   // levetta (su una posizione)
  for (i = [0:sw_pins[0] - 1]) translate([-(sw_pins[0] - 1)*sw_pins[1]/2 + i*sw_pins[1] - 0.25, -sw_body.y - sw_pins[2], sw_body.z/2 - 0.15]) cube([0.5, sw_pins[2] + 0.01, 0.3]);
}
module components() {
  color("orange") translate(bat_p) rbox(battery, bat_r);
  color("royalblue") board(sm_p, supermini, 1.5);
  color("crimson")   board(tp_p, tp4056, 1.6);
  color("purple")    board(ads_p, ads1220, 1.2, usb = false);
  color("seagreen")  { translate(filt_p) cube(filt); translate([filt_p.x + 1, filt_p.y + 1, filt_p.z + filt.z]) cube([filt.x - 2, filt.y - 2, filt_comp]); }  // filtro
  color("#222") kcd();
}
module foams() color("white", 0.7) {   // spugna schiacciata (non nel controllo: è cedevole)
  translate([bat_p.x + 1, bat_p.y + 1, bat_p.z + battery.z]) cube([battery.x - 2, battery.y - 2, foam - foam_c]);
  for (b = ads_press) hull() for (x = [b[0], b[1]]) translate([ads_x + x, ads_p.y + b[2], ads_comp_top]) cylinder(d = 4, h = foam - foam_c);
  for (b = [[sm_p, supermini], [tp_p, tp4056]]) translate([b[0].x + b[1].x + usb_out - usbc.x, b[0].y + (b[1].y - usbc.y)/2 + 1, usb_top]) cube([usbc.x - usb_out - 0.5, usbc.y - 2, foam - foam_c]);
  for (p = press) translate(p) cylinder(d = press_d, h = foam - foam_c);
  translate([sw_xc, sw_face - sw_body.y/2, sw_z + sw_body.z]) cylinder(d = 3, h = foam - foam_c);
}
// --- fili: percorsi principali come tubi (silicone 26 AWG ~1,4; fasci intrecciati più grossi) ---
wire_d = 1.4;
module wire(p, d = wire_d) for (i = [0:len(p) - 2]) hull() { translate(p[i]) sphere(d = d, $fn = 12); translate(p[i+1]) sphere(d = d, $fn = 12); }
wires_dz = zd - 7.0;                 // i percorsi sono quelli della cella gru, col piano a 7,0
module wires() {
  color("gold") { wire([[cw_exit.x, cw_exit.y, plate_top + res_top + 0.45], [cw_cross_x, cw_exit.y, plate_top + res_top + 0.45], [cw_cross_x, 12.5, plate_top + res_top + 0.45], [cw_hole.x, 12.5, plate_top + res_top + 0.45]], 0.8); // piattina sotto il piano
                  wire([[-11, 11.8, plate_top + res_top + 1.3], [-11, 11.5, zd + 1.3], [-12.3, 10.5, zd + 3.4]], 2.5); } // su dal foro fino al filtro
  translate([0, 0, wires_dz]) wires_rest();
}
module wires_rest() {
  color("green")  { wire([[-8.5, 10, 13.5], [-2, 12, 13], [7, 1, 10.5], [12, 1, 9.3], [27, 1, 9.3]], 2.6); // ADS1220 -> SuperMini (7 fili)
                    wire([[14, 1, 9.3], [14, 3, 9.6]]); wire([[27, 1, 9.3], [27, 3, 9.6]]);
                    wire([[12, 1, 9.3], [14, 4, 11.2], [14, 20.6, 11.2], [14, 20.6, 10]]); }  // GPIO5: scavalca la SuperMini
  color("red")    { wire([[1.3, -22, 10.4], [2.2, -16, 10.6], [3.6, -12, 10.6], [4.2, -10, 10]]); // batteria -> TP4056 B+/B-
                    wire([[4.2, -7, 10], [1.9, -7, 10.4], [1.9, 3.5, 10.4], [sw_xc, sw_face - sw_body.y - sw_pins[2] - 0.8, sw_z + sw_body.z/2]]); // TP OUT+ -> slitta
                    wire([[-0.8, 14.5, 9.5], [4, 10, 11.5], [7, 0, 9.5], [27, 0, 9.5], [29, 3, 9.6]]); }    // diodo -> SuperMini 5V
  color("black")  wire([[4.2, -5, 10], [4.2, -2, 10.3], [8, -1, 9.5], [27, -1, 9.5], [29.5, 3, 9.6]]);           // TP OUT- -> SuperMini GND
  color("#555")   translate([-6, 14.5, 9.5]) rotate([0, 90, 0]) cylinder(d = 2.7, h = 5.2);    // diodo 1N5819, accanto alla slitta
}

// Ingombri individuali per la stima del gioco (check_vincoli.py).
vc = 0;
module comp(i) {   // 0 batteria, 1 SuperMini, 2 TP4056, 3 ADS1220, 4 interruttore, 5 cella (rispetto alla scatola), 6 filtro
  if (i == 0) translate(bat_p) rbox(battery, bat_r);
  if (i == 1) board(sm_p, supermini, 1.5);
  if (i == 2) board(tp_p, tp4056, 1.6);
  if (i == 3) board(ads_p, ads1220, 1.2, usb = false);
  if (i == 4) kcd();
  if (i == 5) plate();
  if (i == 6 && (is_undef(filtro) || filtro)) { translate(filt_p) cube(filt); translate([filt_p.x + 1, filt_p.y + 1, filt_p.z + filt.z]) cube([filt.x - 2, filt.y - 2, filt_comp]); }
}

shell_col = "#3a4046"; deck_col = "#c9cdd1";
sec_y = 0; // dove tagliare la sezione (Y)
echo(str("Altezza sulla piastra (min 0,5): piano ", z_l1 - plate_top, ", batteria ", bat_p.z - plate_top, ", SuperMini ", sm_p.z - plate_top,
          ", TP4056 ", tp_p.z - plate_top, ", ADS1220 ", ads_p.z - plate_top, ", slitta ", sw_z - plate_top));
if (part == "base") base();
else if (part == "deck") translate([0, 0, -z_l1]) deck();
else if (part == "rondelle") translate([0, 0, -plate_top]) washers();   // piastrina con due fori (rondella doppia), stampata piatta
else if (part == "lid") translate([0, 0, -split]) lid();   // stampa: apertura sul piatto, supporti ad albero dentro
else if (part == "check") render() intersection() {       // render(): anche con F5 calcolo esatto
  union() { base(); lid(); translate([0, 0, 0.02]) { deck(); washers(); } }
  union() { translate([0, 0, 0.03]) components(); wires(); translate([0, 0, 0.01]) plate(); }
}
else if (part == "coupon" || part == "prova") {   // prova di stampa: coda (USB-C, incastro, piano, colonnine nella tacca) e finestra del KCD11
  coupon_x = min(sm_p.x, tp_p.x) - gap - rib - 2;  // include anche battute, guide e tamponi dietro le schede
  intersection() { base(); translate([coupon_x, -50, -1]) cube([X1 - coupon_x + 1, 100, 50]); }
  translate([0, 60, -z_l1]) intersection() { deck(); translate([coupon_x, -50, -1]) cube([X1 - coupon_x + 1, 100, 50]); }
  translate([0, 120, -split]) intersection() { lid(); translate([coupon_x, -50, -1]) cube([X1 - coupon_x + 1, 100, 50]); }
  translate([-50, 120, -split]) intersection() { lid(); translate([sw_xc - niche.x/2 - 3, in_W/2 - 6, -1]) cube([niche.x + 6, 20, 50]); }
  translate([-50, 60, -z_l1]) intersection() { deck(); translate([sw_xc - 8, 14, -1]) cube([16, 20, 50]); }
}
else if (part == "check_montaggio") render() intersection() {   // il coperchio scende dall'alto: niente suo materiale sotto i componenti
  lid();
  union() {
    shadow() color("orange") translate(bat_p) rbox(battery, bat_r);
    board(sm_p, supermini, 1.5, $sh = true);
    board(tp_p, tp4056, 1.6, $sh = true);
    board(ads_p, ads1220, 1.2, usb = false, $sh = true);
    kcd($sh = true);   // slitta: sta sul piano, la levetta entra dal basso
    translate([0, 0, 0.01]) { deck(); washers(); }
  }
}
else if (part == "check_pezzi") render() union() {   // i pezzi stampati non si compenetrano: deve risultare VUOTO
  intersection() { base(); lid(); }
  intersection() { base(); translate([0, 0, 0.02]) { deck(); washers(); } }
  intersection() { lid(); translate([0, 0, 0.02]) { deck(); washers(); } }
}
else if (part == "rigidi") { base(); lid(); deck(); washers(); }   // per check_vincoli.py
else if (part == "spugne") foams();                // per check_vincoli.py
else if (part == "comp") comp(vc);                // per check_vincoli.py
else if (part == "check_fili") render() intersection() {
  wires();
  union() { components(); translate([0, 0, 0.01]) plate(); }
}
else if (part == "ghost") { plate(); components(); wires(); foams(); color(deck_col) { deck(); washers(); } color(shell_col, 0.25) { base(); lid(); } }
else if (part == "section") difference() {
  union() { plate(); components(); wires(); foams(); color(deck_col) { deck(); washers(); } color(shell_col) { base(); lid(); } }
  translate([-100, sec_y, -1]) cube([200, 100, 50]);
}
else { plate(); color(shell_col) { base(); lid(); } color("#1d1f21") kcd(); }
