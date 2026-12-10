"""Local FastAPI service for prediction and confirmed observations."""

from collections import Counter
from contextlib import closing
from datetime import date, time
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from math import log
import base64
import json
import os
from pathlib import Path
import sqlite3
from threading import Lock
from typing import Annotated, Literal
from uuid import UUID

from fastapi import FastAPI, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field

from explain_pilot import explain
from pilot_model import prepare_image
from predict_pilot import load_classifier

ROOT = Path(__file__).resolve().parents[1]
URBAN_RUN = ROOT / "runs/observatory-urban-v1"
PILOT_MODEL = ROOT / "runs/six-species-expansion-v1/head.pt"
PILOT_GATE = ROOT / "runs/confidence-gate-v1/gate.json"
urban_installed = (URBAN_RUN / "head.pt").is_file() and (URBAN_RUN / "gate.json").is_file()
use_urban = urban_installed and not (os.environ.get("VIHANG_MODEL") or os.environ.get("VIHANG_GATE"))
MODEL = Path(os.environ.get("VIHANG_MODEL", URBAN_RUN / "head.pt" if use_urban else PILOT_MODEL))
GATE = Path(os.environ.get("VIHANG_GATE", URBAN_RUN / "gate.json" if use_urban else PILOT_GATE))
DATABASE = Path(os.environ.get("VIHANG_DB", ROOT / "backend/data/observations.sqlite"))
LIMIT_BYTES = 8 * 1024**2
LIMIT_PIXELS = 24_000_000
app = FastAPI(title="VIHANG Observatory")
EXPLANATION_LOCK = Lock()
SPECIES_PROFILES = {
    profile["taxon_id"]: profile
    for profile in json.loads(Path(__file__).with_name("species_profiles.json").read_text())
}


class Observation(BaseModel):
    request_id: UUID
    taxon_id: int
    confirmed: Literal[True]
    source: Literal["field", "demo"]
    observed_on: date | None = None
    site: str = Field(default="", max_length=100)


class Survey(BaseModel):
    request_id: UUID
    source: Literal["field", "demo"]
    site: str = Field(min_length=1, max_length=100)
    observed_on: date
    start_time: time
    duration_minutes: int = Field(ge=1, le=1440)
    standardized_complete: Literal[True]
    habitat_notes: str = Field(default="", max_length=500)
    follow_up: str = Field(default="", max_length=500)
    counts: dict[Annotated[str, Field(min_length=1, max_length=100)],
                 Annotated[int, Field(strict=True, ge=1, le=1_000_000)]] = Field(max_length=200)


@lru_cache(maxsize=1)
def runtime():
    if not MODEL.is_file() or not GATE.is_file():
        raise HTTPException(503, "The local model and review rule must be installed.")
    gate = json.loads(GATE.read_text())
    if sha256(MODEL.read_bytes()).hexdigest() != gate["checkpoint_sha256"]:
        raise HTTPException(503, "The installed review rule belongs to a different model.")
    model, classes = load_classifier(MODEL)
    return model, classes, gate


def database():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("""
        CREATE TABLE IF NOT EXISTS observations (
            request_id TEXT PRIMARY KEY,
            taxon_id INTEGER NOT NULL,
            common_name TEXT NOT NULL,
            scientific_name TEXT NOT NULL,
            source TEXT NOT NULL,
            observed_on TEXT,
            site TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS surveys (
            request_id TEXT PRIMARY KEY,
            payload TEXT NOT NULL
        )
    """)
    return connection


@app.get("/api/health")
def health():
    return {"ok": True, "model_files_present": MODEL.is_file() and GATE.is_file()}


@app.get("/api/model")
def model_info():
    _, classes, _ = runtime()
    return {"classes": classes, "scope": f"{len(classes)} species, one visible bird per photo",
            "review_rule": "Experimental", "detector": False}


@app.get("/api/species")
def species_profiles():
    return list(SPECIES_PROFILES.values())


@app.post("/api/predictions")
def predict(file: UploadFile):
    photo = file.file.read(LIMIT_BYTES + 1)
    if len(photo) > LIMIT_BYTES:
        raise HTTPException(413, "Choose an image smaller than 8 MB.")
    try:
        with Image.open(BytesIO(photo)) as raw:
            if raw.format not in {"JPEG", "PNG", "WEBP"}:
                raise HTTPException(415, "Choose a JPEG, PNG or WebP image.")
            if raw.width * raw.height > LIMIT_PIXELS:
                raise HTTPException(413, "Choose an image with at most 24 megapixels.")
            if getattr(raw, "is_animated", False):
                raise HTTPException(415, "Choose a still photo.")
        prepared = prepare_image(BytesIO(photo))
    except Image.DecompressionBombError as exc:
        raise HTTPException(413, "Choose an image with at most 24 megapixels.") from exc
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise HTTPException(400, "The image could not be read.") from exc
    model, classes, gate = runtime()
    # Grad-CAM temporarily attaches a hook to the shared model.
    with EXPLANATION_LOCK:
        scores, labels, overlay = explain(model, prepared, gate["temperature"])
    encoded = None
    if overlay is not None:
        buffer = BytesIO()
        overlay.save(buffer, format="PNG")
        encoded = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")
    return {
        "decision": "review" if scores[0] < gate["threshold"] else "candidate",
        "candidates": [{**classes[index], "score": score} for score, index in zip(scores, labels)],
        "overlay": encoded,
    }


