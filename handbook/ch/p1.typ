#import "../lib.typ": *
#part("Start", [The way from an idea to a printed part, and three places to work: your phone, a Linux system and your Windows PC.])

== How to use this book
#ix("test status", "learning path")
This book takes you from the first Python line to your own printer software. You can read it from front to back, or start where you need help. Everything it describes also exists as working files in the project folder, so you never have to type long programs.

=== What you need

#tbl((auto, 1fr, 1fr), [Thing], [Used for], [Needed?],
  [Android phone with Termux], [Python, Git, generating models, watching the printer], [Yes, or a PC],
  [Windows PC], [Creality Print, larger CAD programs, flashing ESP32 boards], [For slicing: yes],
  [Creality K2 with CFS], [Printing in up to four colours per CFS unit], [From chapter 14 on],
  [GitHub account], [Storing, testing and sharing your work], [Recommended],
  [Cardputer ADV or an ESP32 board], [Small displays, scale and sensors], [Only for chapter 22])

=== Signs used in the book

#grid(columns: (1fr, 1fr), gutter: 12pt,
  [#android \ Type this in Termux on the phone.],
  [#windows \ Type this in PowerShell on the PC.],
  [#linux \ Type this in a Linux terminal: PRoot, WSL or a server.],
  [#both \ Works the same in both, once the virtual environment is active.])

Projects show their difficulty like this: #stars(1) up to #stars(5). Work on the printer or with electronics also has a risk level:

#tbl((auto, auto, 1fr, 1fr), [Level], [Name], [What can happen], [Before you start],
  level(1), [Read-only research], [Almost nothing. Wrong data on your screen.], [Your own network and your own printer.],
  level(2), [Software experiments], [Lost files, a wasted evening.], [Git commit first, virtual environment.],
  level(3), [External hardware], [A burnt sensor, a hot USB supply.], [Chapter 22 basics, separate power supply.],
  level(4), [Printer configuration], [Printer needs a reset, bad prints, crash of the print head.], [Written backup, tested way back, time.],
  level(5), [Changed firmware], [Printer no longer starts, no warranty help.], [This book explains it but does not guide you through it.])

=== What was tested, and what was not <tested>
Every program in this book was run before it was printed here. No physical K2 was available, so nothing about the printer is claimed from own measurement.

#tbl((1.1fr, 0.8fr, 1.6fr), [Part], [Status], [How],
  [Python course, apps, tools, tests], [Tested], [Windows 11 with Python 3.13, and Termux packages in the official Termux container with Python 3.14. The container uses a PC processor (x86_64). A phone uses ARM64, so install times and rare package problems can differ.],
  [25 printable projects], [Tested as models], [Closed surface, size, volume, fit of matching parts, sliced with the official K2 profile in OrcaSlicer 2.5.4. *Not printed.*],
  [Times and grams], [Slicer estimates], [0.20 mm profile, 15 % infill, Hyper PLA profile. Real prints also need heating, levelling and colour flushing.],
  [K2 monitor and dashboard], [Tested with a simulator], [The pretend printer in `k2monitor/mock.py` copies the documented message formats. Your firmware may differ.],
  [CFS data on port 9999], [Not verified on a K2], [Based on community notes, checked by their author on a K2 Plus.],
  [ESP32 firmware], [Compiles], [Built for the ESP32-S3 and ESP32. Not run on a device.],
  [Creality steps on the touch screen], [Quoted], [Taken from the Creality Wiki in December 2026.])

Purple boxes mark each procedure that needs the real printer. When your K2 behaves differently from the text, trust the printer and Creality's own documentation.

=== A learning path

+ Chapters 2 and 3: understand the process, set up Termux.
+ Chapter 7, lessons 1 to 10, and two apps from chapter 8.
+ Chapter 9: put your work on GitHub.
+ Chapter 12: print projects 1, 6 and 3, then your own nameplate in two colours.
+ Chapters 15 and 16: connect to the K2, start the read-only monitor.
+ After that, follow your interest: AI assistants, experimental slicing or electronics.

== From idea to object
#ix("workflow", "slicer")
#flow([*Idea* \ sketch, sizes], [*Python or CAD* \ script, FreeCAD], [*3D model* \ STL, 3MF], [*Slicer* \ Creality Print], [*G-code* \ layers, speeds], [*K2* \ prints], [*Object* \ measure, improve])

A 3D printer like the K2 melts plastic thread (filament) and lays it down in thin layers. The printer knows nothing about your model. It follows a long list of movements, the G-code, which a *slicer* calculates from the model.

#tbl((auto, 1fr, 1fr), [Step], [On Android], [On Windows],
  [Idea and measuring], [Notes and photos. Measure with a caliper, not with an app.], [The same],
  [Modelling with code], [Python with `lab3d`, OpenSCAD], [Also CadQuery and build123d],
  [Modelling with the mouse], [Browser tools. Hard work on a small screen.], [FreeCAD, Blender],
  [Checking the mesh], [`validate_models.py`], [The same, plus a 3D view],
  [Slicing], [Send the file to the PC. Creality Print is a desktop program.], [Creality Print or OrcaSlicer],
  [Printing], [Start on the printer's screen or in Creality's app], [Creality Print or the printer's screen],
  [Watching], [`k2monitor`, Fluidd in the browser], [The same])

=== File formats
#ix("STL", "3MF", "STEP", "OBJ", "G-code", "file formats")
#tbl((auto, 1.2fr, 1fr, 1fr), [Format], [Contains], [Good for], [Weak point],
  [STL], [Only triangles. No unit, no colour, no names.], [Sharing one simple part], [Cannot store colours],
  [3MF], [Triangles, unit, several parts, colours, sometimes slicer settings], [Multicolour, projects], [Settings differ between slicers],
  [STEP], [Exact curves and surfaces], [Changing a part later in CAD], [Must become a mesh for printing],
  [OBJ], [Triangles with colours or textures in extra files], [Coloured art, scans], [Easy to lose the extra files],
  [G-code], [Finished movements for one printer and one material], [Printing], [Do not reuse it on another printer])

#warn[An STL never holds colours. When a multicolour project offers one STL per colour, import all of them together as *one object with several parts*, so they stay in place.]

=== Words you meet every day

- *Layer height*: thickness of a layer. 0.20 mm is the normal value for a 0.4 mm nozzle.
- *Walls*: the outlines of each layer. More walls make a part stronger than more infill does.
- *Infill*: the pattern inside, 15 % is enough for most things.
- *Overhang*: a part of a layer with nothing below it. Up to about 45° usually prints without help.
- *Support*: a removable structure below overhangs.
- *Brim*: a flat ring around the first layer that holds small or tall parts on the plate.

== Set up Termux
#ix("Termux", "pkg", "pip", "virtual environment")
Termux gives your phone a real Linux command line, without changing Android and without root rights.

=== Install the app

+ Open #link("https://f-droid.org/packages/com.termux/")[f-droid.org/packages/com.termux] in the phone's browser, or the releases page of #link("https://github.com/termux/termux-app")[github.com/termux/termux-app].
+ Download and install Termux. Android asks whether the browser may install apps. Allow it once and switch it off again afterwards.
+ For notifications also install *Termux:API* from the *same* source. Apps from different sources have different signatures and refuse to work together.
+ Open Termux. The first start unpacks files for about a minute.

#warn[Do not use an old copy from another app store. The F-Droid and GitHub versions are the ones the Termux project points to.]

=== First commands

#cmd(android, ```bash pkg upgrade```, [Gets the newest list of programs and updates everything installed. `pkg` is Termux's installer.],
  see: [A list of packages and the question `Do you want to continue? [Y/n]`. Press Enter. For questions about configuration files, keep the default.],
  fail: [`Unable to locate package` or `Clearsigned file isn't valid`: run `termux-change-repo`, choose another mirror, and try again.])
