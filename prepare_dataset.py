r"""Prepare two medicinal-plant image datasets for CNN training.

Edit LEAF_DATASET and WHOLE_PLANT_DATASET below if your folders are elsewhere,
then run: python D:\project\prepare_dataset.py
"""

import csv
import hashlib
import os
import random
import shutil
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    print("Pillow is missing; attempting to install it with pip...")
    if os.system("py -m pip install Pillow") != 0:
        raise SystemExit("Pillow installation failed. Install it with: py -m pip install Pillow")
    from PIL import Image, ImageOps


LEAF_DATASET = Path(r"D:\project\archive\Indian Medicinal Leaves Image Datasets\Medicinal Leaf dataset")
WHOLE_PLANT_DATASET = Path(r"D:\project\archive\Indian Medicinal Leaves Image Datasets\Medicinal plant dataset")
OUTPUT = Path(r"D:\project\plants_10")
PLANTS = ["Tulsi", "Neem", "Nelavembu", "Aloevera", "Amla", "Mint", "Curry", "Betel", "Hibiscus", "Thumbe"]
VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
VALID_FORMATS = {"JPEG", "PNG", "WEBP"}
SEED = 42
APPROVED_WHOLE_PLANT_MATCHES = {"Tulsi": "Tulasi", "Curry": "Curry_Leaf"}


def key(name):
    """Case insensitive and tolerant of spaces, underscores, and hyphens."""
    return "".join(char.casefold() for char in name if char.isalnum())


def edit_distance(a, b):
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def ask_dataset_path(label, current):
    path = current
    while not path.is_dir():
        print(f"{label} folder not found: {path}")
        answer = input(f"Enter the {label} dataset folder path (or press Enter to mark it unavailable): ").strip().strip('"')
        if not answer:
            return None
        path = Path(answer)
    return path


