// Interfaccia meccanica condivisa dai due allestimenti BX, senza duplicare la base.
use <open-crimp-wh-c06.scad>
module bx_base() { base(); }
module bx_plate() { plate(); }
module bx_washers() { washers(); }
module bx_socket() { tongue(0.3); } // stesso gioco del coperchio WH-C06
