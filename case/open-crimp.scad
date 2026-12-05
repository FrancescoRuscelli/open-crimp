// open-crimp — BOZZA scatola. Misure provvisorie: sostituire con quelle reali.
// Unità: mm. X = lungo la cella, Y = traverso, Z = alto.
// ponytail: blocchi grezzi per vedere ingombri; dettagli (incastri, clip) dopo la stampa di prova.

part = "all"; // "base", "lid", "all"

// --- cella bilancia gru Amazon B0B857KMKZ (misurata; piastra marcata 400kg) ---
cell   = [133, 46, 3];  // 45 al centro, tacche trascurate
hole_d = 16;      // fori moschettoni
hole_c = 14;      // centro foro dal bordo
small_d = 6;      // 2 fori viti M3 x7, solo su un'estremità
small_c = [30, 11.25]; // centro foro piccolo: dall'estremo, dal lato (bordi vicini a 17.5 tra loro)
gauge  = [50, 25]; // ovale estensimetri sopra e sotto, centrato
cover_h = 0.5;    // ovale quasi piatto: solo gioco

// --- moduli (provvisori, da misurare). Tutti su UN strato sopra la cella ---
// pianta (vista dall'alto, +X a destra, +Y in alto):
//   [ ADS1220 + switch sopra ]      [ TP4056  USB->+X ]
//   [ batteria              ]  [ SuperMini USB->-Y ]
battery   = [32, 25, 10];   // 102530
supermini = [18, 22.5, 4];  // USB verso -Y
tp4056    = [26, 17, 5];    // USB verso +X
ads1220   = [20, 20, 4];
sw        = [10, 5, 6];     // interruttore a slitta piccolo sopra l'ADS (KCD11 troppo profondo, vedi note)

wall = 2; clear = 0.5; round_r = 1.5; // raggio spigoli esterni
 screw_d = 2.2; post_d = 6;

// scatola asimmetrica: copre l'ovale e si allunga solo verso i fori Ø6, dove si aggancia con 2 perni
// (come la scocca originale: fissa da un lato solo, la zona che flette resta libera). Attacchi a cordino.
box_from = hole_c + hole_d/2 + 2;            // dall'estremo cella: 2 mm dal foro grande per il cordino
box_to   = cell.x/2 + gauge.x/2 + 1 + wall;  // oltre l'ovale
in_L = box_to - box_from - 2*wall;
in_W = cell.y + 2;                 // stretta quanto la cella
z_cell = wall + cover_h;           // faccia inferiore cella
z_l1   = z_cell + cell.z + clear;  // unico strato moduli
z_sw   = z_l1 + ads1220.z + clear; // switch appoggiato sull'ADS1220
in_H   = z_l1 + max(battery.z, tp4056.z, z_sw - z_l1 + sw.z) + clear - wall;

assert(battery.x + supermini.x <= in_L && ads1220.x + tp4056.x <= in_L, "moduli troppo lunghi per in_L");
assert(battery.y + ads1220.y <= in_W && supermini.y + tp4056.y <= in_W, "moduli troppo larghi per in_W");
split  = z_cell + cell.z;          // base/coperchio si separano sopra la cella

out = [in_L + 2*wall, in_W + 2*wall, in_H + 2*wall];
cx0 = -out.x/2 - box_from;         // estremo cella (lato fori Ø6) nelle coordinate scatola
echo(str("Scatola esterna: ", out.x+post_d, " x ", out.y+post_d, " x ", out.z, " mm"));

// perni nei fori Ø6: spalla sotto la cella (la regge), perno dentro il foro
module pegs() for (s=[-1,1]) translate([cx0+small_c.x, s*(cell.y/2-small_c.y), wall-0.01]) {
  cylinder(d=small_d+3, h=z_cell-wall+0.01, $fn=32);
  cylinder(d=small_d-0.3, h=split-wall, $fn=32);
}

module shell() union() {
  pegs();
  difference() {
    union() {
      // ponytail: hull di sfere = scatola arrotondata senza minkowski lento; pareti restano 'wall'
      hull() for (x=[-1,1], y=[-1,1], z=[0,1])
        translate([x*(out.x/2-round_r), y*(out.y/2-round_r), round_r + z*(out.z-2*round_r)])
          sphere(r=round_r, $fn=24);
      for (x=[-1,1], y=[-1,1]) translate([x*out.x/2, y*out.y/2, 0])
        hull() for (z=[round_r, out.z-round_r]) translate([0,0,z]) scale([post_d/2, post_d/2, round_r]) sphere(r=1, $fn=24);
    }
    translate([-in_L/2, -in_W/2, wall]) cube([in_L, in_W, in_H]);
    // passaggio cella nelle pareti di testa
    translate([-out.x, -(cell.y+2*clear)/2, z_cell-clear]) cube([2*out.x, cell.y+2*clear, cell.z+2*clear]);
    // USB SuperMini (-Y), USB TP4056 (+X), interruttore (+Y), LED (sopra)
    translate([in_L/2-supermini.x/2-5, -out.y/2-1, z_l1]) cube([10, wall+2, 4]);
    translate([out.x/2-wall-1, in_W/2-tp4056.y/2-5, z_l1]) cube([wall+2, 10, 4]);
    translate([-in_L/2+5, in_W/2-1, z_sw+1]) cube([sw.x, wall+2, 3]);
    translate([0, 0, out.z-wall-1]) cylinder(d=3, h=wall+2, $fn=24);
    for (x=[-1,1], y=[-1,1]) translate([x*out.x/2, y*out.y/2, -1]) cylinder(d=screw_d, h=out.z+2, $fn=16);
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
  color("blue")   translate([in_L/2-supermini.x, -in_W/2, z_l1]) cube(supermini);
  color("red")    translate([in_L/2-tp4056.x, in_W/2-tp4056.y, z_l1]) cube(tp4056);
  color("purple") translate([-in_L/2, in_W/2-ads1220.y, z_l1]) cube(ads1220);
  color("black")  translate([-in_L/2+5, in_W/2-sw.y, z_sw]) cube(sw);
}

if (part == "base") base();
else if (part == "lid") translate([0,0,out.z]) rotate([180,0,0]) lid();
else { %ghosts(); color("white", 0.35) shell(); }
