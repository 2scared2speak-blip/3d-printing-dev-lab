# Check an unknown repository before I use it

Do not run anything. Read <address or folder> and report:
1. What it does, and how it starts.
2. Every place that runs shell commands, downloads files, or uses the network.
3. Install scripts, Git hooks, GitHub Actions and package install steps.
4. Which files and keys it reads, and where data goes.
5. For printer tools: every call that heats, moves, prints, deletes or changes settings.
6. Licence, last commit, open security reports, tests.
Quote file and line for each finding. End with: use, use with limits, or avoid, and why.
