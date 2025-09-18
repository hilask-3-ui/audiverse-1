import os
import shutil
import subprocess
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.responses import JSONResponse, FileResponse, PlainTextResponse

APP_IN = Path("/data/in")
APP_OUT = Path("/data/out")
APP_IN.mkdir(parents=True, exist_ok=True)
APP_OUT.mkdir(parents=True, exist_ok=True)

OMR_TIMEOUT = int(os.environ.get("OMR_TIMEOUT", "900"))  # seconds
OMR_THREADS = int(os.environ.get("OMR_THREADS", "4"))

app = FastAPI(title="Audiveris Cloud API", version="1.0.0")


def run_audiveris(input_pdf: Path, out_dir: Path) -> subprocess.CompletedProcess:
    cmd = [
        "audiveris",
        "-batch",
        str(input_pdf),
        "-export",
        "-output",
        str(out_dir),
        "-jobs",
        str(OMR_THREADS),
    ]
    env = os.environ.copy()
    env["JAVA_TOOL_OPTIONS"] = env.get("JAVA_TOOL_OPTIONS", "") + " " + env.get("JAVA_OPTS", "")
    return subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=OMR_TIMEOUT,
        check=False,
        text=True,
        env=env,
    )


@app.get("/health", response_class=PlainTextResponse)
def health():
    try:
        v = subprocess.run(["audiveris", "-version"], capture_output=True, text=True, timeout=30)
        return v.stdout.strip() or "ok"
    except Exception:
        return "ok"


@app.post("/convert")
async def convert(
    file: UploadFile = File(..., description="PDF/TIFF/PNG scanned score"),
    return_zip: bool = Query(True, description="Return a ZIP of outputs (MusicXML, logs, etc.)"),
):
    content_type = (file.content_type or "").lower()
    if not any(x in content_type for x in ["pdf", "tiff", "tif", "png", "jpeg", "jpg"]):
        raise HTTPException(status_code=400, detail=f"Unsupported content type: {content_type}")

    job_id = uuid.uuid4().hex[:12]
    work_in = APP_IN / f"{job_id}.pdf"
    out_dir = APP_OUT / job_id
    out_dir.mkdir(parents=True, exist_ok=True)

    with open(work_in, "wb") as out:
        while chunk := await file.read(1024 * 1024):
            out.write(chunk)

    proc = run_audiveris(work_in, out_dir)
    (out_dir / "audiveris.log").write_text(proc.stdout or "", encoding="utf-8")

    if proc.returncode not in (0, 2):
        raise HTTPException(status_code=500, detail={
            "message": "Audiveris failed",
            "returncode": proc.returncode,
            "job_id": job_id,
        })

    musicxml = list(out_dir.rglob("*.mxl")) + list(out_dir.rglob("*.xml"))

    if not musicxml:
        return_zip = True

    if return_zip:
        import shutil
        zip_path = out_dir.with_suffix(".zip")
        if zip_path.exists():
            zip_path.unlink()
        shutil.make_archive(str(out_dir), "zip", out_dir)
        return FileResponse(
            path=str(zip_path),
            filename=f"audiveris_{job_id}.zip",
            media_type="application/zip",
        )

    target = musicxml[0]
    media = "application/vnd.recordare.musicxml+xml" if target.suffix == ".xml" else "application/vnd.recordare.musicxml"
    return FileResponse(path=str(target), filename=target.name, media_type=media)
