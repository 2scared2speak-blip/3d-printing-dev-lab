#import "../lib.typ": *
#part("Context", [Licences, forbidden designs, hidden corners of the net and the safety rules that keep a hobby enjoyable.])

== Commercial software, piracy and free alternatives <licences>
#ix("licences", "piracy", "abandonware", "malware")
#emph[This chapter gives general information as of December 2026. It is not legal advice.]

=== Why copied CAD software exists, and why it is a bad deal

CAD programs were expensive tools for companies for decades. Students and hobbyists wanted to learn with the same tools, and copied versions spread through floppy disks, bulletin boards and later file-sharing networks. Two things changed this: makers now offer free or cheap personal versions, and free software has become good enough for almost any printed part.

*How programs check licences, in general:* a serial number, a file bound to one computer, a USB key, a licence server in the company, or a login with regular online checks. A "cracked" version has been changed so that this check no longer works. That means: *a stranger changed the program and you run the result with your rights.*

#tbl((1.1fr, 2fr), [Risk], [What happens],
  [Malware], [Changed installers are a common way to spread password stealers. The instruction "switch off your virus scanner first" is part of the trick],
  [Infected project files], [Not only programs: at the end of 2025, security companies described Blender files on 3D model sites whose built-in Python scripts installed the password stealer StealC V2],
  [No updates], [Known security holes stay open],
  [Wrong results], [A damaged program may calculate or export incorrectly],
  [Legal trouble], [Some programs report unlicensed use. Companies receive claims],
  [Lost work], [Files may carry marks of a student or unlicensed version])
#tip[In Blender, leave *Auto Run Python Scripts* switched off (Preferences → Save & Load). Then a downloaded file cannot start its scripts by itself.]

=== Comparison: commercial and free

#tbl((auto, 1.2fr, 1.3fr, 1.5fr), [Program], [Licence idea], [Strength], [Free way to a similar result],
  [Autodesk Fusion], [Subscription. Free version for personal use with limits], [CAD, CAM and simulation in one], [FreeCAD; build123d for code],
  [SolidWorks], [Subscription. Low-priced offer for makers], [Mechanical assemblies in industry], [FreeCAD with its assembly workbench],
  [AutoCAD], [Subscription], [2D drawings, DWG], [FreeCAD, LibreCAD, QCAD. LibreDWG reads DWG],
  [Rhino], [One-time purchase per version], [Free-form surfaces, Grasshopper], [Blender with Geometry Nodes; `rhino3dm` reads its files],
  [Commercial slicers], [Purchase or subscription], [Support, special machines], [OrcaSlicer, PrusaSlicer, Cura],
  [Farm and printer managers], [Subscription per printer], [Many printers, users, reports], [Fluidd, Spoolman, OctoPrint, `k2monitor`])
Offers change often. Look at the maker's page for the present conditions, above all for *commercial use of the free version*.

#tbl((1.2fr, 1fr, 1fr, 1fr, 1fr), [Task], [FreeCAD], [OpenSCAD], [CadQuery, build123d], [Blender],
  [Exact housing], [very good], [good], [very good], [poor],
  [Round edges], [good], [hard work], [very good], [good, not exact],
  [Many variants], [spreadsheet], [very good], [very good], [Geometry Nodes],
  [Read STEP], [yes], [no], [yes], [with add-on],
  [Figure, relief], [no], [no], [no], [very good],
  [Runs in Termux], [no], [yes], [no], [no])

=== File formats and working together

STEP, IGES, 3MF, STL and SVG are open or widely documented. Formats like SLDPRT, F3D or DWG belong to one maker. Save a STEP copy of each important part: it can still be opened when a subscription ends. Reading a foreign format in order to work together is allowed in many countries, copying the program that does it is not.

*Rebuilding is allowed, copying is not.* You may write your own slicer, because ideas and methods are generally free. You may not take over program code, icons, texts or trademarks without permission, and patents can protect single methods.

=== Which licence for what?
#ix("GPL", "MIT", "Creative Commons")
#tbl((auto, 1.6fr, 1.5fr), [Licence], [Others may], [Others must],
  [MIT, BSD], [use, change and sell it, also in closed products], [keep the copyright notice],
  [Apache 2.0], [the same, plus a patent permission], [keep notices, name changes],
  [GPL], [use, change and sell it], [pass on the source of their version under GPL],
  [AGPL], [the same], [offer the source also when it only runs as a web service],
  [CC BY], [use texts and models], [name you],
  [CC BY-NC], [use them, but not commercially], [name you. Not a free licence in the strict sense],
  [CC0, Unlicense], [do anything], [nothing],
  [*no licence*], [*look at it only*], [ask the author])
For this project: MIT for code. For models, `LICENSE-CHOICES.md` in the template helps you choose. An STL that you download with "NC" may not be sold as a print.

=== Old software and preservation

"Abandonware" is not a legal term. A program that is no longer sold still has an owner. Legal ways are: ask the owner, look for a released source, use collections such as the Internet Archive and Software Heritage, and read the old files with a free program.

=== Check a suspicious file <checkfile>
#ix("checksums", "signatures")
Start with the first step and stop when something is wrong.

