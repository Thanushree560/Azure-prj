"""
Azure Machine Learning Training Script — MobileNetV2 12-Class Crop Disease Classifier.

Trains a TensorFlow/Keras MobileNetV2 transfer-learning model on the PlantVillage dataset
filtered to Tomato (5 classes), Potato (3 classes), and Corn/Maize (4 classes).

Usage (Local or Azure ML Compute Cluster):
    python azure_ml/train_mobilenetv2.py --data_dir ./data/plantvillage --output_dir ./outputs/model --epochs 12
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import tensorflow as tf
from sklearn.metrics import classification_report
from sklearn.utils.class_weight import compute_class_weight

SUPPORTED_CLASSES = [
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Bacterial_spot",
    "Tomato___Leaf_mold",
    "Tomato___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Corn___Common_rust",
    "Corn___Northern_Leaf_Blight",
    "Corn___Cercospora_leaf_spot",
    "Corn___healthy",
]


def build_mobilenetv2_model(num_classes: int, img_size: int = 224) -> tf.keras.Model:
    """Create MobileNetV2 transfer-learning classifier with augmentation head."""
    data_augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal_and_vertical"),
            tf.keras.layers.RandomRotation(0.2),
            tf.keras.layers.RandomZoom(0.15),
            tf.keras.layers.RandomContrast(0.15),
        ],
        name="field_augmentation",
    )

    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(img_size, img_size, 3),
        include_top=False,
        weights="imagenet",
    )
    base_model.trainable = False

    inputs = tf.keras.Input(shape=(img_size, img_size, 3), name="leaf_image")
    x = data_augmentation(inputs)
    x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
    x = base_model(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(0.3)(x)
    x = tf.keras.layers.Dense(192, activation="relu")(x)
    x = tf.keras.layers.Dropout(0.2)(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="disease_probs")(x)

    model = tf.keras.Model(inputs, outputs, name="AgriVision_MobileNetV2")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def train(data_dir: Path, output_dir: Path, epochs: int, fine_tune_epochs: int, batch_size: int) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    img_size = (224, 224)

    train_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        class_names=SUPPORTED_CLASSES,
        validation_split=0.2,
        subset="training",
        seed=42,
        image_size=img_size,
        batch_size=batch_size,
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        class_names=SUPPORTED_CLASSES,
        validation_split=0.2,
        subset="validation",
        seed=42,
        image_size=img_size,
        batch_size=batch_size,
    )

    # Compute class weights to handle class imbalance across PlantVillage folders
    labels = np.concatenate([y.numpy() for _, y in train_ds], axis=0)
    weights = compute_class_weight("balanced", classes=np.arange(len(SUPPORTED_CLASSES)), y=labels)
    class_weights = dict(enumerate(weights))

    autotune = tf.data.AUTOTUNE
    train_ds = train_ds.prefetch(autotune)
    val_ds = val_ds.prefetch(autotune)

    model = build_mobilenetv2_model(num_classes=len(SUPPORTED_CLASSES))

    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True),
        tf.keras.callbacks.ModelCheckpoint(str(output_dir / "best_weights.keras"), save_best_only=True),
    ]

    print("Stage 1: Training classification head...")
    model.fit(train_ds, validation_data=val_ds, epochs=epochs, class_weight=class_weights, callbacks=callbacks)

    # Stage 2: Fine-tune top MobileNetV2 blocks for field robustness
    base_model = model.get_layer("mobilenetv2_1.00_224")
    base_model.trainable = True
    for layer in base_model.layers[:-35]:
        layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    print("Stage 2: Fine-tuning top backbone layers...")
    model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=fine_tune_epochs,
        class_weight=class_weights,
        callbacks=callbacks,
    )

    # Evaluate validation set
    y_true = np.concatenate([y.numpy() for _, y in val_ds], axis=0)
    y_prob = model.predict(val_ds)
    y_pred = np.argmax(y_prob, axis=1)
    report = classification_report(y_true, y_pred, target_names=SUPPORTED_CLASSES, output_dict=True)

    saved_model_dir = output_dir / "saved_model"
    model.export(str(saved_model_dir))
    (output_dir / "class_names.json").write_text(json.dumps(SUPPORTED_CLASSES, indent=2), encoding="utf-8")
    (output_dir / "evaluation_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Training complete. Model exported to {saved_model_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", type=Path, required=True, help="Path to PlantVillage directory")
    parser.add_argument("--output_dir", type=Path, default=Path("./outputs/model"))
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--fine_tune_epochs", type=int, default=5)
    parser.add_argument("--batch_size", type=int, default=32)
    args = parser.parse_args()
    train(args.data_dir, args.output_dir, args.epochs, args.fine_tune_epochs, args.batch_size)
