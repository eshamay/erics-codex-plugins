# A · Phase tree

**Which check needs me, and where is its report?** Keep the phase names in roadmap order. Fold earlier phases on entry. Let the reader expand any combination of branches. Show activity and issues even when folded. If a phase repeats, insert its ordered wave rows under the same phase. Keep the latest wave visible on first entry. A correction to Implement in wave 4 can sit above the failed Verify in wave 3, so show wave numbers whenever order diverges.

**Interaction.** Move with j/k through visible rows. Use l to expand or enter, h to collapse or move up. Enter toggles a branch or opens the selected document. Follow tracks the active phase when several workers run. Movement returns to browsing.

**Tradeoff.** Best for comparing two branches and browsing reports. Deep nesting shortens names. Compress singleton levels and reveal the full selected path on demand. Chronology across phases takes more effort to reconstruct.

## Reading the frames

Synthetic run `amber` of `seat-preview`. The first two frames show the same snapshot. In the third, task 3.1 has reported a defect while 3.2 continues. Deliver is still only a plan. The example task labels stand in for safe names where available. An ID alone is sufficient when the name is unknown.

The left bar marks the cursor. Triangles indicate fold state. Pair green `+` with success, cyan `*` with activity, red `x` with a defect, amber `!` with attention and gray `·` with planned work. These plain-text frames intentionally show what remains without color. Use single-cell glyphs or an ASCII fallback.

## 40 columns

### Active overview

```text
seat-preview / amber           BROWSE
Verify   2 running   0 issues
────────────────────────────────────────
  ▸ + Review                      done
  ▸ + Implement                   done
▎ ▸ * Verify                 2 running
    · Deliver                  planned

  ▸   Feature documents

j/k move   l expand   f follow   ? help
```

### Expanded work

```text
seat-preview / amber           BROWSE
Verify   2 running   0 issues
────────────────────────────────────────
  ▸ + Review                      done
  ▸ + Implement                   done
  ▾ * Verify                 2 running
▎     * 3.1  Availability      running
      * 3.2  Reservations      running
    · Deliver                  planned

  ▸   Feature documents

h parent   f follow   ? help   q quit
```

### Defect and selected report

```text
seat-preview / amber           BROWSE
Verify   1 running   1 issue
────────────────────────────────────────
  ▸ + Review                      done
  ▸ + Implement                   done
  ▾ * Verify                1 run  1 !
    ▾ x 3.1  Availability       defect
▎         2027-01-02-01.md
      * 3.2  Reservations      running
    · Deliver                  planned

  ▸   Feature documents

Enter open   h back   f follow   ? help
```

## 60 columns

### Active overview

```text
seat-preview / amber                                 BROWSE
Verify   2 running   0 issues                     wave 3
────────────────────────────────────────────────────────────
  ▸ + Review                                done   clear
  ▸ + Implement                             done   built
▎ ▸ * Verify                                   2 running
    · Deliver                                    planned

  ▸   Feature documents

j/k move   h/l fold   / find   f follow   ? help   q quit
```

### Expanded work

```text
seat-preview / amber                                 BROWSE
Verify   2 running   0 issues                     wave 3
────────────────────────────────────────────────────────────
  ▸ + Review                                done   clear
  ▸ + Implement                             done   built
  ▾ * Verify                                   2 running
▎     * 3.1  Availability                        running
      * 3.2  Reservations                        running
    · Deliver                                    planned

  ▸   Feature documents

h parent   / find   f follow   ? help   q quit
```

### Defect and selected report

```text
seat-preview / amber                                 BROWSE
Verify   1 running   1 issue                      wave 3
────────────────────────────────────────────────────────────
  ▸ + Review                                done   clear
  ▸ + Implement                             done   built
  ▾ * Verify                         1 running   1 issue
    ▾ x 3.1  Availability                         defect
▎         verification/2027-01-02-01.md           report
      * 3.2  Reservations                        running
    · Deliver                                    planned

  ▸   Feature documents

Enter open in Rexidian   h parent   f follow   ? help
```
