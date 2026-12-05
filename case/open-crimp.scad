// open-crimp — scatola per la cella della bilancia gru Amazon (misurata, vedi cella-quote.svg).
// Unità mm. X lungo la cella (-X = lato fori Ø6, dove la scatola si aggancia), Y traverso, Z alto.
// Forma a onda: alta sopra batteria + KCD11, scende morbida verso la coda con le due USB-C.
// Fissata alla cella solo dal lato -X (perni nei fori Ø6 + passaggio stretto): la zona che flette resta libera.
// Tutti i componenti sono APPESI AL COPERCHIO (VHB + nervature) e stanno ad almeno 0,5 mm dalla piastra:
// niente spinge sulla cella, quindi niente derive. Coperchio a incastro sui fianchi, niente viti esterne.
//
// part: "all"     scatola chiusa sulla cella
//       "ghost"   scatola trasparente con i componenti
//       "section" sezione a metà
//       "base" / "lid"  pezzi da stampare
//       "check"   collisioni componenti/cella con la scatola: deve risultare VUOTO
part  = "all";
label = "open-crimp";
$fn = 32;

// --- cella (misurata) ---
cell    = [133, 46, 3];
hole_d  = 16;  hole_c = 14;          // fori per il cordino
small_d = 6;   small_c = [30, 11.25]; // fori dei perni: dall'estremo, dal lato
notch_c = [48.5, 84.5]; notch = [12, 7.5]; // tacche a U (stima da foto)
gauge   = [50, 25];                  // ovale estensimetri, centrato, sopra e sotto

// --- componenti (inserzioni e disegni quotati, vedi HANDOFF "Misure componenti") ---
battery   = [32, 25, 10]; bat_r = 2; // 102530 con protezione (fili verso +X)
supermini = [22.52, 18, 1.0];        // PCB
tp4056    = [28, 17.3, 1.2];         // PCB
ads1220   = [20, 22, 1.6];           // PCB
usbc      = [7.35, 8.94, 3.26]; usb_out = 1.9; // presa USB-C: lunga, larga, alta; sporge oltre il PCB
kcd_cut   = [13.8, 9.0];             // KCD11: foro pannello (X, Z)
kcd_body  = [13.6, 16, 8.7];         // corpo + terminali dietro il pannello (X, profondità, Z)
kcd_bezel = [15.1, 1.5, 10.5];

// --- scatola ---
wall = 2; clear = 0.5;
box_from = 24;                       // dall'estremo cella: 2 mm dal foro Ø16 per il cordino
in_L = 64; in_W = cell.y + 2;
L = in_L + 2*wall; W = in_W + 2*wall;
X0 = -L/2; X1 = L/2; xi0 = X0 + wall; xi1 = X1 - wall;
cx0    = X0 - box_from;              // estremo cella lato fori Ø6
z_cell = wall + clear;               // faccia inferiore cella, appoggiata sulle spalle dei perni
split  = z_cell + cell.z;            // base | coperchio
z_l1   = split + clear;              // piano moduli

H_hi = 19;   H_lo = 13.5;            // gobba (batteria 10 + 1) e coda (USB-C 3.26 sul PCB)
x_b  = xi0 + 33.5; wave = 22;        // dove inizia la discesa e quanto è lunga
rt_hi = 2.5; rt_lo = 4.5; rb = 1.5;  // raggi spigoli sopra (gobba -> coda) e sotto
Rp = 5; r0 = 3; r1 = 2.5;            // raggi: pianta, testa -X, coda +X

// --- fissaggio: biadesivo VHB verso il soffitto + nervature ---
vhb = 1.0; rib = 1.1; gap = 0.2;
function ceil_at(x) = sec(x, wall)[1];   // quota del soffitto interno al centro

