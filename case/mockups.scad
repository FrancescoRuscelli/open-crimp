// Studi di forma, non pezzi da stampare. F5: confronto da sinistra A/B/C.
style = "tutti"; // [tutti,A,B,C]
$fn=40;
$vpr=[32,0,10]; $vpt=[0,0,10]; $vpd=style=="tutti" ? 410 : 160;

// Stessa piastra e ingombro nominale per confrontare solo le scocche.
module piastra() {
  color("silver") translate([0,0,5]) linear_extrude(4) difference() {
    square([80,40],center=true);
    for (x=[-25.5,25.5]) translate([x,0]) circle(d=17);
  }
}
module profilo(i) {
  if(i==1) polygon([[-10,-31],[10,-31],[16,-24],[16,23],[9,31],[-9,31],[-16,23],[-16,-24]]);
  else offset(r=i==0?6:15) square(i==0?[20,50]:[2,32],center=true);
}
module corpo(i) {
  hull() for(z=[0,2,25,28]) translate([0,0,z]) linear_extrude(.1)
    offset(delta=z==0||z==28?-2:0) profilo(i);
}
module studio(i) {
  piastra();
  color(["Ivory","DarkSlateGray","Sienna"][i]) difference() {
    corpo(i);
    translate([-50,-20.4,4.6]) cube([100,40.8,4.8]); // passaggio cella
    translate([-20,-4,15]) cube([9,10,4]); // USB dati
    translate([-5,23,17]) cube([10,12,4]); // USB carica
    translate([-7.5,-34,11]) cube([15,12,10]); // sede indicativa KCD11
    if(i==1) for(y=[-13,-8,-3]) translate([-18,y,27]) rotate([0,0,22]) cube([35,1,3]);
    translate([-6,-17,27.5]) rotate(90) linear_extrude(1) text("open-crimp",size=3.6);
  }
  color("MediumTurquoise") translate([5,12,28.1]) cylinder(d=3,h=.2);
}
for(i=[0:2]) if(style=="tutti" || style==["A","B","C"][i])
  translate([style=="tutti"?(i-1)*90:0,0,0]) studio(i);
