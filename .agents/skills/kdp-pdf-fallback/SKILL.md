---
name: kdp-pdf-fallback
description: Assemble and verify KDP paperback interior and full-wrap cover PDFs from approved artwork when the active agent lacks built-in PDF generation. Supports common paperback trims, bleed, mirrored safe margins, and optional blank backs.
---

# KDP PDF Fallback

Use the active agent's native PDF workflow when available. Otherwise use the local script below for image-based coloring and activity interiors. Keep source art editable and keep worksheets with fine type in a vector or typeset workflow when possible.

## Confirm the print plan

1. Choose left-to-right paperback trim, ink, paper, bleed and the final even page count, including front matter and deliberate blanks. Confirm these choices are offered together for your marketplace. KDP rounds odd page counts up and bases the cover dimensions on the resulting page count. [Trim and margins](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6) · [Paperback submission guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950)
2. Approve the artwork and check effective resolution at its intended print size. The script fits ordinary artwork without cropping, uses KDP's count-based gutter on the binding side, and reserves 0.375 inches at the top, bottom and outside edge. At 8.5 × 11 inches and 24–150 pages, a 2325 × 3075 px image exactly fills the 7.75 × 10.25 inch safe area at 300 PPI. Round fractional source pixel targets up.
3. If any artwork reaches a trim edge, set the whole manuscript to bleed. The script adds 0.125 inches to the PDF width and 0.25 inches to its height and mirrors the outside bleed. Illustrations explicitly marked full bleed fill the entire PDF page and can crop slightly to fit. Keep important content well within the trim, especially near the binding. [KDP bleed diagrams](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6)

## Assemble the artwork

Use Python 3.10 or later with Pillow, ReportLab and pypdf 6 or later. Prefer the agent's bundled Python environment if it has these packages. Use a project virtual environment if dependencies are missing.

At the title's project root, make a UTF-8 JSON array in print order. Each object has an artwork path relative to the manifest directory. Accepted still-image formats are PNG, JPEG and TIFF. For vector line art without native rendering, see the [image fallback](../kdp-image-fallback/SKILL.md).

~~~json
[
  {"image": "art/title.png", "kind": "other"},
  {"image": "art/copyright.png", "kind": "other"},
  {"image": "art/001.png"},
  {"image": "art/002.png"}
]
~~~

Extend the example with the approved pages. A null entry inserts an intentional blank. With the optional `--blank-backs` flag, each `coloring` entry (the default) gets one blank immediately after it. `other` entries do not. For right-hand coloring pages, ensure the first coloring entry falls on an odd physical page. With `--bleed`, set `"full_bleed": true` on any artwork meant to fill the larger PDF page. Leave it off for pages that should remain inside the safe area.

Run [assemble_interior.py](scripts/assemble_interior.py) from the skill folder, substituting absolute manifest and output paths when the project is elsewhere.

~~~text
python scripts/assemble_interior.py --manifest "PATH/TO/pages.json" --trim 8.5 11 --page-count 48 --blank-backs --output "PATH/TO/Coloring Book - Interior.pdf"
~~~

Use `--color` only if the final print plan uses color ink. The default converts artwork to grayscale, and both modes flatten transparency onto white. Images below 300 effective PPI are rejected. Improve source quality or plan a smaller placement instead of changing the file's DPI metadata. The output folder must exist, support same-volume hard links, and contain no file with the proposed output name. The script publishes the verified file without clobbering an existing master.

## Export the separate wraparound cover

Use the [KDP cover calculator](https://kdp.amazon.com/cover-calculator) with the verified interior count, trim, binding, ink, and paper. Use the downloaded template as a nonprinting guide. Extend the background to the bleed line and keep critical elements within the safe areas, including spine and barcode clearance. Keep the editable cover layout.

When native PDF export is unavailable, hide the guide and rasterize the approved back, spine, and front as one image at the full template size. Aim for slightly over 300 PPI to allow for whole-pixel rounding. From the skill folder, run [assemble_cover.py](scripts/assemble_cover.py) with the calculator's actual overall dimensions in inches. The command below uses example dimensions. The script accepts PNG, JPEG, or TIFF, converts or preserves CMYK, and emits one checked PDF page. Review print color, especially if the source was RGB. [Paperback cover guidance](https://kdp.amazon.com/en_US/help/topic/G201953020)

~~~text
python scripts/assemble_cover.py --image "PATH/TO/approved-wrap.tif" --size 17.304 11.25 --output "PATH/TO/Coloring Book - Cover.pdf"
~~~

## Verify and hand off

- Check the printed build summary against the plan. The script opens the finished PDF to check page dimensions, page count and the positions of artwork and blank pages.
- Render and review the actual PDF at normal size and close up. Use `pdftoppm -png -r 120 INPUT.pdf PROOF_PREFIX` if Poppler is available. Examine every illustration, page order, blank placement, gutters and full-bleed crop. Check text legibility in raster front matter. For worksheets or elaborate typography, use an editable source and embed its fonts.
- Check the cover PDF against the template for title spelling, spine fit, bleed and barcode clearance.
- Hand off both PDFs with trim, ink and paper, bleed, and page count. Report local PDF verification, KDP Previewer, and physical proof status separately. KDP Previewer is the account-side check before publishing. A printed proof helps assess physical color, line weight, gutters and writing space.