#cmd(android, ```bash
pkg install python git gh openssh openscad nano jq ripgrep
pkg install python-numpy python-pillow python-lxml
```, [Installs the tools of this book. The second line gets Python packages that contain C code, already compiled for Termux.],
  see: [`Setting up python ...` and then the prompt `$` again.],
  fail: [`No space left on device`: free at least 2 GB. `CANNOT LINK EXECUTABLE ... library not found`: you mixed old and new packages. Run `pkg upgrade` completely, then install again. This happened in our test and the upgrade fixed it.])
#cmd(android, ```bash termux-setup-storage```, [Asks Android for access to your files and creates the folder `~/storage`.],
  see: [An Android question. After you allow it, `ls ~/storage/downloads` shows your downloads.],
  fail: [`Permission denied`: Android settings → Apps → Termux → Permissions → Files, allow, then run it again.])

=== Get the project

#cmd(android, ```bash
cd ~
git clone https://github.com/2scared2speak-blip/3d-printing-dev-lab.git
cd 3d-printing-dev-lab
bash scripts/termux-setup.sh
```, [Copies the project from GitHub and prepares it. The script shows its plan and waits for `y`. Read it first with `less scripts/termux-setup.sh` and leave with `q`.],
  see: [`p01_calibration_cube: 20.0 x 20.0 x 20.0 mm ... OK` and `Ready.`],
  fail: [`Repository not found`: the repository is private, so log in first with `gh auth login`, then `gh auth setup-git`. You can also unpack the ZIP file into the folder instead.])

=== pkg or pip?

#tbl((auto, 1fr, 1fr), [], [pkg], [pip],
  [Installs], [Programs, and Python packages built for Termux], [Python packages from pypi.org],
  [Where], [The whole Termux system], [The active virtual environment],
  [Use it for], [`python`, `git`, `openscad`, `python-numpy`, `python-scipy`, `python-lxml`], [`trimesh`, `flask`, `websockets`, `qrcode`],
  [Typical error], [`Unable to locate package`], [`Failed building wheel`: needs a compiler, look for a `python-...` package in `pkg`])

*Rule:* try `pkg search python-name` first. If nothing is found, use `pip`. A package with a lot of C++ or Rust code often cannot be installed on Android at all.

=== The virtual environment

A virtual environment is a folder with its own Python packages, so projects cannot disturb each other. The setup script made one with access to the packages from `pkg`:

#cmd(android, ```bash
python -m venv --system-site-packages .venv
. .venv/bin/activate
```, [Line 1 creates it once. Line 2 switches it on. *Do line 2 in every new session.*],
  see: [The prompt starts with `(.venv)`.],
  fail: [`ModuleNotFoundError` for something you installed: the environment is not active.])

=== Useful habits

#tbl((1fr, 1.3fr), [Do this], [Because],
  [Volume down + C stops a program], [It is the Ctrl key of the phone],
  [Swipe from the left edge for more sessions], [One for the dashboard, one for commands],
  [`termux-wake-lock` before long tasks, `termux-wake-unlock` after], [Android otherwise pauses Termux to save power],
  [`cp model.stl ~/storage/downloads/`], [Then every Android app can see the file],
  [`termux-open model.stl`], [Opens or shares it with an Android app])

=== What runs in Termux, and what does not <termuxmatrix>
#ix("compatibility", "manifold3d", "CadQuery", "build123d")
Results of our own test with Python 3.14 on 25 December 2026:

#tbl((auto, auto, 1fr), [Software], [Result], [Note],
  [numpy, scipy, pillow, lxml, pandas, matplotlib], [Works], [Install with `pkg`, for example `python-scipy`. With `pip` the builds of scipy, lxml and psutil failed.],
  [trimesh, flask, websockets, qrcode, pytest, meshio, solidpython2], [Works], [`pip install`],
  [OpenSCAD 2021.01], [Works], [`pkg install openscad`. The version it prints is misleading, the package is the 2021 release.],
  [manifold3d], [Build fails], [`lab3d` uses OpenSCAD instead],
  [CadQuery, build123d], [Do not run], [They need OpenCascade, which has no Android build. `pip` quietly installs CadQuery 2.3 from 2023, which then cannot run.],
  [fastapi, fullcontrol], [Install fails], [They need `pydantic-core`, whose Rust build does not know Android],
  [aider], [Install fails], [Asks for an older Python],
  [codex, opencode, ollama, llama-cpp], [Works], [Native packages from `pkg`],
  [Blender, FreeCAD, MeshLab, PrusaSlicer, OrcaSlicer], [No package], [Use a PC])

== Linux on Android, and other places to work
#ix("PRoot", "Termux:X11", "SSH", "containers", "code-server")
"Linux on the phone" can mean six different things. Choose the simplest one that runs your program.

#tbl((auto, 1.3fr, 1.1fr, 1fr), [Environment], [What it is], [Strong at], [Weak at],
  [1. Termux], [Programs built for Android], [Speed, Git, Python, monitoring], [Programs without an Android build],
  [2. PRoot], [Debian or Ubuntu files inside Termux, without root], [Programs made for ordinary Linux on ARM64], [Slower with many small files, no Docker],
  [3. Termux:X11], [A graphical screen for 1 and 2], [Simple desktop programs], [Small screen, limited 3D graphics],
  [4. SSH], [The phone controls another computer], [Slicing, builds, large tasks], [The other computer must be on],
  [5. Containers], [Packed Linux systems on a PC or server], [Trying strange software safely], [Do not run in Termux],
  [6. Browser], [An editor or CAD program from a server], [Nothing to install], [Needs a connection, your files are elsewhere])

=== Which software runs where

#tbl((1.3fr, auto, auto, auto, auto, auto), [Software], [Termux], [PRoot], [X11 needed], [SSH to PC], [Browser],
  [Python course, `lab3d`, `k2monitor`], [yes], [yes], [no], [yes], [dashboard],
  [OpenSCAD command line], [yes], [yes], [no], [yes], [playground],
  [OpenSCAD window], [`openscad-x`], [yes], [yes], [no], [playground],
  [CadQuery, build123d], [no], [likely \*], [no], [yes], [notebooks],
  [FreeCAD, Blender], [no], [heavy \*], [yes], [scripts only], [no],
  [Creality Print], [no], [no], [-], [no], [no],
  [Docker], [no], [no], [no], [yes], [no],
  [Codex, OpenCode], [yes], [yes], [no], [yes], [no],
  [Claude Code], [no], [yes \*], [no], [yes], [yes])

\* An ARM64 Linux build is published, but it was not tried on a phone for this book.

#warn[A download for "Linux x86_64" or "amd64" does not run on a phone. Your phone's processor is ARM64, also called `aarch64`. Check with `uname -m`. A program built for ordinary Linux also expects another system library (glibc) than Android has. That is why PRoot can run programs that Termux itself cannot.]

=== Tutorial: Debian in PRoot

#cmd(android, ```bash
pkg install proot-distro
proot-distro install debian
proot-distro login debian
```, [Downloads a small Debian and starts a shell in it. Inside, use `apt` instead of `pkg`.],
  see: [The prompt changes to `root@localhost:~#`. You are not really root. PRoot only pretends, inside this folder.],
  fail: [Downloads stop: use Wi-Fi and `termux-wake-lock`. `proot warning: can't sanitize`: usually harmless.])
