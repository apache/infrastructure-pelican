import tempfile
from pathlib import Path

from plugins.gfm import GFMReader


def test_multiline_metadata_does_not_consume_body():
    with tempfile.TemporaryDirectory() as root:
        article = Path(root) / "articles" / "example.md"
        article.parent.mkdir()
        article.write_text(
            "Title: Example\nSummary: First line\n    second line\n"
            "Tags: example\n\nBody\n    indented body\n"
        )
        content, metadata = GFMReader({"PATH": root}).read_source(str(article))
        assert metadata["summary"] == "First line\nsecond line"
        assert metadata["tags"] == "example"
        assert content == "Body\n    indented body"
