# PDFUnlimited

Free, self-hosted PDF toolbox. No accounts, subscriptions or external document uploads. Run it on your own computer.

```bash
docker compose up --build
```

Open http://localhost:8000. See the in-app tool catalog for supported operations and required options.

PDFUnlimited is independent of iLovePDF. This is an early release, not a claim of full feature parity. Office conversion and OCR require the included system packages; optional local AI requires Ollama. Some conversion tools reconstruct documents rather than preserve exact formatting. File size and page caps protect local resources, not paid tiers.

Licensed under AGPL-3.0-or-later; see LICENSE. PyMuPDF is used under its AGPL license.
