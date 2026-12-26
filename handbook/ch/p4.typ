#import "../lib.typ": *
#part("The K2 and the CFS", [Load four colours, print your first multicolour part, and then let your own programs watch the printer without ever touching a control.])

== Printing with the K2 and the CFS <k2>
#ix("Creality K2", "CFS", "multicolour")
#untested[The steps in this chapter come from the Creality Wiki, read in December 2026. Names on the screen can change with firmware updates.]

=== Your printer in numbers

#tbl((1.2fr, 1.2fr, 1.8fr), [Property], [K2 (standard)], [What it means for you],
  [Print volume], [260 × 260 × 260 mm], [Leave 5 mm free on each side for brim and prime tower],
  [Nozzle], [up to 300 °C], [PLA to PA],
  [Bed], [up to 100 °C], [Enough for ABS and ASA],
  [Chamber], [closed, with sensor, *no* active heater], [Large ABS parts may still warp],
  [Motion], [CoreXY, up to 600 mm/s], [Normal profiles use 200 to 300 mm/s],
  [CFS], [up to 4 units, 16 colours], [Each unit holds 4 spools],
  [Network], [Wi-Fi 2.4 GHz, USB stick], [A phone on 5 GHz works if both are in the same network],
  [Storage], [8 GB], [Delete old jobs sometimes])
K2 Plus and K2 Pro are *different machines* with other sizes and firmware. Never use their profiles or firmware files on a K2.

=== Which filament may go into the CFS

#tbl((1fr, 1fr), [Suitable], [Use the spool holder instead],
  [PLA, PETG, ABS, ASA, PET, HIPS, PLA-CF, dry PVA and BVOH], [TPU and all soft filaments],
  [Spools 197 to 202 mm in diameter, 42 to 68 mm wide], [Damp or soft PVA and BVOH],
  [Round spools in good shape], [Brittle PPA-CF and PPS-CF; bent or bare cardboard spools])

=== Load a spool into the CFS

+ Cut the end of the filament at an angle and straighten the first 10 cm.
+ Put the spool into its slot. It should turn freely.
+ Push the filament into the slot's tube until you feel resistance. The CFS pulls it in.
+ The slot's light changes to steady white.
+ *Creality spool with RFID:* material and colour appear by themselves, if "Insertion Detection" is on. *Other spools* show "?": touch the slot and choose brand, type, name and colour.
+ To load it into the print head, select the slot and touch *Extrude*. To take it out, *Retract*. The head moves to the front left, cuts the filament and pulls it back.

#warn[The wrong material name means the wrong temperature. Check the slot table before each multicolour print. Also change the default filament settings after an RFID spool is read: Creality's wiki notes that the default Hyper PLA RFID profile can limit speed to 50 mm/s.]

=== Use the spool holder, for example for TPU
#ix("spool holder", "TPU")
+ *Retract* any CFS filament.
+ Press the ring of the connector between the buffer and the printer, and pull out the tube.
+ Connect the tube of the spool holder, and push the filament through.
+ On the screen, under *Spool Holder*, enter the material and touch *Extrude*.
+ When you send the print, take the tick away from *Enable CFS*.

=== The lights of the CFS

#tbl((1.1fr, 1.6fr), [Light], [Meaning],
  [Steady white], [Loaded, waiting],
  [Breathing white], [This slot is printing],
  [Four white lights, one after another], [Connected, slots empty],
  [Breathing red], [Filament has run out],
  [Steady red], [No filament in the slot, but the hub still detects some],
  [One red flash, repeating], [Filament in the feeder but not in the hub: loading failed],
  [Two red flashes, repeating], [Loading or unloading failed],
  [Four red lights, one after another], [No connection to the printer])

=== Your first multicolour print
#ix("prime tower", "flushing", "colour mapping")
We use project 10, the sign with three colours.

