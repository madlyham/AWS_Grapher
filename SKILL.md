---
name: aws-grapher
description: Draw AWS architecture diagrams as draw.io (.drawio) XML that follow one fixed house standard (aws4 icons, 240 grid, horizontal spine, labelled orthogonal connectors), validate them with a script, make faded "focus" copies for section diagrams, and export PNGs. Use for ANY AWS architecture / infrastructure / cloud diagram in draw.io or diagrams.net, including workshop, report and README figures.
---

# aws-grapher

Every AWS diagram follows [references/standard.md](references/standard.md). Read it before drawing. It is the single source of truth. This file only gives the workflow.

## Workflow

1. **Start from the template.** Copy `templates/aws-style-template.drawio` (the ReLoop sample). Keep its groups, styles and XML order. Swap icons, labels and edges. Never draw from scratch.
2. **Lay out on paper first.** Pick the spine (main request path, one horizontal row). Place every icon on the 240 grid: identity above the spine, async / AI below, monitoring next, dev tooling at the bottom. Max 16 icons.
3. **Write the XML** by the rules in standard.md §7:
   - uncompressed, `parent="1"`, absolute coordinates, all multiples of 10
   - order: groups → edges → icons / actors
   - icons 78 × 78 `mxgraph.aws4.resourceIcon` in their category colour
   - edges: orthogonal, `#545B64`, width 2, block arrow, lowercase label (≤ 5 words), source + target set, ports set
   - dashed `8 4` for trigger / async / auth check; green `#7AA116` dashed for presigned direct-to-S3
   - placeholder account `123456789012` only. No real account ids, ARNs, domains or keys.
4. **Validate.** Fix the diagram until it prints `OK`:
   ```
   python -B scripts/validate_drawio.py my.drawio
   python -B scripts/validate_drawio.py overview.drawio --max-icons 17   # the one big overview only
   ```
   The validator checks: parses, uncompressed, unique ids, aws4 icons at 78 × 78, grid, edge style / colour / label / endpoints, draw order, icon count, no real 12-digit account ids. It cannot judge layout taste. Do the standard.md §9 checklist by eye too.
5. **Section diagrams (optional).** For a guide that walks through parts of one system, keep one full diagram and fade the parts not in focus:
   ```
   python -B scripts/focus_view.py overview.drawio section-api.drawio apigw lambda e-invoke
   ```
   Kept ids stay solid. Everything else gets 20 % opacity. Groups always stay. Pass edge ids too if you want them solid.
6. **Export PNG** at 200 %, border 20, with the draw.io desktop CLI:
   ```
   "C:\Program Files\draw.io\draw.io.exe" -x -f png -s 2 -b 20 -o out.png in.drawio
   ```
   (macOS: `/Applications/draw.io.app/Contents/MacOS/draw.io`, Linux: `drawio`.)
7. **Look at the PNG.** Open the image and check it: no blank-square icons (wrong `resIcon`), no line through an icon, labels readable. Fix and re-export if needed.

## Rules of thumb

- One icon per resource. The same service twice gets a role: `Amazon S3 (photos)`.
- Labels: line 1 is the service name, lines 2–3 are key settings joined by `·`. English, ≤ 3 lines, `<br>` breaks (written `&lt;br&gt;` in XML).
- Unlabelled edges are allowed only for spine pass-throughs out of WAF / Shield.
- A serverless design gets no VPC box.
- More than 16 icons? Split into two diagrams (one overview may go to 17 with `--max-icons 17`).

## Tests

```
python -B -m unittest discover -s tests -v
```
