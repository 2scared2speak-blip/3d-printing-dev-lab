#import "../lib.typ": *
#part("Design", [Twenty-five models you can print, change and share. Each one is a short program, so a new size costs seconds.])

== Libraries for models
#ix("trimesh", "NumPy", "CadQuery", "build123d", "SolidPython", "OpenSCAD", "meshio", "Pillow", "manifold3d")
Two ways exist to describe a solid. A *mesh* is a skin of triangles: simple, runs everywhere. *Exact geometry* (B-Rep) keeps true circles and edges, so you can round an edge later or export STEP, but it needs a large CAD engine.

#tbl((auto, 1.2fr, 1.2fr, 1.1fr, 1fr), [Library], [What it is, strong points], [Limits], [Termux], [Best place],
  [trimesh], [Reads, checks, changes and saves meshes], [Cutting and joining needs an engine such as manifold3d or OpenSCAD], [Works], [Phone and PC],
  [NumPy], [Fast calculation with many points], [Not a CAD program], [Works, from `pkg`], [Phone and PC],
  [OpenSCAD], [CAD as a small language, reliable cutting], [Rounded edges are hard work], [Works, 2021 release], [Phone],
  [SolidPython2], [Writes OpenSCAD files from Python], [Needs OpenSCAD for the result], [Works], [Phone],
  [CadQuery], [Exact geometry, fillets, STEP], [Large installation], [Does not run], [PC],
  [build123d], [Exact geometry in modern Python style], [Large installation], [Does not run], [PC],
  [manifold3d], [Very fast and robust mesh cutting], [Only an engine, few shapes], [Build fails], [PC],
  [meshio], [Translates mesh formats for simulation], [Not for design], [Works], [PC],
  [Pillow], [Pictures: read, resize, grey values], [Not a 3D library], [Works, from `pkg`], [Phone and PC])

*Recommendation:* use `trimesh` with NumPy on both devices, OpenSCAD as the cutting engine on the phone and manifold3d on the PC. That is exactly what `lab3d` does. Use build123d or CadQuery on the PC when you need fillets or STEP.

=== The same part in five languages

A plate of 40 × 20 × 5 mm with a 6 mm hole.

*trimesh with lab3d* #both
```python
from lab3d import circle, extrude, rect, save_stl
save_stl(extrude([rect(40, 20)], 5, holes=[circle(6)]), "plate")
```
*OpenSCAD* #both
```scad
difference() {
  translate([-20, -10, 0]) cube([40, 20, 5]);
  translate([0, 0, -1]) cylinder(d=6, h=7, $fn=64);
}
```
*SolidPython2* #both
```python
from solid2 import cube, cylinder
part = cube([40, 20, 5]).translateX(-20).translateY(-10) - cylinder(d=6, h=7, _fn=64).translateZ(-1)
part.save_as_scad("plate.scad")
```
*CadQuery* #windows
```python
import cadquery as cq
part = cq.Workplane("XY").box(40, 20, 5).faces(">Z").workplane().hole(6).edges("|Z").fillet(3)
cq.exporters.export(part, "plate.step")
```
*build123d* #windows
```python
from build123d import *
with BuildPart() as p:
    Box(40, 20, 5)
    Hole(radius=3)
    fillet(p.edges().filter_by(Axis.Z), radius=3)
export_step(p.part, "plate.step")
```
The CadQuery and build123d examples follow the libraries' documentation and need a PC installation. They are not part of this project's automatic tests.

*A picture becomes a relief* with Pillow and NumPy: `np.asarray(Image.open("photo.jpg").convert("L").resize((100, 75)))` gives one brightness value per point. Use it as height and you have a lithophane.

=== The lab3d library
#ix("lab3d")
`lab3d` is this project's own library, 530 lines in total. You can read all of it in one evening.

