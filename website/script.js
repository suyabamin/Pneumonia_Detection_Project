// AFK0.1 Pneumonia Detection web client.
// Communicates with the FastAPI backend (/health and /predict).

const apiBaseInput = document.getElementById("apiBase");
const apiSettings = document.getElementById("apiSettings");
const settingsToggle = document.getElementById("settingsToggle");
const checkHealthBtn = document.getElementById("checkHealthBtn");
const healthPill = document.getElementById("healthPill");
const healthText = document.getElementById("healthText");

const dropZone = document.getElementById("dropZone");
const dropPlaceholder = document.getElementById("dropPlaceholder");
const previewWrap = document.getElementById("previewWrap");
const fileInput = document.getElementById("fileInput");
const preview = document.getElementById("preview");
const scanOverlay = document.getElementById("scanOverlay");
const fileName = document.getElementById("fileName");
const removeBtn = document.getElementById("removeBtn");

const predictBtn = document.getElementById("predictBtn");
const predictSpinner = document.getElementById("predictSpinner");
const predictBtnLabel = document.getElementById("predictBtnLabel");
const statusText = document.getElementById("status");

const resultEmpty = document.getElementById("resultEmpty");
const resultContent = document.getElementById("resultContent");
const verdictBox = document.getElementById("verdictBox");
const predictionText = document.getElementById("predictionText");
const confidenceBadge = document.getElementById("confidenceBadge");
const pneumoniaBar = document.getElementById("pneumoniaBar");
const normalBar = document.getElementById("normalBar");
const pneumoniaPct = document.getElementById("pneumoniaPct");
const normalPct = document.getElementById("normalPct");
const thresholdMarker = document.getElementById("thresholdMarker");
const thresholdLabel = document.getElementById("thresholdLabel");
const metaModel = document.getElementById("metaModel");
const metaThreshold = document.getElementById("metaThreshold");
const metaLatency = document.getElementById("metaLatency");
const resetBtn = document.getElementById("resetBtn");
const disclaimerText = document.getElementById("disclaimerText");

const MAX_FILE_BYTES = 10 * 1024 * 1024;
let selectedFile = null;
let previewUrl = null;

function apiBase() {
  return apiBaseInput.value.trim().replace(/\/$/, "");
}

function setStatus(message, isError = true) {
  statusText.style.color = isError ? "#fda4af" : "#94a3b8";
  statusText.textContent = message;
}

function setLoading(isLoading) {
  predictBtn.disabled = isLoading || !selectedFile;
  removeBtn.disabled = isLoading;
  predictSpinner.hidden = !isLoading;
  scanOverlay.hidden = !isLoading;
  previewWrap.classList.toggle("scanning", isLoading);
  predictBtnLabel.textContent = isLoading ? "Analyzing…" : "Analyze with AFK0.1";
}

function clearSelection() {
  selectedFile = null;
  fileInput.value = "";
  if (previewUrl) {
    URL.revokeObjectURL(previewUrl);
    previewUrl = null;
  }
  preview.removeAttribute("src");
  previewWrap.hidden = true;
  dropPlaceholder.hidden = false;
  dropZone.classList.remove("has-image");
  predictBtn.disabled = true;
  resultContent.hidden = true;
  resultEmpty.hidden = false;
  setStatus("");
}

function handleFile(file) {
  if (!file) return;
  if (!file.type.startsWith("image/")) {
    setStatus("Please select a valid image file (JPG, PNG, or JPEG).");
    return;
  }
  if (file.size > MAX_FILE_BYTES) {
    setStatus("File is too large. Maximum allowed size is 10 MB.");
    return;
  }

  if (previewUrl) URL.revokeObjectURL(previewUrl);
  selectedFile = file;
  previewUrl = URL.createObjectURL(file);
  preview.src = previewUrl;
  fileName.textContent = `${file.name} (${(file.size / 1024).toFixed(0)} KB)`;

  dropPlaceholder.hidden = true;
  previewWrap.hidden = false;
  dropZone.classList.add("has-image");
  predictBtn.disabled = false;
  resultContent.hidden = true;
  resultEmpty.hidden = false;
  setStatus("");
}

