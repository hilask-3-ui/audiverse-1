# Audiveris Cloud API (Docker)

Expose Audiveris OMR over HTTP. Upload a score (PDF/TIFF/PNG) → receive MusicXML (or a ZIP of outputs).

## Quick start

```bash
docker compose build
docker compose up -d

curl -fsS -X POST   -H "Expect:"   -F "file=@/path/to/score.pdf"   "http://localhost:8080/convert?return_zip=true"   -o output.zip
```

Outputs are persisted in `./data` (bind-mounted to `/data`).

## API
- `GET /health` → version string or `ok`
- `POST /convert` → returns MusicXML or ZIP

## Performance tuning
- `OMR_THREADS`, `JAVA_OPTS`, `OMR_TIMEOUT`
- Use 4+ vCPU and 8–16GB RAM for large PDFs
