#import "../lib.typ": *
#part("Experiment", [Curved layers, evolving structures, software you rebuild yourself, and small electronics beside the printer. Look at it on the screen first. Print later, if at all.])

== Experimental slicing and toolpaths <experimental>
#ix("experimental slicing", "non-planar", "toolpath")
Ordinary slicing cuts a part into flat, equally thick slices. That is robust, not perfect: shallow curves show steps, and layers separate more easily than they break. Research changes one assumption at a time.

=== Fifteen research areas

*State* says how close it is to your K2: *use* = in your slicer today, *simulate* = programs in this book, *research* = needs another machine or carries a risk of collision.

#tbl((auto, 1.7fr, 1.5fr, auto), [Area], [Idea], [Try it here], [State],
  [1. Non-planar layers], [Top layers follow the surface, so steps disappear], [`nonplanar_view.py`; PancakeSlicer to look at], [research],
  [2. Curved layers], [All layers are bent, for example as cones, for overhangs without support], [Read S4_Slicer, Radial_Non_Planar_Slicer], [research],
  [3. Variable layer height], [Thin layers only where the slope is shallow], [`compare_layers.py`, slicer: *Variable layer height*], [use],
  [4. Adaptive infill], [Dense only below surfaces], [Slicer: *Adaptive cubic*, *Lightning*], [use],
  [5. Multi-axis printing], [Head or bed tilts], [`fullcontrol` documentation, 5-axis models], [research],
  [6. Experimental toolpaths], [You design the line, not the solid], [`fullcontrol_vase.py`], [simulate],
  [7. Colour mixing], [Thin layers of clear colours shine through each other], [Lumina-Layers, Kromacut; test swatches], [use, with calibration],
  [8. Procedural geometry], [Formulas become shapes], [`gyroid.py`, projects 17 and 22], [use],
  [9. AI-assisted CAD], [Words become parameters], [`spec_to_cad.py`], [use],
  [10. Generative design], [The computer tries many variants and scores them], [Loop over `mini_cad.py --set`], [use],
  [11. Topology optimisation], [Material stays only where force flows], [`topology.py`], [use],
  [12. Computer vision], [A camera compares picture and expectation], [`print_inspector.py`], [use, only as a hint],
  [13. Closed-loop monitoring], [Measured values lead to a reaction], [`watch`: notifies people, does not control], [use],
  [14. Mesh repair], [Close holes and correct surfaces], [`validate_models.py`, pymeshfix], [use],
  [15. Experimental supports], [Tree supports, arcs in the air], [Slicer: *Tree*; arc-overhang to read], [use / research])

=== Why generic G-code is not safe for the K2 <gcodesafe>
#ix("G-code safety", "START_PRINT")
G-code looks like a standard, but each printer speaks a dialect. Real start lines of the official K2 profile contain commands of its own, for example `START_PRINT EXTRUDER_TEMP=220 BED_TEMP=50` and special commands for the CFS.

#tbl((1.2fr, 1.7fr), [Assumption in foreign G-code], [What can happen on a K2],
  [Homing with `G28` is enough], [Preparation, levelling and nozzle cleaning in `START_PRINT` are missing],
  [`T1` selects a second nozzle], [On the K2 it belongs to a CFS sequence with cutting, pulling and flushing],
  [The bed is 220 mm or 350 mm], [Movements outside the space, or a print in the wrong place],
  [`M600`, `M900`, `M572` do something useful], [Unknown to Klipper, or a macro with another meaning],
  [Arcs `G2` and `G3` are handled the same way everywhere], [Klipper needs the module `gcode_arcs`; accuracy depends on its setting],
  [Relative or absolute extrusion is already set], [Far too much or far too little filament],
  [The nozzle may go down between parts], [Collision with the part, the clips or the head's fan cover],
  [The end code parks correctly], [The nozzle stays hot on the part])
