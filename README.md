# Universal Text Extractor v2.1.0 🚀
## Enterprise-Grade AI-Powered OCR & Document Extraction Pipeline

---

## 📌 Executive Summary

The **Universal Text Extractor** is an advanced, high-performance Optical Character Recognition (OCR) and document extraction system designed to process complex documents—ranging from high-resolution scans and mobile photos to digital PDFs, academic textbooks, and mathematical worksheets. 

Built with **FastAPI** and powered by state-of-the-art vision AI models (**Google Gemini** and **Groq**), the system solves fundamental challenges in automated document processing:
1. **CamScanner & Watermark Filtering**: Eliminates mobile scanning stamps and unwanted background watermarks without destroying faint ink.
2. **Mathematical & Scientific PDF Extraction**: Detects born-digital math text with broken font encodings (mojibake) and forces high-resolution visual rendering with strict plain-text math formatting.
3. **High-Availability Resilience**: Features automated multi-API key round-robin rotation, connection pooling, exponential backoff retries, and multi-model fallback.
4. **Cloud-Optimized Performance**: Engineered for constrained environments (e.g., Render 512MB RAM instances) with strict thread management and SSRF security.

---

## 🛠️ Technologies Used & Tech Stack

### 1. Backend & Web Framework
* **FastAPI**: Modern, high-performance ASGI web framework for building APIs with automatic OpenAPI documentation and asynchronous support.
* **Uvicorn**: Lightning-fast ASGI server implementation utilizing `uvicorn[standard]` for production concurrency.
* **Pydantic**: Data validation and settings management using Python type annotations.

### 2. Document Processing & Computer Vision
* **PyMuPDF (`fitz`)**: High-speed PDF parsing, rendering, text layer extraction, and image extraction at configurable DPI (300 DPI for high fidelity).
* **Pillow (PIL)**: Image manipulation, thresholding, watermarking suppression, and format conversion (`.jpg`, `.jpeg`, `.png`, `.bmp`, `.tiff`, `.webp`).
* **NumPy**: Fast matrix operations for pixel manipulation and mathematical page detection heuristics.

### 3. AI Vision & OCR Engines
* **Google Gemini API (`gemini-flash-latest`, `gemini-pro-latest`, `gemini-flash-lite-latest`, etc.)**: Multimodal vision AI models utilized for high-accuracy text, table, diagram, and equation recognition.
* **Groq API**: High-speed secondary LLM vision provider for redundancy and fallback.

### 4. Networking & Security
* **Requests & Urllib3**: HTTP client with custom `HTTPAdapter`, connection pooling (`pool_connections=10`, `pool_maxsize=20`), and automated exponential backoff retry strategies (`status_forcelist=[500, 502, 503, 504]`).
* **Python Socket & Ipaddress**: Custom **SSRF (Server-Side Request Forgery)** protection blocking internal IP ranges, loopbacks, and cloud metadata endpoints (`169.254.x.x`).

---

## 🏗️ How We Created It (Architecture & Design Process)

### Phase 1: Architectural Foundation
* **Modular Pipeline Design**: Separated ingestion, validation, preprocessing (watermark suppression, binarization), OCR inference, post-processing (mojibake cleaning, cross-page header deduplication), and export.
* **Dual Ingestion Paths**:
  * **Images & Scans**: Converted to standardized formats, pre-processed for watermarks, and sent to Vision AI.
  * **PDFs**: Inspected for native text layers. If digital math or corrupted font encoding is detected, PyMuPDF renders pages as high-resolution images (`pixmap` at 2.0 zoom = ~300 DPI) to ensure visual fidelity of fractions, matrices, and diagrams.