// --- posizioni componenti ---
bat_p = [xi0 + clear, -in_W/2 + 0.3, ceil_at(0) - vhb - battery.z];       // VHB sul lato superiore
// ADS1220 all'estremo -X, lontano (~20 mm) dall'antenna della SuperMini, sopra l'uscita dei fili della cella;
// il KCD11 sta in mezzo. La Crimpdeq V4 documenta che il BLE disturba gli ingressi dell'ADC.
ads_x = xi0 + 2;                                  // fuori dallo spigolo tondo della pianta
kcd_x = ads_x + ads1220.x + 0.35;                 // il KCD11 fa da battuta all'ADS1220
kcd_z = z_l1 + clear;
ads_top = min(ceil_at(ads_x), ceil_at(ads_x + ads1220.x)) - 0.2;           // tassello sotto il soffitto in discesa
ads_p = [ads_x, in_W/2 - ads1220.y - 0.3, ads_top - vhb - ads1220.z];     // capovolto: lato liscio sul VHB, componenti verso il basso
tail  = H_lo - wall;                                                       // soffitto piano della coda
sm_p  = [xi1 - supermini.x,  2.8, tail - vhb - usbc.z - supermini.z];    // VHB sulla presa USB-C
tp_p  = [xi1 - tp4056.x, -2.8 - tp4056.y, tail - vhb - usbc.z - tp4056.z];
bat_wire = 3.7;                                                            // varco fili batteria (angolo -Y, lato +X)

echo(str("Scatola: ", L, " x ", W, " mm, alta ", H_hi, " (gobba) -> ", H_lo, " (coda)"));
kcd_bezel_x1 = kcd_x + kcd_cut.x + (kcd_bezel.x - kcd_cut.x)/2;   // la cornice deve stare tutta sul fianco dritto
assert(sec(kcd_bezel_x1, 0)[1] - sec(kcd_bezel_x1, 0)[2] >= kcd_z + kcd_cut.y/2 + kcd_bezel.z/2, "cornice KCD11 sulla curva");
echo(str("Antenna SuperMini -> ADS1220: ", sm_p.x - (ads_x + ads1220.x), " mm"));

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
function ring(w, z0, z1, rt, rb, n = 6) = concat(
  arc( w/2 - rb, z0 + rb, rb, -90,   0, n), arc( w/2 - rt, z1 - rt, rt,   0,  90, n),
  arc(-w/2 + rt, z1 - rt, rt,  90, 180, n), arc(-w/2 + rb, z0 + rb, rb, 180, 270, n));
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

// ================= pezzi =================
module pegs() for (s = [-1, 1]) translate([cx0 + small_c.x, s*(cell.y/2 - small_c.y), wall - 0.01]) {
  cylinder(d = small_d + 3, h = z_cell - wall + 0.01);   // spalla: regge la cella
  cylinder(d = small_d - 0.3, h = split - wall);          // perno nel foro Ø6
}
module body() union() { difference() { sweep(0, 0, rb); sweep(wall, wall, 0.5); } pegs(); }

// nervature e tasselli dal soffitto, tagliati sulla forma interna: finiscono da soli contro il soffitto
module mounts() intersection() {
  sweep(wall, wall, 0.5);
  union() {
    // batteria: battuta +X (parte alta, lascia il varco fili all'angolo -Y) e +Y (verso il KCD11)
    translate([bat_p.x + battery.x + gap, bat_p.y + bat_wire, bat_p.z + 5]) cube([rib, battery.y - bat_wire, 40]);
    translate([kcd_x, bat_p.y + battery.y + gap, bat_p.z + 3]) cube([bat_p.x + battery.x - kcd_x, rib, 40]);
    // ADS1220: battuta -X (al +X fa da battuta il KCD11) e tassello per il VHB tra le file di pin
    translate([ads_x - gap - rib, ads_p.y, ads_p.z - 0.5]) cube([rib, ads1220.y, 40]);
    translate([ads_x + 3, ads_p.y + 4, ads_top]) cube([ads1220.x - 6, ads1220.y - 8, 40]);
    // SuperMini: battuta dietro il PCB contro la spinta del cavo USB
    translate([sm_p.x - gap - rib, sm_p.y, sm_p.z - 0.04]) cube([rib, supermini.y, 40]);
    // TP4056: battuta a cornice appesa al soffitto, con finestra per i fili della batteria verso B+/B-
    translate([tp_p.x - gap - rib, tp_p.y, tp_p.z - 0.04]) difference() {
      cube([rib, tp4056.y, 40]);
      translate([-1, 2, tp4056.z + 1.5]) cube([rib + 2, tp4056.y - 4, 5.5]);
    }
  }
}

