import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

_cache = {}


def _load(path):
    if path not in _cache:
        blob = hb.Blob.from_file_path(path)
        _cache[path] = (TTFont(path), hb.Face(blob))
    return _cache[path]


def shape(text, path, size, axes=None, features=None, tracking=0.0):
    tt, face = _load(path)
    font = hb.Font(face)
    if axes:
        font.set_variations(axes)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {"kern": True, "liga": True})
    upem = face.upem
    scale = size / upem
    glyphset = tt.getGlyphSet(location=axes or {})
    order = tt.getGlyphOrder()
    glyphs = []
    x = 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        glyphs.append((order[info.codepoint], x + pos.x_offset * scale, pos.y_offset * scale))
        x += pos.x_advance * scale + tracking * size
    width = x - (tracking * size if glyphs else 0)
    return glyphs, width, glyphset, scale


def text_path(text, path, size, x, y, axes=None, anchor="start", tracking=0.0, precision=1,
              features=None):
    glyphs, width, glyphset, scale = shape(text, path, size, axes, features, tracking)
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    pen = SVGPathPen(glyphset, ntos=lambda v: f"{v:.{precision}f}".rstrip("0").rstrip("."))
    for name, gx, gy in glyphs:
        tpen = TransformPen(pen, (scale, 0, 0, -scale, x + gx, y - gy))
        glyphset[name].draw(tpen)
    return pen.getCommands(), width
