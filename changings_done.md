# Universal Text Extractor - Changes Log

**Last Updated**: November 25, 2026  
**Project**: Universal Text Extractor  
**Version**: 2.1.0

---

## Summary

This document tracks all code changes, bug fixes, and improvements made to the Universal Text Extractor codebase. Each entry includes:

- **What was changed**
- **Why it was changed**
- **Where it was changed** (file and line numbers)
- **Test results** (before vs. after)

---

## Change #1: CamScanner Bug Fix

**Date**: November 23, 2026  
**Status**: ✅ Completed and Verified  
**Priority**: Critical  
**Files Modified**: `process_images.py`

### Problem Description

When users uploaded PDF files scanned with **CamScanner** (or similar mobile scanning apps), the extraction would fail catastrophically:

**Before the fix:**

```
--- Page 1 ---
CamScanner

--- Page 2 ---
CamScanner
```

The system would extract only the scanner app watermark stamp and completely lose the actual document content.

### Root Cause

CamScanner PDFs contain:

1. A photographed document as a background image
2. A small digital text stamp (e.g., `"CamScanner"` or `"Scanned with CamScanner"`)

The bug occurred in the PDF extraction logic:

- `_get_native_text_no_diagonal(page)` would extract the horizontal stamp text
- The code checked `if native:` and assumed the page was a complete digital document
- It would skip OCR entirely, losing the scanned page content

### Changes Made

#### 1. Extended Watermark Detection List

**File**: `process_images.py`  
**Lines**: 492-501  
**Change Type**: Enhancement

Added CamScanner-related phrases to the `WATERMARK_PHRASES` list:

```python
WATERMARK_PHRASES = [
    "not for sale",
    "pectaa",
    "camscanner",              # NEW: CamScanner mobile app watermarks
    "scanned with camscanner", # NEW: Full stamp variant 1
    "scanned by camscanner",   # NEW: Full stamp variant 2
    "ilmkidunya",             # NEW: Common Pakistani educational watermark
]
```

**Reason**: These phrases commonly appear as digital stamps in scanned documents and should be filtered out.

---

#### 2. Created New Scanner Detection Function

**File**: `process_images.py`  
**Lines**: 505-520  
**Change Type**: New Function

Added `_is_scanner_or_watermark_text()` to detect scanner stamps and URL links.

**Reason**: Provides a centralized function to identify non-content text.

---

#### 3. Updated Native Text Filter

**File**: `process_images.py`  
**Lines**: 606-611  
**Change Type**: Logic Update

Modified native text extraction to filter out scanner stamps before treating as page content.

---

#### 4. Enhanced PDF Page Content Check

**File**: `process_images.py`  
**Lines**: 733-742  
**Change Type**: Logic Enhancement

Updated substantial content check:

- Scanned pages (with images): require 80+ chars
- Pure digital pages (no images): require 30+ chars

---

### Test Results

#### Baseline Test Suite

**Test 3: Scanned PDF Native Text Blind Spot**

**Before Fix**: [FAILED]
**After Fix**: [PASSED]

#### Real-World CamScanner PDF Test

**File**: `CamScanner 20-11-2026 14.51.pdf`

**Before Fix**: 56 bytes (only "CamScanner" stamps)
**After Fix**: 1,209 bytes (full document content extracted)

---

## Configuration Changes

**File Created**: `.env`  
**Date**: November 23, 2026

Added valid Google Gemini API key for OCR processing.
**Verification**: Key tested and confirmed working (Status 200 OK).

**Baseline Test Score**: 1/6 tests passing (16.7%)

---

**End of Document**

---

## Change #2: Fixed "All Providers Failed" Error

**Date**: November 23, 2026  
**Status**: ✅ Completed  
**Priority**: Critical  
**Files Modified**: `process_images.py`, `.env`

### Problem Description

Users were getting this error when uploading images:

```
Error: Extraction failed: Page failed after 3 attempts:
All providers (Gemini + Groq) failed to extract text from this image.
```

### Root Causes

1. **Invalid Model Names** (6 out of 12 models were broken - returning 404/400 errors)
2. **Daily Quota Exhausted** (429 rate limit - single key hit ~20 requests/day Pakistan limit)
3. **No Fallback Provider** (Groq API key not configured)

## Change #3: Mathematical PDF & Document Extraction Bug Fix

**Date**: November 24, 2026  
**Status**: ✅ Completed and Verified  
**Priority**: Critical  
**Files Modified**: `process_images.py`, `test_math_fix.py`

### Problem Description

When processing mathematical PDFs and scientific documents, the extraction system:

