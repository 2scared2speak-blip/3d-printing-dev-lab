#import "../lib.typ": *
#part("Reference", [Find errors, look up commands, follow one project from the idea to the finished print, and discover new tools.])

== Troubleshooting <trouble>
#ix("troubleshooting")
The causes in these tables are *possibilities*, not a diagnosis. Do the test first, then change one thing.

=== Termux, Python and Git
#trouble((
  ([Package not found in Termux], [Old package list. Mirror is down. The package is in another repository.], [`pkg update`, then `pkg search NAME`], [`termux-change-repo`, other mirror. For graphical programs `pkg install x11-repo`], [`pkg show NAME` shows version and size]),
  ([`CANNOT LINK EXECUTABLE ... library not found`], [Half-finished update: new program, old library], [`pkg upgrade` shows waiting packages], [Run `pkg upgrade` to the end, close Termux, start again], [`python --version` and `git --version` answer]),
  ([`Failed building wheel` with pip], [No Android build. Compiler missing. Rust part without Android support.], [Read the *first* error line. `pkg search python-NAME`], [`pkg install python-NAME`; otherwise PRoot or the PC], [`python -c "import NAME"` prints nothing]),
  ([`ModuleNotFoundError`], [Environment not active. Installed for another Python.], [`python -c "import sys; print(sys.prefix)"`], [`. .venv/bin/activate`, then `pip install -r requirements.txt`], [The path ends with `.venv`]),
  ([PowerShell: `Activate.ps1 cannot be loaded`], [Scripts are not allowed for your account], [`Get-ExecutionPolicy -List`], [`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or call `.venv\Scripts\python` directly], [The prompt starts with `(.venv)`]),
  ([Termux stops in the background], [Android saves power. Limit for background processes.], [Does it happen only with the screen off?], [`termux-wake-lock`. Exclude Termux from battery optimisation], [The program runs after 30 minutes with the screen off]),
  ([`git push` is rejected], [GitHub has newer versions. No permission.], [`git fetch && git status`, `gh auth status`], [`git pull --rebase`, then push. Log in: `gh auth login`], [`git status`: "up to date with 'origin/main'"]),
  ([GitHub Action is red], [Package missing in `requirements.txt`. File not in Git. Upper and lower case.], [`gh run view --log-failed`], [Repair the first error, not the last one], [Green mark at the newest commit]),
))
=== Models and slicer
#trouble((
  ([`No boolean engine found`], [OpenSCAD or manifold3d missing], [`openscad --version`, `pip show manifold3d`], [Phone: `pkg install openscad`. PC: `pip install manifold3d`], [`python projects/p07_electronics_enclosure.py` ends with OK]),
  ([Mesh is not closed], [Surfaces lie exactly on each other. Faces missing. Import from a scan.], [`python scripts/validate_models.py FILE`], [Let cutting bodies stick out by 0.01 to 1 mm. For foreign files, repair in the slicer and measure afterwards], [`0 with problems`]),
  ([Model appears tiny or huge], [Inches instead of millimetres, or metres], [Size in the slicer: factor 25.4 or 1000?], [Scale by that factor. Use 3MF, which stores the unit], [One known edge has the right length]),
  ([Colours lost], [STL stores none. Parts were loaded as separate objects.], [Does the object list show *one* object with several parts?], [Load the 3MF, or load all STLs together as one object], [Preview "Filament" shows all colours]),
  ([Slicing reports floating areas], [Part rotated wrongly. Real overhang.], [Go through the preview layer by layer], [Rotate the part, or use tree supports], [No layer begins in the air]),
))
=== Printing
#ix("stringing", "warping", "layer shift", "under-extrusion")
#trouble((
  ([First layer does not stick], [Grease on the plate. Nozzle too high. Bed too cold.], [Look at the lines: round and separate = too high], [Wash the plate with dish soap. Run the calibration. Bed +5 °C. Brim], [Lines touch, the corner cannot be lifted with a fingernail]),
  ([Corners bend up], [Shrinking plastic, draught, large flat part], [Does it happen only in the corners, and more with ABS?], [Lid closed, brim, round corners. ABS: warm up the chamber for 15 minutes with the bed], [The part lies flat after cooling]),
  ([Threads between parts], [Damp filament. Too hot. Too little retraction.], [Do you hear crackling, or see steam at the nozzle?], [Dry it (PLA about 45 °C, PETG about 65 °C, several hours; see the maker's data). −5 °C. Retraction last], [Two towers without threads]),
  ([Layers moved sideways], [Head hit the part. Belt loose. Much too fast.], [At which height? Is there an edge that stands up?], [Clean the axes, look at the belts (power off), lower acceleration, more cooling at overhangs], [Edges of a tall test part are straight]),
  ([Gaps in walls, too little material], [Partly blocked nozzle. Spool jams. Too much flow.], [Does it extrude evenly in the air? Does the spool turn freely?], [Clean the nozzle, dry filament, lower maximum flow by a quarter], [Closed walls at the same speed]),
  ([Blobs and scars], [Seam position. Too much pressure. Damp.], [Are they always on one line?], [Set the seam to *Back*. Dry the filament. Calibrate pressure advance], [Seam as one fine line]),
  ([Parts do not fit], [Gap too small. Elephant foot. Shrinkage.], [Measure the cube in the middle and at the bottom], [Change `gap` by 0.05. Elephant foot compensation 0.1 to 0.2 mm in the slicer], [Two test parts slide without force]),
  ([Print breaks between layers], [Too cold. Too much fan. Load across the layers.], [Break a piece: smooth surface = poor bond], [+10 °C, less fan, rotate the part, more walls], [New piece tears through the lines, not between them]),
))
=== CFS and multicolour
#trouble((
  ([CFS does not pull in], [Blunt or bent end. Slot dirty. Spool jams.], [Light in the slot, error code (chapter 14)], [Cut at an angle, straighten, try another slot], [Steady white light]),
  ([Loading stops halfway], [Tube loose or bent. Remainder in the hub.], [Codes FR2835 to FO2838 name the section], [Power off, take off the tube, remove the remainder, push the tube in fully], [Loading twice in a row works]),
  ([Colours mix], [Too little flushing. Dark before light.], [Is the wrong colour only at the beginning of a colour area?], [Raise the flushing volume for this pair of colours by 30 %. Prime tower on], [Clean edge on the first centimetre]),
  ([Wrong colour on the part], [Slot assignment wrong. Spools exchanged.], [Compare the send window, CFS table and spools], [Sync the filament list, assign again], [Colours in the preview match the real spools]),
  ([Slot shows "?"], [Spool without RFID, or the tag is not readable (FS2843)], [Creality spool with tag?], [Enter brand, type and colour by hand], [Slot shows material and colour]),
))
=== Network and monitor
#trouble((
  ([`cannot reach http://...`], [Address changed. Other network. Printer asleep.], [`ping IP`; compare the address on the screen], [Reserve the address in the router, `setup` with the new address], [`probe` shows 4408 open]),
  ([Port 4408 open, but no values], [Klipper stopped. Firmware update is running.], [`python -m k2monitor info`], [Read the message on the screen, restart the printer], [`Klipper is ready`]),
  ([`status` works, `cfs` does not], [Package `websockets` missing. Firmware changed the format. No CFS connected.], [`pip show websockets`; `probe` for port 9999], [Install the package. Save the raw answer and compare it with chapter 18], [Slots match the screen]),
  ([Page does not open on another device], [Dashboard only listens on this device], [Did you use `--lan`?], [`dashboard --lan`, allow Python in the Windows firewall for *private* networks only], [The page opens on the second device]),
  ([No notifications], [Termux:API app missing or from another source. Permission missing.], [`termux-notification --title Test --content Hello`], [App and package from the same source, allow notifications], [The test appears]),
))

