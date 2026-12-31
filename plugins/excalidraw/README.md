# Excalidraw

Use `$excalidraw:excalidraw-diagrams` to create a JSON layout spec, an editable Excalidraw file and a hand-sketched SVG. The [skill](skills/excalidraw-diagrams/SKILL.md) includes an [example spec](skills/excalidraw-diagrams/references/delivery.spec.json).

## Install

[Register the local marketplace](../../README.md#install-from-a-local-checkout) once, then run

```sh
codex plugin add excalidraw@erics-codex-plugins
```

Start a fresh Codex session and try this prompt.

> $excalidraw:excalidraw-diagrams Draw an orders API publishing events to a queue. Put the shipping worker in a separate network. Both networks block the connection between the queue and the worker. Mark the problem and explain it below the diagram.

## Requirements

Generation uses Python 3. Rendering uses jq, Node.js and npm. The first render needs npm registry access unless the pinned packages are cached. The renderer installs Rough.js and the Excalidraw package containing Virgil in a temporary directory with lifecycle scripts disabled. The SVG embeds Virgil and uses system Helvetica or Arial for component text.

Visual review uses macOS Quick Look (`qlmanage`) or `rsvg-convert`. Quick Look may require permission to run outside the sandbox. Font rendering can vary by viewer.

## Verify the package

From the repository root, run the tests with `python3 -B -m unittest discover -s plugins/excalidraw/tests`. To exercise rendering and inspect the example, open the PNG path printed by the last command.

```sh
skill="$PWD/plugins/excalidraw/skills/excalidraw-diagrams"
out="$(mktemp -d)"
python3 -I "$skill/scripts/figure_gen.py" "$skill/references/delivery.spec.json" --out "$out"
python3 -I "$skill/scripts/render.py" "$out/delivery.excalidraw"
python3 -I "$skill/scripts/preview.py" "$out/delivery.svg"
```
