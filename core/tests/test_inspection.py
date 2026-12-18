from pathlib import Path

from core.pipeline import inspect_file, run, run_text
from core.provenance import _manifest_report


def test_report_counts_removed_characters_without_counting_protected_spans():
    result = run_text('We uti\u200blize this. Keep `x\u200by` and ⟦0⟧.')
    assert result["text"] == 'We use this. Keep `x\u200by` and ⟦0⟧.\n'
    assert result["invisible_removed"] == 1
    assert result["analysis"]["before"]["invisible_count"] == 2
    assert result["analysis"]["after"]["invisible_count"] == 1


def test_python_rewrites_only_standalone_prose_comments(tmp_path):
    src = tmp_path / "module.py"
    src.write_bytes(
        b"# coding: latin-1\r\n# fmt: off\r\n# Moreover, we utilize caf\xe9.\r\n"
        b"answer  =  'we utilize 2 things'  # We utilize this.\r\n"
        b'value = """\r\n# We utilize the literal.\r\n"""'
    )
    before = inspect_file(src)
    result = run(src)
    out = Path(result["out"])
    assert out.read_bytes() == src.read_bytes().replace(
        b"Moreover, we utilize caf\xe9", b"We use caf\xe9"
    )
    assert result["analysis"]["before"] == before["analysis"]
    assert result["units_changed"] == 1


def test_python_without_comments_round_trips(tmp_path):
    src = tmp_path / "plain.py"
    src.write_bytes(b"#!/usr/bin/env python3\r\nx  = 3\r\n")
    result = run(src)
    assert Path(result["out"]).read_bytes() == src.read_bytes()
    assert result["units_changed"] == 0


def test_media_claim_uses_validated_iptc_actions():
    prefix = "http://cv.iptc.org/newscodes/digitalsourcetype/"
    manifest = {"assertions": [{"label": "c2pa.actions.v2", "data": {"actions": [
        {"action": "c2pa.created", "digitalSourceType": prefix + "algorithmicMedia"},
        {"action": "c2pa.edited", "digitalSourceType": prefix + "compositeWithTrainedAlgorithmicMedia"},
    ]}}]}
    result = _manifest_report(manifest, "Trusted")
    assert result["status"] == "ai_claim"
    assert result["validation"] == "trusted"
    assert [item["ai_use"] for item in result["evidence"]] == ["edited"]
    assert _manifest_report(manifest, "Invalid") == {"status": "unverified", "validation": "invalid"}
    assert _manifest_report({"assertions": []}, "Valid")["status"] == "no_ai_claim"
