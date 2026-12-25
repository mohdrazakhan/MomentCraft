let CONFIG = null;
const TOTAL_STEPS = 4;

let state = {
  step: 1,
  source_mode: "drive",
  occasion: "convocation",
  theme: "midnight_gold",
  outputs: new Set([
    "instagram_feed",
    "instagram_carousel",
    "linkedin_banner",
    "x_post",
    "snapchat_snap",
    "facebook_mosaic",
    "instagram_reel",
  ]),
  files: [],
  captions: {},
  activeCaption: "instagram",
};

const $ = (id) => document.getElementById(id);

const OCCASION_ICONS = {
  convocation: `<svg class="icon-md" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>`,
  wedding: `<svg class="icon-md" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg>`,
  birthday: `<svg class="icon-md" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-8a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8"/><path d="M4 16s.5-1 2-1 2.5 2 4 2 2.5-2 4-2 2.5 2 4 2 2-1 2-1"/><path d="M2 21h20"/><path d="M7 8v3"/><path d="M12 8v3"/><path d="M17 8v3"/><path d="M7 4h.01"/><path d="M12 4h.01"/><path d="M17 4h.01"/></svg>`,
  travel: `<svg class="icon-md" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg>`,
  corporate: `<svg class="icon-md" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>`,
  farewell: `<svg class="icon-md" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>`,
  festival: `<svg class="icon-md" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3z"/><path d="M5 3v4"/><path d="M19 17v4"/><path d="M3 5h4"/><path d="M17 19h4"/></svg>`,
  custom: `<svg class="icon-md" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>`,
};

const KIND_ICONS = {
  video: `<svg class="icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2"/></svg>`,
  carousel: `<svg class="icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="14" height="14" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-2"/></svg>`,
  image: `<svg class="icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/></svg>`,
};

async function init() {
  const res = await fetch("/api/config");
  CONFIG = await res.json();

  if (!CONFIG.sample_available) {
    $("sampleTab").classList.add("hidden");
  } else {
    const c = CONFIG.sample_counts;
    $("sampleSummary").textContent = `Includes ${c.images} photos and ${c.videos} videos ready to test instantly.`;
  }

  renderOccasions();
  renderThemes();
  renderOutputs();
  applyOccasionDefaults(state.occasion);
  bindEvents();
  goToStep(1);
}

function goToStep(stepNum) {
  clearError();
  state.step = Math.max(1, Math.min(TOTAL_STEPS, stepNum));

  // Show only the active step
  document.querySelectorAll(".wizard-step").forEach((sec) => {
    sec.classList.toggle("active", Number(sec.dataset.step) === state.step);
  });

  // Update header stepper dots
  document.querySelectorAll(".stepper-item").forEach((btn) => {
    const s = Number(btn.dataset.goto);
    btn.classList.toggle("active", s === state.step);
    btn.classList.toggle("done", s < state.step);
  });

  // Update progress strip inside card
  $("stepCounter").textContent = `Step ${state.step} of ${TOTAL_STEPS}`;
  $("miniFill").style.width = `${(state.step / TOTAL_STEPS) * 100}%`;

  // Update footer buttons
  $("backBtn").classList.toggle("hidden", state.step === 1);
  $("nextBtn").classList.toggle("hidden", state.step === TOTAL_STEPS);
  $("generateBtn").classList.toggle("hidden", state.step !== TOTAL_STEPS);
}

function validateStep(stepNum) {
  if (stepNum === 1) {
    if (state.source_mode === "drive" && !$("driveUrl").value.trim()) {
      showError("Please paste a public Google Drive link, or switch to Upload Files / Sample Album.");
      return false;
    }
    if (state.source_mode === "upload" && state.files.length === 0) {
      showError("Please select at least one photo or video to upload.");
      return false;
    }
  }
  if (stepNum === 4 && state.outputs.size === 0) {
    showError("Please select at least one platform format to generate.");
    return false;
  }
  return true;
}

function renderOccasions() {
  const grid = $("occasionGrid");
  grid.innerHTML = "";
  Object.entries(CONFIG.occasions).forEach(([key, occ]) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "occ-card" + (state.occasion === key ? " active" : "");
    const svg = OCCASION_ICONS[key] || OCCASION_ICONS.custom;
    btn.innerHTML = `<span class="occ-icon-wrap">${svg}</span><span class="occ-label">${occ.label}</span>`;
    btn.onclick = () => {
      state.occasion = key;
      renderOccasions();
      applyOccasionDefaults(key);
    };
    grid.appendChild(btn);
  });
}

