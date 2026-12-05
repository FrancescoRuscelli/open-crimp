// Studio estetico: capsula C con finestra fumé, spenta a sinistra e connessa a destra.
use <mockups-gru.scad>
$fn=64;
$vpr=[40,0,20]; $vpt=[0,0,8]; $vpd=380;
L=70.5; W=52; H=19; dx=-7.25; // come mockups-gru.scad
module ovale(z,h) { translate([4,0,z]) linear_extrude(h) scale([20,11]) circle(1); }
for(i=[0,1]) translate([0,(i-.5)*75,0]) {
  piastra();
  translate([dx,0,0]) {
    color("#303437") difference() { corpo(2); fori(); ovale(H-2,10); }
    color("#203432") translate([-8,-6,H-3]) cube([24,12,1]);
    color(i?"#56ff92":"#666c69") translate([4,0,H-2]) cylinder(d=3,h=.8);
    color([.29,.34,.36,.48]) ovale(H-1,1);
  }
}
