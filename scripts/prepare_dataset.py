"""Build the three-class dataset from data/raw/site_safety."""
import shutil
from pathlib import Path

import cv2
import numpy as np
import yaml

SOURCE = Path("data/raw/site_safety")
TARGET = Path("data/ppe_dataset")
REVIEW = Path("outputs/reports/review")
CLASSES = ["person", "helmet", "safety_vest"]
KEEP = {"Person": 0, "Hardhat": 1, "Safety Vest": 2}
SPLITS = ("test", "valid", "train")  # earlier splits win when images repeat
MAX_HASH_DISTANCE = 4


def remap(text, names):
    lines = []
    for line in text.splitlines():
        parts = line.split()
        if parts and names[int(parts[0])] in KEEP:
            lines.append(" ".join([str(KEEP[names[int(parts[0])]]), *parts[1:]]))
    return "".join(f"{line}\n" for line in lines)


def image_hash(picture):
    small = cv2.resize(cv2.cvtColor(picture, cv2.COLOR_BGR2GRAY), (9, 8), interpolation=cv2.INTER_AREA)
    return (small[:, 1:] > small[:, :-1]).flatten()


def draw(picture, labels):
    height, width = picture.shape[:2]
    for line in labels.splitlines():
        cls, x, y, w, h = line.split()
        x, y, w, h = float(x) * width, float(y) * height, float(w) * width, float(h) * height
        start, end = (int(x - w / 2), int(y - h / 2)), (int(x + w / 2), int(y + h / 2))
        color = [(255, 0, 0), (0, 255, 255), (0, 255, 0)][int(cls)]
        cv2.rectangle(picture, start, end, color, 2)
        cv2.putText(picture, CLASSES[int(cls)], (start[0], max(15, start[1] - 4)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
    return picture


def main():
    names = yaml.safe_load((SOURCE / "data.yaml").read_text())["names"]
    missing = set(KEEP) - set(names)
    if missing:
        raise SystemExit(f"Classes not found: {missing}")
    for folder in (TARGET, REVIEW):
        shutil.rmtree(folder, ignore_errors=True)
    REVIEW.mkdir(parents=True)

    kept = []  # (split, source name, hash)
    for split in SPLITS:
        (TARGET / split / "images").mkdir(parents=True)
        (TARGET / split / "labels").mkdir()
        saved = skipped = 0
        for image in sorted((SOURCE / split / "images").glob("*")):
            picture = cv2.imread(str(image))
            if picture is None:
                continue
            name, digest = image.stem.split(".rf.")[0], image_hash(picture)
            if any(other != split and (name == n or np.count_nonzero(digest != d) <= MAX_HASH_DISTANCE)
                   for other, n, d in kept):
                skipped += 1
                continue
            label = SOURCE / split / "labels" / f"{image.stem}.txt"
            text = remap(label.read_text() if label.exists() else "", names)
            shutil.copy2(image, TARGET / split / "images" / image.name)
            (TARGET / split / "labels" / f"{image.stem}.txt").write_text(text)
            if split != "train":
                cv2.imwrite(str(REVIEW / f"{split}_{image.stem}.jpg"), draw(picture, text))
            kept.append((split, name, digest))
            saved += 1
        print(f"{split}: kept {saved}, removed as repeats of another split {skipped}")

    config = {"train": "train/images", "val": "valid/images", "test": "test/images",
              "names": dict(enumerate(CLASSES))}
    (TARGET / "data.yaml").write_text(yaml.safe_dump(config, sort_keys=False))


if __name__ == "__main__":
    main()