function applyOccasionDefaults(key) {
  const occ = CONFIG.occasions[key];
  if (!occ) return;
  state.theme = occ.default_theme;
  renderThemes();
  $("titleInput").value = occ.default_title;
  $("eyebrowInput").value = occ.default_eyebrow;
  $("subtitleInput").value = occ.default_subtitle;
  $("toneSelect").value = occ.default_tone;
}

function renderThemes() {
  const grid = $("themeGrid");
  grid.innerHTML = "";
  Object.entries(CONFIG.themes).forEach(([key, th]) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "theme-card" + (state.theme === key ? " active" : "");
    const dots = th.preview.map((c) => `<span class="swatch" style="background:${c}"></span>`).join("");
    btn.innerHTML = `<div class="swatches">${dots}</div><div class="theme-name">${th.name}</div>`;
    btn.onclick = () => {
      state.theme = key;
      renderThemes();
    };
    grid.appendChild(btn);
  });
}

function renderOutputs() {
  const grid = $("outputGrid");
  grid.innerHTML = "";
  Object.entries(CONFIG.outputs).forEach(([key, spec]) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "out-card" + (state.outputs.has(key) ? " active" : "");
    const icon = KIND_ICONS[spec.kind] || KIND_ICONS.image;
    btn.innerHTML = `
      <div class="out-top">
        <span class="out-platform">${icon} ${spec.platform}</span>
        <span class="out-badge">${spec.ratio}</span>
      </div>
      <div class="out-label">${spec.label}</div>
      <div class="out-desc">${spec.desc}</div>
    `;
    btn.onclick = () => {
      if (state.outputs.has(key)) state.outputs.delete(key);
      else state.outputs.add(key);
      renderOutputs();
    };
    grid.appendChild(btn);
  });
}

function bindEvents() {
  // Source tabs
  document.querySelectorAll(".source-tab").forEach((tab) => {
    tab.onclick = () => {
      clearError();
      document.querySelectorAll(".source-tab").forEach((t) => t.classList.remove("active"));
      document.querySelectorAll(".source-panel").forEach((p) => p.classList.remove("active"));
      tab.classList.add("active");
      state.source_mode = tab.dataset.source;
      $("panel-" + state.source_mode).classList.add("active");
    };
  });

  // Top stepper click navigation (allow jumping back or forward if Step 1 valid)
  document.querySelectorAll(".stepper-item").forEach((btn) => {
    btn.onclick = () => {
      const target = Number(btn.dataset.goto);
      if (target > state.step && !validateStep(1)) return;
      goToStep(target);
    };
  });

  // Back / Next buttons
  $("backBtn").onclick = () => goToStep(state.step - 1);
  $("nextBtn").onclick = () => {
    if (!validateStep(state.step)) return;
    goToStep(state.step + 1);
  };

  // File upload + drag/drop
  const fi = $("fileInput");
  fi.onchange = () => {
    state.files = Array.from(fi.files || []);
    $("fileCount").textContent = state.files.length
      ? `${state.files.length} file(s) selected`
      : "Supports JPG, PNG, HEIC, WEBP, MP4 & MOV";
  };
  const dz = $("dropzone");
  dz.addEventListener("dragover", (e) => {
    e.preventDefault();
    dz.classList.add("dragover");
  });
  dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
  dz.addEventListener("drop", (e) => {
    e.preventDefault();
    dz.classList.remove("dragover");
    state.files = Array.from(e.dataTransfer.files || []);
    $("fileCount").textContent = `${state.files.length} file(s) selected`;
  });

  $("selectAllBtn").onclick = () => {
    state.outputs = new Set(Object.keys(CONFIG.outputs));
    renderOutputs();
  };
  $("selectFastBtn").onclick = () => {
    state.outputs = new Set(
      Object.entries(CONFIG.outputs)
        .filter(([, s]) => s.kind !== "video")
        .map(([k]) => k)
    );
    renderOutputs();
  };

  $("generatorForm").onsubmit = handleSubmit;

  $("startNewBtn").onclick = () => {
    $("resultsSection").classList.add("hidden");
    $("progressSection").classList.add("hidden");
    $("generatorForm").classList.remove("hidden");
    $("stepper").classList.remove("hidden");
    goToStep(1);
  };

  $("copyCaptionBtn").onclick = () => {
    navigator.clipboard.writeText(state.captions[state.activeCaption] || "");
    const btn = $("copyCaptionBtn");
    btn.textContent = "Copied ✓";
    setTimeout(() => (btn.textContent = "Copy Caption"), 1400);
  };
}

