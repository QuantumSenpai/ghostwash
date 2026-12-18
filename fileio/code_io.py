import re
from pathlib import Path

from pygments.lexers import get_lexer_for_filename
from pygments.token import Comment

from .base import Doc
from .python_io import check_replacement, is_prose


_LINE_COMMENT = re.compile(r"(?:\#|//) ([^\r\n]+)")


def read(path):
    data = Path(path).read_bytes()
    encoding = "utf-8-sig" if data.startswith(b"\xef\xbb\xbf") else "utf-8"
    source = data.decode(encoding)
    # Normalize only for the lexer. Each match maps back to the original source bytes.
    lexer_source = source.replace("\r\n", " \n").replace("\r", "\n")
    lexer = get_lexer_for_filename(str(path), lexer_source)
    units, spans, locations = [], [], []
    last_offset, line = 0, 1
    for offset, kind, value in lexer.get_tokens_unprocessed(lexer_source):
        if kind not in Comment.Single:
            continue
        match = _LINE_COMMENT.fullmatch(value.rstrip("\r\n"))
        start = lexer_source.rfind("\n", 0, offset) + 1
        if not match or not is_prose(match[1]) or lexer_source[start:offset].strip():
            continue
        begin = offset + match.start(1)
        end = offset + match.end(1)
        if end and source[end - 1] == "\r":
            end -= 1
        units.append(source[begin:end])
        spans.append((offset, begin, end))
        line += lexer_source.count("\n", last_offset, offset)
        last_offset = offset
        locations.append(f"Line {line}")
    return Doc(units, "code", meta={"source": source, "spans": spans, "encoding": encoding, "locations": locations})


def render(doc, units):
    parts, pos = [], 0
    source = doc.meta["source"]
    for unit, (marker, start, end) in zip(units, doc.meta["spans"], strict=True):
        check_replacement(unit)
        parts.extend((source[pos:(start if unit else marker)], unit))
        pos = end
    return "".join([*parts, source[pos:]])
