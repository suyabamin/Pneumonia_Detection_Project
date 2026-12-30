# -*- coding: utf-8 -*-
# Pneumonia Detection FastAPI backend — website ও Flutter দুটোই এই API ব্যবহার করবে।
# সতর্কতা: এটি research prototype, clinical diagnosis নয়।
import io  # upload করা ছবির bytes memory-তে পড়ার জন্য io দরকার।

import numpy as np  # ছবিকে সংখ্যার array বানাতে NumPy ব্যবহার করা হচ্ছে।
import tensorflow as tf  # trained Keras model load ও predict করতে TensorFlow দরকার।
from fastapi import FastAPI, File, HTTPException, UploadFile  # API বানানোর মূল অংশগুলো আনা হচ্ছে।
from fastapi.middleware.cors import CORSMiddleware  # website অন্য origin থেকে API call করতে CORS দরকার।
from PIL import Image, UnidentifiedImageError  # ছবি খোলা ও resize করার জন্য Pillow আনা হচ্ছে।

from config import CLASS_NAMES, CORS_ORIGINS, IMAGE_SIZE, MAX_FILE_MB, MODEL_NAME, MODEL_PATH, THRESHOLD  # setting গুলো config থেকে নেওয়া হচ্ছে।

app = FastAPI(title=f"{MODEL_NAME} Pneumonia Detection API", version="1.0.0")  # FastAPI app তৈরি করা হচ্ছে।
app.add_middleware(  # CORS চালু করা হচ্ছে যাতে website browser থেকে /predict call করা যায়।
    CORSMiddleware,  # CORS middleware-এর class।
    allow_origins=CORS_ORIGINS,  # CORS_ORIGINS env থেকে আসে; production-এ নির্দিষ্ট domain দিন।
    allow_methods=["GET", "POST"],  # শুধু GET আর POST method allow করা হচ্ছে।
    allow_headers=["*"],  # সব header allow করা হচ্ছে।
)  # CORS setting শেষ।
model = tf.keras.models.load_model(MODEL_PATH)  # server শুরুর সময় একবারই model load করা হচ্ছে।


def preprocess_image(image_bytes: bytes) -> np.ndarray:  # ছবির bytes থেকে model input বানানোর function।
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")  # যেকোনো ছবিকে RGB (3 channel) করা হচ্ছে।
    image = image.resize(IMAGE_SIZE)  # ছবিকে 224x224 আকারে resize করা হচ্ছে।
    array = np.asarray(image, dtype=np.float32)  # pixel মান 0-255 float array করা হচ্ছে।
    # model-এর ভেতরেই Rescaling layer আছে (0-255 -> -1..+1), তাই এখানে আবার scale করা যাবে না।
    return np.expand_dims(array, axis=0)  # batch dimension যোগ করে shape (1, 224, 224, 3) করা হচ্ছে।


@app.get("/")  # root URL-এ গেলে API চলছে কিনা জানা যাবে।
def root():  # root endpoint-এর function।
    return {"status": "ok", "model": MODEL_NAME, "threshold": THRESHOLD}  # সহজ JSON উত্তর পাঠানো হচ্ছে।


@app.get("/health")  # server ও model ঠিক আছে কিনা check করার endpoint।
def health():  # health check function।
    return {"status": "healthy", "model_loaded": model is not None, "model": MODEL_NAME, "threshold": THRESHOLD}  # model load হয়েছে কিনা জানানো হচ্ছে।


@app.post("/predict")  # ছবি upload করে prediction নেওয়ার মূল endpoint।
async def predict(file: UploadFile = File(...)):  # form-data-তে "file" নামে ছবি আসবে।
    image_bytes = await file.read()  # upload করা ছবির সব bytes পড়া হচ্ছে।
    if len(image_bytes) > MAX_FILE_MB * 1024 * 1024:  # ফাইল বেশি বড় হলে থামানো হচ্ছে।
        raise HTTPException(status_code=413, detail=f"File too large. Max {MAX_FILE_MB} MB.")  # বড় ফাইলের error।
    try:  # ছবি ঠিকমতো খোলা যায় কিনা চেষ্টা করা হচ্ছে।
        batch = preprocess_image(image_bytes)  # ছবিকে model input আকারে সাজানো হচ্ছে।
    except (UnidentifiedImageError, OSError):  # ফাইলটা ছবি না হলে এই error আসবে।
        raise HTTPException(status_code=400, detail="Invalid image file.")  # ভুল ফাইলের error পাঠানো হচ্ছে।
    probability = float(model.predict(batch, verbose=0)[0][0])  # PNEUMONIA হওয়ার probability (0-1) নেওয়া হচ্ছে।
    label = 1 if probability >= THRESHOLD else 0  # threshold পার হলে PNEUMONIA, না হলে NORMAL।
    return {  # website/Flutter-এর জন্য পরিষ্কার JSON উত্তর বানানো হচ্ছে।
        "prediction": CLASS_NAMES[label],  # NORMAL অথবা PNEUMONIA লেখা।
        "label": label,  # সংখ্যা আকারে label (0/1)।
        "pneumonia_probability": round(probability, 6),  # PNEUMONIA probability।
        "normal_probability": round(1.0 - probability, 6),  # NORMAL probability।
        "threshold": THRESHOLD,  # কোন threshold ব্যবহার করা হয়েছে।
        "model": MODEL_NAME,  # কোন model prediction দিয়েছে।
        "disclaimer": "Research prototype only. Not a medical diagnosis.",  # চিকিৎসা-সতর্কতা।
    }  # JSON উত্তর শেষ।
