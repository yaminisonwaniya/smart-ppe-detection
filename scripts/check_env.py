"""Report the Python, hardware and library setup used by the project."""
import platform
import sys
from importlib.metadata import PackageNotFoundError, version

PACKAGES = ["torch", "ultralytics", "opencv-python", "streamlit", "onnx", "onnxruntime", "pytest"]


def main() -> int:
    print(f"Python  : {sys.version.split()[0]}")
    print(f"Machine : {platform.system()} {platform.machine()}")
    missing = []
    for name in PACKAGES:
        try:
            print(f"{name:14}: {version(name)}")
        except PackageNotFoundError:
            missing.append(name)
    if "torch" not in missing:
        import torch
        print(f"Apple GPU (MPS): {torch.backends.mps.is_available()}")
    if missing:
        print("Missing:", ", ".join(missing))
    return 1 if missing or sys.version_info[:2] != (3, 11) else 0


if __name__ == "__main__":
    raise SystemExit(main())
