"""Render a generated SVG to a temporary PNG for visual inspection."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

svg = Path(sys.argv[1]).resolve()
work = Path(tempfile.mkdtemp(prefix="excalidraw-preview-"))
png = work / "preview.png"
if shutil.which("qlmanage"):
    # Quick Look crops rectangular canvases. Pad to a square before rendering.
    text = svg.read_text(encoding="utf-8")
    size = re.search(r'width="(\d+)" height="(\d+)" viewBox="0 0 \d+ \d+"', text)
    side = max(map(int, size.groups()))
    square = work / "square.svg"
    square.write_text(text.replace(size.group(), f'width="{side}" height="{side}" viewBox="0 0 {side} {side}"', 1),
                      encoding="utf-8")
    subprocess.run(["qlmanage", "-t", "-s", str(side), "-o", work, square],
                   stdout=subprocess.DEVNULL, check=True)
    Path(str(square) + ".png").replace(png)
    square.unlink()
elif shutil.which("rsvg-convert"):
    subprocess.run(["rsvg-convert", "-o", png, svg], check=True)
else:
    sys.exit("Install rsvg-convert or use macOS Quick Look to preview the SVG.")
if not png.is_file() or not png.stat().st_size:
    sys.exit("Preview rendering failed")
print(png)