+ Load dark blue, orange and white *PLA* in slots 1A, 1B and 1C.
+ Build the model: `python projects/p10_multicolor_sign.py --text WORKSHOP`.
+ In Creality Print, choose the K2 with the 0.4 mm nozzle. Sync the filament list with the CFS (button near the filament list). Now slicer colours and real slots match.
+ Import `p10_multicolor_sign.3mf`. In the object list, open the object: *base*, *border* and *text* are parts. Give each the right filament.
+ *Flushing volumes:* let the slicer calculate them. Dark → light needs much more than light → dark. Example values from Creality: white → black 275, black → white 755.
+ Keep the *prime tower* on. It brings the nozzle to the right pressure after each change.
+ Slice. In the preview, look at *Filament* and at the number of changes. This sign needs 6.
+ Send it. In the send window, check the *slot assignment* and choose *Print calibration* if you changed the material type or moved the printer.
+ Stay for the first layer and the first colour change.

#fig({
  let slot(c, t) = rect(width: 100%, height: 26pt, fill: c, radius: 3pt, stroke: 0.5pt + slate, align(center + horizon, text(size: 7.5pt, fill: white, weight: "bold", t)))
  grid(columns: (1.3fr, 18pt, 0.8fr, 18pt, 0.9fr, 18pt, 1.1fr), align: horizon,
    grid(columns: (1fr,) * 4, gutter: 3pt, slot(navy)[1A], slot(rgb("#C2410C"))[1B], slot(rgb("#64748B"))[1C], slot(rgb("#334155"))[1D]),
    arrow-right(), node(fill: pale)[*Hub and buffer* \ one tube], arrow-right(), node(fill: pale)[*Cutter* \ cuts old colour], arrow-right(),
    node(fill: pale)[*Nozzle* \ flushes, prime tower, prints])
}, [One colour change: cut, pull back, push the new filament, flush, print])

*Save filament:*
- Few colour layers. Letters on top of a plate cost 1 change; the same letters through the whole height cost one per layer.
- Print several copies at once. The number of changes stays the same.
- Order the colours from light to dark.
- Flush into infill only when the walls are thick or dark.
- Different materials in one print rarely stick to each other. PLA with PETG is used as *removable support* for this reason.

=== First layer
#ix("first layer", "adhesion")
+ Wash the plate with dish soap and warm water, and dry it. Do not touch the print area.
+ A *thin* layer of glue stick helps with PETG and ABS. With PETG it also protects the plate.
+ Good lines touch each other and are slightly flat. Gaps mean the nozzle is too high. Rough ridges mean too low.
+ Tick *Print calibration* after moving the printer, after a firmware update or for a new material type. For the same material on the next day it is not needed.

=== Settings that matter most

#tbl((1.1fr, auto, 1.6fr), [Setting], [K2 profile], [Change it when],
  [Retraction], [0.8 mm at 40 mm/s], [PETG 1.2 mm, TPU 1.5 mm in their own profiles. Dry filament before you change this],
  [First layer speed], [60 mm/s], [Small parts come loose: 30 to 40],
  [Outer wall], [200 mm/s], [Nicer surface, precise parts: 100],
  [Walls], [2], [Load on the part: 4 to 6],
  [Max. flow Hyper PLA / Generic PLA], [23 / 14 mm³/s], [Unknown PLA: use Generic, not Hyper],
  [Max. flow PETG / TPU], [12 / 2 mm³/s], [Weak layers at high speed])

=== Calibration and care
#ix("maintenance", "input shaping")
#tbl((1.4fr, 1.1fr, 1.8fr), [Work], [How often], [How],
  [Clean the wiper in the back], [daily when used daily], [Remove plastic with tweezers, nozzle cold],
  [Clean fans], [weekly], [Power off, soft brush],
  [Input shaping], [monthly and after moving], [Unload the filament first. Settings → Detecting options → Input Shaping],
  [X rails], [monthly], [Wipe, thin film of anti-rust oil],
  [Y and Z shafts], [every 3 months], [Clean and grease],
  [Cutter blade], [check after 5 rolls, after 1 with fibres], [Power off. The blade is sharp],
  [PTFE tubes], [every 2 months], [Change them when worn or tight],
  [Desiccant in the CFS], [check every 2 weeks], [Replace or dry before 3 months],
  [Carbon filter], [every 3 months at 8 h per day], [More often with ABS and ASA])

