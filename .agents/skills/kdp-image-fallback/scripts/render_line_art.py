#!/usr/bin/env python3
"""Render original black-and-white SVG line art to a local print-size PNG."""

import argparse
import io
from pathlib import Path


SVG_NS = "{http://www.w3.org/2000/svg}"
ALLOWED_TAGS = {SVG_NS + tag for tag in ("svg", "g", "path", "rect", "circle", "ellipse", "polyline", "polygon", "line")}
ALLOWED_ATTRS = {
    "width", "height", "viewBox", "preserveAspectRatio", "transform", "d", "points",
    "x", "y", "x1", "y1", "x2", "y2", "rx", "ry", "cx", "cy", "r", "fill",
    "fill-rule", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin",
    "stroke-miterlimit",
}
ALLOWED_PAINTS = {"white", "black", "none", "#fff", "#000", "#ffffff", "#000000"}
MAX_SVG_BYTES = 1024 * 1024
MAX_PIXELS = 36_000_000


def read_line_art(path):
    from lxml import etree

    with path.open("rb") as source:
        raw = source.read(MAX_SVG_BYTES + 1)
    if len(raw) > MAX_SVG_BYTES:
        raise ValueError("SVG exceeds the 1 MiB source limit")

    # Parse only local shape markup. No DTDs, external references or active content.
    parser = etree.XMLParser(
        resolve_entities=False, load_dtd=False, no_network=True, remove_comments=True, remove_pis=True
    )
    try:
        root = etree.fromstring(raw, parser=parser)
    except etree.XMLSyntaxError as error:
        raise ValueError(f"invalid SVG markup: {error}") from None
    if root.tag != f"{SVG_NS}svg" or root.getroottree().docinfo.doctype:
        raise ValueError("expected an SVG document without a DTD")
    if not {"width", "height", "viewBox"}.issubset(root.attrib):
        raise ValueError("set explicit SVG width, height, and viewBox")
    for element in root.iter():
        if element.tag not in ALLOWED_TAGS:
            raise ValueError(f"unsupported SVG element: {element.tag}")
        for name, value in element.attrib.items():
            if name not in ALLOWED_ATTRS:
                raise ValueError(f"unsupported SVG attribute: {name}")
            if name in {"stroke", "fill"} and value.lower() not in ALLOWED_PAINTS:
                raise ValueError(f"unsupported paint: {value}; use black, white, or none")
    return etree.tostring(root)


def render(svg, width, height):
    from reportlab.graphics import renderPM
    from reportlab.graphics.shapes import Drawing, Group
    from svglib.svglib import svg2rlg

    artwork = svg2rlg(io.BytesIO(svg))
    if artwork is None or artwork.width <= 0 or artwork.height <= 0:
        raise ValueError("could not render art at a positive SVG width and height")
    scale = min(width / artwork.width, height / artwork.height)
    centered = Group(artwork)
    centered.translate((width - artwork.width * scale) / 2, (height - artwork.height * scale) / 2)
    centered.scale(scale, scale)
    page = Drawing(width, height)
    page.add(centered)
    result = renderPM.drawToPIL(page, dpi=72, bg=0xFFFFFF, backend="rlPyCairo").convert("RGB")
    darkest, _ = result.getextrema()[0]
    if darkest >= 250:
        raise ValueError("the rendered page contains no visible black artwork")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg", type=Path)
    parser.add_argument("png", type=Path)
    parser.add_argument("--width-px", type=int, required=True)
    parser.add_argument("--height-px", type=int, required=True)
    parser.add_argument("--dpi", type=int, default=300)
    args = parser.parse_args()
    if args.svg.suffix.lower() != ".svg" or args.png.suffix.lower() != ".png":
        parser.error("use .svg input and .png output paths")
    if not 1 <= args.width_px <= 12_000 or not 1 <= args.height_px <= 12_000:
        parser.error("PNG width and height must be between 1 and 12000 pixels")
    if args.width_px * args.height_px > MAX_PIXELS or not 72 <= args.dpi <= 1200:
        parser.error("maximum PNG area is 36 million pixels and DPI must be between 72 and 1200")
    if args.png.exists():
        parser.error(f"output already exists: {args.png}")

    try:
        png = render(read_line_art(args.svg), args.width_px, args.height_px)
        png_bytes = io.BytesIO()
        png.save(png_bytes, "PNG", dpi=(args.dpi, args.dpi))
        target = args.png.open("xb")
        try:
            with target:
                target.write(png_bytes.getbuffer())
        except OSError:
            args.png.unlink(missing_ok=True)
            raise
    except (ImportError, OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{args.png}: {png.width} x {png.height} RGB PNG at {args.dpi} DPI")


if __name__ == "__main__":
    main()
