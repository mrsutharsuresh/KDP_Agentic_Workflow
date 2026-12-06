# KDP Workspace

Use `C:\Suresh\Software\KDP` for book projects and related publishing content. Give each title its own folder at this level. Keep its final print files, listing guide, A+ upload assets, and title-specific research together.

## Book projects

- [Household Bill & Debt Tracker](<Household Bill and Debt Tracker/README.md>)

- [Playground Builders](<Playground Builders - Construction Vehicle Coloring Book/README.md>)

## Shared workflow

- [Book Publishing Workflow](<Workflow/Book Publishing Workflow.md>) covers niche research, interior and cover production, independent review, print verification, listing, A+ Content, and launch measurement.
- [ISBN Guide](<Workflow/ISBN Guide.md>) covers the KDP ISBN choices, the application route in India, and what to enter in KDP.

## Workspace skills

Open Codex at `C:\Suresh\Software\KDP` to use the skills in `.agents/skills`. Use `$kdp-coloring-book` when planning or producing an original kids’ coloring or mixed activity book.

| Skill | Use |
| --- | --- |
| [KDP niche research](.agents/skills/kdp-niche-research/SKILL.md) and [KDP competitor analysis](.agents/skills/kdp-competitor-analysis/SKILL.md) | Research demand, competition, rank, prices, and estimated sales with authorized KDPTop access. |
| [Kids’ coloring books](.agents/skills/kdp-coloring-book/SKILL.md) | Plan age-appropriate artwork, review pages, assemble and verify print files, and prepare the KDP handoff. |
| [Image fallback](.agents/skills/kdp-image-fallback/SKILL.md) | Use when the active agent has no native image capability. |
| [PDF fallback](.agents/skills/kdp-pdf-fallback/SKILL.md) | Use when the active agent has no native PDF creation capability. |

The KDPTop skills use an authorized KDPTop MCP connection or the `KDPTOP_API_KEY` environment variable with the official endpoint. Without access, use public Amazon listings and dated sources. The workspace has a pinned copy of the two upstream skills with their MIT license. [Pinned upstream source](https://github.com/KDPTOP/kdptop-skills/tree/a639a82e84382a722bb69c2be93deda1765ded57) · [KDPTop API documentation](https://kdptop.com/docs/api)

