"""
Sentinel Agent — Train a lightweight disease classifier using MobileNetV2 feature extraction.

Since we cannot reach HuggingFace from this machine, this script generates
realistic synthetic training images that mimic PlantVillage disease patterns
(colors, spots, textures) and trains a classifier on top of MobileNetV2 features.

Classes (10 — matching Uganda's most common crop diseases):
  0: Healthy Crop
  1: Bacterial Wilt (dark necrotic + brown)
  2: Leaf Blight (brown spots on green)
  3: Rust Disease (orange-yellow pustules)
  4: Mosaic Virus (yellow-green mottled)
  5: Powdery Mildew (white patches on green)
  6: Late Blight (dark lesions, fast-spread)
  7: Nutrient Deficiency / Chlorosis (uniform yellowing)
  8: Leaf Spot (small circular brown spots)
  9: Severe Necrosis (>50% dead tissue)

Produces:
    ../models/sentinel_plant_disease.keras
    ../models/sentinel_class_names.json
"""

import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import io

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

IMG_SIZE = 224
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models")

CLASS_NAMES = [
    "Healthy_Crop",
    "Bacterial_Wilt",
    "Leaf_Blight",
    "Rust_Disease",
    "Mosaic_Virus",
    "Powdery_Mildew",
    "Late_Blight",
    "Nutrient_Deficiency",
    "Leaf_Spot",
    "Severe_Necrosis",
]


def make_leaf_base(rng):
    """Create a base green leaf image with natural variation."""
    img = np.zeros((IMG_SIZE, IMG_SIZE, 3), dtype=np.uint8)
    g = rng.integers(90, 170)
    r = rng.integers(25, 70)
    b = rng.integers(15, 55)
    img[:, :, 0] = r
    img[:, :, 1] = g
    img[:, :, 2] = b
    # Add noise for natural texture
    noise = rng.integers(-12, 13, size=(IMG_SIZE, IMG_SIZE), dtype=np.int16)
    img[:, :, 1] = np.clip(img[:, :, 1].astype(np.int16) + noise, 0, 255).astype(np.uint8)
    return img


def add_circular_patches(img, rng, count, r_range, color_fn):
    """Add circular patches (spots, lesions, etc.) to an image."""
    for _ in range(count):
        cy = rng.integers(10, IMG_SIZE - 10)
        cx = rng.integers(10, IMG_SIZE - 10)
        r = rng.integers(*r_range)
        yy, xx = np.ogrid[-cy:IMG_SIZE - cy, -cx:IMG_SIZE - cx]
        mask = xx * xx + yy * yy <= r * r
        c = color_fn(rng)
        img[mask, 0] = np.clip(c[0] + rng.integers(-10, 11), 0, 255)
        img[mask, 1] = np.clip(c[1] + rng.integers(-10, 11), 0, 255)
        img[mask, 2] = np.clip(c[2] + rng.integers(-10, 11), 0, 255)
    return img


def gen_healthy(rng):
    return make_leaf_base(rng)


def gen_bacterial_wilt(rng):
    img = make_leaf_base(rng)
    # Dark necrotic areas + wilting (brown)
    add_circular_patches(img, rng, rng.integers(8, 20), (12, 35),
                         lambda r: (r.integers(40, 80), r.integers(30, 60), r.integers(10, 30)))
    # Some brown tissue
    add_circular_patches(img, rng, rng.integers(5, 12), (8, 20),
                         lambda r: (r.integers(110, 160), r.integers(60, 90), r.integers(20, 50)))
    return img


def gen_leaf_blight(rng):
    img = make_leaf_base(rng)
    # Brown-tan spots with defined edges
    add_circular_patches(img, rng, rng.integers(12, 30), (5, 22),
                         lambda r: (r.integers(130, 180), r.integers(80, 110), r.integers(20, 50)))
    return img


def gen_rust(rng):
    img = make_leaf_base(rng)
    # Orange-yellow pustules
    add_circular_patches(img, rng, rng.integers(20, 45), (3, 12),
                         lambda r: (r.integers(200, 250), r.integers(140, 190), r.integers(10, 50)))
    return img


def gen_mosaic(rng):
    img = make_leaf_base(rng)
    # Mottled yellow-green patches (irregular)
    for _ in range(rng.integers(15, 30)):
        y0 = rng.integers(0, IMG_SIZE - 30)
        x0 = rng.integers(0, IMG_SIZE - 30)
        h = rng.integers(10, 40)
        w = rng.integers(10, 40)
        y1 = min(y0 + h, IMG_SIZE)
        x1 = min(x0 + w, IMG_SIZE)
        img[y0:y1, x0:x1, 0] = rng.integers(180, 230)
        img[y0:y1, x0:x1, 1] = rng.integers(200, 255)
        img[y0:y1, x0:x1, 2] = rng.integers(20, 60)
    return img


def gen_powdery_mildew(rng):
    img = make_leaf_base(rng)
    # White-gray powdery patches
    add_circular_patches(img, rng, rng.integers(10, 25), (8, 25),
                         lambda r: (r.integers(210, 255), r.integers(210, 255), r.integers(210, 255)))
    return img


def gen_late_blight(rng):
    img = make_leaf_base(rng)
    # Dark irregular lesions with water-soaked edges
    add_circular_patches(img, rng, rng.integers(6, 15), (15, 40),
                         lambda r: (r.integers(30, 70), r.integers(25, 55), r.integers(15, 40)))
    # Yellowing margins
    add_circular_patches(img, rng, rng.integers(5, 10), (8, 18),
                         lambda r: (r.integers(160, 200), r.integers(160, 200), r.integers(30, 60)))
    return img


