#!/usr/bin/env python3
"""Print an EPUB's spine order, section files and word counts.

Use this before synthesis to check whether sections are real chapters
or arbitrary chunks such as index_split_000.html.
"""
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

def main(path):
    z = zipfile.ZipFile(path)
    opf = [n for n in z.namelist() if n.endswith(".opf")][0]
    root = ET.fromstring(z.read(opf))
    ns = {"opf": "http://www.idpf.org/2007/opf"}
    manifest = {i.get("id"): i.get("href") for i in root.findall(".//opf:item", ns)}
    spine = [manifest.get(i.get("idref")) for i in root.findall(".//opf:itemref", ns)]
    total = 0
    for i, href in enumerate(spine, 1):
        cand = [n for n in z.namelist() if n.endswith("/" + href) or n == href]
        words = 0
        head = ""
        if cand:
            raw = z.read(cand[0]).decode("utf-8", errors="ignore")
            txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw)).strip()
            words = len(txt.split())
            head = txt[:90]
        total += words
        print(f"{i:3d} {href:45s} {words:7d} words | {head}")
    print(f"\nTotal: {total} words in {len(spine)} spine items")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: inspect_epub.py your-book.epub")
    main(sys.argv[1])
