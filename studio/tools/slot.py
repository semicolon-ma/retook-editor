#!/usr/bin/env python3
"""Run one heavy job (snapshot, render, ffmpeg) with at most 2 at a time on this computer, so parallel edits don't overload it.
    studio/slot '<command>'      same environment as studio/run; waits for a free slot"""
import fcntl, os, subprocess, sys, time

g = os.environ["STUDIO"]
files = [open(os.path.join(os.environ["RETOOK_HOME"], "cache", f"slot-{n}.lock"), "w") for n in (1, 2)]
while True:
    for f in files:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)      # released by the system when this process ends
        except OSError:
            continue
        sys.exit(subprocess.run([os.path.join(g, "run"), " ".join(sys.argv[1:])]).returncode)
    time.sleep(1)
