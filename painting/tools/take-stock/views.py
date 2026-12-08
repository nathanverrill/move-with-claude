"""Ways of looking at a painting without changing it. Reads the painting (PNG) on stdin and writes
one view of it (PNG) on stdout; take_stock.py calls it for each view, on the current painting.

    docker compose run --rm -T preview python3 tools/take-stock/views.py <view> [degrees] < painting.png > view.png

Which ways of looking taking stock uses is listed in the take-stock skill; each is made here:

- fresh:  the painting as it is, for a reviewer who has seen nothing before (looking away, then back)
- tilt:   turned some degrees (counterclockwise), like tilting the head (geometry, proportion, crooked lines)
- blur:   blurred, like squinting (values, masses, what reads first)
- flip:   mirrored left to right, like looking in a mirror (balance, lean, symmetry)
- far:    shrunk to FAR_PX wide, like stepping back across the room (large structure)
"""

import io
import sys

from PIL import Image, ImageFilter

BLUR, FAR_PX = 0.012, 160                  # blur radius as a share of the width; px
GREY = (128, 128, 128)

VIEWS = {
    "fresh": lambda img, _: img,
    "tilt": lambda img, deg: img.rotate(deg, resample=Image.BICUBIC, expand=True, fillcolor=GREY),
    "blur": lambda img, _: img.filter(ImageFilter.GaussianBlur(BLUR * img.width)),
    "flip": lambda img, _: img.transpose(Image.FLIP_LEFT_RIGHT),
    "far": lambda img, _: img.resize((FAR_PX, round(FAR_PX * img.height / img.width)), Image.LANCZOS),
}


if __name__ == "__main__":
    img = Image.open(io.BytesIO(sys.stdin.buffer.read())).convert("RGB")
    out = io.BytesIO()
    VIEWS[sys.argv[1]](img, float(sys.argv[2]) if len(sys.argv) > 2 else 0.0).save(out, "PNG")
    sys.stdout.buffer.write(out.getvalue())
