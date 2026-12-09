"""libmypaint (MyPaint's brush engine) from Python, through ctypes: a canvas, real brushes from the
mypaint-brushes collection, strokes with pressure, and the pixels back. Only the glue; the brushes and
the painting are libmypaint's. (Its own Python bindings can paint but cannot hand the pixels back.)"""

import colorsys
import ctypes as C
import math
from pathlib import Path

import numpy as np

BRUSHES = "/usr/share/mypaint-data/2.0/brushes"
TILE, ONE = 64, 1 << 15                       # libmypaint's tile size, and 1.0 in its 15-bit fixed point

L = C.CDLL("libmypaint-1.5.so.1")
P = C.c_void_p
L.mypaint_fixed_tiled_surface_new.restype, L.mypaint_fixed_tiled_surface_new.argtypes = P, [C.c_int, C.c_int]
L.mypaint_fixed_tiled_surface_interface.restype, L.mypaint_fixed_tiled_surface_interface.argtypes = P, [P]
L.mypaint_brush_new.restype = P
L.mypaint_brush_from_string.argtypes = [P, C.c_char_p]
L.mypaint_brush_setting_from_cname.restype, L.mypaint_brush_setting_from_cname.argtypes = C.c_int, [C.c_char_p]
L.mypaint_brush_set_base_value.argtypes = [P, C.c_int, C.c_float]
L.mypaint_brush_get_base_value.restype, L.mypaint_brush_get_base_value.argtypes = C.c_float, [P, C.c_int]
L.mypaint_brush_new_stroke.argtypes = [P]
L.mypaint_brush_unref.argtypes = [P]
L.mypaint_brush_stroke_to.argtypes = [P, P] + [C.c_float] * 5 + [C.c_double]
L.mypaint_surface_begin_atomic.argtypes = [P]
L.mypaint_surface_end_atomic.argtypes = [P, P]


class TileRequest(C.Structure):
    _fields_ = [("tx", C.c_int), ("ty", C.c_int), ("readonly", C.c_int), ("buffer", C.POINTER(C.c_uint16)),
                ("context", P), ("thread_id", C.c_int), ("mipmap_level", C.c_int)]


L.mypaint_tile_request_init.argtypes = [C.POINTER(TileRequest), C.c_int, C.c_int, C.c_int, C.c_int]
L.mypaint_tiled_surface_tile_request_start.argtypes = [P, C.POINTER(TileRequest)]
L.mypaint_tiled_surface_tile_request_end.argtypes = [P, C.POINTER(TileRequest)]


def setting(name):
    return L.mypaint_brush_setting_from_cname(name.encode())


class Canvas:
    """A canvas primed with a ground colour (r, g, b in 0-1), in pixels."""

    def __init__(self, width, height, ground):
        self.w, self.h = width, height
        self.fs = L.mypaint_fixed_tiled_surface_new(width, height)
        self.surface = L.mypaint_fixed_tiled_surface_interface(self.fs)
        self.presets = {}
        for _, _, tile in self.tiles(write=True):
            tile[..., :3] = (np.array(ground) * ONE).astype(np.uint16)
            tile[..., 3] = ONE

    def tiles(self, write=False):
        for ty in range(math.ceil(self.h / TILE)):
            for tx in range(math.ceil(self.w / TILE)):
                r = TileRequest()
                L.mypaint_tile_request_init(C.byref(r), 0, tx, ty, 0 if write else 1)
                L.mypaint_tiled_surface_tile_request_start(self.fs, C.byref(r))
                yield tx, ty, np.ctypeslib.as_array(r.buffer, shape=(TILE, TILE, 4))
                L.mypaint_tiled_surface_tile_request_end(self.fs, C.byref(r))

    def stroke(self, preset, radius, colour, opacity, points, pressures, speed):
        """One stroke with a MyPaint brush: radius in px, colour (r, g, b), opacity 0-1 (scaling the
        brush's own), points in px, a pressure (0-1) at each, and the brush's speed in px/s."""
        if preset not in self.presets:
            self.presets[preset] = Path(f"{BRUSHES}/{preset}.myb").read_bytes()
        b = L.mypaint_brush_new()
        L.mypaint_brush_from_string(b, self.presets[preset])
        h, s, v = colorsys.rgb_to_hsv(*colour)
        for name, value in (("color_h", h), ("color_s", s), ("color_v", v), ("radius_logarithmic", math.log(radius))):
            L.mypaint_brush_set_base_value(b, setting(name), value)
        L.mypaint_brush_set_base_value(b, setting("opaque"), L.mypaint_brush_get_base_value(b, setting("opaque")) * opacity)
        if opacity < 1:                           # so the stroke, not each overlapping dab, has that opacity
            L.mypaint_brush_set_base_value(b, setting("opaque_linearize"), 0.9)
        L.mypaint_brush_new_stroke(b)
        L.mypaint_surface_begin_atomic(self.surface)
        L.mypaint_brush_stroke_to(b, self.surface, points[0][0], points[0][1], 0, 0, 0, 1.0)   # set down, unpainted
        for (x0, y0), (x, y), p in zip(points, points[1:], pressures[1:]):
            L.mypaint_brush_stroke_to(b, self.surface, x, y, p, 0, 0, max(1e-3, math.dist((x0, y0), (x, y)) / speed))
        L.mypaint_surface_end_atomic(self.surface, None)
        L.mypaint_brush_unref(b)

    def pixels(self):
        """The painting as an RGB array of bytes, height x width x 3."""
        out = np.zeros((math.ceil(self.h / TILE) * TILE, math.ceil(self.w / TILE) * TILE, 3), np.float32)
        for tx, ty, tile in self.tiles():
            out[ty * TILE:(ty + 1) * TILE, tx * TILE:(tx + 1) * TILE] = tile[..., :3] / ONE
        return (np.clip(out[:self.h, :self.w], 0, 1) * 255).astype(np.uint8)
