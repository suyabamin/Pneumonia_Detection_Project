# -*- coding: utf-8 -*-
# Trained model-এ augmentation (RandomRotation ইত্যাদি) ও Dropout layer রয়ে গেছে।
# সেগুলো থাকলে একই ছবিতে বারবার আলাদা probability আসতে পারে।
# তাই deployment-এর জন্য শুধু inference অংশ নিয়ে পরিষ্কার model বানানো হচ্ছে।
import tensorflow as tf  # Keras model load/save করতে TensorFlow আনা হচ্ছে।

from config import BASE_DIR  # deployment folder-এর path নেওয়া হচ্ছে।

source_path = BASE_DIR / "model" / "MobileNetV2.keras"  # আসল trained model-এর path।
target_path = BASE_DIR / "model" / "MobileNetV2_inference.keras"  # নতুন inference model-এর path।
trained = tf.keras.models.load_model(source_path)  # trained model load করা হচ্ছে।
inputs = tf.keras.Input(shape=(224, 224, 3), name="input_layer")  # নতুন model-এর input।
x = trained.get_layer("rescaling")(inputs)  # শুধু pixel rescaling রাখা হচ্ছে, augmentation বাদ।
x = trained.get_layer("mobilenetv2_1.00_224")(x)  # MobileNetV2 base রাখা হচ্ছে।
x = trained.get_layer("global_average_pooling2d")(x)  # Global Average Pooling রাখা হচ্ছে, Dropout বাদ।
outputs = trained.get_layer("dense")(x)  # শেষ Dense layer রাখা হচ্ছে।
inference_model = tf.keras.Model(inputs, outputs, name="MobileNetV2_inference")  # পরিষ্কার model বানানো হচ্ছে।
inference_model.save(target_path)  # inference model save করা হচ্ছে।
print("Saved:", target_path)  # কোথায় save হলো তা দেখানো হচ্ছে।
for layer in inference_model.layers:  # নতুন model-এর layer গুলো দেখানো হচ্ছে।
    print("-", layer.name)  # প্রতিটি layer-এর নাম ছাপা হচ্ছে।
