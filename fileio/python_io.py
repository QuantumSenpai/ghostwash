import io
import re
import tokenize
from pathlib import Path

from .base import Doc


_DIRECTIVE = re.compile(
    r"(?:coding\s*[:=]|(?:type|fmt|noqa|ruff|pylint|pyright|mypy|isort|pragma|nosec|coverage|"
    r"doctest|region|endregion|eslint|tslint|istanbul|c8|biome-ignore|prettier-ignore|"
    r"clang-format|rustfmt|shellcheck|language\s*=|noinspection|nolint|TODO|FIXME|NOTE)\b|[+@!]|[-=]{2,})",
    re.IGNORECASE,
)


def is_prose(body):
    return bool(body.strip() and not _DIRECTIVE.match(body.lstrip()))


def check_replacement(value):
    if (value and value.splitlines() != [value]) or _DIRECTIVE.match(value.lstrip()):
        raise ValueError("invalid source comment replacement")


def read(path):
    data = Path(path).read_bytes()
    encoding, _ = tokenize.detect_encoding(io.BytesIO(data).readline)
    source = data.decode(encoding)
    lines = list(io.StringIO(source, newline=""))
    tokens = tokenize.generate_tokens(io.StringIO(source, newline=None).readline)
    units, spans = [], []
    for token in tokens:
        line, start = token.start
        body = token.string[2:]
        if (
            token.type == tokenize.COMMENT
            and token.string.startswith("# ")
            and not lines[line - 1][:start].strip()
            and is_prose(body)
        ):
            units.append(body)
            spans.append((line - 1, start + 2, token.end[1]))
    return Doc(units, "python", meta={
        "lines": lines, "spans": spans, "encoding": encoding,
        "locations": [f"Line {line + 1}" for line, _, _ in spans],
    })


def render(doc, units):
    lines = doc.meta["lines"].copy()
    for old, new, (line, start, end) in zip(doc.units, units, doc.meta["spans"], strict=True):
        if new == old:
            continue
        check_replacement(new)
        lines[line] = lines[line][:(start if new else start - 2)] + new + lines[line][end:]
    return "".join(lines)
