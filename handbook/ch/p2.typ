#import "../lib.typ": *
#part("Program", [Python from the first line to web apps, ten useful programs, version control, and AI assistants that write code while you stay in charge.])

== Python course
#ix("Python course")
Eighteen short lessons. Each is a complete file in the folder `course/`. Type the program yourself if you are new: your fingers learn too. Run it, compare the output, then do the exercise by changing the file.

#cmd(both, ```bash
cd 3d-printing-dev-lab
python course/01_hello.py
```, [Runs lesson 1. On the phone, edit files with `nano course/01_hello.py`: Ctrl+O saves, Ctrl+X closes.],
  see: [Two lines of text, exactly as printed in the lesson.],
  fail: [`can't open file`: you are in another folder, check with `pwd`. `IndentationError`: Python uses the spaces at the start of a line, so line them up again.])

#let lesson(file, concept, why, exercise, use, args: "") = {
  src("course/" + file + ".py")
  out("course/output/" + file + ".txt")
  block(breakable: false, { set text(size: 9.3pt)
    grid(columns: (74pt, 1fr), row-gutter: 6pt,
    text(weight: "bold", fill: navy)[The idea], concept,
    text(weight: "bold", fill: navy)[Why it matters], why,
    text(weight: "bold", fill: green)[Exercise], exercise,
    text(weight: "bold", fill: amber)[In real life], use) })
}

=== Beginner

==== Lesson 1: Print text
#lesson("01_hello", [`print()` shows a value on the screen. Text stands in quotes, calculations do not.], [Printing values is how you see what a program is doing, today and in ten years.], [Print the number of layers for a 35 mm tall part with 0.28 mm layers.], [Quick calculations without searching for a calculator app.])
==== Lesson 2: Variables and types
#lesson("02_variables", [A name on the left of `=` keeps the value on the right. An f-string `f"..."` puts values into text, and `:.1f` means one decimal.], [Change a size in one place, and the whole program follows. This is the core of parametric design.], [Add a variable `width` and print the base area of the part.], [Every project script starts with its measurements as variables.])
==== Lesson 3: Numbers and input
#ix("command-line arguments")
#lesson("03_numbers_and_input", [`sys.argv` holds the words typed after the file name. They are text, so `float()` turns them into numbers.], [A program that accepts sizes is a tool. One that does not is a one-off.], [Accept a fourth value: the density. Try `python course/03_numbers_and_input.py 40 30 12 1.27` for PETG.], [Estimating weight before you slice.])
==== Lesson 4: Decisions
#lesson("04_decisions", [`if`, `elif` and `else` pick one branch. The indented lines belong to the branch.], [Programs must refuse impossible sizes before they cost you filament.], [Add a warning for parts smaller than 5 mm.], [The mesh checker of this project is a list of such decisions.])
==== Lesson 5: Loops
#lesson("05_loops", [`for` repeats for each item. `while` repeats as long as a condition is true. `range(5)` counts 0 to 4.], [Holes in a row, layers, slots, printers: repetition is everywhere.], [Make the tower start at 260 °C with eight steps of 5 °C for PETG.], [Planning a temperature tower.])
==== Lesson 6: Lists and dictionaries
#lesson("06_lists_and_dicts", [A list `[...]` keeps things in order. A dictionary `{...}` finds a value by its name.], [Printer data arrives as dictionaries inside lists. This lesson is the key to chapter 16.], [Print the slots that contain PLA, sorted by weight.], [The CFS slot table.])
==== Lesson 7: Functions
#lesson("07_functions", [`def` gives a piece of work a name. `return` hands back the result. `material="PLA"` sets a default.], [You test a function once and trust it afterwards.], [Write `meters_left(grams)`, which calculates backwards.], [This function lives in the filament inventory.])
==== Lesson 8: Errors
#ix("exceptions")
#lesson("08_errors", [Code in `try` may fail. `except` catches one kind of failure. `raise` reports your own.], [Networks fail, people mistype, files disappear. Good programs say so in plain words.], [Limit the size to 260 mm with a second `raise`.], [Every printer request in chapter 16 is wrapped like this.])
==== Lesson 9: Files and JSON
#lesson("09_files_and_json", [`Path` handles files on every system. JSON is text that stores lists and dictionaries.], [Settings and results should survive the end of the program.], [Save three settings files, one per material, in a loop.], [Printer address, project settings, reports.])
==== Lesson 10: Modules and arguments
#lesson("10_modules_and_main", [`argparse` creates options with help and checks. The last block runs only when you start the file itself.], [Other files can now `import hole_positions` and reuse it.], [Refuse fewer than one hole with `parser.error("...")`.], [All 25 projects work like this. Try `--help` on any of them.])