function showError(msg) {
  const box = $("errorBox");
  box.textContent = msg;
  box.classList.remove("hidden");
}

function clearError() {
  $("errorBox").classList.add("hidden");
}

async function handleSubmit(e) {
  e.preventDefault();
  clearError();
  if (!validateStep(1) || !validateStep(4)) return;

  const fd = new FormData();
  fd.append("source_mode", state.source_mode);
  fd.append("drive_url", $("driveUrl").value.trim());
  fd.append("occasion", state.occasion);
  fd.append("theme", state.theme);
  fd.append("tone", $("toneSelect").value);
  fd.append("title", $("titleInput").value.trim());
  fd.append("eyebrow", $("eyebrowInput").value.trim());
  fd.append("subtitle", $("subtitleInput").value.trim());
  fd.append("organization", $("orgInput").value.trim());
  fd.append("person_name", $("nameInput").value.trim());
  fd.append("date_text", $("dateInput").value.trim());
  fd.append("outputs_json", JSON.stringify(Array.from(state.outputs)));
  if (state.source_mode === "upload") {
    state.files.forEach((f) => fd.append("files", f));
  }

  $("generatorForm").classList.add("hidden");
  $("stepper").classList.add("hidden");
  $("resultsSection").classList.add("hidden");
  $("progressSection").classList.remove("hidden");
  updateProgress(8, "Starting generator…");

  try {
    const res = await fetch("/api/generate", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to start generation.");
    pollJob(data.job_id);
  } catch (err) {
    $("progressSection").classList.add("hidden");
    $("generatorForm").classList.remove("hidden");
    $("stepper").classList.remove("hidden");
    showError(err.message);
  }
}

function updateProgress(pct, msg) {
  $("progressPct").textContent = `${pct}%`;
  $("progressFill").style.width = `${pct}%`;
  $("progressMessage").textContent = msg;
}

async function pollJob(jobId) {
  try {
    const res = await fetch(`/api/jobs/${jobId}`);
    const job = await res.json();
    updateProgress(job.progress || 10, job.message || "Working…");

    if (job.status === "completed") {
      $("progressSection").classList.add("hidden");
      renderResults(job);
      return;
    }
    if (job.status === "failed") {
      $("progressSection").classList.add("hidden");
      $("generatorForm").classList.remove("hidden");
      $("stepper").classList.remove("hidden");
      showError(job.error || "Something went wrong while generating content.");
      return;
    }
    setTimeout(() => pollJob(jobId), 850);
  } catch {
    setTimeout(() => pollJob(jobId), 1500);
  }
}

function renderResults(job) {
  const sec = $("resultsSection");
  sec.classList.remove("hidden");
  const s = job.media_summary || { images: 0, videos: 0 };
  $("resultsMeta").textContent = `Processed ${s.images} photos & ${s.videos} videos into ${job.assets.length} post-ready files.`;
  $("downloadZipBtn").href = job.zip_url || "#";

  const grid = $("assetsGrid");
  grid.innerHTML = "";
  job.assets.forEach((a) => {
    const card = document.createElement("div");
    card.className = "asset-card";
    const mediaHtml =
      a.kind === "video"
        ? `<video class="asset-media" src="${a.url}" controls playsinline preload="metadata"></video>`
        : `<img class="asset-media" src="${a.url}" alt="${a.label}" loading="lazy" />`;
    card.innerHTML = `
      ${mediaHtml}
      <div class="asset-body">
        <div class="asset-title">${a.label}</div>
        <div class="asset-meta">${a.platform} • ${a.ratio} • ${a.size_kb} KB</div>
        <a class="asset-dl" href="${a.url}" download>Download</a>
      </div>
    `;
    grid.appendChild(card);
  });

  state.captions = job.captions || {};
  const tabLabels = [
    ["instagram", "Instagram"],
    ["linkedin", "LinkedIn (Formal)"],
    ["x", "X (Twitter)"],
    ["snapchat", "Snapchat"],
    ["facebook", "Facebook"],
  ];
  const tabs = $("captionTabs");
  tabs.innerHTML = "";
  tabLabels.forEach(([key, label]) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "cap-tab" + (state.activeCaption === key ? " active" : "");
    b.textContent = label;
    b.onclick = () => {
      state.activeCaption = key;
      document.querySelectorAll(".cap-tab").forEach((el) => el.classList.remove("active"));
      b.classList.add("active");
      $("captionText").textContent = state.captions[key] || "";
    };
    tabs.appendChild(b);
  });
  $("captionText").textContent = state.captions[state.activeCaption] || "";
}

init();