*Rules:*
+ Print only files sliced for *K2 standard* with the right nozzle.
+ For self-written paths: look at the path as a picture, check the limits by program, then discuss them with experienced people. This book stops before the printer.
+ `python tools/gcode_report.py FILE` shows the printer name, area, temperatures, tools and unusual commands in any file.
#out("handbook/out/gcode_report.txt")

=== Experiment 1: compare layer strategies
#ix("adaptive layers")
```bash
python experiments/compare_layers.py models/p22_twisted_sculpture.stl
```
#out("handbook/out/compare.txt")
"Mean step" is the average height of the visible stairs. Adaptive layers with 420 layers are almost as fast as 0.28 mm, but use thin layers at the flat rim. "Rough time" only counts path length and speed. Compare the lines with each other, not with a clock.
#fig(grid(columns: (1fr, 1fr, 1fr), gutter: 8pt, image("../out/slice_tray.svg", height: 2in, fit: "contain"), image("../out/slice_gear.svg", height: 2in, fit: "contain"), image("../out/slice_twist.svg", height: 2in, fit: "contain")),
  [One layer each of the storage tray, a gear and the sculpture, drawn by our own small slicer])
#src("experiments/compare_layers.py")

=== Experiment 2: gyroid, a surface from a formula
#ix("gyroid")
#grid(columns: (1fr, 2in), gutter: 14pt, [
  The gyroid is the set of points where $sin x cos y + sin y cos z + sin z cos x = 0$. It divides space into two channels, needs no support and is equally strong in many directions. The program finds the surface with marching tetrahedra, written out in full, so nothing is hidden in a library.
  ```bash
  python experiments/gyroid.py --size 30 --cell 15
  ```
], image("../../previews/x02_gyroid.png"))
#out("handbook/out/gyroid.txt")
#src("experiments/gyroid.py")

=== Experiment 3: curved layers, drawn before they are dared
#ix("collision")
A nozzle is a cone with a flat tip, not a point. If the surface is steeper than the space around the cone, the nozzle hits what it has just printed.
```bash
python experiments/nonplanar_view.py --amplitude 1.5 --wavelength 40 --cone 30
```
#out("handbook/out/nonplanar.txt")
#fig(image("../out/nonplanar.svg", width: 90%), [Side view, height exaggerated: flat layers leave steps on the slope; curved top layers follow it, but their thickness changes])
With `--amplitude 6` the same program reports a collision:
#out("handbook/out/nonplanar_bad.txt")
The 30° are an *example*. For a real K2 you would need the measured shape of nozzle, heater block, silicone sock and fan cover. Ahlers and others describe the method and printed with it on converted printers; see the sources.
#src("experiments/nonplanar_view.py")

=== Experiment 4: let material grow where it is needed
#ix("topology optimisation")
```bash
python experiments/topology.py --share 0.45
```
A beam is held on the left and pulled down on the right. The program calculates the deformation, moves material to loaded places, and repeats. At the end you see the result as characters, and as STL.
#out("handbook/out/topology.txt")
#fig(image("../../previews/x04_topology.png", height: 1.8in), [The result as a printable shape])
"Stiffer" refers to the simplified calculation in two dimensions, with equal strength in all directions. Printed parts are weaker between layers. Use it for shapes and ideas, not as a strength certificate. The method follows Sigmund's well-known 99-line program of 2001; this code is written from scratch.
#src("experiments/topology.py")

=== Experiment 5: a camera as a second pair of eyes
#ix("computer vision")
Fixed camera, fixed light, a reference picture of the same layer from a good print:
```bash
python experiments/print_inspector.py good.jpg now.jpg --heatmap difference.png
```
The program compares picture tiles and tells you where to look. It does not know *why* something changed. Shadows, colour and an open door also count as changes. That is why it never pauses a print.
#src("experiments/print_inspector.py")

=== Experiment 6: FullControl, the path is the design
#ix("FullControl")
CAD describes a solid, and a slicer finds a path for it. With FullControl you write the path directly: "go here, with this width". This makes objects possible that no slicer creates, such as one continuous rippled line.

