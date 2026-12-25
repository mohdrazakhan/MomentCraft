"""Background job runner with progress tracking and ZIP packaging."""

import json
import os
import threading
import time
import uuid
import zipfile
from typing import Any, Dict, List
from .drive_fetcher import copy_sample_media, download_from_drive, scan_media
from .media_renderer import (
    load_pil_images,
    render_carousel,
    render_facebook_mosaic,
    render_highlight_video,
    render_instagram_feed,
    render_linkedin_banner,
    render_snapchat_story,
    render_x_post,
)
from .themes import OCCASIONS, OUTPUT_SPECS, THEMES, generate_captions

JOBS: Dict[str, Dict[str, Any]] = {}
JOBS_LOCK = threading.Lock()


def create_job(base_dir: str, payload: Dict[str, Any], uploaded_paths: List[str], job_id: str = "") -> Dict[str, Any]:
    job_id = job_id or uuid.uuid4().hex[:10]
    job_dir = os.path.join(base_dir, "generated", job_id)
    media_dir = os.path.join(job_dir, "media")
    out_dir = os.path.join(job_dir, "outputs")
    os.makedirs(media_dir, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)

    job = {
        "id": job_id,
        "status": "queued",
        "progress": 5,
        "message": "Queued...",
        "created_at": time.time(),
        "error": None,
        "media_summary": {"images": 0, "videos": 0},
        "assets": [],
        "captions": {},
        "zip_url": None,
    }
    with JOBS_LOCK:
        JOBS[job_id] = job

    t = threading.Thread(
        target=_run_job,
        args=(job_id, base_dir, media_dir, out_dir, payload, uploaded_paths),
        daemon=True,
    )
    t.start()
    return job


def get_job(job_id: str) -> Dict[str, Any]:
    with JOBS_LOCK:
        return dict(JOBS.get(job_id, {}))


def _update(job_id: str, **kwargs):
    with JOBS_LOCK:
        if job_id in JOBS:
            JOBS[job_id].update(kwargs)