=== CFS error codes
#ix("error codes")
#tbl((auto, 1.5fr, auto, 1.5fr), [Code], [Meaning], [Code], [Meaning],
  [FS2831], [No communication with CFS], [FO2845], [Extruder blocked],
  [FR2832], [Jam while pulling back], [FB2846], [Buffer does not move],
  [FR2833], [Jam while feeding], [FB2847], [Spool tangled or resistance too high],
  [FS2834], [CFS system error], [FR2848], [Filament broken inside CFS],
  [FR2835], [Stuck between feeder and hub], [FR2849], [Not pulled back to the hub],
  [FR2836], [Stuck from hub to extruder sensor], [FR2850], [Another filament is in the hub],
  [FO2837], [Stuck from sensor to extruder gear], [FR2851], [Buffer problem while pulling back],
  [FO2838], [Stuck from hub to gear], [FH2853], [Temperature or humidity sensor],
  [FR2839], [Filament has run out], [FM2857], [Feeding motor overloaded],
  [FS2840], [Command not possible now], [FS2861, 2862], [RFID boards],
  [FS2843], [RFID tag not readable], [FR0121], [CFS filament loaded, print expects spool holder],
  [FB2844], [Tube came off], [FR0122], [The reverse of FR0121])
Creality explains each repair on its wiki. The next table is a safe order for the most frequent case, a filament that does not move:

+ Read the code. Pause. Do not pull with force.
+ Look at the spool: tangled? Does it turn freely?
+ Look at the tubes: come off? Bent sharply?
+ *Retract* on the screen, then take the spool out, cut the end fresh, and load it again.
+ Filament broken in the tube: switch the printer off, remove the tube at its connectors, push the piece out.
+ The same slot again with another spool? Then the slot is the problem, not the filament.

=== When Creality Print cannot send a job

#tbl((auto, 1.3fr, 1.6fr), [Code], [Meaning], [Try],
  [7], [macOS blocks the local network], [System settings → Privacy → Local network],
  [26], [Old temporary file], [Slice again],
  [28], [No answer in time], [Same Wi-Fi? 2.4 GHz? Printer awake?],
  [55, 56], [Connection broke], [Closer to the router, restart the printer],
  [1001, 20008], [User name with special characters], [Save the project in a folder with a simple name])

== Connect to the K2 <connect>
#ix("Moonraker", "Klipper", "Fluidd", "ports", "WebSocket")
The K2 is a small Linux computer. *Klipper* moves the motors, *Moonraker* answers questions over the network, *Fluidd* is a web page on top of Moonraker. Creality adds its own interface.

#fig({
  grid(columns: (1.15fr, 46pt, 2.3fr), align: horizon,
    stack(spacing: 9pt, node(fill: pale)[*Phone* \ Termux, k2monitor], node(fill: pale)[*Windows PC* \ Creality Print, browser], node(fill: pale)[*Cardputer ADV* \ display]),
    stack(spacing: 24pt, arrow-right(label: [4408]), arrow-right(label: [9999]), arrow-right(label: [4408])),
    rect(width: 100%, stroke: 1.4pt + amber, radius: 6pt, inset: 9pt, {
      text(size: 9pt, weight: "bold", fill: amber)[Creality K2]
      v(3pt)
      grid(columns: (1fr, 1fr), gutter: 7pt,
        node[*Port 4408* Fluidd \ passes on to Moonraker], node[*Port 9999* Creality \ CFS data],
        node[*Moonraker* 7125 \ inside the printer], node[*Creality software* \ screen, CFS],
        grid.cell(colspan: 2, node(fill: rgb("#FFF7ED"))[*Klipper* → heaters, motors, fans, sensors]))
    }))
}, [Who talks to whom. All of it stays inside your home network.])

=== The doors of the printer

