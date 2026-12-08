"""Turn a scan from an iPhone into a MuJoCo model and view it, with open-source tools:
usd2gltf (OpenUSD) reads Apple's USDZ, trimesh reads GLB, glTF, OBJ, PLY and STL,
obj2mjcf writes the MuJoCo model (MJCF) with CoACD's convex parts for collisions, and
MuJoCo Studio shows it in the browser.

    python capture.py scans/my-room.glb          # out/my-room/my-room/my-room.xml
    python capture.py scans/my-room.glb --view   # and view it at http://localhost:8772
    python capture.py some-model.xml --view      # view any MuJoCo model

Phone scans are y-up and in metres; MuJoCo is z-up. The model is turned upright,
centred, with its lowest point (the floor) on z = 0.

A scan is open and thin, so CoACD splits it at a concavity of 0.02 (its default, 0.05,
merges corners into parts that bulge several cm into free space): a minute or so.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image

USD = {".usd", ".usda", ".usdc", ".usdz"}
MAX_TEXTURE = 2048   # px: the longest side of a texture


def convert(src, out_root="out"):
    src = Path(src)
    out = Path(out_root) / src.stem
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    mesh = src
    if src.suffix.lower() in USD:
        mesh = out / "usd.glb"
        subprocess.run(["usd2gltf", "-i", src, "-o", mesh], check=True)
    scene = trimesh.load(mesh, force="scene")
    scene.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))  # y-up to z-up
    lo, hi = scene.bounds
    scene.apply_translation([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
    for i, g in enumerate(scene.geometry.values()):  # obj2mjcf deletes files named material_0*
        if getattr(g.visual, "material", None) is not None:
            g.visual.material.name = f"{src.stem}_{i}"
    scene.export(out / f"{src.stem}.obj")
    # MuJoCo keeps textures uncompressed: an 8192 px scan texture is 200 MB for the browser to load
    # (obj2mjcf's --texture-resize-percent is undone when it writes the texture again)
    for png in out.glob("*.png"):
        image = Image.open(png)
        if max(image.size) > MAX_TEXTURE:
            image.thumbnail((MAX_TEXTURE, MAX_TEXTURE), Image.LANCZOS)
            image.save(png)
    subprocess.run(["obj2mjcf", "--obj-dir", out, "--save-mjcf", "--compile-model",
                    "--decompose", "--coacd-args.threshold", "0.02"], check=True)
    return out / src.stem / f"{src.stem}.xml"


if __name__ == "__main__":
    xml = sys.argv[1] if sys.argv[1].endswith(".xml") else convert(sys.argv[1])
    print(f"MuJoCo model: {xml}")
    if "--view" in sys.argv:
        os.execvp("mujoco-studio", ["mujoco-studio", "--gfx", "web", "--port", "8772", str(xml)])
