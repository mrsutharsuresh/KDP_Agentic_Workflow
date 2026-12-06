"""Export a completed paperback cover wrap at exact KDP template dimensions."""

import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image
from pypdf.errors import PdfReadError
from reportlab.pdfgen import canvas

from assemble_interior import (
    IMAGE_FORMATS, POINTS_PER_INCH, Page, draw_artwork, load_artwork, publish_verified,
    validate_output,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, type=Path, help="Completed front, spine and back wrap")
    parser.add_argument("--size", required=True, nargs=2, type=float, metavar=("WIDTH", "HEIGHT"),
                        help="Overall template width and height in inches, including bleed")
    parser.add_argument("--output", required=True, type=Path, help="New one-page cover PDF")
    args = parser.parse_args()
    width, height = args.size
    if not (8 <= width <= 22 and 6 <= height <= 12):
        parser.error("--size must be the overall paperback cover size in inches.")
    if args.image.suffix.lower() not in IMAGE_FORMATS:
        parser.error("The cover image must be a PNG, JPEG or TIFF.")

    try:
        validate_output(args.output)
        page_size = (width * POINTS_PER_INCH, height * POINTS_PER_INCH)
        with TemporaryDirectory(prefix="kdp-cover-", dir=args.output.parent) as staging:
            raw = Path(staging) / "artwork.pdf"
            with load_artwork(args.image, "CMYK") as image:
                ratio = width / height
                if abs(image.width - ratio * image.height) > max(1, ratio):
                    raise ValueError("Rasterize the complete cover at the overall template aspect ratio.")
                pdf = canvas.Canvas(str(raw), pagesize=page_size, pageCompression=1)
                ppi = draw_artwork(pdf, image, (0, 0, width, height), full_bleed=True)
                pdf.showPage()
                pdf.save()
            publish_verified(raw, args.output, [Page(args.image, True)], page_size)
    except (OSError, ValueError, Image.DecompressionBombError, PdfReadError) as error:
        print(f"Cover assembly failed: {error}", file=sys.stderr)
        return 1

    print(f"Verified one {width:g} x {height:g} in CMYK cover page at {ppi:.1f} effective PPI.")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