#tbl((1fr, 1.2fr, 1.2fr), [], [CAD + slicer], [FullControl],
  [You describe], [A solid], [A list of points and states],
  [Walls and infill], [Automatic], [Your responsibility],
  [Collision, cooling], [Profiles help], [Your responsibility],
  [Good for], [Nearly everything], [Vases, textiles, research])
#cmd(windows, ```bash
pip install fullcontrol
python experiments/fullcontrol_vase.py --plot
```, [Calculates 38,401 points and opens a 3D picture in the browser. Without `--plot`, the program needs no extra package and also runs in Termux.],
  see: [Path length, weight, size:], fail: [In Termux: `pydantic-core` cannot be built. Use the website fullcontrol.xyz or PRoot.])
#out("handbook/out/vase.txt")
#src("experiments/fullcontrol_vase.py")
FullControl can also write G-code. It has no profile that was checked for the K2 in this project, so this book does not go that far. Its tutorials are Jupyter notebooks, and its documentation also shows four- and five-axis paths.

=== More ideas in finished G-code

- *Arc Welder* replaces many short lines with arcs. The file becomes smaller. OrcaSlicer's K2 profile already writes arcs: our sign contained 1,375 of them. A second conversion brings nothing.
- *Variable line width* (Arachne) is built into OrcaSlicer and Creality Print. It fills thin walls exactly.
- *Path optimisation* means less empty travel. For multicolour prints, the order of colours is more important than the order of movements.
- *Changing finished G-code* breaks times, thumbnails and checks. Always compare: `gcode_report.py old.gcode --compare new.gcode`.

== Rebuild it to understand it <rebuild>
#ix("software architecture")
You learn a program best by building a small one with the same idea. Functions and ideas are free to use; the *code, pictures and names* of others are not, unless the licence allows it. All programs here were written from scratch.

#tbl((1.2fr, 1.4fr, 1.3fr), [Known program], [Core idea], [Your version],
  [Slicer], [Cut the mesh with planes, sort lines, fill], [`rebuild/mini_slicer.py`],
  [Parametric CAD], [A list of steps with variables], [`rebuild/mini_cad.py`],
  [CAD in the browser], [Server calculates, page displays], [`webcad/`, chapter 13],
  [GitHub], [Pages on top of Git], [`rebuild/project_browser.py`],
  [AI assistant], [Suggest, show difference, ask, test], [`rebuild/mini_assistant.py`],
  [OctoPrint], [Events and plugins], [`tools/mini_events.py`],
  [Printer client library], [One class, short list of requests], [`k2monitor/moonraker.py`],
  [Spoolman], [Database and estimates], [`k2monitor/store.py`],
  [Printer panel], [Ask regularly, display], [`cardputer/k2_monitor`, chapter 22])

=== A small slicer
#ix("slicer algorithm")
#flow([*Triangles* \ of the STL], [*Cut* \ each with height z], [*Join* \ lines to outlines], [*Scan lines* \ inside or outside?], [*Picture* \ SVG])
+ A horizontal plane cuts a triangle in one line. The height z sits in the *middle* of the layer, so it rarely meets a corner exactly.
+ Lines with common ends are joined into closed outlines.
+ For infill, parallel lines run across. Each crossing with an outline changes between inside and outside. So holes work by themselves.
```bash
python rebuild/mini_slicer.py models/p06_storage_tray.stl --layer 40 -o tray.svg
```
#out("handbook/out/slicer.txt")
#src("rebuild/mini_slicer.py")
*Missing on purpose:* extrusion, speeds, temperatures, start code. *Next steps:* walls at a distance (libraries: Clipper, shapely), colours per layer, estimate of time.

=== A small CAD engine
#ix("CAD engine")
CAD programs store no finished shape but a *recipe*: parameters and steps. The recipe is JSON, and a small calculator evaluates expressions like `length - 2*wall`.
#src("rebuild/bracket.json", lang: "json")
```bash
python rebuild/mini_cad.py rebuild/bracket.json --set length=90
```
#out("handbook/out/mini_cad.txt")
#src("rebuild/mini_cad.py")
*Next steps:* save the history for undo, dependencies between steps, a page as in chapter 13.

=== Your own small GitHub
Git already knows everything. The program only asks (`git ls-files`, `git log`, `git show`) and turns the answers into pages. It also turns STL files into a rotating picture. Note `escape()`: file names and contents could otherwise run code in your browser.
```bash
python rebuild/project_browser.py .
```
#src("rebuild/project_browser.py")

=== A small AI assistant
#ix("AI assistant, own")
#flow([*Read* \ one file], [*Ask* \ model], [*Difference* \ in colour], [*You* \ yes or no], [*Test* \ pytest], [*Keep* \ or restore])
It shows what the large tools do inside. It works with every service that offers the common "chat completions" form, such as Ollama on your own computer.
```bash
export LLM_URL=http://127.0.0.1:11434/v1 LLM_MODEL=qwen2.5-coder:3b
python rebuild/mini_assistant.py lab3d/check.py "add a docstring to every function"
```
#src("rebuild/mini_assistant.py")
The automatic tests use a pretend model. They check that a refused change leaves the file alone and that a failed test restores it.

=== Structure for your own repository

```
my-tool/
  README.md  LICENSE  requirements.txt  .gitignore
  mytool/        the program
  tests/         one test file per part
  examples/      small inputs and settings
  .github/workflows/check.yml
