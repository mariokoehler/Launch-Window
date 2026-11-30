"""Fetches the Earth's maps for the 3D clips into textures/earth/ (git-ignored: they're large, and
fetching them again is cheap). Both are NASA imagery, public domain, from Wikimedia Commons:

- day: "Whole world - land and oceans" (NASA Visible Earth, Blue Marble: the land and the oceans
  without clouds), 8192 x 4096;
- night: "The earth at night" (NASA, Black Marble 2012: the city lights), scaled to 8192 x 4096;
- day24k: "Whole world - land and oceans 12000" (the same Blue Marble at 24000 x 12000, kept at full size: earth.py's
  LW_EARTH_HQ reads it, sharp enough for low orbit).

The clouds are drawn by the shader (earth.py), not from a map.

    python assets-raw/3d/textures/fetch_earth.py
"""
import io
import subprocess
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
OUT = Path(__file__).resolve().parent / "earth"
MAPS = {
    "day.jpg": "https://upload.wikimedia.org/wikipedia/commons/4/4d/Whole_world_-_land_and_oceans.jpg",
    "night.jpg": "https://upload.wikimedia.org/wikipedia/commons/b/ba/The_earth_at_night.jpg",
    "day24k.jpg": "https://upload.wikimedia.org/wikipedia/commons/8/8f/Whole_world_-_land_and_oceans_12000.jpg",
}
SIZE = (8192, 4096)
FULL = {"day24k.jpg"}                     # kept at their own size


def main():
    OUT.mkdir(exist_ok=True)
    for name, url in MAPS.items():
        dst = OUT / name
        if dst.exists():
            print("have", dst)
            continue
        # curl, not urllib: this machine's Python has an outdated certificate bundle
        data = subprocess.run(["curl", "-sfL", "-A", "lw-3d/1.0", url], check=True,
                              capture_output=True).stdout
        if name in FULL:
            dst.write_bytes(data)
            print("wrote", dst)
            continue
        im = Image.open(io.BytesIO(data)).convert("RGB")
        if im.size != SIZE:
            im = im.resize(SIZE, Image.LANCZOS)
        im.save(dst, quality=92)
        print("wrote", dst, im.size)


if __name__ == "__main__":
    main()