=== Intermediate

==== Lesson 11: Classes
#lesson("11_classes", [A class describes a kind of object: its data and its functions. `@dataclass` writes the boring part for you.], [Rules stay with the data: this spool can never go below zero.], [Add a method `percent()` that returns how full the spool is.], [Spools, printers, jobs.])
==== Lesson 12: NumPy
#ix("NumPy")
#lesson("12_numpy_shapes", [An array holds many numbers. One operation works on all of them.], [A mesh has thousands of points. Loops would be slow.], [Make a polygon with 60 corners and compare its area with that of a circle.], [Outlines for boxes, gears and threads.])
==== Lesson 13: An STL by hand
#ix("trimesh", "watertight")
#lesson("13_make_an_stl", [A mesh is a list of corners and a list of triangles that use them.], [After this lesson no STL is a mystery. Watertight means: every edge belongs to exactly two triangles.], [Delete one triangle and look at `is_watertight`.], [Understanding slicer warnings.])
==== Lesson 14: SQLite
#ix("SQLite")
#lesson("14_sqlite", [A database keeps tables. SQL asks questions about them. `?` keeps data apart from commands.], [Lists in text files break when you need to change or combine them.], [Add a column with the date of the print.], [Filament inventory and print history.])
==== Lesson 15: HTTP and APIs
#ix("HTTP", "API")
#lesson("15_http_and_apis", [A program asks an address and gets JSON back. `timeout` stops it from waiting forever.], [The K2's Moonraker works exactly like this.], [Add the bed temperature to the pretend answer and print it.], [Your first printer client.])
==== Lesson 16: Tests
#ix("pytest", "tests")
#lesson("16_testing", [`assert` says what must be true. pytest finds every function that starts with `test_`.], [You can change old code without fear.], [Add a test for a 5 mm screw, then break the function on purpose and watch the test fail.], [GitHub runs the tests of this project after every push.])

=== Advanced

==== Lesson 17: Several things at once
#ix("asyncio")
#lesson("17_async_polling", [`await` lets other work continue while this task waits. `asyncio.timeout` gives up in time.], [One slow device must not block all others.], [Watch five printers with different delays, and print which one answered first.], [Monitoring, live dashboards.])
==== Lesson 18: A web app
#ix("Flask")
#lesson("18_web_app", [A function answers a web address. The part after `?` carries values.], [A phone browser is the easiest screen you own.], [Add a second value: the price per kilogram.], [Dashboard and tray designer in chapters 13 and 16.])

=== Where to go from here

#tbl((1fr, 1.7fr), [Next topic], [Read this file of the project],
  [Reading other people's formats], [`tools/gcode_report.py`, `tools/inspect_3mf.py`],
  [Building a package with a command line], [`k2monitor/__main__.py`],
  [Threads and web pages], [`k2monitor/dashboard.py`],
  [Plugins and events], [`tools/mini_events.py`],
  [Geometry algorithms], [`rebuild/mini_slicer.py`, `experiments/gyroid.py`])

== Ten apps for Termux
#ix("apps")
Ten complete programs, from simple to useful every day. They need only Python, except app 8. All of them run on Windows too, and `tests/test_apps.py` checks them.

