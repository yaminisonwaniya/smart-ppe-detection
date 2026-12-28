"""Audit a YOLO-format export. Usage: python scripts/audit_dataset.py data/raw/NAME"""
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import numpy as np
import yaml

IMAGE_TYPES = {".jpg", ".jpeg", ".png"}


def source_name(path: Path) -> str:
    """Roboflow names copies 'photo_jpg.rf.<hash>.jpg'; keep the original part."""
    return path.stem.split(".rf.")[0]


def read_boxes(label: Path, class_count: int):
    boxes, bad = [], 0
    if not label.exists():
        return boxes, bad
    for line in label.read_text().splitlines():
        try:
            cls, x, y, w, h = line.split()
            cls, values = int(cls), [float(v) for v in (x, y, w, h)]
            if not (0 <= cls < class_count and all(0 <= v <= 1 for v in values)
                    and values[2] > 0 and values[3] > 0):
                raise ValueError
            boxes.append((cls, *values))
        except ValueError:
            bad += 1
    return boxes, bad


def main(root: Path) -> None:
    names = yaml.safe_load((root / "data.yaml").read_text())["names"]
    if isinstance(names, dict):
        names = [names[i] for i in sorted(names)]
    splits_of, samples = defaultdict(set), []
    for split in ("train", "valid", "test"):
        images = [p for p in (root / split / "images").glob("*") if p.suffix.lower() in IMAGE_TYPES]
        counts, bad = Counter(), 0
        for image in images:
            splits_of[source_name(image)].add(split)
            boxes, errors = read_boxes(root / split / "labels" / f"{image.stem}.txt", len(names))
            bad += errors
            counts.update(box[0] for box in boxes)
            samples.append((image, boxes))
        unique = len({source_name(p) for p in images})
        print(f"\n{split}: {len(images)} images, {unique} unique sources, {bad} bad label lines")
        for index, name in enumerate(names):
            print(f"  {name:20} {counts[index]}")
    leaked = sum(len(s) > 1 for s in splits_of.values())
    print(f"\nTotal unique sources: {len(splits_of)}; sources in more than one split: {leaked}")
    if not samples:
        raise SystemExit("No images found. Check the folder path.")

    tiles = []
    for image, boxes in random.Random(0).sample(samples, min(12, len(samples))):
        picture = cv2.resize(cv2.imread(str(image)), (400, 400))
        for cls, x, y, w, h in boxes:
            start = (int((x - w / 2) * 400), int((y - h / 2) * 400))
            end = (int((x + w / 2) * 400), int((y + h / 2) * 400))
            cv2.rectangle(picture, start, end, (0, 255, 0), 2)
            cv2.putText(picture, names[cls], (start[0], max(12, start[1] - 3)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
        tiles.append(picture)
    tiles += [np.zeros((400, 400, 3), np.uint8)] * (12 - len(tiles))
    output = Path("outputs/reports") / f"samples_{root.name}.jpg"
    output.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output), np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, 12, 4)]))
    print(f"Sample grid saved to {output}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
