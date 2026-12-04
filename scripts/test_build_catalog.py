#!/usr/bin/env python3
"""Unit tests for build_catalog.py."""

import json
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from build_catalog import build_catalog, clean_app_name, collect_svg_groups


def write_minimal_png(path: Path, width: int = 128, height: int = 128) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image

        Image.new("RGBA", (width, height), (60, 140, 255, 255)).save(path, format="PNG")
        return
    except ImportError:
        pass

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + (b"\x3c\x8c\xff\xff" * width) for _ in range(height))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    path.write_bytes(png)


class BuildCatalogTests(unittest.TestCase):
    def test_clean_app_name(self) -> None:
        self.assertEqual(clean_app_name("com.discordapp.Discord"), "Discord")
        self.assertEqual(clean_app_name("org.mozilla.firefox"), "Firefox")
        self.assertEqual(clean_app_name("visual-studio-code"), "Visual Studio Code")
        self.assertEqual(clean_app_name("obs-studio-macos"), "OBS Studio")
        self.assertEqual(clean_app_name("myCoolApp-dark@2x"), "My Cool App")

    def test_synthetic_png_build(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sources = root / "sources"
            custom = root / "custom"
            out = root / "dist"
            write_minimal_png(custom / "com.discordapp.Discord.png")
            write_minimal_png(sources / "IconSet-Tahoe-Style-Linux-Mac" / "Icons" / "Cursor-tahoe.png")

            summary = build_catalog(sources, custom, out, "https://example.github.io/wacos-macos-icons")
            self.assertEqual(summary["count"], 2)

            idx = json.loads((out / "index.json").read_text(encoding="utf-8"))
            self.assertEqual(idx["count"], 2)
            names = [e["name"] for e in idx["icons"]]
            self.assertIn("Discord", names)
            self.assertIn("Cursor", names)
            for e in idx["icons"]:
                self.assertTrue((out / e["thumb"]).is_file())
                self.assertTrue((out / e["url"]).is_file())

    def test_svg_group_dedup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "apps"
            d.mkdir()
            (d / "firefox.svg").write_text("<svg/>", encoding="utf-8")
            (d / "firefox-esr.svg").write_text("<svg/>", encoding="utf-8")
            groups = collect_svg_groups(d)
            self.assertEqual(len(groups), 2)


if __name__ == "__main__":
    unittest.main()
