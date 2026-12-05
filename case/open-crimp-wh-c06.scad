// open-crimp — BOZZA scatola per la SECONDA bilancia (WH-C06). Cella NON ancora misurata: valori tipo WH-C07.
// La cella della bilancia gru Amazon (misurata) è in open-crimp.scad.
// Unità: mm. X = lungo la cella, Y = traverso, Z = alto.
// ponytail: blocchi grezzi per vedere ingombri; dettagli (incastri, clip) dopo la stampa di prova.

part = "all"; // "base", "lid", "all"

// --- cella (provvisoria: tipo WH-C07) ---
cell   = [80, 40, 4];
hole_d = 17;      // fori moschettoni
hole_c = 14.5;    // centro foro dal bordo
cover_h = 2.5;    // sporgenza copertura strain gauge, sopra e sotto

// --- moduli (provvisori, da misurare) ---
battery   = [25, 32, 10];   // 102530, ruotata
supermini = [22.5, 18, 4];  // USB verso -X
tp4056    = [17, 26, 5];    // USB verso +Y
ads1220   = [20, 20, 4];
sw        = [10, 5, 6];     // interruttore a slitta piccolo (KCD11 troppo profondo, vedi note)

wall = 2; clear = 0.5; round_r = 1.5; // raggio spigoli esterni
 screw_d = 2.2; post_d = 6;

in_L = 28;                         // tra i fori della cella, lascia spazio al moschettone
in_W = 52;
z_cell = wall + cover_h;           // faccia inferiore cella
z_l1   = z_cell + cell.z + clear;  // strato 1: batteria + SuperMini
z_l2   = z_l1 + battery.z + clear; // strato 2: TP4056 + ADS1220 + switch
in_H   = z_l2 + max(tp4056.z, ads1220.z, sw.z) + clear - wall;
split  = z_cell + cell.z;          // base/coperchio si separano sopra la cella

out = [in_L + 2*wall, in_W + 2*wall, in_H + 2*wall];
echo(str("Scatola esterna: ", out.x+post_d, " x ", out.y+post_d, " x ", out.z, " mm"));

module shell() {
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
    // USB SuperMini (-X), USB TP4056 (+Y), interruttore (-Y), LED (sopra)
    translate([-out.x/2-1, -in_W/2+battery.y+2+supermini.y/2-5, z_l1]) cube([wall+2, 10, 4]);
    translate([-in_L/2+tp4056.x/2-5, in_W/2-1, z_l2]) cube([10, wall+2, 4]); // centrato sul TP4056
    translate([-sw.x/2, -out.y/2-1, z_l2+1]) cube([sw.x, wall+2, 3]);
    translate([0, 0, out.z-wall-1]) cylinder(d=3, h=wall+2, $fn=24);
    for (x=[-1,1], y=[-1,1]) translate([x*out.x/2, y*out.y/2, -1]) cylinder(d=screw_d, h=out.z+2, $fn=16);
  }
}

module base() intersection() { shell(); translate([-100,-100,0]) cube([200,200,split]); }
module lid()  difference()   { shell(); translate([-100,-100,0]) cube([200,200,split]); }

module ghosts() {
  color("silver") difference() {
    translate([-cell.x/2, -cell.y/2, z_cell]) cube(cell);
    for (s=[-1,1]) translate([s*(cell.x/2-hole_c), 0, -1]) cylinder(d=hole_d, h=50, $fn=48);
  }
  color("orange") translate([-in_L/2, -in_W/2, z_l1]) cube(battery);
  color("blue")   translate([-in_L/2, in_W/2-supermini.y, z_l1]) cube(supermini);
  color("red")    translate([-in_L/2, in_W/2-tp4056.y, z_l2]) cube(tp4056);
  color("purple") translate([-in_L/2+tp4056.x+1-12, -in_W/2+sw.y+1, z_l2]) cube(ads1220);
  color("black")  translate([-sw.x/2, -in_W/2, z_l2]) cube(sw);
}

if (part == "base") base();
else if (part == "lid") translate([0,0,out.z]) rotate([180,0,0]) lid();
else { %ghosts(); color("white", 0.35) shell(); }
