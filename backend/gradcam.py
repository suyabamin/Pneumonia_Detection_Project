# -*- coding: utf-8 -*-
# Grad-CAM: model ছবির কোন অংশ দেখে সিদ্ধান্ত নিল, heatmap দিয়ে তা দেখানো হয়।
# সতর্কতা: heatmap মানেই model চিকিৎসাগতভাবে সঠিক কারণ দেখেছে — এমন প্রমাণ নয়।
import json  # result JSON ফাইলে লেখার জন্য json আনা হচ্ছে।
from pathlib import Path  # path বানানোর জন্য Path আনা হচ্ছে।

import matplotlib  # ছবি save করার library আনা হচ্ছে।
matplotlib.use("Agg")  # screen ছাড়াই ছবি save করার mode চালু করা হচ্ছে।
import matplotlib.pyplot as plt  # overlay ছবি আঁকতে pyplot আনা হচ্ছে।
import numpy as np  # array হিসাবের জন্য NumPy আনা হচ্ছে।
import tensorflow as tf  # model ও gradient হিসাবের জন্য TensorFlow আনা হচ্ছে।
from PIL import Image  # ছবি পড়ার জন্য Pillow আনা হচ্ছে।

from config import IMAGE_SIZE, MODEL_PATH, THRESHOLD  # model path, size ও threshold নেওয়া হচ্ছে।

DATASET = Path.home() / "workspace/pneumonia-work/raw/extracted/chest_xray/test"  # test ছবির folder।
OUTPUT_DIR = Path.home() / "workspace/your_files/pneumonia/gradcam"  # overlay save করার folder।
LAST_CONV_LAYER = "out_relu"  # MobileNetV2-এর শেষ convolutional layer-এর নাম।


def load_image(path: Path) -> np.ndarray:  # একটি ছবি model input আকারে পড়ার function।
    image = Image.open(path).convert("RGB").resize(IMAGE_SIZE)  # RGB করে 224x224 করা হচ্ছে।
    return np.asarray(image, dtype=np.float32)  # 0-255 float array ফেরত দেওয়া হচ্ছে।


def make_gradcam(model, image_array: np.ndarray):  # Grad-CAM heatmap ও probability বানানোর function।
    base = model.get_layer("mobilenetv2_1.00_224")  # ভেতরের MobileNetV2 অংশটা নেওয়া হচ্ছে।
    dense = model.get_layer("dense")  # শেষ Dense (1 output) layer নেওয়া হচ্ছে।
    rescaling = model.get_layer("rescaling")  # 0-255 -> -1..+1 করার layer নেওয়া হচ্ছে।
    batch = tf.convert_to_tensor(image_array[None, ...])  # এক ছবির batch বানানো হচ্ছে।
    scaled = rescaling(batch, training=False)  # training-এর মতোই pixel scale করা হচ্ছে।
    with tf.GradientTape() as tape:  # gradient হিসাবের জন্য tape চালু করা হচ্ছে।
        feature_maps = base(scaled, training=False)  # শেষ conv layer-এর feature map (7x7x1280)।
        tape.watch(feature_maps)  # এই feature map-এর gradient চাই বলে জানানো হচ্ছে।
        pooled = tf.reduce_mean(feature_maps, axis=(1, 2))  # Global Average Pooling করা হচ্ছে।
        kernel, bias = dense.get_weights()  # Dense layer-এর weight ও bias নেওয়া হচ্ছে।
        logit = tf.matmul(pooled, kernel) + bias  # sigmoid-এর আগের logit হাতে হিসাব করা হচ্ছে।
        probability = tf.sigmoid(logit)  # logit-কে 0-1 probability করা হচ্ছে।
    gradients = tape.gradient(logit, feature_maps)  # PNEUMONIA score-এর gradient নেওয়া হচ্ছে।
    weights = tf.reduce_mean(gradients, axis=(0, 1, 2))  # প্রতি channel-এর গুরুত্ব (alpha) বের করা হচ্ছে।
    heatmap = tf.reduce_sum(feature_maps[0] * weights, axis=-1)  # weighted যোগ করে heatmap বানানো হচ্ছে।
    heatmap = tf.maximum(heatmap, 0)  # শুধু positive অংশ রাখা হচ্ছে (ReLU)।
    heatmap = heatmap / (tf.reduce_max(heatmap) + 1e-8)  # heatmap 0-1 range-এ আনা হচ্ছে।
    return heatmap.numpy(), float(probability.numpy()[0][0])  # heatmap ও probability ফেরত দেওয়া হচ্ছে।


