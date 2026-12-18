import io
import math
import os
import shutil
import subprocess
from pathlib import Path

from .model_runtime import local_session

MODEL_NAME = "GPTTrace Community Forensics ViT-S"
DEFAULT_WEIGHTS = Path(__file__).resolve().parents[1] / "models" / "gpttrace-image-int8.onnx"
_MEAN = (0.4815, 0.4578, 0.4082)
_STD = (0.2686, 0.2613, 0.2758)


def _score(image, session):
    import numpy as np
    from PIL import Image, ImageOps

    image = ImageOps.exif_transpose(image).convert("RGB")
    width, height = image.size
    if min(width, height) < 32 or max(width, height) > 12 * min(width, height):
        raise ValueError("image dimensions are outside the classifier's supported range")
    resized = image.resize(tuple(round(dim * 440 / min(width, height)) for dim in image.size), Image.Resampling.BICUBIC)
    left, top = ((dim - 384) // 2 for dim in resized.size)
    pixels = np.asarray(resized.crop((left, top, left + 384, top + 384)), dtype=np.float32) / 255
    pixels = (pixels - np.asarray(_MEAN, dtype=np.float32)) / np.asarray(_STD, dtype=np.float32)
    tensor = np.ascontiguousarray(pixels.transpose(2, 0, 1)[None, ...])
    output = session.run(None, {session.get_inputs()[0].name: tensor})[0]
    if output.size != 1 or not math.isfinite(logit := float(output.item())):
        raise ValueError("unexpected classifier output")
    return 1 / (1 + math.exp(-max(-80, min(logit, 80))))


def _video_frames(path):
    duration = float(subprocess.run(
        ["ffprobe", "-v", "error", "-protocol_whitelist", "file,pipe", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, check=True, timeout=10,
    ).stdout)
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("video duration is unavailable")
    points = (0.15, 0.5, 0.85) if duration >= 2 else (0.2, 0.5)
    for fraction in points:
        time = duration * fraction
        frame = subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist", "file,pipe", "-threads", "2",
             "-ss", str(time), "-i", str(path), "-map", "0:v:0", "-frames:v", "1",
             "-vf", "scale=880:880:force_original_aspect_ratio=decrease", "-f", "image2pipe", "-vcodec", "png", "-"],
            capture_output=True, check=True, timeout=15,
        ).stdout
        if frame:
            yield round(time, 2), frame


def _verdict(scores):
    if all(score >= 0.88 for score in scores):
        return "synthetic_leaning"
    if all(score <= 0.12 for score in scores):
        return "camera_leaning"
    return "inconclusive"


def inspect_pixels(src, video=False):
    path = Path(os.environ.get("GHOSTWASH_MEDIA_MODEL", DEFAULT_WEIGHTS))
    if not path.is_file():
        return {"status": "unavailable", "reason": "Image model weights are not installed"}
    if video and not all(shutil.which(tool) for tool in ("ffmpeg", "ffprobe")):
        return {"status": "unavailable", "reason": "Video sampling requires FFmpeg and ffprobe"}
    try:
        from PIL import Image

        session = local_session(path)
        if not video:
            with Image.open(src) as image:
                if getattr(image, "n_frames", 1) > 1:
                    return {"status": "unsupported", "reason": "Animated images require video inspection"}
                score = _score(image, session)
            return {"status": "scored", "model": MODEL_NAME, "verdict": _verdict([score]), "score": round(score, 4)}

        frames = []
        for time, data in _video_frames(src):
            with Image.open(io.BytesIO(data)) as image:
                frames.append({"time": time, "score": round(_score(image, session), 4)})
        scores = [frame["score"] for frame in frames]
        if len(scores) < 2:
            return {"status": "unsupported", "reason": "Too few video frames could be sampled"}
        return {"status": "scored", "model": MODEL_NAME, "verdict": _verdict(scores), "frames": frames}
    except ImportError:
        return {"status": "unavailable", "reason": "The media classifier runtime is not installed"}
    except Exception:
        return {"status": "error", "reason": "The asset could not be scored by the image model"}
