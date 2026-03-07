"""
Sentinel Agent — Plant Disease Detection Model Training
Uses the PlantVillage dataset from HuggingFace with MobileNetV2 transfer learning.

Produces:
    ../models/sentinel_plant_disease.keras   — trained model
    ../models/sentinel_class_names.json      — ordered class label list

Usage:
    python train_sentinel.py                    # full training (all 38 classes)
    python train_sentinel.py --subset           # Uganda-relevant subset only (faster)
    python train_sentinel.py --epochs 10        # custom epoch count
"""

import os, sys, json, argparse
import numpy as np

# ── Config ──────────────────────────────────────────────────────────
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
DEFAULT_EPOCHS = 8

# Classes relevant to Ugandan agriculture (subset mode)
UGANDA_CLASSES = [
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight",
    "Corn_(maize)___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Squash___Powdery_mildew",
]

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models")


# ── Helpers ─────────────────────────────────────────────────────────
def load_plantvillage(subset_only: bool):
    """Download PlantVillage via HuggingFace datasets and return (dataset, class_names)."""
    from datasets import load_dataset

    print("Downloading PlantVillage dataset from HuggingFace ... (first run may take a while)")
    ds = load_dataset("gianlab/plantvillage", split="train")
    print(f"  Total examples: {len(ds)}")

    # Build label -> class name mapping
    label_names = ds.features["label"].names
    print(f"  Classes: {len(label_names)}")

    if subset_only:
        keep_ids = {i for i, name in enumerate(label_names) if name in UGANDA_CLASSES}
        if not keep_ids:
            keep_ids = {i for i, name in enumerate(label_names)
                        if any(name.startswith(p.split("___")[0]) for p in UGANDA_CLASSES)}
        ds = ds.filter(lambda ex: ex["label"] in keep_ids)
        old_to_new = {old: new for new, old in enumerate(sorted(keep_ids))}
        label_names = [label_names[old] for old in sorted(keep_ids)]
        ds = ds.map(lambda ex: {"label": old_to_new[ex["label"]]})
        print(f"  Subset: {len(ds)} examples, {len(label_names)} classes")

    return ds, label_names


def ds_to_tf(ds, label_names, val_split=0.15):
    """Convert HF dataset to TF train/val datasets."""
    import tensorflow as tf
    from PIL import Image
    import io

    num_classes = len(label_names)
    ds_shuffled = ds.shuffle(seed=42)
    split_idx = int(len(ds_shuffled) * (1 - val_split))

    def make_tf_dataset(hf_ds):
        def gen():
            for ex in hf_ds:
                img = ex["image"]
                if not isinstance(img, Image.Image):
                    img = Image.open(io.BytesIO(img))
                img = img.convert("RGB").resize(IMG_SIZE)
                arr = np.array(img, dtype=np.float32) / 255.0
                yield arr, ex["label"]

        return (
            tf.data.Dataset.from_generator(
                gen,
                output_signature=(
                    tf.TensorSpec(shape=(IMG_SIZE[0], IMG_SIZE[1], 3), dtype=tf.float32),
                    tf.TensorSpec(shape=(), dtype=tf.int32),
                ),
            )
            .batch(BATCH_SIZE)
            .prefetch(tf.data.AUTOTUNE)
        )

    train_ds = make_tf_dataset(ds_shuffled.select(range(split_idx)))
    val_ds = make_tf_dataset(ds_shuffled.select(range(split_idx, len(ds_shuffled))))
    print(f"  Train batches: {split_idx // BATCH_SIZE}, Val batches: {(len(ds_shuffled) - split_idx) // BATCH_SIZE}")
    return train_ds, val_ds, num_classes


def build_model(num_classes: int):
    """MobileNetV2 transfer-learning model."""
    import tensorflow as tf

    base = tf.keras.applications.MobileNetV2(
        input_shape=(IMG_SIZE[0], IMG_SIZE[1], 3),
        include_top=False,
        weights="imagenet",
    )
    base.trainable = False  # freeze base for fast transfer learning

    model = tf.keras.Sequential([
        base,
        tf.keras.layers.GlobalAveragePooling2D(),
        tf.keras.layers.Dropout(0.3),
        tf.keras.layers.Dense(256, activation="relu"),
        tf.keras.layers.Dropout(0.2),
        tf.keras.layers.Dense(num_classes, activation="softmax"),
    ])
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.summary()
    return model


def train(args):
    import tensorflow as tf

    print("=" * 60)
    print("Sentinel Plant Disease Model - Training")
    print("=" * 60)

    ds, class_names = load_plantvillage(subset_only=args.subset)
    train_ds, val_ds, num_classes = ds_to_tf(ds, class_names)

    print("\nBuilding MobileNetV2 transfer-learning model ...")
    model = build_model(num_classes)

    print(f"\nTraining for {args.epochs} epochs ...")
    callbacks = [
        tf.keras.callbacks.EarlyStopping(patience=3, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(factor=0.5, patience=2),
    ]
    history = model.fit(train_ds, validation_data=val_ds, epochs=args.epochs, callbacks=callbacks)

    os.makedirs(MODEL_DIR, exist_ok=True)
    model_path = os.path.join(MODEL_DIR, "sentinel_plant_disease.keras")
    class_path = os.path.join(MODEL_DIR, "sentinel_class_names.json")
    model.save(model_path)
    with open(class_path, "w") as f:
        json.dump(class_names, f, indent=2)

    val_acc = max(history.history.get("val_accuracy", [0]))
    print(f"\nDone! Val accuracy: {val_acc:.2%}")
    print(f"Model saved to: {model_path}")
    print(f"Classes saved to: {class_path}")
    return model_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Sentinel plant disease model")
    parser.add_argument("--epochs", type=int, default=DEFAULT_EPOCHS, help="Training epochs")
    parser.add_argument("--subset", action="store_true", help="Train on Uganda-relevant crops only (faster)")
    args = parser.parse_args()
    train(args)
