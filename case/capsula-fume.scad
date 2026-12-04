// Studio estetico: stessa capsula, spenta a sinistra e connessa a destra.
use <mockups.scad>
$fn=64;
$vpr=[32,0,12]; $vpt=[0,0,10]; $vpd=255;
module ovale(z,h) { translate([0,2,z]) linear_extrude(h) scale([8,17]) circle(1); }
for(i=[0,1]) translate([(i-.5)*88,0,0]) {
  piastra();
  color("#303437") difference() {
    corpo(2);
    ovale(20,10);
    translate([-50,-20.4,4.6]) cube([100,40.8,4.8]);
    translate([-20,-4,15]) cube([9,10,4]);
    translate([-5,23,17]) cube([10,12,4]);
    translate([-7.5,-34,11]) cube([15,12,10]);
  }
  color("#203432") translate([-5,-7,22]) cube([10,19,1]);
  color(i?"#56ff92":"#666c69") translate([0,7,23]) cylinder(d=3,h=.8);
  color([.29,.34,.36,.48]) ovale(27,1);
}
