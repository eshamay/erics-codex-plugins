# B · Wave timeline

**What happened between a failure and its retest?** Stack waves in recorded order. Each wave expands into events, oldest first. A task can have several entries. “Started” means a recorded claim. Queued and started lines are historical facts, never current totals. The header and wave summary carry current counts. A correction appears below the failure as a new wave. Keep the expected future route separate at the bottom, including all remaining planned phases.

**Interaction.** Use j/k to move between visible rows and h/l to fold or inspect events. Enter on a report opens the document. Follow tracks the newest recorded event. Browsing suspends automatic scrolling. Search by task ID to find all its events.

**Tradeoff.** Strongest for postmortems, partial retries and interrupted work. The failure view nearly fills 16 rows. Repeated labels consume space, and following a single assignment can require jumping between events. Sparse history needs an explicit gap marker.

## Reading the frames

Synthetic run `amber` of `seat-preview`. The first two frames show the same snapshot. In the third, task 3.1 has reported a defect while 3.2 continues. Deliver is still only a plan. The example task labels stand in for safe names where available. An ID alone is sufficient when the name is unknown.

The left bar marks the cursor. Triangles indicate fold state. Pair green `+` with success, cyan `*` with activity, red `x` with a defect, amber `!` with attention and gray `·` with planned work. These plain-text frames intentionally show what remains without color. Use single-cell glyphs or an ASCII fallback.

## 40 columns

### Active overview

```text
seat-preview / amber           BROWSE
Verify   2 running   0 issues
────────────────────────────────────────
  ▸ 01  + Review cleared
  ▸ 02  + Implementation built
▎ ▸ 03  * Verification started
        * 2 running

  NEXT  · Deliver planned
  ▸ Feature documents

j/k wave   l events   f follow   ? help
```

### Expanded work

```text
seat-preview / amber           BROWSE
Verify   2 running   0 issues
────────────────────────────────────────
  ▸ 01  + Review cleared
  ▸ 02  + Implementation built
  ▾ 03  * Verification started
    │   ~ 2 tasks queued
▎   ├   * 3.1 Availability started
    └   * 3.2 Reservations started

  NEXT  · Deliver planned
  ▸ Feature documents

h back   f follow   ? help   q quit
```

### Defect and selected report

```text
seat-preview / amber           BROWSE
Verify   1 running   1 issue
────────────────────────────────────────
  ▸ 01  + Review cleared
  ▸ 02  + Implementation built
  ▾ 03  * Verification started
    │   ~ 2 tasks queued
    ├   * 3.1 Availability started
    ├   * 3.2 Reservations started
    └ ▾ x 3.1 Defect reported
▎           2027-01-02-01.md

  NEXT  · Deliver planned
  ▸ Feature documents

Enter open   h back   f follow   ? help
```

## 60 columns

### Active overview

```text
seat-preview / amber                                 BROWSE
Verify   2 running   0 issues                 oldest first
────────────────────────────────────────────────────────────
  ▸ 01  + Review cleared                         completed
  ▸ 02  + Implementation built                   completed
▎ ▸ 03  * Verification started                   2 running

  NEXT  · Deliver planned
  ▸ Feature documents

j/k wave   l events   / find   f follow   ? help   q quit
```

### Expanded work

```text
seat-preview / amber                                 BROWSE
Verify   2 running   0 issues                 oldest first
────────────────────────────────────────────────────────────
  ▸ 01  + Review cleared                         completed
  ▸ 02  + Implementation built                   completed
  ▾ 03  * Verification started                   2 running
    │   ~ 2 tasks queued
▎   ├   * 3.1 Availability started
    └   * 3.2 Reservations started

  NEXT  · Deliver planned
  ▸ Feature documents

h back   / find   f follow   ? help   q quit
```

### Defect and selected report

```text
seat-preview / amber                                 BROWSE
Verify   1 running   1 issue                  oldest first
────────────────────────────────────────────────────────────
  ▸ 01  + Review cleared                         completed
  ▸ 02  + Implementation built                   completed
  ▾ 03  * Verification started         1 running   1 issue
    │   ~ 2 tasks queued
    ├   * 3.1 Availability started
    ├   * 3.2 Reservations started
    └ ▾ x 3.1 Defect reported                 Availability
▎           verification/2027-01-02-01.md

  NEXT  · Deliver planned
  ▸ Feature documents

Enter open in Rexidian   h event   f follow   ? help
```
