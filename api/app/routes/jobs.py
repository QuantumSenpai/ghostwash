from pathlib import Path
from typing import Literal

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from core.ml.models import validate
from core.style import list_styles
from fileio.base import CODE_EXTS

from .. import config, jobs
from ..schemas import JobOut

router = APIRouter()


def _out(job):
    return JobOut.model_validate(job, from_attributes=True).model_copy(
        update={"progress": round(job.progress, 3)}
    )


@router.post("/jobs", status_code=202, response_model=JobOut)
async def create_job(
    file: UploadFile | None = File(None),
    text: str | None = Form(None),
    mode: Literal["rules", "ml"] = Form("rules"),
    strength: Literal["light", "heavy"] = Form("light"),
    style: str | None = Form(None),
    model: str | None = Form(None),
    scope: Literal["flagged", "all"] = Form("flagged"),
    out_format: Literal["same", "txt", "docx", "pdf"] = Form("same"),
    operation: Literal["refine", "inspect"] = Form("refine"),
):
    has_file = bool(file and file.filename)
    has_text = bool(text and text.strip())
    if has_file == has_text:
        raise HTTPException(422, "send exactly one of file or text")
    if operation == "inspect":
        mode, style, model, out_format = "rules", None, None, "same"
    style = style or None
    if style and style not in list_styles():
        raise HTTPException(422, "unknown style")
    model = (model or None) if mode == "ml" else None
    if model and (err := validate(model)):
        raise HTTPException(422, err)
    if has_text:
        if len(text) > config.MAX_TEXT_CHARS:
            raise HTTPException(413, "text too large")
        job = jobs.create("text", "pasted.txt", mode, strength, style, out_format, text=text, model=model, scope=scope, operation=operation)
        return _out(job)
    name = Path(file.filename).name
    ext = Path(name).suffix.lower()
    if ext not in (config.INSPECT_EXTS if operation == "inspect" else config.EXTS):
        raise HTTPException(415, "unsupported file type")
    if operation == "refine" and ext in CODE_EXTS | {".xlsx"} and out_format != "same":
        raise HTTPException(422, "code and Excel files use their original format")
    if ext in CODE_EXTS and mode == "ml":
        raise HTTPException(422, "source code comments use rules mode")
    limit = config.MAX_FILE_MB * 1024 * 1024
    buf = bytearray()
    while chunk := await file.read(1 << 20):
        buf += chunk
        if len(buf) > limit:
            raise HTTPException(413, "file too large")
    if not buf:
        raise HTTPException(422, "empty file")
    job = jobs.create("file", name, mode, strength, style, out_format, data=bytes(buf), model=model, scope=scope, operation=operation)
    return _out(job)


@router.get("/jobs/{job_id}", response_model=JobOut)
def get_job(job_id: str):
    job = jobs.JOBS.get(job_id)
    if not job:
        raise HTTPException(404, "job not found")
    return _out(job)
