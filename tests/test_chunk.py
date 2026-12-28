import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from chunk import chunk_text, make_id


def test_chunk_text_splits_long_text():
    chunks = chunk_text("hello world " * 500, size=100, overlap=20)
    assert len(chunks) > 1


def test_chunk_text_empty():
    assert chunk_text("") == []


def test_make_id_is_stable():
    assert make_id("a.pdf", 1, 0) == make_id("a.pdf", 1, 0)


def test_make_id_is_different():
    assert make_id("a.pdf", 1, 0) != make_id("a.pdf", 1, 1)