#tbl((auto, 1.2fr, 0.9fr, 1.5fr, 1.3fr), [Port], [Purpose], [Login], [Risk], [Harmless test],
  [80], [Creality's web interface], [none known], [Everybody in your Wi-Fi may control the printer], [Open `http://IP`],
  [4408], [Fluidd, passes requests to Moonraker], [none by default], [Full control, including heating], [`http://IP:4408`],
  [7125], [Moonraker directly], [trusted addresses], [The same. Reported to listen only inside the printer], [`nc -zv IP 7125`],
  [4409], [Mainsail, if somebody added it], [none], [Not part of the printer as delivered], [`nc -zv IP 4409`],
  [9999], [Creality's WebSocket], [none known], [Can also receive control commands. Not documented], [`k2monitor cfs`],
  [22], [SSH, after you switch on root access], [password], [Complete control over the system], [`nc -zv IP 22`])
#danger[None of these doors has strong protection. Never forward them on your router, and do not put the printer into a guest or company network. For access from outside, use a VPN such as WireGuard or Tailscale to your home, and do not start prints when nobody is near the printer.]

=== Ten steps to the first reading

#level(1) #both
+ *Same network:* the printer uses 2.4 GHz Wi-Fi. Connect the phone to the same router, not to the guest network, and switch off mobile data and VPN for the test.
+ *Find the address* on the printer: Settings → Network. It looks like `192.168.1.50`.
+ *Reserve it* in your router ("DHCP reservation"), so it stays the same.
+ *Test the way:* `ping -c 3 192.168.1.50`
+ *Test the doors:* `python termux_apps/app03_network_checker.py 192.168.1.50`
+ *Open Fluidd* in the browser: `http://192.168.1.50:4408`. Look, but do not press anything yet.
+ *Ask by hand:*
  ```bash
  curl -s http://192.168.1.50:4408/printer/info | jq .result.state
  ```
  Good answer: `"ready"`.
+ *Save the address:* `python -m k2monitor setup 192.168.1.50`
+ *Test everything:* `python -m k2monitor probe`
+ *First reading:* `python -m k2monitor status`
Real output from the pretend printer:
#out("handbook/out/k2_probe.txt")
#out("handbook/out/k2_status.txt")

*Address unknown?* `python tools/find_printer.py` asks port 4408 of each address in your own network. It refuses public addresses.

#tbl((1.2fr, 1.8fr), [You see], [Next step],
  [`ping` answers, 4408 *refused*], [The printer is there. Restart it, check the firmware version, look on the wiki for your version],
  [No answer at all], [Compare the first three numbers of both addresses. Look for "client isolation" in the router],
  [Works at home only sometimes], [Weak Wi-Fi, or the address changed],
  [Fluidd opens but shows an error], [Klipper has stopped. Read the message on the printer's screen])

=== Questions you can ask Moonraker
#ix("Moonraker API")
All addresses begin with `http://IP:4408`. These are the documented, reading requests that `k2monitor` may send.

#tbl((1.5fr, 1.6fr), [Address], [Answer],
  [`/server/info`], [Moonraker version, components, is Klipper connected],
  [`/printer/info`], [Klipper state and version],
  [`/printer/objects/list`], [All names your firmware knows],
  [`/printer/objects/query?extruder&heater_bed`], [Current values],
  [`/server/files/list?root=gcodes`], [Stored print files],
  [`/server/files/metadata?filename=NAME`], [Layer height, time, filament of a file],
  [`/server/history/list?limit=20`], [Past prints],
  [`/server/history/totals`], [Sums],
  [`/server/job_queue/status`], [Waiting jobs],
  [`/server/temperature_store`], [Temperatures of the last minutes],
  [`/server/gcode_store?count=50`], [Last console lines],
  [`/machine/system_info`], [Computer and operating system])

Useful printer objects on the K2, according to its published configuration:

#tbl((1.5fr, 2fr), [Object], [Fields you will use],
  [`print_stats`], [`state` (standby, printing, paused, complete, cancelled, error), `filename`, `print_duration`, `filament_used`, `info`],
  [`display_status`, `virtual_sdcard`], [`progress` from 0 to 1],
  [`extruder`, `heater_bed`], [`temperature`, `target`, `power`],
  [`temperature_sensor chamber_temp`], [`temperature`],
  [`temperature_fan chamber_fan`], [`temperature`, `speed`],
  [`filament_switch_sensor filament_sensor`], [`filament_detected`],
  [`toolhead`, `gcode_move`], [Position, speed factors],
  [`exclude_object`], [Names of the parts on the plate])