```
Copy one program and its tests into this shape and you have an independent project. `template/` contains all of it.

== Look inside other software <explore>
#ix("source code", "Wireshark", "mitmproxy", "Ghidra", "JADX", "binwalk")
=== Find your way through an unknown project

Example: how does Moonraker answer `/server/info`? The way is the same in every project.

```bash
git clone --depth 1 https://github.com/Arksine/moonraker && cd moonraker
ls && head -60 README.md                        # 1. What is it, how is it started?
rg -n "def main|__main__" -g "*.py"             # 2. Where does it begin?
rg -n "/server/info"                            # 3. Where does the address appear?
rg -n "_handle_info_request" -A 25 moonraker    # 4. Read the function that is named there
git log --oneline -15                           # 5. What changes at the moment?
git log -S "server_info" --oneline              # 6. When did this text appear?
ls tests docs 2>/dev/null                       # 7. Examples and explanations
```
Draw what you find on *one* sheet: input → parts → output. If you can explain it to somebody, you have understood it.

#tbl((1fr, 1.3fr, 1.4fr), [Project], [Where to begin], [What you can learn],
  [OctoPrint], [`src/octoprint/plugin/`, `src/octoprint/events.py`], [Plugins with "mixins", events, settings],
  [Moonraker], [`moonraker/server.py`, `moonraker/components/`], [Components, WebSocket subscriptions],
  [Klipper], [`klippy/klippy.py`, `klippy/extras/`], [One file per printer object],
  [Fluidd], [`src/api/`, `src/store/`], [How a web page keeps live data],
  [OrcaSlicer], [`resources/profiles/Creality/`], [Profiles that inherit from each other],
  [CuraEngine], [`src/Slicer.cpp`], [A professional slicer next to our small one])

=== Watch what a program says

#tbl((auto, 1.3fr, auto, 1.5fr), [Tool], [Shows], [Runs in Termux], [Example],
  [curl + jq], [One answer], [yes], [`curl -s URL | jq keys`],
  [websocat], [WebSocket messages], [yes], [Chapter 5],
  [Browser, F12 → Network], [Everything a web page loads], [no, use the PC], [Open Fluidd and filter for "WS"],
  [Wireshark], [All packets of *this* computer], [no], [Filter `ip.addr == 192.168.1.50`],
  [mitmproxy], [Web requests of your own program], [no package], [`mitmproxy --mode reverse:http://192.168.1.50:4408 -p 8088`, then ask port 8088],
  [Ghidra], [Machine code of a program], [no], [Study your own small C program first],
  [JADX], [Code of an Android app], [yes], [`jadx -d out app.apk` for your own app],
  [binwalk], [Contents of an image file], [yes], [Only for files that you may lawfully examine])

