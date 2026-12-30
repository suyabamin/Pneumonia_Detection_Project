# -*- coding: utf-8 -*-
# Deployment setting — environment variable দিয়ে বদলানো যায় (HF Spaces-এর জন্য)।
import os  # environment variable পড়ার জন্য os দরকার।
from pathlib import Path  # ফাইলের path বানাতে Path ব্যবহার করা হচ্ছে।
BASE_DIR = Path(__file__).resolve().parent  # backend folder-এর আসল path।
MODEL_NAME = os.getenv("MODEL_NAME", "AFK0.1")  # Display name of the model returned by the API.
MODEL_PATH = Path(os.getenv("MODEL_PATH", BASE_DIR / "model" / "MobileNetV2_inference.keras"))  # model ফাইলের path; env দিয়ে বদলানো যায়।
IMAGE_SIZE = (224, 224)  # training-এ 224x224 ছবি ব্যবহার হয়েছিল।
THRESHOLD = float(os.getenv("THRESHOLD", "0.929774"))  # validation থেকে বেছে নেওয়া threshold; test দিয়ে tune নয়।
CLASS_NAMES = {0: "NORMAL", 1: "PNEUMONIA"}  # 0=NORMAL, 1=PNEUMONIA।
MAX_FILE_MB = float(os.getenv("MAX_FILE_MB", "10"))  # সর্বোচ্চ upload আকার (MB)।
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]  # কোন website API call করতে পারবে; production-এ নির্দিষ্ট domain দিন।
PORT = int(os.getenv("PORT", "7860"))  # HF Spaces Docker-এর default port 7860।