Missing fields are normal. Good programs show "not available" and never invent a number.

==== Live data
Moonraker also has a WebSocket at `ws://IP:4408/websocket`. You subscribe once and get only changes:
```json
{"jsonrpc": "2.0", "method": "printer.objects.subscribe",
 "params": {"objects": {"extruder": ["temperature", "target"], "print_stats": null}}, "id": 1}
```
`python tools/api_explorer.py follow extruder heater_bed` does this for you.

==== Requests that change things
Addresses such as `/printer/gcode/script`, `/printer/print/start`, `/printer/print/cancel` and `DELETE /server/files/...` *move, heat, print or delete*. The programs of this book do not contain them. Uploading is separate, see the next chapter.

=== Creality's own channel
#ix("port 9999")
The CFS does not appear in Moonraker's standard data. The community found it on port 9999, which Creality Print itself uses. After connecting, the printer sends its complete state. You can also ask:
```json
{"method": "get", "params": {"boxsInfo": 1}}
```
#untested[Creality has not published this protocol. The notes by DaviBe92 were checked on a K2 Plus with version 1.1.3.13 only. The same channel accepts `"method": "set"`, which controls the printer. This project never sends it.]
#out("handbook/out/k2_cfs.txt")

== Your own printer monitor <monitor>
#ix("k2monitor", "dashboard", "notifications", "simulator")
`k2monitor` is a complete package that only reads. Practise with the pretend printer first. You need no K2 for it.

#cmd(both, ```bash
python -m k2monitor mock
```, [Starts a simulated K2 with a CFS on this device. Leave it open. It prints the settings for the second window.],
  see: [In the second window, after setting the printed variables, `python -m k2monitor status` shows a running print.],
  fail: [Port in use: close the older simulator.])
Switch back to the real printer by opening a new window without these variables.

=== All commands

#tbl((1.5fr, 1.8fr, auto), [After "python -m k2monitor"], [Does], [Contacts printer],
  [`setup IP`], [Saves the address in `~/.k2monitor/config.json`], [no],
  [`probe`], [Which doors are open], [yes],
  [`info`, `objects`], [Versions, all available data], [yes],
  [`status`, `status --json`], [One reading], [yes],
  [`cfs`], [The filament slots], [yes],
  [`watch`, `watch --minutes 60`], [Follows, stores, notifies], [yes],
  [`files`, `file NAME`, `queue`], [Stored jobs and their details], [yes],
  [`history`], [Past prints, copied to your database], [yes],
  [`report --days 30 --price 20`], [Time, material, costs, success], [no],
  [`health --hours 24`], [How steady were the temperatures], [no],
  [`diagnose`], [One text file for a support question. Read it before you share it], [yes],
  [`spool add`, `use`, `weigh`], [Filament stock], [no],
  [`cost --grams 47.7 --hours 1.28`], [What a print costs], [no],
  [`export job jobs.csv`], [A table for Excel], [no],
  [`dashboard`], [Web page], [yes],
  [`upload FILE`], [*Stores* a file, after you type SEND], [*yes, writes*],
  [`mock`], [Pretend printer], [no])

#out("handbook/out/k2_watch.txt")
#out("handbook/out/k2_history.txt")
#out("handbook/out/k2_report.txt")

=== Why it cannot start a print

Security here is not a promise in the text but a short list in the code. The client refuses every address that is not on it:
#src("k2monitor/moonraker.py")
Creality's channel is handled in the same way:
#src("k2monitor/creality_ws.py")

=== From raw data to a status
#src("k2monitor/status.py")

=== Notifications

`watch` tells you when a print finishes, stops, has an error or loses the connection. In Termux it uses Android notifications (install the *Termux:API* app and `pkg install termux-api`). On Windows it prints a line and rings the terminal's bell. A single failed reading is not an alarm; after errors, the program waits longer before it asks again.
#src("k2monitor/notify.py")

=== The dashboard

#grid(columns: (1fr, 2.4in), gutter: 16pt, [
  #cmd(both, ```bash
