"""
lsh_experiments.py - runs an implementation across an agreed set of random seeds
and records what it produced, so we can compare our versions like for like.

NOT part of the submission. Helper script only.

Usage:
    python lsh_experiments.py <implementation.py>

For each seed it writes in the results folder:
    run_<seed>.log      whatever the program printed, plus how long it took
    result_<seed>.txt   that run's pairs, kept before the next run overwrites them

Works on Windows, macOS and Linux.
"""

import subprocess   # lets this script launch another program and wait for it
import shutil       # file operations that behave the same on every OS
import sys          # command line arguments, and the path to this Python
import time         # for timing each run
import os

# Create a folder to write the results in 
os.makedirs("results", exist_ok=True)

# The seeds we all use, so the numbers are comparable between versions.
SEEDS = [7, 130613, 190811, 260702, 134340]

# Which implementation to run is given on the command line, so this script
# makes no assumption about whose version is being tested.
if len(sys.argv) < 2:
    print("usage: python lsh_experiments.py <implementation.py>")
    sys.exit(1)

SCRIPT = sys.argv[1]


for seed in SEEDS:
    print(f"=== seed {seed} ===", flush=True)

    # sys.executable is the Python currently running this script, so the
    # program runs in the same environment and we avoid version mismatches.
    # capture_output collects whatever it prints; text=True gives us strings
    # rather than raw bytes.
    start = time.perf_counter()
    finished = subprocess.run(
        [sys.executable, SCRIPT, str(seed)],
        capture_output=True,
        text=True,
    )
    elapsed = time.perf_counter() - start

    # Normal output, then anything sent to the error stream, then the timing.
    log = finished.stdout + finished.stderr + f"\nwall time: {elapsed:.1f} s\n"
    print(log, flush=True)

    with open(f"results/run_{seed}.log", "w") as f:
        f.write(log)

    # If the program crashed there is no result file to keep, so skip the
    # rename rather than failing with a confusing error.
    if finished.returncode != 0:
        print(f"seed {seed} did not finish - see run_{seed}.log")
        continue

    # Write to a result file with the seed name
    shutil.move("results/result.txt", f"results/result_{seed}.txt")


print("done. compare the 'Similar pairs' line across the run_*.log files")