# Universal Text Extractor

---

## 📌 Executive Summary

The **Universal Text Extractor** is an advanced, high-performance Optical Character Recognition (OCR) and document extraction system designed to process complex documents—ranging from high-resolution scans and mobile photos to digital PDFs, academic textbooks, and mathematical worksheets.

Built with **FastAPI** and powered by state-of-the-art vision AI models (**Google Gemini** ), the system solves fundamental challenges in automated document processing:

1. **CamScanner & Watermark Filtering**: Eliminates mobile scanning stamps and unwanted background watermarks without destroying faint ink.
2. **Mathematical & Scientific PDF Extraction**: Detects born-digital math text with broken font encodings (mojibake) and forces high-resolution visual rendering with strict plain-text math formatting.
3. **High-Availability Resilience**: Features automated multi-API key round-robin rotation, connection pooling, exponential backoff retries, and multi-model fallback.
4. **Cloud-Optimized Performance**: Engineered for constrained environments (e.g., Render 512MB RAM instances) with strict thread management and SSRF security.

---