def _run_job(
    job_id: str,
    base_dir: str,
    media_dir: str,
    out_dir: str,
    payload: Dict[str, Any],
    uploaded_paths: List[str],
):
    try:
        source_mode = payload.get("source_mode", "drive")
        drive_url = (payload.get("drive_url") or "").strip()

        _update(job_id, status="running", progress=10, message="Collecting photos and videos...")

        if source_mode == "drive":
            if not drive_url:
                raise ValueError("Please enter a public Google Drive folder or file link.")
            _update(job_id, progress=14, message="Downloading media from Google Drive link...")
            download_from_drive(drive_url, media_dir, max_files=30)
        elif source_mode == "sample":
            _update(job_id, progress=14, message="Loading sample Convocation 2026 media...")
            copy_sample_media(base_dir, media_dir, max_images=16, max_videos=2)
        elif source_mode == "upload":
            if not uploaded_paths:
                raise ValueError("Please upload at least one image or video file.")
        else:
            raise ValueError(f"Unknown source mode: {source_mode}")

        scan_root = media_dir if source_mode in ("drive", "sample") else os.path.dirname(uploaded_paths[0])
        found = scan_media(scan_root)
        # Ensure uploaded files are counted even if subfolders differ
        if source_mode == "upload":
            found = scan_media(media_dir)
        image_paths = found["images"]
        video_paths = found["videos"]

        if not image_paths and not video_paths:
            raise ValueError("No readable images or videos were found in the selected source.")

        _update(
            job_id,
            progress=26,
            media_summary={"images": len(image_paths), "videos": len(video_paths)},
            message=f"Found {len(image_paths)} photos & {len(video_paths)} videos. Preparing highlights...",
        )

        occ_key = payload.get("occasion", "convocation")
        occ = OCCASIONS.get(occ_key, OCCASIONS["custom"])
        theme_key = payload.get("theme", occ["default_theme"])
        theme = THEMES.get(theme_key, THEMES["midnight_gold"])

        meta = {
            "eyebrow": (payload.get("eyebrow") or occ["default_eyebrow"]).strip(),
            "title": (payload.get("title") or occ["default_title"]).strip(),
            "subtitle": (payload.get("subtitle") or occ["default_subtitle"]).strip(),
            "organization": (payload.get("organization") or "").strip(),
            "person_name": (payload.get("person_name") or "").strip(),
            "date_text": (payload.get("date_text") or "").strip(),
            "tone": (payload.get("tone") or occ["default_tone"]).strip(),
            "chapters": occ["chapters"],
        }

        selected_outputs = payload.get("outputs") or [
            "instagram_feed",
            "instagram_carousel",
            "linkedin_banner",
            "x_post",
            "snapchat_snap",
            "facebook_mosaic",
            "instagram_reel",
        ]
        selected_outputs = [k for k in selected_outputs if k in OUTPUT_SPECS]
        if not selected_outputs:
            raise ValueError("Please select at least one social media output format.")

        imgs = load_pil_images(image_paths, video_paths, max_load=16)

        captions = generate_captions(
            occ_key,
            meta["title"],
            meta["subtitle"],
            meta["organization"],
            meta["person_name"],
            meta["date_text"],
            meta["tone"],
        )

        # Save CAPTIONS.md into bundle
        cap_md_path = os.path.join(out_dir, "CAPTIONS.md")
        with open(cap_md_path, "w", encoding="utf-8") as f:
            f.write(f"# Ready-to-Post Captions — {meta['title']}\n\n")
            for plat, text in [("Instagram", captions["instagram"]), ("LinkedIn (Formal)", captions["linkedin"]), ("X (Twitter)", captions["x"]), ("Snapchat", captions["snapchat"]), ("Facebook", captions["facebook"])]:
                f.write(f"## {plat}\n\n{text}\n\n---\n\n")

        assets: List[Dict[str, Any]] = []
        total_steps = len(selected_outputs)

        def add_asset(spec_key: str, rel_path: str, custom_label: str = ""):
            spec = OUTPUT_SPECS[spec_key]
            abs_path = os.path.join(out_dir, rel_path)
            size_kb = round(os.path.getsize(abs_path) / 1024, 1) if os.path.exists(abs_path) else 0
            assets.append({
                "key": spec_key,
                "label": custom_label or spec["label"],
                "platform": spec["platform"],
                "kind": spec["kind"],
                "ratio": spec["ratio"],
                "size": spec["size"],
                "filename": rel_path,
                "size_kb": size_kb,
                "url": f"/generated/{job_id}/outputs/{rel_path}",
            })

        for idx, out_key in enumerate(selected_outputs):
            pct = 32 + int((idx / max(1, total_steps)) * 58)
            spec = OUTPUT_SPECS[out_key]
            _update(job_id, progress=pct, message=f"Creating {spec['label']} ({spec['size']})...")

            if out_key == "instagram_feed":
                rel = "instagram_feed_4x5.jpg"
                render_instagram_feed(imgs, meta, theme, os.path.join(out_dir, rel))
                add_asset(out_key, rel)
            elif out_key == "snapchat_snap":
                rel = "snapchat_story_9x16.jpg"
                render_snapchat_story(imgs, meta, theme, os.path.join(out_dir, rel))
                add_asset(out_key, rel)
            elif out_key == "linkedin_banner":
                rel = "linkedin_banner_16x9.jpg"
                render_linkedin_banner(imgs, meta, theme, os.path.join(out_dir, rel))
                add_asset(out_key, rel)
            elif out_key == "x_post":
                rel = "x_post_16x9.jpg"
                render_x_post(imgs, meta, theme, os.path.join(out_dir, rel))
                add_asset(out_key, rel)
            elif out_key == "facebook_mosaic":
                rel = "facebook_mosaic_3x4.jpg"
                render_facebook_mosaic(imgs, meta, theme, os.path.join(out_dir, rel))
                add_asset(out_key, rel)
            elif out_key == "instagram_carousel":
                c_dir = os.path.join(out_dir, "carousel")
                paths = render_carousel(imgs, meta, theme, c_dir)
                for s_i, p in enumerate(paths, 1):
                    rel = f"carousel/{os.path.basename(p)}"
                    add_asset(out_key, rel, custom_label=f"Carousel Slide {s_i}/5")
            elif out_key == "instagram_reel":
                rel = "instagram_reel_9x16.mp4"
                render_highlight_video(
                    imgs,
                    video_paths,
                    meta,
                    theme,
                    os.path.join(out_dir, rel),
                    1080,
                    1920,
                    fps=30,
                    on_progress=lambda m: _update(job_id, message=f"Reel: {m}"),
                )
                add_asset(out_key, rel)
            elif out_key == "linkedin_video":
                rel = "linkedin_highlight_16x9.mp4"
                render_highlight_video(
                    imgs,
                    video_paths,
                    meta,
                    theme,
                    os.path.join(out_dir, rel),
                    1920,
                    1080,
                    fps=30,
                    on_progress=lambda m: _update(job_id, message=f"Video: {m}"),
                )
                add_asset(out_key, rel)

        # Build downloadable ZIP bundle
        _update(job_id, progress=94, message="Packaging your downloadable ZIP bundle...")
        zip_path = os.path.join(out_dir, "social_media_pack.zip")
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for root, _, files in os.walk(out_dir):
                for fn in files:
                    if fn == "social_media_pack.zip":
                        continue
                    full = os.path.join(root, fn)
                    arc = os.path.relpath(full, out_dir)
                    zf.write(full, arc)

        # Save metadata snapshot
        with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as mf:
            json.dump({"meta": meta, "assets": assets, "captions": captions}, mf, indent=2)

        _update(
            job_id,
            status="completed",
            progress=100,
            message="Your social media content pack is ready!",
            assets=assets,
            captions=captions,
            zip_url=f"/generated/{job_id}/outputs/social_media_pack.zip",
        )
    except Exception as e:
        _update(job_id, status="failed", progress=100, message=str(e), error=str(e))