+ *Origin.* Does the link lead from the maker's own page? Type the address yourself. Search ads lead to copies.
+ *Checksum.* It proves that the file is the same as at the source, not that the source is good.
  #cmd(windows, ```powershell
Get-FileHash .\tool.zip -Algorithm SHA256
Get-AuthenticodeSignature .\setup.exe | Format-List Status, SignerCertificate
```, [Calculates the fingerprint and shows the digital signature.], see: [`Status : Valid` and the name of the maker.], fail: [`NotSigned` is common in free software: then compare checksums. `HashMismatch`: the file was changed, delete it.])
  In Termux or Linux: `sha256sum tool.zip`. With a signature file: `gpg --verify tool.sig tool.zip`, or `cosign` when the project uses it.
+ *Virus scan.* Windows Defender: right click → scan. A public service such as VirusTotal *publishes* the file to researchers, so send no private files.
+ *What is inside?* `file tool.bin`, `unzip -l tool.zip`. An "STL" that is an `.exe` or `.scr` is an attack.
+ *Packages.* `pip-audit` and `osv-scanner` find known weaknesses. Look for misspelt names: `trimesh`, not `trimmesh`.
+ *Install scripts.* Load first, read, then run: `curl -o install.sh URL && less install.sh`.
+ *Try it in isolation.* Windows Sandbox (Pro, Enterprise and Education editions), a virtual machine or a container without your files and without network access.
A virtual environment (`venv`) is *not* protection. Programs in it can read all your files.

== Restricted designs and responsible printing <restricted>
#ix("export control", "product liability", "medical devices", "intellectual property")
Not everything that a printer can make may be made, shared or sold. The reasons are protection of people, of inventors and of public safety.

#tbl((1.1fr, 1.6fr, 1.4fr), [Area], [Reason], [What it means for you],
  [Copyright], [Figures, artistic models, program code], [Respect the licence. Fan models: private use is often tolerated, selling is not],
  [Design rights, patents, trademarks], [Shape, function, logo], [Repairs for yourself are usually less critical than selling. No brand logos],
  [Industrial designs], [Contracts and trade secrets], [Do not pass on drawings from your employer],
  [Export control], [Technology with military use], [Sharing a file across a border can count as export. The USA added certain metal 3D printing equipment and technology in September 2024],
  [Medical devices], [Must not injure], [In the USA the FDA is responsible; elsewhere there are similar rules. Aids for daily life such as a pen grip are different from implants],
  [Weapons and their parts], [Danger to life], [Making, owning or only sharing files is a crime in many countries. *This book contains nothing about them*],
  [Safety parts], [Failure injures people], [No parts for brakes, steering, climbing, lifting, child seats, gas],
  [Food contact], [Gaps between layers, colourants, brass nozzle], [Decoration yes. No cutting boards or bottles])

*Rules differ from country to country*, sometimes from state to state, and they change. What counts is where you live, where the server is and where the user lives. If you sell something, you are responsible for its safety as a manufacturer. Ask a lawyer or your chamber of commerce *before* selling.

=== What an FDM part cannot do
#ix("strength")
- *Between layers it is weaker.* Depending on material and settings, it often holds only half as much there as along the lines.
- *It becomes soft with heat.* PLA from about 55 °C, PETG from about 75 °C, ABS from about 95 °C.
- *It gives way over time.* A constant load slowly bends plastic, also far below its breaking load.
- *Each print is different.* Moisture, temperature and a short pause change its strength. Nobody sees a weak layer from outside.
- *A calculation does not replace a test.* Industry uses certified material, test parts from the same job and safety factors.

=== Good projects without this risk

#tbl((1fr, 1.6fr), [Idea], [Project of this book],
  [Housings for electronics], [7 and 16, only for low voltage],
  [Teaching models and mechanisms], [14 and 24],
  [Brackets without danger], [4, 9 and 13, light loads],
  [Robot housings], [16 as a start, 21 for the base],
  [Measuring aids], [1; gauge with holes in steps of 0.1 mm],
  [Cable order], [4],
  [Repairs in the household], [23, not at gas, heat or safety switches])

*Before you print a stranger's model, ask:* Who made it? Which licence? What happens if it breaks? Can heat, food, children or mains voltage touch it? If one answer worries you, take a bought part.

== Hidden corners of the net <underground>
#ix("darknet", "deep web", "preservation")
=== Three words that are often mixed up

#tbl((auto, 1.6fr, 1.5fr), [Word], [Meaning], [Example],
  [Surface web], [Found by search engines], [Wikis, public GitHub projects],
  [Deep web], [Not in search engines, mostly ordinary], [Your mailbox, private repositories, forum areas with a login],
  [Darknet], [Reachable only with special software, sender and receiver are hidden], [Onion services in the Tor network])
The darknet is a technique, not a crime. Newspapers offer secure mailboxes there, and people in unfree countries read the news. Its anonymity also protects fraudsters. For 3D printing you find nothing there that is worth the risk: good knowledge lives where others can check and correct it.

=== Where the culture comes from

Independent developers have always taken devices apart to understand and extend them. RepRap, the project that brought 3D printers home, published everything from 2005 onwards. Klipper, OrcaSlicer (a descendant of Slic3r, PrusaSlicer and Bambu Studio) and the CFS notes exist because people passed on their source and findings. Unofficial groups in chats and forums find errors early. They also spread half-truths quickly.

*Secret does not mean better.* Ask of each "secret tip":
+ Can I read the source, and has anybody else read it?
+ For which printer and which *version* was it tested? With what result?
+ Who is harmed if it is wrong?
+ Is there a way back?
+ Why is it not public? "Because the makers do not want you to know" is a sales trick.

=== Risks of anonymous downloads

#tbl((1.2fr, 1.8fr), [Risk], [Protection],
  [Nobody is responsible], [Take the file from the project's own page],
  [Changed copy], [Compare checksum and signature],
  [Attack through a dependency (supply chain)], [Fixed versions, few packages, `pip-audit`, watch for new maintainers],
  [Technical misinformation], [Two independent sources, small test, simulator],
  [Stolen files], [Do not download, do not share. Also "only for looking" can be a crime],
  [Firmware for "all K2 models"], [Never. Standard, Pro and Plus differ])

*Better places:* GitHub Discussions of the projects, the Klipper forum, Hackaday.io, r/openscad and r/klippers, Printables, the Voron and RepRap communities, and chapter 30. If you find an error, write a good report: version, steps, expected and actual result. That is how unofficial knowledge becomes solid knowledge.

=== Is a finding true? Four levels

#tbl((auto, 1.6fr, 1.4fr), [Level], [Meaning], [Example in this book],
  [Documented], [The maker or project describes it], [`/printer/info` in Moonraker],
  [Shown by experiment], [Somebody showed it with version and steps], [`boxsInfo` on a K2 Plus],
  [Assumed], [Plausible, nobody tested it], [The same field names on every K2],
  [Unproven], [Only claimed], ["This image makes the K2 twice as fast"])

== Safety in the workshop and on the network <safety>
#ix("safety", "backup", "fire")
=== Fire, fumes and fingers

#danger[A printer combines heat, plastic and long unattended hours. Smoke detector in the room. Nothing flammable next to it. A fire extinguisher or fire blanket within reach. No prints when nobody is at home, until you know the machine well, and even then only with a smoke detector.]

- *Heat:* nozzle up to 300 °C, bed up to 100 °C. Wait until it has cooled before you clean.
- *Movement:* hands out while the head moves. Up to 600 mm/s is faster than you can react. Tie back long hair.
- *Fumes:* ABS and ASA release styrene. Closed housing, fresh air or outlet to the outside. Not in a bedroom. PLA and PETG also give off fine particles.
- *Electricity:* pull the plug before you open the housing. Never the power supply itself.
- *Never bypass:* temperature limits, `verify_heater`, end stops, door sensor, fuses, thermal cut-out.
- *Knives and scrapers:* away from the body. The CFS cutter is also a blade.

=== The network

+ Printer, phone and PC in the home network. Visitors get the guest network.
+ No port forwarding, no DMZ, no "remote" switch without need.
+ From outside: only by VPN. Watching yes, starting no.
+ Dashboards on `127.0.0.1`. Only use `--lan` when you need it.
+ Creality's cloud is comfortable. It also means that pictures and jobs go through foreign servers. Decide deliberately.
+ Put an API key into the environment or into `~/.k2monitor/config.json`, never into the project folder.

=== Secrets in Git
#ix("secrets", "gitleaks")
`.gitignore` does not protect a file that Git already knows. Before the first push:
```bash
git ls-files | rg -i "env|key|secret|config.local"
gitleaks git .
```
Key already pushed? *First* cancel it at the provider, *then* remove it from the history. Copies on the net can no longer be called back.

=== Firmware and recovery
Even if you never want to change anything, prepare a way back:
+ Write down the firmware version (Settings → System).
+ Save a copy of the configuration files, chapter 17.
+ Bookmark Creality's page with firmware *for exactly your model*.
+ Read the instructions for resetting *now*, not in an emergency.
+ Run `python tools/api_explorer.py versions --save before.json` before each update, and compare afterwards.
If a change goes wrong: switch off, breathe, make no second change, restore the copy, ask with the log file.

=== The levels, in full

#tbl((auto, 1.5fr, 1.3fr, 1.4fr), [Level], [In this book], [Needs], [Stop when],
  level(1), [Chapters 7, 15, 16; `probe`, `status`, `cfs`, explorer], [Permission for the network], [You are asked for a password that you do not know],
  level(2), [Chapters 12, 13, 19, 20; AI assistants; `upload`], [Git, tests, virtual environment], [A tool wants more rights than it needs],
  level(3), [Chapter 22], [Wiring checked twice, own supply], [Something smells, gets hot or restarts],
  level(4), [Chapter 17, only described], [Copy, way back, experience with Klipper], [You cannot explain the line that you change],
  level(5), [Chapter 17, *not* guided], [Second printer or readiness to lose this one], [Always, if it is your only printer])

*A good experiment:* one question, one change, cold printer at the beginning, limits written down before, a person present, a protocol, and a decision in advance when you stop.
