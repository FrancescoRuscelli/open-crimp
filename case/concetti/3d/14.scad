$fn = 48;
module rbox(x0, x1, y0, y1, z0, z1, r) { r2 = max(0.01, min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01)); hull() for (x = [x0 + r2, x1 - r2], y = [y0 + r2, y1 - r2]) translate([x, y, z0]) cylinder(r = r2, h = z1 - z0); }
module pr(pts, a, b, h0, h1) { if (a == "top") translate([0, 0, h0]) linear_extrude(h1 - h0) polygon(pts); else if (a == "side") rotate([90, 0, 0]) translate([0, 0, -h1]) linear_extrude(h1 - h0) polygon(pts); else rotate([90, 0, 90]) translate([0, 0, h0]) linear_extrude(h1 - h0) polygon(pts); }
color("#8a8f96") difference() { translate([-40,-20,0]) cube([80,40,4]); for (x = [-25.5, 25.5]) translate([x,0,-1]) cylinder(r=8.5, h=6); for (x = [-20, 20], y = [-20, 20]) translate([x,y,-1]) cylinder(r=3, h=6); }
color("gold") translate([-7,-14.8,-2.5]) cube([14,21,2.5]);
color("purple") translate([-28,-35,4.8]) cube([20,22,2.8]);
color("orange") translate([-12.5,-12,5]) cube([25,32,10]);
color("crimson") translate([10.5,-38,-3]) cube([28,17.3,4.5]);
color("silver") translate([32.15,-33.85,-1.7999999999999998]) cube([7.35,9,3.3]);
color("royalblue") translate([-22,20,15.5]) cube([22.5,18,4.3]);
color("silver") translate([-23.9,24.5,16.5]) cube([7.35,9,3.3]);
color([0.15,0.6,0.9]) translate([0.5,29.0,16.5]) sphere(r=2.2); color([0.15,0.6,0.9,0.12]) translate([0.5,29.0,16.5]) sphere(r=15);
color("darkorange") for (s = [[[0,-14.8,-1.2],[0,-21.5,-1.2]], [[0,-21.5,-1.2],[-8,-21.5,4.8]], [[-8,-21.5,4.8],[-8,-21.5,4.8]]]) hull() for (q = s) translate(q) sphere(r=0.9, $fn=10);
color("forestgreen") { translate([-25.5,0,2]) rotate([0,-90,0]) cylinder(r=1.2, h=28.5); translate([-54,0,2]) rotate([0,-90,0]) cylinder(r1=3, r2=0, h=5); }
color("forestgreen") { translate([25.5,0,2]) rotate([0,90,0]) cylinder(r=1.2, h=28.5); translate([54,0,2]) rotate([0,90,0]) cylinder(r1=3, r2=0, h=5); }
difference() { color([0.62,0.68,0.78,0.30]) intersection() { union() {pr([[-50, -44], [50, -44], [50, -38], [-50, -38]], "top", 0, -6, 27); pr([[-50, 38], [50, 38], [50, 44], [-50, 44]], "top", 0, -6, 27); pr([[-50, -44], [-44, -44], [-44, 44], [-50, 44]], "top", 0, -6, 27); pr([[44, -44], [50, -44], [50, 44], [44, 44]], "top", 0, -6, 27);} union() {pr([[-50, -5], [50, -5], [50, -1], [-50, -1]], "side", 0, -45, 45); pr([[-50, 22], [50, 22], [50, 26], [-50, 26]], "side", 0, -45, 45); pr([[-50, -5], [-46, -5], [-46, 26], [-50, 26]], "side", 0, -45, 45); pr([[46, -5], [50, -5], [50, 26], [46, 26]], "side", 0, -45, 45);} union() {pr([[-44, -5], [44, -5], [44, -1], [-44, -1]], "sec", 0, -51, 51); pr([[-44, 22], [44, 22], [44, 26], [-44, 26]], "sec", 0, -51, 51); pr([[-44, -5], [-40, -5], [-40, 26], [-44, 26]], "sec", 0, -51, 51); pr([[40, -5], [44, -5], [44, 26], [40, 26]], "sec", 0, -51, 51);} } for (sg = [-1, 1]) { translate([sg * 25.5, 0, -60]) cylinder(r = 11, h = 120); translate([sg > 0 ? 25.5 : -125.5, -11, -60]) cube([100, 22, 120]); } }
difference() { color([0.62,0.68,0.78,0.30]) rbox(-30,10,-36,30,-3,20,3); for (sg = [-1, 1]) { translate([sg * 25.5, 0, -60]) cylinder(r = 11, h = 120); translate([sg > 0 ? 25.5 : -125.5, -11, -60]) cube([100, 22, 120]); } }
