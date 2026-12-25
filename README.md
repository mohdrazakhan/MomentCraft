# MomentCraft — Social Media Content Studio

**MomentCraft** turns any **public Google Drive folder** (or local upload of photos and videos) into a cohesive, ready-to-post social media pack for **Instagram, LinkedIn (formal), X (Twitter), Snapchat, and Facebook** — using a simple, guided **one-step-at-a-time wizard**.

---

## How It Works (4 Simple Steps)

1. **Step 1 — Add Media**
   - Paste a **public Google Drive folder or file link**,
   - **Upload** local files (drag & drop or browse), or
   - Click **Sample Album** to test immediately with local media.
   - Supports mixed **images** (`JPG`, `PNG`, `HEIC`, `WEBP`) and **videos** (`MP4`, `MOV`). Even video-only folders automatically extract crisp frames for collages.
2. **Step 2 — Choose Occasion & Theme**
   - Pick from 8 occasions (*Convocation/Graduation, Wedding, Birthday, Travel Trip, Corporate Summit, Farewell, Festival, Custom*).
   - Pick a visual palette (*Midnight Gold, Ivory Classic, Royal Indigo, Sunset Coral, Emerald Gala*).
3. **Step 3 — Personalize Details**
   - Customize Event Title, Badge/Eyebrow, University/Company/Venue, Date, Name, Tagline, and Caption Tone (*Celebratory, Formal/Executive, Fun, Minimal*).
4. **Step 4 — Pick Platforms & Generate**
   - Select the outputs you need, click **Generate Pack**, preview every video & image inline, copy platform-tailored captions in one click, or **Download All (ZIP)**.

---

## Generated Formats

| Platform | Format | Aspect / Size | Type |
| --- | --- | --- | --- |
| Instagram | Reel Highlight Video | `9:16` (`1080×1920`) | H.264 MP4 |
| Instagram | Feed Hero Collage | `4:5` (`1080×1350`) | JPG |
| Instagram | 5-Slide Carousel | `4:5` (`1080×1350` ×5) | JPG |
| LinkedIn | Formal Executive Banner | `16:9` (`1920×1080`) | JPG |
| LinkedIn / YouTube | Highlight Recap Video | `16:9` (`1920×1080`) | H.264 MP4 |
| X (Twitter) | 3-Frame Post Card | `16:9` (`1600×900`) | JPG |
| Snapchat / Stories | Polaroid Vertical Layout | `9:16` (`1080×1920`) | JPG |
| Facebook | 12-Photo Album Poster | `3:4` (`1800×2400`) | JPG |

Every pack also includes `CAPTIONS.md` with ready-to-post copy for Instagram, LinkedIn, X, Snapchat, and Facebook.

---

## Quickstart

### 1. Install Dependencies (if needed)
```bash
pip install -r requirements.txt
```

*(Optional for very large public Google Drive folders with 50+ files)*:
```bash
pip install gdown
```
`engine/drive_fetcher.py` automatically uses `gdown` when installed, and otherwise uses its built-in public folder downloader.

### 2. Run the Studio
```bash
python3 app.py
```
Then open **`http://127.0.0.1:8000`** in your browser.

---

## Sharing a Google Drive Link

1. Open Google Drive and right-click your photo/video folder.
2. Click **Share**.
3. Under **General access**, change it to **Anyone with the link** → **Viewer**.
4. Copy the folder link and paste it into **Step 1** of MomentCraft.

---

## Project Structure

```text
Video-Generator/
├── app.py                   # FastAPI server & REST endpoints
├── requirements.txt         # Python dependencies
├── README.md                # Documentation
├── engine/
│   ├── themes.py            # Occasion presets, palettes, specs & caption generator
│   ├── drive_fetcher.py     # Public Google Drive downloader & local media scanner
│   ├── media_renderer.py    # Collage, carousel, banner, mosaic & H.264 video engine
│   └── jobs.py              # Background job runner & ZIP packager
└── static/
    ├── index.html           # 4-step wizard UI
    ├── styles.css           # Clean responsive dark-glass styling
    └── app.js               # Step navigation, validation, progress & results studio
```

## API Endpoints

- `GET /api/config` — Returns available occasions, themes, output specs, and sample media status
- `POST /api/generate` — Starts a background generation job (`multipart/form-data`)
- `GET /api/jobs/{job_id}` — Polls job status, progress, generated asset URLs, captions, and ZIP link

---

## License

Built for personal and project use. Customize presets, themes, and templates freely in `engine/themes.py` and `engine/media_renderer.py`.
