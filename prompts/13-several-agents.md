# Coordinate several assistants

Goal: <goal>. Divide the work into parts that do not touch the same files.
For each part write: branch name, files allowed, files forbidden, finished when <test>.
Rules: each assistant works in its own git worktree. Nobody changes shared files without a
separate part for it. One assistant only reviews and does not write.
Merge one branch at a time and run all tests after each merge. Results count only with output.