// incastro sui fianchi dritti: linguetta della base dentro il coperchio, con cordolo a scatto
tg = [0.8, 2.2]; bead = 0.3; fit = 0.15;
module tongue(e = 0) for (s = [-1, 1]) {
  translate([X0 + Rp, s > 0 ? in_W/2 - e : -in_W/2 - tg.x - e, split - 0.01]) cube([L - 2*Rp, tg.x + 2*e, tg.y + e + 0.01]);
  translate([X0 + Rp + 3, s*(in_W/2 + tg.x), split + 1.3]) rotate([0, 90, 0]) cylinder(r = bead + e, h = L - 2*Rp - 6, $fn = 4);
}
module stadium(w, h) hull() for (s = [-1, 1]) translate([0, s*(w - h)/2, 0]) rotate([0, 90, 0]) cylinder(d = h, h = 2*wall + 2, center = true);
module cuts() {
  // cella: stretta al lato fisso (-X), larga al lato libero (+X)
  translate([X0 - 1, -(cell.y + 0.4)/2, z_cell - 0.2]) cube([wall + 2, cell.y + 0.4, cell.z + 0.4]);
  translate([xi1 - 1, -(cell.y + 1)/2, z_cell - 0.5]) cube([wall + 2, cell.y + 1, cell.z + 1]);
  // USB-C SuperMini e TP4056 nella coda
  for (b = [[sm_p, supermini], [tp_p, tp4056]]) translate([X1 - wall/2, b[0].y + b[1].y/2, b[0].z + b[1].z + usbc.z/2]) stadium(usbc.y + 0.5, usbc.z + 0.4);
  // KCD11 sul fianco +Y della gobba
  translate([kcd_x, in_W/2 - 1, kcd_z]) cube([kcd_cut.x, wall + 2, kcd_cut.y]);
  // LED (spia sopra la SuperMini) e scritta sulla gobba
  translate([sm_p.x + supermini.x/2, sm_p.y + supermini.y/2, H_lo - wall - 1]) cylinder(d = 2.5, h = 10);
  translate([(X0 + r0 + x_b)/2, 0, H_hi - 0.4]) linear_extrude(1)
    text(label, size = 4.2, font = "Liberation Sans:style=Bold", halign = "center", valign = "center");
}
module below() translate([-100, -100, -1]) cube([200, 200, split + 1]);
module base() difference() { union() { intersection() { body(); below(); } tongue(); } cuts(); }
module lid()  difference() { union() { body(); mounts(); } below(); tongue(fit); cuts(); }