python -m k2monitor dashboard
```, [Opens a page on `http://127.0.0.1:8080` with state, temperatures, a curve and the CFS slots.],
  see: [The picture on the right, with live values.])
  With `--lan`, other devices at home can open it under your phone's address. Everybody in your Wi-Fi can then see it, but it has no buttons, so nobody can control anything through it.

  *Never* forward this port on your router. From outside, use a VPN.
], fig(image("../img/dashboard.png", width: 100%), [Dashboard with the pretend printer]))
#src("k2monitor/dashboard.py")

=== Memory: the database
#src("k2monitor/store.py")
#out("handbook/out/k2_spool.txt")
A spool starts with its real weight. Each print reduces it by an *estimate*. When you put the spool on a scale and enter `spool weigh`, the measured value replaces all estimates.

=== Uploading, a separate decision
#ix("upload")
`upload` shows printer, file and size and stores the file only after you type `SEND`. It never starts the print, and it refuses to replace an existing file. You start the print at the printer, where you can see the plate.
#src("k2monitor/upload.py")
#warn[Send only G-code that was sliced for *K2 standard* with your nozzle size. Creality's own sending also transfers the assignment of CFS slots. A plain upload does not, so use Creality Print for multicolour jobs.]

=== The pretend printer
#ix("virtual printer")
The simulator speaks HTTP and WebSocket like the K2 and lets a print run through in a few minutes. It also refuses everything that is not a reading request, so a test fails if a program tries to send a command.
#src("k2monitor/mock.py")

== SSH, configuration and firmware <ssh>
#ix("SSH", "root access", "firmware")
SSH opens a Linux terminal *inside* the printer. You do not need it for any project in this book. It is useful for reading logs. It is also the easiest way to break the printer.

=== Four steps, each with more risk

#tbl((auto, 1.1fr, 1.4fr, 1.4fr), [], [What], [Examples], [Risk],
  level(1), [Watching without SSH], [Fluidd, `k2monitor`], [Practically none],
  level(1), [Looking with SSH], [`ls`, `cat`, `df -h`, copying logs], [Small. A wrong command can already do harm, because you are root],
  level(4), [Changing configuration], [Edit `printer.cfg`, install Mainsail], [Wrong movement, wrong heating, updates may fail],
  level(5), [Changing firmware], [Own Klipper, unofficial images], [Printer does not start, safety functions gone, no warranty help])

=== Switch on and look around

+ On the screen: Settings → *Root account information*. Read the warning. After about 30 seconds the user name and password appear. A factory reset switches it off again.
+ Connect: `ssh root@192.168.1.50`. Compare the fingerprint on the first connection.
+ Only look:
```bash
cat /etc/os-release                       # which Linux
df -h                                     # free storage
free -m                                   # memory
ls -l /mnt/UDISK/printer_data/config/     # configuration files
tail -n 50 /mnt/UDISK/printer_data/logs/klippy.log
```
#enum(start: 4)[Copy the configuration to your PC. This changes nothing on the printer:]
```bash
mkdir -p k2-backup
scp -O -r root@192.168.1.50:/mnt/UDISK/printer_data/config k2-backup/
sha256sum k2-backup/config/*.cfg > k2-backup/SHA256SUMS
```
`-O` uses the older copy method, which small systems often need.
#untested[The paths come from community documentation of the K2 family. Look with `ls` before you copy.]

*Before every change at level 4* you need all of these: a copy on another device, a written way back that you have tested, the exact firmware version, a cold printer, and time to stay beside it. Never change temperature limits, `verify_heater`, end stops or fans.

=== Understand the firmware without changing it
#ix("reverse engineering")
The interesting questions can be answered from outside, with permission that you already have: it is your printer, and these are its normal answers.

#flow([*Find* \ find_printer], [*Doors* \ probe], [*List* \ api_explorer list], [*Values* \ show, follow], [*Save* \ versions --save], [*Compare* \ after update])

