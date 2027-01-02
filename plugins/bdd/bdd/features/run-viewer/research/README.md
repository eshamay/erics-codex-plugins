# Run viewer research

A developer watching an autonomous BDD run needs a quick answer to “what needs me?” and a short path to the report that explains why. The design under review opens beside the work in Rex. All examples use synthetic data.

Start with the [recommendation and decision table](recommendations.md) and the [side-by-side color comparison](../mockups/comparison.svg). These are proposals. No viewer has been built or measured.

## Research by question

| Question | Study |
| --- | --- |
| How do terminal tools expose trouble without stealing focus? | [Interface patterns, keyboard behavior and color](ui-ux-inspiration.md) |
| How should parallel work and repeated attempts fit into a single outline? | [Hierarchy, ordering and provenance](information-architecture.md) |
| Which toolkit best fits the plugin and a narrow terminal? | [Textual, Bubble Tea, Ratatui and Urwid](tui-libraries.md) |
| Which facts can we safely show for the selected run? | [Checkpoint semantics, history and gaps](execution-model.md) |
| How should the viewer and Markdown reader open? | [Rex targeting, Rexidian and changed files](rex-integration.md) |

## Discovery and switching

The [shared feature picker](../mockups/feature-picker.md) shows recursive discovery across plugins, ambiguous slugs, narrower directory scopes and the return from history. It precedes any of the three layouts when launched with no arguments.

## Design gallery

Each document shows the same overview, expanded work and failed check at 40 and 60 columns. Compare the distance from the active task to its report and the context that survives expansion.

- [A · Phase tree](../mockups/design-a.md) keeps several branches open together.
- [B · Wave timeline](../mockups/design-b.md) shows the order of execution and retries.
- [C · Vertical stepper](../mockups/design-c.md) reserves the upper area for the route and the lower area for one branch.

The feature agreement lives one level up in `spec.md`. Research describes the tradeoffs. Only the agreement defines proposed acceptance behavior.
