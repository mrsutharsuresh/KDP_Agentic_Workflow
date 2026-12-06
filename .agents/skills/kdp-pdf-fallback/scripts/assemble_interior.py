"""Build and verify a KDP paperback interior from approved page images."""

import argparse
from dataclasses import dataclass
import json
from math import isclose
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps
from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError
from pypdf.generic import NameObject
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


POINTS_PER_INCH = 72
BLEED = 0.125
SAFE_MARGIN = 0.375
MIN_PPI = 300
IMAGE_FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG",
                 ".tif": "TIFF", ".tiff": "TIFF"}


@dataclass(frozen=True)
class Page:
    image: Path
    full_bleed: bool


def parse_pages(manifest, add_blank_backs, bleed, expected_count):
    if manifest.stat().st_size > 1_000_000:
        raise ValueError("The page manifest exceeds 1 MB.")
    entries = json.loads(manifest.read_text(encoding="utf-8-sig"))
    if not isinstance(entries, list):
        raise ValueError("The page manifest must be an ordered JSON array.")
    if len(entries) > expected_count:
        raise ValueError("The manifest has more entries than the expected page count.")

    pages = []
    for position, entry in enumerate(entries, start=1):
        if entry is None:
            pages.append(None)
            continue
        if not isinstance(entry, dict) or entry.keys() - {"image", "kind", "full_bleed"}:
            raise ValueError(f"Manifest item {position} has an unsupported page declaration.")
        name = entry.get("image")
        kind = entry.get("kind", "coloring")
        full_bleed = entry.get("full_bleed", False)
        if (not isinstance(name, str) or not name or kind not in ("coloring", "other")
                or not isinstance(full_bleed, bool)):
            raise ValueError(f"Manifest item {position} needs an image and valid page options.")
        if full_bleed and not bleed:
            raise ValueError(f"Manifest item {position} requires the --bleed option.")

        relative = Path(name)
        if relative.anchor:
            raise ValueError(f"Manifest item {position} must use a relative artwork path.")
        image = (manifest.parent / relative).resolve(strict=True)
        # Keep manifests portable and limit image reads to the project containing the manifest.
        if (not image.is_relative_to(manifest.parent) or not image.is_file()
                or image.suffix.lower() not in IMAGE_FORMATS):
            raise ValueError(f"Manifest item {position} must point to a supported local artwork file within the project.")
        pages.append(Page(image, full_bleed))
        if add_blank_backs and kind == "coloring":
            pages.append(None)

    if len(pages) != expected_count:
        raise ValueError(f"The manifest expands to {len(pages)} pages. Expected {expected_count}.")
    if all(page is None for page in pages):
        raise ValueError("The interior needs artwork.")
    return pages


def gutter_for(count):
    for last_page, margin in ((150, 0.375), (300, 0.5), (500, 0.625), (700, 0.75)):
        if count <= last_page:
            return margin
    return 0.875


def page_bounds(position, trim, bleed, gutter, full_bleed):
    width, height = trim
    if full_bleed:
        return 0, 0, width + BLEED, height + 2 * BLEED

    # In a left-to-right book the page-one gutter is on the left.
    right_hand = position % 2 == 1
    trim_x = BLEED if bleed and not right_hand else 0
    trim_y = BLEED if bleed else 0
    left_margin = gutter if right_hand else SAFE_MARGIN
    return (trim_x + left_margin, trim_y + SAFE_MARGIN,
            width - gutter - SAFE_MARGIN, height - 2 * SAFE_MARGIN)


def load_artwork(path, mode):
    with Image.open(path, formats=[IMAGE_FORMATS[path.suffix.lower()]]) as source:
        if getattr(source, "n_frames", 1) != 1:
            raise ValueError("Expected a single-frame image.")
        if source.width * source.height > 50_000_000:
            raise ValueError("Artwork exceeds 50 million pixels.")
        oriented = ImageOps.exif_transpose(source)
        if "A" in oriented.getbands() or "transparency" in oriented.info:
            rgba = oriented.convert("RGBA")
            flattened = Image.new("RGB", rgba.size, "white")
            flattened.paste(rgba, mask=rgba.getchannel("A"))
            oriented = flattened
        return oriented.convert(mode)


def draw_artwork(pdf, image, bounds, full_bleed):
    left, bottom, width, height = bounds
    horizontal = width / image.width
    vertical = height / image.height
    if full_bleed and not isclose(horizontal, vertical, rel_tol=0.01):
        raise ValueError(f"Full-bleed artwork must match the {width:g} x {height:g} in PDF area within 1%.")
    scale = max(horizontal, vertical) if full_bleed else min(horizontal, vertical)
    ppi = 1 / scale
    if ppi < MIN_PPI - 1e-7:
        raise ValueError(f"Effective resolution is {ppi:.1f} PPI. Supply artwork at least {MIN_PPI} PPI at its placed size.")
    placed_width, placed_height = image.width * scale, image.height * scale
    x = left + (width - placed_width) / 2
    y = bottom + (height - placed_height) / 2
    pdf.drawImage(ImageReader(image), x * POINTS_PER_INCH, y * POINTS_PER_INCH,
                  placed_width * POINTS_PER_INCH, placed_height * POINTS_PER_INCH)
    return ppi


