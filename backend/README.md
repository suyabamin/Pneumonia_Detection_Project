---
title: Pneumonia Detection API
emoji: 🩻
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---
# Pneumonia Detection API (HF Spaces Docker backend)
Research prototype only — not a medical diagnosis.
Endpoints: `GET /health`, `POST /predict` (form-data `file`).
Env: `PORT` (7860), `CORS_ORIGINS` (comma list, production-এ নির্দিষ্ট domain), `THRESHOLD`, `MAX_FILE_MB`, `MODEL_PATH`.
Local: `docker build -t pneumonia-api . && docker run -p 7860:7860 pneumonia-api`
