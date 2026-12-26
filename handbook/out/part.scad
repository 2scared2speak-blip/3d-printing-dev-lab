// Made by spec_to_cad.py from: tray 80 x 50 x 25 mm, wall 2, 3 compartments
length = 80.0; width = 50.0; height = 25.0;
wall = 2.0; compartments = 3; holes = 0; hole = 4.4;
$fn = 48;
cell = (length - wall * (compartments + 1)) / compartments;
difference() {
  cube([length, width, height]);
  for (i = [0 : compartments - 1])
    translate([wall + i * (cell + wall), wall, wall]) cube([cell, width - 2 * wall, height]);
  if (holes > 0) for (i = [1 : holes])                 // through the front wall
    translate([length * i / (holes + 1), -1, height / 2])
      rotate([-90, 0, 0]) cylinder(d = hole, h = wall + 2);
}