== Command reference <commands>
#ix("command reference")
`IP` stands for your printer's address. T = Termux, L = Linux, W = Windows PowerShell.

#let ref(..rows) = tbl((1.75fr, auto, 1.35fr, 1.45fr), [Command], [On], [Normal result], [Error → solution], ..rows, size: 8.1pt)
=== Termux and files
#ref([`pkg upgrade`], [T], [Updates, then `$`], [Mirror error → `termux-change-repo`],
  [`pkg search NAME`, `pkg show NAME`], [T], [Matching packages], [Nothing → shorter word],
  [`pkg list-installed`], [T], [Long list], [Shorten with `| grep NAME`],
  [`termux-setup-storage`], [T], [Android question], [No access → app permissions],
  [`pwd`, `ls -lh`, `cd DIR`], [T L], [Place, list, change], [`No such file` → Tab completes names],
  [`cp A B`, `mv A B`, `mkdir -p DIR`], [T L], [no output = good], [`mv` and `cp` overwrite → use `-i`],
  [`rm -i FILE`], [T L], [Question], [There is no recycle bin],
  [`nano FILE`, `less FILE`], [T L], [Editor, viewer], [Leave: Ctrl+X, `q`],
  [`df -h ~`, `du -sh *`], [T L], [Free, used], [Full → `pkg clean`],
  [`ps aux`, `kill NUMBER`], [T L], [Processes; no output], [`No such process` → already ended],
  [`tmux`, `tmux attach`], [T L], [Session survives], [`no sessions` → start `tmux`],
  [`chmod +x FILE`], [T L], [no output], [Not possible in `~/storage` → copy to `~`])
=== Network and SSH
#ref([`ping -c 3 IP`], [T L], [`0% packet loss`], [100 % → other network, or off],
  [`nc -zv -w2 IP 4408`], [T L], [`open` or `succeeded`], [`refused` → service off],
  [`nmap -Pn -p 22,80,4408,9999 IP`], [T L W], [Table of ports], [`filtered` → firewall],
  [`curl -s http://IP:4408/printer/info`], [T L W], [JSON], [Empty → leave out `-s`. W: `curl.exe`],
  [`websocat ws://IP:4408/websocket`], [T L], [Waits for messages], [`Connection refused` → port],
  [`ssh-keygen -t ed25519`], [T L W], [Two files in `.ssh`], [`already exists` → use the existing one],
  [`ssh NAME@COMPUTER`], [T L W], [Prompt of the other computer], [`Permission denied` → name, key],
  [`scp A NAME@COMPUTER:DIR/`], [T L W], [100 %], [`subsystem request failed` → `-O`],
  [`ssh -L 8081:127.0.0.1:8080 NAME@COMPUTER`], [T L W], [Tunnel while it is open], [Port in use → other number])
=== Python
#ref([`python --version`], [T L W], [`Python 3.13` or newer], [W: not found → tick "PATH", or `py`],
  [`python -m venv .venv`], [T L W], [Folder `.venv`], [L: `apt install python3-venv`],
  [`. .venv/bin/activate`], [T L], [`(.venv)`], [W: `.venv\Scripts\Activate.ps1`],
  [`pip install -r requirements.txt`], [T L W], [`Successfully installed`], [Wheel error → chapter 3],
  [`pip freeze > versions.txt`], [T L W], [Exact versions], [-],
  [`python -m pytest -q`], [T L W], [`56 passed`], [Read from the first `FAILED`],
  [`python -m pytest -k gear -x`], [T L W], [Only matching tests, stops at first error], [-],
  [`python -m pdb file.py`], [T L W], [`(Pdb)`; `n` next, `p x` show, `q` end], [-],
  [`python -X importtime file.py`], [T L W], [What starts slowly], [-],
  [`ruff check . --fix`], [T L W], [`All checks passed!`], [T: `pkg install ruff`],
  [`python -m build`], [T L W], [Package in `dist/`], [Needs `pyproject.toml` and `pip install build`])
=== Git and GitHub
#ref([`git clone URL`], [T L W], [New folder], [`not found` → private: `gh auth login`],
  [`git status`, `git diff`], [T L W], [Changes], [-],
  [`git add FILE && git commit -m "..."`], [T L W], [Number of files], [`nothing to commit` → save the file],
  [`git push`, `git pull`], [T L W], [`main -> main`], [`rejected` → `git pull --rebase`],
  [`git switch -c NAME`], [T L W], [`Switched to a new branch`], [-],
  [`gh repo create NAME --private --source . --push`], [T L W], [Address], [Name used → another name],
  [`gh pr create --fill`], [T L W], [Address of the pull request], [`must first push` → `git push -u origin NAME`],
  [`gh pr checks`, `gh pr merge --squash`], [T L W], [Tests; merged], [Test red → `gh run view --log-failed`],
  [`gh run list`, `gh run download`], [T L W], [Runs; artifacts], [Expired → start again],
  [`gh release create v1.0 models/*.stl`], [T L W], [Address of the release], [W: give files one by one],
  [`git bundle create backup.bundle --all`], [T L W], [One file with all versions], [Test: `git bundle verify`])
=== Models
#ref([`python projects/pNN_NAME.py --help`], [T L W], [Options], [-],
  [`python scripts/build_all.py`], [T L W], [`25/25 ok`], [Engine missing → chapter 27],
  [`python scripts/validate_models.py`], [T L W], [`0 with problems`], [-],
  [`openscad -o a.stl -D 'w=40' a.scad`], [T L W], [`Simple: yes`], [W: `-D "w=40"`],
  [`python tools/inspect_3mf.py FILE`], [T L W], [Parts and colours], [`not a zip file` → no 3MF],
  [`python tools/gcode_report.py FILE`], [T L W], [Time, material, limits], [-])
