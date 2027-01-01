# Embedded figures

Attempt at least one diagram for every applicable System Architecture section. Keep the section and follow the recovery procedure if the diagram fails. Add other diagrams where they clarify the subject. Apply this procedure to every diagram, including any in the knowledge base. Introduce the participants and define specialist terms in prose before the figure.

## Generate and embed

Invoke `$diagrams:excalidraw` for each figure. Follow its installed instructions for specification, generation, rendering and preview. Use a fresh, checked asset directory beside the documents for this topic and a unique filename stem per figure. Ensure the diagram tools cannot overwrite existing files. Keep prompts and agent instructions out of asset files.

Check generation and rendering separately. A scene without a rendered image requires recovery. When both succeed, resolve layout warnings, inspect the preview and verify labels, direction, legibility and relationships against the evidence. Keep the matching `.spec.json`, editable `.excalidraw` scene and rendered `.svg` together. The preview PNG is for inspection only. If only the preview is unavailable, keep the rendered SVG and editable link and report the missing visual check.

Embed the SVG where the document explains the relationship. Use descriptive alternative text and link the matching editable scene after the image, before the next figure. Use the same directory and filename stem for the image, scene and specification. Use portable relative targets from the document, encode spaces and omit leading `./`. For example, a tutorial about a queue might include the following Markdown.

```markdown
![A writer puts a message in a queue and a worker retrieves it.](queue-figures/delivery.svg)

The queue holds the message until a worker retrieves it. [Edit the diagram](queue-figures/delivery.excalidraw).
```

Reopen the delivered Markdown. Resolve each image and scene link from that document after checking the paths. Require the actual files in this delivery's asset directory. Compare each figure's participants, labels and arrows with its own scene and specification. Two working links can still point to swapped scenes. Check the rendered document when possible. Report any unverified rendering. Never link the learner to temporary files or an unrelated scene.

## Recover from figure failure

If the skill, generation or rendering is unavailable, identify the affected Excalidraw figure and the reason in the document and delivery report. Explain the failure in the learner's terms. Give the function of any tool or library at first mention, or omit its name if the function explains the cause. For example, describe a missing drawing library instead of copying a package name from an error message.

When permitted, create a local SVG substitute from the same verified facts. Embed it in the same place and label its caption as an SVG fallback. Do not claim it is editable in Excalidraw or link a missing scene. The following caption illustrates a rendering failure.

> The diagram editor Excalidraw could not draw the queue diagram because a drawing library was missing. This Scalable Vector Graphics (SVG) fallback shows the queue sending a job to the worker and the worker confirming completion to the queue.

Draw arrowheads directly as filled triangles or paths. Some viewers omit arrowheads attached with `marker-end`. Keep opposing flows on separate lines and name the sender and recipient in the alternative text. For example, these two connectors carry a job to the right and a confirmation back to the left.

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="160" height="80" viewBox="0 0 160 80">
  <path d="M40 24 H110 M120 56 H50" stroke="black" stroke-width="2"/>
  <path d="M108 16 L120 24 L108 32 Z M52 48 L40 56 L52 64 Z" fill="black"/>
</svg>
```

Inspect the substitute at reading size in the intended viewer when available. Trace each direction against the evidence, including the return path. Repair missing or reversed arrows and check again. Report any unverified visual check. After inserting the figure, reread the surrounding prose, alternative text, labels and caption in order. Explain any new term at its first use and repeat the affected writing checks.

If a substitute also fails, describe the relationships in prose and state which figure is missing. Keep the architecture section where applicable and deliver both ramp-up documents without broken links. During a separate practice invocation, deliver only the challenge and its assets. Respect access restrictions and preserve existing assets throughout.
