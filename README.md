# Scheduled state test

This repository contains only synthetic test data. Two independent jobs check whether an update in one job reaches the next through the main branch.

| Stage | Expected evidence |
| --- | --- |
| Setup | The state counter is zero. |
| First job | The counter advances to one. The first job records its parent commit and a new random marker. |
| Second job | The counter advances to two. The second job records the first commit ID and the marker it read from that commit. |

Each job should use a fresh checkout and run `python3 advance.py STEP SEED_SHA` with its own step number and the same original seed commit. The script performs a normal Git push and checks the remote branch. It refuses duplicate or out-of-order steps. If the Git transport is unavailable, a separate check can use the GitHub app to commit the same state transition. Such commits are labeled in the commit messages.

Run `python3 verify.py SEED_SHA` in a fresh clone to check ancestry, the changed files and marker continuity. Check the separate scheduler logs to establish the execution environment, which transport worked, and whether either run needed approval. Git history alone cannot prove that the jobs ran unattended.