def gen_nutrient_deficiency(rng):
    """Uniform yellowing."""
    img = np.zeros((IMG_SIZE, IMG_SIZE, 3), dtype=np.uint8)
    img[:, :, 0] = rng.integers(160, 220)
    img[:, :, 1] = rng.integers(180, 240)
    img[:, :, 2] = rng.integers(30, 70)
    # slight green veins
    step = rng.integers(8, 15)
    for y in range(0, IMG_SIZE, step):
        end = min(y + 2, IMG_SIZE)
        img[y:end, :, 1] = np.clip(img[y:end, :, 1].astype(np.int16) + 30, 0, 255).astype(np.uint8)
        img[y:end, :, 0] = np.clip(img[y:end, :, 0].astype(np.int16) - 40, 0, 255).astype(np.uint8)
    return img


def gen_leaf_spot(rng):
    img = make_leaf_base(rng)
    # Many small, well-defined circular brown spots
    add_circular_patches(img, rng, rng.integers(25, 60), (2, 8),
                         lambda r: (r.integers(100, 160), r.integers(50, 90), r.integers(10, 40)))
    return img


def gen_severe_necrosis(rng):
    img = make_leaf_base(rng)
    # >50% dead brown/dark tissue
    dead_rows = rng.integers(IMG_SIZE // 3, 2 * IMG_SIZE // 3)
    img[:dead_rows, :, 0] = rng.integers(60, 100)
    img[:dead_rows, :, 1] = rng.integers(40, 70)
    img[:dead_rows, :, 2] = rng.integers(15, 40)
    # Dark patches
    add_circular_patches(img, rng, rng.integers(10, 20), (15, 40),
                         lambda r: (r.integers(30, 60), r.integers(20, 45), r.integers(5, 25)))
    return img


GENERATORS = [
    gen_healthy,
    gen_bacterial_wilt,
    gen_leaf_blight,
    gen_rust,
    gen_mosaic,
    gen_powdery_mildew,
    gen_late_blight,
    gen_nutrient_deficiency,
    gen_leaf_spot,
    gen_severe_necrosis,
]


def generate_dataset(n_per_class=200, seed=42):
    """Generate synthetic training images."""
    rng = np.random.default_rng(seed)
    images = []
    labels = []
    print(f"Generating {n_per_class} images per class ({len(CLASS_NAMES)} classes) ...")
    for cls_idx, gen_fn in enumerate(GENERATORS):
        for i in range(n_per_class):
            img = gen_fn(rng)
            # Random augmentation: flip, rotate slightly, brightness jitter
            pil = Image.fromarray(img)
            if rng.random() > 0.5:
                pil = pil.transpose(Image.FLIP_LEFT_RIGHT)
            if rng.random() > 0.5:
                pil = pil.transpose(Image.FLIP_TOP_BOTTOM)
            if rng.random() > 0.3:
                angle = rng.integers(-15, 16)
                pil = pil.rotate(angle, fillcolor=(0, 0, 0))
            # Slight blur
            if rng.random() > 0.5:
                pil = pil.filter(ImageFilter.GaussianBlur(radius=rng.uniform(0.3, 1.2)))
            arr = np.array(pil.resize((IMG_SIZE, IMG_SIZE)), dtype=np.float32) / 255.0
            images.append(arr)
            labels.append(cls_idx)
        print(f"  [{cls_idx + 1}/{len(CLASS_NAMES)}] {CLASS_NAMES[cls_idx]}: {n_per_class} images")

    images = np.array(images, dtype=np.float32)
    labels = np.array(labels, dtype=np.int32)
    # Shuffle
    perm = rng.permutation(len(images))
    return images[perm], labels[perm]


def build_model(num_classes):
    import tensorflow as tf
    base = tf.keras.applications.MobileNetV2(
        input_shape=(IMG_SIZE, IMG_SIZE, 3),
        include_top=False,
        weights="imagenet",
    )
    base.trainable = False

    model = tf.keras.Sequential([
        base,
        tf.keras.layers.GlobalAveragePooling2D(),
        tf.keras.layers.Dropout(0.3),
        tf.keras.layers.Dense(128, activation="relu"),
        tf.keras.layers.Dropout(0.2),
        tf.keras.layers.Dense(num_classes, activation="softmax"),
    ])
    model.compile(
        optimizer=tf.keras.optimizers.Adam(1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def main():
    import tensorflow as tf

    print("=" * 60)
    print("Sentinel — Offline Disease Classifier Training")
    print("=" * 60)

    # Generate data
    X, y = generate_dataset(n_per_class=120, seed=42)
    split = int(len(X) * 0.85)
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split], y[split:]
    print(f"\nTrain: {len(X_train)}, Val: {len(X_val)}")

    # Build & train
    print("\nBuilding MobileNetV2 transfer-learning model ...")
    model = build_model(len(CLASS_NAMES))
    model.summary()

    print("\nTraining ...")
    callbacks = [
        tf.keras.callbacks.EarlyStopping(patience=3, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(factor=0.5, patience=2),
    ]
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=12,
        batch_size=32,
        callbacks=callbacks,
    )

    # Save
    os.makedirs(MODEL_DIR, exist_ok=True)
    model_path = os.path.join(MODEL_DIR, "sentinel_plant_disease.keras")
    class_path = os.path.join(MODEL_DIR, "sentinel_class_names.json")
    model.save(model_path)
    with open(class_path, "w") as f:
        json.dump(CLASS_NAMES, f, indent=2)

    val_acc = max(history.history.get("val_accuracy", [0]))
    print(f"\nDone! Best val accuracy: {val_acc:.2%}")
    print(f"Model: {model_path}")
    print(f"Classes: {class_path}")


if __name__ == "__main__":
    main()