#let app(n, file, title, purpose, commands, output, wrong, next) = {
  [=== App #n: #title]
  purpose
  code-box(title: "Run it", commands)
  if output != none { result(output) }
  grid(columns: (1fr, 1fr), gutter: 14pt,
    [#text(weight: "bold", fill: red)[When it does not work] \ #wrong], [#text(weight: "bold", fill: amber)[Make it better] \ #next])
  src("termux_apps/" + file + ".py")
}

#app(1, "app01_calculator", "Workshop calculator", [Calculates safely, converts inches, and weighs filament. Python's `eval()` would run any code someone types. This program reads the expression as a tree and accepts only numbers and known functions.],
  ```bash
python termux_apps/app01_calculator.py "2 * pi * 12.5"
python termux_apps/app01_calculator.py grams 16 PETG
python termux_apps/app01_calculator.py
```, ```
78.5398
48.88 g of PETG
Type a calculation, or q to leave.
>
```, [`only numbers, + - * / ...`: a name is unknown. In the shell, put the expression in quotes, or `*` turns into file names.], [Add `inch 25.4` for the other direction.])
#app(2, "app02_file_organizer", "File organizer", [Sorts a download folder. It never overwrites, shows the plan first, and can undo.],
  ```bash
python termux_apps/app02_file_organizer.py ~/storage/downloads
python termux_apps/app02_file_organizer.py ~/storage/downloads --apply
python termux_apps/app02_file_organizer.py ~/storage/downloads --undo ~/storage/downloads/undo-20261225-153000.json
```, ```
bracket.stl  ->  models/bracket.stl
photo.jpg  ->  images/photo.jpg
2 files would move. Add --apply to do it.
```, [`Permission denied`: run `termux-setup-storage` first.], [Read your own rules from a JSON file.])
#app(3, "app03_network_checker", "Network checker", [Tells apart the three usual problems: wrong address, wrong network, service switched off.],
  ```bash python termux_apps/app03_network_checker.py 192.168.1.50```, ```
This device: 192.168.1.34
192.168.1.50:80    open  6 ms
192.168.1.50:4408  open  5 ms
192.168.1.50:9999  refused (device is there, service is not)  4 ms
```, [All ports without answer: compare the first three numbers of both addresses. They must match in most home networks.], [Repeat every minute and note the gaps.])
#app(4, "app04_json_viewer", "JSON viewer", [Shows large JSON as a short tree, so that you find the value you need.],
  ```bash
curl -s http://192.168.1.50:4408/server/info | python termux_apps/app04_json_viewer.py -
python termux_apps/app04_json_viewer.py data.json --path result.status --depth 2
```, ```
result  (6 keys)
  klippy_connected = true
  klippy_state = "ready"
  components  (3 items)
    0 = "file_manager"
```, [`Not valid JSON`: the address answered with a web page. Check the port.], [Search for a key at any depth.])
#app(5, "app05_print_log", "Print journal", [Notes what you printed and how it went. After ten prints you know which material causes trouble.],
  ```bash
python termux_apps/app05_print_log.py add "phone stand" PLA 47.7 --note "0.2 mm, great"
python termux_apps/app05_print_log.py list
python termux_apps/app05_print_log.py stats
```, ```
Saved.
   1 2026-12-25 ok   PLA    47.7 g  phone stand  0.2 mm, great
PLA      1 prints     47.7 g   100 % succeeded
```, [`unable to open database file`: the folder in `PRINT_LOG` does not exist.], [Add a photo path for each print.])
#app(6, "app06_local_dashboard", "Device dashboard", [A small web page about this phone, made with Python alone. Only this phone can open it.],
  ```bash python termux_apps/app06_local_dashboard.py --folder models```, ```
Open http://127.0.0.1:8000   Ctrl+C stops it
```, [`Address already in use`: another program uses the port. Add `--port 8001`.], [Add download links for the listed files.])
#app(7, "app07_repo_manager", "GitHub project manager", [One line per project: what is unsaved, what must be pushed or pulled. It never changes anything.],
  ```bash
python termux_apps/app07_repo_manager.py ~/projects --fetch
```, ```
3d-printing-dev-lab       main        0 changed  up to date            2 hours ago: Add gears
drawer-bins               main        3 changed  commit your changes   5 days ago: Wider walls
```, [`no remote branch yet`: push once with `git push -u origin main`.], [List open issues with `gh issue list`.])
#app(8, "app08_stl_generator", "STL generator", [Asks three questions and saves a tray. The smallest complete CAD program.],
  ```bash
python termux_apps/app08_stl_generator.py 60 40 25
termux-open tray_60x40x25.stl
```, ```
tray: 60.0 x 40.0 x 25.0 mm, 10.86 cm3, 316 triangles, 1 piece(s), OK
Saved /data/data/com.termux/files/home/3d-printing-dev-lab/tray_60x40x25.stl
```, [`No boolean engine found`: `pkg install openscad`.], [Ask for the number of compartments.])
#app(9, "app09_k2_monitor", "K2 monitor in one file", [Reads temperatures and progress. It sends only questions, never commands.],
  ```bash python termux_apps/app09_k2_monitor.py 192.168.1.50```, ```
K2  15:42:10  printing
p10_multicolor_sign.gcode
[#########           ] 47%
Nozzle    219.8 C  target 220
Bed        50.1 C  target 50
Chamber    32.3 C
```, [`No reading`: check with app 3. The program waits longer after each failure and continues by itself.], [Go on with `k2monitor` in chapter 16.])
#app(10, "app10_assistant", "Personal assistant", [Runs only tasks that you wrote into `tasks.json` before. It shows the command, asks, and keeps a log. There is no way to pass free text to the shell.],
  ```bash
python termux_apps/app10_assistant.py list
python termux_apps/app10_assistant.py run backup
```, ```
Will run: git bundle create backup.bundle --all
Type yes to go ahead: yes
Finished
```, [`program not installed`: the task uses a program that is missing.], [Start harmless tasks at fixed times with `termux-job-scheduler`.])
The approved tasks:
#src("termux_apps/tasks.json", lang: "json")

