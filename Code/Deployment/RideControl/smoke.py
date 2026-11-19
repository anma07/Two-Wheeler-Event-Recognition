"""Run against an isolated test API with agent.py --simulate running."""
import json
import os
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

base = os.environ.get("RIDE_API_URL", "http://127.0.0.1:8000").rstrip("/")


def call(path, method="GET", body=None):
    req = Request(base + path, method=method,
                  headers={"Authorization": "Bearer " + os.environ["APP_TOKEN"],
                           "Content-Type": "application/json"},
                  data=None if body is None else json.dumps(body).encode())
    with urlopen(req, timeout=8) as response:
        return response.read().decode()


def wait(ride_id, expected):
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        ride = next(row for row in json.loads(call("/rides")) if row["id"] == ride_id)
        if ride["status"] == expected:
            return ride
        if ride["status"] == "failed":
            raise RuntimeError(ride["error"])
        time.sleep(.5)
    raise TimeoutError(f"Ride never reached {expected}: {ride}")


if __name__ == "__main__":
    rider = {"rider_name": "Demo rider", "age": 22}
    ride = json.loads(call("/rides", "POST", rider))
    assert ride["status"] == "starting"
    try:
        call("/rides", "POST", rider)
    except HTTPError as exc:
        assert exc.code == 409
    else:
        raise AssertionError("Second ride was accepted")
    wait(ride["id"], "running")
    assert json.loads(call(f"/rides/{ride['id']}/stop", "POST"))["status"] == "stopping"
    completed = wait(ride["id"], "completed")
    assert completed["rider_name"] == rider["rider_name"] and completed["age"] == rider["age"]
    assert "Simulated ride" in call(completed["report_url"])
    print(f"PASS: start, duplicate rejection, recording, stop, completed, history and report ({ride['id']})")
