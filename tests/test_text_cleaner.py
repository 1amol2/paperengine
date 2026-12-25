from paperengine.extraction import TextCleaner


def test_normalize_whitespace():
    text = "  Hello    world\t Python  "

    assert TextCleaner.clean(text) == "Hello world Python"


def test_preserve_paragraphs():
    text = "First paragraph\n\n\n\nSecond paragraph"

    assert TextCleaner.clean(text) == ("First paragraph\n\nSecond paragraph")


def test_unicode_normalization():
    text = "Cafe\u0301"

    assert TextCleaner.clean(text) == "Café"


def test_preserve_scientific_notation():
    text = "H₂O, x², ∑, α, β, ∗"

    assert TextCleaner.clean(text) == text


def test_remove_soft_hyphen():
    text = "trans\u00adformer"

    assert TextCleaner.clean(text) == "transformer"


def test_non_breaking_space():
    text = "Attention\u00a0mechanism"

    assert TextCleaner.clean(text) == "Attention mechanism"


def test_empty_text():
    assert TextCleaner.clean(" \n\t ") == ""


def test_preserve_meaningful_hyphens():
    text = "English-to-German, -10, self-attention"

    assert TextCleaner.clean(text) == text
