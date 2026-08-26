"""Guardado de modelos sin archivos temporales opacos de Keras."""

from __future__ import annotations

from pathlib import Path


MODEL_JSON = "model.json"
MODEL_WEIGHTS = "model.weights.h5"


def save_model_bundle(model, out_dir: Path) -> None:
    """Guarda arquitectura JSON y pesos HDF5 de forma portable y directa."""
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / MODEL_JSON).write_text(model.to_json(), encoding="utf-8")
    model.save_weights(out_dir / MODEL_WEIGHTS)


def load_model_bundle(model_dir: Path):
    """Reconstruye un modelo para inferencia a partir del bundle guardado."""
    from tensorflow import keras

    json_path = model_dir / MODEL_JSON
    weights_path = model_dir / MODEL_WEIGHTS
    if not json_path.is_file() or not weights_path.is_file():
        raise FileNotFoundError(f"Bundle de modelo incompleto en {model_dir}")
    model = keras.models.model_from_json(json_path.read_text(encoding="utf-8"))
    model.load_weights(weights_path)
    return model