*What may I do?* Look at your own devices, your own network, open code and documented interfaces. Do not break login or encryption, do not collect other people's passwords, and do not publish copied program code. If you want to publish a protocol: describe it in your own words and name the firmware version.

*Work cleanly:* change one thing, watch, write down, repeat. A finding needs the version, the exact request and the exact answer. Otherwise nobody can check it, not even you in half a year.

=== Ten Python programs from outside
#ix("OctoPrint", "PartCAD", "Cindr3D", "FarmSlicer", "Print-OS", "Klipper-Console", "Arc Welder")
All ten were looked at on 25 December 2026. "Tried" means that the program was run for this book.

#tbl((auto, 1.6fr, 1.4fr, 1.3fr), [Project], [What it is and how it is built], [Useful for you], [Limits],
  [FullControl], [Points and states in Python become a picture or G-code. *Tried.*], [Experiment 6], [Not in Termux. No checked K2 profile],
  [Klipper-Console], [Terminal program for Moonraker: Tab completion, sensors, files], [See how a good command line is made], [One author, one star. Can also *control*, so read first. Linux; Termux not tried],
  [OctoPrint 2.0], [Python server with events, plugins, REST interface, timelapse], [Model for clean architecture], [For printers on a serial cable. Not needed for the K2. Install in Termux failed (psutil)],
  [Moonraker], [Components around an asynchronous server], [You use it every day through 4408], [Do not install a second one on the K2],
  [PartCAD], [Package manager for CAD parts written in CadQuery, build123d, OpenSCAD], [Reuse screws, motors, housings], [Needs a PC. Packages contain code],
  [Cindr3D], [CAD, slicing, simulation and printer control in the browser (TypeScript)], [Ideas for browser CAD], [Young. Node 22 or newer. Leave printer control unconfigured],
  [FarmSlicer], [OrcaSlicer's engine behind a web page, in Rust and TypeScript], [Slicing from a phone], [No release yet. Linux or container],
  [Print-OS], [FastAPI server and web interface for jobs, stock, costs], [Data model for a small print shop], [Very new. The present version uses Next.js, not Streamlit],
  [3mf-settings-analyzer], [Reads settings from 3MF and G-code, compares, prints JSON], [Why did it print better last week?], [Small project],
  [Arc Welder], [OctoPrint plugin, short lines → arcs], [Understand G2 and G3], [Last change 2020. Do not use on K2 files])

==== Small projects that grew from it
- *Plugins like OctoPrint:* `tools/mini_events.py` reads the printer and announces events. Each file in `tools/plugins/` can react. A broken plugin does not disturb the others.
#src("tools/mini_events.py")
#src("tools/plugins/progress_steps.py")
- *Look into 3MF files:* a 3MF is a ZIP archive with XML. `python tools/inspect_3mf.py models/p10_multicolor_sign.3mf` lists parts, colours and settings.
#out("handbook/out/inspect3mf.txt")
#src("tools/inspect_3mf.py")
- *Read G-code:* time, material, colours, temperatures, area.
#src("tools/gcode_report.py")

=== Functions that even experienced users overlook

