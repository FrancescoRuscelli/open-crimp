$fn = 48;
module rbox(x0, x1, y0, y1, z0, z1, r) { r2 = max(0.01, min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01)); hull() for (x = [x0 + r2, x1 - r2], y = [y0 + r2, y1 - r2]) translate([x, y, z0]) cylinder(r = r2, h = z1 - z0); }
module pr(pts, a, b, h0, h1) { if (a == "top") translate([0, 0, h0]) linear_extrude(h1 - h0) polygon(pts); else if (a == "side") rotate([90, 0, 0]) translate([0, 0, -h1]) linear_extrude(h1 - h0) polygon(pts); else rotate([90, 0, 90]) translate([0, 0, h0]) linear_extrude(h1 - h0) polygon(pts); }
color("#8a8f96") difference() { translate([-40,-20,0]) cube([80,40,4]); for (x = [-25.5, 25.5]) translate([x,0,-1]) cylinder(r=8.5, h=6); for (x = [-20, 20], y = [-20, 20]) translate([x,y,-1]) cylinder(r=3, h=6); }
color("gold") translate([-7,-14.8,-2.5]) cube([14,21,2.5]);
color("orange") translate([-12.5,-16,4.6]) cube([25,32,10]);
color("royalblue") translate([-11,27,4]) cube([22.5,18,4.3]);
color("silver") translate([-12.9,31.5,5.000000000000001]) cube([7.35,9,3.3]);
color("crimson") translate([14,-38,-3]) cube([28,17.3,4.5]);
color("silver") translate([35.65,-33.85,-1.7999999999999998]) cube([7.35,9,3.3]);
color("purple") translate([-10,-38,-3]) cube([20,22,2.8]);
color("#222") translate([-38,27,0]) cube([13.6,10.5,8.7]);
color([0.15,0.6,0.9]) translate([11.5,36.0,5]) sphere(r=2.2); color([0.15,0.6,0.9,0.12]) translate([11.5,36.0,5]) sphere(r=15);
color("darkorange") for (s = [[[0,-14.8,-1.2],[0,-21.5,-1.2]], [[0,-21.5,-1.2],[0,-21.5,-3]], [[0,-21.5,-3],[0,-21.5,-3]]]) hull() for (q = s) translate(q) sphere(r=0.9, $fn=10);
color("forestgreen") { translate([-25.5,0,2]) rotate([0,-90,0]) cylinder(r=1.2, h=25.5); translate([-51,0,2]) rotate([0,-90,0]) cylinder(r1=3, r2=0, h=5); }
color("forestgreen") { translate([25.5,0,2]) rotate([0,90,0]) cylinder(r=1.2, h=25.5); translate([51,0,2]) rotate([0,90,0]) cylinder(r1=3, r2=0, h=5); }
difference() { color([0.62,0.68,0.78,0.30]) intersection() { union() {pr([[-47, -40], [47, -40], [47, 48], [-47, 48]], "top", 0, -7, 23);} union() {pr([[-47, -6], [47, -6], [47, 16], [30, 22], [-30, 22], [-47, 16]], "side", 0, -41, 49);} union() {pr([[-40, -6], [48, -6], [48, 14], [30, 22], [-25, 22], [-40, 16]], "sec", 0, -48, 48);} } for (sg = [-1, 1]) { translate([sg * 25.5, 0, -60]) cylinder(r = 11, h = 120); translate([sg > 0 ? 25.5 : -125.5, -11, -60]) cube([100, 22, 120]); } }
color("gold") translate([0,40,20.8]) cylinder(r=1.25, h=1.4, $fn=20);
color("gold") translate([31,-34,20.8]) cylinder(r=1.25, h=1.4, $fn=20);
color("gold") translate([25,-34,20.8]) cylinder(r=1.25, h=1.4, $fn=20);