== Git and GitHub
#ix("Git", "GitHub", "commit", "branch")
Git remembers every version of your files. GitHub keeps a copy online, runs tests and shares your work. Together they answer the question "which version of the bracket was the good one?"

#flow([*Edit* \ change files], [*git add* \ choose], [*git commit* \ save a version], [*git push* \ copy to GitHub], [*Actions* \ test and build], [*Release* \ share STLs])

=== Set up once

#cmd(both, ```bash
git config --global user.name "Your Name"
git config --global user.email "ID+name@users.noreply.github.com"
git config --global init.defaultBranch main
gh auth login
```, [Sets the name in your commits and logs in to GitHub. GitHub shows your private noreply address under Settings → Emails.],
  see: [`Logged in as ...`],
  fail: [No browser opens on the phone: choose "Login with a web browser", copy the code, open `github.com/login/device`.])

=== Every day

#tbl((1.2fr, 1.2fr, 1.3fr), [Command], [Does], [Typical problem],
  [`git status`], [Shows what changed. Harmless, use it often], [`not a git repository`: wrong folder],
  [`git diff`], [Shows each changed line], [Leave the view with `q`],
  [`git add projects/p03_keychain.py`], [Selects a file for the next version], [Selected too much: `git restore --staged FILE`],
  [`git commit -m "Make key hole larger"`], [Saves a version with a message], [`Please tell me who you are`: see set up],
  [`git push`], [Copies new versions to GitHub], [`rejected`: first `git pull --rebase`],
  [`git pull`], [Gets versions from GitHub], [Conflict: open the file, choose the right lines, `git add`, `git commit`],
  [`git log --oneline -10`], [The last ten versions], [-],
  [`git switch -c wider-lid`], [Starts a branch for an experiment], [Go back with `git switch main`],
  [`git merge wider-lid`], [Takes the experiment into `main`], [-],
  [`git restore FILE`], [Throws away changes to a file], [*Cannot be undone*],
  [`git revert ID`], [Undoes a version with a new version], [Safe also after a push],
  [`git tag v1.0 && git push --tags`], [Marks a release], [This starts the release workflow])

=== Start a project from the template

The folder `template/` is a ready project: README, licence help, tests and a workflow that builds the STLs.
#code-box(title: "template/", ```
README.md               what it is, sizes, settings, photo
LICENSE-CHOICES.md      pick a licence, then delete this file
requirements.txt        Python packages
models/                 hand-made sources (STEP, scad)
scripts/build.py        makes the STL files
exports/                generated, not stored in Git
documentation/          photos, assembly
tests/test_models.py    size and mesh tests
examples/               settings and variants
.github/workflows/      tests and releases
```)
#cmd(both, ```bash
cp -r template ../my-first-part && cd ../my-first-part
git init && git add . && git commit -m "Start from template"
gh repo create my-first-part --private --source . --push
```, [Creates a new private repository from the template. In PowerShell use `Copy-Item -Recurse template ..\my-first-part`.],
  see: [`Created repository ...` and `branch 'main' set up to track 'origin/main'`.],
  fail: [`Name already exists on this account`: choose another name.])
Change `--private` to `--public` when you want to share. Before that, choose a licence and read chapter 23.

=== GitHub Actions
#ix("GitHub Actions", "releases", "artifacts")
A workflow is a file that tells GitHub what to run after a push. This one tests the scripts, builds the STLs, and attaches them to a release when you push a tag like `v1.0`.
#src("template/.github/workflows/models.yml", lang: "yaml")

- `permissions: contents: read` gives the job as few rights as possible. Only the release job may write.
- `@v7` picks the current main version of an action. The versions here were current in December 2026: checkout 7, setup-python 7, upload-artifact 7, download-artifact 8, action-gh-release 3.
- For stricter projects, use the full commit ID of an action instead of `@v7`. Then nobody can change it behind your back.
- *Artifacts* belong to one run and expire. *Releases* stay and have a public address.

The tests it runs:
#src("template/tests/test_models.py")
#cmd(both, ```bash
gh run list --limit 5
gh run watch
gh run view --log-failed
```, [Shows the last runs, follows the current one, and prints the log of a failed step.], see: [A green check mark for each job.],
  fail: [Works on your computer but not on GitHub: a file is missing in Git, or a package is missing in `requirements.txt`.])

=== Features that people overlook

#tbl((1fr, 2fr), [Feature], [Use],
  [STL viewer], [GitHub shows STL files as a turning 3D model, also in a comparison of two versions],
  [Template repository], [Settings → Template repository. Then "Use this template" starts each new design],
  [`git bisect`], [Finds the version that broke something, in a few steps],
  [Issues with check lists], [`- [ ] test print` becomes a box to tick],
  [Code search], [`language:Python "import trimesh" path:gear` finds examples in all public projects],
  [Dependabot], [Tells you about outdated or unsafe packages],
  [`git worktree add ../test main`], [A second folder of the same project for risky tests])

== AI assistants in the terminal
#ix("AI assistants", "Codex CLI", "Claude Code", "OpenCode", "Gemini CLI", "Aider", "Ollama", "llama.cpp", "Copilot CLI", "Continue")
A coding assistant reads your files, suggests changes, runs tests and explains errors. It is a fast helper, not a responsible engineer. You decide what stays.

=== Which one runs where

Tested on 25 December 2026 in the Termux container. For `npm` programs, the package was installed and its version command started.

#tbl((auto, 1.4fr, auto, auto, auto), [Tool], [In Termux itself], [PRoot], [Windows], [Code open?],
  [Codex CLI (OpenAI)], [*Works:* `pkg install codex` (0.180.0). The npm version has no Android build.], [yes \*], [yes], [yes],
  [OpenCode], [*Works:* `pkg install opencode` (2.6.7). The npm version refuses.], [yes \*], [yes], [yes],
  [Claude Code (Anthropic)], [Does not start: no Android build (2.1.358)], [yes \*], [yes], [no],
  [Gemini CLI (Google)], [Installs, then stopped in our container with "You need to install Termux". On a real phone the result may differ.], [yes \*], [yes], [yes],
  [Copilot CLI (GitHub)], [Does not start: no Android build], [yes \*], [yes], [no],
  [Continue (`cn`)], [Version command works (1.5.47)], [yes \*], [yes], [yes],
  [Aider], [Install fails, needs Python older than 3.13], [with older Python], [yes], [yes],
  [Ollama], [*Works:* `pkg install ollama` (0.40.26)], [yes \*], [yes], [yes],
  [llama.cpp], [*Works:* `pkg install llama-cpp`], [yes \*], [yes], [yes])
\* A Linux ARM64 or processor-independent version is published. Not tried on a phone for this book.

=== The important questions

#tbl((auto, 1fr, 1fr, 1.1fr), [Tool], [Model and login], [Cost], [Good to know],
  [Codex CLI], [OpenAI account or API key], [Plan or per use], [Own sandbox on Linux, macOS and Windows. Check what applies in Termux],
  [Claude Code], [Claude account or API key], [Plan or per use], [Permission questions, plan mode, works well through SSH],
  [Gemini CLI], [Google account or API key], [Free amount and paid], [Read the data rules of the free amount],
  [Copilot CLI], [GitHub login], [Copilot plan], [Knows issues and pull requests],
  [OpenCode], [Many providers, also local], [Tool is free, model may cost], [You can change the model at any time],
  [Continue], [Many providers, also local], [Tool is free, model may cost], [Strong inside VS Code],
  [Aider], [Many providers, also local], [Tool is free, model may cost], [Makes one Git commit per change. Few updates in 2026],
  [Ollama, llama.cpp], [Open models on your device], [Free, needs memory], [Nothing leaves your device])
Prices and limits change often, so look at the maker's page before you pay. With online models, the files the assistant reads are sent to the provider.

=== Your first session

This walk-through uses OpenCode in Termux. Codex works the same way with `codex`.

+ *Create a project.* Never start an assistant in your home folder. It would see everything.
  ```bash
  pkg install opencode
  mkdir ~/spacer && cd ~/spacer && git init
  ```
+ *Save a clean version*, so that every change of the assistant is visible.
  ```bash
  echo "# Spacer generator" > README.md
  git add . && git commit -m "Start"
  ```
+ *Start it.* Run `opencode` and log in as it explains.
+ *Describe one small feature* with sizes and limits:
  #code-box(```