#tbl((auto, 1.4fr, 1.7fr), [Program], [Function], [Example],
  [OpenSCAD], [Parameters from outside], [`openscad -o a.stl -D 'text="A"' sign.scad`],
  [OpenSCAD], [Picture without a window], [`openscad -o a.png --imgsize=800,600 a.scad`],
  [OpenSCAD], [Fast engine in new versions], [`openscad --backend=manifold ...` (snapshots, not the 2021 release)],
  [FreeCAD], [Spreadsheet controls sizes], [Cell `B2`, then in a sketch `=Spreadsheet.B2`],
  [FreeCAD], [Record a macro], [Macro → Record, click, then read the Python code],
  [FreeCAD], [STEP → STL without a window], [`freecadcmd convert.py` with `Part.read(...)` and `exportStl(...)`],
  [Blender], [Geometry Nodes], [Pattern as a network of nodes, exact sizes as inputs],
  [Blender], [3D-Print Toolbox extension], [Finds thin walls and overhangs],
  [Blender], [Batch rendering], [`blender -b sign.blend -o //pic_#### -f 1`],
  [OctoPrint], [Event hooks], [Class with `EventHandlerPlugin` and `on_event(self, event, payload)`],
  [OctoPrint], [REST interface], [`GET /api/job` with your own key, shows progress],
  [Moonraker], [Temperatures of the last 20 minutes], [`/server/temperature_store`, ready for a curve],
  [Moonraker], [Preview pictures], [`thumbnails` in `/server/files/metadata`],
  [Moonraker], [Small database for clients], [`/server/database/list` shows its names. Writing is not needed here],
  [FullControl], [Line width per point], [`fc.ExtrusionGeometry(width=0.8)` between two points],
  [GitHub], [STL comparison], [Open a commit that changed an STL],
  [GitHub], [Permalinks], [Press `y` on a file page: the address then always shows this version],
  [Creality Print], [Modifier], [Right click → Add modifier: other infill only in one area],
  [Creality Print], [Height range], [Other settings from layer 40 to 60])
FreeCAD, Blender and OctoPrint examples follow their documentation and were not run for this book.

== Electronics beside the printer <hardware>
#ix("electronics", "ESP32", "Cardputer ADV", "GPIO", "I2C", "SPI", "UART", "PWM")
#danger[All projects here stand *beside* the printer and have their own USB supply. They ask over Wi-Fi and never touch cables, heaters, sensors or the mains part of the K2. Never open a mains power supply.]

=== What you need to know

#tbl((auto, 1.6fr, 1.5fr), [Word], [Meaning], [In practice],
  [Voltage (V)], [How strongly electricity is pushed], [USB 5 V, ESP32 pins *3.3 V*],
  [Current (A)], [How much flows], [ESP32 with Wi-Fi: short peaks up to about 0.5 A. A 5 V / 1 A supply is enough],
  [Resistance (Ω)], [Limits the current], [$R = (U - U_"LED") / I = (3.3 - 2.0) / 0.004 = 325 Ω → 330 Ω$],
  [Power (W)], [$P = U dot I$], [Heat. More than a hand-warm part is a warning],
  [GPIO], [Pin that a program switches or reads], [Up to about 20 mA. No motors, no LED strips directly],
  [PWM], [Fast on and off], [Brightness, tone],
  [UART], [Two wires, TX to RX], [Serial console],
  [I2C], [Two wires for many parts, each with an address], [Display 0x3C, sensor 0x76],
  [SPI], [Four wires, fast], [SD card, colour displays],
  [Wi-Fi / Bluetooth], [Radio], [Wi-Fi to the K2. Bluetooth would suit a scale beside your phone])

==== 3.3 V or 5 V?
#ix("3.3 V and 5 V")
An ESP32 pin tolerates 3.3 V. If a module sends 5 V to it, the pin may die. Three safe ways:
+ Feed the module with 3.3 V, if its data sheet allows it (HX711, BME280, SSD1306: yes).
+ Use a level shifter for I2C and SPI.
+ For a slow signal from 5 V to 3.3 V: voltage divider with 1 kΩ on top and 2 kΩ to GND.
In the other direction, 3.3 V is often enough as "on" for 5 V parts, but not always. The data sheet value is called $V_"IH"$.

*Before every power-on:* photograph the wiring, check + and − twice, nothing metallic under the board, then plug in and feel for heat after ten seconds.

=== Bench station: display, climate, scale, light
#ix("HX711", "load cell", "BME280")
One ESP32 combines five projects. Every part is optional: the program finds out what is connected.