def render_pdf(path, pages, trim, bleed, color):
    width, height = trim
    page_size = ((width + (BLEED if bleed else 0)) * POINTS_PER_INCH,
                 (height + (2 * BLEED if bleed else 0)) * POINTS_PER_INCH)
    pdf = canvas.Canvas(str(path), pagesize=page_size, pageCompression=1)
    gutter = gutter_for(len(pages))
    minimum_ppi = float("inf")
    for position, page in enumerate(pages, start=1):
        if page is not None:
            bounds = page_bounds(position, trim, bleed, gutter, page.full_bleed)
            try:
                with load_artwork(page.image, "RGB" if color else "L") as image:
                    ppi = draw_artwork(pdf, image, bounds, page.full_bleed)
            except (OSError, ValueError, Image.DecompressionBombError) as error:
                raise ValueError(f"Page {position} ({page.image.name}): {error}") from error
            minimum_ppi = min(minimum_ppi, ppi)
        pdf.showPage()
    pdf.save()
    return page_size, minimum_ppi


def finalize_pdf(raw, ready, pages, page_size):
    # Remove ReportLab's default metadata and its unused font setup on these image-only pages.
    with raw.open("rb") as source:
        writer = PdfWriter(clone_from=source)
        for page in writer.pages:
            content = page.get_contents()
            content.operations = [(operands, operator) for operands, operator in content.operations
                                  if operator not in (b"BT", b"ET", b"Tf", b"TL")]
            page.replace_contents(content)
            page["/Resources"].pop(NameObject("/Font"), None)
        writer.compress_identical_objects()
        writer.metadata = None
        with ready.open("wb") as target:
            writer.write(target)

    if ready.stat().st_size > 650_000_000:
        raise ValueError("The generated PDF exceeds KDP's 650 MB upload limit.")
    with ready.open("rb") as stream:
        pdf = PdfReader(stream, strict=True)
        if pdf.is_encrypted or pdf.metadata is not None or len(pdf.pages) != len(pages):
            raise ValueError("The generated PDF failed its document preflight.")
        for number, (page, expected) in enumerate(zip(pdf.pages, pages), start=1):
            box = page.mediabox
            if (page.rotation or float(box.left) or float(box.bottom)
                    or not isclose(float(box.width), page_size[0], abs_tol=0.001)
                    or not isclose(float(box.height), page_size[1], abs_tol=0.001)):
                raise ValueError(f"Generated page {number} has unexpected page geometry.")
            if page["/Resources"].get("/Font"):
                raise ValueError(f"Generated page {number} has unexpected font resources.")
            content = page.get_contents()
            drawings = sum(operator == b"Do" for _, operator in content.operations) if content is not None else 0
            if drawings != (expected is not None):
                raise ValueError(f"Generated page {number} has unexpected artwork or blank status.")


def validate_output(output):
    if output.suffix.lower() != ".pdf":
        raise ValueError("--output must end in .pdf.")
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"Output already exists: {output}")


def publish_verified(raw, output, pages, page_size):
    ready = raw.with_name("verified.pdf")
    finalize_pdf(raw, ready, pages, page_size)
    # Same-volume publication exposes only the complete PDF and never replaces an existing final.
    output.hardlink_to(ready)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path, help="Ordered JSON page manifest")
    parser.add_argument("--output", required=True, type=Path, help="New interior PDF in an existing folder")
    parser.add_argument("--trim", required=True, nargs=2, type=float, metavar=("WIDTH", "HEIGHT"),
                        help="Selected paperback trim in inches")
    parser.add_argument("--page-count", required=True, type=int, help="Expected even page count including blanks")
    parser.add_argument("--blank-backs", action="store_true", help="Insert a blank after each coloring page")
    parser.add_argument("--bleed", action="store_true", help="Use KDP's larger bleed PDF dimensions on all pages")
    parser.add_argument("--color", action="store_true", help="Embed RGB artwork for a color-ink interior")
    args = parser.parse_args()
    width, height = args.trim
    if not (4 <= width <= 8.5 and 6 <= height <= 11.69):
        parser.error("Trim must be within the KDP cover calculator's 4–8.5 x 6–11.69 in ranges.")
    if not 24 <= args.page_count <= 828 or args.page_count % 2:
        parser.error("--page-count must be an even number from 24 to 828. Verify your trim and ink/paper limits separately.")
    try:
        validate_output(args.output)
        manifest = args.manifest.resolve(strict=True)
        pages = parse_pages(manifest, args.blank_backs, args.bleed, args.page_count)
        with TemporaryDirectory(prefix="kdp-interior-", dir=args.output.parent) as staging:
            raw = Path(staging) / "artwork.pdf"
            page_size, minimum_ppi = render_pdf(raw, pages, args.trim, args.bleed, args.color)
            publish_verified(raw, args.output, pages, page_size)
    except (OSError, ValueError, PdfReadError) as error:
        print(f"PDF assembly failed: {error}", file=sys.stderr)
        return 1

    blank_count = pages.count(None)
    print(f"Verified {len(pages)} pages ({blank_count} blank), "
          f"{page_size[0] / POINTS_PER_INCH:g} x {page_size[1] / POINTS_PER_INCH:g} in PDF pages, "
          f"minimum effective resolution {minimum_ppi:.1f} PPI.")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
