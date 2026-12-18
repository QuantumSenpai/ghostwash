import math
import os
import re
from functools import lru_cache
from pathlib import Path

from .model_runtime import local_session


MODEL_NAME = "ColdVoice Check v2"
DEFAULT_MODEL_DIR = Path(__file__).resolve().parents[1] / "models" / "coldvoice-text"
_WORDS = re.compile(r"\S+")
_MIN_WORDS = 65
_CHUNK_WORDS = 200
_MAX_SEGMENTS = 8
_TEMPERATURE = 4.721402
_LOW, _HIGH = 0.25, 0.962532


@lru_cache(maxsize=1)
def _tokenizer(path):
    from tokenizers import Tokenizer

    tokenizer = Tokenizer.from_file(str(path))
    tokenizer.enable_truncation(max_length=512)
    return tokenizer


def _segments(units):
    words = [word.group() for unit in units for word in _WORDS.finditer(unit)]
    if len(words) < _MIN_WORDS:
        return [], 0
    total = math.ceil(len(words) / _CHUNK_WORDS)
    # Equal-length windows keep the final section in the sample without a short tail.
    indexes = range(total) if total <= _MAX_SEGMENTS else (
        round(i * (total - 1) / (_MAX_SEGMENTS - 1)) for i in range(_MAX_SEGMENTS)
    )
    return [(i + 1, " ".join(words[i * len(words) // total:(i + 1) * len(words) // total])) for i in indexes], total


def _verdict(scores):
    if all(score >= _HIGH for score in scores):
        return "ai_leaning"
    if all(score < _LOW for score in scores):
        return "human_leaning"
    return "inconclusive"


def inspect_writing(units):
    segments, total = _segments(units)
    if not segments:
        return {"status": "unsupported", "reason": "The writing model needs at least 65 words of prose"}
    directory = Path(os.environ.get("GHOSTWASH_TEXT_MODEL", DEFAULT_MODEL_DIR))
    model, tokens = directory / "model.onnx", directory / "tokenizer.json"
    if not model.is_file() or not tokens.is_file():
        return {"status": "unavailable", "reason": "Text model weights are not installed"}

    try:
        import numpy as np

        tokenizer = _tokenizer(tokens)
        session = local_session(model)
        names = {tensor.name for tensor in session.get_inputs()}
        scores = []
        for index, text in segments:
            encoding = tokenizer.encode(text)
            feed = {
                name: np.asarray([values], dtype=np.int64)
                for name, values in (("input_ids", encoding.ids), ("attention_mask", encoding.attention_mask), ("token_type_ids", encoding.type_ids))
                if name in names
            }
            logit = float(session.run(None, feed)[0].item())
            if not math.isfinite(logit):
                raise ValueError("unexpected classifier output")
            score = 1 / (1 + math.exp(-max(-40, min(logit / _TEMPERATURE, 40))))
            scores.append((index, score))
        return {
            "status": "scored", "model": MODEL_NAME, "verdict": _verdict([score for _, score in scores]),
            "total_segments": total, "segments": [{"index": index, "score": round(score, 4)} for index, score in scores],
        }
    except ImportError:
        return {"status": "unavailable", "reason": "The text classifier runtime is not installed"}
    except Exception:
        return {"status": "error", "reason": "The writing could not be scored by the text model"}
