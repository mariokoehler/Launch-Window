"""Fetches the Moon's map for the 3D clips into textures/moon/ (git-ignored: large, and fetching it
again is cheap): NASA's CGI Moon Kit colour map (Lunar Reconnaissance Orbiter Camera, polar gaps
filled), 4096 x 2048, public domain (NASA Scientific Visualization Studio, "CGI Moon Kit", 2019).

    python assets-raw/3d/textures/fetch_moon.py
"""
import io
import subprocess
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
OUT = Path(__file__).resolve().parent / "moon"
URL = "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_4k.tif"


def main():
    OUT.mkdir(exist_ok=True)
    dst = OUT / "color.jpg"
    if dst.exists():
        print("have", dst)
        return
    # curl, not urllib: this machine's Python has an outdated certificate bundle
    data = subprocess.run(["curl", "-sfL", "-A", "lw-3d/1.0", URL], check=True, capture_output=True).stdout
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im.save(dst, quality=92)
    print("wrote", dst, im.size)


if __name__ == "__main__":
    main()
