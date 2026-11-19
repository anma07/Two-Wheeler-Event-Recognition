"""Hardware-free stand-in for the logger, invoked only with agent --simulate."""
import json
import signal
import sys
import time
from pathlib import Path

folder = Path(sys.argv[1])
running = True


def stop(*_):
    global running
    running = False


def status(phase):
    temp = folder / "status.tmp"
    temp.write_text(json.dumps({"phase": phase, "run_directory": str(folder)}))
    temp.replace(folder / "status.json")


signal.signal(signal.SIGTERM, stop)
status("recording")
while running:
    time.sleep(.2)
status("finalizing")
(folder / "report.md").write_text("# Simulated ride\n\nRecording stopped gracefully.\n")
(folder / "report.final").touch()
status("stopped")
