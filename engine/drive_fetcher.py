"""Public Google Drive folder/file fetcher + local media scanner."""

import os
import re
import shutil
from typing import Dict, List, Tuple
import requests

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".heic", ".webp", ".bmp"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm"}
MEDIA_EXTS = IMAGE_EXTS | VIDEO_EXTS


def extract_drive_target(url: str) -> Tuple[str, str]:
    """Return ('folder' | 'file', id) from a Google Drive share URL."""
    url = url.strip()
    m = re.search(r"/folders/([a-zA-Z0-9_-]{10,})", url)
    if m:
        return ("folder", m.group(1))
    m = re.search(r"/file/d/([a-zA-Z0-9_-]{10,})", url)
    if m:
        return ("file", m.group(1))
    m = re.search(r"[?&]id=([a-zA-Z0-9_-]{10,})", url)
    if m:
        return ("file", m.group(1))
    raise ValueError(
        "Could not find a Google Drive folder or file ID in that link. "
        "Make sure sharing is set to 'Anyone with the link can view'."
    )


def _download_drive_file(session: requests.Session, file_id: str, dest_dir: str, fallback_name: str = "") -> str:
    url = "https://drive.google.com/uc?export=download"
    resp = session.get(url, params={"id": file_id}, stream=True, timeout=45)
    # Handle Google Drive virus-scan warning page for larger files
    if "text/html" in resp.headers.get("Content-Type", ""):
        token = None
        for k, v in resp.cookies.items():
            if k.startswith("download_warning"):
                token = v
                break
        if token:
            resp = session.get(url, params={"id": file_id, "confirm": token}, stream=True, timeout=60)
        else:
            body = resp.text
            m = re.search(r'name="uuid"\s+value="([^"]+)"', body)
            if m:
                resp = session.get(
                    "https://drive.usercontent.google.com/download",
                    params={"id": file_id, "export": "download", "confirm": "t", "uuid": m.group(1)},
                    stream=True,
                    timeout=60,
                )
            else:
                return ""

    cd = resp.headers.get("Content-Disposition", "")
    fname_m = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', cd)
    fname = fname_m.group(1).strip() if fname_m else fallback_name
    if not fname:
        ctype = resp.headers.get("Content-Type", "")
        ext = ".mp4" if "video" in ctype else ".jpg"
        fname = f"drive_{file_id[:8]}{ext}"

    # Sanitize filename
    fname = os.path.basename(fname.replace("\\", "/"))
    ext = os.path.splitext(fname)[1].lower()
    if ext not in MEDIA_EXTS:
        # Infer from content type
        ctype = resp.headers.get("Content-Type", "")
        if "image/jpeg" in ctype:
            fname += ".jpg"
        elif "image/png" in ctype:
            fname += ".png"
        elif "video/mp4" in ctype:
            fname += ".mp4"
        else:
            return ""

    out_path = os.path.join(dest_dir, fname)
    with open(out_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=1024 * 256):
            if chunk:
                f.write(chunk)
    return out_path


def download_from_drive(url: str, dest_dir: str, max_files: int = 36) -> List[str]:
    """Download public media files from a Google Drive folder or file URL."""
    os.makedirs(dest_dir, exist_ok=True)
    kind, target_id = extract_drive_target(url)

    # Prefer gdown if user installed it (handles larger folders reliably)
    if kind == "folder":
        try:
            import gdown  # type: ignore

            gdown.download_folder(id=target_id, output=dest_dir, quiet=True, use_cookies=False)
            files = scan_media(dest_dir)
            if files["images"] or files["videos"]:
                return files["images"] + files["videos"]
        except ImportError:
            pass
        except Exception:
            pass

    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0 (compatible; MomentCraft/1.0)"})
    downloaded: List[str] = []

    if kind == "file":
        path = _download_drive_file(session, target_id, dest_dir)
        if path:
            downloaded.append(path)
        return downloaded

    # Lightweight HTML scraper for public Google Drive folders (no API key needed)
    embed_url = f"https://drive.google.com/embeddedfolderview?id={target_id}#list"
    resp = session.get(embed_url, timeout=30)
    if resp.status_code != 200:
        raise RuntimeError(
            "Unable to access this Google Drive folder. Verify that sharing is set to "
            "'Anyone with the link can view' and that the URL is valid."
        )

    # Extract file IDs and titles from embedded folder view
    entries = re.findall(
        r'id="entry-([a-zA-Z0-9_-]{10,})".*?<div class="flip-entry-title">([^<]+)</div>',
        resp.text,
        flags=re.DOTALL,
    )
    if not entries:
        # Fallback regex for alternate Google Drive markup
        file_ids = list(dict.fromkeys(re.findall(r"https://drive\.google\.com/file/d/([a-zA-Z0-9_-]{10,})/", resp.text)))
        entries = [(fid, "") for fid in file_ids]

    for fid, title in entries:
        if len(downloaded) >= max_files:
            break
        if title:
            ext = os.path.splitext(title)[1].lower()
            if ext and ext not in MEDIA_EXTS:
                continue
        try:
            path = _download_drive_file(session, fid, dest_dir, fallback_name=title)
            if path and os.path.exists(path) and os.path.getsize(path) > 1024:
                downloaded.append(path)
        except Exception:
            continue

    if not downloaded:
        raise RuntimeError(
            "No images or videos could be downloaded from that Google Drive link. "
            "Confirm the folder is public ('Anyone with the link can view'), contains images/videos, "
            "or install optional `gdown` (`pip install gdown`) for larger folders."
        )
    return downloaded


def scan_media(folder: str) -> Dict[str, List[str]]:
    """Return sorted lists of image and video file paths in a folder (non-hidden, top-level)."""
    images: List[str] = []
    videos: List[str] = []
    if not os.path.isdir(folder):
        return {"images": images, "videos": videos}

    for root, dirs, files in os.walk(folder):
        # Skip generated/output/hidden directories
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in {"output", "generated", "uploads", "static", "engine", "__pycache__"}]
        for fname in sorted(files):
            if fname.startswith("."):
                continue
            ext = os.path.splitext(fname)[1].lower()
            full = os.path.join(root, fname)
            if ext in IMAGE_EXTS:
                images.append(full)
            elif ext in VIDEO_EXTS:
                videos.append(full)
        # Only recurse if root is uploads/drive subfolder
        if os.path.abspath(root) == os.path.abspath(folder):
            break
    return {"images": images, "videos": videos}


def copy_sample_media(sample_root: str, dest_dir: str, max_images: int = 18, max_videos: int = 2) -> Dict[str, int]:
    """Copy a curated subset of local media files into a job folder without altering originals."""
    os.makedirs(dest_dir, exist_ok=True)
    found = scan_media(sample_root)
    copied_imgs = 0
    copied_vids = 0
    # Evenly sample images so we get variety across the whole event
    imgs = found["images"]
    if len(imgs) > max_images:
        step = len(imgs) / max_images
        imgs = [imgs[int(i * step)] for i in range(max_images)]
    for p in imgs:
        shutil.copy2(p, os.path.join(dest_dir, os.path.basename(p)))
        copied_imgs += 1
    for p in found["videos"][:max_videos]:
        shutil.copy2(p, os.path.join(dest_dir, os.path.basename(p)))
        copied_vids += 1
    return {"images": copied_imgs, "videos": copied_vids}