=== AI tools
#ref([`pkg install codex opencode`], [T], [`Setting up`], [Library missing → `pkg upgrade`],
  [`codex`, `opencode`, `claude`, `gemini`], [T L W, see chapter 10], [Input field], [Not logged in → follow the text],
  [`ollama serve`, `ollama run MODEL`], [T L W], [`>>>`], [`Killed` → smaller model],
  [`/help` in the tool], [all], [Its commands], [-],
  [`git diff` after each step], [T L W], [All changes], [Unwanted → `git restore FILE`])
=== Creality K2, only reading
#ref([`python -m k2monitor setup IP`], [T L W], [`Saved`], [-],
  [`python -m k2monitor probe`], [T L W], [4408 and 9999 open], [No answer → chapter 15],
  [`python -m k2monitor status`], [T L W], [State and temperatures], [`cannot reach` → address],
  [`python -m k2monitor cfs`], [T L W], [Slots], [`pip install websockets`],
  [`python -m k2monitor diagnose --output r.txt`], [T L W], [File], [Read before sharing],
  [`python tools/api_explorer.py list`], [T L W], [Names of all objects], [-])
=== Windows PowerShell
#ref([`winget install --id Git.Git -e`], [W], [`Successfully installed`], [New window necessary],
  [`Get-ChildItem -Recurse -Filter *.stl`], [W], [All STL files], [-],
  [`Copy-Item A B`, `Move-Item A B`], [W], [no output], [Try first with `-WhatIf`],
  [`Test-NetConnection IP -Port 4408`], [W], [`TcpTestSucceeded : True`], [False → chapter 15],
  [`Invoke-RestMethod http://IP:4408/server/info`], [W], [Object `result`], [-],
  [`$env:K2_HOST = "IP"`], [W], [Only for this window], [-],
  [`Get-FileHash FILE`], [W], [SHA-256], [-],
  [`Compress-Archive DIR out.zip`], [W], [ZIP file], [-],
  [`wsl --install`], [W], [Ubuntu after a restart], [Virtualisation off → BIOS])

== The complete workflow, and your own platform <capstone>
#ix("capstone", "platform")
One project from beginning to end: *a sign in three colours for your workshop*, designed on the phone, tested by GitHub, printed on the K2, watched by your own program.

#fig({
  let s(n, t, c) = node(color: c, fill: c.lighten(92%))[*#n* #t]
  grid(columns: (1fr,) * 4, gutter: 7pt,
    s(1, [Idea and sizes], green), s(2, [Project folder], green), s(3, [Write code], green), s(4, [Build parts], green),
    s(5, [Check meshes], green), s(6, [Tests], green), s(7, [Commit, push], slate), s(8, [Actions build STL], slate),
    s(9, [Open in Creality Print], blue), s(10, [Assign colours], blue), s(11, [Slice, preview], blue), s(12, [Load the CFS], amber),
    s(13, [Send and start], amber), s(14, [Watch], green), s(15, [Measure, note], green), s(16, [Improve, release], slate))
}, [Sixteen steps. Green: phone or PC. Grey: GitHub. Blue: Windows. Orange: at the printer.])

=== On the phone

*1* #h(4pt) *Idea:* text "GARAGE", 25 mm letters. The plate will be 158 × 55 mm. The program refuses signs longer than 250 mm.


*2* #h(4pt) *Folder:*

```bash
cd ~ && cp -r 3d-printing-dev-lab/template garage-sign && cd garage-sign
cp -r ../3d-printing-dev-lab/lab3d .
cp ../3d-printing-dev-lab/requirements.txt .
cp ../3d-printing-dev-lab/capstone/build.py scripts/
cp ../3d-printing-dev-lab/capstone/test_models.py tests/
. ../3d-printing-dev-lab/.venv/bin/activate && git init
```

*3* #h(4pt) *Code:* `scripts/build.py` describes three parts with one common origin:

#src("capstone/build.py")

*4* #h(4pt) *Build:* `python scripts/build.py`. Expected: a line for each part and `garage_sign.3mf` in `exports/`.


*5* #h(4pt) *Check:* each line ends with `OK`. The text has 6 pieces, one per letter. That is right.


*6* #h(4pt) *Test:* `python -m pytest` → `3 passed`. The tests check that the colours lie exactly on the plate:

#src("capstone/test_models.py")

*7* #h(4pt) *Save:*

```bash
git add . && git commit -m "Add garage sign"
gh repo create garage-sign --private --source . --push
```

*8* #h(4pt) *Actions:* `gh run watch`, then `gh run download`.


=== On the PC

*9* #h(4pt) *Open:* K2, 0.4 mm nozzle. Drag the 3MF onto the plate.


*10* #h(4pt) *Colours:* sync the CFS list. *base* = dark, *border* = orange, *text* = white.


*11* #h(4pt) *Slice:* 0.20 mm, prime tower on. Go through the preview. The colour may change only above the plate.


=== At the printer

*12* #h(4pt) *CFS:* three PLA spools, table on the screen compared with the slicer.


*13* #h(4pt) *Send* from Creality Print and check the slot assignment. Wait for the first layer.


*14* #h(4pt) *Watch from Termux:*

```bash
termux-wake-lock
python -m k2monitor watch
```

*15* #h(4pt) *Measure and note:*

```bash
python -m k2monitor history
python termux_apps/app05_print_log.py add "garage sign" PLA 27 --note "white slightly grey, more flushing"
```

*16* #h(4pt) *Improve:* change one thing, write it into the README, `git commit`, then `git tag v1.0 && git push --tags`. The workflow attaches the STLs to the release.


*Checklist before printing*
#grid(columns: (1fr, 1fr), gutter: 6pt, ..([Plate clean and empty], [K2 standard, right nozzle], [Dry filament, enough on the spool], [Slots compared with the slicer], [Preview looked at to the end], [Prime tower does not hit the part], [Smoke detector, nothing flammable], [Time to stay for the first layer]).map(t => [#box(width: 9pt, height: 9pt, stroke: 0.8pt + slate, radius: 1.5pt) #h(3pt) #t]))

#untested[Steps 1 to 6 were run for this book exactly as printed, on Windows. Steps 7 and 8 use the same workflow that this project itself runs on GitHub. Steps 9 to 16 need Creality Print and the printer.]

=== The platform

