// open-crimp — BOZZA scatola per la cella della bilancia gru Amazon (misurata, vedi cella-quote.svg).
// Unità: mm. X = lungo la cella, Y = traverso, Z = alto.
// ponytail: blocchi grezzi per vedere ingombri; dettagli (incastri, clip) dopo la stampa di prova.

part = "all"; // "base", "lid", "all"

// --- cella bilancia gru Amazon B0B857KMKZ (misurata; piastra marcata 400kg) ---
cell   = [133, 46, 3];  // 45 al centro, tacche trascurate
hole_d = 16;      // fori per il cordino
hole_c = 14;      // centro foro dal bordo
small_d = 6;      // 2 fori viti M3 x7, solo su un'estremità
small_c = [30, 11.25]; // centro foro piccolo: dall'estremo, dal lato (bordi vicini a 17.5 tra loro)
gauge  = [50, 25]; // ovale estensimetri sopra e sotto, centrato
cover_h = 0.5;    // ovale quasi piatto: solo gioco

// --- moduli (provvisori, da misurare). Un solo strato sopra la cella, scatola a DUE altezze ---
// pianta (vista dall'alto, +X a destra, +Y in alto):
//   zona ALTA (lato fori Ø6)    | zona BASSA
//   [ KCD11 nella parete +Y ]   |                  [ TP4056  USB->+X ]
//   [ batteria              ]   | [ SuperMini USB->-Y ] [ ADS1220 ]
battery   = [25, 32, 10];   // 102530 (10 x 25 x 30 + protezione)
supermini = [18, 22.5, 4];  // USB verso -Y
tp4056    = [26, 17, 5];    // USB verso +X
ads1220   = [20, 20, 4];
kcd       = [13, 16, 9];    // KCD11 coricato: corpo largo (X), profondo con terminali (Y), alto (Z). DA MISURARE

wall = 2; clear = 0.5; round_r = 1.5; // raggio spigoli esterni
 screw_d = 2.2; post_d = 6;

// scatola asimmetrica: copre l'ovale e si allunga solo verso i fori Ø6, dove si aggancia con 2 perni
// (come la scocca originale: fissa da un lato solo, la zona che flette resta libera). Attacchi a cordino.
box_from = hole_c + hole_d/2 + 2;            // dall'estremo cella: 2 mm dal foro grande per il cordino
box_to   = cell.x/2 + gauge.x/2 + 1 + wall;  // oltre l'ovale
in_L = box_to - box_from - 2*wall;
in_W = cell.y + 2;                 // stretta quanto la cella
z_cell = wall + cover_h;           // faccia inferiore cella
z_l1   = z_cell + cell.z + clear;  // piano moduli
tz     = max(battery.x, kcd.x) + clear;     // lunghezza interna zona alta
thin_L = in_L - tz;                          // lunghezza interna zona bassa
t0     = -in_L/2 + tz;                       // inizio zona bassa
H_hi = z_l1 + max(battery.z, kcd.z) + clear + wall;                     // altezza esterna zona alta
H_lo = z_l1 + max(supermini.z, tp4056.z, ads1220.z) + clear + wall;     // altezza esterna zona bassa

assert(battery.y + kcd.y <= in_W, "batteria + KCD11 troppo larghi");
assert(supermini.x + 1 + ads1220.x <= thin_L && tp4056.x <= thin_L, "zona bassa troppo corta");
assert(supermini.y + tp4056.y <= in_W && ads1220.y + tp4056.y <= in_W, "zona bassa troppo stretta");
split  = z_cell + cell.z;          // base/coperchio si separano sopra la cella

out = [in_L + 2*wall, in_W + 2*wall];
x_step = t0 + wall;                // faccia esterna del gradino
cx0 = -out.x/2 - box_from;         // estremo cella (lato fori Ø6) nelle coordinate scatola
echo(str("Scatola esterna: ", out.x+post_d, " x ", out.y+post_d, " mm, alta ", H_hi, " (zona batteria, ", x_step+out.x/2, " mm) e ", H_lo, " mm"));

