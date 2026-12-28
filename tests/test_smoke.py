from pathlib import Path

import yaml

import src

ROOT = Path(__file__).resolve().parents[1]


def test_package_imports():
    assert src is not None


def test_classes_match_the_plan():
    settings = yaml.safe_load((ROOT / "config/settings.yaml").read_text())
    assert settings["classes"] == {0: "person", 1: "helmet", 2: "safety_vest"}