async function checkHealth() {
  healthPill.className = "health-pill checking";
  healthText.textContent = "Checking server…";

  try {
    const res = await fetch(`${apiBase()}/health`, { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    if (data.model_loaded) {
      healthPill.className = "health-pill ok";
      healthText.textContent = `${data.model || "AFK0.1"} Ready`;
    } else {
      healthPill.className = "health-pill bad";
      healthText.textContent = "Model not loaded";
    }
  } catch {
    healthPill.className = "health-pill bad";
    healthText.textContent = "Server offline";
  }
}

function showResult(data, latencyMs) {
  const isPneumonia = data.prediction === "PNEUMONIA";
  const pProb = Number(data.pneumonia_probability) || 0;
  const nProb = Number(data.normal_probability) || 0;
  const threshold = Number(data.threshold) || 0.929774;

  resultEmpty.hidden = true;
  resultContent.hidden = false;

  verdictBox.className = `verdict-box ${isPneumonia ? "pneumonia" : "normal"}`;
  predictionText.textContent = data.prediction;

  const winningPct = (isPneumonia ? pProb : nProb) * 100;
  confidenceBadge.textContent = `${winningPct.toFixed(1)}% prob`;

  // Animate bars smoothly on next frame.
  pneumoniaBar.style.width = "0%";
  normalBar.style.width = "0%";
  requestAnimationFrame(() => {
    pneumoniaBar.style.width = `${Math.min(100, Math.max(0, pProb * 100))}%`;
    normalBar.style.width = `${Math.min(100, Math.max(0, nProb * 100))}%`;
  });

  pneumoniaPct.textContent = `${(pProb * 100).toFixed(2)}%`;
  normalPct.textContent = `${(nProb * 100).toFixed(2)}%`;

  const thresholdPct = Math.min(100, Math.max(0, threshold * 100));
  thresholdMarker.style.left = `${thresholdPct}%`;
  thresholdLabel.textContent = `${thresholdPct.toFixed(2)}%`;

  metaModel.textContent = data.model || "AFK0.1";
  metaThreshold.textContent = threshold.toFixed(6);
  metaLatency.textContent = `${Math.round(latencyMs)} ms`;

  if (data.disclaimer) {
    disclaimerText.textContent = `${data.disclaimer} Trained on pediatric chest X-ray data (ages ~1–5); adult performance is not guaranteed. Always consult a qualified clinician.`;
  }
}

async function analyzeImage() {
  if (!selectedFile) return;
  setLoading(true);
  setStatus("Sending scan to AFK0.1 backend…", false);

  const startedAt = performance.now();
  try {
    const formData = new FormData();
    formData.append("file", selectedFile);

    const res = await fetch(`${apiBase()}/predict`, {
      method: "POST",
      body: formData,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || `Server error (${res.status})`);

    showResult(data, performance.now() - startedAt);
    setStatus("");
  } catch (err) {
    setStatus(`Analysis failed: ${err.message}. Verify the backend server is running at ${apiBase()}.`);
  } finally {
    setLoading(false);
  }
}

// Event bindings
settingsToggle.addEventListener("click", () => {
  const isHidden = apiSettings.hidden;
  apiSettings.hidden = !isHidden;
  settingsToggle.setAttribute("aria-expanded", String(isHidden));
});

checkHealthBtn.addEventListener("click", checkHealth);
apiBaseInput.addEventListener("change", checkHealth);

dropZone.addEventListener("click", (e) => {
  if (e.target === removeBtn) return;
  fileInput.click();
});

dropZone.addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault();
    fileInput.click();
  }
});

dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.classList.add("dragover");
});

dropZone.addEventListener("dragleave", () => {
  dropZone.classList.remove("dragover");
});

dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("dragover");
  const file = e.dataTransfer?.files?.[0];
  if (file) handleFile(file);
});

fileInput.addEventListener("change", () => {
  handleFile(fileInput.files?.[0]);
});

removeBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  clearSelection();
});

predictBtn.addEventListener("click", analyzeImage);
resetBtn.addEventListener("click", clearSelection);

// Initial health check
checkHealth();
