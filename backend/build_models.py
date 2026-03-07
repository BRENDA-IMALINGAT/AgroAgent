#!/usr/bin/env python3
"""
build_models.py — Generates minimal stub ML models so the app starts on Render
even without the large trained binary files. Real predictions degrade gracefully
to rule-based fallbacks already built into each agent.
"""
import os
import sys
import json

models_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
os.makedirs(models_dir, exist_ok=True)

def make_stub_joblib(path, obj):
    import joblib
    if not os.path.exists(path):
        joblib.dump(obj, path)
        print(f"  Created stub: {path}")
    else:
        print(f"  Already exists: {path}")

def make_stub_keras(path):
    if os.path.exists(path):
        print(f"  Already exists: {path}")
        return
    try:
        import numpy as np
        import tensorflow as tf
        # Tiny MobileNet-like model that matches expected sentinel input (224,224,3)
        inp = tf.keras.Input(shape=(224, 224, 3))
        x = tf.keras.layers.GlobalAveragePooling2D()(inp)
        out = tf.keras.layers.Dense(38, activation="softmax")(x)
        model = tf.keras.Model(inp, out)
        model.save(path)
        print(f"  Created stub keras model: {path}")
    except Exception as e:
        print(f"  Could not create keras stub: {e}")

print("Checking / creating stub ML models...")

try:
    import numpy as np
    from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import LabelEncoder
    import joblib

    # Broker price model — RandomForestRegressor stub
    broker_path = os.path.join(models_dir, "broker_price_model.joblib")
    if not os.path.exists(broker_path):
        X = np.random.rand(50, 5)
        y = np.random.rand(50) * 5000
        m = RandomForestRegressor(n_estimators=3, random_state=42)
        m.fit(X, y)
        joblib.dump(m, broker_path)
        print(f"  Created stub: {broker_path}")
    else:
        print(f"  Already exists: {broker_path}")

    # Crop mapping — simple label encoder dict stub
    mapping_path = os.path.join(models_dir, "crop_mapping.joblib")
    if not os.path.exists(mapping_path):
        mapping = {
            "maize": 0, "coffee": 1, "banana": 2, "cassava": 3,
            "beans": 4, "vanilla": 5, "tomato": 6, "rice": 7,
            "cocoa": 8, "avocado": 9, "macadamia": 10, "soya": 11, "chili": 12
        }
        joblib.dump(mapping, mapping_path)
        print(f"  Created stub: {mapping_path}")
    else:
        print(f"  Already exists: {mapping_path}")

    # Trust score model — RandomForestClassifier stub
    trust_path = os.path.join(models_dir, "trust_score_model.joblib")
    if not os.path.exists(trust_path):
        X = np.random.rand(50, 5)
        y = np.random.randint(0, 2, 50)
        m = RandomForestClassifier(n_estimators=3, random_state=42)
        m.fit(X, y)
        joblib.dump(m, trust_path)
        print(f"  Created stub: {trust_path}")
    else:
        print(f"  Already exists: {trust_path}")

    # Luganda intent model — stub classifier
    linguist_path = os.path.join(models_dir, "luganda_intent_model.joblib")
    if not os.path.exists(linguist_path):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import Pipeline
        texts = ["price of maize", "disease on cassava", "market today", "fertilizer help", "weather forecast"]
        labels = ["market", "disease", "market", "inputs", "weather"]
        pipe = Pipeline([("tf", TfidfVectorizer()), ("clf", LogisticRegression())])
        pipe.fit(texts, labels)
        joblib.dump(pipe, linguist_path)
        print(f"  Created stub: {linguist_path}")
    else:
        print(f"  Already exists: {linguist_path}")

except Exception as e:
    print(f"  sklearn/joblib stubs skipped: {e}")

# Sentinel class names JSON (already in repo, but ensure it exists)
class_names_path = os.path.join(models_dir, "sentinel_class_names.json")
if not os.path.exists(class_names_path):
    classes = [
        "Apple___Apple_scab", "Apple___Black_rot", "Apple___Cedar_apple_rust", "Apple___healthy",
        "Cassava___bacterial_blight", "Cassava___brown_streak_disease", "Cassava___green_mottle",
        "Cassava___healthy", "Cassava___mosaic_disease", "Coffee___healthy",
        "Coffee___cercospora_leaf_spot", "Coffee___rust", "Maize___Common_rust",
        "Maize___Gray_leaf_spot", "Maize___Northern_Leaf_Blight", "Maize___healthy",
        "Tomato___Bacterial_spot", "Tomato___Early_blight", "Tomato___Late_blight",
        "Tomato___Leaf_Mold", "Tomato___Septoria_leaf_spot", "Tomato___healthy"
    ]
    with open(class_names_path, "w") as f:
        json.dump(classes, f)
    print(f"  Created: {class_names_path}")

# Sentinel keras model (optional — only if TF is installed)
sentinel_path = os.path.join(models_dir, "sentinel_plant_disease.keras")
make_stub_keras(sentinel_path)

print("Done.")
