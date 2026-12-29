#!/usr/bin/env python3
"""Optional authoring tool to refresh the self-hosted Japanese variable font.
Supply NotoSansJP[wght].ttf (OFL). Only this tool needs fonttools[woff].
"""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from build import make_pages
from fontTools import subset
from fontTools.ttLib import TTFont
from library import ASSETS


def subset_japanese(original):
    text = "".join(make_pages().values()) + (ASSETS / "site.js").read_text(encoding="utf-8")
    used = set(text)
    target = ASSETS / "fonts" / "japanese.woff2"
    with TTFont(original) as src:
        if not any(a.axisTag == "wght" and a.maxValue >= 900 for a in src["fvar"].axes):
            raise ValueError("Expected the Noto Sans JP variable font")
        available = src.getBestCmap()
        unsupported = sorted(ch for ch in used if ch.isprintable() and ord(ch) not in available)
    if unsupported:
        print("Characters rendered using fallback fonts:", " ".join(unsupported))
    with TemporaryDirectory() as directory:
        glyphs = Path(directory) / "glyphs.txt"
        glyphs.write_text("".join(sorted(used)), encoding="utf-8")
        dest = glyphs.with_suffix(".woff2")
        subset.main(
            [
                str(original),
                "--text-file=" + str(glyphs),
                "--unicodes=U+0020-007E,U+3000-30FF,U+FF01-FF60,U+2000-206F",
                "--layout-features=*",
                "--flavor=woff2",
                "--output-file=" + str(dest),
            ]
        )
        with TTFont(dest) as result:
            if set(map(ord, used)).intersection(available) - result.getBestCmap().keys():
                raise ValueError("Missing characters after subsetting")
        target.write_bytes(dest.read_bytes())
    print(f"Refreshed {target.name} ({target.stat().st_size:,} bytes)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    subset_japanese(parser.parse_args().original)
