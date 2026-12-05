// Studi di forma, non pezzi da stampare. F5: confronto A/B/C/D da sinistra.
// Cella e ingombro presi da open-crimp.scad (cella misurata, scatola 70.5 x 52 x 19 spostata verso i fori Ø6).
style = "tutti"; // [tutti,A,B,C,D]
$fn=40;
$vpr=[50,0,25]; $vpt=[0,0,8]; $vpd=style=="tutti" ? 640 : 250;

L=70.5; W=52; H=19;   // ingombro scatola (open-crimp.scad, senza colonnine)
dx=-7.25;             // centro scatola rispetto al centro cella
z1=6;                 // piano moduli

// Cella reale 133 x 46 x 3 con tacche a U, fori Ø16 e fori Ø6 (lato -X).
module piastra() {
  color("silver") translate([0,0,2.5]) linear_extrude(3) difference() {
    offset(r=3) offset(delta=-3) square([133,46],center=true);
    for (x=[-52.5,52.5]) translate([x,0]) circle(d=16);
    for (y=[-11.75,11.75]) translate([-36.5,y]) circle(d=6);
    for (x=[-18,18], y=[-23,23]) hull() for (yy=[y, y-sign(y)*1.5]) translate([x,yy]) circle(r=6); // tacche ~12 x 7.5
  }
}
module profilo(i) {
  c=9; // smusso B
  if(i==1) polygon([[-L/2+c,-W/2],[L/2-c,-W/2],[L/2,-W/2+c],[L/2,W/2-c],[L/2-c,W/2],[-L/2+c,W/2],[-L/2,W/2-c],[-L/2,-W/2+c]]);
  else if(i==2) offset(r=W/2-0.01) square([L-W,0.02],center=true); // capsula: estremi a semicerchio
  else offset(r=6) square([L-12,W-12],center=true);
}
module corpo(i) {
  if(i==3) hull() { // D cuscino: base piatta, sopra tutto arrotondato
    linear_extrude(2) offset(r=8) square([L-16,W-16],center=true);
    for(x=[-1,1], y=[-1,1]) translate([x*(L/2-11), y*(W/2-11), H-11]) sphere(11);
  }
  else hull() for(z=[0,2,H-3,H]) translate([0,0,z]) linear_extrude(.1)
    offset(delta=z==0||z==H?-2:0) profilo(i);
}
// Aperture comuni (coordinate scatola, come open-crimp.scad).
module fori() {
  translate([-100,-23.5,2]) cube([200,47,4]);                // passaggio cella
  translate([L/2-2-9-5,-W/2-1,z1]) cube([10,6,4]);            // USB SuperMini (-Y)
  translate([L/2-4,24-8.5-5,z1]) cube([6,10,4]);              // USB TP4056 (+X)
  translate([-L/2+2+5,W/2-4,z1+5.5]) cube([10,6,3]);          // interruttore a slitta (+Y)
}
module studio(i) {
  piastra();
  translate([dx,0,0]) {
    color(["Ivory","DarkSlateGray","Sienna","SteelBlue"][i]) difference() {
      corpo(i);
      fori();
      if(i==1) for(y=[-13,-8,-3]) translate([-22,y,H-1]) rotate([0,0,12]) cube([40,1,3]);
      translate([-14,-14,H-0.6-(i==3?1.5:0)]) linear_extrude(2) text("open-crimp",size=4);
    }
    color("MediumTurquoise") translate([12,10,H+.1-(i==3?1.5:0)]) cylinder(d=3,h=.2);
  }
}
for(i=[0:3]) if(style=="tutti" || style==["A","B","C","D"][i])
  translate([style=="tutti"?0:0, style=="tutti"?(1.5-i)*75:0, 0]) studio(i);