### Phase 2: Solving Real-World OCR Bottlenecks
During development, several critical challenges were identified and engineered around:
* **The CamScanner Problem**: Mobile scanning apps stamp digital watermarks (`"Scanned with CamScanner"`) which systems mistakenly treated as valid native text, skipping OCR. *Solution*: Built a robust watermark phrase blacklist and scanner detection filter.
* **Mathematical Font Mojibake**: LaTeX PDFs often lack ToUnicode CMaps, resulting in garbage characters (`вҲҡ`). *Solution*: Implemented automated mojibake regex detection that discards corrupted text layers and forces visual AI rendering.
* **API Rate Limits (HTTP 429)**: Single API keys quickly hit daily quotas. *Solution*: Implemented dynamic multi-key rotation (`GEMINI_API_KEY_1`, `GEMINI_API_KEY_2`, etc.) with round-robin load balancing.
* **Model Deprecations (HTTP 404/400)**: Google periodically updates or deprecates model identifiers. *Solution*: Audited all models, established a verified whitelist (`FREE_MODELS`), and eliminated text-only Gemma models from vision pipelines.
---

## ⚙️ Key Implementation Details

### 1. Multi-API Key Round-Robin Rotation & Fallback
```python
# Automatically discovers all GEMINI_API_KEY_N keys in .env
API_KEYS: list[str] = []
_i = 1
while True:
    _key = os.getenv(f"GEMINI_API_KEY_{_i}")
    if not _key:
        break
    API_KEYS.append(_key)
    _i += 1
```
* If an API key hits rate limits (`429`) or quota exhaustion, the system instantly rotates to the next available key across configured stable vision models (`gemini-flash-latest`, `gemini-pro-latest`).

### 2. CamScanner & Watermark Filtering
```python
WATERMARK_PHRASES = [
    "not for sale",
    "pectaa",
    "camscanner",
    "scanned with camscanner",
    "scanned by camscanner",
    "ilmkidunya",
]
```
* Pages containing only scanner stamps are flagged, and native text is suppressed to guarantee that high-accuracy OCR processes the underlying photographic document content.

### 3. Mathematical Page Detection & Plain-Text Math Enforcement
* **Detection (`_is_math_page`)**: Automatically inspects filenames and text for math keywords (`algebra`, `calculus`, `exercise`), symbols (`^`, `/`, `√`, `∑`, `∫`, `∂`), and fragmented short vertical lines (indicating stacked fractions).
* **Strict Plain-Text Prompting**: Banned LaTeX syntax (`\frac`, `\sqrt`, `$$`) to ensure uniform plain-text math representation:
  * Fractions: `(numerator)/(denominator)`
  * Roots: `√(expression)`

### 4. SSRF Protection
* Every outbound URL request passes through `_assert_safe_url()`, resolving hostnames and validating against private, loopback, link-local, and cloud metadata IP ranges (`169.254.x.x`).

---

## 📊 Testing & Quality Assurance

The project includes rigorous test suites (`test_baseline.py`, `test_camscanner_fix.py`, `test_math_fix.py`):
* ✅ **CamScanner Scanned PDF Test**: Verified transition from 56 bytes of stamp-only text to full 1.2KB+ document extraction.
* ✅ **Mojibake Detection Test**: Automatically intercepts corrupted character sequences and triggers visual AI rendering.
* ✅ **Model Whitelist Validation**: Ensures 100% of queried Gemini models return active 200 OK responses.

---

## 🚀 Getting Started & Usage

### 1. Installation
```bash
git clone https://github.com/your-repo/Universal_Text_Extractor.git
cd Universal_Text_Extractor
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configuration (`.env`)
Create a `.env` file in the project root:
```env
GEMINI_API_KEY_1=your_gemini_api_key_here
GEMINI_API_KEY_2=backup_gemini_api_key_here
GROQ_API_KEY=optional_groq_api_key_here
```

### 3. Running the Server
```bash
python process_images.py
# Or via uvicorn:
uvicorn process_images:app --host 0.0.0.0 --port 8000 --reload
```

---
*Developed by the Engineering Team • Universal Text Extractor v2.1.0*

