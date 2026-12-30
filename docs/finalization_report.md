# Pneumonia Detection — Finalization Report (ChatGPT Steps 1–3)

Date: 2026-12-30 · No retraining performed in this verification.
Research prototype only — not a clinical diagnosis system. Pediatric dataset; adult performance not claimed.

## 1. Artifact recovery / backup status
- Colab notebook saved in Drive: https://colab.research.google.com/drive/1lpML_Vy0bMQrst4MhJN-oOkBpxVYbXnp
- All checkpoints were FOUND in Colab `/content` (CustomCNN initial/final, MobileNetV2 initial/finetuned/final, EfficientNetB0 initial/finetuned/final); none missing.
- Final models + metrics bundle downloaded from Colab and uploaded to Google Drive folder **Pneumonia_Research**: metrics_bundle.zip, MobileNetV2.keras, EfficientNetB0.keras, CustomCNN.keras.
- Not yet backed up: initial/finetuned checkpoint files, plots, duplicate_audit.csv, model_metadata.json (still only in Colab session storage). Drive mount inside Colab repeatedly failed (`ValueError: mount failed`) despite phone approvals; backup was completed by download-then-upload instead.

## 2. Downloaded final model verification (sandbox CPU, TensorFlow 2.22.1)
All three `.keras` files load with default `load_model` (no safe_mode workaround needed), input `(None,224,224,3)`, output `(None,1)` sigmoid probability. Dummy random-image predict succeeded for each (sanity only, not a medical result).

| Model | Size | Params | Trainable | Layers | SHA-256 |
|---|---|---|---|---|---|
| MobileNetV2.keras | 21.740 MB (20.733 MiB) | 2,259,265 | 1,512,001 | 9 | `1269e391b859a9ad0682f9aadb0373293318fc71752760d3c62af1baf356b9fc` |
| EfficientNetB0.keras | 28.943 MB (27.602 MiB) | 4,050,852 | 1,484,641 | 8 | `089ec7c8471ae897de486207ec05d217b3cae1b7af839fd80f8c783120d7c7fb` |
| CustomCNN.keras | 5.177 MB (4.938 MiB) | 422,881 | 421,921 | 29 | `94c0493ae6f3101a6d26d27904b62859c6dc2ce10526a9f08d780dd12b7e33a7` |

Parameter counts match the Colab efficiency CSV exactly (422,881 / 2,259,265 / 4,050,852).

## 3. MobileNetV2 provenance
- Downloaded final file hash `1269e391…` matches the Colab-reported final-model hash prefix `1269e391b859a9ad…`, so the Drive copy is byte-identical to the Colab final export.
- Final file hash differs from the finetuned checkpoint hash (`7eb002e0…`) because the final export re-saves the selected model (archive metadata changes); byte-hash alone cannot prove initial-vs-finetuned origin.
- Trainable parameters 1,512,001 (far above the frozen-base head-only count of ~1,281) are consistent with the fine-tuned checkpoint having been selected/exported, not the frozen initial model. Exact validation-AUC comparison of initial vs finetuned was not recoverable from notebook outputs (disconnect artifacts) — recorded as a provenance gap, not assumed.
- Threshold for MobileNetV2: 0.929774 (selected on validation for target recall, before test evaluation). Do not re-tune threshold/checkpoint on the test set.

## 4. Test results (untouched test set, 624 images: 234 NORMAL / 390 PNEUMONIA)
From metrics_bundle `final_model_comparison.csv`:

| Model | Threshold | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|---|
| CustomCNN | 0.347443 | 0.8766 | 0.8425 | **0.9872** | 0.9091 | 0.9496 |
| **MobileNetV2** | 0.929774 | **0.9022** | **0.8799** | 0.9769 | **0.9259** | **0.9722** |
| EfficientNetB0 | 0.584872 | 0.8734 | 0.8463 | 0.9744 | 0.9058 | 0.9586 |

Approximate false negatives: CustomCNN 5, MobileNetV2 9, EfficientNetB0 10.
Preliminary best overall: MobileNetV2. Best pneumonia recall: CustomCNN. Final selection should follow validation-based provenance, not repeated test-set tuning.

## 5. Efficiency — honest CPU latency (sandbox, shared CPU, batch=1, 224×224, 3 warm-up + 20 timed)
These are sandbox CPU numbers (1.5 shared CPUs), NOT Colab T4 and NOT user-PC numbers. Colab-reported latency is shown for reference only.

| Model | Size | Sandbox CPU mean | median | p95 | Colab-reported ms |
|---|---|---|---|---|---|
| CustomCNN | 5.177 MB | 176.18 ms | 171.62 ms | 195.16 ms | 22.59 |
| MobileNetV2 | 21.740 MB | 192.87 ms | 192.30 ms | 228.48 ms | 172.51 |
| EfficientNetB0 | 28.943 MB | 226.54 ms | 213.62 ms | 294.12 ms | 338.42 |

## 6. Dataset audit recap
Mendeley Kermany chest X-ray v2, ZIP 1,235.51 MB, total 5,856 images (train NORMAL 1,349 / PNEUMONIA 3,883; test 234/390), corrupted 0, unique hashes 5,824, duplicate groups 30, cross-split duplicates 0. Splits: train 4,425 / val 781 / test 624 (test untouched during training).

## 7. Next steps (per ChatGPT loop)
1. Back up remaining checkpoints/plots/metadata from Colab before session ends.
2. Validation-based initial-vs-finetuned confirmation if provenance must be exact.
3. External validation on an independent chest X-ray dataset.
4. Grad-CAM explainability.
5. Deployment preparation: export/inference test/API (website + Flutter decision pending).