#fig({
  let pin(a, b, c) = (text(size: 7.6pt, a), box(width: 100%, height: 7pt, align(horizon, line(length: 100%, stroke: 1.6pt + c))), text(size: 7.6pt, b))
  let part(name, ..pins) = rect(width: 100%, stroke: 0.8pt + line-color, radius: 4pt, inset: 7pt, {
    text(size: 8.5pt, weight: "bold", fill: navy, name); v(3pt)
    grid(columns: (52pt, 1fr, 66pt), row-gutter: 4pt, align: horizon, ..pins.pos().map(p => pin(..p)).flatten()) })
  let r = rgb("#DC2626"); let k = rgb("#111827"); let b = rgb("#2563EB"); let y = rgb("#D97706"); let g = rgb("#059669")
  grid(columns: (1fr, 1fr), gutter: 9pt,
    part([1. OLED display SSD1306, 0.96 inch], ([3V3], [VCC], r), ([GND], [GND], k), ([GPIO 21], [SDA], b), ([GPIO 22], [SCL], y)),
    part([3 and 5. Climate sensor BME280], ([3V3], [VIN], r), ([GND], [GND], k), ([GPIO 21], [SDA], b), ([GPIO 22], [SCL], y)),
    part([4. Amplifier HX711], ([3V3], [VCC], r), ([GND], [GND], k), ([GPIO 16], [DT], b), ([GPIO 17], [SCK], y)),
    part([Load cell on the HX711], ([red], [E+], r), ([black], [E−], k), ([white], [A−], rgb("#94A3B8")), ([green], [A+], g)),
    part([6. LED], ([GPIO 25], [330 Ω → LED +], y), ([GND], [LED −, short leg], k)),
    part([6. Buzzer module, 3.3 V], ([GPIO 26], [S], y), ([3V3], [+], r), ([GND], [−], k)))
}, [Left side of each line: ESP32 DevKit pin. Right side: pin of the part. Display and sensor share the same two I2C wires.])

#tbl((1.5fr, auto, 1.3fr), [Part], [Number], [Remark],
  [ESP32 DevKit (ESP32-WROOM-32)], [1], [Board with USB. Others may need different pins],
  [OLED 128 × 64, SSD1306, I2C], [1], [Address 0x3C],
  [BME280 module, 3.3 V], [1], [Not BMP280, which measures no humidity],
  [Load cell 5 kg, bar form, and HX711], [1], [Wire colours can differ, see its data sheet],
  [LED, resistor 330 Ω, buzzer module], [1 each], [],
  [Breadboard, wires, USB supply 5 V / 1 A], [1], [],
  [Two printed plates and M4/M5 screws], [1], [Scale: fix one end of the bar below, the other end above])

==== Build it step by step
+ Connect only the ESP32. Build and flash:
#cmd(windows, ```bash
pip install platformio
cd cardputer/bench_station
pio run
pio run -t upload
pio device monitor
```, [Builds the program, writes it to the board and opens the serial console.],
  see: [`SUCCESS`, then text from the board. Type `help`.],
  fail: [No port: use a USB cable *with data lines*, install the driver (CP210x or CH340). `Connecting....` without end: hold the BOOT button. Very long folder path: move the project to `C:\lab`.])
+ In the console: `wifi NAME|PASSWORD`, then `printer 192.168.1.50`. Both are stored on the board, not in the code.
+ Unplug, connect the display, plug in, look. Then the sensor. Then the LED. Always one part at a time.
+ *Scale:* empty scale → `tare`. Put on a known weight, for example 500 g → `calibrate 500`. Put on an empty spool, read its weight, then `spool 210` tells the program to subtract it.
+ `http://BOARD-ADDRESS/` returns all values as JSON, for your own programs.

*Check it:* room values close to a normal thermometer (the board warms the sensor, so keep 10 cm distance). The scale shows the same value three times within ±3 g. The LED shines while the printer prints and blinks at the end.

*Project 3* (temperature of the surroundings) and *project 5* (climate in the workshop) use the same sensor. Next to the printer's outlet you see what ABS printing does to the room.
#src("cardputer/bench_station/src/main.cpp", lang: "cpp")