#fig({
  let col(t, c, ..i) = rect(width: 100%, height: 1.1in, stroke: 1.2pt + c, radius: 5pt, inset: 7pt, align(left, { text(size: 9pt, weight: "bold", fill: c, t); v(2pt); set text(size: 8pt); set list(indent: 0pt, spacing: 0.5em); list(..i) }))
  grid(columns: (1fr, 1fr, 1fr), gutter: 9pt,
    col([Phone, Termux], green, [Python, Git, models], [Codex or OpenCode], [k2monitor, database], [Notifications]),
    col([GitHub], slate, [Versions], [Tests after each push], [STL artifacts], [Releases, documentation]),
    col([Windows and Linux], blue, [Creality Print], [CadQuery, FreeCAD], [Batch slicing], [Spoolman, containers]),
    col([K2 with CFS], amber, [Printing], [Status at 4408], [Slots at 9999]),
    col([Cardputer, ESP32], rgb("#6D28D9"), [Portable status], [Network test], [Scale and climate]),
    col([Simulator], rgb("#0F766E"), [`k2monitor mock`], [Develop without printer], [Automatic tests]))
}, [Six modules. Each one works without the others. Only simple files and addresses connect them.])

*Build it up in this order:* simulator → status → history → stock → dashboard → displays → notifications. Test each module alone before you connect it. No cloud service is required except GitHub, and even that can be replaced by a Git server at home.

=== Where is which program?

#tbl((1.5fr, 1.6fr), [Task], [Program],
  [Connection tester, information], [`k2monitor probe`, `info`],
  [Temperature monitor, progress], [`k2monitor watch`, `status`],
  [CFS viewer], [`k2monitor cfs`],
  [History, utilisation, analysis], [`k2monitor history`, `report`; `tools/csv_report.py`],
  [Inventory and costs], [`k2monitor spool`, `cost`],
  [Notifications], [`k2monitor watch`, `mini_events.py`, bench station],
  [Health and diagnosis], [`k2monitor health`, `diagnose`],
  [Dashboard on the phone], [`k2monitor dashboard`],
  [Management of print projects], [`app07_repo_manager.py`, `project_browser.py`, `app05_print_log.py`],
  [Job manager], [`k2monitor files`, `file`, `queue`, `upload` (with confirmation)],
  [Multicolour generator], [Projects 2, 10, 17, 25],
  [CAD in the browser], [`webcad`],
  [API explorer, WebSocket], [`tools/api_explorer.py`],
  [G-code and 3MF analysis], [`tools/gcode_report.py`, `tools/inspect_3mf.py`],
  [CSV evaluation], [`tools/csv_report.py`],
  [Virtual printer], [`k2monitor mock`])

#let repos = csv("../../directory/repositories.csv")
#let head = repos.first().map(h => h.replace("\u{feff}", ""))
#let rows = repos.slice(1).map(r => head.zip(r).to-dict())
#let rl(r) = link(r.url, r.name.replace("/", "/\u{200b}"))
#let pick(name) = rows.find(r => r.name == name)

== Directory of repositories <directory>
#ix("repositories", "GitHub projects")
147 projects, checked through GitHub on 25 December 2026. The complete table with stars, language and dates is in `directory/repositories.xlsx` (searchable) and `.csv`.

#tbl((auto, 1fr, auto), [Class], [Reason for it], [Number],
  ..("Start here", "Worth exploring", "Advanced", "Experimental", "Use caution", "Not available").zip(
    ([Documented, maintained, quickly useful for your equipment], [Useful, but needs more set-up, or is aging but still good], [Strong tools that expect experience],
     [Young, unproven or research], [Changes the printer, is outdated, or controls hardware], [The address no longer exists])).map(((c, t)) => (c, t, str(rows.filter(r => r.ranking == c).len()))).flatten())

*Changes since your list was written:* `gumyr/build123d` is now `build123d/build123d`. *`thomasnordquist/reference-implementations` returned "404 Not Found".* No successor was found, and it was not replaced silently. For its topics, use `3dg1luk43/ha_creality_ws` and `DaviBe92/k2-websocket-re`.

=== The best 20 of your 50 for your equipment
#let best = (
  ("fluidd-core/fluidd", [Look at the K2 in the browser today, without installing anything]),
  ("Arksine/moonraker", [Documentation for everything your programs ask]),
  ("bbraeu/Creality-Helper-Script-Wiki-K2", [Understand folders, ports and services of the K2]),
  ("OrcaSlicer/OrcaSlicer", [Slice many variants from PowerShell]),
  ("Donkie/Spoolman", [Manage a large filament stock]),
  ("gibz104/SpoolmanSync", [Keep CFS slots and stock in step]),
  ("termux/termux-app", [The basis on the phone]),
  ("termux/termux-api", [Notification when the print is ready]),
  ("termux/proot-distro", [Run programs made for ordinary Linux]),
  ("termux/termux-x11", [OpenSCAD with a window on the phone]),
  ("openscad/openscad", [Cutting engine of `lab3d` in Termux]),
  ("BelfrySCAD/BOSL2", [Threads, hinges, rounding without own formulas]),
  ("build123d/build123d", [STEP files and exact rounding on the PC]),
  ("CadQuery/cadquery", [The same with many examples]),
  ("kennetek/gridfinity-rebuilt-openscad", [Drawer order in an open standard]),
  ("andymai/gridfinity-layout-tool", [Plan drawers in the phone's browser]),
  ("FreeCAD/FreeCAD", [Free CAD with the mouse and Python]),
  ("lumina-layer-studio/Lumina-Layers", [Get more visible colours out of four CFS spools]),
  ("pdromnt/k2dash", [Learn how others build a K2 dashboard]),
  ("Niko11111/SpoolmanScale", [A finished scale to compare with chapter 22]))
#tbl((auto, 1.3fr, 1.7fr, auto), [], [Project], [What it does for you], [Class],
  ..best.enumerate().map(((i, b)) => (str(i + 1), rl(pick(b.at(0))), b.at(1), pick(b.at(0)).ranking)).flatten())

=== Ten tutorials and where they are

#tbl((auto, 1.5fr, 1fr), [], [Tutorial], [Chapter],
  [1], [Connect Termux to the K2], [15], [2], [Read Moonraker], [15, 8 (app 9)], [3], [Status monitor in Python], [16],
  [4], [Watch the CFS], [15, 18], [5], [Filament stock], [16, 18], [6], [STL with Python], [7 (lesson 13), 12],
  [7], [Multicolour model], [14, 12 (projects 2, 10)], [8], [STL builds on GitHub], [9], [9], [Dashboard on the phone], [16], [10], [Cardputer ADV display], [22])

