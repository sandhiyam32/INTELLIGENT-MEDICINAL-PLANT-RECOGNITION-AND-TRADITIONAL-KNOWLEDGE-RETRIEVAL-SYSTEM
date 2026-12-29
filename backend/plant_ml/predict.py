import json
from pathlib import Path
from threading import Lock

import numpy as np

from .preprocessing import preprocess_image


class ModelUnavailableError(Exception):
    pass


_model_cache = {}
_model_lock = Lock()


def is_model_ready(model_path, labels_path):
    return Path(model_path).is_file() and Path(labels_path).is_file()


def _load_model(model_path, labels_path):
    model_path = Path(model_path)
    labels_path = Path(labels_path)
    if not is_model_ready(model_path, labels_path):
        raise ModelUnavailableError("Model or class-label file is missing.")

    cache_key = (str(model_path.resolve()), model_path.stat().st_mtime, str(labels_path.resolve()), labels_path.stat().st_mtime)
    with _model_lock:
        if cache_key in _model_cache:
            return _model_cache[cache_key]
        try:
            import tensorflow as tf

            with labels_path.open("r", encoding="utf-8") as labels_file:
                labels = json.load(labels_file)
            if not isinstance(labels, list) or not labels or any(not isinstance(label, str) or not label for label in labels):
                raise ValueError("Class labels must be a non-empty JSON list of strings.")
            if len(set(labels)) != len(labels):
                raise ValueError("Class labels must be unique.")

            model = tf.keras.models.load_model(model_path, compile=False)
            if model.output_shape[-1] != len(labels):
                raise ValueError("The number of saved class labels does not match the model output.")
        except Exception as error:
            raise ModelUnavailableError(str(error)) from error

        _model_cache.clear()
        _model_cache[cache_key] = (model, labels)
        return model, labels


def predict_image(image_file, model_path, labels_path):
    model, labels = _load_model(model_path, labels_path)
    image_file.seek(0)
    probabilities = np.asarray(model.predict(preprocess_image(image_file), verbose=0))[0]
    if probabilities.ndim != 1 or len(probabilities) != len(labels):
        raise ModelUnavailableError("Model output does not match the configured class labels.")
    index = int(np.argmax(probabilities))
    return labels[index], float(probabilities[index])
