"""Checks on the prepared dataset. Skipped where the data is not present, such as a fresh clone."""
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parents[1] / "data/ppe_dataset"
SPLITS = ("train", "valid", "test")
pytestmark = pytest.mark.skipif(not DATA.exists(), reason="dataset not downloaded")


def sources(split):
    return {p.stem.split(".rf.")[0] for p in (DATA / split / "images").iterdir()}


@pytest.mark.parametrize("split", SPLITS)
def test_every_image_has_valid_labels(split):
    images = list((DATA / split / "images").iterdir())
    assert images
    for image in images:
        label = DATA / split / "labels" / f"{image.stem}.txt"
        for line in label.read_text().splitlines():
            cls, *box = line.split()
            assert cls in {"0", "1", "2"}, label
            assert len(box) == 4 and all(0 <= float(v) <= 1 for v in box), label


def test_no_source_is_shared_between_splits():
    for first, second in (("train", "valid"), ("train", "test"), ("valid", "test")):
        assert not sources(first) & sources(second)
