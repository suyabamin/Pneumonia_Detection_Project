# -*- coding: utf-8 -*-
# এই script দিয়ে FastAPI-এর /predict endpoint local-এ test করা হয়।
import json  # উত্তর সুন্দরভাবে ছাপাতে json আনা হচ্ছে।
from pathlib import Path  # sample ছবির path বানাতে Path আনা হচ্ছে।

from fastapi.testclient import TestClient  # server না চালিয়েই API test করার client।

from main import app  # আমাদের FastAPI app আনা হচ্ছে।

DATASET = Path.home() / "workspace/pneumonia-work/raw/extracted/chest_xray/test"  # test ছবির folder।
client = TestClient(app)  # test client তৈরি করা হচ্ছে।

for class_name in ["NORMAL", "PNEUMONIA"]:  # দুই class-এর ছবি দিয়েই test করা হচ্ছে।
    sample = sorted((DATASET / class_name).glob("*.jpeg"))[0]  # প্রথম sample ছবিটা নেওয়া হচ্ছে।
    with open(sample, "rb") as image_file:  # ছবির ফাইল খোলা হচ্ছে।
        response = client.post("/predict", files={"file": (sample.name, image_file, "image/jpeg")})  # API-তে ছবি পাঠানো হচ্ছে।
    print(class_name, sample.name, response.status_code)  # class, ফাইলের নাম ও status code ছাপা হচ্ছে।
    print(json.dumps(response.json(), indent=2))  # JSON উত্তর সুন্দরভাবে ছাপা হচ্ছে।
    assert response.status_code == 200  # status 200 না হলে test fail হবে।
    assert "pneumonia_probability" in response.json()  # probability field থাকতেই হবে।
print("API TEST PASSED")  # সব ঠিক থাকলে এই লেখা আসবে।
