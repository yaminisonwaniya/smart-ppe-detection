# Smart PPE Detection System

Detects people, safety helmets and safety vests in images and uploaded videos, and flags potential PPE issues for human review.

**Status:** Day 1, project setup. No model has been trained yet.

## Setup on macOS (Apple Silicon)

1. Check your chip: `uname -m` should print `arm64`.
2. Install Homebrew from https://brew.sh if `brew --version` fails.
3. Install the tools: `brew install python@3.11 git`
4. In Terminal, go to this folder and run:

       bash setup.sh

5. Activate the environment in each new Terminal window:

       source .venv/bin/activate

In VS Code, open this folder, press Cmd+Shift+P, choose "Python: Select Interpreter" and pick `.venv`.

Intel Macs are not supported by this script.

## Test

    python -m pytest

## Verification status

- Smoke tests: pass on macOS (Apple Silicon, Python 3.11.18).
- Dependencies: installed on macOS; versions in requirements-lock.txt.
- `setup.sh`: runs successfully on macOS.

## Linux notes

The project needs no Linux-specific commands or system packages on a Mac. `apt` and `sudo` are not used.
A later hosted demo would run on Linux and may need `opencv-python-headless` or extra system packages.

## License

AGPL-3.0 (see LICENSE). Datasets and model weights keep their own terms.
