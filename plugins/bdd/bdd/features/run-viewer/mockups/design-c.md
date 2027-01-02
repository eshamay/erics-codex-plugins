# C · Vertical stepper with a detail pane

**How far along the route are we while I read a task?** Keep the high-level route visible. The solid line represents work already reached. A dotted line indicates an expectation. Expand one phase at a time in the lower area. When it opens, reclaim the spacer rows above. Repeated waves appear as groups in the lower area. Feature documents use that same area.

**Interaction.** Use j/k to select a phase, l to open its details and h to return from a top-level detail. Enter on a leaf opens Rexidian. Remember each group’s cursor when switching phases. Follow selects the current phase until the reader navigates.

**Tradeoff.** Most stable overview on a tall pane. It costs a second focus area and prevents inspection of two expanded phases at once. A correction can look like backward movement. On short terminals allow the route to scroll while keeping the current phase in the header.

## Reading the frames

Synthetic run `amber` of `seat-preview`. The first two frames show the same snapshot. In the third, task 3.1 has reported a defect while 3.2 continues. Deliver is still only a plan. The example task labels stand in for safe names where available. An ID alone is sufficient when the name is unknown.

The left bar marks the cursor. Triangles indicate fold state. Pair green `+` with success, cyan `*` with activity, red `x` with a defect, amber `!` with attention and gray `·` with planned work. These plain-text frames intentionally show what remains without color. Use single-cell glyphs or an ASCII fallback.

## 40 columns

### Active overview

```text
seat-preview / amber           BROWSE
Verify   2 running   0 issues
────────────────────────────────────────
    +── Review                   clear
    │
    +── Implement                built
    │
▎   *── Verify ▸             2 running
    ┊
    ·   Deliver                planned

  ▸ Feature documents

j/k phase   l detail   f follow   ?
```

### Expanded work

```text
seat-preview / amber           BROWSE
Verify   2 running   0 issues
────────────────────────────────────────
    +── Review                   clear
    +── Implement                built
    *── Verify ▾             2 running
    ·   Deliver                planned
  ▸ Feature documents
── VERIFY / WAVE 3 ─────────────────────
▎   * 3.1 Availability         running
    * 3.2 Reservations         running

h roadmap   f follow   ? help   q quit
```

### Defect and selected report

```text
seat-preview / amber           BROWSE
Verify   1 running   1 issue
────────────────────────────────────────
    +── Review                   clear
    +── Implement                built
    *── Verify ▾            1 run  1 !
    ·   Deliver                planned
  ▸ Feature documents
── VERIFY / WAVE 3 ─────────────────────
  ▾ x 3.1 Availability          defect
▎       2027-01-02-01.md
    * 3.2 Reservations         running

Enter open   h back   f follow   ? help
```

## 60 columns

### Active overview

```text
seat-preview / amber                                 BROWSE
Verify   2 running   0 issues                     wave 3
────────────────────────────────────────────────────────────
    +── Review                              done   clear
    │
    +── Implement                           done   built
    │
▎   *── Verify ▸                               2 running
    ┊
    ·   Deliver                                  planned

  ▸ Feature documents

j/k phase   l detail   / find   f follow   ? help   q quit
```

### Expanded work

```text
seat-preview / amber                                 BROWSE
Verify   2 running   0 issues                     wave 3
────────────────────────────────────────────────────────────
    +── Review                              done   clear
    +── Implement                           done   built
    *── Verify ▾                               2 running
    ·   Deliver                                  planned
  ▸ Feature documents
── VERIFY / WAVE 3 ─────────────────────────────────────────
▎   * 3.1 Availability                           running
    * 3.2 Reservations                           running

h roadmap   / find   f follow   ? help   q quit
```

### Defect and selected report

```text
seat-preview / amber                                 BROWSE
Verify   1 running   1 issue                      wave 3
────────────────────────────────────────────────────────────
    +── Review                              done   clear
    +── Implement                           done   built
    *── Verify ▾                     1 running   1 issue
    ·   Deliver                                  planned
  ▸ Feature documents
── VERIFY / WAVE 3 ─────────────────────────────────────────
  ▾ x 3.1 Availability                            defect
▎       verification/2027-01-02-01.md             report
    * 3.2 Reservations                           running

Enter open in Rexidian   h back   f follow   ? help
```