def find_class_folders(dataset_path, label, approved_matches=None):
    folders = [p for p in dataset_path.iterdir() if p.is_dir()]
    by_key = {}
    for folder in folders:
        by_key.setdefault(key(folder.name), []).append(folder)
    resolved = {}
    approved_matches = approved_matches or {}
    for plant in PLANTS:
        approved_name = approved_matches.get(plant)
        if approved_name:
            approved = [p for p in folders if key(p.name) == key(approved_name)]
            if len(approved) == 1:
                print(f"{label}: using approved match for {plant}: {approved[0].name}")
                resolved[plant] = approved[0]
            else:
                print(f"{label}: approved match {approved_name!r} for {plant} was not found; marking missing.")
                resolved[plant] = None
            continue
        exact = by_key.get(key(plant), [])
        if len(exact) == 1:
            resolved[plant] = exact[0]
            continue
        if len(exact) > 1:
            print(f"{label}: multiple exact folder matches for {plant}: {', '.join(p.name for p in exact)}")
            chosen = input("Type the folder name to use, or press Enter to mark missing: ").strip()
            resolved[plant] = next((p for p in exact if p.name == chosen), None)
            continue

        target = key(plant)
        ranked = sorted(
            ((edit_distance(target, key(folder.name)), folder.name, folder) for folder in folders),
            key=lambda row: (row[0], row[1].casefold()),
        )
        best_distance = ranked[0][0] if ranked else 999
        candidates = [row for row in ranked if row[0] == best_distance]
        # Only propose genuinely close spellings; unrelated names remain missing.
        if candidates and best_distance <= max(1, len(target) // 3):
            names = ", ".join(row[1] for row in candidates)
            print(f"{label}: no exact folder for {plant}; closest candidate(s): {names}")
            answer = input(f"Use a candidate for {plant}? Type its exact folder name, or press Enter to skip: ").strip()
            resolved[plant] = next((row[2] for row in candidates if row[1] == answer), None)
        else:
            resolved[plant] = None
    return resolved


def split_sizes(count):
    train = int(count * 0.70)
    val = int(count * 0.15)
    return train, val, count - train - val


def process_class(dataset_label, plant, source_folder, output_root, skipped_writer, rng):
    if source_folder is None:
        return {"dataset": dataset_label, "plant": plant, "status": "missing", "total_found": 0,
                "corrupted_skipped": 0, "duplicates_removed": 0, "usable": 0,
                "train": 0, "val": 0, "test": 0}

    candidates = sorted((p for p in source_folder.rglob("*") if p.is_file()), key=lambda p: str(p).casefold())
    total_found = len(candidates)
    corrupted = 0
    duplicates = 0
    usable = []
    hashes = set()

    for path in candidates:
        relpath = str(path.relative_to(source_folder))
        if path.suffix.casefold() not in VALID_EXTENSIONS:
            corrupted += 1
            skipped_writer.writerow([dataset_label, plant, "skipped: unsupported extension", str(path)])
            continue
        try:
            with Image.open(path) as image:
                if image.format not in VALID_FORMATS:
                    raise ValueError(f"content format {image.format!r} does not match allowed formats")
                image.verify()
            with Image.open(path) as image:
                image.load()
        except Exception as exc:
            corrupted += 1
            skipped_writer.writerow([dataset_label, plant, f"skipped: invalid/unreadable image ({exc})", str(path)])
            continue

        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in hashes:
            duplicates += 1
            skipped_writer.writerow([dataset_label, plant, "removed: exact duplicate hash", str(path)])
            continue
        hashes.add(digest)
        usable.append(path)

    rng.shuffle(usable)
    n_train, n_val, n_test = split_sizes(len(usable))
    assignments = {
        "train": usable[:n_train],
        "val": usable[n_train:n_train + n_val],
        "test": usable[n_train + n_val:],
    }
    clean_prefix = key(plant)
    for split, paths in assignments.items():
        dest = output_root / split / plant
        dest.mkdir(parents=True, exist_ok=True)
        for index, source in enumerate(paths, 1):
            with Image.open(source) as image:
                image = ImageOps.exif_transpose(image).convert("RGB")
                image = ImageOps.pad(image, (224, 224), method=Image.Resampling.LANCZOS, color=(0, 0, 0), centering=(0.5, 0.5))
                image.save(dest / f"{clean_prefix}_{index:04d}.jpg", format="JPEG", quality=95)

    return {"dataset": dataset_label, "plant": plant, "status": "ok", "total_found": total_found,
            "corrupted_skipped": corrupted, "duplicates_removed": duplicates, "usable": len(usable),
            "train": n_train, "val": n_val, "test": n_test}


def main():
    leaf_path = ask_dataset_path("leaf", LEAF_DATASET)
    whole_path = ask_dataset_path("whole plant", WHOLE_PLANT_DATASET)
    leaf_map = find_class_folders(leaf_path, "leaf") if leaf_path else {plant: None for plant in PLANTS}
    whole_map = find_class_folders(whole_path, "whole plant", APPROVED_WHOLE_PLANT_MATCHES) if whole_path else {plant: None for plant in PLANTS}

    if OUTPUT.exists():
        answer = input(f"Output folder already exists: {OUTPUT}\nDelete it and rebuild? Type YES to continue: ").strip()
        if answer != "YES":
            print("Cancelled; existing output was left untouched.")
            return
        shutil.rmtree(OUTPUT)

    rows = []
    rng = random.Random(SEED)
    summary_path = OUTPUT / "summary.csv"
    skipped_path = OUTPUT / "skipped_files.txt"
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with skipped_path.open("w", encoding="utf-8", newline="") as log_file:
        writer = csv.writer(log_file)
        writer.writerow(["dataset", "plant", "action_and_reason", "source_file"])
        for plant in PLANTS:
            rows.append(process_class("leaf", plant, leaf_map.get(plant), OUTPUT / "leaf", writer, rng))
            rows.append(process_class("whole_plant", plant, whole_map.get(plant), OUTPUT / "whole_plant", writer, rng))

    fields = ["dataset", "plant", "status", "total_found", "corrupted_skipped", "duplicates_removed", "usable", "train", "val", "test"]
    with summary_path.open("w", encoding="utf-8-sig", newline="") as report:
        writer = csv.DictWriter(report, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print("\nDataset     Plant       Status   Found  Corrupt  Duplicates  Usable  Train  Val  Test")
    print("-" * 88)
    for row in rows:
        print(f"{row['dataset']:<11} {row['plant']:<11} {row['status']:<8} {row['total_found']:>5}  {row['corrupted_skipped']:>7}  {row['duplicates_removed']:>10}  {row['usable']:>6}  {row['train']:>5}  {row['val']:>3}  {row['test']:>4}")

    print("\nClasses with fewer than 50 usable images:")
    small = [r for r in rows if r["status"] == "ok" and r["usable"] < 50]
    print("  " + (", ".join(f"{r['dataset']}/{r['plant']} ({r['usable']})" for r in small) if small else "  none"))
    for dataset in ("leaf", "whole_plant"):
        sizes = [r["usable"] for r in rows if r["dataset"] == dataset and r["status"] == "ok" and r["usable"] > 0]
        if sizes and max(sizes) > 3 * min(sizes):
            print(f"Class imbalance warning ({dataset}): largest class {max(sizes)} is more than 3x smallest class {min(sizes)}.")
        elif sizes:
            print(f"Class imbalance check ({dataset}): none; largest class is at most 3x smallest class.")
        else:
            print(f"Class imbalance check ({dataset}): unavailable; no usable matched classes.")
    print(f"\nSaved: {summary_path}")
    print(f"Saved: {skipped_path}")


if __name__ == "__main__":
    main()
