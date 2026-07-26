"""Import EPUB books into the JSON contract used by the render pipeline."""

from __future__ import annotations

import json
import posixpath
import re
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree


class InvalidEpubError(ValueError):
    """Raised when an EPUB cannot be converted into chapter JSON."""


class _VisibleTextParser(HTMLParser):
    """Collect visible XHTML text while retaining paragraph boundaries."""

    _BLOCK_TAGS = {"address", "article", "blockquote", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li", "p", "pre", "section"}
    _IGNORED_TAGS = {"head", "nav", "script", "style", "svg", "template"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.paragraphs: list[str] = []
        self._parts: list[str] = []
        self._ignored_depth = 0
        self._title_parts: list[str] = []
        self._in_heading = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in self._IGNORED_TAGS:
            self._ignored_depth += 1
        if tag in self._BLOCK_TAGS and self._parts:
            self._finish_paragraph()
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._in_heading = True

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "br" and self._parts:
            self._parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in self._BLOCK_TAGS:
            self._finish_paragraph()
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._in_heading = False
        if tag in self._IGNORED_TAGS and self._ignored_depth:
            self._ignored_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._ignored_depth:
            return
        if not _normalize_whitespace(data):
            return
        if self._in_heading:
            self._title_parts.append(data)
        else:
            self._parts.append(data)

    def close(self) -> None:
        super().close()
        self._finish_paragraph()

    def _finish_paragraph(self) -> None:
        text = _normalize_whitespace("".join(self._parts))
        if text:
            self.paragraphs.append(text)
        self._parts = []

    @property
    def title(self) -> str:
        return _normalize_whitespace(" ".join(self._title_parts))


def _normalize_whitespace(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


class EpubImporter:
    """Convert an EPUB archive into the chapter JSON import contract."""

    def import_file(self, epub_path: Path, output_path: Path) -> Path:
        epub_path = Path(epub_path)
        output_path = Path(output_path)
        if epub_path.suffix.lower() != ".epub":
            raise InvalidEpubError(f"EPUB input must use the .epub extension: {epub_path}")

        try:
            with zipfile.ZipFile(epub_path) as archive:
                opf_path = self._find_opf(archive)
                spine, title = self._read_package(archive, opf_path)
                chapters = []
                for index, (href, chapter_title) in enumerate(spine, start=1):
                    chapter_path = posixpath.normpath(posixpath.join(posixpath.dirname(opf_path), href))
                    try:
                        xhtml = archive.read(chapter_path).decode("utf-8")
                        parser = _VisibleTextParser()
                        parser.feed(xhtml)
                        parser.close()
                    except (KeyError, UnicodeDecodeError, ValueError) as error:
                        raise InvalidEpubError(f"Unreadable XHTML chapter: {chapter_path}") from error
                    content = "\n\n".join(parser.paragraphs)
                    chapters.append({"index": index, "title": parser.title or chapter_title, "content": content})
                if not chapters:
                    raise InvalidEpubError("EPUB spine contains no readable chapters")
        except InvalidEpubError:
            raise
        except (FileNotFoundError, OSError, zipfile.BadZipFile) as error:
            raise InvalidEpubError(f"Invalid EPUB archive: {epub_path}") from error

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps({"title": title, "chapters": chapters}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return output_path

    @staticmethod
    def _find_opf(archive: zipfile.ZipFile) -> str:
        try:
            container = ElementTree.fromstring(archive.read("META-INF/container.xml"))
            rootfile = next(element for element in container.iter() if element.tag.rsplit("}", 1)[-1] == "rootfile")
            opf_path = rootfile.attrib.get("full-path")
            if not opf_path:
                raise StopIteration
            return posixpath.normpath(unquote(opf_path))
        except (KeyError, ElementTree.ParseError, StopIteration) as error:
            raise InvalidEpubError("EPUB package metadata (OPF) is missing or invalid") from error

    @staticmethod
    def _read_package(archive: zipfile.ZipFile, opf_path: str) -> tuple[list[tuple[str, str]], str]:
        try:
            package = ElementTree.fromstring(archive.read(opf_path))
        except (KeyError, ElementTree.ParseError, UnicodeDecodeError) as error:
            raise InvalidEpubError(f"Unable to read OPF package: {opf_path}") from error

        manifest: dict[str, tuple[str, str]] = {}
        title = "Untitled"
        for element in package.iter():
            local = element.tag.rsplit("}", 1)[-1]
            if local == "title" and _normalize_whitespace(element.text or ""):
                title = _normalize_whitespace(element.text or "")
            elif local == "item":
                item_id = element.attrib.get("id")
                href = element.attrib.get("href")
                if item_id and href:
                    manifest[item_id] = (unquote(href), element.attrib.get("media-type", ""))

        spine_element = next((element for element in package.iter() if element.tag.rsplit("}", 1)[-1] == "spine"), None)
        if spine_element is None:
            raise InvalidEpubError("EPUB package is missing a spine")
        spine = []
        for itemref in spine_element:
            if itemref.tag.rsplit("}", 1)[-1] != "itemref":
                continue
            item = manifest.get(itemref.attrib.get("idref", ""))
            if item and item[1] in {"application/xhtml+xml", "text/html", "application/xml"}:
                spine.append((item[0], ""))
        if not spine:
            raise InvalidEpubError("EPUB spine contains no XHTML chapters")
        return spine, title