// perni nei fori Ø6: spalla sotto la cella (la regge), perno dentro il foro
module pegs() for (s=[-1,1]) translate([cx0+small_c.x, s*(cell.y/2-small_c.y), wall-0.01]) {
  cylinder(d=small_d+3, h=z_cell-wall+0.01, $fn=32);
  cylinder(d=small_d-0.3, h=split-wall, $fn=32);
}

// blocco arrotondato da x0 a x1, alto h
module rbox(x0, x1, h) hull() for (x=[x0+round_r, x1-round_r], y=[-1,1], z=[round_r, h-round_r])
  translate([x, y*(out.y/2-round_r), z]) sphere(r=round_r, $fn=24);
module post(x, y, h) translate([x, y, 0])
  hull() for (z=[round_r, h-round_r]) translate([0,0,z]) scale([post_d/2, post_d/2, round_r]) sphere(r=1, $fn=24);

module shell() union() {
  pegs();
  difference() {
    union() {
      rbox(-out.x/2, out.x/2, H_lo);
      rbox(-out.x/2, x_step, H_hi);
      for (y=[-1,1]) { post(-out.x/2, y*out.y/2, H_hi); post(out.x/2, y*out.y/2, H_lo); }
    }
    translate([-in_L/2, -in_W/2, wall]) cube([in_L, in_W, H_lo-2*wall]);
    translate([-in_L/2, -in_W/2, wall]) cube([tz, in_W, H_hi-2*wall]);
    // passaggio cella nelle pareti di testa
    translate([-out.x, -(cell.y+2*clear)/2, z_cell-clear]) cube([2*out.x, cell.y+2*clear, cell.z+2*clear]);
    // USB SuperMini (-Y), USB TP4056 (+X), KCD11 (+Y, zona alta), LED (sopra, zona bassa)
    translate([t0+supermini.x/2-5, -out.y/2-1, z_l1]) cube([10, wall+2, 4]);
    translate([out.x/2-wall-1, in_W/2-tp4056.y/2-5, z_l1]) cube([wall+2, 10, 4]);
    translate([-in_L/2+(tz-kcd.x)/2-0.15, in_W/2-1, z_l1+clear-0.15]) cube([kcd.x+0.3, wall+2, kcd.z+0.3]);
    translate([t0+thin_L/2, 0, H_lo-wall-1]) cylinder(d=3, h=wall+2, $fn=24);
    for (x=[-1,1], y=[-1,1]) translate([x*out.x/2, y*out.y/2, -1]) cylinder(d=screw_d, h=H_hi+2, $fn=16);
  }
}

module base() intersection() { shell(); translate([-100,-100,0]) cube([200,200,split]); }
module lid()  difference()   { shell(); translate([-100,-100,0]) cube([200,200,split]); }

module ghosts() {
  color("silver") difference() {
    translate([cx0, -cell.y/2, z_cell]) cube(cell);
    for (x=[hole_c, cell.x-hole_c]) translate([cx0+x, 0, -1]) cylinder(d=hole_d, h=50, $fn=48);
    for (s=[-1,1]) translate([cx0+small_c.x, s*(cell.y/2-small_c.y), -1]) cylinder(d=small_d, h=50, $fn=24);
  }
  color("orange") translate([-in_L/2, -in_W/2, z_l1]) cube(battery);
  color("black")  translate([-in_L/2+(tz-kcd.x)/2, in_W/2-kcd.y, z_l1+clear]) cube(kcd);
  color("blue")   translate([t0, -in_W/2, z_l1]) cube(supermini);
  color("purple") translate([t0+supermini.x+1, -in_W/2, z_l1]) cube(ads1220);
  color("red")    translate([in_L/2-tp4056.x, in_W/2-tp4056.y, z_l1]) cube(tp4056);
}

if (part == "base") base();
else if (part == "lid") translate([0,0,H_hi]) rotate([180,0,0]) lid();
else { %ghosts(); color("white", 0.35) shell(); }