def save_overlay(image_array, heatmap, title, out_path: Path):  # আসল ছবি + heatmap পাশাপাশি save করার function।
    heatmap_big = np.asarray(  # ছোট 7x7 heatmap বড় করা হচ্ছে।
        Image.fromarray((heatmap * 255).astype(np.uint8)).resize(IMAGE_SIZE, Image.BILINEAR)  # 224x224 resize।
    ) / 255.0  # আবার 0-1 range-এ আনা হচ্ছে।
    colored = plt.get_cmap("jet")(heatmap_big)[..., :3]  # heatmap-এ লাল-হলুদ-নীল রং দেওয়া হচ্ছে।
    overlay = 0.6 * (image_array / 255.0) + 0.4 * colored  # আসল ছবির উপর heatmap মেশানো হচ্ছে।
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))  # তিনটি ছবির জন্য জায়গা বানানো হচ্ছে।
    axes[0].imshow(image_array.astype(np.uint8))  # প্রথমে আসল X-ray দেখানো হচ্ছে।
    axes[0].set_title("Original X-ray")  # প্রথম ছবির title।
    axes[1].imshow(heatmap_big, cmap="jet", vmin=0, vmax=1)  # মাঝখানে শুধু heatmap দেখানো হচ্ছে।
    axes[1].set_title(f"Grad-CAM ({LAST_CONV_LAYER})")  # heatmap-এর title, layer-এর নামসহ।
    axes[2].imshow(np.clip(overlay, 0, 1))  # শেষে overlay ছবি দেখানো হচ্ছে।
    axes[2].set_title("Overlay")  # overlay-এর title।
    for ax in axes:  # প্রতিটি ছবির জন্য loop।
        ax.axis("off")  # অপ্রয়োজনীয় axis লুকানো হচ্ছে।
    fig.suptitle(title)  # পুরো figure-এর বড় title দেওয়া হচ্ছে।
    fig.tight_layout()  # ছবিগুলো সুন্দরভাবে সাজানো হচ্ছে।
    fig.savefig(out_path, dpi=150)  # PNG ফাইল save করা হচ্ছে।
    plt.close(fig)  # memory মুক্ত করতে figure বন্ধ করা হচ্ছে।


def main():  # পুরো Grad-CAM কাজ চালানোর মূল function।
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)  # output folder না থাকলে বানানো হচ্ছে।
    model = tf.keras.models.load_model(MODEL_PATH)  # trained MobileNetV2 model load করা হচ্ছে।
    results = []  # সব result জমা রাখার list।
    for class_name in ["NORMAL", "PNEUMONIA"]:  # দুই class-এর জন্যই একটা করে ছবি নেওয়া হচ্ছে।
        sample = sorted((DATASET / class_name).glob("*.jpeg"))[0]  # test folder-এর প্রথম ছবিটা নেওয়া হচ্ছে।
        image_array = load_image(sample)  # ছবিটা পড়া হচ্ছে।
        heatmap, probability = make_gradcam(model, image_array)  # heatmap ও probability বের করা হচ্ছে।
        prediction = "PNEUMONIA" if probability >= THRESHOLD else "NORMAL"  # threshold দিয়ে prediction ঠিক করা হচ্ছে।
        out_path = OUTPUT_DIR / f"gradcam_{class_name.lower()}.png"  # save করার ফাইলের নাম।
        title = f"True: {class_name} | Predicted: {prediction} | P(pneumonia)={probability:.4f}"  # title-এ result লেখা হচ্ছে।
        save_overlay(image_array, heatmap, title, out_path)  # overlay ছবি save করা হচ্ছে।
        results.append({  # result list-এ তথ্য যোগ করা হচ্ছে।
            "true_label": class_name,  # আসল label।
            "sample_file": sample.name,  # কোন ছবি ব্যবহার করা হয়েছে।
            "pneumonia_probability": round(probability, 6),  # PNEUMONIA probability।
            "prediction": prediction,  # model-এর prediction।
            "threshold": THRESHOLD,  # ব্যবহৃত threshold।
            "last_conv_layer": LAST_CONV_LAYER,  # Grad-CAM layer-এর নাম।
            "overlay_file": str(out_path),  # overlay ফাইলের path।
        })  # একটি result শেষ।
        print(title, "->", out_path)  # console-এ result দেখানো হচ্ছে।
    (OUTPUT_DIR / "gradcam_results.json").write_text(  # সব result JSON ফাইলে লেখা হচ্ছে।
        json.dumps(results, indent=2), encoding="utf-8"  # সুন্দর format-এ JSON বানানো হচ্ছে।
    )  # JSON লেখা শেষ।


if __name__ == "__main__":  # সরাসরি run করলে নিচের line চলবে।
    main()  # মূল function চালানো হচ্ছে।
