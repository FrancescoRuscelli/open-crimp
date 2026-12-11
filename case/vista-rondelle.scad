// Solo per guardare: dove stanno le due rondelle (ROSSE). Non è un pezzo da stampare.
// Piano azzurro e base scura, trasparenti; la piastra della cella è grigia. Lato fisso = estremo -X (fori Ø6 e perni).
use <open-crimp.scad>
esploso = false;   // true: piano e rondelle sollevati, per vedere i perni sotto
$vpt = [-30, 0, 5]; $vpr = [60, 0, 35]; $vpd = 190;
up = esploso ? 1 : 0;
plate();
color("red") translate([0, 0, 6*up]) washers();
color("#5da9e9", 0.35) translate([0, 0, 14*up]) deck();
color("#3a4046", 0.25) base();
