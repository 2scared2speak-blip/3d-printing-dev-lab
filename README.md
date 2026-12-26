# 3D Printing Development Lab

From an Android terminal to the Creality K2 with CFS: a handbook, 25 printable projects made with Python, a read-only printer monitor and small ESP32 devices.

![Some of the printable projects](docs/projects.png)

**Start with the book:** [handbook/3d-printing-development-lab.pdf](handbook/3d-printing-development-lab.pdf) · [one-page cheat sheet](handbook/command-cheat-sheet.pdf)

## Install

**Android** (Termux from F-Droid or GitHub):

```bash
pkg install git gh && gh auth login && gh auth setup-git
git clone https://github.com/2scared2speak-blip/3d-printing-dev-lab.git
cd 3d-printing-dev-lab
bash scripts/termux-setup.sh
```

**Windows** (PowerShell, with Git and Python 3.13):

```powershell
git clone https://github.com/2scared2speak-blip/3d-printing-dev-lab.git
cd 3d-printing-dev-lab
powershell -ExecutionPolicy Bypass -File scripts\windows-setup.ps1
```

## Try it

```bash
python projects/p02_nameplate.py --text HELLO     # model in models/
python scripts/validate_models.py                 # check all models
python webcad/app.py                              # design a tray in the browser
python -m k2monitor mock                          # pretend printer, for practice
python -m k2monitor setup 192.168.1.50            # your real K2
python -m k2monitor status
```

## What is where

| Folder | Contents |
|---|---|
| `handbook/` | The book as PDF, its Typst sources and captured program output |
| `course/`, `termux_apps/` | 18 Python lessons and 10 small apps |
| `lab3d/`, `projects/`, `models/` | Modelling library, 25 projects, ready STL and 3MF files |
| `capstone/`, `template/` | Files for the final project, and a template for your own repositories |
| `k2monitor/` | Monitor, dashboard, filament stock, simulator |
| `tools/` | API explorer, G-code and 3MF reports, plugins |
| `webcad/`, `rebuild/`, `experiments/` | Browser CAD, small versions of known programs, experimental geometry |
| `cardputer/` | Programs for the Cardputer ADV and an ESP32 bench station |
| `directory/` | 147 checked repositories and 26 websites (CSV, Excel) |
| `prompts/`, `docs/` | Prompts for AI assistants, settings |

## Safety

The monitor only reads. The single exception is `upload`: it stores a file after you type `SEND`, and never starts a print. Nothing here heats, moves, deletes or changes firmware. Never make the printer's ports reachable from the internet.

## What was tested

Tests, all 25 models and both firmware builds run on every push. The Python parts also ran in Termux's official container (x86_64, not on a phone). **No Creality K2, CFS or Cardputer was available:** printer functions were tested against the simulator only, and print times are slicer estimates.

## Work on it

```bash
pip install -r requirements-dev.txt
ruff check . && python -m pytest
python handbook/build.py && python handbook/guides.py
```

Licence: [MIT](LICENSE). Not affiliated with Creality.
