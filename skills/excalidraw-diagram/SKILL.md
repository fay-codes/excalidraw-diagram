---
name: excalidraw-diagram
description: Generate hand-drawn-style Excalidraw (.excalidraw) JSON diagrams — flowcharts, biological cascades, decision trees, anatomical schematics. Use when the user asks to "draw," "diagram," "sketch," or "flowchart" a clinical, scientific, or process flow. Output is a file the user drops into excalidraw.com.
---

# Excalidraw Diagram

Generate `.excalidraw` JSON files using the bundled helper. The user opens [excalidraw.com](https://excalidraw.com) and drags the file in to render and edit.

## When to use

Trigger on phrases like:
- "Draw the type I hypersensitivity cascade"
- "Make a decision tree for anaphylaxis management"
- "Sketch the IgE pathway" / "complement cascade" / "T-cell differentiation"
- "Diagram the workflow for..."

Skip when:
- The user wants polished slide graphics → defer to Gamma/PowerPoint skills.
- The user wants photorealistic anatomy → Excalidraw is intentionally hand-drawn.
- The user wants tables → use the xlsx skill or Markdown.

## Workflow

1. Decide the layout:
   - **Linear cascade** (A → B → C → D): use `"layout": "horizontal"` (default) or `"vertical"`.
   - **Branching tree / flowchart**: use `"layout": "manual"` and place every node by hand.
   - **Mixed**: start with auto-layout, then refine coordinates if the result is cramped.

2. Write a JSON spec (the schema is below). Save it to a working directory the user has access to.

3. Run the bundled builder:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/excalidraw-diagram/scripts/build_diagram.py" spec.json out.excalidraw
   ```

4. Tell the user: "Drag `out.excalidraw` into [excalidraw.com](https://excalidraw.com) to view and edit."

The script uses only the Python standard library — no `pip install` needed.

## Spec schema (JSON)

```json
{
  "title": "Type I Hypersensitivity",
  "layout": "horizontal",
  "background": "#ffffff",
  "nodes": [
    {
      "id": "allergen",
      "label": "Allergen\nexposure",
      "shape": "rectangle",
      "backgroundColor": "#fff3bf"
    }
  ],
  "edges": [
    {"from": "allergen", "to": "ige", "label": "B-cell activation"}
  ]
}
```

| Field on node | Values | Notes |
|---|---|---|
| `id` | unique string | Referenced by edges. |
| `label` | string | Use `\n` for line breaks in JSON. |
| `shape` | `rectangle` \| `ellipse` \| `diamond` | Default `rectangle`. |
| `x`, `y` | numbers | Required only when `layout: manual`. Otherwise auto-positioned. |
| `width`, `height` | numbers | Optional. Auto-sized to fit label if omitted. |
| `backgroundColor` | hex or `transparent` | Default `transparent`. |
| `fillStyle` | `hachure` \| `solid` \| `cross-hatch` | Default `hachure`. |

| Field on edge | Values | Notes |
|---|---|---|
| `from`, `to` | node `id`s | Required. |
| `label` | string | Optional. Placed near arrow midpoint. |
| `style` | `solid` \| `dashed` \| `dotted` | Default `solid`. |
| `arrow` | boolean | Default `true`. `false` produces a plain line. |

## Conventions for clinical diagrams

- Use **ellipse** for cells, **rectangle** for events/states, **diamond** for decision points.
- Pale fills work best — `#ffec99` or `#fff3bf` (yellow), `#d0ebff` (blue), `#d3f9d8` (green), `#ffd8d8` (red).
- Reserve red fills for danger, contraindications, or critical states.
- Keep node labels short — ideally ≤ 4 words per line. Use `\n` for line breaks.
- For any diagram making clinical claims, add a citations text node at the bottom referencing the source (PMID, guideline name + year, or "Dr. Fay's notes").

## Example: type I hypersensitivity (sensitization phase)

Spec (`sensitization.json`):

```json
{
  "title": "Type I Hypersensitivity — Sensitization",
  "layout": "horizontal",
  "nodes": [
    {"id": "allergen", "label": "Allergen\nexposure", "shape": "rectangle", "backgroundColor": "#fff3bf"},
    {"id": "apc",      "label": "APC presents\nto Th2", "shape": "ellipse"},
    {"id": "th2",      "label": "Th2 → IL-4,\nIL-13", "shape": "ellipse", "backgroundColor": "#d0ebff"},
    {"id": "bcell",    "label": "B cell\nclass switch", "shape": "ellipse"},
    {"id": "ige",      "label": "IgE binds\nmast cells", "shape": "rectangle", "backgroundColor": "#ffd8d8"}
  ],
  "edges": [
    {"from": "allergen", "to": "apc"},
    {"from": "apc",      "to": "th2",   "label": "MHC II"},
    {"from": "th2",      "to": "bcell", "label": "cytokines"},
    {"from": "bcell",    "to": "ige"}
  ]
}
```

Run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/excalidraw-diagram/scripts/build_diagram.py" sensitization.json sensitization.excalidraw
```

## Example: anaphylaxis decision tree (manual layout)

```json
{
  "title": "Anaphylaxis — first 5 minutes",
  "layout": "manual",
  "nodes": [
    {"id": "trigger", "label": "Suspected\nanaphylaxis", "shape": "diamond", "x": 400, "y": 50,  "backgroundColor": "#ffd8d8"},
    {"id": "epi",     "label": "IM epinephrine\n(lateral thigh)", "shape": "rectangle", "x": 400, "y": 220, "backgroundColor": "#fff3bf"},
    {"id": "airway",  "label": "Airway\npatent?", "shape": "diamond", "x": 100, "y": 400},
    {"id": "circ",    "label": "Circulation\nstable?", "shape": "diamond", "x": 700, "y": 400},
    {"id": "o2",      "label": "O₂, intubation\nif needed", "shape": "rectangle", "x": 100, "y": 580},
    {"id": "fluids",  "label": "IV fluids,\n2nd epi if needed", "shape": "rectangle", "x": 700, "y": 580}
  ],
  "edges": [
    {"from": "trigger", "to": "epi"},
    {"from": "epi",     "to": "airway", "label": "assess"},
    {"from": "epi",     "to": "circ",   "label": "assess"},
    {"from": "airway",  "to": "o2",     "label": "no"},
    {"from": "circ",    "to": "fluids", "label": "no"}
  ]
}
```

## Limitations

- Auto-layout is straight-line only. For dense graphs, switch to `"layout": "manual"` and place nodes explicitly.
- Arrow routing is straight-line. Once the user nudges anything in Excalidraw, arrows re-route.
- No support for: images, freedraw strokes, frames, shared libraries.
- For PNG/SVG export, the user opens the file in Excalidraw and uses Export.
