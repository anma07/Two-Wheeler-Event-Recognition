"""Poll the ride API and supervise the Pi's existing capture command."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import UUID

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve()
STATE = Path(os.environ.get("RIDE_STATE_DIR", ROOT / "ride_state")).resolve()
TERMINAL_PHASES = {"finalizing", "complete", "stopped", "failed"}


def api(path, method="GET", data=None):
    request = Request(os.environ["RIDE_API_URL"].rstrip("/") + path, method=method,
                      headers={"Authorization": "Bearer " + os.environ["PI_TOKEN"],
                               "Content-Type": "application/json"},
                      data=json.dumps(data).encode() if data is not None else None)
    with urlopen(request, timeout=10) as response:
        return json.load(response)


def read_status(folder):
    path = folder / "status.json"
    return json.loads(path.read_text()) if path.exists() else {}


def save_result(folder, result):
    tmp = folder / "result.tmp"
    tmp.write_text(json.dumps(result))
    tmp.replace(folder / "result.json")


def capture(folder, simulate, lock_fd):
    if (folder / "stop").exists():
        return {"error": "Stopped before recording began"}
    if simulate:
        command = [sys.executable, str(HERE.with_name("simulator.py")), str(folder)]
    else:
        command = [sys.executable, "Code/DataCollector/sensor_logger.py", "--live-model",
                   "--duration", str(int(os.environ.get("RIDE_MAX_SECONDS", "3600"))),
                   "--status-file", str(folder / "status.json"), "--output-dir", str(folder)]
    with (folder / "collector.log").open("a") as log:
        proc = subprocess.Popen(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                pass_fds=(lock_fd,), env={**os.environ, "CONTROLLED_RIDE": "1"})
        stop_sent = False
        while proc.poll() is None:
            phase = read_status(folder).get("phase")
            if (folder / "stop").exists() and phase and phase not in TERMINAL_PHASES and not stop_sent:
                proc.send_signal(signal.SIGTERM)
                stop_sent = True
            time.sleep(.25)
    status = read_status(folder)
    run_dir = Path(status.get("run_directory", folder))
    if proc.returncode or status.get("phase") not in {"complete", "stopped"} or not (run_dir / "report.final").is_file():
        return {"error": status.get("error") or "No final report. Check collector.log and live_model.log on the Pi."}
    return {"path": str(run_dir / "report.md")}


def worker(folder, simulate):
    # The collector inherits this lock, so a worker crash cannot launch a second capture.
    with (folder / "capture.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        if (folder / "result.json").exists():
            return
        try:
            if (folder / "started").exists():
                raise RuntimeError("Capture worker interrupted. Inspect the local ride folder.")
            (folder / "started").touch()
            result = capture(folder, simulate, lock.fileno())
        except Exception as exc:
            result = {"error": str(exc)[:500]}
        save_result(folder, result)


def reconcile(ride, folder, simulate, proc):
    state = ride["status"]
    route = "/agent/" + folder.name
    if state == "stopping":
        (folder / "stop").touch()
    result_file = folder / "result.json"
    if result_file.exists():
        result = json.loads(result_file.read_text())
        if "error" in result:
            api(route + "/failed", "POST", {"error": result["error"][:500]})
        elif state != "finalizing":
            api(route + "/finalizing", "POST")
        else:
            try:
                markdown = Path(result["path"]).read_text(encoding="utf-8")
            except (OSError, UnicodeError) as exc:
                api(route + "/failed", "POST", {"error": f"Cannot read final report: {exc}"[:500]})
            else:
                if not markdown.strip() or len(markdown) > 2097152:
                    api(route + "/failed", "POST", {"error": "Final report is empty or exceeds the API size limit"})
                else:
                    api(route + "/report", "PUT", {"markdown": markdown})
        return proc
    if proc is None or proc.poll() is not None:
        args = [sys.executable, str(HERE), "--worker", folder.name]
        if simulate:
            args.append("--simulate")
        proc = subprocess.Popen(args, start_new_session=True)
    phase = read_status(folder).get("phase")
    if state == "starting" and phase == "recording":
        api(route + "/running", "POST")
    elif state != "finalizing" and phase in TERMINAL_PHASES:
        api(route + "/finalizing", "POST")
    return proc


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--simulate", action="store_true", help="exercise start/stop without Pi hardware")
    parser.add_argument("--worker", type=UUID, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        worker(STATE / str(args.worker), args.simulate)
        return
    current = proc = None
    while True:
        try:
            ride = api("/agent/active")
            if ride:
                folder = STATE / str(UUID(ride["id"]))
                folder.mkdir(parents=True, exist_ok=True)
                if current != folder:
                    current, proc = folder, None
                proc = reconcile(ride, folder, args.simulate, proc)
            elif proc is not None:
                proc.poll()
        except HTTPError as exc:
            print(f"API returned {exc.code}. Will reconcile again.", flush=True)
        except (OSError, ValueError) as exc:
            print(f"Agent retry: {exc}", flush=True)
        time.sleep(2)


if __name__ == "__main__":
    main()