#cmd(linux, ```bash
apt update && apt install -y python3-venv git
python3 -m venv ~/cad && . ~/cad/bin/activate
pip install cadquery
python -c "import cadquery as cq; print(cq.Workplane().box(20,20,20).val().Volume())"
```, [Tries CadQuery on the phone. OpenCascade for ARM64 Linux is a large download of several hundred megabytes.],
  see: [A number very close to `8000`], fail: [`No matching distribution`: your Python version is newer than the package supports. Use CadQuery on the PC through SSH.])
Leave with `exit`. Remove everything again with `proot-distro remove debian`. #emph[Not tested on a phone for this book.]

=== Tutorial: a graphical program with Termux:X11

+ Install the Termux:X11 app from the releases of #link("https://github.com/termux/termux-x11")[github.com/termux/termux-x11].
+ Install the Termux side and a small window manager, then start:
#cmd(android, ```bash
pkg install x11-repo
pkg install termux-x11-nightly openbox openscad-x
termux-x11 :0 -xstartup openbox &
DISPLAY=:0 openscad
```, [Starts the display, a window manager and OpenSCAD's normal window. `openscad-x` replaces the command line build.],
  see: [Open the Termux:X11 app: OpenSCAD fills the screen.],
  fail: [Black screen: open the app first, then start again. `cannot open display`: the `DISPLAY=:0` is missing.])
A mouse and keyboard help a lot. #emph[Not tested on a phone for this book. The packages exist in the ARM64 repository.]

=== Tutorial: use your PC from the phone with SSH <sshpc>

On the PC, install Ubuntu once with `wsl --install` in PowerShell and restart. Then:
#cmd(linux, ```bash
sudo apt install openssh-server
sudo service ssh start
```, [Starts an SSH server inside WSL. Windows needs `networkingMode=mirrored` in `.wslconfig` and a firewall rule for port 22 before other devices can reach it. A separate Linux computer or Raspberry Pi is simpler.], see: [`ip -4 addr` shows the address to use.])
#cmd(android, ```bash
ssh-keygen -t ed25519
ssh-copy-id you@192.168.1.20
ssh you@192.168.1.20
```, [Creates a key pair, copies the *public* half to the computer, and connects without a password.],
  see: [First time: a question about the host's fingerprint. Compare it, then type `yes`.],
  fail: [`Connection refused`: the server is not running. `Connection timed out`: wrong address, firewall, or another Wi-Fi network.])
Now `ssh you@192.168.1.20 "cd lab && python projects/p22_twisted_sculpture.py"` uses the PC's processor, and `scp you@192.168.1.20:lab/models/p22*.stl ~/storage/downloads/` fetches the result.

=== Browser-based development

- *Kiri:Moto* (#link("https://grid.space/kiri/")[grid.space/kiri]) slices in the browser. Good for looking at layers. Use Creality Print for real K2 jobs.
- *OpenSCAD Playground* (#link("https://github.com/openscad/openscad-playground")[source]) is OpenSCAD without installing.
- *GitHub Codespaces* gives you an editor and a Linux container for each repository. It has a monthly free amount, so stop it after use.
- *code-server* is VS Code on your own Linux computer. Reach it through an SSH tunnel: `ssh -L 8081:127.0.0.1:8080 you@192.168.1.20`, then open `http://127.0.0.1:8081` on the phone. The tunnel saves you from opening it to the network.

