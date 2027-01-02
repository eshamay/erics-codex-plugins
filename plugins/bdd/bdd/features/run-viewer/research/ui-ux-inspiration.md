# Reading a live run in a narrow terminal

**Research question.** How can someone glance sideways to spot trouble, then read an earlier report without the live run pulling the cursor away?

**Recommendation.** Keep the feature, run ID, current phase and open issues in view. Give the rest of the pane to a single foldable outline. Distinguish the row being read from the work being performed. These are design recommendations based on documented interfaces. The layouts have yet to be tried in Rex.

## Patterns worth borrowing

| Evidence | Application in this viewer |
| --- | --- |
| [GitHub CLI’s run monitor](https://cli.github.com/manual/gh_run_watch) offers a compact mode focused on relevant and failed steps. | Fold finished detail on first open. Keep the phase names visible for orientation and surface unresolved issues even inside closed branches. |
| [K9s commands](https://k9scli.io/topics/commands/) include a read-only mode, contextual help, filtering and Escape to return. | Keep only a few hints in the footer. Put the full key map behind `?`. Omit commands that change workflow state altogether. |
| [htop’s follow command](https://www.man7.org/linux/man-pages/man1/htop.1.html) tracks a process across reordering and supports leaving follow mode on navigation. | Bind focus to the selected item across refreshes. Let `f` follow current activity. Manual movement, folding or search returns to browsing while data keeps updating. |
| The [W3C tree keyboard pattern](https://www.w3.org/WAI/ARIA/apg/patterns/treeview/) separates moving between visible nodes from opening a branch. [Vim’s fold commands](https://vimhelp.org/fold.txt.html) provide local and tree-wide shortcuts. | Pair arrow keys with `hjkl`. Right opens a closed branch, then enters its first child. Left closes an open branch, otherwise moves to its parent. Offer `za`, `zM` and `zR`. |
| [W3C guidance on color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) explains why a second visual cue matters. | Use a symbol and a short state label alongside color. This applies a design principle to terminals without claiming web accessibility conformance. |

## What gets the space?

At **40 columns**, reserve two lines for identity and current activity, then one footer line for context-sensitive keys. On a 16-row pane that leaves 13 rows for work. Avoid a frame around each section. Use two cells per level and compress deep ancestors into a breadcrumb on demand. Preserve a distinguishing ID and the file extension when shortening a long label. Make the full safe name available on focus before opening it.

At **60 columns**, spend extra cells on parallel counts, dependency IDs and longer names. Preserve the order of the rows across a resize. A second column of details would force each half below the useful width of the narrow design.

A possible monochrome view while reading a previous review follows. The cursor is on a report while verification continues.

```text
seat-preview / run-07
Verify   2 running   1 issue

  v + Review        done
>       review-01.md
  > + Implement     done
  > * Verify        2 run  1 issue
    . Deliver       planned

Enter open   f follow   ? help   q quit
```

Keep the cursor in a separate gutter. For example, a cyan `* running`, green `+ done`, amber `! issue` and red `x failed` stay distinct under a focus highlight. Use ordinary foreground for `. planned`, `~ queued` and `- skipped`. Reserve distinct labels for `| paused`, `# blocked` and `? unknown`. Apply these labels only where the runner supplies enough evidence. A failure in an earlier attempt should remain readable without counting toward the current issue total after resolution.

## Interaction tradeoffs

- **Automatic following** saves a keystroke during passive monitoring. It can also move a different document under Enter. Show the mode. Manual launches begin in browse mode. Automatic launches and successful explicit resumes begin in follow mode at the expanded current phase. Suspend follow on navigation, folding or search. If several siblings are active, follow their parent without cycling through them.
- **Filtering** can hide a neighboring failure. Prefer `/` to find names within the selected run and its document list. Reveal the path to each match with `n` or `N`. Escape restores the previous folds and focus after a temporary search. Keep the issue summary visible throughout.
- **Inline previews** save a pane but crowd out the roadmap. Use Enter to toggle branches or open a Markdown leaf in Rexidian. Keep the same selection on return, including when opening fails. Arrow navigation never opens a file. In the outline, `q` closes the viewer only.

## Unresolved questions

Do long feature and run IDs require a third header line at 40 columns? Which terminal themes preserve sufficient contrast for inactive labels? Can users tell at a glance that browse mode still receives updates? A design review using the same active run with and without color would help choose the final labels, spacing and defaults.