#set page(flipped: true, margin: (x: 0.6in, y: 0.75in))
=== All 50 repositories of your list
#ix("50 repositories")
#let long(list, start: 1) = {
  set text(size: 7.1pt); set par(leading: 0.42em, justify: false)
  table(columns: (16pt, 1.35fr, 1.65fr, 1.5fr, 1.05fr, 0.95fr, 1.15fr, 1.05fr, 0.85fr), inset: 3.6pt, stroke: (x, y) => (bottom: 0.4pt + line-color),
    fill: (x, y) => if y == 0 { navy }, align: left + top,
    table.header(..([], [Project, licence], [Use], [Limits and risks], [Installation], [Termux], [Windows], [K2 and CFS], [Last commit, release]).map(h => text(fill: white, weight: "bold", h))),
    ..list.enumerate().map(((i, r)) => (str(i + start), [#rl(r) \ #text(fill: slate)[#if r.license != "" [#r.license]] \ *#r.ranking*], r.purpose, if r.caution == "" [-] else [#r.caution], r.install, r.termux, r.windows, r.k2_cfs,
      [#r.last_commit \ #text(fill: slate, if r.latest_release == "" [no release] else [#r.latest_release.replace("-", "-\u{200b}")])])).flatten())
}
#long(rows.filter(r => r.source == "original 50"))
"Archived" does not apply to any of the 50. Projects without commits for more than a year (Round-Anything, dotSCAD, cq-gridfinity, gridfinity-rebuilt, curated-code-cad) are still useful, because they need few updates. Before you install anything, check it as shown in chapter 23.

=== Appendix: discoveries beyond the 50
#let short(list) = {
  set text(size: 7.4pt); set par(leading: 0.42em, justify: false)
  table(columns: (1.5fr, 2fr, 1.8fr, 1.1fr, 1.15fr, 0.9fr, 0.75fr), inset: 3.6pt, stroke: (x, y) => (bottom: 0.4pt + line-color),
    fill: (x, y) => if y == 0 { navy }, align: left + top,
    table.header(..([Project], [Use], [Limits and risks], [Termux], [K2 and CFS], [Class], [Last commit]).map(h => text(fill: white, weight: "bold", h))),
    ..list.map(r => (rl(r), r.purpose, if r.caution == "" [-] else [#r.caution], r.termux, r.k2_cfs, r.ranking, r.last_commit)).flatten())
}
#let extra = rows.filter(r => r.source != "original 50")
#for c in extra.map(r => r.category).dedup() {
  heading(level: 4, c)
  short(extra.filter(r => r.category == c))
}
#set page(flipped: false, margin: (x: 0.85in, top: 0.9in, bottom: 0.85in))

=== Twenty portraits
#ix("hidden gems")
Discoveries that can become something with Termux, Python, GitHub, the K2 or the Cardputer. Times are rough estimates for a first try by hand. Commands come from the project's documentation unless marked *tried*.
#let gem(name, why, needs, effort, cost, start, uses, limits) = {
  let r = pick(name)
  block(breakable: false, width: 100%, above: 11pt, below: 11pt, stroke: (left: 2.5pt + gold), inset: (left: 9pt), {
    set text(size: 8.8pt)
    text(size: 10.3pt, weight: "bold", rl(r)); h(6pt); text(fill: slate, size: 8pt)[#r.ranking · #r.license · last commit #r.last_commit]
    parbreak()
    [#why \ ]
    grid(columns: (1.35fr, 1fr), column-gutter: 12pt, row-gutter: 4pt, [*Needs:* #needs], [*Effort:* #effort. *Cost:* #cost], [*Start:* #start], [*Uses:* #uses])
    v(1pt)
    [*Limits:* #limits]
  })
}
#gem("3dg1luk43/ha_creality_ws", [The most complete readable description of Creality's port 9999, written as a Home Assistant integration.], [Python to read it, Home Assistant to use it], [easy to read; 1 h to install], [free], [`git clone`, then search for `boxsInfo`], [Field names for your own CFS programs], [Unofficial. Changes with firmware.])
#gem("DaviBe92/k2-websocket-re", [Notes about each message, with examples.], [Browser], [15 min], [free], [Read "Command Reference"], [Check `k2monitor`'s assumptions], [K2 Plus only. Also contains control commands.])
#gem("catmargiela/creality-printer-monitor", [Local dashboard and a server for AI assistants.], [See its README], [1 h], [free], [Read the code for sending first], [Compare with your dashboard], [Young. Can also upload.])
#gem("suchmememanyskill/CYD-Klipper", [Finished touch display on a cheap ESP32 board, installed from the browser.], [ESP32-2432S028 board, USB cable], [easy; 30 min], [about 10 to 20 dollars], [Web installer on the project page], [Display on the shelf beside the K2], [Buttons can control the printer. K2 not checked here.])
#gem("EzP41NB0W/klipputer", [Klipper remote for the Cardputer ADV.], [Cardputer ADV, PlatformIO], [medium; 1 h], [free], [Build with `pio run`], [Compare menus and display with your version], [Can control. Read the code before entering an address.])
#gem("openscad/openscad-playground", [OpenSCAD in the browser, with a mobile view.], [Browser], [easy; 2 min], [free], [Open the page linked in the README], [Change small parts away from home], [Large models are slow.])
#gem("elalish/manifold", [Cuts meshes reliably and quickly. Used in OpenSCAD, Blender and others.], [Python on a PC], [easy; 5 min], [free], [`pip install manifold3d` *(tried)*], [Heart of `lab3d` on the PC], [No build in Termux.])
#gem("mikedh/trimesh", [Swiss army knife for meshes.], [Python], [easy; 5 min], [free], [`pip install trimesh` *(tried, also in Termux)*], [Check, measure, convert], [Cutting needs a helper.])
#gem("FullControlXYZ/fullcontrol", [Design the nozzle's path.], [Python on a PC, or its website], [medium; 1 h], [free], [`pip install fullcontrol` *(tried)*], [Vases, patterns, research], [No checked K2 output.])
#gem("jyjblrd/S4_Slicer", [Bends the model, slices it flat and bends the path back: 90° overhangs without support.], [Python, a special machine for printing], [hard; an evening to read], [free], [Read the notebook], [Understand curved layers], [Not for a CoreXY printer such as the K2.])
#gem("TengerTechnologies/Bricklayers", [Moves neighbouring walls by half a layer, like bricks.], [Python], [medium; 1 h], [free], [Look at the changed G-code with `gcode_report --compare`], [Learn how G-code is transformed], [Changes finished G-code. Not for the K2 without checks.])
#gem("vycdev/Kromacut", [Turns pictures into layered colour prints with few colour changes.], [Browser or PC], [easy; 30 min], [free], [See its README], [Pictures with four CFS colours], [Colours depend on your filament. Print samples.])
#gem("gavrd7/CFS-RFID-ESP32", [Reads and writes CFS tags with an ESP32.], [ESP32, RFID reader, empty tags], [hard; 3 h], [about 15 dollars], [Read the wiring plan], [Label your own refilled spools], [New. Only true data on your own spools.])
#gem("mschoettli/CFSspoolsync", [Connects slots with spools and shows a live page.], [See its README], [medium; 1 h], [free], [Read its data model], [Ideas for `spool` and `cfs` together], [Few updates.])
#gem("Floriantoine/creality-flightdeck", [Dashboard for Creality printers.], [Browser, server], [medium; 1 h], [free], [Look at the layout], [Compare what is worth showing], [No licence: look, but do not copy.])
#gem("CookiezRGood/klipper-print-failure-detection", [Detects failed prints with a small model on your own computer.], [Camera, PC or Raspberry Pi], [hard; 3 h], [free], [Test it with saved pictures], [Compare with `print_inspector.py`], [Misses and false alarms. Only as a hint.])
#gem("earthtojake/text-to-cad", [Teaches coding assistants to create CAD files.], [AI assistant, Python on a PC], [medium; 1 h], [model costs], [Read the skill files], [Better prompts for `prompts/04`], [Always measure the result.])
#gem("acckiydarik/3mf-settings-analyzer", [Shows which settings are really in a file, and compares two.], [Python], [easy; 10 min], [free], [`git clone`, see README], ["Why was the last print better?"], [Small project.])
#gem("Zip-o-mat/Slic3r", [The Hamburg research slicer with curved top layers.], [Linux, C++], [hard; 3 h], [free], [Read the paper first], [Origin of many later projects], [Old base, collision limits needed.])
#gem("vi/websocat", [`curl` for WebSockets.], [Terminal], [easy; 2 min], [free], [`pkg install websocat` *(tried)*], [Watch live printer data], [Can also send. Think before you type.])

=== Useful websites and communities
#ix("websites")
#let web = csv("../../directory/websites.csv").map(r => r.map(c => c.replace("\u{feff}", "")))
#tbl((1.1fr, 0.75fr, 1.4fr, 1.5fr), [Website], [Topic], [Offers], [Why], ..web.slice(1).map(r => (link(r.at(4), r.at(0)), r.at(1), r.at(2), r.at(3))).flatten(), size: 8.2pt)
All addresses answered on 25 December 2026. In your message, ten website links had been replaced by the text "A potentially unsafe link has been removed", so they could not be included.

*Communities:* GitHub Discussions of Klipper, OrcaSlicer and FullControl · #link("https://klipper.discourse.group")[Klipper forum] · #link("https://forum.creality.com")[Creality forum] · Reddit: r/openscad, r/klippers, r/Creality_k2, r/gridfinity · #link("https://www.printables.com")[Printables] · #link("https://hackaday.io")[Hackaday.io].

=== Find new projects yourself
#ix("GitHub search")
#tbl((auto, 2fr), [Topic], [Search text for github.com/search],
  [K2], [`creality k2 pushed:>2026-06-01 archived:false`],
  [CFS], [`"boxsInfo" OR "creality cfs" in:readme,description`],
  [Moonraker], [`topic:moonraker language:Python stars:>5`],
  [Klipper], [`topic:klipper pushed:>2026-01-01 NOT mainsail`],
  [OpenSCAD], [`language:OpenSCAD topic:parametric stars:>20`],
  [Python CAD], [`topic:cadquery OR topic:build123d sort:updated`],
  [Termux], [`termux in:name,description language:Shell pushed:>2026-01-01`],
  [ESP32], [`topic:esp32 moonraker OR klipper in:readme`],
  [In code], [`"printer/objects/query" language:C++` (choose "Code")],
  [Actions], [`path:.github/workflows openscad`])
From the terminal: `gh search repos "creality k2" --sort updated --limit 20 --json fullName,description,updatedAt`.

*Judge in five minutes:*
+ Last commit and answers to issues: is anybody there?
+ Licence: may I use it?
+ README: does it say what does *not* work?
+ Tests and releases with checksums?
+ `rg "subprocess|os.system|eval\(|curl .*\| *(ba)?sh"`: does it run commands, and which?
+ Printer tools: `rg "gcode/script|print/start|\"set\""`: does it control?
+ `pip-audit -r requirements.txt`: known weaknesses?
*Abandoned* does not mean useless. Read it for ideas, but do not install it on a printer or a server.

*Keep a collection:* use GitHub stars with lists, and a line in your own copy of `repositories.csv` with date, purpose and result of your test. Once a month: 15 minutes, three searches, at most one new project. To adapt something: *Fork*, your own branch, small changes, and offer improvements as a pull request.

== Ideas for later <ideas>
#ix("research ideas")
=== Seventeen larger projects
Difficulty from 1 to 5. "AI" says how much an assistant can help. In all cases, Python is suitable, except for the ESP32 programs (C++).

#let idea(title, d, what, soft, hard, termux, pc, ai, risk, first) = block(breakable: false, width: 100%, above: 11pt, below: 9pt, stroke: (top: 0.6pt + line-color), inset: (top: 6pt), {
  set text(size: 8.7pt)
  text(size: 10pt, weight: "bold", fill: navy, title); h(6pt); stars(d); parbreak()
  what
  grid(columns: (1fr, 1fr), column-gutter: 12pt, row-gutter: 4pt, [*Software:* #soft], [*Hardware:* #hard], [*In Termux:* #termux], [*Windows or Linux:* #pc], [*AI help:* #ai], [*Risk:* #risk])
  v(1pt); [*First step:* #first]
})
#idea([1 · Your own 3D slicer], 5, [Walls, infill, solid layers and a true preview.], [NumPy, shapely], [none], [yes, slowly], [not required], [good for geometry with tests], [wrong paths; stay with pictures], [Add walls at a distance of 0.42 mm to `mini_slicer.py`.])
#idea([2 · Your own CAD engine], 5, [Recipes with history, undo and more shapes.], [lab3d; later build123d], [none], [yes], [for STEP], [good], [numeric errors; volume tests], [Add "hole pattern" to `mini_cad.py`.])
#idea([3 · AI-assisted models], 3, [Descriptions become checked parameters.], [`spec_to_cad`, Ollama or a service], [memory for local models], [yes], [better for large models], [is the subject], [invented sizes; fixed limits], [Second template: a hook.])
#idea([4 · Procedural mechanical design], 4, [A housing that arranges itself around given boards.], [lab3d], [none], [yes], [no], [medium], [parts that do not fit; print tests], [Read board sizes from a CSV file.])
#idea([5 · Gear generators], 3, [Helical, internal and planetary gears.], [`gear_outline`], [K2], [yes], [no], [check formulas in books], [jamming], [Internal gear: outline with more backlash.])
#idea([6 · Automatic housings], 3, [List of parts → box with openings.], [lab3d, webcad], [caliper], [yes], [no], [good], [heat, short circuits], [Extend project 7 with several openings.])
#idea([7 · Camera monitoring], 4, [Notice failed prints early.], [Pillow, later OpenCV], [fixed camera], [with pictures from the phone], [better], [medium], [false safety; privacy], [100 pictures with the label good or bad.])
#idea([8 · Local AI models], 3, [Explain logs without internet.], [Ollama, llama.cpp], [8 GB memory or more], [small models], [better], [-], [wrong answers], [Let it summarise a report from `diagnose`.])
#idea([9 · ESP32 accessories], 3, [Light, scale, climate in one housing.], [PlatformIO], [parts of chapter 22], [no, build on the PC], [yes], [good, check pins], [wiring; low voltage only], [Bench station with display only.])
#idea([10 · Phone dashboards], 2, [Your own page with large numbers.], [Flask], [phone], [yes], [no], [very good], [open port; keep it local], [Change the order in `dashboard.py`.])
#idea([11 · Telemetry database], 3, [Months of temperatures, analysed.], [SQLite], [Raspberry Pi or old phone], [yes], [no], [good], [data grows; thin it out], [`watch` for one week, then `health`.])
#idea([12 · Filament cost forecast], 2, [When do I need which colour?], [k2monitor, CSV], [scale], [yes], [no], [very good], [estimates; weigh regularly], [Grams per week and colour from `usage`.])
#idea([13 · Build pipelines], 3, [Pictures, STLs and price for each push.], [GitHub Actions], [none], [through `gh`], [runs at GitHub], [good], [secrets, foreign actions], [Add a preview picture to the workflow.])
#idea([14 · Research on network protocols], 4, [Describe CFS messages cleanly.], [websocat, Python, Wireshark], [your K2], [partly], [Wireshark], [arrange, do not guess], [only reading requests], [Save one raw answer per state.])
#idea([15 · Independent print management], 5, [Projects, jobs, stock, results in one place.], [Flask, SQLite, Git], [Raspberry Pi], [yes], [for several users], [good in small steps], [wrong job sent; confirm by hand], [Join `project_browser`, `store` and `app05`.])
#idea([16 · CAD in the browser], 4, [Several designs, saved and shared.], [Flask, JavaScript], [none], [yes], [no], [very good], [foreign input; limits], [Second part type in `webcad`.])
#idea([17 · Your own parts library], 2, [Tested holes, clips, hinges to reuse.], [lab3d, PartCAD as a model], [K2 for tests], [yes], [no], [good], [untested dimensions], [Move the hook of project 20 into `lab3d`.])

=== Ready, or still open?
#tbl((1.6fr, 1.7fr), [Idea], [State],
  [Common K2 and CFS app], [Ready with the simulator, *test compatibility* on your K2],
  [Local print management], [Ready to implement],
  [Automatic model checks], [Ready, included],
  [Replacement parts by parameters], [Ready, project 23],
  [Telemetry, history, cost forecast], [Ready; needs your data],
  [Own model archive, searchable], [Ready: Git and `project_browser`],
  [Automatic documentation], [Ready: README from script options],
  [AI-assisted CAD], [Experimental],
  [Cardputer status], [Compiles, *test compatibility*],
  [ESP32 accessories], [Compiles, *test compatibility*],
  [STL builds with Actions], [Ready, included],
  [Start prints automatically], [*Not recommended* without a person, empty-plate check and fire protection],
  [Print access from the internet], [*Not recommended.* VPN, reading only],
  [Changing the CFS by own commands], [*Not recommended*, undocumented])

#set heading(numbering: none)
#heading(level: 2, numbering: none)[Prompts for AI assistants]
#ix("prompts")
These texts are also files in `prompts/`. Replace the parts in angle brackets. Put number 0 at the beginning of each session.
#for f in ("00-house-rules", "01-improve-a-repository", "02-python-app", "03-web-dashboard", "04-cad-model", "05-investigate-an-api", "06-debug-termux", "07-review-a-repository", "08-refactor", "09-write-tests", "10-documentation", "11-release", "12-hardware-accessory", "13-several-agents") {
  let t = read("../../prompts/" + f + ".md").replace("\r", "").split("\n")
  heading(level: 4, t.first().trim("#").trim())
  code-box(title: "prompts/" + f + ".md", { set text(size: 7.4pt); set par(leading: 0.45em); raw(t.slice(1).join("\n").trim(), block: true) })
}

#heading(level: 2, numbering: none)[More source code]
#ix("source code, complete")
These files belong to the programs above and complete the printed code. The tests show how each part is checked.
=== The drawing part of lab3d
#src("lab3d/shapes.py")
=== The command line of k2monitor
#src("k2monitor/__main__.py")
#src("k2monitor/config.py")
=== Small tools
#src("tools/find_printer.py")
#src("tools/csv_report.py")
=== Scripts
#src("scripts/validate_models.py")
#src("scripts/build_all.py")
#src("scripts/termux-setup.sh", lang: "bash")
#src("scripts/windows-setup.ps1", lang: "powershell")
=== Tests
#src("tests/test_fit.py")
#src("tests/test_monitor.py")
#src("tests/test_rebuild.py")
#src("tests/test_tools.py")
#src("tests/test_apps.py")
#src("tests/test_webcad.py")

#heading(level: 2, numbering: none)[Glossary]
#let terms = (
  ("API", [Agreed way in which programs ask each other]), ("ARM64", [Processor type of phones, also `aarch64`]), ("Artifact", [File that a GitHub run produces]),
  ("Bed", [Heated plate on which the part is made]), ("Boolean operation", [Joining, cutting or intersecting solids]), ("Branch", [Separate line of versions in Git]), ("B-Rep", [Description of a solid by exact surfaces]), ("Brim", [Flat ring around the first layer]), ("Buffer", [Part between CFS and printer that keeps some filament ready]),
  ("CFS", [Creality Filament System: box with four spools, changes filament automatically]), ("CLI", [Program operated by typed commands]), ("Commit", [Saved version in Git]), ("CoreXY", [Drive in which two motors move the head together]),
  ("Dependency", [Foreign package that a program needs]), ("Elephant foot", [First layers wider than the part]), ("Extruder", [Pushes filament into the nozzle]),
  ("FDM", [Printing with melted plastic thread]), ("Firmware", [Software inside a device]), ("Fluidd", [Web page for operating Klipper printers]), ("Flushing", [Pushing out the old colour]),
  ("G-code", [Text file with the printer's movements]), ("GPIO", [Freely usable pin of a microcontroller]), ("Infill", [Pattern inside a part]), ("Input shaping", [Correction against vibration]), ("Involute", [Curve of good gear teeth]),
  ("JSON", [Text format for data]), ("Klipper", [Printer firmware, a small computer does the calculation]), ("Layer", [One printed level]), ("Manifold", [Surface that clearly separates inside from outside]), ("Mesh", [Surface of triangles]), ("Moonraker", [Network service for Klipper]), ("MVS", [Largest amount of plastic per second that still melts well]),
  ("Non-planar", [Printing with layers that are not flat]), ("Overhang", [Area with nothing underneath]), ("Parametric", [Controlled by changeable measurements]), ("Port", [Numbered door of a computer in the network]), ("Pressure advance", [Balances pressure in the nozzle at corners]), ("Prime tower", [Block on which the nozzle prepares after a colour change]), ("PRoot", [Runs Linux folders without root rights]), ("PTFE tube", [Smooth tube in which filament slides]), ("Pull request", [Suggestion to take over a branch]),
  ("Raft", [Printed base below a part]), ("Repository", [Project folder with its complete history]), ("Retraction", [Pulling back filament against threads]), ("RFID", [Chip in the spool that is read without contact]), ("Root", [Account with all rights]),
  ("Seam", [Place where each outline begins]), ("Slicer", [Turns a model into G-code]), ("SSH", [Encrypted terminal connection]), ("STEP", [Exchange format with exact surfaces]), ("STL", [Exchange format with triangles only]), ("Termux", [Linux command line for Android]), ("Toolpath", [Path of the nozzle]), ("Virtual environment", [Separate folder for Python packages]), ("Warping", [Corners bend up while cooling]), ("Watertight", [Mesh without holes]), ("WebSocket", [Connection that stays open for messages in both directions]))
#ix("glossary")
#columns(2, gutter: 18pt, { set text(size: 8.8pt); for (t, d) in terms { block(above: 5pt, below: 5pt, breakable: false)[*#t:* #d] } })

#heading(level: 2, numbering: none)[Sources]
#ix("sources")
All pages were opened in December 2026. Software versions and repository data are of 25 December 2026.
#let sources = (
  ([Creality Wiki: K2, CFS, error codes, maintenance, Creality Print], "https://wiki.creality.com"),
  ([Creality: K2 Series Klipper, source code, V1.1.3.13, 20 October 2025], "https://github.com/CrealityOfficial/K2_Series_Klipper"),
  ([Creality: Creality Print, source code and profiles], "https://github.com/CrealityOfficial/CrealityPrint"),
  ([Creality K2 Helper Script Wiki (community)], "https://github.com/bbraeu/Creality-Helper-Script-Wiki-K2"),
  ([DaviBe92: Creality K2 Plus WebSocket notes, checked by the author on 1.1.3.13], "https://github.com/DaviBe92/k2-websocket-re"),
  ([Moonraker documentation], "https://moonraker.readthedocs.io/en/latest/"),
  ([Klipper documentation], "https://www.klipper3d.org/"),
  ([OrcaSlicer 2.5.4 with the profile "Creality K2 0.4 nozzle"], "https://github.com/OrcaSlicer/OrcaSlicer"),
  ([Termux packages (ARM64 index)], "https://packages.termux.dev"),
  ([M5Stack: Cardputer-Adv], "https://docs.m5stack.com/en/core/Cardputer-Adv"),
  ([kennetek: gridfinity-rebuilt-openscad, standard.scad], "https://github.com/kennetek/gridfinity-rebuilt-openscad"),
  ([3MF Consortium: specification], "https://3mf.io"),
  ([Ahlers et al.: 3D Printing of Nonplanar Layers for Smooth Surface Generation, CASE 2019], "https://tams-www.informatik.uni-hamburg.de/publications/2019/case_ahlers_2019.pdf"),
  ([QuickCurve: slightly non-planar 3D printing, arXiv 2406.03966, 2024], "https://arxiv.org/abs/2406.03966"),
  ([Sigmund: A 99 line topology optimization code written in Matlab, 2001], "https://doi.org/10.1007/s001580050176"),
  ([Lorensen, Cline: Marching Cubes, 1987 (related to our marching tetrahedra)], "https://doi.org/10.1145/37401.37422"),
  ([Kaspersky: malicious Blender model files, 2025], "https://www.kaspersky.com/blog/malicious-blender-model-files/54948/"),
  ([US Federal Register: interim final rule including metal additive manufacturing, 6 September 2024], "https://www.federalregister.gov/documents/2024/09/06/2024-19633"),
  ([US eCFR: Commerce Control List, title 15, part 774], "https://www.ecfr.gov/current/title-15/subtitle-B/chapter-VII/subchapter-C/part-774"),
  ([US Copyright Office: Section 1201 rulemaking 2024. It includes an exemption about 3D printer material], "https://www.copyright.gov/1201/2024/"),
  ([US FDA: 3D Printing of Medical Devices], "https://www.fda.gov/medical-devices/products-and-medical-procedures/3d-printing-medical-devices"),
  ([Choose a License (GitHub)], "https://choosealicense.com"),
  ([SLSA: security levels for software supply chains], "https://slsa.dev"))
#for (i, (t, u)) in sources.enumerate() { block(above: 6pt, below: 6pt, breakable: false, text(size: 9pt)[#(i + 1). #t \ #link(u)]) }

#heading(level: 2, numbering: none)[Index]
#columns(3, gutter: 14pt, { set text(size: 8.6pt); make-index() })

#heading(level: 2, numbering: none)[Quick reference to print]
#grid(columns: (1fr, 1fr), gutter: 12pt,
  code-box(title: "Every day", ```bash
cd ~/3d-printing-dev-lab
. .venv/bin/activate
git pull
python projects/p02_nameplate.py --text HI
python scripts/validate_models.py
cp models/p02* ~/storage/downloads/
```), code-box(title: "Printer, only reading", ```bash
python -m k2monitor probe
python -m k2monitor status
python -m k2monitor cfs
python -m k2monitor watch
python -m k2monitor dashboard
python -m k2monitor report
```),
  code-box(title: "Save work", ```bash
git status
git diff
git add FILE
git commit -m "What and why"
git push
gh run watch
```), code-box(title: "Practise without a printer", ```bash
python -m k2monitor mock
# second window:
export K2_HOST=127.0.0.1
python -m k2monitor status
```))
#tbl((auto, auto, auto, auto, 1fr), [Material], [Nozzle], [Bed], [CFS], [Remember],
  [PLA], [220], [50], [yes], [Not in a hot car], [PETG], [250], [70], [yes], [Dry it, thin glue as separator],
  [ABS / ASA], [250 / 260], [100 / 90], [yes], [Lid closed, fresh air], [TPU], [220], [40], [*no*], [Spool holder, slow, dry])
#grid(columns: (1fr, 1fr), gutter: 12pt,
  [*Gap per side:* press 0.05 · tight 0.15 · lid 0.25 · thread and hinge 0.35 mm], [*Walls:* 2 normal · 4 functional · 5 loaded. *Overhang* up to 45°])
*Before each print:* clean plate · right nozzle · slots compared · preview seen · smoke detector · stay for the first layer.