=== When an installation fails

#tbl((1.2fr, 1fr, 1.3fr), [Message], [Meaning], [What helps],
  [`Exec format error`], [Program for another processor], [Get the ARM64 build],
  [`No such file or directory` for a file that exists], [Program expects ordinary Linux], [Run it in PRoot],
  [`Failed building wheel`], [pip tried to compile], [`pkg search python-...`, or PRoot],
  [`Target triple not supported`], [Rust part without Android support], [PRoot or SSH],
  [`externally-managed-environment`], [pip refuses to change the system], [Create a virtual environment],
  [`Killed`], [Android stopped it, often for memory], [Smaller job, or SSH])

== Linux tools that every maker should know
#ix("Linux tools", "jq", "ripgrep", "websocat", "nmap", "tmux")
Small programs, each good at one job, joined with a pipe `|`. All examples below ran in Termux against the pretend printer from chapter 16. `yes` in the second column means that Termux has a package.

#tbl((auto, auto, 1.3fr, 1.5fr), [Tool], [Termux], [What it does], [Try it],
  [`bash`, `zsh`], [yes], [The shell that reads your commands], [`history | grep openscad`],
  [`tmux`, `screen`], [yes], [Keeps programs running when you close the window], [`tmux new -s print`, leave with Ctrl+B D, return with `tmux attach`],
  [`htop`], [yes], [Shows processor, memory, programs], [`htop`, leave with `q`],
  [`btop`], [root repo], [The same with graphs], [Works fully only on a PC],
  [`tree`, `find`], [yes], [Show and search folders], [`find . -name "*.stl" -mtime -1`],
  [`grep`, `rg`], [yes], [Search inside files. `rg` is faster and skips ignored files], [`rg "bed_temp" -g "*.json"`],
  [`sed`], [yes], [Replace text in files], [`sed -i 's/^wall=.*/wall=4/' a.ini`],
  [`awk`], [yes], [Calculate with columns], [`awk -F, '{s+=$7} END {print s}' jobs.csv`],
  [`jq`, `yq`], [yes], [Read JSON, read YAML], [`jq '.result.status.extruder'`],
  [`curl`, `wget`], [yes], [Talk to web addresses, download files], [`curl -s http://IP:4408/printer/info`],
  [`rsync`], [yes], [Copy only what changed], [`rsync -avn models/ pc:models/` (`-n` only shows)],
  [`tar`, `unzip`], [yes], [Pack and unpack], [`tar -czf backup.tgz projects`],
  [`file`, `stat`], [yes], [What kind of file is this, how big, how old], [`file download.bin`],
  [`diff`], [yes], [Compare two files], [`diff -u old.cfg new.cfg`],
  [`sha256sum`], [yes], [Fingerprint of a file], [`sha256sum -c SHA256SUMS`])

