from docassist.text_utils import normalize_whitespace


def test_normal_sentence():
    assert normalize_whitespace("hello world") == "hello world"


def test_mixed_whitespace():
    assert normalize_whitespace("  hello \n\n world\t") == "hello world"


def test_empty_string():
    assert normalize_whitespace("") == ""


def test_only_whitespace():
    assert normalize_whitespace(" \n\t ") == ""


def test_non_breaking_space():
    assert normalize_whitespace("a \xa0 b") == "a b"