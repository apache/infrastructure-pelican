import tempfile
import unittest
from pathlib import Path

from pelican.utils import slugify

from plugins.gfm import GFMReader


class GfmMetadataTest(unittest.TestCase):
    def test_explicit_slug_overrides_article_title(self):
        with tempfile.TemporaryDirectory() as root:
            article = Path(root) / "articles" / "example.md"
            article.parent.mkdir()
            article.write_text("Title: Example title\nSlug: custom-name\n\nBody\n")
            reader = GFMReader({"PATH": root})
            content, metadata = reader.read_source(str(article))
            self.assertEqual(metadata["slug"], "custom-name")
            self.assertEqual(metadata["title"], "Example title")
            self.assertEqual(content, "Body")

    def test_article_without_slug_uses_title(self):
        with tempfile.TemporaryDirectory() as root:
            article = Path(root) / "articles" / "example.md"
            article.parent.mkdir()
            article.write_text("Title: Example title\n\nBody\n")
            reader = GFMReader({"PATH": root})
            _, metadata = reader.read_source(str(article))
            self.assertEqual(metadata["slug"], slugify("Example title", ()))


if __name__ == "__main__":
    unittest.main()