=== Network tools

#tbl((auto, auto, 1.4fr, 1.4fr), [Tool], [Needs root on Android?], [What it does], [On your own printer],
  [`ping`], [no], [Is the device there?], [`ping -c 3 192.168.1.50`],
  [`ip`, `ss`], [partly blocked by Android], [Own addresses and connections], [`ip route` on Linux],
  [`traceroute`], [no], [The way through the network], [One step means same network],
  [`nmap`], [no, for simple scans], [Which ports are open?], [`nmap -Pn -p 80,4408,9999 IP`],
  [`nc` (netcat)], [no], [Open one connection], [`nc -zv -w2 IP 4408`],
  [`websocat`], [no], [`curl` for WebSockets], [See the example below],
  [`socat`], [no], [Joins two connections], [Forward a port for testing],
  [`ssh`], [no], [Secure terminal and tunnels], [Chapter 17],
  [`tcpdump`, `tshark`], [*yes*], [Record network packets], [Use a PC instead],
  [Wireshark], [*yes* for recording], [Look at recorded packets], [On Windows],
  [mitmproxy], [no Termux package], [Look inside web requests of your own programs], [On the PC, see chapter 21])

=== Worked examples with real output

Read one value from JSON, add up numbers, and find where code lives:
#out("handbook/out/linux_tools.txt", from: 0, lines: 62)
Check a download, compare settings, edit a file and pack a backup:
#out("handbook/out/linux_tools.txt", from: 78, lines: 48)