=== Cardputer ADV: your K2 in your pocket
#ix("M5Stack")
#grid(columns: (1fr, 2.5in), gutter: 14pt, [
  The Cardputer ADV has a display, keyboard, battery and Wi-Fi. No soldering is needed. *Project 2* shows progress and temperatures, *project 7* is a small network tester.
  #tbl((auto, 1fr), [Key], [Function],
    [`1`], [Status of the printer],
    [`2`], [Network check: signal, address, open services],
    [`s`], [Setup: Wi-Fi, password, printer address],
    [`m`], [Sound on or off])
], fig(block(width: 100%, fill: black, radius: 5pt, clip: true, inset: 0pt, { set text(fill: white, size: 7.6pt); set par(leading: 0.6em)
    block(width: 100%, fill: rgb("#22C55E"), inset: 5pt, below: 0pt, text(fill: black)[printing #h(1fr) 83%])
    block(inset: 6pt, above: 0pt, width: 100%, { [p10_multicolor_sign.gcode]; v(1pt)
    grid(columns: (1fr, 26pt), gutter: 5pt, rect(width: 100%, height: 8pt, stroke: 0.6pt + slate, inset: 0.8pt, rect(width: 47%, height: 100%, fill: rgb("#F97316"))), [47%])
    grid(columns: (46pt, 1fr), row-gutter: 5pt, [Nozzle], text(fill: rgb("#F97316"))[219.8 / 220 C], [Bed], text(fill: rgb("#22D3EE"))[50.1 / 50 C], [Chamber], text(fill: rgb("#22C55E"))[32.3 C])
    text(fill: line-color)[0h 14m   sound on] }) }),
  [How the status page is laid out (drawing, not a photo)]))
#cmd(windows, ```bash
cd cardputer/k2_monitor
pio run -t upload
```, [Builds and writes the program. It replaces the program that is on the device. M5Burner can restore M5Stack's original.],
  see: [After the start: question for Wi-Fi name, password and printer address.],
  fail: [No connection: keep `G0` pressed while you switch it on, then upload again.])
#untested[The program was compiled for the ESP32-S3, but no Cardputer ADV was available. Check display, keyboard and sound yourself before you rely on it.]
#src("cardputer/k2_monitor/src/main.cpp", lang: "cpp")

==== The connections of the Cardputer ADV

#tbl((auto, 1.7fr), [Connector], [Pins],
  [Grove], [GND, 5V, G2, G1],
  [Extension, 14 pins], [G3 RESET, G4 INT, G6 BUSY, G40 SCK, G14 MOSI, G39 MISO, G5 CS, G8 SDA, G9 SCL, G13 and G15 UART, 5V in, 5V out, GND])
M5Stack's own pages do not agree about which UART pin sends and which receives. Test before you build on it. Grove supplies 5 V, but the *signals* must be 3.3 V.

=== Small Linux computers and other helpers
#ix("Raspberry Pi", "Orange Pi")
#tbl((auto, 1.4fr, 1.4fr), [Device], [Good for], [Consider],
  [Raspberry Pi 4 or 5], [Runs `k2monitor watch` day and night, Spoolman, code-server], [Best documentation],
  [Orange Pi and similar], [The same for less money], [System images are maintained for a shorter time],
  [Old phone with Termux], [The same, with battery and screen], [Switch off battery optimisation. Do not charge it all the time under a pillow or in the sun],
  [USB serial adapter 3.3 V], [Console of ESP32 boards], [Do *not* connect it to boards inside the printer],
  [ESP32 with 2.8 inch touch display ("CYD")], [Larger display, ready program CYD-Klipper], [That program can also control the printer])

Keep the monitor running on a Raspberry Pi. File `/etc/systemd/system/k2monitor.service`:
```ini
[Unit]
Description=K2 monitor
After=network-online.target

[Service]
User=pi
WorkingDirectory=/home/pi/3d-printing-dev-lab
ExecStart=/home/pi/3d-printing-dev-lab/.venv/bin/python -m k2monitor watch
Restart=on-failure
RestartSec=30

[Install]
WantedBy=multi-user.target
```
`sudo systemctl enable --now k2monitor` starts it, `journalctl -u k2monitor -f` shows its output. This file follows the systemd documentation and was not run on a Raspberry Pi for this book.
