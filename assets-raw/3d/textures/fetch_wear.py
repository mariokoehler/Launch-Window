"""Fetches the wear and metal textures for the 3D clips into textures/wear/<asset>/ (git-ignored, like the Earth maps): maps of
scratches, smudges, stains and dust that surface.py's wear layer lays over the craft's materials, and two metals. All from
ambientCG (https://ambientcg.com), CC0 1.0 Universal: free for any use, no credit required (credited anyway, in the 3D README's
Sources: "Created using <asset> from ambientCG.com, licensed under CC0 1.0").

    python -I assets-raw/3d/textures/fetch_wear.py

Each archive is extracted into its own folder, keeping only image files with plain names (they're downloaded, so untrusted).
"""
import io
import re
import subprocess
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent / "wear"
RES = "2K-JPG"
ASSETS = {
    "Scratches003": "fine scratches",
    "Scratches005": "scratches, denser",
    "SurfaceImperfections003": "smears and smudges",
    "SurfaceImperfections013": "smudges and stains",
    "SurfaceImperfections015": "dust",
    "Smear004": "smears",
    "Metal009": "brushed metal",
    "Metal029": "black powder-coated metal",
}
SAFE = re.compile(r"^[A-Za-z0-9_.-]+\.(jpg|png)$")


def main():
    OUT.mkdir(exist_ok=True)
    for asset in ASSETS:
        dst = OUT / asset
        if dst.exists() and any(dst.iterdir()):
            print("have", dst)
            continue
        dst.mkdir(exist_ok=True)
        url = f"https://ambientcg.com/get?file={asset}_{RES}.zip"
        # curl, not urllib: this machine's Python has an outdated certificate bundle
        data = subprocess.run(["curl", "-sfL", "-A", "lw-3d/1.0", url], check=True, capture_output=True).stdout
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for info in z.infolist():
                name = Path(info.filename).name
                if info.is_dir() or not SAFE.match(name) or name != info.filename:
                    continue
                (dst / name).write_bytes(z.read(info))
        print("wrote", dst, sorted(p.name for p in dst.iterdir()))


if __name__ == "__main__":
    main()
