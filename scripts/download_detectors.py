import argparse
import hashlib
import tempfile
from pathlib import Path
from urllib.request import urlopen

from core.media import DEFAULT_WEIGHTS
from core.text_model import DEFAULT_MODEL_DIR


_IMAGE_SOURCE = "https://huggingface.co/nakas/gpttrace-cf-vit-ft-v1/resolve/207a51024ecfba7c6c1e5839cb3fdf80dc4b8ac1"
_TEXT_SOURCE = "https://huggingface.co/Coldstack/coldvoice-check-browser-v2/resolve/2f379c616e7540e13db385c77c0d13e1afdc8c4e"
_ARTIFACTS = {
    "media": (
        (DEFAULT_WEIGHTS, f"{_IMAGE_SOURCE}/onnx/model_int8.onnx", "9eeafb1e166965d02071f276effe2e054162908e9ff2896fd557a6768ca5e452"),
    ),
    "text": (
        (DEFAULT_MODEL_DIR / "model.onnx", f"{_TEXT_SOURCE}/onnx/model_quantized.onnx", "5064ce88341a728d96170d1b9c76172088acbdae39b87e9da281a3225fac53f4"),
        (DEFAULT_MODEL_DIR / "tokenizer.json", f"{_TEXT_SOURCE}/tokenizer.json", "91f1def9b9391fdabe028cd3f3fcc4efd34e5d1f08c3bf2de513ebb5911a1854"),
    ),
}


def download(destination, source, expected):
    if destination.is_file():
        with destination.open("rb") as existing:
            if hashlib.file_digest(existing, "sha256").hexdigest() == expected:
                print(f"Ready at {destination}")
                return

    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as directory:
        candidate = Path(directory) / destination.name
        checksum = hashlib.sha256()
        with urlopen(source, timeout=90) as response, candidate.open("wb") as out:
            for chunk in iter(lambda: response.read(1024 * 1024), b""):
                checksum.update(chunk)
                out.write(chunk)
        if checksum.hexdigest() != expected:
            raise ValueError(f"checksum did not match for {destination.name}")
        candidate.replace(destination)
    print(f"Ready at {destination}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=("all", "media", "text"), default="all", nargs="?")
    kind = parser.parse_args().kind
    for key, artifacts in _ARTIFACTS.items():
        if kind in {"all", key}:
            for artifact in artifacts:
                download(*artifact)


if __name__ == "__main__":
    main()