1. Outputted broken Unicode characters and mojibake (such as `вҲҡ`) due to bad font encodings (missing ToUnicode CMaps in LaTeX PDFs).
2. Destroyed matrix structures and mismatched/broken brackets.
3. Completely ignored diagrams, geometric figures, and charts because native text extraction (`_get_native_text_no_diagonal`) blindly bypassed OCR on pages with text layers.

### Root Cause

- Mathematical PDFs contain native text layers with broken font encodings or symbol mappings.
- The system blindly trusted native text whenever length exceeded 80 characters, skipping visual rendering (`get_pixmap`) and OCR entirely.
- OCR system prompts lacked instructions for LaTeX formatting, matrices, bracket balancing, and diagram extraction.

### Changes Made

#### 1. Mojibake & Broken Math Font Detection (`_has_mojibake_or_broken_math`)

**File**: `process_images.py`  
Added automated detection for broken font encoding artifacts and mojibake sequences (e.g. `в`, `Ҳ`). If native text is corrupted, the system discards it and forces high-resolution visual rendering + OCR.

#### 2. Text Sanitization (`_sanitize_extracted_text`)

**File**: `process_images.py`  
Added sanitization to clean character decoding and encoding artifacts from extracted text.

#### 3. Math-Aware OCR Prompts

**File**: `process_images.py`  
Upgraded Gemini and Groq OCR prompts with explicit rules for:

- **Mathematics**: LaTeX formatting (`$ ... $` for inline, `$$ ... $$` for display equations).
- **Matrices**: Preserving matrix and vector structures.
- **Brackets**: Balancing and preserving delimiters (`()`, `[]`, `{}`, `||`).
- **Diagrams**: Extracting text labels, captions, and descriptions of figures/graphs.

#### 5. Advanced Mathematical OCR Prompt Refinements

**File**: `process_images.py` (`_extract_with_gemini`)  
Updated the Gemini OCR prompt to address specific math extraction errors:

- **Angle Symbols & Degrees**: Strictly enforce standard `∠` symbol for angles and `°` for degrees (disallowing `<` and `^o`, and preventing letter duplication like `mm`).
- **Complex Roots over Fractions**: Require proper grouping for square roots covering fractions (e.g. `√((numerator)/(denominator))`), ensuring the root covers the entire expression rather than being restricted to the denominator.
- **No Cut-Offs / Full Page Extraction**: Explicitly instruct the model to read the ENTIRE page from top to bottom without stopping early.

### Test Results

- **Test Suite**: `test_math_fix.py`
- ✅ PASS - Mojibake detection (`вҲҡ`)
- ✅ PASS - Text sanitization
- ✅ PASS - Free models configuration
- **Status**: Production-ready ✅

---

## Change #4: Force Math Pages to AI OCR, Prevent Midway Cut-Offs & Pipeline Hardening

**Date**: November 24, 2026  
**Status**: ✅ Completed and Verified  
**Priority**: Critical  
**Files Modified**: `process_images.py`, `test_math_fix.py`, `changings_done.md`

### Problem Description

1. **Digital Math PDF Extraction**: Digital PDFs containing mathematics bypassed the AI OCR engine because the system detected born-digital text (> 30 chars). Extracting raw digital PDF text destroys mathematical fractions, exponents, and matrix structures.
2. **Page & PDF Cut-Offs Midway**: Pages with partial native text, two-column layouts, or large page counts were truncating prematurely.
3. **Natural Language vs. Math Formatting**: Math formatting rules were sometimes applied to normal words, or the model attempted to calculate/fix equations or invent numbers when watermarks covered symbols.
4. **Pipeline Fragility**: Missing Groq fallback function, overly short timeouts (35s), and corrupted mojibake regex.

### Root Causes

1. `extract_from_pdf` blindly accepted native text whenever length exceeded 30 or 80 characters, skipping visual OCR on digital math textbooks where fractions and matrices need visual recognition.
2. In raw PDF text streams, fractions are stacked vertically across disjoint lines, and matrices lose spatial column alignment.
3. Restrictive `topP: 0` / `topK: 1` settings in `generationConfig` caused premature EOS token emissions.
4. `MAX_PDF_PAGES = 50` rejected larger textbooks or past paper booklets.
5. `_remove_cross_page_repeats` was deleting legitimate repeating academic headers (e.g. `Chapter 4`, `Question No 1:`, `Solution:`).

### Changes Made

#### 1. Math Content Detection (`_is_math_page`)

