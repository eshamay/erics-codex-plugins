---
name: excalidraw-diagrams
description: Draw editable Excalidraw diagrams and hand-sketched SVGs. Use for Excalidraw, architecture, flow, network, pipeline and sketch diagram requests, including figures for documents or wikis.
---

# Excalidraw diagrams

Create a JSON spec, generate an editable Excalidraw scene, then render the SVG from that scene. Follow the user's explicit preferences over these defaults.

## Layout and style

- Keep zones on consistent sides across a set. Use dashed pastel frames, with the left zone's title on the left and the right zone's on the right. Use `label_align` to adjust the outer edge. A top-level `"mirror": true` flips a layout. Check title alignment after flipping.
- Arrange boxes in columns. Leave channels for orthogonal connectors and gaps between zones. Reroute lines or move boxes until no arrows cross each other, titles or labels. Place labels next to the line or set `"label_center": true` for a white mask that breaks the line around the text.
- Use solid pastel fills and Artist roughness 1. Keep titles, components, detail text, zone headers and notes in Helvetica (family 2). Use Virgil (family 1) for line labels, legends and problem badges.
- Give each component a short name on the first line of `label`. Put descriptions or bullets on subsequent lines. The generator groups a larger centered title with the box, makes it bold in the SVG and left-aligns details. A name alone centers vertically. Set `"valign": "top"` on frames containing boxes and `"plain": true` on status statements. Leave 12 px of padding on each side by default. Size boxes to their wrapped text.
- Use dashed red `blocked` arrows for unavailable connections. Point the arrow toward the unavailable end. Use `"double": true` when both ends are unavailable. The SVG draws an X beside each end bar.
- Put a red numbered `P#` badge on each affected component. Explain each problem on its own line in a notes box below the diagram. Keep problem numbers consistent across the whole document.

## Create the spec

Adapt [the example](references/delivery.spec.json) in the user's output directory. Save it as `<slug>.spec.json`. Use a filename stem for `slug`. Supply `title`, descriptive `alt`, pixel `width` and `height`, and an ordered array of `elements`. Coordinates start at the upper left. Leave at least 10 px of margin. An optional `legend` adds a row below the canvas.

Each element has a `type`. List zones before their contents and boxes before arrows that reference them.

- `box` takes a unique `id`, `x`, `y`, `w`, `h`, `label` and `style`. Choose `zone-left`, `zone-right`, `zone-neutral`, `build`, `store`, `source`, `person`, `manual`, `ghost`, `note`, `info`, `registry` or `sign`. Adjust `fs`, `title_fs` and `pad` as needed.
- `text` takes `x`, `y`, `text` and optionally `fs`, `color`, `font` and `fixed`. Add the visible diagram title as text with `"font": "sans"` and `"fixed": true`.
- `arrow` takes `from` and `to` box IDs. Choose a `kind` of `flow`, `publish`, `pull`, `image`, `manual`, `blocked`, `ghost` or `sign`. Route with `from_side`, `to_side`, `from_at` and `to_at` (fractions along the sides), and `via` (an array of coordinate pairs). Position a `label` with `label_pos` or use `label_center` with zero-based `label_seg` and fractional `label_t`. Set `label_fs` for its size.
- `badge` takes `x`, `y` and the problem number `n`.

## Generate and verify

Resolve `SCRIPTS` to the absolute `scripts/` directory beside this SKILL.md. Set `OUT` to the output directory and `SLUG` to the spec's slug. Run each step after the previous one succeeds.

```sh
python3 -I "$SCRIPTS/figure_gen.py" "$OUT/$SLUG.spec.json"
python3 -I "$SCRIPTS/render.py" "$OUT/$SLUG.excalidraw"
python3 -I "$SCRIPTS/preview.py" "$OUT/$SLUG.svg"
```

1. Fix every layout warning and error in the spec. The generator writes the scene only on a clean run.
2. The renderer runs the jq integrity checks and prepares Rough.js and Virgil in a temporary directory using npm. It accepts multiple generated scenes in one invocation. Check the reported font and title counts against the design.
3. Open the printed PNG path with the image viewer. Check sides, crossings, labels, spacing, fonts and wrapping. Helvetica widths are estimates and Virgil uses 0.53 em per character. Correct the spec and regenerate as needed. If previewing is unavailable, report that visual verification is outstanding.
4. Deliver `<slug>.spec.json`, `<slug>.excalidraw` and `<slug>.svg` together. For a document, embed the SVG and link the editable scene. The PNG is for inspection.