=== Tools for developers

#tbl((auto, 1.2fr, 1.4fr), [Tool], [Role], [In 3D-printing projects],
  [Git, `gh`], [Versions, GitHub from the terminal], [Every design change stays reversible],
  [Python, pip, uv], [Language and installers. `uv` is a much faster pip], [`uv pip install -r requirements.txt`],
  [pytest], [Runs tests], [Is the lid still 0.2 mm smaller than the box?],
  [ruff, mypy], [Find mistakes without running the code], [`ruff check .`],
  [Node.js, npm], [JavaScript outside the browser], [Web interfaces, several AI tools],
  [CMake, Make, GCC, Clang], [Build C and C++ programs], [Slicers, manifold3d, firmware],
  [Docker, Podman], [Packed Linux systems], [Spoolman, FarmSlicer or PancakeSlicer on a PC],
  [SQLite], [Database in one file], [Filament inventory],
  [JupyterLab], [Notebooks: text, code and pictures], [Trying geometry step by step])

=== CAD programs without a window

#tbl((auto, 1fr, 1.6fr), [Program], [Where], [Command],
  [OpenSCAD], [Termux, PC], [`openscad -o box.stl -D 'width=40' box.scad`],
  [FreeCAD], [PC], [`freecadcmd script.py` runs Python with FreeCAD's functions],
  [Blender], [PC], [`blender --background --python script.py`],
  [OrcaSlicer], [PC], [`orca-slicer --load-settings "machine.json;process.json" --load-filaments pla.json --slice 0 part.stl`],
  [PrusaSlicer], [PC], [`prusa-slicer --export-gcode --load config.ini part.stl`],
  [CuraEngine], [PC], [`CuraEngine slice -j printer.def.json -l part.stl -o part.gcode`],
  [MeshLab], [PC], [Use its Python version, PyMeshLab])

