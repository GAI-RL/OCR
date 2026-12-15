import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from process_images import (
    _has_mojibake_or_broken_math,
    _sanitize_extracted_text,
    _clean_math_output,
    _is_math_page,
    FREE_MODELS,
)

def test_mojibake_detection():
    # Test broken math font unicode / mojibake like 'вҲҡ'
    assert _has_mojibake_or_broken_math("Solve matrix вҲҡ for x") == True
    assert _has_mojibake_or_broken_math("Normal text with $x^2 + y^2 = r^2$") == False
    print("✅ PASS - Mojibake detection")

def test_text_sanitization():
    dirty = "Matrix equation â€œA x = bâ€ "
    clean = _sanitize_extracted_text(dirty)
    print(f"DEBUG clean: {repr(clean)}")
    assert 'A x = b' in clean
    print("✅ PASS - Text sanitization")

def test_clean_math_output():
    wrapped = "```latex\n$$ \\int_0^\\infty x^2 dx $$\n```"
    cleaned = _clean_math_output(wrapped)
    assert "$$ \\int_0^\\infty x^2 dx $$" in cleaned
    assert "```" not in cleaned
    print("✅ PASS - Clean math output (markdown fence removal)")

def test_is_math_page():
    # 1. Filename with Math / Exercise
    assert _is_math_page("Some plain text here", "10th_Mathematics_Chapter_1.pdf") == True
    assert _is_math_page("Some plain text here", "Exercise_1.1.pdf") == True
    
    # 2. Native text with math keywords
    assert _is_math_page("Chapter 1 - Exercise 2.4 - Solve for x", "doc.pdf") == True
    
    # 3. Math symbols (^, /, sqrt, √)
    assert _is_math_page("Find the value of x^2 + 4/3", "doc.pdf") == True
    assert _is_math_page("Compute sqrt(16) + √(25)", "doc.pdf") == True
    
    # 4. Short lines typical of fractions or matrices
    fraction_lines = "x\n+\n1\n---\n2\n=\n0"
    assert _is_math_page(fraction_lines, "doc.pdf") == True
    
    # 5. Non-math plain text should not trigger
    plain = "This is a standard history book chapter about the ancient civilization and agriculture."
    assert _is_math_page(plain, "history_chapter.pdf") == False
    print("✅ PASS - Math page detection (forces AI OCR for digital math PDFs)")


def test_free_models_config():
    assert "gemini-flash-latest" in FREE_MODELS
    print("✅ PASS - Free models config")


def test_plain_text_and_threshold_settings():
    import inspect
    from process_images import _suppress_light_watermarks, _extract_with_gemini
    
    # 1. Verify brightness_threshold default is 185
    sig = inspect.signature(_suppress_light_watermarks)
    assert sig.parameters["brightness_threshold"].default == 185
    
    # 2. Inspect prompt and maxOutputTokens
    prompt_candidates = [c for c in _extract_with_gemini.__code__.co_consts if isinstance(c, str) and "CRITICAL RULE: Do NOT use LaTeX" in c]
    assert len(prompt_candidates) > 0
    expected_rule = "CRITICAL RULE: Do NOT use LaTeX. Do NOT use \\frac, \\sqrt, \\begin, or $$. Write all math in plain text. For fractions, use brackets like (numerator)/(denominator). For roots, use √(x). If you output a single LaTeX command, the system will fail."
    assert prompt_candidates[0].startswith(expected_rule)
    src = inspect.getsource(_extract_with_gemini)
    assert '"maxOutputTokens": 8192' in src
    print("✅ PASS - Strict plain text rule, 8192 max tokens, and watermark threshold 185")

if __name__ == "__main__":
    test_mojibake_detection()
    test_text_sanitization()
    test_clean_math_output()
    test_is_math_page()
    test_free_models_config()
    test_plain_text_and_threshold_settings()

    print("🎉 ALL MATH FIX TESTS PASSED!")
