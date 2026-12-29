# Herbarium — medicinal plant recognition core

This workspace contains a single-page React uploader, a Django REST API backed by SQLite, and a MobileNetV2 training/inference package. No plant records or predictions are prefilled. The app deliberately keeps identification disabled until trained model weights and their matching class-label file exist.

## Dataset inspection and labels

The existing dataset is already arranged for a folder-based image classifier:

```text
plants_10/
  leaf/
    train/<class-name>/*.jpg
    val/<class-name>/*.jpg
    test/<class-name>/*.jpg
  whole_plant/
    train/<class-name>/*.jpg
    val/<class-name>/*.jpg
    test/<class-name>/*.jpg
```

I inspected `plants_10/leaf`. Its `train` and `val` folders each contain the same 10 class directories. The classes are extracted from the immediate subdirectory names, sorted alphabetically (the same convention used by Keras `image_dataset_from_directory`): `Aloevera`, `Amla`, `Betel`, `Curry`, `Hibiscus`, `Mint`, `Neem`, `Nelavembu`, `Thumbe`, `Tulsi`. The existing summary reports 828 training and 175 validation leaf images across those classes. This structure is ready for the supplied trainer; no dataset conversion is needed. The trainer does not use `test/` while training.

If preparing another dataset, use one folder per class inside both `train/` and `val/`, with matching folder names and supported images (`.jpg`, `.jpeg`, `.png`, `.webp`). Class names become the model output labels; optional `--class-labels` JSON can specify a different output order, but must list every class folder exactly once. Example:

```json
["Aloevera", "Amla", "Betel"]
```

The trainer writes this ordered label list beside the model as `medicinal_plants.labels.json`. For a dataset that is not already split, prepare explicit train and validation subsets first; do not point the trainer at a folder of mixed classes.

The existing `plant_list.xlsx` contains no plant details to seed into SQLite, so the information table starts empty until curated records are added.

## Important files

- `frontend/src/App.jsx`, `frontend/src/styles.css` — responsive image upload, preview, model status, and real API results.
- `backend/plants/models.py` — curated plant information schema; add verified records through Django shell or a future content workflow.
- `backend/plants/views.py`, `backend/plants/retrieval.py` — image API, confidence handling, and separate database lookup.
- `backend/plant_ml/model.py` — configurable MobileNetV2 transfer-learning architecture with ImageNet weights.
- `backend/plant_ml/preprocessing.py`, `backend/plant_ml/predict.py` — inference preprocessing and model loading/prediction.
- `backend/plant_ml/train.py` — future training entry point; it is not run during setup.
- `backend/plant_ml/class_labels.example.json` — optional output-order mapping for the inspected leaf dataset.
- `plants_10/leaf` — existing dataset. The original source and `prepare_dataset.py` are left untouched.

## Install and run

Use Python 3.10–3.13 and Node.js 20 or newer. TensorFlow installation can take time and may depend on the platform; it is needed for training/inference, but not for running Django while the model is untrained.

In PowerShell, from `D:\project`:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
python backend\manage.py migrate
python backend\manage.py runserver 127.0.0.1:8000
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5174`. Vite proxies `/api` requests to Django at `http://127.0.0.1:8010`. The API accepts multipart form data with the field name `image` at `POST /api/identify/`. `GET /api/identify/` reports whether model and labels are installed.

The API rejects non-image uploads, files over 10 MB, and images over its pixel limit. Predictions under the configurable `PLANT_CONFIDENCE_THRESHOLD` (default `0.55`) return a low-confidence status without plant information. Confident labels without a matching database row return `information_unavailable`; the app never fills missing botanical facts with placeholders.

## Train later

After confirming the dataset split and installing TensorFlow, run from `D:\project`:

```powershell
python -m backend.plant_ml.train --dataset-dir plants_10\leaf --epochs 10
```

Alternatively, run from `backend` as `python -m plant_ml.train --dataset-dir ..\plants_10\leaf --epochs 10`. Training is intentionally not run as part of this setup. By default, the trained model and ordered class labels are saved under `backend\models`; the backend becomes available when both files exist.

## Add plant information

Run this from the activated environment after migrations:

```powershell
python backend\manage.py shell
```

Create `plants.models.MedicinalPlant` records with `class_label` exactly matching the trained model label, plus verified botanical content. `common_names` is a JSON list. Leave unknown fields blank rather than adding unverified medical claims.
