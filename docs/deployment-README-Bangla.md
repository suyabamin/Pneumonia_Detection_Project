# Pneumonia Detection — Grad-CAM ও Deployment Note (বাংলা)

## কী করা হয়েছে
- Best model **MobileNetV2** দিয়ে Grad-CAM overlay বানানো হয়েছে।
- Grad-CAM layer: MobileNetV2-এর শেষ convolutional layer **`out_relu`** (feature map 7×7×1280)।
- FastAPI backend বানানো হয়েছে — website ও Flutter দুটোই একই `/predict` API ব্যবহার করবে।
- সব code-এ line-by-line বাংলা comment দেওয়া আছে।

## গুরুত্বপূর্ণ আবিষ্কার (deployment bug fix)
- Trained model-এর ভেতরে augmentation layer (RandomRotation/Zoom/Translation) ও Dropout রয়ে গিয়েছিল।
- ফলে একই ছবিতে বারবার আলাদা probability আসছিল (যেমন 0.978, 0.996, 0.981)।
- `build_inference_model.py` দিয়ে সেগুলো বাদ দিয়ে `model/MobileNetV2_inference.keras` বানানো হয়েছে।
- এখন একই ছবিতে প্রতিবার হুবহু একই probability আসে — Grad-CAM ও API দুটোতেই মিলিয়ে দেখা হয়েছে।

## Grad-CAM result (test set-এর প্রথম sample)
| True label | Sample | P(pneumonia) | Prediction (threshold 0.929774) |
|---|---|---:|---|
| NORMAL | IM-0001-0001.jpeg | 0.375426 | NORMAL ✅ |
| PNEUMONIA | person100_bacteria_475.jpeg | 0.960717 | PNEUMONIA ✅ |

- Overlay ছবি: `../gradcam/gradcam_normal.png`, `../gradcam/gradcam_pneumonia.png`
- সতর্কতা: PNEUMONIA heatmap-এর এক অংশ ছবির বাম border / "R" marker-এর দিকে গেছে — model কিছুটা border/marker-এর দিকেও তাকাতে পারে। Heatmap চিকিৎসাগত সঠিকতার প্রমাণ নয়।

## API চালানো
```bash
cd deployment
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
- Health check: `GET http://localhost:8000/health`
- Prediction: `POST http://localhost:8000/predict` — form-data-তে `file` নামে X-ray ছবি।
- Local test: `python test_api.py` → `API TEST PASSED` (দুই sample-ই HTTP 200, valid JSON)।

## API response উদাহরণ (PNEUMONIA sample)
```json
{
  "prediction": "PNEUMONIA",
  "label": 1,
  "pneumonia_probability": 0.960717,
  "normal_probability": 0.039283,
  "threshold": 0.929774,
  "model": "MobileNetV2",
  "disclaimer": "Research prototype only. Not a medical diagnosis."
}
```

## ফাইলগুলো
- `main.py` — FastAPI backend (`/`, `/health`, `/predict`)
- `config.py` — model path, image size, threshold setting
- `gradcam.py` — Grad-CAM overlay বানানোর code
- `build_inference_model.py` — augmentation/Dropout বাদ দিয়ে inference model বানানো
- `test_api.py` — local API test
- `requirements.txt` — দরকারি package-এর list
- `model/MobileNetV2.keras` — আসল trained model
- `model/MobileNetV2_inference.keras` — deployment-এ ব্যবহৃত পরিষ্কার model

## সতর্কতা
এটি research prototype — clinical diagnosis নয়। Dataset শিশুদের (প্রায় 1–5 বছর) X-ray, তাই বড়দের ক্ষেত্রে একই result নাও আসতে পারে।

## Website ও Flutter (একই FastAPI backend)
- `website/index.html` + `style.css` + `script.js` — browser থেকে X-ray upload, preview, `/predict` call, probability bar। সব line-এ বাংলা comment।
- চালানো: আগে FastAPI চালু করুন (`uvicorn main:app --port 8000`), তারপর `cd website && python -m http.server 5500`, browser-এ `http://localhost:5500`।
- `main.py`-তে CORS যোগ করা হয়েছে, না হলে website (অন্য origin) থেকে API call browser block করত।
- Website test (headless Chromium, আসল browser flow): NORMAL sample → NORMAL 62.46%, PNEUMONIA sample → PNEUMONIA 96.07%। Screenshot: `website/screenshots/`।
- `flutter_app/lib/main.dart` + `pubspec.yaml` + `android/app/src/main/AndroidManifest.xml` — gallery/camera থেকে ছবি, একই `/predict` API, probability bar। সব line-এ বাংলা comment (XML-এ comment tag-এর বাইরে, কারণ tag-এর ভেতরে comment XML-এ চলে না)।
- Flutter API address: emulator-এ `http://10.0.2.2:8000` (code-এ set করা); আসল phone-এ PC-র Wi-Fi IP বসাতে হবে। Manifest-এ INTERNET + CAMERA permission ও cleartext http অনুমতি দেওয়া আছে।
- ⚠️ Flutter SDK sandbox-এ নেই, তাই `flutter analyze`/build test হয়নি — PC-তে `flutter create .` দিয়ে project scaffold বানিয়ে এই ফাইলগুলো বসিয়ে test করতে হবে।