@app.post("/api/observations")
def save_observation(body: Observation):
    species = SPECIES_PROFILES.get(body.taxon_id)
    if species is None:
        _, classes, _ = runtime()
        species = next((item for item in classes if item["taxon_id"] == body.taxon_id), None)
    if species is None:
        raise HTTPException(422, "Select a supported species.")
    request_id = str(body.request_id)
    observed = body.observed_on.isoformat() if body.observed_on else None
    site = body.site.strip()
    values = (body.taxon_id, body.source, observed, site)
    with closing(database()) as connection, connection:
        connection.execute("""INSERT INTO observations
            (request_id, taxon_id, common_name, scientific_name, source, observed_on, site)
            VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT(request_id) DO NOTHING""",
            (request_id, body.taxon_id, species["common_name"], species["scientific_name"],
             body.source, observed, site))
        row = connection.execute("SELECT * FROM observations WHERE request_id = ?", (request_id,)).fetchone()
        if tuple(row[key] for key in ("taxon_id", "source", "observed_on", "site")) != values:
            raise HTTPException(409, "That record ID was already used with different details.")
    return dict(row)


@app.get("/api/observations")
def observations(source: Literal["field", "demo"] = "field"):
    with closing(database()) as connection:
        rows = connection.execute(
            "SELECT * FROM observations WHERE source = ? ORDER BY created_at DESC, rowid DESC LIMIT 100",
            (source,),
        ).fetchall()
    return [dict(row) for row in rows]


@app.get("/api/biodiversity")
def biodiversity(source: Literal["field", "demo"] = "field"):
    with closing(database()) as connection:
        rows = connection.execute("""
            SELECT taxon_id, MIN(common_name) AS common_name, MIN(scientific_name) AS scientific_name,
                COUNT(*) AS records
            FROM observations WHERE source = ?
            GROUP BY taxon_id
            ORDER BY records DESC, common_name, taxon_id
        """, (source,)).fetchall()
    counts = Counter()
    for row in rows:
        counts[row["common_name"]] += row["records"]
    return {**biodiversity_summary(source, counts), "species_counts": [dict(row) for row in rows]}


def biodiversity_summary(source, counts, standardized=False):
    total = sum(counts.values())
    richness = len(counts)
    proportions = [count / total for count in counts.values()] if total else []
    shannon = -sum(p * log(p) for p in proportions) if total else None
    chao1 = None
    if standardized and total:
        frequencies = Counter(counts.values())
        singletons, doubletons = frequencies[1], frequencies[2]
        unseen = (singletons**2 / (2 * doubletons) if doubletons
                  else singletons * (singletons - 1) / 2)
        chao1 = richness + unseen
    return {
        "source": source,
        "confirmed_records": total,
        "count_basis": "individuals" if standardized else "sighting records",
        "richness": richness,
        "shannon": shannon,
        "simpson_1_minus_d": 1 - sum(p * p for p in proportions) if total else None,
        "pielou_evenness": shannon / log(richness) if richness > 1 else None,
        "chao1": chao1,
        "relative_abundance": [{"species": name, "records": count, "proportion": count / total}
                               for name, count in Counter(counts).most_common()],
    }


@app.post("/api/surveys")
def save_survey(body: Survey):
    request_id = str(body.request_id)
    survey = body.model_dump(mode="json", exclude={"habitat_notes", "follow_up"})
    for key in ("habitat_notes", "follow_up"):
        note = getattr(body, key).strip()
        if note:
            survey[key] = note
    survey["site"] = body.site.strip()
    counts = {name.strip(): count for name, count in body.counts.items()}
    if (not survey["site"] or "" in counts
        or len({name.casefold() for name in counts}) != len(body.counts)):
        raise HTTPException(422, "Enter a site and one count per species.")
    survey["counts"] = counts
    payload = json.dumps(survey, sort_keys=True)
    with closing(database()) as connection, connection:
        connection.execute("INSERT INTO surveys VALUES (?, ?) ON CONFLICT(request_id) DO NOTHING",
                           (request_id, payload))
        saved = connection.execute("SELECT payload FROM surveys WHERE request_id = ?", (request_id,)).fetchone()
        if saved["payload"] != payload:
            raise HTTPException(409, "That survey ID was already used with different details.")
    return {"survey": survey, "summary": biodiversity_summary(body.source, counts, standardized=True)}


@app.get("/api/surveys/{request_id}")
def get_survey(request_id: UUID):
    with closing(database()) as connection:
        row = connection.execute("SELECT payload FROM surveys WHERE request_id = ?", (str(request_id),)).fetchone()
    if not row:
        raise HTTPException(404, "Survey not found.")
    survey = json.loads(row["payload"])
    return {"survey": survey, "summary": biodiversity_summary(survey["source"], survey["counts"], standardized=True)}


@app.get("/api/surveys")
def survey_history(source: Literal["field", "demo"] = "field"):
    with closing(database()) as connection:
        rows = connection.execute("""
            SELECT payload FROM surveys WHERE json_extract(payload, '$.source') = ?
            ORDER BY json_extract(payload, '$.observed_on') DESC,
                     json_extract(payload, '$.start_time') DESC, rowid DESC LIMIT 100
        """, (source,)).fetchall()
    return [json.loads(row["payload"]) for row in rows]