// ================= cella e componenti =================
module plate() translate([cx0, 0, z_cell]) {
  color("silver") difference() { // in 3D: l'anteprima di un 2D con fori fa righe
    translate([0, -cell.y/2, 0]) linear_extrude(cell.z) offset(r = 3) offset(delta = -3) square([cell.x, cell.y]);
    for (x = [hole_c, cell.x - hole_c]) translate([x, 0, -1]) cylinder(d = hole_d, h = cell.z + 2, $fn = 64);
    for (s = [-1, 1]) translate([small_c.x, s*(cell.y/2 - small_c.y), -1]) cylinder(d = small_d, h = cell.z + 2);
    for (x = notch_c, s = [-1, 1]) hull() for (d = [0, notch.y - notch.x/2]) translate([x, s*(cell.y/2 - d), -1]) cylinder(d = notch.x, h = cell.z + 2);
  }
  color("white") for (z = [-0.2, cell.z]) translate([cell.x/2, 0, z]) linear_extrude(0.2) scale([gauge.x/2, gauge.y/2]) circle(1);
}
module rbox(s, r) hull() for (x = [r, s.x - r], y = [r, s.y - r]) translate([x, y, 0]) cylinder(r = r, h = s.z);
module board(p, pcb, comp, usb = true, flip = false) translate(p) {
  cube(pcb);
  translate([1, 1, flip ? -comp : pcb.z]) cube([pcb.x - 2 - (usb ? usbc.x : 0), pcb.y - 2, comp]);
  if (usb) translate([pcb.x + usb_out - usbc.x, pcb.y/2, pcb.z + usbc.z/2]) // presa a stadio, come quella vera
    hull() for (s = [-1, 1]) translate([0, s*(usbc.y - usbc.z)/2, 0]) rotate([0, 90, 0]) cylinder(d = usbc.z, h = usbc.x);
}
module kcd() translate([kcd_x + kcd_cut.x/2, W/2, kcd_z + kcd_cut.y/2]) {
  translate([-kcd_body.x/2, -kcd_body.y, -kcd_body.z/2]) cube(kcd_body);
  translate([-kcd_bezel.x/2, 0.01, -kcd_bezel.z/2]) cube(kcd_bezel);
  translate([-kcd_bezel.x/2 + 2, kcd_bezel.y, -kcd_bezel.z/2 + 1.5]) cube([kcd_bezel.x - 4, 2.8, kcd_bezel.z - 3]); // bilanciere
}
module components() {
  color("orange") translate(bat_p) rbox(battery, bat_r);
  color("royalblue") board(sm_p, supermini, 1.5);
  color("crimson")   board(tp_p, tp4056, 1.6);
  color("purple")    board(ads_p, ads1220, 1.2, usb = false, flip = true);
  color("#222") kcd();
}
// --- fili: percorsi principali come tubi (silicone 26 AWG ~1,4; fasci intrecciati più grossi), inclusi nel check ---
wire_d = 1.4;
module wire(p, d = wire_d) for (i = [0:len(p) - 2]) hull() { translate(p[i]) sphere(d = d, $fn = 12); translate(p[i+1]) sphere(d = d, $fn = 12); }
module wires() {
  color("gold")   wire([[-11, 8, 7.1], [-14, 10, 9.5], [-16, 20.5, 10.9]], 2.5);            // cella -> ADS1220 (4 fili, intrecciati a coppie)
  color("green")  { wire([[-14, 4, 10.5], [-5, 5.5, 10], [4, 4.5, 9.5], [7, 1, 9.3], [12, 1, 9], [27, 1, 9]], 3); // ADS1220 -> SuperMini (fascio da 7)
                    wire([[14, 1, 9], [14, 3, 8.3]]); wire([[27, 1, 9], [27, 3, 8.3]]);
                    wire([[12, 1, 9], [14, 4, 10.3], [14, 20.6, 10.3], [14, 20.6, 9.2]]); }       // GPIO5: scavalca la SuperMini
  color("red")    { wire([[1.4, -22, 9], [2, -16, 9.8], [3.3, -12, 10.2], [4.6, -10, 9.6]]); // batteria -> TP4056 B+/B-
                    wire([[4.6, -7, 9.6], [1.9, -7, 9.6], [1.9, 3.5, 9.6], [-2.75, 8.6, 10.5]]); // TP OUT+ -> KCD11
                    wire([[-9.8, 6, 9.2], [0, 5.5, 10], [4, 4.5, 9.8], [7, 0, 9.5], [27, 0, 9.5], [29, 3, 8.3]]); } // diodo -> SuperMini 5V
  color("black")  wire([[4.6, -5, 9.6], [8, -1, 9.5], [27, -1, 9.5], [29.5, 3, 8.3]]);       // TP OUT- -> SuperMini GND
  color("#555")   translate([-15, 6, 9.2]) rotate([0, 90, 0]) cylinder(d = 2.7, h = 5.2);    // diodo 1N5819
}

module tapes() color("white", 0.7) {   // VHB
  translate([bat_p.x + 1, bat_p.y + 1, bat_p.z + battery.z]) cube([battery.x - 2, battery.y - 2, vhb]);
  translate([ads_x + 3, ads_p.y + 4, ads_top - vhb]) cube([ads1220.x - 6, ads1220.y - 8, vhb]);
  for (b = [[sm_p, supermini], [tp_p, tp4056]]) translate([b[0].x + b[1].x + usb_out - usbc.x, b[0].y + (b[1].y - usbc.y)/2 + 1, tail - vhb]) cube([usbc.x - usb_out - 0.5, usbc.y - 2, vhb]);
}

shell_col = "#3a4046";
sec_y = 0; // dove tagliare la sezione (Y)
echo(str("Altezza sulla piastra (min 0,5): batteria ", bat_p.z - split, ", SuperMini ", sm_p.z - split,
          ", TP4056 ", tp_p.z - split, ", ADS1220 ", ads_p.z - 1.2 - split, ", KCD11 ", kcd_z + (kcd_cut.y - kcd_body.z)/2 - split));
if (part == "base") base();
else if (part == "lid") translate([0, 0, -split]) lid();   // stampa: apertura sul piatto, supporti ad albero dentro
else if (part == "check") render() intersection() {   // render(): anche con F5 calcolo esatto (l'anteprima mostra falsi contatti)
  union() { base(); lid(); }
  union() { components(); wires(); translate([0, 0, 0.01]) plate(); }
}
else if (part == "ghost") { plate(); components(); wires(); tapes(); color(shell_col, 0.25) { base(); lid(); } }
else if (part == "section") difference() {
  union() { plate(); components(); wires(); tapes(); color(shell_col) { base(); lid(); } }
  translate([-100, sec_y, -1]) cube([200, 100, 50]);
}
else { plate(); color(shell_col) { base(); lid(); } color("#1d1f21") kcd(); }
