---
name: kdp-image-fallback
description: Create original coloring-book line art or use an approved raster image CLI for KDP when the active agent has no native image generation. Includes a local, credential-free SVG to print-resolution PNG route for simple black-and-white artwork.
---

# KDP Image Fallback

Use the active agent's native image generation or editing when available. Use this skill when that capability is unavailable. Simple geometric coloring art can be authored and rendered locally. For a requested bitmap illustration, photo, or raster edit, use the approved raster route below when local vectors would change the deliverable.

## Local line art

1. Use the book's approved page plan, age band, and safe art box. Author a separate SVG for each original scene. Keep related poses and styling consistent across the book. Draw the outline and colorable shapes with black strokes, white fills, and `stroke-linecap="round"` or `stroke-linejoin="round"` as appropriate. Paint larger, distant shapes first. Use white fills on foreground shapes to hide their overlapping outlines cleanly.
2. Set explicit `width`, `height`, and `viewBox`. Use inline SVG presentation attributes and path or shape elements. Give the main subject enough room inside the frame, leave open coloring areas and omit gradients, hatch shading, text, and external assets. See [sample line-art source](assets/turtle-example.svg) for the supported structure. Develop new artwork for the requested title.
3. Render a white-background RGB PNG using [render_line_art.py](scripts/render_line_art.py). Calculate pixel width and height as the intended art size in inches multiplied by 300, rounded up. The command below uses a 7.5 × 10.25-inch art box. Obtain the actual box from the book layout or the sibling [PDF fallback](../kdp-pdf-fallback/SKILL.md). The renderer centers art and preserves its proportions.

```bash
python scripts/render_line_art.py page-01.svg page-01.png --width-px 2250 --height-px 3075
```

Run the command using the actual path to the script and your project files. It uses Python, `lxml`, `svglib`, `reportlab`, `rlPyCairo`, and Pillow. If these are unavailable, use an available local SVG renderer to export at the same pixel dimensions, or pass the SVG to a PDF tool that supports vectors. Keep the SVG as editable art. A PNG can be supplied directly to the PDF fallback's ordered image manifest.

4. Render and review a representative page before committing to the book run. Check white background, readable outline weight at print scale, closed coloring areas, clean overlaps, sufficient edge clearance, and consistency with the age band. Review every final page. Size the image in the PDF using its effective PPI at placement.

## Raster generation or editing

When the user explicitly authorizes API or CLI generation, use the official OpenAI ImageGen fallback bundled with the `imagegen` skill. Follow that skill's CLI reference and use its unmodified `scripts/image_gen.py` with the user's approved model or the CLI default. On a host without the built-in `imagegen` skill, locate the official package before invoking the CLI. Set any required `OPENAI_API_KEY` locally through the host's secret or environment configuration. Keep credentials out of chat, files, and logs. [Official ImageGen skill](https://github.com/openai/skills/blob/main/skills/.system/imagegen/SKILL.md) · [CLI reference](https://github.com/openai/skills/blob/main/skills/.system/imagegen/references/cli.md)

Check output size and print readability before scaling the full run. Keep exact cover text as a separate typesetting layer and record generated artwork in the book's KDP disclosure notes, including AI-generated illustrations made through the official CLI.