#tbl((1.35fr, 1.5fr), [Function], [Does],
  [`circle`, `rect`, `rounded_rect`, `slot`, `polygon_ngon`], [Make flat outlines],
  [`extrude(outlines, height, holes=[...])`], [Pulls outlines up to a solid],
  [`box`, `cylinder`, `rounded_box`], [Ready solids. *`cylinder` takes the diameter.*],
  [`loft(outlines, heights)`], [Skin through many outlines, for twisted shapes],
  [`thread`, `gear_outline`], [Screw threads and gears from formulas],
  [`text_polys(text, size, stroke)`], [Letters with even strokes that print well],
  [`union`, `difference`, `intersection`], [Join, cut, keep the common part],
  [`move`, `rotate`, `upright`, `on_bed`], [Placement],
  [`save_stl(mesh, name)`], [Checks first, then saves in `models/`. Refuses broken models],
  [`save_3mf([(name, mesh, colour), ...], name)`], [One object with several coloured parts])

The heart of the library sends all cutting to whichever engine exists:
#src("lab3d/csg.py")
The colour export writes the 3MF file directly, so each part gets a filament number. OrcaSlicer read these numbers correctly in our test.
#src("lab3d/export.py")
And this check runs before every save:
#src("lab3d/check.py")

=== Rules for parts that fit
#ix("tolerance", "clearance")
#tbl((1.3fr, auto, 1.6fr), [Fit], [Gap per side], [Used in],
  [Press fit, stays forever], [0.05 mm], [Caps of the gear demo (project 24)],
  [Tight, by hand], [0.15 mm], [Knob on a shaft (23)],
  [Lid, plug], [0.25 mm], [Electronics box, rack (7, 16, 21)],
  [Turning on a pin], [0.25 mm], [Gears (24)],
  [Screw thread], [0.35 mm], [Jar (15)],
  [Hinge], [0.35 mm], [Hinged box (19)])
These are starting values for a well-calibrated 0.4 mm nozzle, not measurements of your printer. Print project 1, measure it, then change the option `gap` in the script.

== Twenty-five projects <projects>
#ix("projects")
All projects work the same way:

+ *Make the model:* `python projects/p01_calibration_cube.py`. Add `--help` to see its options.
+ *Check it:* `python scripts/validate_models.py`
+ *Move it to the PC* (phone only): `cp models/p01*.stl ~/storage/downloads/`, then share it. Or push the *code* to GitHub and run it on the PC.
+ *Import it:* Creality Print → choose *K2 0.4 nozzle* → drag the file onto the plate.
+ *Slice, look at every layer in the preview, print.*

#flow([*Script* \ sizes as options], [*Checks* \ closed? size?], [*Model file* \ STL or 3MF], [*Creality Print* \ settings, preview], [*K2* \ first layer!], [*Measure* \ change the option])

