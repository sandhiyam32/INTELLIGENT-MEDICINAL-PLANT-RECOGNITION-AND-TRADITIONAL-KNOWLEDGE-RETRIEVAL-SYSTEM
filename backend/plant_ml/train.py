import argparse
import json
from pathlib import Path

from .model import build_model


IMAGE_SIZE = (224, 224)
SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def class_directories(directory):
    return sorted(
        child.name
        for child in directory.iterdir()
        if child.is_dir()
        and any(file.suffix.casefold() in SUPPORTED_IMAGE_EXTENSIONS for file in child.rglob("*") if file.is_file())
    )


def resolve_class_labels(train_dir, validation_dir, class_labels_path):
    train_classes = class_directories(train_dir)
    validation_classes = class_directories(validation_dir)
    if not train_classes:
        raise ValueError(f"No class folders with images were found in {train_dir}.")
    if train_classes != validation_classes:
        raise ValueError(
            "Training and validation folders must contain the same class directories with images. "
            f"Training: {train_classes}; validation: {validation_classes}"
        )

    if class_labels_path is None:
        return train_classes
    with class_labels_path.open("r", encoding="utf-8") as labels_file:
        labels = json.load(labels_file)
    if not isinstance(labels, list) or any(not isinstance(label, str) for label in labels):
        raise ValueError("The class-label mapping must be a JSON list of folder names in output-index order.")
    if len(labels) != len(set(labels)) or set(labels) != set(train_classes):
        raise ValueError("The class-label mapping must list every discovered class folder exactly once.")
    return labels


def parse_args():
    parser = argparse.ArgumentParser(description="Train MobileNetV2 from an existing train/val image-folder dataset.")
    parser.add_argument("--dataset-dir", required=True, type=Path, help="Directory containing train/ and val/ class folders.")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "models" / "medicinal_plants.keras")
    parser.add_argument("--class-labels", type=Path, help="Optional JSON array defining model output order.")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--learning-rate", type=float, default=0.001)
    return parser.parse_args()


def main():
    args = parse_args()
    train_dir = args.dataset_dir / "train"
    validation_dir = args.dataset_dir / "val"
    if not train_dir.is_dir() or not validation_dir.is_dir():
        raise SystemExit(
            f"Expected both '{train_dir}' and '{validation_dir}'. "
            "Pass the dataset folder containing the train/ and val/ split directories."
        )
    if args.epochs < 1 or args.batch_size < 1 or args.learning_rate <= 0:
        raise SystemExit("epochs, batch-size, and learning-rate must be positive.")

    labels = resolve_class_labels(train_dir, validation_dir, args.class_labels)
    import tensorflow as tf

    train_data = tf.keras.utils.image_dataset_from_directory(
        train_dir,
        class_names=labels,
        image_size=IMAGE_SIZE,
        batch_size=args.batch_size,
        label_mode="int",
        shuffle=True,
    )
    validation_data = tf.keras.utils.image_dataset_from_directory(
        validation_dir,
        class_names=labels,
        image_size=IMAGE_SIZE,
        batch_size=args.batch_size,
        label_mode="int",
        shuffle=False,
    )
    train_data = train_data.prefetch(tf.data.AUTOTUNE)
    validation_data = validation_data.prefetch(tf.data.AUTOTUNE)

    model = build_model(len(labels), input_shape=(*IMAGE_SIZE, 3))
    model.optimizer.learning_rate.assign(args.learning_rate)
    model.fit(
        train_data,
        validation_data=validation_data,
        epochs=args.epochs,
        callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=3, restore_best_weights=True)],
    )

    base_model = model.get_layer("mobilenetv2_1.00_224")
    base_model.trainable = True
    for layer in base_model.layers[:-30]:
        layer.trainable = False
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=args.learning_rate * 0.1),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.fit(
        train_data,
        validation_data=validation_data,
        epochs=max(3, args.epochs // 3),
        callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=2, restore_best_weights=True)],
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    model.save(args.output)
    labels_path = args.output.with_suffix(".labels.json")
    labels_path.write_text(json.dumps(labels, indent=2) + "\n", encoding="utf-8")
    print(f"Saved model: {args.output}")
    print(f"Saved ordered class labels: {labels_path}")
    print(f"Class order: {', '.join(labels)}")


if __name__ == "__main__":
    main()