Write spacer.py. It makes a round spacer as STL with trimesh.
Options: --outer 12, --inner 5.3, --height 8 (mm).
Refuse walls thinner than 0.8 mm. Print size and volume.
Add tests in test_spacer.py: watertight, correct size, error for thin walls.
Do not install anything. Tell me which packages are missing.
```)
+ *Read the plan and the changes.* Ask about each line you do not understand.
+ *Run the tests yourself:* `python -m pytest`.
+ *Failing test?* Paste the message and ask for the cause before the fix.
+ *Look at everything once more:* `git diff`.
+ *Save it:* `git add spacer.py test_spacer.py && git commit -m "Add spacer generator"`.
+ *Push:* `gh repo create spacer --private --source . --push`.

=== Safe use
#ix("API keys", "secrets")
#tbl((1fr, 1.6fr), [Rule], [How],
  [Keys never go into files of the project], [`read -rs OPENAI_API_KEY && export OPENAI_API_KEY` asks without showing the key. It is gone when you close the session. Prefer the tool's own login.],
  [Check for leaked keys], [`git diff --staged` before each commit. A key that was pushed is lost: delete it at the provider first, then clean up.],
  [Approve commands one by one], [Refuse `rm -r`, `curl ... | bash`, `git push --force`, and anything you cannot explain],
  [Do not let text give orders], [READMEs and web pages can contain hidden instructions for AI tools. Watch for steps you did not ask for.],
  [No direct line to the printer], [Give an assistant the simulator or the read-only monitor. Heating, moving and printing stay with you.],
  [Limit the folder], [One project, clean Git state, or a container on the PC])

=== Several assistants at once

Let each one work in its own copy, so they cannot overwrite each other:
```bash
git worktree add ../lab-tests -b add-tests       # assistant A writes tests
git worktree add ../lab-docs  -b better-docs     # assistant B improves the documentation
```
Good division: one writes, a second one *only reviews* the difference. Merge one branch at a time and run all tests after each merge. More than two or three at once cost more attention than they save.

=== A model on your own device

#cmd(android, ```bash
pkg install ollama
ollama serve > ~/ollama.log 2>&1 &
ollama run qwen2.5-coder:3b "Write a Python function for the volume of a cylinder"
```, [Starts the local server, downloads a small coding model of about 2 GB and asks a question.],
  see: [Code, slowly, word by word.], fail: [`Killed`: not enough memory. Try the `1.5b` version, or run Ollama on the PC.])
A phone model writes short functions. For real work, run Ollama on the PC and connect through SSH: `ssh -L 11434:127.0.0.1:11434 you@pc`. The small assistant in chapter 20 then uses it without further changes. #emph[The server starts in Termux. Model speed was not measured.]
