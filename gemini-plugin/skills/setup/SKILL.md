---
name: setup
description: Install or update the kogaion lab on this machine (any OS) by following INSTALL.md. Use when the user says /setup, "install kogaion", or "set up the lab".
---

# /setup [directory]

Install the lab, or update an existing install. Default directory `~/kogaion`; the argument overrides it.

1. If `INSTALL.md` exists in the current directory, read it. Otherwise fetch `https://raw.githubusercontent.com/TRBF/kogaion/main/INSTALL.md`.
2. Follow it step by step for this operating system. Ask before anything that needs `sudo` or admin rights. Do not install the optional Lean or GAP tiers unless the user asked.
3. Run the verification in INSTALL.md §4 and show the doctor table verbatim.
4. Tell the user what was skipped (for example compiled solvers without a C compiler) and how to start: open `<directory>` in Antigravity (or `cd <directory>` then `agy`), then run `/hunt` or `/attack "<conjecture>"`.