#cmd(both, ```bash
python scripts/build_all.py
python scripts/validate_models.py
```, [Builds all 25 projects with their normal sizes and checks each file.],
  see: [`25/25 ok`, then a table that ends with `48 files checked, 0 with problems`.],
  fail: [`No boolean engine found`: on the phone `pkg install openscad`, on the PC `pip install manifold3d`.])

=== Settings for all projects
#ix("slicer settings", "PLA", "PETG", "TPU")
Start with the K2 profile "0.20 mm" and Creality's matching filament profile. Change only what a project mentions.

#tbl((auto, auto, auto, auto, 1fr), [Material], [Nozzle], [Bed], [Fan], [Use it for],
  [PLA], [220 °C], [50 °C], [high], [Signs, trays, models. Becomes soft in a hot car.],
  [PETG], [250 °C], [70 °C], [medium], [Brackets, boxes, clips. Tougher, pulls strings.],
  [TPU], [220 °C], [40 °C], [medium], [Bumper case. *From the spool holder, not through the CFS.*],
  [ABS / ASA], [250 / 260 °C], [100 / 90 °C], [low], [Heat, outdoors. Lid closed, room well aired.])
These are the values of the official K2 profiles in OrcaSlicer 2.5.4. The label on your spool has priority.

*About the times:* they are slicer estimates for the 0.20 mm profile, 15 % infill and Hyper PLA (TPU for project 18). They do not include heating and levelling. For multicolour prints, add several minutes and extra filament for each colour change.

*About multicolour:* a `.3mf` file from these scripts opens as one object with named parts. Give each part its filament in the object list. If your slicer version ignores the colours, import the single STL files together and answer *Yes* when asked to load them as one object with several parts.

*If printing goes wrong* in any project, use the tables in chapter 27.

#let project(n, file, img, title, diff, mats, time, dims, purpose, run, colours, settings, check, problems, better, software: "lab3d") = {
  pagebreak(weak: true)
  ix(title)
  [=== Project #n: #title]
  grid(columns: (1fr, 2.35in), gutter: 14pt, {
    stars(diff)
    parbreak()
    purpose
    set text(size: 9pt)
    grid(columns: (66pt, 1fr), row-gutter: 6pt,
      text(weight: "bold", fill: slate)[Size], [#dims],
      text(weight: "bold", fill: slate)[Material], [#mats],
      text(weight: "bold", fill: slate)[Estimate], [#time #text(fill: slate)[(slicer)]],
      text(weight: "bold", fill: slate)[Software], [#software])
  }, align(center, image("../../previews/" + img + ".png", width: 100%)))
  code-box(title: "Make it (Android and Windows, environment active)", raw(run, lang: "bash", block: true))
  { set text(size: 9.2pt)
    grid(columns: (82pt, 1fr), row-gutter: 7pt,
    text(weight: "bold", fill: navy)[In the slicer], [#settings],
    text(weight: "bold", fill: navy)[Colours and CFS], [#colours],
    text(weight: "bold", fill: green)[Check it], [#check],
    text(weight: "bold", fill: red)[Problems], [#problems],
    text(weight: "bold", fill: amber)[Make it better], [#better]) }
  src("projects/" + file + ".py")
}
#let single = [One colour. Any CFS slot with the right material.]

#project(1, "p01_calibration_cube", "p01", "Calibration cube", 1, [PLA, 3.6 g], [16 min], [20 × 20 × 20 mm],
  [Shows whether your printer makes the size you asked for. Print it again for each new material.],
  "python projects/p01_calibration_cube.py\npython projects/p01_calibration_cube.py --size 25", single,
  [Letters X and Y point along the axes. Do not rotate the cube. No support, no brim.],
  [Let it cool. Measure all three directions in the middle of the faces, not at the bottom edge. 19.9 to 20.1 mm is good.],
  [Bottom edge wider than the rest ("elephant foot"): first layer pressed too hard or bed too hot. X and Y differ: check the belts with the printer's own calibration before you change numbers.],
  [Add a hole and a pin, so you can also test your gap values.])
#project(2, "p02_nameplate", "p02", "Personal nameplate", 1, [PLA, 8.5 g], [16 min + colour changes], [95.5 × 34 × 4.2 mm for MAKER],
  [Your first two-colour print. Raised letters need only one or two colour changes, so little filament is wasted.],
  "python projects/p02_nameplate.py --text \"ALEX\"\npython projects/p02_nameplate.py --text \"LAB 3\" --size 22 --no-holes",
  [Open `p02_nameplate.3mf`. Part *plate* = dark filament, part *letters* = light filament.],
  [Flat on the plate. Turn on *Ironing: top surfaces* for a smooth plate if you have time.],
  [In the preview, choose "Filament": the colour must change exactly at 3.0 mm height.],
  [A character is refused: the letters contain A to Z, digits and simple signs. Letters come off: raise the nozzle temperature by 5 °C.],
  [Put a small icon beside the name, or use `loft` for sloped edges.])
#project(3, "p03_keychain", "p03", "Name keychain", 1, [PETG or PLA, 2.5 g], [6 min], [63.7 × 17 × 3.2 mm],
  [Quick present. PETG survives pockets and keys better than PLA.],
  "python projects/p03_keychain.py --text MAKER", [One colour. For two colours add a colour change at the letter height in the preview slider.],
  [4 walls, so the ring is solid.], [Pull hard on the ring. It must not split.],
  [Stringing with PETG: dry the filament, see chapter 27.], [Add a slot for a shopping-cart coin.])
#project(4, "p04_cable_organizer", "p04", "Cable organizer", 1, [PLA or PETG, 4.1 g], [10 min], [46 × 22 × 7.6 mm for 5 cables],
  [Holds cables at the edge of the desk. The channels are a little narrower at the top, so cables click in.],
  "python projects/p04_cable_organizer.py --cables 3 --diameter 6", single,
  [Flat side down. No support. Double-sided tape underneath.], [The cable goes in with light pressure and does not fall out when you turn the part over.],
  [Cable too tight: measure the cable, set `--diameter` 0.3 mm larger. Arms break: use PETG.], [Different diameters in one holder: pass a list instead of one number.])
#project(5, "p05_phone_stand", "p05", "Phone stand", 2, [PLA, 47.7 g], [1 h 17 min], [82.5 × 93 × 70 mm],
  [One profile, pulled to full width: strong, and no support needed. Has an opening for the charging cable.],
  "python projects/p05_phone_stand.py --phone 11 --angle 65", single,
  [It lies on its side. Keep it that way: the layers then run along the arms.], [Stand it on the desk with the phone and push the phone's top corner. It should not tip.],
  [Tips backwards: smaller angle. Phone does not fit: `--phone` is the thickness including the case.], [Round the front lip, or add a charging-coil holder.])
#project(6, "p06_storage_tray", "p06", "Storage tray", 1, [PLA, 43.4 g], [59 min], [120 × 80 × 25 mm, 3 × 2 compartments],
  [Sorts screws, nozzles and SD cards. Choose the number of compartments.],
  "python projects/p06_storage_tray.py --cols 4 --rows 2", single,
  [2 walls are enough. No support.], [Compartments empty and clean, base flat on the table.],
  [Corners lift: clean the plate, add a brim. Thin walls missing: keep `wall` at 1.2 mm or more.], [Add a label strip in a second colour.])
#project(7, "p07_electronics_enclosure", "p07", "Electronics enclosure", 2, [PETG, 25 + 11 g], [39 min + 17 min], [74.8 × 54.8 × 30 mm, lid 7 mm high],
  [Box with four screw posts for a board, a cable opening and a lid that pushes in.],
  "python projects/p07_electronics_enclosure.py --inner 80 55 30 --holes 68 45", single,
  [Print both parts with the flat side down. 3 walls.], [Put the board in *before* printing the lid. Lay it on a paper print of the hole spacing first.],
  [Holes do not match: measure from hole centre to hole centre. Lid loose: `gap` 0.20. Lid too tight: 0.30.], [Holes for a display, wall mounts. Never use a home-made box for mains voltage.])
#project(8, "p08_cardputer_stand", "p08", "Cardputer ADV stand", 2, [PLA or PETG, 26.8 g], [34 min], [90 × 47 × 33 mm],
  [Holds the Cardputer ADV (84 × 54 × 19.6 mm) like a small monitor beside the printer. The lip leaves the middle open.],
  "python projects/p08_cardputer_stand.py --tilt 35", single,
  [As generated, flat side down. No support.], [The device sits without wobbling, keys and ports are free.],
  [A different device: change `device` in the code, using M5Stack's size drawing.], [Add a cable channel, or combine it with the holder of project 13.])
#project(9, "p09_wall_bracket", "p09", "Adjustable wall bracket", 3, [PETG, 12.3 g each], [28 min each], [two angles, 70 × 70 × 30 mm],
  [Two angles with long holes, joined with two M5 screws, so height and distance stay adjustable.],
  "python projects/p09_wall_bracket.py --leg 80 --width 35", single,
  [Print them lying on the side. 5 walls, 40 % infill. Layers then follow the bend, which is where the load is.],
  [Hang a test weight low above the floor for one day. Look for white marks in the bend.],
  [Cracks in the bend: printed standing up, or too few walls.], [Rib in the corner. *No loads above people, no shelves for heavy things.* A printed bracket has no certified strength.])
#project(10, "p10_multicolor_sign", "p10", "Multicolour sign", 3, [PLA, 14.6 g in three colours], [31 min + 6 colour changes], [134.8 × 42 × 3.4 mm],
  [Three aligned parts: base, border and text. This is the main CFS exercise, step by step in chapter 14.],
  "python projects/p10_multicolor_sign.py --text WORKSHOP",
  [Base = dark blue, border = orange, text = white. All three must be PLA. White over dark needs the largest flushing amount.],
  [Turn on the *prime tower*. Keep *flush into infill* off, because light parts would show dark spots.],
  [`python tools/gcode_report.py plate_1.gcode` shows the tools and grams per colour.], [Colours look dirty: raise the flushing volume for dark → light. Text shifted: the parts were not imported as one object.],
  [Print the letters *into* the base: cut them out with `difference`. That gives a flat sign with more colour changes.])
#project(11, "p11_drawer_organizer", "p11", "Parametric drawer organizer", 2, [PLA, 29.5 g], [45 min], [102.8 × 49.8 × 40 mm for 2 × 1],
  [Bins in a 50 mm grid, with room between them. Joined with dovetails, so they do not slide around.],
  "python projects/p11_drawer_organizer.py --nx 3 --ny 2 --height 45", single,
  [No support. Speed counts here: 0.28 mm layers save about a third.], [Two bins must slide together without force. Test with two 1 × 1 bins first.],
  [Dovetail too tight: raise `gap` by 0.05.], [A script that reads your drawer's size and prints the list of bins.])
#project(12, "p12_gridfinity_bin", "p12", "Gridfinity-compatible bin", 3, [PLA, 18.8 g], [33 min], [83.5 × 41.5 × 28 mm for 2 × 1 × 4],
  [Follows the widely used 42 mm grid that Zack Freedman made public under the MIT licence. Dimensions were compared with the `standard.scad` file of kennetek/gridfinity-rebuilt-openscad.],
  "python projects/p12_gridfinity_bin.py --nx 2 --ny 1 --nz 6 --cols 2", single,
  [Feet down. No support, their slopes are 45°.], [Sits flat in a baseplate from another maker and stacks on another bin.],
  [Feet rough: more cooling, slower overhangs.], [Magnet holes, label tab, scoop at the front.])
#project(13, "p13_tool_holder", "p13", "Tool holder", 2, [PETG, 22.6 g], [45 min], [102 × 45 × 36 mm],
  [Shelf with holes for screwdrivers and pliers, two ribs and two screw holes.],
  "python projects/p13_tool_holder.py --holes 6 6 8 10", single,
  [Prints with the *wall plate down*. Then the layers run across the bend. 4 walls.], [Load it with your tools for a day before you trust it.],
  [Holes too small: circles shrink a little, add 0.4 mm.], [A holder that hangs on a pegboard.])
#project(14, "p14_spur_gears", "p14", "Spur gears", 3, [PETG or PLA, 2.4 + 7.6 g], [9 min + 22 min], [28 and 52 mm wide, 8 mm thick],
  [Real involute teeth from the formula, 12 and 24 teeth. Their shafts belong 36 mm apart.],
  "python projects/p14_spur_gears.py --module 2 --teeth 30 15 --bore 5.3", single,
  [Flat. 4 walls. Outer walls at 100 mm/s or slower for clean teeth.], [Two gears roll without jamming at the distance `module × (z1 + z2) / 2`.],
  [Jams: larger `backlash` in `gear_outline`, or 0.1 mm more distance. Slips: less.], [Helical teeth: turn the outline while going up with `loft`.])
#src("lab3d/gears.py")
#project(15, "p15_threaded_container", "p15", "Threaded container", 4, [PLA or PETG, 28.9 + 9.7 g], [54 min + 19 min], [53.5 mm wide, 57 mm high, lid 15 mm],
  [Jar with a coarse screw thread. The thread's flanks are flat enough to print without support.],
  "python projects/p15_threaded_container.py --inner 50 --height 60 --gap 0.4", single,
  [Seam at *Back* or *Aligned*, never *Random*: bumps in the thread jam.], [The lid turns with two fingers.],
  [Lid too tight: `--gap 0.45`. Do not sand first, turn it on and off ten times.], [A rubber ring for a better seal. *Not for food:* layer gaps cannot be cleaned.])
#project(16, "p16_vented_enclosure", "p16", "Vented enclosure", 3, [PETG or ASA, 33 + 14 g], [1 h 12 min + 33 min], [94.8 × 69.8 × 32 mm, lid 7 mm],
  [Like project 7, with honeycomb openings for boards that get warm.],
  "python projects/p16_vented_enclosure.py --inner 100 70 35", single,
  [No support: the small bridges in the honeycomb hold themselves.], [Run your board for an hour in the closed box and measure its temperature.],
  [Strings in the honeycomb: dry filament.], [Mounting for a 40 mm fan.])
#project(17, "p17_geometric_art", "p17", "Multicolour geometric art", 3, [PLA, 32.6 g in four colours], [1 h 16 min + 10 colour changes], [120 × 120 × 2.4 mm],
  [A cosine wave decides the colour of each hexagon. All colours sit in the same few layers, so there are few changes.],
  "python projects/p17_geometric_art.py --size 100 --waves 3", [Uses all four CFS slots: *base*, *deep*, *bright*, *light*.],
  [Prime tower on. Large flat part: clean the plate very well.], [In the preview, each tile has one colour and no gaps.],
  [Corner lifts: brim, no draught. Tiles missing: no tile may be smaller than 0.8 mm.], [Your own formula in `wave`, or colours from a picture with Pillow.])
#project(18, "p18_cardputer_case", "p18", "Cardputer ADV bumper", 4, [TPU 95A, 13.9 g], [1 h 43 min], [89.4 × 59.4 × 22.7 mm],
  [Soft corners around the Cardputer ADV. The middle of all sides stays open for ports and keys.],
  "python projects/p18_cardputer_case.py --gap 0.2", [TPU does *not* go through the CFS. Load it from the spool holder, as shown in chapter 14.],
  [TPU profile. Dry the filament first. Back down, no support.], [The device clicks in and all ports are free.],
  [Many strings: dry it again. Too loose: `--gap 0.1`.], [Loop for a wrist strap.])
#project(19, "p19_hinged_box", "p19", "Hinged box", 4, [PLA or PETG, 21.4 + 13.9 g], [33 min + 22 min], [80 × 57.4 × 25.5 mm, lid 13.5 mm],
  [The hinge pin is a piece of 1.75 mm filament. Needs no screws.],
  "python projects/p19_hinged_box.py --length 100 --width 60", [Base and lid in two colours look good, and cost no colour change when printed separately.],
  [Open sides up. No support.], [Push the pin through all five knuckles. The lid falls shut by its own weight.],
  [Pin does not fit: clean the hole with a 2 mm drill by hand. Hinge stiff: gap 0.45.], [A clasp in front, like the hook of project 20.])
#project(20, "p20_snap_box", "p20", "Snap-fit box", 4, [PETG, 18 + 6.6 g], [30 min + 15 min], [64.8 × 44.8 × 27 mm, lid 16 mm],
  [Two hooks on the lid click into windows. The script calculates how far the plastic stretches: 1.2 %, which PETG survives many times.],
  "python projects/p20_snap_box.py --inner 70 45 25", single,
  [Lid with hooks up. 4 walls, slow for the hooks: they are small and need cooling.], [Close it ten times. You should hear a click.],
  [Hook breaks: PLA is brittle, take PETG, or lengthen the arm. Double length means a quarter of the strain.], [Openings to press the hooks from outside.])
#project(21, "p21_modular_rack", "p21", "Modular rack", 3, [PLA, 42.7 g per level], [1 h 33 min], [130 × 100 × 55 mm],
  [Stackable levels for small computers or power supplies, with air slots in the floor.],
  "python projects/p21_modular_rack.py --length 150 --width 110 --height 60", single,
  [Feet down. Brim for the posts if the plate is not perfect.], [Stack two levels and shake the upper one.],
  [Pegs too tight: `gap` 0.30.], [Side panels, cable clips, level for a 40 mm fan.])
#project(22, "p22_twisted_sculpture", "p22", "Twisted sculpture", 2, [Silk PLA, 94 g], [1 h 49 min], [79 × 78 × 110 mm],
  [A rounded star that turns while it grows. For a light vase, slice it in *spiral vase* mode with one wall.],
  "python projects/p22_twisted_sculpture.py --lobes 5 --twist 180", [Rainbow filament looks best. It needs no CFS change.],
  [Vase mode: 1 wall, no top, 3 bottom layers.], [Surface without visible steps on the sides.],
  [Steps on flat areas: thinner layers near the top, see chapter 19.], [Change `swell` to draw your own silhouette.])
#project(23, "p23_replacement_knob", "p23", "Replacement knob", 2, [PETG or ABS, 3.8 g], [15 min], [26 mm wide, 17 mm high],
  [For a broken knob with a D-shaped shaft. This is how you repair: measure, model, test, correct.],
  "python projects/p23_replacement_knob.py --shaft 6.0 --flat 4.5 --diameter 30", [Paint the pointer line, or give it a second colour.],
  [Opening down, 5 walls.], [First print only the lowest 5 mm to test the fit.],
  [Slips: measure across the flat side again. Splits: more walls.], [Slot for a metal spring. Not for gas valves, ovens or safety switches.])
#project(24, "p24_gear_demo", "p24", "Printable mechanical demonstrator", 4, [PLA, 28 g in total], [about 1 h 13 min], [base 105 × 42 × 17.5 mm],
  [Five different parts: turn the large gear with the handle, the small one turns twice as fast in the other direction.],
  "python projects/p24_gear_demo.py --gap 0.25", [Print each part in its own colour. No changes needed during the print.],
  [Print *two* caps. All parts flat.], [Gears turn freely. The caps stay on without glue.],
  [Gear stiff: remove the first-layer edge in the bore with a knife. Caps loose: a drop of glue on the *post*, not the gear.], [A third gear, or a crank slider.])
#project(25, "p25_qr_plaque", "p25", "QR-code plaque", 2, [PLA, 10.6 g], [21 min + colour change], [66 × 66 × 2.8 mm],
  [Opens your repository, your contact page or guest Wi-Fi. Four fields of empty border, as the QR standard asks.],
  "python projects/p25_qr_plaque.py --data \"https://github.com/\" --module 2", [White plate, black code. Dark on light: many phones cannot read it the other way round.],
  [Matt filament reflects less. No ironing.], [Scan it with two different phones from 30 cm.],
  [Not readable: larger `--module`, or shorter text.], [A Wi-Fi code contains the password in readable form. Use a guest network.],
  software: "lab3d, qrcode")

== A designer on your phone, and words to CAD
#ix("web CAD", "OpenSCAD")
=== CAD in the browser

`webcad` is a small CAD program with a web page. Move the sliders on the phone, look at the part, download the STL.
#fig(image("../img/webcad.png", height: 4.2in), [The tray designer in a phone-sized browser window])
#cmd(both, ```bash python webcad/app.py```, [Starts it at `http://127.0.0.1:8085`, reachable only from this device.],
  see: [The page shows the size, volume and a turning model.], fail: [An error text in red under the sliders tells you which size is impossible.])
It has three layers, and you can copy this pattern for each design: *check the input* → *build the part* → *check the mesh and send it*.
#src("webcad/app.py")
#src("webcad/page.html", lang: "html")
*Ideas:* save designs in SQLite, more part types, 3MF with colours.

=== From words to a model
#ix("AI-assisted CAD")
Language models write convincing CAD code that may be wrong, and running unknown code is risky. The safe way is a detour: the words become a short list of *checked numbers*, and your own template builds the part.

#flow([*Words* \ "a tray 80 by 50..."], [*Numbers* \ JSON], [*Limits* \ checked by code], [*Template* \ OpenSCAD], [*Mesh check*], [*Your eyes* \ then print])

#cmd(both, ```bash
python rebuild/spec_to_cad.py "a tray 80 x 50 x 25 mm with 3 compartments and 2 mm walls" -o part.scad
openscad -o part.stl part.scad
```, [Reads sizes with simple rules. With `--ollama MODEL` a local model does the reading, and the same limits apply to its answer.], see: [The numbers and the name of the file:])
#out("handbook/out/spec.txt")
#src("rebuild/spec_to_cad.py")
