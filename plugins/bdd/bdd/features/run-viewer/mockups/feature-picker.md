# Feature picker · shared entry and return path

The developer starts the viewer in `plugins/`. The examples use synthetic features in five sibling plugins. Two share the slug `setup`. Each row shows the owning path relative to the search root. The selected location is available in full before opening. No scanning above the displayed root.

## 40 columns · full list

```text
Features / plugins              6 found
────────────────────────────────────────
  bdd / run-viewer
  diagrams / export
  learning / setup
  plan-and-handoff / notes
▎ workflow / setup
  workflow / verify

workflow/bdd/features/setup
Enter open   / find   ? help   q quit
```

## 60 columns · ambiguous slug

Starting with `bdd-view setup` narrows the choice to exact matches. No run is attached yet. Clear the match filter to browse the entire scope.

```text
Features / plugins                     2 matches of 6
────────────────────────────────────────────────────────────
  learning             setup
▎ workflow             setup

Selected  workflow/bdd/features/setup
Enter open   Esc show all   / find   ? help   q quit
```

## 40 columns · return from history

Opening the selected feature and choosing an older run places the reader in the same outline used for live work. The header disambiguates the plugin. The back command is available even while an assignment is active.

```text
workflow / setup / amber        BROWSE
Locally ready                 recorded
────────────────────────────────────────
  ▸ + Review                      done
  ▸ + Implement                   done
  ▸ + Verify                      pass
▎ ▸ + Deliver                    ready
  ▸   Feature documents

Backspace features   r runs   ? help
```

Press Backspace from the outline or run chooser to return to all six features with `workflow / setup` selected. The old watcher detaches. Moving to `learning / setup` must not carry over amber, the previous document path or any late updates.

## 40 columns · narrower launch root

Launch in `plugins/workflow/` or give that directory as the scope. In this example there are only two qualifying features in the subtree. Returning to the picker keeps that same boundary.

```text
Features / workflow             2 found
────────────────────────────────────────
▎ setup
  verify

bdd/features/setup
Enter open   / find   ? help   q quit
```

## Interaction and tradeoffs

A single searchable list makes switching across plugins quick. Use j/k or arrows, gg/G and Enter. Search both the owner path and slug. In text entry Backspace edits text. Escape leaves search. From the unfiltered picker, q exits. With no matches show the scope and an empty result, never broaden it automatically.

Keep sort order stable by relative location. On long paths prioritize the slug and the shortest distinguishing path, with a wrapping detail line for the full relative path. Accumulating a large list may take time. Show scanning or partial status until discovery completes. Do not auto-open a unique slug until uniqueness is known.
