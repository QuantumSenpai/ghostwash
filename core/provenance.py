from pathlib import Path


MEDIA_FORMATS = {
    ".jpg": "image", ".jpeg": "image", ".png": "image", ".webp": "image",
    ".mp4": "video", ".mov": "video",
}
_AI_SOURCE_TYPES = {
    "trainedAlgorithmicMedia": "generated",
    "compositeWithTrainedAlgorithmicMedia": "edited",
    "compositeSynthetic": "composite",
}
_IPTC = "cv.iptc.org/newscodes/digitalsourcetype/"


def _manifest_report(manifest, state):
    validation = (state or "unknown").lower()
    if validation not in {"trusted", "valid"}:
        return {"status": "unverified", "validation": validation}

    evidence = []
    for assertion in manifest.get("assertions", []):
        if assertion.get("label") not in {"c2pa.actions", "c2pa.actions.v2"}:
            continue
        for action in assertion.get("data", {}).get("actions", []):
            source = action.get("digitalSourceType", "")
            for scheme in ("http://", "https://"):
                if source.startswith(scheme + _IPTC):
                    meaning = _AI_SOURCE_TYPES.get(source.removeprefix(scheme + _IPTC))
                    if meaning:
                        evidence.append({"source_type": source, "ai_use": meaning, "action": action.get("action")})
    return {"status": "ai_claim" if evidence else "no_ai_claim", "validation": validation, "evidence": evidence}


def inspect_credentials(src):
    src = Path(src)
    if not src.is_file():
        raise FileNotFoundError(src)
    try:
        from c2pa import C2paError, Context, Reader
    except (ImportError, OSError):
        return {"status": "unavailable", "reason": "c2pa-python could not be loaded"}

    try:
        with Context.from_dict({"verify": {"remote_manifest_fetch": False, "ocsp_fetch": False}}) as context:
            with Reader(src, context=context) as reader:
                manifest = reader.get_active_manifest()
                if manifest is None:
                    return {"status": "unverified", "reason": "active manifest could not be read"}
                return _manifest_report(manifest, reader.get_validation_state())
    except C2paError.ManifestNotFound:
        return {"status": "no_credentials"}
    except C2paError.RemoteManifest:
        return {"status": "unverified", "reason": "remote manifest requires network access"}
    except C2paError.NotSupported:
        return {"status": "unsupported"}
    except (C2paError, KeyError, TypeError, AttributeError):
        return {"status": "unverified", "reason": "credentials could not be validated"}