#tbl((1.5fr, 1.7fr, 0.9fr), [Project], [Run], [Needs SSH?],
  [1. Find the printer], [`python tools/find_printer.py`], [no],
  [2. API explorer], [`python tools/api_explorer.py list`], [no],
  [3. Telemetry recorder], [`python -m k2monitor watch`, then `export reading data.csv`], [no],
  [4. Status dashboard], [`python -m k2monitor dashboard`], [no],
  [5. CFS viewer], [`python -m k2monitor cfs`], [no],
  [6. Network services], [`nmap -sV -Pn -p 22,80,4408,4409,7125,9999 IP`], [no],
  [7. Compare firmware versions], [`api_explorer.py versions --save before.json`, update, `--compare before.json`], [no],
  [8. Diagnosis], [`python -m k2monitor diagnose --output report.txt`], [no])
#src("tools/api_explorer.py")

*Going deeper, still read-only.* Creality has published source code: `K2_Series_Klipper`, last version there V1.1.3.13 of October 2025. It is Klipper with Creality's changes, so you can see what they added:
```bash
git clone --depth 1 https://github.com/CrealityOfficial/K2_Series_Klipper creality-klipper
git clone --depth 1 https://github.com/Klipper3d/klipper klipper-upstream
diff -rq klipper-upstream/klippy creality-klipper/klippy | less
rg -n "box|cfs|filament_rack" creality-klipper -g "*.py" | less
```
Some parts are delivered only as compiled files. Their inner working is not documented. In many countries you may study a program you own to make things work together, but not publish its code. Rules differ, see chapter 23.

*Do not go on with:* firmware files from another model, "unlocked" images from chats and file hosts, and scripts that ask for root access but do not explain each step.

== Develop for the CFS <cfsdev>
#ix("CFS development", "Spoolman", "RFID")
=== What is known, and how well

#tbl((1.3fr, auto, 1.6fr), [Information], [Certainty], [Source],
  [Slots, material, colour on the printer's screen], [Documented], [Creality Wiki],
  [Lights and error codes], [Documented], [Creality Wiki],
  [`boxsInfo` on port 9999: slot, type, colour, percent, humidity], [Found by experiment], [Community notes, K2 Plus only],
  [Percent left], [Limited], [Real only for RFID spools. Others always report 100],
  [Humidity to exact percent], [Unproven], [No comparison with a reference instrument found],
  [Writing your own RFID tags], [Experimental], [Several community projects. Not needed for this book],
  [Loading or changing by own commands], [Not used here], [Would move and heat the printer])

=== The inventory

#flow([*Weigh* \ new spool], [*spool add* \ with slot], [*cfs* \ compare colour, type], [*Print* \ history], [*spool use* \ estimate], [*spool weigh* \ correct])

```bash
python -m k2monitor spool add Creality PLA blue --net 1000 --price 19.90 --slot 1A
python -m k2monitor cfs                         # what does the printer think is in 1A?
python -m k2monitor spool use 1 47.7 --note "phone stand"
python -m k2monitor spool weigh 1 940
python -m k2monitor export spool spools.csv
```
*Net weight* is only filament. Weigh an empty spool of each brand once, and write its weight on the shelf.

=== Projects to build next

#tbl((auto, 1.4fr, 1.4fr, auto), [], [Project], [How to begin], [State],
  [1], [Warn when a print needs more than the spool has], [Compare `file NAME` with `spool`], [Ready],
  [2], [Suggest slots for a multicolour job], [Colours from `tools/inspect_3mf.py`, nearest colour in `cfs`], [Ready],
  [3], [Humidity over weeks], [Store `humidity` in the table `reading`], [Test on K2],
  [4], [Spoolman connection], [Run Spoolman on a PC, use its documented API], [Ready],
  [5], [Labels with QR codes for spools], [Project 25 with `--data "spool 7"`], [Ready],
  [6], [Weigh automatically], [Scale from chapter 22], [Hardware],
  [7], [Dryer reminder], [Warn above a humidity you choose], [Test on K2])

*Test like this:* write down what the screen shows for each slot, run `cfs`, compare. Change one thing (colour, spool, empty slot) and repeat. Only when all fields match on *your* firmware, build on them. Save the raw answer with the date, so you can compare after an update.
