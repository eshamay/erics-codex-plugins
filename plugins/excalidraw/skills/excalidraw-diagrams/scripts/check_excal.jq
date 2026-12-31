.elements as $e
| ($e | map(.id)) as $ids
| ($e | map({key: .id, value: .}) | from_entries) as $by
| {
    unique_ids: (($ids | unique | length) == ($ids | length)),
    refs_resolve: ([$e[] | (.containerId // empty), (.startBinding.elementId // empty), (.endBinding.elementId // empty), (.boundElements[]?.id)] | all(. as $c | $ids | index($c) != null)),
    roughness_1: ([$e[] | select(.id | startswith("m-") | not)] | all(.roughness == 1)),
    sans_in_boxes: ([$e[] | select(.type == "text" and .containerId != null and $by[.containerId].type == "rectangle") | .fontFamily] | all(. == 2)),
    sketch_badges: ([$e[] | select(.type == "text" and .containerId != null and $by[.containerId].type == "ellipse") | .fontFamily] | all(. == 1)),
    titles_bold: ([$e[] | select(.customData.role == "title")] | length),
    sans: ([$e[] | select(.type == "text" and .fontFamily == 2)] | length),
    sketch: ([$e[] | select(.type == "text" and .fontFamily == 1)] | length)
  }
