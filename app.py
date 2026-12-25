#!/usr/bin/env python3
"""MomentCraft Studio — FastAPI web server."""

import json
import os
from typing import List, Optional
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from engine.jobs import create_job, get_job
from engine.themes import OCCASIONS, OUTPUT_SPECS, THEMES
from engine.drive_fetcher import MEDIA_EXTS, scan_media

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
GENERATED_DIR = os.path.join(BASE_DIR, "generated")
os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(GENERATED_DIR, exist_ok=True)

app = FastAPI(title="MomentCraft — Social Media Content Studio", version="1.0.0")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/generated", StaticFiles(directory=GENERATED_DIR), name="generated")


@app.get("/")
def serve_index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/api/config")
def get_config():
    sample = scan_media(BASE_DIR)
    return {
        "occasions": OCCASIONS,
        "themes": THEMES,
        "outputs": OUTPUT_SPECS,
        "sample_available": bool(sample["images"] or sample["videos"]),
        "sample_counts": {"images": len(sample["images"]), "videos": len(sample["videos"])},
    }


@app.post("/api/generate")
async def start_generation(
    source_mode: str = Form("drive"),
    drive_url: str = Form(""),
    occasion: str = Form("convocation"),
    theme: str = Form("midnight_gold"),
    tone: str = Form("celebratory"),
    title: str = Form(""),
    eyebrow: str = Form(""),
    subtitle: str = Form(""),
    organization: str = Form(""),
    person_name: str = Form(""),
    date_text: str = Form(""),
    outputs_json: str = Form("[]"),
    files: Optional[List[UploadFile]] = File(default=None),
):
    try:
        selected_outputs = json.loads(outputs_json) if outputs_json else []
    except Exception:
        selected_outputs = []

    payload = {
        "source_mode": source_mode,
        "drive_url": drive_url,
        "occasion": occasion,
        "theme": theme,
        "tone": tone,
        "title": title,
        "eyebrow": eyebrow,
        "subtitle": subtitle,
        "organization": organization,
        "person_name": person_name,
        "date_text": date_text,
        "outputs": selected_outputs,
    }

    import uuid
    job_id = uuid.uuid4().hex[:10]
    uploaded_paths: List[str] = []

    # Save uploaded files BEFORE launching the background worker
    if source_mode == "upload" and files:
        media_dir = os.path.join(GENERATED_DIR, job_id, "media")
        os.makedirs(media_dir, exist_ok=True)
        for uf in files:
            if not uf.filename:
                continue
            ext = os.path.splitext(uf.filename)[1].lower()
            if ext not in MEDIA_EXTS:
                continue
            dest = os.path.join(media_dir, os.path.basename(uf.filename))
            data = await uf.read()
            with open(dest, "wb") as f:
                f.write(data)
            uploaded_paths.append(dest)

    job = create_job(BASE_DIR, payload, uploaded_paths, job_id=job_id)
    return {"job_id": job["id"], "status": job["status"]}


@app.get("/api/jobs/{job_id}")
def read_job_status(job_id: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)
