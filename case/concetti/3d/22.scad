$fn = 48;
module rbox(x0, x1, y0, y1, z0, z1, r) { r2 = max(0.01, min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01)); hull() for (x = [x0 + r2, x1 - r2], y = [y0 + r2, y1 - r2]) translate([x, y, z0]) cylinder(r = r2, h = z1 - z0); }
module pr(pts, a, b, h0, h1) { if (a == "top") translate([0, 0, h0]) linear_extrude(h1 - h0) polygon(pts); else if (a == "side") rotate([90, 0, 0]) translate([0, 0, -h1]) linear_extrude(h1 - h0) polygon(pts); else rotate([90, 0, 90]) translate([0, 0, h0]) linear_extrude(h1 - h0) polygon(pts); }
color("#8a8f96") difference() { translate([-40,-20,0]) cube([80,40,4]); for (x = [-25.5, 25.5]) translate([x,0,-1]) cylinder(r=8.5, h=6); for (x = [-20, 20], y = [-20, 20]) translate([x,y,-1]) cylinder(r=3, h=6); }
color("gold") translate([-7,-14.8,-2.5]) cube([14,21,2.5]);
color("purple") translate([-20,-33,4.6]) cube([20,22,2.8]);
color("seagreen") translate([-38,-24,4.6]) cube([12.7,12.7,4.6]);
color("orange") translate([-28,35,0]) cube([32,25,10]);
color("royalblue") translate([8,36,6]) cube([22.5,18,4.3]);
color("silver") translate([25.049999999999997,40.5,7.000000000000001]) cube([7.35,9,3.3]);
color("crimson") translate([-26,42,10.5]) cube([28,17.3,4.5]);
color("silver") translate([-27.0,46.15,11.7]) cube([7.35,9,3.3]);
color([0.15,0.6,0.9]) translate([8,45.0,7]) sphere(r=2.2); color([0.15,0.6,0.9,0.12]) translate([8,45.0,7]) sphere(r=15);
color("darkorange") for (s = [[[0,-14.8,-1.2],[0,-21.5,-1.2]], [[0,-21.5,-1.2],[0,-21.5,4.6]], [[0,-21.5,4.6],[0,-21.5,4.6]]]) hull() for (q = s) translate(q) sphere(r=0.9, $fn=10);
color("forestgreen") { translate([-25.5,0,2]) rotate([0,-90,0]) cylinder(r=1.2, h=22.5); translate([-48,0,2]) rotate([0,-90,0]) cylinder(r1=3, r2=0, h=5); }
color("forestgreen") { translate([25.5,0,2]) rotate([0,90,0]) cylinder(r=1.2, h=18.5); translate([44,0,2]) rotate([0,90,0]) cylinder(r1=3, r2=0, h=5); }
difference() { color([0.62,0.68,0.78,0.30]) rbox(-44,2,-35,22,-4,12,4); for (sg = [-1, 1]) { translate([sg * 25.5, 0, -60]) cylinder(r = 11, h = 120); translate([sg > 0 ? 25.5 : -125.5, -11, -60]) cube([100, 22, 120]); } }
difference() { color([0.62,0.68,0.78,0.30]) rbox(-30,40,34,60,-2,20,5); for (sg = [-1, 1]) { translate([sg * 25.5, 0, -60]) cylinder(r = 11, h = 120); translate([sg > 0 ? 25.5 : -125.5, -11, -60]) cube([100, 22, 120]); } }
