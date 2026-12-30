// Pneumonia Detection website-এর logic — প্রতিটা line-এ বাংলা comment।
// এই website সরাসরি model চালায় না; FastAPI backend-এর /predict API call করে।
const apiBaseInput = document.getElementById("apiBase"); // API address input-টা ধরা হচ্ছে।
const healthStatus = document.getElementById("healthStatus"); // server status লেখার জায়গা।
const fileInput = document.getElementById("fileInput"); // ছবি বাছার input।
const preview = document.getElementById("preview"); // ছবির preview element।
const predictBtn = document.getElementById("predictBtn"); // prediction button।
const statusText = document.getElementById("status"); // error/loading message-এর জায়গা।
const resultSection = document.getElementById("result"); // result দেখানোর অংশ।
const predictionText = document.getElementById("predictionText"); // NORMAL/PNEUMONIA বড় লেখা।
const pneumoniaBar = document.getElementById("pneumoniaBar"); // PNEUMONIA bar-এর ভরা অংশ।
const normalBar = document.getElementById("normalBar"); // NORMAL bar-এর ভরা অংশ।
const pneumoniaPct = document.getElementById("pneumoniaPct"); // PNEUMONIA শতাংশ লেখা।
const normalPct = document.getElementById("normalPct"); // NORMAL শতাংশ লেখা।
const metaText = document.getElementById("metaText"); // model/threshold তথ্যের জায়গা।
const disclaimerText = document.getElementById("disclaimerText"); // disclaimer লেখার জায়গা।

function apiBase() { // API address পরিষ্কার করে দেওয়ার function।
  return apiBaseInput.value.trim().replace(/\/$/, ""); // শেষে "/" থাকলে বাদ দেওয়া হচ্ছে।
} // apiBase function শেষ।

async function checkHealth() { // FastAPI server চলছে কিনা check করার function।
  try { // server-এ request পাঠানোর চেষ্টা।
    const res = await fetch(apiBase() + "/health"); // /health endpoint call করা হচ্ছে।
    const data = await res.json(); // উত্তর JSON আকারে পড়া হচ্ছে।
    healthStatus.textContent = "✅ Server চলছে — model loaded: " + data.model_loaded; // সফল message।
    healthStatus.className = "health ok"; // সবুজ রং set করা হচ্ছে।
  } catch (err) { // server না চললে এখানে আসবে।
    healthStatus.textContent = "❌ Server পাওয়া যাচ্ছে না — আগে FastAPI চালান (uvicorn main:app --port 8000)"; // error message।
    healthStatus.className = "health bad"; // লাল রং set করা হচ্ছে।
  } // try-catch শেষ।
} // checkHealth function শেষ।

fileInput.addEventListener("change", () => { // ছবি বাছলেই এই code চলবে।
  const file = fileInput.files[0]; // বেছে নেওয়া প্রথম ফাইলটা নেওয়া হচ্ছে।
  if (!file) return; // ফাইল না থাকলে কিছু করা হবে না।
  preview.src = URL.createObjectURL(file); // ছবির অস্থায়ী URL বানিয়ে preview-তে দেওয়া হচ্ছে।
  preview.hidden = false; // preview এখন দেখানো হচ্ছে।
  predictBtn.disabled = false; // prediction button চালু করা হচ্ছে।
  resultSection.hidden = true; // পুরনো result লুকানো হচ্ছে।
  statusText.textContent = ""; // পুরনো error message মুছে ফেলা হচ্ছে।
}); // change event শেষ।

predictBtn.addEventListener("click", async () => { // button click করলে prediction শুরু।
  const file = fileInput.files[0]; // upload করার ছবিটা নেওয়া হচ্ছে।
  if (!file) return; // ছবি না থাকলে থামা হচ্ছে।
  predictBtn.disabled = true; // double click ঠেকাতে button বন্ধ করা হচ্ছে।
  statusText.style.color = "#94a3b8"; // loading লেখা ধূসর করা হচ্ছে।
  statusText.textContent = "⏳ Prediction হচ্ছে…"; // loading message দেখানো হচ্ছে।
  try { // API call-এর চেষ্টা শুরু।
    const formData = new FormData(); // form-data বানানো হচ্ছে (file upload-এর জন্য)।
    formData.append("file", file); // "file" নামে ছবিটা যোগ করা হচ্ছে — API এই নামটাই চায়।
    const res = await fetch(apiBase() + "/predict", { method: "POST", body: formData }); // /predict-এ ছবি পাঠানো হচ্ছে।
    const data = await res.json(); // উত্তর JSON পড়া হচ্ছে।
    if (!res.ok) throw new Error(data.detail || "API error " + res.status); // error হলে message ছোড়া হচ্ছে।
    showResult(data); // result দেখানোর function call করা হচ্ছে।
    statusText.textContent = ""; // loading message মুছে ফেলা হচ্ছে।
  } catch (err) { // কোনো error হলে এখানে আসবে।
    statusText.style.color = "#f87171"; // error লেখা লাল করা হচ্ছে।
    statusText.textContent = "❌ " + err.message; // error message দেখানো হচ্ছে।
  } finally { // সফল হোক বা error, শেষে এটা চলবেই।
    predictBtn.disabled = false; // button আবার চালু করা হচ্ছে।
  } // try-catch-finally শেষ।
}); // click event শেষ।

function showResult(data) { // API-র JSON উত্তর page-এ দেখানোর function।
  resultSection.hidden = false; // result অংশ দেখানো হচ্ছে।
  predictionText.textContent = data.prediction; // NORMAL / PNEUMONIA লেখা বসানো হচ্ছে।
  predictionText.className = data.prediction === "PNEUMONIA" ? "pneumonia" : "normal"; // রং set করা হচ্ছে।
  pneumoniaBar.style.width = (data.pneumonia_probability * 100) + "%"; // PNEUMONIA bar-এর width।
  normalBar.style.width = (data.normal_probability * 100) + "%"; // NORMAL bar-এর width।
  pneumoniaPct.textContent = (data.pneumonia_probability * 100).toFixed(2) + "%"; // PNEUMONIA শতাংশ।
  normalPct.textContent = (data.normal_probability * 100).toFixed(2) + "%"; // NORMAL শতাংশ।
  metaText.textContent = "Model: " + data.model + " | Threshold: " + data.threshold; // model তথ্য।
  disclaimerText.textContent = "⚠️ " + data.disclaimer; // disclaimer দেখানো হচ্ছে।
} // showResult function শেষ।

apiBaseInput.addEventListener("change", checkHealth); // API address বদলালে আবার health check।
checkHealth(); // page খুললেই প্রথমে server check করা হচ্ছে।
