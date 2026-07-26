import json
import zipfile
from pathlib import Path

import pytest

from services.epub_importer import EpubImporter, InvalidEpubError


def make_epub(path: Path, *, include_opf=True, include_spine=True) -> None:
    with zipfile.ZipFile(path, "w") as archive:
        if include_opf:
            archive.writestr(
                "META-INF/container.xml",
                '<?xml version="1.0"?><container><rootfiles><rootfile full-path="OEBPS/package.opf"/></rootfiles></container>',
            )
            spine = '<spine><itemref idref="chapter-1"/><itemref idref="chapter-2"/></spine>' if include_spine else ""
            archive.writestr(
                "OEBPS/package.opf",
                f'<package><metadata><dc:title xmlns:dc="http://purl.org/dc/elements/1.1/">A Novel</dc:title></metadata><manifest><item id="chapter-1" href="one.xhtml" media-type="application/xhtml+xml"/><item id="chapter-2" href="two.xhtml" media-type="application/xhtml+xml"/></manifest>{spine}</package>',
            )
            archive.writestr("OEBPS/one.xhtml", "<html><body><h1>One</h1><p>Ánh sáng <b>đầu tiên</b>.</p><nav>Skip me</nav></body></html>")
            archive.writestr("OEBPS/two.xhtml", "<html><body><h1>Two</h1><p>Second chapter.</p></body></html>")


def test_imports_valid_epub_in_spine_order_and_preserves_utf8(tmp_path):
    epub = tmp_path / "book.epub"
    output = tmp_path / "chapter.json"
    make_epub(epub)

    result = EpubImporter().import_file(epub, output)
    payload = json.loads(result.read_text(encoding="utf-8"))

    assert result == output
    assert payload["title"] == "A Novel"
    assert [chapter["title"] for chapter in payload["chapters"]] == ["One", "Two"]
    assert payload["chapters"][0]["content"] == "Ánh sáng đầu tiên."
    assert "Skip me" not in payload["chapters"][0]["content"]
    assert "Ánh sáng" in output.read_text(encoding="utf-8")


@pytest.mark.parametrize("builder", [lambda path: path.write_bytes(b"not a zip"), lambda path: make_epub(path, include_opf=False), lambda path: make_epub(path, include_spine=False), lambda path: zipfile.ZipFile(path, "w").close()])
def test_invalid_epub_variants_raise(tmp_path, builder):
    epub = tmp_path / "invalid.epub"
    builder(epub)

    with pytest.raises(InvalidEpubError):
        EpubImporter().import_file(epub, tmp_path / "chapter.json")
