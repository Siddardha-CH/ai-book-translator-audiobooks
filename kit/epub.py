"""Write a book's Markdown as an EPUB: chapters, contents page, cover."""

from __future__ import annotations

import html
import re
import uuid
import zipfile
from pathlib import Path

import markdown
from lxml import etree
from lxml import html as lxml_html

from .languages import RIGHT_TO_LEFT

XHTML = "http://www.w3.org/1999/xhtml"
STYLE = """body { line-height: 1.5; margin: 0 5%; }
h1 { margin: 2em 0 1.5em; line-height: 1.25; }
p { margin: 0; text-indent: 1.3em; }
h1 + p, h2 + p, h3 + p, hr + p, blockquote p, li p { text-indent: 0; }
blockquote { margin: 1em 1.5em; }
table { border-collapse: collapse; } td, th { padding: .2em .6em; border: 1px solid #888; }
"""


def _image_type(data: bytes) -> tuple[str, str] | None:
    for start, kind, ext in ((b"\xff\xd8", "image/jpeg", "jpg"), (b"\x89PNG", "image/png", "png"),
                             (b"GIF8", "image/gif", "gif")):
        if data.startswith(start):
            return kind, ext
    return None


def _page(title: str, body: str, language: str) -> str:
    direction = ' dir="rtl"' if language in RIGHT_TO_LEFT else ""
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
            f'<html xmlns="{XHTML}" xmlns:epub="http://www.idpf.org/2007/ops" lang="{language}" '
            f'xml:lang="{language}"{direction}><head><title>{html.escape(title)}</title>'
            f'<link rel="stylesheet" type="text/css" href="style.css"/></head>\n<body>{body}</body></html>')


def _to_xhtml(text: str, chapter: int) -> tuple[str, list[tuple[int, str, str]]]:
    """The chapter's markup, and its headings of the first two levels."""
    made = markdown.markdown(text, extensions=["tables", "sane_lists"])
    root = lxml_html.fragment_fromstring(made, create_parent="div")
    for element in list(root.iter("script", "style", "iframe", "img", "object")):
        element.drop_tree()
    headings = []
    for number, element in enumerate(root.iter("h1", "h2")):
        element.set("id", f"s{number}")
        label = " ".join(element.text_content().split())
        if label:
            headings.append((int(element.tag[1]), label, f"c{chapter:04d}.xhtml#s{number}"))
    return etree.tostring(root, encoding="unicode", method="xml"), headings


def write(output: Path, text: str, title: str, author: str | None, language: str,
          cover: bytes | None = None) -> None:
    chapters = [part for part in re.split(r"(?m)^(?=# )", text) if part.strip()]
    identity = uuid.uuid5(uuid.NAMESPACE_URL, f"{title}\n{author}\n{language}\n{len(text)}")
    files, contents = {}, []
    for number, chapter in enumerate(chapters, 1):
        body, headings = _to_xhtml(chapter, number)
        contents += headings
        files[f"c{number:04d}.xhtml"] = _page(headings[0][1] if headings else title, body, language)
    if not contents:
        contents = [(1, title, "c0001.xhtml")]

    # Second-level headings go under the first-level one before them.
    tree: list[tuple[str, str, list[tuple[str, str]]]] = []
    for level, label, place in contents:
        if level == 2 and tree:
            tree[-1][2].append((label, place))
        else:
            tree.append((label, place, []))

    def link(label: str, place: str) -> str:
        return f'<a href="{place}">{html.escape(label)}</a>'

    entries = "".join(
        f"<li>{link(a, b)}" + (f"<ol>{''.join(f'<li>{link(*s)}</li>' for s in subs)}</ol>" if subs else "") + "</li>"
        for a, b, subs in tree)
    files["nav.xhtml"] = _page(title, f'<nav epub:type="toc"><h1>{html.escape(title)}</h1><ol>{entries}</ol></nav>',
                               language)

    count = 0

    def point(label: str, place: str, subs: list[tuple[str, str]]) -> str:
        nonlocal count
        count += 1
        return (f'<navPoint id="n{count}" playOrder="{count}"><navLabel><text>{html.escape(label)}</text></navLabel>'
                f'<content src="{place}"/>' + "".join(point(a, b, []) for a, b in subs) + "</navPoint>")

    points = "".join(point(*entry) for entry in tree)
    files["toc.ncx"] = (  # For older readers.
        '<?xml version="1.0" encoding="utf-8"?>\n<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">'
        f'<head><meta name="dtb:uid" content="urn:uuid:{identity}"/></head>'
        f"<docTitle><text>{html.escape(title)}</text></docTitle><navMap>{points}</navMap></ncx>")

    manifest = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
                '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
                '<item id="style" href="style.css" media-type="text/css"/>']
    spine, extra = [], ""
    image = _image_type(cover) if cover else None
    if image:
        manifest += [f'<item id="cover" href="cover.{image[1]}" media-type="{image[0]}" properties="cover-image"/>',
                     '<item id="coverpage" href="cover.xhtml" media-type="application/xhtml+xml"/>']
        files["cover.xhtml"] = _page(title, f'<div style="text-align:center"><img src="cover.{image[1]}" '
                                            f'alt="{html.escape(title)}" style="max-width:100%"/></div>', language)
        spine.append('<itemref idref="coverpage"/>')
        extra = '<meta name="cover" content="cover"/>'
    for number in range(1, len(chapters) + 1):
        manifest.append(f'<item id="c{number}" href="c{number:04d}.xhtml" media-type="application/xhtml+xml"/>')
        spine.append(f'<itemref idref="c{number}"/>')
    creator = f"<dc:creator>{html.escape(author)}</dc:creator>" if author else ""
    direction = ' page-progression-direction="rtl"' if language in RIGHT_TO_LEFT else ""
    files["book.opf"] = (
        '<?xml version="1.0" encoding="utf-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" version="3.0" '
        'unique-identifier="id"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
        f'<dc:identifier id="id">urn:uuid:{identity}</dc:identifier><dc:title>{html.escape(title)}</dc:title>'
        f"<dc:language>{language}</dc:language>{creator}"
        f'<meta property="dcterms:modified">2000-01-01T00:00:00Z</meta>{extra}</metadata>'
        f'<manifest>{"".join(manifest)}</manifest><spine toc="ncx"{direction}>{"".join(spine)}</spine></package>')
    files["style.css"] = STYLE

    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("mimetype", "application/epub+zip", zipfile.ZIP_STORED)
        archive.writestr("META-INF/container.xml",
                         '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:'
                         'container"><rootfiles><rootfile full-path="OEBPS/book.opf" '
                         'media-type="application/oebps-package+xml"/></rootfiles></container>')
        for name, content in files.items():
            archive.writestr(f"OEBPS/{name}", content)
        if image:
            archive.writestr(f"OEBPS/cover.{image[1]}", cover)
