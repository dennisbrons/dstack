# Diagram rules

Write diagrams as Mermaid inside the Markdown record. GitHub renders Mermaid in place, a diagram change shows up in a normal diff, and an agent can edit it as text.

Draw at most three diagrams per record:

1. **Context.** `flowchart LR`. This feature in the middle, its callers on the left, what it calls on the right, neighbouring features that share data drawn as a separate group. Label each arrow with what crosses it: a request, an event, a table.
2. **Flow.** `sequenceDiagram` for one concrete example moving through the parts, in order.
3. **State**, only when something has a lifecycle. `stateDiagram-v2`, every transition labelled with its trigger.

Keep each diagram to about ten nodes. Use short noun labels, never sentences. Use the same names in the diagrams, the decisions and the contracts.

For review, render the record with `html_preview` and `html_render`, loading Mermaid from `https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js`. Look at the image and fix overlapping or unreadable parts before you show it. For a Confluence page, export each diagram to PNG with `npx -y @mermaid-js/mermaid-cli@11.4.1 -i <file>.mmd -o <file>.png -s 2` and attach the image next to the Mermaid source.

## draw.io for complicated designs

Use more pictures when a design is complicated. A developer checks a picture of many parts, groups and crossing flows faster than prose or a Mermaid chart that lays itself out badly. Use draw.io when a diagram needs more than about ten nodes, nested groups, two flows side by side, or a fixed layout to stay readable. Mermaid stays the default for the three record diagrams above.

1. Write the diagram with the `drawio:drawio` skill. Save the `.drawio` file next to the record, so it is versioned and reviewed with the record.
2. Export it to PNG with the draw.io Desktop CLI, with the diagram embedded (`-x -f png -e -b 10 -s 2`). The `drawio:drawio` skill finds the executable. Look at the PNG and fix cut-off or overlapping parts before you show it.
3. In the conversation, show the PNG inline as a Markdown image with its absolute path, and link the `.drawio` file by its absolute path on the line below. The developer reads the image and opens the source to change it.
4. In the record, embed the PNG and link the `.drawio` next to it. Edit the `.drawio`, never the PNG, and export again after each change.

Read diagrams as well as writing them. When the governing spec, the repo docs or a neighbouring feature has a diagram, read it before you design. A `.drawio` file is XML: read its cells and edges for the exact names, and export it to PNG to see the layout. Look at PNG and SVG files directly. Reuse their names in the record. A drawing that disagrees with the spec text is a question for the developer.
