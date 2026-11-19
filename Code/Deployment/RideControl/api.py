"""Authenticated control API for one shared project Pi."""
import os
import secrets
from contextlib import asynccontextmanager
from uuid import UUID, uuid4

import psycopg
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import PlainTextResponse
from psycopg.rows import dict_row
from pydantic import BaseModel, Field, field_validator

ACTIVE = "status IN ('starting','running','stopping','finalizing')"
FIELDS = """id, rider_name, age, status, created_at, error,
            CASE WHEN report IS NOT NULL THEN '/rides/' || id::text || '/report' END AS report_url"""


def db():
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)


@asynccontextmanager
async def lifespan(app):
    if not all(os.environ.get(k) for k in ("APP_TOKEN", "PI_TOKEN", "DATABASE_URL")):
        raise RuntimeError("Set APP_TOKEN, PI_TOKEN and DATABASE_URL")
    if os.environ["APP_TOKEN"] == os.environ["PI_TOKEN"]:
        raise RuntimeError("Use separate app and Pi tokens")
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS rides (
            id uuid PRIMARY KEY, rider_name text NOT NULL, age integer NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(), status text NOT NULL,
            report text, error text)""")
        conn.execute(f"CREATE UNIQUE INDEX IF NOT EXISTS one_active_ride ON rides ((1)) WHERE {ACTIVE}")
    yield


app = FastAPI(lifespan=lifespan)


def auth(key):
    def check(authorization: str = Header(default="")):
        expected = "Bearer " + os.environ[key]
        if not secrets.compare_digest(authorization.encode(), expected.encode()):
            raise HTTPException(401, "Invalid access token")
    return [Depends(check)]


phone, pi = auth("APP_TOKEN"), auth("PI_TOKEN")


class Rider(BaseModel):
    rider_name: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=1, le=120)

    @field_validator("rider_name")
    @classmethod
    def trim_name(cls, name):
        if not name.strip():
            raise ValueError("Enter a rider name")
        return name.strip()


class Report(BaseModel):
    markdown: str = Field(min_length=1, max_length=2097152)


class Failure(BaseModel):
    error: str = Field(min_length=1, max_length=500)


@app.post("/rides", dependencies=phone, status_code=201)
def start(rider: Rider):
    try:
        with db() as conn:
            return conn.execute(f"""INSERT INTO rides (id,rider_name,age,status)
                VALUES (%s,%s,%s,'starting') RETURNING {FIELDS}""",
                (uuid4(), rider.rider_name, rider.age)).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(409, "The Pi already has an active ride")


@app.get("/rides", dependencies=phone)
def history():
    with db() as conn:
        return conn.execute(f"SELECT {FIELDS} FROM rides ORDER BY created_at DESC").fetchall()


@app.get("/agent/active", dependencies=pi)
def active():
    with db() as conn:
        return conn.execute(f"SELECT id,status FROM rides WHERE {ACTIVE}").fetchone()


def transition(ride_id, status, allowed, **fields):
    with db() as conn:
        row = conn.execute("SELECT status FROM rides WHERE id=%s FOR UPDATE", (ride_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "Unknown ride")
        if row["status"] == status:
            return row
        if row["status"] not in allowed:
            raise HTTPException(409, "Ride is already " + row["status"])
        conn.execute("UPDATE rides SET status=%s, report=%s, error=%s WHERE id=%s",
                     (status, fields.get("report"), fields.get("error"), ride_id))
        return {"status": status}


@app.post("/rides/{ride_id}/stop", dependencies=phone)
def stop(ride_id: UUID):
    return transition(ride_id, "stopping", {"starting", "running"})


@app.post("/agent/{ride_id}/running", dependencies=pi)
def running(ride_id: UUID):
    return transition(ride_id, "running", {"starting"})


@app.post("/agent/{ride_id}/finalizing", dependencies=pi)
def finalizing(ride_id: UUID):
    return transition(ride_id, "finalizing", {"starting", "running", "stopping"})


@app.post("/agent/{ride_id}/failed", dependencies=pi)
def fail(ride_id: UUID, failure: Failure):
    return transition(ride_id, "failed", {"starting", "running", "stopping", "finalizing"}, error=failure.error)


@app.put("/agent/{ride_id}/report", dependencies=pi)
def upload(ride_id: UUID, body: Report):
    if not body.markdown.strip():
        raise HTTPException(422, "Empty report")
    return transition(ride_id, "completed", {"finalizing"}, report=body.markdown)


@app.get("/rides/{ride_id}/report", dependencies=phone, response_class=PlainTextResponse)
def report(ride_id: UUID):
    with db() as conn:
        row = conn.execute("SELECT report FROM rides WHERE id=%s", (ride_id,)).fetchone()
        if not row or row["report"] is None:
            raise HTTPException(404, "Report unavailable")
        return row["report"]