A batch of ten sizes in one line:
```bash
for w in $(seq 20 10 110); do openscad -o "bin_$w.stl" -D "width=$w" bin.scad; done
python scripts/validate_models.py bin_*.stl
```
#tip[OrcaSlicer's command line made all time and weight estimates in this book. It needs *complete* profiles: the K2 profiles inherit from general ones, and these must be merged into one file first.]

== Set up Windows
#ix("PowerShell", "Windows", "winget")
The PC does what the phone cannot: Creality Print, CadQuery, large models and firmware for the ESP32.

#cmd(windows, ```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.13 -e
winget install --id GitHub.cli -e
```, [Installs Git, Python and the GitHub program from Microsoft's catalogue.],
  see: [`Successfully installed`. *Open a new window afterwards*, the old one does not know the programs yet.],
  fail: [`winget` is not recognised: update "App Installer" in the Microsoft Store.])
#cmd(windows, ```powershell
gh auth login
git clone https://github.com/2scared2speak-blip/3d-printing-dev-lab.git
cd 3d-printing-dev-lab
powershell -ExecutionPolicy Bypass -File scripts\windows-setup.ps1
```, [Logs in, copies the project and creates the virtual environment. The bypass counts for this single run and changes no setting.],
  see: [`Ready. In every new window: .venv\Scripts\Activate.ps1`],
  fail: [`running scripts is disabled` when activating: use `.venv\Scripts\python` directly, or allow your own scripts with `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.])

=== The same thing in both worlds

#tbl((1.1fr, 1fr, 1.3fr), [Task], [Termux / Linux], [PowerShell],
  [Show files], [`ls -lh`], [`Get-ChildItem`, short `dir`],
  [Search in files], [`rg "text"`], [`Select-String -Path *.py -Pattern "text"`],
  [Read JSON from the printer], [`curl -s URL | jq .result`], [`(Invoke-RestMethod URL).result`],
  [Is a port open?], [`nc -zv -w2 IP 4408`], [`Test-NetConnection IP -Port 4408`],
  [Fingerprint of a file], [`sha256sum file`], [`Get-FileHash file`],
  [Set a variable for programs], [`export K2_HOST=192.168.1.50`], [`$env:K2_HOST = "192.168.1.50"`],
  [Activate the environment], [`. .venv/bin/activate`], [`.venv\Scripts\Activate.ps1`],
  [Newest G-code file], [`ls -t *.gcode | head -1`], [`dir *.gcode | sort LastWriteTime | select -Last 1`])

Install *Creality Print* from Creality's own download page. When it starts, choose *K2* (not K2 Plus or K2 Pro) with the 0.4 mm nozzle. The version current in December 2026 is 7.3.3.
