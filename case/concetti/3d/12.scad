$fn = 48;
module rbox(x0, x1, y0, y1, z0, z1, r) { r2 = max(0.01, min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01)); hull() for (x = [x0 + r2, x1 - r2], y = [y0 + r2, y1 - r2]) translate([x, y, z0]) cylinder(r = r2, h = z1 - z0); }
module pr(pts, a, b, h0, h1) { if (a == "top") translate([0, 0, h0]) linear_extrude(h1 - h0) polygon(pts); else if (a == "side") rotate([90, 0, 0]) translate([0, 0, -h1]) linear_extrude(h1 - h0) polygon(pts); else rotate([90, 0, 90]) translate([0, 0, h0]) linear_extrude(h1 - h0) polygon(pts); }
color("#8a8f96") difference() { translate([-40,-20,0]) cube([80,40,4]); for (x = [-25.5, 25.5]) translate([x,0,-1]) cylinder(r=8.5, h=6); for (x = [-20, 20], y = [-20, 20]) translate([x,y,-1]) cylinder(r=3, h=6); }
color("gold") translate([-7,-14.8,-2.5]) cube([14,21,2.5]);
color("purple") translate([-10,-42,0]) cube([20,22,2.8]);
color("crimson") translate([14,-40,0]) cube([28,17.3,4.5]);
color("silver") translate([35.65,-35.85,1.2000000000000002]) cube([7.35,9,3.3]);
color("orange") translate([-42,22,0]) cube([32,25,10]);
color("royalblue") translate([18,28,0]) cube([22.5,18,4.3]);
color("silver") translate([35.05,32.5,1.0]) cube([7.35,9,3.3]);
color("#222") translate([-34,-40,0]) cube([13.6,10.5,8.7]);
color([0.15,0.6,0.9]) translate([18,37.0,1]) sphere(r=2.2); color([0.15,0.6,0.9,0.12]) translate([18,37.0,1]) sphere(r=15);
color("darkorange") for (s = [[[0,-14.8,-1.2],[0,-21.5,-1.2]], [[0,-21.5,-1.2],[0,-21.5,0]], [[0,-21.5,0],[0,-21.5,0]]]) hull() for (q = s) translate(q) sphere(r=0.9, $fn=10);
color("forestgreen") { translate([-25.5,0,2]) rotate([0,-90,0]) cylinder(r=1.2, h=22.5); translate([-48,0,2]) rotate([0,-90,0]) cylinder(r1=3, r2=0, h=5); }
color("forestgreen") { translate([25.5,0,2]) rotate([0,90,0]) cylinder(r=1.2, h=22.5); translate([48,0,2]) rotate([0,90,0]) cylinder(r1=3, r2=0, h=5); }
difference() { color([0.62,0.68,0.78,0.30]) rbox(-44,44,-42,-18,-3,14,4); for (sg = [-1, 1]) { translate([sg * 25.5, 0, -60]) cylinder(r = 11, h = 120); translate([sg > 0 ? 25.5 : -125.5, -11, -60]) cube([100, 22, 120]); } }
difference() { color([0.62,0.68,0.78,0.30]) rbox(-44,44,18,48,-3,14,4); for (sg = [-1, 1]) { translate([sg * 25.5, 0, -60]) cylinder(r = 11, h = 120); translate([sg > 0 ? 25.5 : -125.5, -11, -60]) cube([100, 22, 120]); } }
difference() { color([0.62,0.68,0.78,0.30]) rbox(-30,-10,-18,18,4.5,8,1); for (sg = [-1, 1]) { translate([sg * 25.5, 0, -60]) cylinder(r = 11, h = 120); translate([sg > 0 ? 25.5 : -125.5, -11, -60]) cube([100, 22, 120]); } }
