# PDFUnlimited

**Your PDFs. No subscriptions.** A self-hosted web toolbox with 36 PDF operations, no accounts, paid tiers or external file storage.

[![CI](https://github.com/Berserk-hub150/PDFUnlimited/actions/workflows/ci.yml/badge.svg)](https://github.com/Berserk-hub150/PDFUnlimited/actions/workflows/ci.yml)

## Start on Windows, Linux or macOS

Install Docker Desktop or Docker Engine with Compose, then:

```bash
git clone https://github.com/Berserk-hub150/PDFUnlimited.git
cd PDFUnlimited
docker compose up --build
```

Open **http://localhost:8000**. The first build installs LibreOffice and Tesseract. The server binds to localhost; it is not intended for public hosting without authentication, upload limits at the reverse proxy and stronger isolation.

## Tool catalog

| Category | Tools |
| --- | --- |
| Organization (6) | Merge, split, extract, remove, reorder, duplicate |
| Edit & optimize (8) | Compress, rotate, crop, watermark, page numbers, add text, repair, raster flatten |
| Convert (11) | PDF to JPG, images to PDF, DOCX/XLSX/PPTX to PDF, PDF to DOCX/XLSX/PPTX, HTML text to PDF, text, Markdown |
| Security (6) | AES-256 encryption, password-authorized unlock, text redaction, visible signature label, extracted-text comparison, form field export |
| OCR & AI (5) | OCR, searchable scan, summarize, translate text, extract fields |

## Optional AI

Run an Ollama server on your own machine and install a model with `ollama pull llama3.2`. Set `OLLAMA_URL=http://host.docker.internal:11434` and `OLLAMA_MODEL=llama3.2` in a local `.env` file before launching Compose. Configure Ollama to accept the container's connections without exposing it publicly. AI sends extracted text to the configured endpoint: keep that endpoint local if privacy is required.

## Important limitations

- PDF to Word reconstructs extracted paragraphs; PDF to Excel extracts detected tables or lines; PDF to PowerPoint embeds page images. Exact layout preservation is not guaranteed.
- HTML to PDF imports text, not CSS or remote assets. OCR is limited to English and Italian initially.
- Compression is lossless and may not reduce a document. Cropping hides content, not securely removes it.
- Visible signature text is not a digital signature or identity verification. Redaction removes matched selectable text, attachments and metadata; always independently inspect sensitive documents for hidden content, images, annotations and other residual data.
- Comparison is text-only; form export does not fill or create forms. Repair cannot guarantee recovery.
- PDF/A validation/conversion, full graphical editing, cryptographic signatures, visual comparison and workflow chaining are not yet implemented.
- AI features require a configured local model; translations are text-only, model output may contain errors.
- Local resource caps: 100 MB combined input, 250 input pages, 30 files per request, 250 MB output, 2 GB container memory. There are no daily or subscription quotas.
- Untrusted PDFs and Office documents should be processed only in a dedicated local container. Files are held in memory or temporary files; no permanent upload store exists.

## Run without Docker

Python 3.12:

```bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
python -m pytest -q
```

LibreOffice and Tesseract with the correct language data must be installed separately for their respective tools.

## License

AGPL-3.0-or-later; see [LICENSE](LICENSE). PyMuPDF is used under its AGPL license. PDFUnlimited is independent of iLovePDF and does not use its proprietary service or code.