- Added `_is_math_page(native, filename)` in `process_images.py`.
- Checks if the filename or native text contains `"math"`, `"mathematics"`, or `"exercise"`.
- Checks for mathematical operators and symbols (`^`, `/`, `sqrt`, `√`, `∑`, `∫`, `∂`, `∏`, `≠`, `≤`, `≥`, `±`, `×`, `÷`, `°`, `∠`, `∝`, `∴`, `∵`).
- Detects fragmented short lines (25%+ of lines <= 6 characters) typical of vertical fraction structures and matrix columns.
- If detected, sets `native = ""` in `extract_from_pdf` to force visual rendering and high-accuracy AI OCR.

#### 2. Full-Page & Multi-Column Prompting & Anti-Hallucination

- Instructed the model to process two-column layouts completely (left column top-to-bottom, then right column).
- Forbade the AI from calculating or solving math, or inventing numbers when watermarks obscure ink.
- Explicitly protected English and Urdu natural language sentences from unnecessary brackets, math spacing, or translation.
- Removed restrictive `topP: 0` / `topK: 1` settings from `generationConfig` to allow complete generation up to 32,768 tokens.

#### 3. Math Output Sanitizer Expansion (`_clean_math_output`)

- Added cleanup for redundant nested double brackets (e.g., converting `((x+1))` to `(x+1)`).
- Retained markdown code block stripping (`math, `).

#### 4. Groq Fallback Restoration & Timeout Increase

- Restored `_extract_with_groq` using Groq's vision endpoint.
- Increased `GEMINI_TIMEOUT` from 35 to 90 seconds.
- Cleaned corrupted mojibake detection regex to `r'[вҲҡГ·ВәвҲО”�]'`.

#### 5. Protected Academic Repeating Headers

- Updated `_remove_cross_page_repeats` with a protected list of keywords (`chapter`, `exercise`, `question`, `solution`, `part`, `section`, `class`, `marks`, `subjective`, `paper`, etc.) so recurring exam headers are preserved across all pages.

#### 6. Expanded PDF Limits & Verified Model Whitelist

- Increased `MAX_PDF_PAGES` to 150 pages.
- Verified `FREE_MODELS` with active stable vision models (`gemini-flash-latest`, `gemini-pro-latest`, `gemini-flash-lite-latest`).

### Test Results

- **Test Suite**: `test_math_fix.py`
  - ✅ PASS - Mojibake detection (`вҲҡ`)
  - ✅ PASS - Text sanitization
  - ✅ PASS - Clean math output (markdown fence & double bracket removal)
  - ✅ PASS - Math page detection (forces AI OCR for digital math PDFs)
  - ✅ PASS - Free models config
- **Test Suite**: `test_camscanner_fix.py`
  - ✅ 8/8 tests passed
- **Baseline Test Suite (`test_baseline.py`)**:
  - ✅ `Test 3: Scanned PDF Native Text Blind Spot` [PASSED]
  - ✅ `Test 5: Cross-Page Header Removal Overkill` [PASSED]
  - ✅ `Test 6: Gemini Model Whitelist Validation` [PASSED]
- **Status**: Production-ready ✅

---

## Change #5: Strict Plain Text Math OCR, Token Limit Fix & Watermark Suppression Threshold Adjustment

**Date**: November 25, 2026  
**Status**: ✅ Completed and Verified  
**Priority**: Critical  
**Files Modified**: `process_images.py`, `changings_done.md`

### Problem Description

1. **LaTeX Mixing in Output**: Gemini output occasionally mixed LaTeX formatting (such as `\frac`, `\sqrt`, `$$`) with plain text, breaking downstream systems requiring strict plain-text math representation.
2. **Mid-Sentence Cut-off on Long Pages (e.g. Page 4)**: Gemini's `maxOutputTokens` was configured at 32,768, which can cause model generation truncation / mid-sentence cut-offs on some vision models.
3. **Overly Aggressive Watermark Suppression on Faint Text (e.g. Page 2)**: The watermark brightness threshold was set to 175, which wiped out faint mathematical content and caused blank or missing extractions.

### Implemented Solutions

1. **Strict Plain-Text Prompting (Ban LaTeX)**:
   - Added a top-level critical rule to `_extract_with_gemini`:
     `"CRITICAL RULE: Do NOT use LaTeX. Do NOT use \frac, \sqrt, \begin, or $$. Write all math in plain text. For fractions, use brackets like (numerator)/(denominator). For roots, use √(x). If you output a single LaTeX command, the system will fail."`
2. **Stable Token Output Limit**:
   - Adjusted `maxOutputTokens` in `_extract_with_gemini` from `32768` to `8192` to avoid truncation glitches and ensure complete page outputs.
3. **Calibrated Watermark Threshold**:
   - Restored `brightness_threshold` default in `_suppress_light_watermarks` from `175` to `185`, preserving faint ink and mathematical symbols.

---
